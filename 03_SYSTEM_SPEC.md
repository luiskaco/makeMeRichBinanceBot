# 03_SYSTEM_SPEC - Especificaciones del Sistema

## 1. Estructura de Directorios Real
```text
backend/
  api/
    __init__.py
    auth.py
    main.py
  bot/
    __init__.py
    exchange_client.py
    grid_engine.py
    state_machine.py
    strategy.py
  db/
    __init__.py
    database.py
    models.py
  frontend/
    index.html
  scratch/
    test_binance_connection.py
  .env
  .env.example
  requirements.txt
```

## 2. Configuración (Variables de Entorno)
Las variables de entorno mínimas se definen en `.env` (referencia `.env.example`):
- `BINANCE_API_KEY`: Llave pública de Binance.
- `BINANCE_API_SECRET`: Secreto de la API de Binance.
- `LOG_LEVEL`: Nivel de detalle de los logs (ej. `INFO`, `DEBUG`).

*Nota: La configuración de riesgo y capital se maneja dinámicamente vía UI e base de datos, no por `.env`.*

## 3. Endpoints (FastAPI)
Los siguientes son los endpoints reales disponibles en `backend/api/main.py`:

| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| GET | `/api/health` | Verifica si el servicio está levantado. |
| GET | `/api/status` | Devuelve el estado global del bot, configuración de grid activa, métricas (P&L, profit diario, ciclos) y precio actual. |
| POST | `/api/mode` | Cambia el modo entre `SIMULATION` y `REAL`. |
| GET | `/api/grid/preview` | Genera una vista previa de niveles. Soporta `grid_type` (arithmetic/geometric). |
| POST | `/api/grid/start` | Inicia el motor de grid trading. Recibe: rango, niveles, capital, `grid_type`, `stop_loss` y `take_profit`. |
| POST | `/api/grid/stop` | Detiene el motor del bot y cancela órdenes de forma segura. |
| POST | `/api/grid/emergency-stop` | Panic Button: Ejecuta un alto total e inmediato de todas las acciones del motor de trading. |
| GET | `/api/orders` | Retorna el listado de las últimas órdenes (abiertas y cerradas). |

## 4. Flujo de Arranque y Resiliencia
1. `main.py` levanta el servidor FastAPI.
2. Contexto asíncrono (`lifespan`): 
   - Se inicializa la base de datos (se crean tablas si no existen).
   - Se asegura la instancia global de `BotState`.
   - **Auto-Resume:** Se invoca `engine.resume()` para cargar la configuración activa desde la DB y reiniciar el hilo del motor si el bot estaba en modo `RUNNING`.
3. Se monta el router de la API y el directorio estático del frontend.
4. El Frontend hace polling de `/api/status` para renderizar el panel visual.

## 5. Observabilidad
Logging nativo de Python configurado desde `main.py`:
- Logs en consola estructurados con timestamp, nivel y nombre del componente.
- Eventos importantes del bot se guardan en la tabla `BotLog` de SQLite para presentarse visualmente en la UI del Dashboard.

## 6. Seguridad (Básica)
- Las claves de API de Binance se guardan exclusivamente en `.env` y no se suben al control de versiones.
- Implementación de middlewares CORS básicos en FastAPI para manejo de UI local.
