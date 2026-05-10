"""
exchange_client.py
==================
Wrapper sobre la API de Binance para el Grid Trading Bot.
Maneja tanto modo SIMULATION (paper trading) como REAL.
"""
import os
import logging
from typing import Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException
import websockets
import json
import asyncio
import threading

logger = logging.getLogger("ExchangeClient")


class BinanceClient:
    """
    Cliente de Binance que soporta modos SIMULATION y REAL.
    En SIMULATION, simula todas las operaciones sin tocar dinero real.
    """

    def __init__(self, mode: str = "SIMULATION"):
        self.mode = mode
        self.pair = os.getenv("TRADING_PAIR", "BTCUSDT")
        api_key = os.getenv("BINANCE_API_KEY", "")
        secret_key = os.getenv("BINANCE_SECRET_KEY", "")

        # Cliente de Binance (siempre lo inicializamos para leer precios públicos)
        # testnet=False → mainnet real (solo afecta órdenes en modo REAL)
        try:
            self.client = Client(api_key=api_key, api_secret=secret_key)
            # Verificar conectividad
            self.client.ping()
            logger.info(f"✅ BinanceClient conectado correctamente. Par: {self.pair} | Modo: {self.mode}")
        except BinanceAPIException as e:
            logger.error(f"❌ Error conectando a Binance: {e}")
            self.client = None
        except Exception as e:
            logger.error(f"❌ Error inesperado al inicializar Binance: {e}")
            self.client = None

        # Variables para WebSockets
        self.twm = None
        self._current_ws_price = None
        self.start_ws_price_stream()

    def start_ws_price_stream(self):
        """Inicia un WebSocket en background para recibir el precio en tiempo real."""
        def run_async():
            async def listen():
                uri = f"wss://stream.binance.com:9443/ws/{self.pair.lower()}@ticker"
                while True:
                    try:
                        async with websockets.connect(uri) as websocket:
                            logger.info(f"✅ WebSocket directo iniciado para {self.pair}")
                            while True:
                                message = await websocket.recv()
                                data = json.loads(message)
                                self._current_ws_price = float(data['c'])
                    except Exception as e:
                        logger.error(f"❌ Error en WebSocket directo: {e}")
                        await asyncio.sleep(5) # Esperar antes de reintentar
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(listen())
            
        threading.Thread(target=run_async, daemon=True).start()

    def is_connected(self) -> bool:
        return self.client is not None

    # ------------------------------------------------------------------
    # PRECIOS (siempre reales, incluso en SIMULATION)
    # ------------------------------------------------------------------

    def get_current_price(self) -> Optional[float]:
        """Obtiene el precio actual de mercado. Prioriza WebSockets por latencia cero."""
        if self._current_ws_price is not None:
            return self._current_ws_price

        # Fallback a Polling HTTP si el WS falla o aún no conecta
        try:
            ticker = self.client.get_symbol_ticker(symbol=self.pair)
            return float(ticker["price"])
        except Exception as e:
            logger.error(f"❌ Error obteniendo precio de {self.pair}: {e}")
            return None

    def get_ticker_24h(self) -> Optional[dict]:
        """Estadísticas de las últimas 24h (high, low, volume, change%)."""
        try:
            return self.client.get_ticker(symbol=self.pair)
        except Exception as e:
            logger.error(f"❌ Error obteniendo ticker 24h: {e}")
            return None

    # ------------------------------------------------------------------
    # BALANCE
    # ------------------------------------------------------------------

    def get_balance(self) -> dict:
        """
        Retorna el balance disponible de USDT y del activo base (BTC).
        En SIMULATION retorna valores ficticios basados en el capital configurado.
        """
        if self.mode == "SIMULATION":
            capital = float(os.getenv("GRID_CAPITAL", "100"))
            return {"USDT": capital, "BTC": 0.0, "source": "SIMULATION"}

        try:
            account = self.client.get_account()
            balances = {b["asset"]: float(b["free"]) for b in account["balances"]}
            base_asset = self.pair.replace("USDT", "")
            return {
                "USDT": balances.get("USDT", 0.0),
                base_asset: balances.get(base_asset, 0.0),
                "source": "REAL",
            }
        except BinanceAPIException as e:
            logger.error(f"❌ Error obteniendo balance: {e}")
            return {"USDT": 0.0, "BTC": 0.0, "source": "ERROR"}

    # ------------------------------------------------------------------
    # ÓRDENES
    # ------------------------------------------------------------------

    def place_limit_buy(self, price: float, quantity: float) -> Optional[dict]:
        """Coloca una orden límite de COMPRA."""
        if self.mode == "SIMULATION":
            logger.info(f"[SIM] 🟢 COMPRA límite: {quantity:.6f} {self.pair} @ ${price:,.2f}")
            return {
                "orderId": f"SIM_BUY_{int(price)}",
                "status": "NEW",
                "side": "BUY",
                "price": str(price),
                "origQty": str(quantity),
                "simulated": True,
            }

        try:
            order = self.client.order_limit_buy(
                symbol=self.pair,
                quantity=round(quantity, 5),
                price=str(price),
            )
            logger.info(f"[REAL] 🟢 COMPRA colocada: #{order['orderId']} @ ${price:,.2f}")
            return order
        except BinanceAPIException as e:
            logger.error(f"❌ Error colocando compra a ${price}: {e}")
            return None

    def place_limit_sell(self, price: float, quantity: float) -> Optional[dict]:
        """Coloca una orden límite de VENTA."""
        if self.mode == "SIMULATION":
            logger.info(f"[SIM] 🔴 VENTA límite: {quantity:.6f} {self.pair} @ ${price:,.2f}")
            return {
                "orderId": f"SIM_SELL_{int(price)}",
                "status": "NEW",
                "side": "SELL",
                "price": str(price),
                "origQty": str(quantity),
                "simulated": True,
            }

        try:
            order = self.client.order_limit_sell(
                symbol=self.pair,
                quantity=round(quantity, 5),
                price=str(price),
            )
            logger.info(f"[REAL] 🔴 VENTA colocada: #{order['orderId']} @ ${price:,.2f}")
            return order
        except BinanceAPIException as e:
            logger.error(f"❌ Error colocando venta a ${price}: {e}")
            return None

    def cancel_order(self, order_id: str) -> bool:
        """Cancela una orden activa por su ID."""
        if self.mode == "SIMULATION":
            logger.info(f"[SIM] ❌ Orden simulada {order_id} cancelada")
            return True

        try:
            self.client.cancel_order(symbol=self.pair, orderId=order_id)
            logger.info(f"[REAL] ❌ Orden #{order_id} cancelada en Binance")
            return True
        except BinanceAPIException as e:
            logger.error(f"❌ Error cancelando orden {order_id}: {e}")
            return False

    def cancel_all_orders(self) -> bool:
        """Cancela TODAS las órdenes abiertas del par (Emergency Stop)."""
        if self.mode == "SIMULATION":
            logger.warning("[SIM] 🚨 Emergency Stop: todas las órdenes simuladas canceladas")
            return True

        try:
            self.client.cancel_open_orders(symbol=self.pair)
            logger.warning(f"[REAL] 🚨 Emergency Stop: todas las órdenes de {self.pair} canceladas")
            return True
        except BinanceAPIException as e:
            logger.error(f"❌ Error en Emergency Stop: {e}")
            return False

    def get_open_orders(self) -> list:
        """Lista todas las órdenes abiertas del par."""
        if self.mode == "SIMULATION":
            return []  # El engine lleva el registro de órdenes simuladas

        try:
            return self.client.get_open_orders(symbol=self.pair)
        except BinanceAPIException as e:
            logger.error(f"❌ Error obteniendo órdenes abiertas: {e}")
            return []

    def get_order_status(self, order_id: str) -> Optional[str]:
        """Consulta el estado de una orden: NEW, PARTIALLY_FILLED, FILLED, CANCELED."""
        if self.mode == "SIMULATION":
            return "NEW"  # En simulación el engine controla el estado

        try:
            order = self.client.get_order(symbol=self.pair, orderId=order_id)
            return order.get("status")
        except BinanceAPIException as e:
            logger.error(f"❌ Error consultando orden {order_id}: {e}")
            return None

    def get_exchange_info(self) -> dict:
        """Obtiene info del par (lot size, min notional, step size, etc.)."""
        try:
            info = self.client.get_symbol_info(self.pair)
            filters = {f["filterType"]: f for f in info["filters"]}
            return {
                "min_qty": float(filters.get("LOT_SIZE", {}).get("minQty", 0.00001)),
                "step_size": float(filters.get("LOT_SIZE", {}).get("stepSize", 0.00001)),
                "min_notional": float(filters.get("MIN_NOTIONAL", {}).get("minNotional", 10)),
                "price_precision": info.get("quotePrecision", 2),
                "qty_precision": info.get("baseAssetPrecision", 5),
            }
        except Exception as e:
            logger.error(f"❌ Error obteniendo info del exchange: {e}")
            return {"min_qty": 0.00001, "step_size": 0.00001, "min_notional": 10}

    def set_mode(self, mode: str):
        """Cambia el modo de operación en caliente."""
        self.mode = mode
        logger.warning(f"⚡ Modo cambiado a: {mode}")
