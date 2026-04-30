# 04_DATA_MODEL - Modelo de Datos

## 1. Esquema de Base de Datos
Se utiliza **SQLite** para la persistencia local debido a su ligereza y facilidad de despliegue.

### 1.1. Tabla: `GridConfig`
Almacena la configuración activa y el historial de configuraciones del bot.
| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer (PK) | Identificador único. |
| `pair` | String | Par de trading (ej. BTCUSDT). |
| `lower_price` | Float | Precio inferior del grid. |
| `upper_price` | Float | Precio superior del grid. |
| `levels` | Integer | Número de niveles. |
| `capital_usdt` | Float | Capital total asignado. |
| `is_active` | Boolean | Indica si es la configuración actual. |
| `created_at` | DateTime | Fecha de creación. |

### 1.2. Tabla: `GridOrder`
Registro de todas las órdenes generadas por el motor.
| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer (PK) | Identificador único. |
| `exchange_order_id` | String | ID retornado por Binance. |
| `side` | String | BUY / SELL. |
| `price` | Float | Precio de la orden. |
| `quantity` | Float | Cantidad del activo base. |
| `status` | String | OPEN, FILLED, CANCELLED. |
| `cycle_profit_usdt` | Float | Ganancia generada por el cierre del ciclo. |
| `filled_at` | DateTime | Fecha de ejecución. |

### 1.3. Tabla: `BotState`
Mantiene el estado global del sistema en tiempo real.
| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `status` | String | RUNNING, IDLE, BLOCKED, etc. |
| `total_profit_usdt` | Float | Ganancia acumulada total. |
| `total_cycles` | Integer | Número de compras/ventas cerradas. |
| `current_price` | Float | Último precio de mercado conocido. |

## 2. Relaciones
*   Una `GridConfig` puede tener múltiples `GridOrder` asociadas.
*   El `BotState` es único y se actualiza en cada tick del motor.
