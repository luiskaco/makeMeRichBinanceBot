# 01_PROJECT_PRD - Binance Grid Trading Bot

## 1. Visión General
Desarrollar un bot automatizado de **Grid Trading spot para Binance** que opere primero en modo simulación (SIMULATION) y posteriormente en modo real (REAL) bajo estrictos controles de riesgo.

El producto prioriza la simplicidad, la trazabilidad, y la facilidad de monitoreo a través de una arquitectura basada en FastAPI, Python, SQLAlchemy y un frontend ligero.

## 2. Objetivos del Producto
- Ejecutar una estrategia de grid trading configurable por par, rango, niveles y capital asignado.
- Operar en dos modos: `SIMULATION` (Paper Trading) y `REAL`.
- Proveer un dashboard local web para visualizar el estado, P&L, órdenes abiertas, eventos y ejecutar acciones de control (iniciar, detener, panic button).
- Registrar de forma persistente la configuración, el estado y el registro de órdenes usando SQLite.

## 3. Alcance Inicial
### Incluido
- Trading spot en Binance (par BTCUSDT por defecto, configurable).
- Un par activo por instancia en la versión inicial.
- Órdenes limit para el grid.
- Simulación determinista de órdenes (`SIMULATION`).
- Dashboard web local servido desde FastAPI.
- Persistencia de estados y logs en SQLite mediante SQLAlchemy.

### Fuera de Alcance Inicial
- Futures, margin trading o leverage.
- Múltiples exchanges (exclusivo de Binance).
- Trading Multi-par simultáneo en la misma instancia del bot.
- Aplicación móvil nativa.

## 4. Usuarios Objetivo
- Operador técnico que entiende los riesgos de trading automatizado.
- **Interfaz Neural Grid:** Dashboard interactivo con estética Glassmorphism, visualización de gráficos TradingView y feedback dinámico de órdenes.
- **Seguridad Robusta:** Sistema de autenticación JWT para proteger el acceso al bot cuando se despliegue en un VPS.
- **Visualización en Tiempo Real:** Gráficos que muestran las líneas de la red (grid) sobre el precio de mercado.

## 5. Modos de Operación
| Modo | Descripción | Requisito para habilitar |
| :--- | :--- | :--- |
| `SIMULATION` | Simula ejecuciones internamente basándose en el precio actual sin interactuar con Binance para colocar órdenes reales. | Disponible por defecto, sin riesgo de capital. |
| `REAL` | Opera con capital real en Binance Spot. | Confirmación explícita, API Keys configuradas y límites de riesgo validados. |

## 6. Estrategia de Trading (Grid Base)
- Par configurable (e.g., `BTCUSDT`).
- Rango inferior y superior definidos por el usuario.
- Niveles distribuidos en el rango.
- Capital asignado por configuración.
- Reposición de la orden opuesta después de un fill, registrando el ciclo completo para el cálculo de ganancias (P&L).

## 7. Requisitos de Riesgo Básicos
- Límite máximo de capital por bot.
- Kill switch (Emergency Stop): detener el motor inmediatamente cancelando operaciones activas.

## 8. Criterios de Aceptación MVP
- El bot puede correr en `SIMULATION` establemente.
- El dashboard muestra precio, estado, órdenes, proyecciones (preview) y P&L.
- El botón de "Emergency Stop" detiene el bot dejándolo en estado `BLOCKED` (o `IDLE`).
- Las acciones y configuraciones persisten si se reinicia el servidor.

## 9. Roadmap Futuro (Sugerencias Arquitectónicas Avanzadas)
*Las siguientes funcionalidades NO están implementadas en el MVP actual, pero se consideran críticas para escalar el bot a un nivel de producción institucional o de alto volumen.*

- **Servicio de Reconciliación Robusto:** Un sistema que compare de forma asíncrona la base de datos local contra Binance para detectar órdenes llenadas parciales, desincronizaciones por caídas de red o cancelaciones manuales externas.
- **Idempotencia Completa de Órdenes (`client_order_id`):** Generación de identificadores únicos locales inmutables para cada orden enviada a Binance para asegurar que un microcorte de red nunca duplique una orden de compra o venta.
- **Circuit Breaker Automatizado:** Congelar operaciones automáticamente si se detecta alta volatilidad, errores consecutivos de API o caídas libres del mercado que amenacen el capital.
- **Migración a WebSockets para el Dashboard:** Reemplazar el polling actual del frontend por WebSockets para una latencia de UI de cero milisegundos.
