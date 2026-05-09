"""
models.py — Base de datos del Grid Trading Bot
"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, Text, Enum
from .database import Base
import enum


class RoleEnum(enum.Enum):
    admin = "admin"
    operator = "operator"
    viewer = "viewer"



def utcnow():
    return datetime.now(timezone.utc)


class GridConfig(Base):
    """Configuración activa del grid. Solo debe existir 1 registro activo."""
    __tablename__ = "grid_config"

    id = Column(Integer, primary_key=True, index=True)
    pair = Column(String, default="BTCUSDT")
    lower_price = Column(Float, nullable=False)
    upper_price = Column(Float, nullable=False)
    levels = Column(Integer, nullable=False)
    capital_usdt = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    mode = Column(String, default="SIMULATION")  # SIMULATION | REAL
    grid_type = Column(String, default="arithmetic")  # arithmetic | geometric
    stop_loss_price = Column(Float, nullable=True)
    take_profit_price = Column(Float, nullable=True)


class GridOrder(Base):
    """
    Registro de cada orden del grid.
    Una orden puede estar: PENDING (no colocada), OPEN (en Binance), FILLED, CANCELLED.
    """
    __tablename__ = "grid_orders"

    id = Column(Integer, primary_key=True, index=True)
    grid_config_id = Column(Integer, nullable=False)

    # Identificación de la orden
    exchange_order_id = Column(String, nullable=True)  # ID en Binance (None en simulación)
    level_index = Column(Integer, nullable=False)       # Índice del nivel (0 = más bajo)
    side = Column(String, nullable=False)               # BUY | SELL
    price = Column(Float, nullable=False)               # Precio límite
    quantity = Column(Float, nullable=False)            # Cantidad en BTC
    usdt_value = Column(Float, nullable=False)          # Valor en USDT

    # Estado
    status = Column(String, default="OPEN")             # OPEN | FILLED | CANCELLED
    is_simulated = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=utcnow)
    filled_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)

    # P&L (se calcula cuando se cierra un ciclo: compra + venta)
    cycle_profit_usdt = Column(Float, nullable=True)    # Ganancia del ciclo
    paired_order_id = Column(Integer, nullable=True)    # ID del GridOrder contraparte


class BotLog(Base):
    """Log de eventos del bot para mostrar en el dashboard."""
    __tablename__ = "bot_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    level = Column(String, default="INFO")   # INFO | WARNING | ERROR
    source = Column(String, default="Bot")
    message = Column(Text, nullable=False)


class BotState(Base):
    """Estado global del bot (singleton — siempre 1 registro)."""
    __tablename__ = "bot_state"

    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String, default="SIMULATION")          # SIMULATION | REAL
    status = Column(String, default="IDLE")              # IDLE | RUNNING | PAUSED | BLOCKED
    current_price = Column(Float, nullable=True)
    total_profit_usdt = Column(Float, default=0.0)
    total_cycles = Column(Integer, default=0)            # Ciclos completados (buy + sell)
    session_profit_usdt = Column(Float, default=0.0)     # Profit de la ejecución actual
    session_cycles = Column(Integer, default=0)          # Ciclos de la ejecución actual
    daily_profit_usdt = Column(Float, default=0.0)
    open_orders_count = Column(Integer, default=0)
    last_tick_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(Enum(RoleEnum), default=RoleEnum.viewer)
    must_change_password = Column(Boolean, default=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    action = Column(String)
    module = Column(String)
    severity = Column(String)
    timestamp = Column(DateTime(timezone=True), default=utcnow)


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"
    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class EquitySnapshot(Base):
    """Instantánea del capital total para la gráfica de curva de patrimonio."""
    __tablename__ = "equity_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    total_equity_usdt = Column(Float, nullable=False)    # Balance total (USDT + valor BTC)
    realized_profit_usdt = Column(Float, nullable=False) # Ganancia total realizada
    mode = Column(String, default="SIMULATION")

