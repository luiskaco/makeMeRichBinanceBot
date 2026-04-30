# 08_CHANGELOG - Registro de Cambios

## [2026-04-30] - Inicialización del Proyecto
### Añadido
- Creación de documentación base del proyecto:
    - `01_PROJECT_PRD.md`: Requisitos y visión del producto.
    - `03_SYSTEM_SPEC.md`: Especificaciones técnicas y arquitectura.
    - `06_TASKS.md`: Seguimiento de tareas y roadmap.
    - `RULES.md`: Normas de desarrollo y persistencia.
- Definición de la estrategia inicial: Grid Trading en Binance para el par BTC/USDT.

### Decisiones
- Se opta por utilizar la librería `python-binance` por su madurez y soporte de WebSockets.
- Se establece una estructura modular en `backend/` para separar la lógica del bot, la API y la persistencia.
