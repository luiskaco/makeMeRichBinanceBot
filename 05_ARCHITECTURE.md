# 05_ARCHITECTURE - Arquitectura del Sistema

## 1. Vista General
El sistema está implementado como un monolito simple y directo para operar localmente. La arquitectura conecta una interfaz web sencilla con el motor de trading, apoyándose en SQLite para preservar el estado.

```mermaid
graph TD
    UI[Web Dashboard HTML/JS] <-->|REST API (Polling)| API[FastAPI / main.py]
    API -->|Analíticas| ANALYTICS[Analytics Logic]
    API --> ENGINE[Grid Engine]
    API --> DB[(SQLite / models.py)]
    ENGINE --> STRAT[Strategy / Calculator]
    ENGINE --> STATE[State Machine]
    ENGINE --> EX[BinanceClient Wrapper]
    EX <-->|python-binance| BINANCE[API Spot Binance]
    ENGINE --> DB
    ANALYTICS --> DB
```

## 2. Descripción de Componentes

### 2.1. FastAPI (`api/main.py`)
Es el punto de entrada principal.
- Sirve los archivos estáticos (`index.html`, etc.).
- Provee los endpoints REST (e.g., `/api/status`, `/api/grid/start`).
- **Analíticas**: Nuevo endpoint `/api/analytics` que agrega datos históricos de órdenes y patrimonio para visualización avanzada.
- Controla el ciclo de vida (startup/shutdown) del motor de trading y la conexión a base de datos.

### 2.2. Motor Core (`bot/`)
- **`grid_engine.py`**: Bucle principal. Evalúa las condiciones del mercado, maneja el modo de Simulación y dictamina cuándo ejecutar órdenes reales a través del cliente. Registra snapshots de patrimonio (`EquitySnapshot`) en cada operación.
- **`strategy.py`**: Clases puramente matemáticas. Calculan la distribución de los precios de los niveles, el capital por nivel y estiman el P&L bruto por ciclo.
- **`state_machine.py`**: Mantiene un registro consistente en memoria de los estados (`IDLE`, `RUNNING`, etc.) antes de volcarlos a SQLite.
- **`exchange_client.py`**: Interfaz unificada (`BinanceClient`) que sabe cuándo ejecutar una orden de prueba en memoria (SIMULATION) o llamar a la librería `python-binance` para ejecutar capital real.

### 2.3. Capa de Datos (`db/`)
Utiliza SQLAlchemy ORM sobre un archivo SQLite local (`bot.db`).
- Las lecturas (`GET /api/status`) y las escrituras críticas de operaciones convergen aquí.
- Funciona como fuente de verdad en caso de reinicios inesperados.

## 3. Modelo de Concurrencia
- **FastAPI Asíncrono**: `main.py` usa rutas síncronas/asíncronas delegando la carga al servidor `uvicorn`.
- El bot ejecuta su evaluación de mercado sin bloquear la capacidad de respuesta de la API HTTP. 

## 4. Despliegue Sugerido
Dado que el diseño es un MVP local:
- Entorno Virtual de Python local.
- Lanzamiento manual o mediante un script local (ej. `uvicorn api.main:app --reload`).
- Se debe asegurar tener acceso a un `.env` válido local en todo momento.

## 5. Decisiones Arquitectónicas Limitantes (Trade-offs)
| Limitante | Impacto |
| :--- | :--- |
| **SQLite Local** | Funciona perfecto para 1 usuario, no escala para cientos de bots en la nube simultáneos por el bloqueo de escritura. |
| **Polling HTTP** | El dashboard recarga la información cada pocos segundos; consume un ligero ancho de banda extra comparado con WebSockets pero simplifica inmensamente el código backend MVP. |
| **Monolito** | Las fallas catastróficas en el bot podrían tumbar la API de monitoreo si no se manejan excepciones a nivel del motor. |
