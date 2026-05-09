"""
strategy.py
===========
Calculadora del grid: niveles de precio, tamaño de posición por nivel,
y estimación de ganancia proyectada.
"""
import math
import logging

logger = logging.getLogger("GridStrategy")


class GridCalculator:
    """
    Calcula la configuración óptima del grid dado:
    - Rango de precio (min, max)
    - Número de niveles
    - Capital disponible en USDT
    """

    def __init__(self, lower: float, upper: float, levels: int, capital: float, pair: str = "BTCUSDT", grid_type: str = "arithmetic"):
        if lower >= upper:
            raise ValueError("El precio mínimo debe ser menor que el máximo")
        if levels < 2:
            raise ValueError("Deben existir al menos 2 niveles")
        if capital <= 0:
            raise ValueError("El capital debe ser positivo")

        self.lower = lower
        self.upper = upper
        self.levels = levels
        self.capital = capital
        self.pair = pair
        self.grid_type = grid_type

        if self.grid_type == "geometric":
            # Ratio para grid geométrico: P_n = P_0 * (1 + r)^n
            # (upper/lower) = (1+r)^levels => 1+r = (upper/lower)^(1/levels)
            self.ratio = (upper / lower) ** (1 / levels)
            self.step_pct = (self.ratio - 1) * 100 # Porcentaje
            self.step_val = None
        elif self.grid_type == "fibonacci":
            FIB_RATIOS = [0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
            self._fib_ratios = []
            for i in range(self.levels + 1):
                pos = i * (len(FIB_RATIOS) - 1) / self.levels
                idx1 = int(math.floor(pos))
                idx2 = int(math.ceil(pos))
                if idx1 == idx2:
                    self._fib_ratios.append(FIB_RATIOS[idx1])
                else:
                    weight = pos - idx1
                    val = FIB_RATIOS[idx1] * (1 - weight) + FIB_RATIOS[idx2] * weight
                    self._fib_ratios.append(val)
            self.step_val = (upper - lower) / levels # Valor promedio para compatibilidad
            self.step_pct = (self.step_val / lower) * 100
            self.ratio = None
        else:
            # Espaciado entre niveles (aritmético)
            self.step_val = (upper - lower) / levels
            self.step_pct = (self.step_val / lower) * 100
            self.ratio = None

        logger.info(
            f"Grid {self.grid_type} configurado: ${lower:,.0f} → ${upper:,.0f} | "
            f"{levels} niveles | Paso: {'{:.2f}%'.format(self.step_pct) if self.grid_type == 'geometric' else '${:,.2f}'.format(self.step_val)} | Capital: ${capital:.2f} USDT"
        )

    @property
    def usdt_per_level(self) -> float:
        """Cuánto USDT se invierte en cada nivel de compra."""
        return self.capital / self.levels

    def get_price_levels(self) -> list[float]:
        """Retorna la lista de precios para cada nivel del grid, de menor a mayor."""
        if self.grid_type == "geometric":
            return [round(self.lower * (self.ratio ** i), 2) for i in range(self.levels + 1)]
        elif self.grid_type == "fibonacci":
            return [round(self.lower + r * (self.upper - self.lower), 2) for r in self._fib_ratios]
        return [round(self.lower + i * self.step_val, 2) for i in range(self.levels + 1)]

    def _get_level_index(self, price: float) -> int:
        levels = self.get_price_levels()
        for i, p in enumerate(levels):
            if math.isclose(p, price, rel_tol=1e-5):
                return i
        return min(range(len(levels)), key=lambda i: abs(levels[i] - price))

    def get_next_higher_price(self, price: float) -> float:
        """Calcula el siguiente nivel de precio por encima."""
        if self.grid_type == "geometric":
            return round(price * self.ratio, 2)
        elif self.grid_type == "fibonacci":
            idx = self._get_level_index(price)
            levels = self.get_price_levels()
            if idx + 1 < len(levels):
                return levels[idx + 1]
            return round(price * 1.05, 2) # fallback
        return round(price + self.step_val, 2)

    def get_next_lower_price(self, price: float) -> float:
        """Calcula el siguiente nivel de precio por debajo."""
        if self.grid_type == "geometric":
            return round(price / self.ratio, 2)
        elif self.grid_type == "fibonacci":
            idx = self._get_level_index(price)
            levels = self.get_price_levels()
            if idx > 0:
                return levels[idx - 1]
            return round(price * 0.95, 2) # fallback
        return round(price - self.step_val, 2)

    def get_quantity_at_price(self, price: float) -> float:
        """Cuánto BTC se compra en un nivel dado su precio."""
        return round(self.usdt_per_level / price, 6)

    def get_spread_pct(self) -> float:
        """Porcentaje de ganancia bruta por ciclo completo (compra + venta)."""
        return round(self.step_pct, 4)

    def estimate_daily_profit(self, cycles_per_day: float = 5.0) -> dict:
        """
        Estimación de ganancia diaria basada en ciclos esperados.
        Un ciclo = una compra ejecutada + una venta ejecutada en el siguiente nivel.
        """
        if self.grid_type == "geometric":
            # En geométrica, cada ciclo gana (Ratio - 1) * Capital_en_ese_nivel
            profit_per_cycle = (self.ratio - 1) * self.usdt_per_level
        elif self.grid_type == "fibonacci":
            # Usar un paso promedio conservador para estimaciones
            avg_step = self.step_val
            profit_per_cycle = avg_step * self.get_quantity_at_price(self.lower + (self.upper - self.lower)/2)
        else:
            profit_per_cycle = self.step_val * self.get_quantity_at_price(self.lower)
            
        daily_profit = profit_per_cycle * cycles_per_day
        daily_pct = (daily_profit / self.capital) * 100

        return {
            "profit_per_cycle_usdt": round(profit_per_cycle, 4),
            "estimated_cycles_per_day": cycles_per_day,
            "estimated_daily_profit_usdt": round(daily_profit, 4),
            "estimated_daily_pct": round(daily_pct, 4),
            "estimated_monthly_pct": round(daily_pct * 30, 2),
        }

    def build_grid_summary(self, current_price: float) -> dict:
        """Construye el resumen completo del grid para mostrar en el dashboard."""
        levels = self.get_price_levels()
        buy_levels = [p for p in levels if p < current_price]
        sell_levels = [p for p in levels if p > current_price]

        return {
            "pair": self.pair,
            "lower": self.lower,
            "upper": self.upper,
            "levels": self.levels,
            "grid_type": self.grid_type,
            "step": round(self.step_pct if self.grid_type == "geometric" else self.step_val, 2),
            "capital": self.capital,
            "usdt_per_level": round(self.usdt_per_level, 4),
            "spread_pct": self.get_spread_pct(),
            "current_price": current_price,
            "buy_orders_pending": len(buy_levels),
            "sell_orders_pending": len(sell_levels),
            "all_levels": [
                {
                    "price": p,
                    "side": "BUY" if p < current_price else "SELL",
                    "quantity": self.get_quantity_at_price(p),
                    "usdt_value": round(self.usdt_per_level, 2),
                }
                for p in levels
            ],
            "projections": self.estimate_daily_profit(),
        }

    def is_price_in_range(self, price: float) -> bool:
        """Verifica si el precio actual está dentro del rango del grid."""
        return self.lower <= price <= self.upper
