# 08_CHANGELOG - Registro de Cambios

## [2026-11-13] - Auditoría de seguridad: correcciones

### Seguridad

- **Contraseña admin (C1):** se unificó la variable a `ADMIN_PASSWORD`. Sin valor válido (o con `admin123`) se genera una aleatoria guardada en `backend/admin_initial_password.txt` (permisos 600, ignorado por git, se borra al cambiarla); no se imprime en los logs. Se quitó `admin/admin123` del README.
- **Cambio de contraseña obligatorio (C1):** el servidor responde 403 a todo salvo logout y change_password mientras `must_change_password` sea True (incluido el WebSocket). El dashboard tiene un modal para cambiarla. Los usuarios creados por el admin también deben cambiarla al entrar.
- **Login (C1):** rate limiting real con slowapi (5/min y 30/h por IP) y bcrypt contra hash falso cuando el usuario no existe.
- **SECRET_KEY (C2):** el servidor no arranca si es el placeholder de la plantilla o tiene menos de 32 bytes. `deploy_gcp.sh` genera una al crear el `.env`.
- **Roles (A1):** start, stop y emergency-stop exigen operator o admin; `/api/mode` solo admin.
- **Validación (A2/A3/M4):** límites en capital, niveles (máx. 200), precios y SL/TP; `grid_type`, modo y rol con listas cerradas; whitelist de pares (`ALLOWED_PAIRS`); `/api/grid/preview` exige login; `/api/activity` con módulos/severidad permitidos y largo máximo; usuarios con nombre validado y contraseña de 8 a 72 bytes.
- **Errores y docs (M5):** ya no se devuelve `str(e)` al cliente (se registra en el log) y `/docs`, `/redoc` y `/openapi.json` quedan apagados salvo `ENVIRONMENT=development`. Se corrigió que los 400 de SL/TP salían como 500.
- **CORS (M1):** sin `*`; solo los orígenes de `ALLOWED_ORIGINS` (vacío = mismo origen).
- **Dependencias (M2/M3):** `python-multipart` 0.0.27 → 0.0.31; el gráfico carga una copia local de lightweight-charts 4.2.1 en vez de unpkg.
- **Repo (B3):** se dejaron de versionar los `__pycache__`.
- **Despliegue (A4):** docs y script arrancan uvicorn en `127.0.0.1` y documentan reverse proxy con TLS.

## [2026-05-30] - Educación UX y Tooltips (Guía para No-Traders)

### Añadido

- **Tooltips Educativos:** Se incorporaron tooltips interactivos con íconos informativos en todos los campos de configuración (Precio Mínimo/Máximo, Niveles, Capital, Tipo de Grid, Stop Loss, Take Profit) para explicar cada parámetro a usuarios sin experiencia previa.
- **Guía del Sistema Ampliada:** Se expandió el modal de "Guía y Reglas del Sistema" incluyendo una analogía sencilla (El Supermercado) y una explicación detallada de los tipos de Grid (Aritmético, Geométrico, Fibonacci) y sus riesgos asociados, basado en `TRADING_PARA_TODOS.md`.

### Corregido

- **Recorte de Tooltips (Bug de glassmorphism):** Se solucionó un problema en navegadores WebKit/Chrome donde el `backdrop-filter` combinado con `border-radius` recortaba visualmente los tooltips de las tarjetas de métricas. Se aisló el filtro en un pseudo-elemento `::after`.
- **Responsive Design (Móvil):** Se corrigió la disposición de los botones en el encabezado (ahora usan `flex-wrap`), se optimizaron las leyendas del gráfico para que no se superpongan en pantallas pequeñas, y se previno el desbordamiento de las etiquetas en el formulario de configuración. Adicionalmente se ajustó la adaptabilidad del Modal de "Guía y Reglas" para un centrado y espaciado correcto en pantallas pequeñas.

## [2026-05-30] - UX Premium y Monitoreo de Pérdidas

### Añadido

- **Métrica de Pérdida Flotante (Unrealized Loss):** Se implementó el cálculo en tiempo real de la desvalorización de las compras abiertas (`floating_pnl_usdt`) en el backend.
- **Dashboard UI:** Nueva tarjeta explícita de "Pérdida Flotante" con tooltip explicativo en la grilla principal.
- **UX Premium en Login:** Se agregó un spinner CSS elegante y deshabilitado temporal del botón durante el inicio de sesión para mejorar el feedback visual.
- **Guía y Reglas del Sistema:** Nuevo botón interactivo en la cabecera que abre un modal explicativo sobre el funcionamiento del bot y sus métricas clave.

### Modificado

- **Design Engineering:** Limpieza de interfaz eliminando emojis por SVG, mejora de legibilidad en fila CANCELLED, animaciones fluidas con transform-origin para tooltips, y mejoras en "Zero States" (Heatmap y valores en $0.00).

## [2026-05-11] - Documentación y Configuración

### Añadido

- **Guía de Configuración Inicial:** Se agregó la sección "Paso 0: Configuración Inicial (Variables de Entorno)" en `INSTRUCCIONES_SERVIDOR.md` para evitar errores por falta de `SECRET_KEY` en el despliegue.

## [2026-05-09] - Seguridad Avanzada, Estabilidad y Compatibilidad

### Añadido

- **Protección JWT en WebSockets:** El endpoint `/api/ws/status` ahora requiere autenticación mediante token JWT pasado por query params.
- **Broadcaster de Estado:** Implementación de `ConnectionManager` para centralizar el envío de estado a múltiples clientes suscritos al WebSocket, reduciendo la carga de base de datos a una consulta por segundo en total.
- **Recuperación de Órdenes:** Lógica en `GridEngine` para reponer órdenes canceladas o rechazadas en Binance, manteniendo la integridad de la malla (grid).

### Cambios

- **WebSocket Nativo de Binance:** Reemplazo de `ThreadedWebsocketManager` de `python-binance` por una implementación propia usando la librería `websockets` en un hilo independiente, solucionando incompatibilidades con Python 3.14.

### Corregido

- **Error de Columna en DB:** Eliminación de `grid_bot.db` para forzar la recreación del esquema con las columnas `session_profit_usdt` y `session_cycles`.
- **Import de Binance:** Corrección del import de `ThreadedWebsocketManager` en `exchange_client.py` que causaba `ModuleNotFoundError`.

## [2026-05-04] - Optimización de Rendimiento y Habilidades de Agente

### Añadido

- **Optimización de API (Batching):** Reducción masiva de llamadas a la API de Binance en modo REAL. Se pasó de una verificación individual por cada orden abierta a una única consulta por lotes (`get_open_orders`) por cada tick. Esto reduce el tráfico de red hasta en un 99% para grids de 100 niveles.
- **Habilidades de Agente:** Integración del sistema de "Skills" en el proyecto. Adición de la habilidad `python-performance-optimization` para auditoría y mejora continua del código.
- **Suite de Pruebas de Rendimiento:** Creación de scripts de perfilado (`cProfile`) y verificación de API en el directorio de desarrollo para validar optimizaciones futuras.
- **Mejora Visual de Órdenes:** Implementación de atenuación visual (`opacity` y `grayscale`) para las órdenes completadas (`FILLED`) en el dashboard. Esto permite al usuario distinguir rápidamente las operaciones históricas de las activas, mejorando la claridad operativa.

### Cambios

- **Refactorización de GridEngine:** Limpieza del método `_tick` para manejar eficientemente los estados `FILLED` basados en la ausencia de órdenes en el exchange. Separación de lógica de simulación en `_check_if_filled_sim`.

## [2026-05-03] - Despliegue en GCP, Resiliencia y Responsive

### Añadido

- **Resiliencia (Auto-Resume):** Implementación de lógica de recuperación automática en `GridEngine`. El bot ahora reanuda su estado y estrategia tras un reinicio del servidor.
- **Validación de Seguridad:** Bloqueo de inicio de estrategia si los niveles de Stop Loss o Take Profit son inválidos respecto al precio actual.
- **Guía de Servidor:** Creación de `INSTRUCCIONES_SERVIDOR.md` con manual detallado para gestión en Linux (GCP) y Windows.
- **Dashboard Responsive:** Adaptación completa de la UI para dispositivos móviles y tablets mediante Media Queries en el CSS de `index.html`.

### Corregido

- **UnboundLocalError:** Corrección de bug en el endpoint de inicio que causaba caída del servidor al validar el estado.
- **Persistencia de Estado:** Asegurada la sincronización entre el objeto `engine` en memoria y la tabla `bot_state` en disco tras reloads.

## [2026-05-02] - Mejoras de Rentabilidad y Gestión de Riesgo

### Añadido

- **Grid Geométrico:** Implementación de cálculo de niveles mediante progresión geométrica (distancia porcentual constante) en `strategy.py`.
- **Protección de Capital:** Incorporación de lógica de **Stop Loss** y **Take Profit** en el motor `GridEngine`, con cierre automático de operaciones.
- **Campos de Configuración:** Nuevas columnas en la tabla `grid_config` para persistir el tipo de grid y niveles de salida.
- **UI Avanzada:** Selector de tipo de grid y entradas para SL/TP en el dashboard. Actualización del visualizador de niveles para soportar ambos modos.
- **Documentación de Estrategia:** Creación de `ESTRATEGIAS_RENTABILIDAD.md` con guías para optimizar el bot.

### Cambios

- **Actualización de API:** El endpoint `/api/grid/start` ahora procesa los nuevos parámetros de riesgo y estrategia.
- **Reset de DB:** Se requirió la eliminación manual de `grid_bot.db` para aplicar el nuevo esquema de base de datos.

## [2026-05-01] - Bugfix y Mejora UX Premium

### Corregido

- **IndentationError en GridEngine**: Se restauró la llamada a `logger.info(` en `grid_engine.py` (línea 272) que causaba el fallo de arranque de `uvicorn`.

### Añadido

- **Rediseño UI Premium**: Actualización profunda de `index.html` con estética Glassmorphism avanzada, paleta de colores HSL vibrante y mejores sombras.
- **Optimización de Gráficos**: Mejora en la disposición de leyendas y etiquetas de precios para evitar solapamientos.
- **Mejoras de Visualización**: Nuevos indicadores laterales en tarjetas de estadísticas y barras de calor con gradientes dinámicos.
- **Tabla de Órdenes Pro**: Implementación de resaltado de filas basado en el estado (`OPEN`, `FILLED`, `CANCELLED`) y nuevos badges de estado para una mejor diferenciación visual.
- **Reset de Historial**: Se realizó una limpieza total de la base de datos (órdenes, analíticas y contadores de ganancia) para iniciar un nuevo ciclo de trading desde cero.

## [2026-04-30] - Refactorización de Documentación a la Realidad

### Cambios Mayores

- **Limpieza de Sobre-ingeniería:** Se actualizaron `01_PROJECT_PRD.md`, `02_SDD.md`, `03_SYSTEM_SPEC.md`, `04_DATA_MODEL.md` y `05_ARCHITECTURE.md`.
- Se eliminaron conceptos irreales introducidos como sugerencias futuras por ChatGPT (tales como arquitecturas complejas de capas DDD, servicios de reconciliación asíncronos y 8 tablas innecesarias en base de datos).
- Se documentó la realidad del código (`api/`, `bot/`, `db/`) y las 4 tablas funcionales en SQLAlchemy.
- Las ideas de expansión futuras fueron movidas explícitamente a secciones de "Roadmap" para no ensuciar la documentación del MVP actual.

## [1.1.0] - 2026-04-30

### Añadido

- **Panel de Analíticas Avanzadas**: Implementación de Curva de Patrimonio (Equity), Rendimiento Diario (Histograma) y Mapa de Calor de niveles.
- **Persistencia de Patrimonio**: Nueva tabla `EquitySnapshot` para rastrear el balance histórico.
- **UX Pro**: Animación de "latido" (heartbeat) en el indicador de estado y badges de P&L porcentual (%).
- **Educación Visual**: Tooltip interactivo ("?") explicando el ciclo de ganancia (Gatillo).
- **Leyendas en Gráfica**: Cuadro explicativo de colores (Compra, Venta, Precio Actual).

### Corregido

- **Error 422 en API**: Se corrigió un fallo en `apiFetch` que sobrescribía cabeceras y perdía el `Content-Type: application/json`.
- **Renderizado de Gráfica**: Solucionado error `addCandlestickSeries is not a function` fijando la versión de Lightweight Charts a la 4.2.1.
- **Foto Inicial**: El bot ahora toma una captura de capital al iniciar para evitar gráficas vacías.

## [1.0.1] - 2026-05-15

### Added

- Contador de tiempo de ejecución (días/horas/minutos) desde el inicio de la estrategia.
- Inclusión de `started_at` en el estado del bot (Backend & Frontend).
- Visualización de "Días de Ejecución" en el dashboard.

## [1.0.0] - 2026-05-14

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
