# 01_PROJECT_PRD - Binance Grid Trading Bot

## 1. Visión General
El objetivo es desarrollar un bot de trading automatizado que ejecute una estrategia de **Grid Trading** en el exchange **Binance**. El bot debe ser resiliente, seguro y proporcionar una interfaz de monitoreo en tiempo real.

## 2. Objetivos del Producto
*   **Funcionalidad Core**: Ejecutar compras y ventas automáticas dentro de un rango de precios (Grid) para capturar la volatilidad.
*   **Conectividad**: Integración estable con Binance API (REST + WebSockets).
*   **Gestión de Riesgos**: Implementar mecanismos de protección (Stop Loss, Circuit Breaker, validación de saldo).
*   **Dashboard**: Interfaz web para visualizar el estado del bot, balance, P&L y logs de ejecución.
*   **Mantenibilidad**: Código modular y documentado para permitir actualizaciones por otros agentes o humanos.

## 3. Especificaciones Técnicas
*   **Lenguaje**: Python 3.10+
*   **Librería Exchange**: `python-binance`
*   **Backend API**: FastAPI
*   **Base de Datos**: SQLite (para persistencia de órdenes y logs)
*   **Frontend**: HTML/JS Vanilla con WebSockets para actualizaciones en vivo.

## 4. Estrategia de Trading (Grid)
*   **Par de Trading**: Configurable (ej. BTC/USDT).
*   **Rango de Grid**: Precio superior e inferior definidos por el usuario.
*   **Niveles de Grid**: Cantidad de órdenes de compra/venta distribuidas en el rango.
*   **Modo de Operación**:
    *   **Simulación (Paper Trading)**: Ejecución sin capital real.
    *   **Real**: Operaciones en la cuenta de Binance.

## 5. Requisitos de Seguridad
*   **Gestión de Credenciales**: Uso estricto de variables de entorno (`.env`).
*   **Validación de IP**: Bloqueo de ejecución si la IP no está permitida (opcional/configurable).
*   **Failsafe**: Botón de pánico (Kill Switch) para cerrar todas las posiciones y cancelar órdenes.

## 6. Roadmap Inicial
1.  [ ] Definición de estructura y documentación base.
2.  [ ] Configuración de conexión con Binance API.
3.  [ ] Implementación del motor de Grid Trading (Lógica de órdenes).
4.  [ ] Desarrollo del Dashboard de monitoreo.
5.  [ ] Pruebas en modo simulación.
6.  [ ] Despliegue en producción.
