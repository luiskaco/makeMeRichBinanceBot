# 03_SYSTEM_SPEC - Especificaciones del Sistema

## 1. Arquitectura del Sistema
El bot se divide en tres componentes principales dentro del directorio `backend/`:

### A. Motor de Trading (`bot/`)
*   **`engine.py`**: El bucle principal que monitorea el precio de Binance y gestiona las órdenes de compra/venta del grid.
*   **`binance_client.py`**: Wrapper sobre `python-binance` para gestionar la autenticación y llamadas a la API.
*   **`grid_logic.py`**: Módulo encargado de calcular los niveles de precio, el tamaño de las órdenes y la equidistancia del grid.

### B. API de Control (`api/`)
*   **`main.py`**: Servidor FastAPI que expone endpoints para:
    *   Consultar el estado del bot.
    *   Modificar parámetros del grid en caliente.
    *   Activar el Kill Switch.
*   **WebSockets**: Stream en tiempo real para enviar actualizaciones de precio y órdenes ejecutadas al frontend.

### C. Persistencia (`db/`)
*   **`models.py`**: Definiciones de tablas (SQLAlchemy) para:
    *   `GridConfig`: Configuración actual.
    *   `Orders`: Historial de órdenes ejecutadas.
    *   `AuditLogs`: Registro de eventos críticos del sistema.

## 2. Flujo de Datos
1.  El bot arranca y lee las credenciales del `.env`.
2.  Sincroniza el balance actual de USDT y BTC desde Binance.
3.  Calcula los niveles del grid según la configuración en DB.
4.  Entra en un bucle de monitoreo vía WebSockets de Binance para reaccionar al precio.
5.  Cuando se ejecuta una orden, se registra en DB y se notifica al dashboard.

## 3. Endpoints Principales (REST)
*   `GET /api/status`: Estado actual del grid y P&L.
*   `POST /api/config`: Actualizar rango de precios o niveles.
*   `POST /api/action/stop`: Detener el bot y cancelar órdenes abiertas.
