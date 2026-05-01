# 08_CHANGELOG - Registro de Cambios

## [2026-04-30] - Refactorización de Documentación a la Realidad
### Cambios Mayores
- **Limpieza de Sobre-ingeniería:** Se actualizaron `01_PROJECT_PRD.md`, `02_SDD.md`, `03_SYSTEM_SPEC.md`, `04_DATA_MODEL.md` y `05_ARCHITECTURE.md`.
- Se eliminaron conceptos irreales introducidos como sugerencias futuras por ChatGPT (tales como arquitecturas complejas de capas DDD, servicios de reconciliación asíncronos y 8 tablas innecesarias en base de datos).
- Se documentó la realidad del código (`api/`, `bot/`, `db/`) y las 4 tablas funcionales en SQLAlchemy.
- Las ideas de expansión futuras fueron movidas explícitamente a secciones de "Roadmap" para no ensuciar la documentación del MVP actual.

## [1.0.0] - 2026-05-01
### Added
- **Interfaz Neural Grid:** Rediseño completo bajo estética Glassmorphism/Premium.
- **Gráficos TradingView:** Integración de `lightweight-charts` para visualización de la red sobre el precio real.
- **Sistema de Autenticación:** Implementación de JWT y login para protección en VPS.
- **Auto-rango:** Botones inteligentes para sugerir precios basados en el mercado (±5%).
- **Guía para Principiantes:** Creación de `TRADING_PARA_TODOS.md`.
- **Documentación:** Creación de `README.md` y actualización de PRD.

### Fixed
- **Estabilidad de API:** Eliminación de dependencias rotas y corrección de carga de scripts locales.
- **Scroll de Órdenes:** Implementación de scroll interno para soportar hasta 100 órdenes visibles.

## [2026-04-30] - Inicialización del Proyecto
### Añadido
- Creación del esqueleto de directorios (`api/`, `bot/`, `db/`, `frontend/`).
- Definición de la estrategia inicial: Grid Trading en Binance spot.
- Se implementa `python-binance` para conexión y SQLite/SQLAlchemy para persistencia local.
- Se establece FastAPI como capa de control y presentación.
