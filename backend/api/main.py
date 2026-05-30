"""
main.py — FastAPI backend del Grid Trading Bot
"""
import os
import sys
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.staticfiles import StaticFiles
import asyncio
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from sqlalchemy import func
from sqlalchemy.orm import Session

load_dotenv()
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from db.database import init_db, get_db, SessionLocal
from db.models import BotState, GridConfig, GridOrder, EquitySnapshot
from bot.grid_engine import GridEngine
from bot.strategy import GridCalculator
from bot.exchange_client import BinanceClient

from api import auth


# Logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)-8s | [%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("API_Main")

# ── Instancia global del engine ─────────────────────────────────────
engine = GridEngine()


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

async def broadcast_status_loop():
    """Bucle que consulta la DB una vez por segundo y envía a todos los clientes."""
    while True:
        if manager.active_connections:
            try:
                with SessionLocal() as db:
                    state = db.query(BotState).first()
                    config = db.query(GridConfig).filter(GridConfig.is_active == True).first()
                    open_orders = db.query(GridOrder).filter(GridOrder.status == "OPEN").count()
                    filled_today = db.query(GridOrder).filter(
                        GridOrder.status == "FILLED",
                        GridOrder.filled_at >= datetime.now(timezone.utc).replace(hour=0, minute=0, second=0)
                    ).count()
                    price = engine.exchange.get_current_price()

                    floating_pnl = 0.0
                    if price:
                        open_buy_orders = db.query(GridOrder).filter(GridOrder.status == "OPEN", GridOrder.side == "BUY").all()
                        floating_pnl = sum((price - o.price) * o.quantity for o in open_buy_orders)

                    data = {
                        "bot_running": engine.running,
                        "mode": state.mode if state else "SIMULATION",
                        "status": state.status if state else "IDLE",
                        "current_price": price or (state.current_price if state else None),
                        "total_profit_usdt": round(state.total_profit_usdt, 4) if state else 0,
                        "session_profit_usdt": round(getattr(state, 'session_profit_usdt', 0), 4) if state else 0,
                        "daily_profit_usdt": round(state.daily_profit_usdt, 4) if state else 0,
                        "floating_pnl_usdt": round(floating_pnl, 4),
                        "total_cycles": state.total_cycles if state else 0,
                        "session_cycles": getattr(state, 'session_cycles', 0) if state else 0,
                        "open_orders_count": open_orders,
                        "filled_today": filled_today,
                        "last_tick": (state.last_tick_at.isoformat() if state.last_tick_at.tzinfo else state.last_tick_at.isoformat() + "Z") if state and state.last_tick_at else None,
                        "started_at": (state.started_at.isoformat() if state.started_at.tzinfo else state.started_at.isoformat() + "Z") if state and state.started_at else None,
                    }
                await manager.broadcast(data)
            except Exception as e:
                logger.error(f"Error en broadcast_status_loop: {e}")
        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        state = db.query(BotState).first()
        if not state:
            db.add(BotState())
            db.commit()
        auth.create_admin_if_not_exists(db)
    
    # Intentar reanudar si el bot estaba corriendo
    engine.resume()
    
    # Iniciar tarea de broadcast
    broadcast_task = asyncio.create_task(broadcast_status_loop())
    
    logger.info("✅ Grid Trading Bot API iniciada.")
    yield
    if engine.running:
        engine.stop()
    broadcast_task.cancel()
    logger.info("👋 API cerrada.")


app = FastAPI(title="Grid Trading Bot — Binance", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)

# Servir frontend estático
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_dashboard():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


# ══════════════════════════════════════════════════════════════════════
# SCHEMAS
# ══════════════════════════════════════════════════════════════════════

class GridStartRequest(BaseModel):
    lower: float
    upper: float
    levels: int = 10
    capital: float
    pair: str = "BTCUSDT"
    grid_type: str = "arithmetic"  # arithmetic | geometric | fibonacci
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None


class ModeRequest(BaseModel):
    mode: str  # SIMULATION | REAL


# ══════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ══════════════════════════════════════════════════════════════════════

@app.get("/api/status")
def get_status(db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Estado actual del bot para el dashboard."""
    state = db.query(BotState).first()
    config = db.query(GridConfig).filter(GridConfig.is_active == True).first()
    open_orders = db.query(GridOrder).filter(GridOrder.status == "OPEN").count()
    filled_today = db.query(GridOrder).filter(
        GridOrder.status == "FILLED",
        GridOrder.filled_at >= datetime.now(timezone.utc).replace(hour=0, minute=0, second=0)
    ).count()

    # Precio actual (reutilizamos el exchange del engine)
    price = engine.exchange.get_current_price()

    floating_pnl = 0.0
    if price:
        open_buy_orders = db.query(GridOrder).filter(GridOrder.status == "OPEN", GridOrder.side == "BUY").all()
        floating_pnl = sum((price - o.price) * o.quantity for o in open_buy_orders)

    return {
        "bot_running": engine.running,
        "mode": state.mode if state else "SIMULATION",
        "status": state.status if state else "IDLE",
        "current_price": price or (state.current_price if state else None),
        "total_profit_usdt": round(state.total_profit_usdt, 4) if state else 0,
        "session_profit_usdt": round(getattr(state, 'session_profit_usdt', 0), 4) if state else 0,
        "daily_profit_usdt": round(state.daily_profit_usdt, 4) if state else 0,
        "floating_pnl_usdt": round(floating_pnl, 4),
        "total_cycles": state.total_cycles if state else 0,
        "session_cycles": getattr(state, 'session_cycles', 0) if state else 0,
        "open_orders_count": open_orders,
        "filled_today": filled_today,
        "last_tick": (state.last_tick_at.isoformat() if state.last_tick_at.tzinfo else state.last_tick_at.isoformat() + "Z") if state and state.last_tick_at else None,
        "started_at": (state.started_at.isoformat() if state.started_at.tzinfo else state.started_at.isoformat() + "Z") if state and state.started_at else None,
        "grid_config": {
            "pair": config.pair,
            "lower": config.lower_price,
            "upper": config.upper_price,
            "levels": config.levels,
            "capital": config.capital_usdt,
            "grid_type": config.grid_type,
            "stop_loss": config.stop_loss_price,
            "take_profit": config.take_profit_price,
        } if config else None,
    }


@app.websocket("/api/ws/status")
async def websocket_status(websocket: WebSocket, token: str = Query(...)):
    """Provee actualizaciones en tiempo real del estado del bot al dashboard."""
    await websocket.accept()
    
    # Validar token
    with SessionLocal() as db:
        try:
            auth.get_current_user(token=token, db=db)
        except HTTPException:
            await websocket.close(code=1008)
            return
            
    await manager.connect(websocket)
    try:
        while True:
            # Mantener la conexión abierta esperando mensajes (que no deberían llegar)
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"Error en WebSocket de status: {e}")
        manager.disconnect(websocket)


@app.post("/api/grid/start")
def start_grid(req: GridStartRequest, db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Inicia el bot con la configuración de grid especificada."""
    if engine.running:
        raise HTTPException(400, detail="El bot ya está corriendo. Detenlo primero.")
    
    state = db.query(BotState).first()
    
    try:
        # Validación de seguridad para SL y TP usando el exchange global
        current_p = engine.exchange.get_current_price()
        
        if req.stop_loss and current_p <= req.stop_loss:
            raise HTTPException(400, detail=f"El Stop Loss (${req.stop_loss}) no puede estar por encima del precio actual (${current_p}). El bot se cerraría de inmediato.")
        
        if req.take_profit and current_p >= req.take_profit:
            raise HTTPException(400, detail=f"El Take Profit (${req.take_profit}) no puede estar por debajo del precio actual (${current_p}). El bot se cerraría de inmediato.")

        engine.start(
            lower=req.lower,
            upper=req.upper,
            levels=req.levels,
            capital=req.capital,
            pair=req.pair,
            grid_type=req.grid_type,
            sl=req.stop_loss,
            tp=req.take_profit
        )
        if state:
            state.status = "RUNNING"
            db.commit()
        return {"ok": True, "message": f"Grid iniciado: ${req.lower:,.0f} → ${req.upper:,.0f}"}
    except Exception as e:
        raise HTTPException(500, detail=str(e))


@app.post("/api/grid/stop")
def stop_grid(db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Detiene el bot y cancela todas las órdenes."""
    engine.stop()
    state = db.query(BotState).first()
    if state:
        state.status = "IDLE"
        db.commit()
    return {"ok": True, "message": "Bot detenido y órdenes canceladas."}


@app.post("/api/grid/emergency-stop")
def emergency_stop(current_user: str = Depends(auth.get_current_user)):
    """Para el bot inmediatamente (panic button)."""
    engine.emergency_stop()
    return {"ok": True, "message": "🚨 Emergency stop ejecutado."}


@app.post("/api/mode")
def switch_mode(req: ModeRequest, db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Cambia el modo SIMULATION ↔ REAL."""
    if req.mode not in ("SIMULATION", "REAL"):
        raise HTTPException(400, detail="Modo inválido. Usa SIMULATION o REAL.")
    if engine.running:
        raise HTTPException(400, detail="Detén el bot antes de cambiar el modo.")
    engine.set_mode(req.mode)
    state = db.query(BotState).first()
    if state:
        state.mode = req.mode
        db.commit()
    logger.warning(f"⚡ Modo cambiado a {req.mode}")
    return {"ok": True, "mode": req.mode}


@app.get("/api/orders")
def get_orders(limit: int = 50, db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Últimas órdenes (abiertas y cerradas)."""
    orders = db.query(GridOrder).order_by(GridOrder.created_at.desc()).limit(limit).all()
    return [
        {
            "id": o.id,
            "level": o.level_index,
            "side": o.side,
            "price": o.price,
            "quantity": o.quantity,
            "usdt_value": o.usdt_value,
            "status": o.status,
            "is_simulated": o.is_simulated,
            "cycle_profit": o.cycle_profit_usdt,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "filled_at": o.filled_at.isoformat() if o.filled_at else None,
        }
        for o in orders
    ]


@app.get("/api/grid/preview")
def preview_grid(lower: float, upper: float, levels: int = 10, capital: float = 100, pair: str = "BTCUSDT", grid_type: str = "arithmetic"):
    """Vista previa del grid antes de iniciarlo (sin autenticación)."""
    try:
        calc = GridCalculator(lower, upper, levels, capital, pair, grid_type)
        price = engine.exchange.get_current_price() or (lower + upper) / 2
        return calc.build_grid_summary(price)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@app.get("/api/analytics")
def get_analytics(db: Session = Depends(get_db), current_user: str = Depends(auth.get_current_user)):
    """Métricas avanzadas para las gráficas del dashboard."""
    
    # 1. Daily P&L (Agrupado por fecha)
    # Nota: Usamos date() en SQLite para agrupar por día
    daily_stats = db.query(
        func.date(GridOrder.filled_at).label("date"),
        func.sum(GridOrder.cycle_profit_usdt).label("profit")
    ).filter(
        GridOrder.status == "FILLED",
        GridOrder.cycle_profit_usdt > 0,
        GridOrder.filled_at != None
    ).group_by("date").order_by("date").all()
    
    daily_pnl = [{"date": d.date, "profit": round(d.profit, 4)} for d in daily_stats]

    # 2. Equity History
    equity_history = db.query(EquitySnapshot).order_by(EquitySnapshot.timestamp.asc()).all()
    equity_data = [
        {
            "time": int(e.timestamp.replace(tzinfo=timezone.utc).timestamp()), 
            "value": round(e.total_equity_usdt, 2)
        } 
        for e in equity_history
    ]

    # 3. Grid Heatmap (Conteo de ejecuciones por nivel)
    heatmap_stats = db.query(
        GridOrder.level_index,
        func.count(GridOrder.id).label("count")
    ).filter(GridOrder.status == "FILLED").group_by(GridOrder.level_index).all()
    
    heatmap = {h.level_index: h.count for h in heatmap_stats}

    return {
        "daily_pnl": daily_pnl,
        "equity_curve": equity_data,
        "heatmap": heatmap
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Grid Trading Bot"}
