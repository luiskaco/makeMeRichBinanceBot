# 02_SDD - Software Design Description

## 1. Introducción
Este documento describe el diseño de software del **Binance Grid Trading Bot**. La arquitectura está enfocada en un "monolito modular" simple y directo para operar localmente.

## 2. Principios de Diseño
- **Simplicidad:** Minimizar capas de abstracción innecesarias (no usar DDD complejo para un bot MVP).
- **Seguridad por defecto:** `SIMULATION` debe ser el modo inicial y por defecto.
- **Estado Explícito:** El estado global del bot (`BotState`) reside en la base de datos para sobrevivir reinicios.
- **Unicidad:** Solo un motor de Grid (Singleton) activo por instancia.

## 3. Restricciones y Stack Tecnológico
- Python 3.10+
- **Framework Web:** FastAPI (provee API REST y sirve el frontend estático).
- **Base de Datos:** SQLite con ORM SQLAlchemy.
- **Cliente Exchange:** `python-binance` (para conexión con la API de Binance).
- **Frontend:** HTML, CSS, JS plano servido estáticamente.

## 4. Arquitectura Modular
El sistema se organiza en carpetas funcionales:

### 4.1. `api/` (Presentación / Control)
Maneja las peticiones HTTP del frontend.
- `main.py`: Inicializa FastAPI, las rutas REST, y el motor del bot.
- `auth.py`: Maneja autenticación básica si es requerida.

### 4.2. `bot/` (Core Trading Logic)
El corazón del bot. No debe depender de los endpoints de la API.
- `grid_engine.py`: El orquestador que maneja el ciclo de vida del bot (start, stop), monitorea Stop Loss / Take Profit, inyecta los niveles y simula operaciones.
- `strategy.py`: Lógica pura matemática. Soporta estrategias **Aritméticas** (distancia fija en $) y **Geométricas** (distancia porcentual constante).
- `state_machine.py`: Control de transiciones válidas.
- `exchange_client.py`: Wrapper sobre `python-binance` para abstraer operaciones en REAL vs SIMULATION.

### 4.3. `db/` (Persistencia)
Maneja el almacenamiento del estado usando SQLAlchemy.
- `database.py`: Conexión SQLite y configuración de la sesión.
- `models.py`: Definición de las 4 tablas principales (`GridConfig`, `GridOrder`, `BotLog`, `BotState`).

### 4.4. `frontend/` (Dashboard UI)
- `index.html`: Dashboard visual que interactúa vía polling HTTP con los endpoints en `api/`.

## 5. Máquina de Estados
El estado global del bot (`BotState`) se modela de forma sencilla:
- `IDLE`: Bot detenido o configurado, pero sin operar.
- `RUNNING`: Motor activo operando órdenes (simuladas o reales).
- `PAUSED`: Operaciones suspendidas momentáneamente (útil para intervenciones).
- `BLOCKED`: Estado de seguridad disparado por el "Emergency Stop" u otro error crítico.

## 6. Flujo de Datos Principal (Ciclo de Vida)
1. **Configuración:** Usuario configura parámetros vía UI (`/api/grid/start`).
2. **Cálculo:** `GridEngine` utiliza `GridCalculator` (`strategy.py`) para definir niveles.
3. **Persistencia Inicial:** Se guardan los niveles calculados en la DB.
4. **Ejecución de Mercado:** En modo `SIMULATION`, se simulan los precios y las ejecuciones. En modo `REAL`, `BinanceClient` ejecuta las órdenes a través de la API externa.
5. **Actualización UI:** El Frontend consulta periódicamente (`/api/status` y `/api/orders`) para refrescar la visualización.

## 7. Manejo de Errores y Concurrencia
- **FastAPI / Async:** El servidor maneja llamadas asíncronamente mientras el motor del bot puede ejecutar bucles en tareas de background controladas.
- **Cierres limpios:** Un contexto asíncrono (`lifespan` en FastAPI) garantiza que el bot se detenga correctamente si se baja el servidor.
