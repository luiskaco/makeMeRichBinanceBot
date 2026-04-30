# 07_DECISIONS - Registro de Decisiones Arquitectónicas

Este documento registra las decisiones clave tomadas durante el desarrollo del proyecto y su justificación.

## [2026-04-30]
### DEC-001: Uso de SQLite para persistencia local
*   **Decisión**: Utilizar SQLite en lugar de una base de datos más robusta como PostgreSQL.
*   **Justificación**: El bot está diseñado para correr localmente o en servidores ligeros. SQLite ofrece latencia mínima para operaciones locales y elimina la complejidad de gestionar un servidor de base de datos externo.

### DEC-002: Implementación de WebSockets para el Dashboard
*   **Decisión**: Usar WebSockets en lugar de polling HTTP.
*   **Justificación**: Para el trading, ver el precio y el estado de las órdenes en tiempo real es crítico. Los WebSockets reducen la carga del servidor y mejoran la experiencia del usuario.

### DEC-003: Librería python-binance
*   **Decisión**: Utilizar `python-binance` en lugar de llamadas `requests` manuales.
*   **Justificación**: Es una librería probada, maneja automáticamente la firma de transacciones y tiene un excelente soporte para los streams de WebSockets de Binance.
