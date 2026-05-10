# 04_DATA_MODEL - Modelo de Datos

## 1. Principios
- Se utiliza SQLite para la persistencia local de datos en el MVP.
- **ORM**: Se usa SQLAlchemy para gestionar las transacciones y abstraer la lógica SQL.
- El modelo es ligero y consta únicamente de las 4 tablas necesarias para mantener el estado del bot tras reinicios.

## 2. Tablas Principales (`backend/db/models.py`)

### 2.1. `grid_config` (Configuración de Grid)
Mantiene la configuración actual con la que está operando el motor. Solo debe existir 1 registro activo a la vez.

| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer PK | Identificador único. |
| `pair` | String | Símbolo Binance, ej. `BTCUSDT`. |
| `lower_price` | Float | Precio inferior del rango de grid. |
| `upper_price` | Float | Precio superior del rango de grid. |
| `levels` | Integer | Número de niveles del grid. |
| `capital_usdt` | Float | Capital asignado para el grid. |
| `is_active` | Boolean | Determina si esta configuración es la que está corriendo actualmente. |
| `mode` | String | `SIMULATION` o `REAL`. |
| `grid_type` | String | `arithmetic` o `geometric`. |
| `stop_loss_price` | Float Nullable | Precio de salida por seguridad. |
| `take_profit_price` | Float Nullable | Precio de salida por objetivo de ganancia. |
| `created_at` | DateTime UTC | Creación. |
| `updated_at` | DateTime UTC | Última modificación. |

### 2.2. `grid_orders` (Órdenes del Grid)
Registro de cada orden calculada o enviada a la API de Binance.
Una orden puede estar: PENDING (no colocada), OPEN (en Binance), FILLED, CANCELLED.

| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer PK | Identificador interno. |
| `grid_config_id` | Integer | Referencia al `grid_config`. |
| `exchange_order_id` | String Nullable | ID retornado por Binance (Null en SIMULATION). |
| `level_index` | Integer | Índice del nivel del grid (0 = más bajo). |
| `side` | String | `BUY` o `SELL`. |
| `price` | Float | Precio límite de la orden. |
| `quantity` | Float | Cantidad del activo base (ej. BTC). |
| `usdt_value` | Float | Valor nocional en USDT de la operación. |
| `status` | String | `OPEN`, `FILLED`, `CANCELLED`. |
| `is_simulated` | Boolean | Indica si la orden solo vive en simulación. |
| `cycle_profit_usdt` | Float Nullable | P&L realizado en este ciclo cuando compra y venta se emparejan. |
| `paired_order_id` | Integer Nullable | ID del `GridOrder` opuesto que cierra el ciclo. |
| `created_at` | DateTime UTC | Fecha de creación de orden. |
| `filled_at` | DateTime UTC Nullable | Fecha en la que Binance llenó la orden. |

### 2.3. `bot_state` (Estado Global Singleton)
El estado global del bot, diseñado para ser un registro único ("singleton") de fila única en la tabla.

| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer PK | Identificador interno (usualmente 1). |
| `mode` | String | Modo global del bot (`SIMULATION` o `REAL`). |
| `status` | String | `IDLE`, `RUNNING`, `PAUSED`, `BLOCKED`. |
| `current_price` | Float Nullable| Último precio conocido por el bot. |
| `total_profit_usdt`| Float | Total P&L de todos los ciclos completados. |
| `total_cycles` | Integer | Número total de ciclos (Buy + Sell) cerrados. |
| `session_profit_usdt`| Float | P&L acumulado en la sesión actual. |
| `session_cycles` | Integer | Ciclos completados en la sesión actual. |
| `daily_profit_usdt`| Float | P&L realizado durante las últimas 24 hrs o reseteo diario. |
| `open_orders_count`| Integer | Contador de órdenes actuales marcadas como OPEN. |
| `last_tick_at` | DateTime UTC Nullable | Última vez que el bot procesó un precio/tick. |
| `started_at` | DateTime UTC Nullable | Cuándo el bot pasó a RUNNING por última vez. |
| `updated_at` | DateTime UTC | Actualización en base de datos. |

### 2.4. `bot_logs` (Registro de Eventos)
Guarda un historial de eventos del bot diseñado principalmente para ser consumido por el frontend y mostrar auditoría básica a los usuarios.

| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | Integer PK | Identificador. |
| `timestamp` | DateTime UTC | Momento del evento. |
| `level` | String | `INFO`, `WARNING`, `ERROR`. |
| `source` | String | Componente de origen (ej. `Bot`, `GridEngine`, `API`). |
| `message` | Text | Mensaje descriptivo para el log. |
