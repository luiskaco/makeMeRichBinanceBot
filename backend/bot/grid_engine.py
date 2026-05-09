"""
grid_engine.py
==============
Motor principal del Grid Trading Bot.
Se ejecuta en un hilo separado y hace tick cada TICK_INTERVAL segundos.
"""
import os
import time
import logging
import threading
from datetime import datetime, timezone

from db.database import SessionLocal
from db.models import GridOrder, GridConfig, BotState, EquitySnapshot
from bot.exchange_client import BinanceClient
from bot.strategy import GridCalculator

logger = logging.getLogger("GridEngine")


class GridEngine:
    """
    Motor del grid trading. Ciclo de vida:
    1. start() → inicializa el grid, coloca órdenes iniciales
    2. _tick() → verifica órdenes FILLED, repone contrapartes, actualiza P&L
    3. stop() → cancela todas las órdenes, limpia el estado
    """

    def __init__(self):
        self.running = False
        self._thread: threading.Thread | None = None
        self.tick_interval = int(os.getenv("TICK_INTERVAL", "15"))
        self.mode = os.getenv("BOT_MODE", "SIMULATION")

        self.exchange = BinanceClient(mode=self.mode)
        self.calculator: GridCalculator | None = None
        self._tick_count = 0

    # ------------------------------------------------------------------
    # Control de ciclo de vida
    # ------------------------------------------------------------------

    def start(self, lower: float, upper: float, levels: int, capital: float, pair: str = "BTCUSDT", grid_type: str = "arithmetic", sl: float = None, tp: float = None):
        """Inicia el bot con la configuración del grid dada."""
        if self.running:
            logger.warning("El bot ya está corriendo.")
            return

        logger.info(f"🚀 Iniciando Grid Bot {grid_type} | {pair} | ${lower:,} → ${upper:,} | {levels} niveles")
        self.calculator = GridCalculator(lower, upper, levels, capital, pair, grid_type)
        self.stop_loss = sl
        self.take_profit = tp

        # Persistir configuración
        with SessionLocal() as db:
            db.query(GridConfig).update({"is_active": False})
            config = GridConfig(
                pair=pair, lower_price=lower, upper_price=upper,
                levels=levels, capital_usdt=capital, mode=self.mode,
                grid_type=grid_type, stop_loss_price=sl, take_profit_price=tp
            )
            db.add(config)
            db.commit()
            db.refresh(config)
            self._config_id = config.id

            # Iniciar estado del bot
            state = db.query(BotState).first()
            if not state:
                state = BotState()
                db.add(state)
            state.status = "RUNNING"
            state.mode = self.mode
            state.started_at = datetime.now(timezone.utc)
            state.session_cycles = 0
            state.session_profit_usdt = 0.0
            db.commit()
            
            # Guardar foto inicial para las gráficas
            current_price = self.exchange.get_current_price()
            if current_price:
                self._save_equity_snapshot(db, state, current_price)
                db.commit()

        self._place_initial_orders()
        self.running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("✅ Grid Engine iniciado.")

    def resume(self):
        """Intenta reanudar el bot si hay una configuración activa en la DB."""
        if self.running:
            return

        with SessionLocal() as db:
            state = db.query(BotState).first()
            if not state or state.status != "RUNNING":
                return

            config = db.query(GridConfig).filter(GridConfig.is_active == True).order_by(GridConfig.created_at.desc()).first()
            if not config:
                logger.warning("⚠️ El estado es RUNNING pero no hay GridConfig activo. Reseteando a IDLE.")
                state.status = "IDLE"
                db.commit()
                return

            logger.info(f"🔄 Reanudando Grid Bot: {config.pair} | {config.lower_price} - {config.upper_price}")
            self.mode = config.mode
            self.exchange.set_mode(self.mode)
            self.calculator = GridCalculator(
                config.lower_price, config.upper_price, config.levels, 
                config.capital_usdt, config.pair, config.grid_type
            )
            self.stop_loss = config.stop_loss_price
            self.take_profit = config.take_profit_price
            self._config_id = config.id
            
            self.running = True
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()
            logger.info("✅ Grid Engine reanudado exitosamente.")

    def stop(self):
        """Detiene el bot y cancela todas las órdenes abiertas."""
        if not self.running:
            return
        self.running = False
        logger.warning("🛑 Deteniendo Grid Engine...")
        self.exchange.cancel_all_orders()
        with SessionLocal() as db:
            db.query(GridOrder).filter(GridOrder.status == "OPEN").update({"status": "CANCELLED"})
            state = db.query(BotState).first()
            if state:
                state.status = "IDLE"
                state.open_orders_count = 0
            db.commit()
        logger.info("✅ Grid Engine detenido.")

    def emergency_stop(self):
        """Para el bot inmediatamente y cancela todo en el exchange."""
        logger.warning("🚨 EMERGENCY STOP activado!")
        self.stop()

    # ------------------------------------------------------------------
    # Órdenes iniciales
    # ------------------------------------------------------------------

    def _place_initial_orders(self):
        """
        Al iniciar el grid, coloca:
        - Una orden de COMPRA en cada nivel por debajo del precio actual
        - Una orden de VENTA en cada nivel por encima del precio actual
        """
        current_price = self.exchange.get_current_price()
        if not current_price:
            logger.error("❌ No se pudo obtener precio para colocar órdenes iniciales")
            return

        levels = self.calculator.get_price_levels()
        logger.info(f"📊 Precio actual: ${current_price:,.2f} | Colocando {len(levels)} órdenes...")

        # Umbral para saltar el nivel más cercano (15% del paso)
        threshold = (self.calculator.step_val if self.calculator.step_val else (current_price * self.calculator.step_pct / 100)) * 0.15

        with SessionLocal() as db:
            for i, price in enumerate(levels):
                side = "BUY" if price < current_price else "SELL"
                if abs(price - current_price) < threshold:
                    continue  # Saltamos el nivel más cercano al precio actual

                qty = self.calculator.get_quantity_at_price(price)

                if side == "BUY":
                    resp = self.exchange.place_limit_buy(price, qty)
                else:
                    resp = self.exchange.place_limit_sell(price, qty)

                if resp:
                    order = GridOrder(
                        grid_config_id=self._config_id,
                        exchange_order_id=resp.get("orderId"),
                        level_index=i,
                        side=side,
                        price=price,
                        quantity=qty,
                        usdt_value=round(price * qty, 4),
                        status="OPEN",
                        is_simulated=(self.mode == "SIMULATION"),
                    )
                    db.add(order)

            db.commit()
            open_count = db.query(GridOrder).filter(
                GridOrder.grid_config_id == self._config_id,
                GridOrder.status == "OPEN"
            ).count()

            state = db.query(BotState).first()
            if state:
                state.current_price = current_price
                state.open_orders_count = open_count
                db.commit()

        logger.info(f"✅ {open_count} órdenes iniciales colocadas.")

    # ------------------------------------------------------------------
    # Loop principal
    # ------------------------------------------------------------------

    def _run_loop(self):
        while self.running:
            try:
                self._tick()
            except Exception as e:
                logger.error(f"❌ Error en tick: {e}", exc_info=True)
            time.sleep(self.tick_interval)

    def _tick(self):
        """Verificación periódica del estado de las órdenes."""
        current_price = self.exchange.get_current_price()
        if not current_price:
            return

        # Verificar Stop Loss / Take Profit
        if self.stop_loss and current_price <= self.stop_loss:
            logger.warning(f"🚨 STOP LOSS ALCANZADO: ${current_price:,.2f} <= ${self.stop_loss:,.2f}")
            self.stop()
            return
        
        if self.take_profit and current_price >= self.take_profit:
            logger.info(f"💰 TAKE PROFIT ALCANZADO: ${current_price:,.2f} >= ${self.take_profit:,.2f}")
            self.stop()
            return

        now = datetime.now(timezone.utc)

        with SessionLocal() as db:
            open_orders = db.query(GridOrder).filter(
                GridOrder.grid_config_id == self._config_id,
                GridOrder.status == "OPEN"
            ).all()

            if not open_orders:
                return

            filled_count = 0
            profit_this_tick = 0.0

            # Optimización para modo REAL: Obtener todas las órdenes abiertas de una vez
            exchange_open_ids = set()
            if self.mode == "REAL":
                exchange_orders = self.exchange.get_open_orders()
                exchange_open_ids = {str(o.get("orderId")) for o in exchange_orders}

            for order in open_orders:
                filled = False
                if self.mode == "SIMULATION":
                    filled = self._check_if_filled_sim(order, current_price)
                else:
                    # En REAL, si no está en la lista de órdenes abiertas del exchange, consultamos su estado explícito
                    if str(order.exchange_order_id) not in exchange_open_ids:
                        status = self.exchange.get_order_status(str(order.exchange_order_id))
                        if status in ["FILLED", "PARTIALLY_FILLED"]:
                            filled = True
                        elif status in ["CANCELED", "REJECTED", "EXPIRED"]:
                            logger.warning(f"⚠️ Orden {order.exchange_order_id} cancelada/rechazada en Binance. Cancelando localmente.")
                            order.status = "CANCELLED"
                            order.cancelled_at = now
                            
                            # Reponer la orden para no dejar huecos en el grid
                            if self.running:
                                logger.info(f"🔄 Reponiendo orden cancelada para nivel {order.level_index}...")
                                if order.side == "BUY":
                                    resp = self.exchange.place_limit_buy(order.price, order.quantity)
                                else:
                                    resp = self.exchange.place_limit_sell(order.price, order.quantity)
                                
                                if resp:
                                    new_order = GridOrder(
                                        grid_config_id=self._config_id,
                                        exchange_order_id=resp.get("orderId"),
                                        level_index=order.level_index,
                                        side=order.side,
                                        price=order.price,
                                        quantity=order.quantity,
                                        usdt_value=order.usdt_value,
                                        status="OPEN",
                                        is_simulated=(self.mode == "SIMULATION"),
                                    )
                                    db.add(new_order)
                                    logger.info(f"✅ Orden repuesta con ID: {resp.get('orderId')}")
                            continue
                        elif status is None:
                            # Posible error de red, lo intentamos en el siguiente tick
                            continue

                if not filled:
                    continue

                # Marcar como FILLED
                order.status = "FILLED"
                order.filled_at = now
                filled_count += 1

                # Colocar orden contraparte
                if order.side == "BUY":
                    # Se ejecutó una compra → colocar venta en el nivel superior
                    sell_price = self.calculator.get_next_higher_price(order.price)
                    
                    if sell_price <= self.calculator.upper:
                        resp = self.exchange.place_limit_sell(sell_price, order.quantity)
                        if resp:
                            new_order = GridOrder(
                                grid_config_id=self._config_id,
                                exchange_order_id=resp.get("orderId"),
                                level_index=order.level_index + 1,
                                side="SELL",
                                price=sell_price,
                                quantity=order.quantity,
                                usdt_value=round(sell_price * order.quantity, 4),
                                status="OPEN",
                                is_simulated=(self.mode == "SIMULATION"),
                                paired_order_id=order.id,
                            )
                            db.add(new_order)

                else:  # SELL
                    # Se ejecutó una venta → colocar compra en el nivel inferior
                    buy_price = self.calculator.get_next_lower_price(order.price)
                        
                    if buy_price >= self.calculator.lower:
                        qty = self.calculator.get_quantity_at_price(buy_price)
                        cycle_profit = round((order.price - buy_price) * qty, 6)
                        order.cycle_profit_usdt = cycle_profit
                        profit_this_tick += cycle_profit

                        resp = self.exchange.place_limit_buy(buy_price, qty)
                        if resp:
                            new_order = GridOrder(
                                grid_config_id=self._config_id,
                                exchange_order_id=resp.get("orderId"),
                                level_index=order.level_index - 1,
                                side="BUY",
                                price=buy_price,
                                quantity=qty,
                                usdt_value=round(buy_price * qty, 4),
                                status="OPEN",
                                is_simulated=(self.mode == "SIMULATION"),
                                paired_order_id=order.id,
                            )
                            db.add(new_order)

            # Actualizar estado global
            state = db.query(BotState).first()
            if state:
                state.current_price = current_price
                state.last_tick_at = now
                if profit_this_tick > 0:
                    state.total_profit_usdt = round((state.total_profit_usdt or 0) + profit_this_tick, 6)
                    state.session_profit_usdt = round((state.session_profit_usdt or 0) + profit_this_tick, 6)
                    state.daily_profit_usdt = round((state.daily_profit_usdt or 0) + profit_this_tick, 6)
                
                if filled_count > 0:
                    state.total_cycles = (state.total_cycles or 0) + filled_count
                    state.session_cycles = (state.session_cycles or 0) + filled_count
                state.open_orders_count = db.query(GridOrder).filter(
                    GridOrder.grid_config_id == self._config_id,
                    GridOrder.status == "OPEN"
                ).count()

            db.commit()

            if filled_count:
                logger.info(
                    f"[Tick] Precio: ${current_price:,.2f} | "
                    f"FILLED: {filled_count} | Ganancia: +${profit_this_tick:.4f} USDT"
                )
                # Guardar snapshot inmediatamente si hubo trades
                self._save_equity_snapshot(db, state, current_price)
            else:
                self._tick_count += 1
                if self._tick_count >= 10: # Log cada ~2.5 minutos si no hay cambios
                    logger.info(f"[Tick] Precio: ${current_price:,.2f} | Sin cambios")
                    self._tick_count = 0

    def _check_if_filled_sim(self, order: GridOrder, current_price: float) -> bool:
        """
        Determina si una orden fue ejecutada en modo SIMULATION.
        Simula que se ejecuta cuando el precio cruza el nivel.
        """
        if order.side == "BUY" and current_price <= order.price:
            return True
        if order.side == "SELL" and current_price >= order.price:
            return True
        return False

    def set_mode(self, mode: str):
        """Cambia el modo (solo si el bot está detenido)."""
        if self.running:
            raise RuntimeError("No se puede cambiar el modo mientras el bot está corriendo. Detenlo primero.")
        self.mode = mode
        self.exchange.set_mode(mode)
        logger.warning(f"⚡ Modo cambiado a: {mode}")

    def _save_equity_snapshot(self, db, state, current_price):
        """Guarda el balance total actual (USDT + valor de BTC) en el historial."""
        try:
            # En modo SIMULATION, calculamos el valor basado en profit acumulado + capital inicial
            # En modo REAL, preguntaríamos al exchange. Por ahora simplificamos:
            total_equity = (state.total_profit_usdt or 0) + (self.calculator.capital if self.calculator else 100)
            
            snapshot = EquitySnapshot(
                total_equity_usdt=total_equity,
                realized_profit_usdt=state.total_profit_usdt or 0.0,
                mode=self.mode
            )
            db.add(snapshot)
            # No hacemos commit aquí, el caller (tick) lo hará
        except Exception as e:
            logger.error(f"❌ Error guardando snapshot de patrimonio: {e}")
