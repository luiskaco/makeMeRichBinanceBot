# 06_TASKS - Seguimiento de Tareas

## Fase 1: Infraestructura y Documentación 🏗️
- [x] Crear documentación base realista (`PRD`, `SDD`, `SPEC`, `MODEL`, `ARCH`, `RULES`).
- [x] Limpiar documentación de propuestas complejas o sobre-ingeniería de IA.
- [x] Inicializar repositorio Git y configurar remote.
- [x] Configurar entorno virtual e instalar dependencias.
- [x] Actualizar `requirements.txt` con versiones compatibles para Python 3.10+.
- [x] Estructura inicial de carpetas en `backend/` (`bot`, `api`, `db`, `frontend`).
- [x] Actualizar `.env.example` con variables específicas de Binance.

## Fase 2: Conectividad y Datos 🔌
- [x] Implementar `BinanceClient` para autenticación y órdenes REST.
- [x] Script de prueba de conexión y balance en `scratch/test_binance_connection.py`.
- [x] Mover captura de datos de precio de Polling a WebSockets nativos de Binance para reducir latencia.

## Fase 3: Motor de Grid Trading ⚙️
- [x] Lógica de cálculo de niveles de Grid matemática (`strategy.py`).
- [x] Implementar `GridEngine` para gestión de órdenes y estado.
- [x] Integrar `SIMULATION` mode (Paper Trading interno) en el Engine.
- [x] Implementar sistema robusto de reconciliación contra discrepancias de estado por cortes de red.

## Fase 4: API y Dashboard 📊
- [x] Crear servidor FastAPI base (`api/main.py`) con endpoints críticos.
- [x] Endpoint `/api/grid/preview` para visualización antes de confirmar.
- [x] Endpoints para control de estados: Start, Stop, Emergency Stop.
- [x] Endpoint de `/api/status` completo para el frontend.
- [x] Diseñar Dashboard HTML/JS con visualización básica.
- [x] Migrar comunicación Frontend <-> Backend de Polling HTTP a WebSockets locales para latencia 0 en la UI.

## Fase 5: Persistencia y Riesgo 🛡️
- [x] Lógica de Kill Switch (Emergency Stop).
- [x] Definir modelos en SQLAlchemy SQLite (`db/models.py`).
- [x] Asegurar persistencia de estado y órdenes para sobrevivir reinicios (**Implementado Auto-Resume**).
- [x] Implementar validaciones de seguridad para SL/TP antes del arranque.
- [ ] Pruebas exhaustivas conectando al `REAL` mode de Binance con capital ultra-bajo.

## Fase 6: Despliegue y UX Final 🚀
- [x] Script de despliegue automatizado para GCP (`deploy_gcp.sh`).
- [x] Documentación completa para gestión de servidor y Windows.
- [x] Optimización de Responsive Design para monitoreo desde móviles.
- [x] Implementar contador de tiempo de ejecución (días/horas/minutos) en el dashboard.

## Fase 7: Seguridad Avanzada y Hardening 🔐
- [ ] Implementar **Autenticación de Dos Factores (2FA)** mediante TOTP (Google Authenticator).
- [ ] Implementar sistema de **Refresh Tokens** para sesiones persistentes seguras.
- [ ] Añadir lógica de **Bloqueo de Cuenta** tras N intentos fallidos de login (Anti-Brute Force).
- [ ] Migrar almacenamiento de JWT en el Frontend a **HttpOnly Cookies** para mitigar XSS.
- [ ] Implementar **Password Complexity Validator** (requisitos de símbolos, números y mayúsculas).

---

## Fase 8: Detección de Tendencia (Smart Grid) 📈

> **Objetivo:** Mejorar la rentabilidad del grid bot evitando operar en mercados con tendencia bajista pronunciada, donde el grid pierde dinero comprando en caída libre.

- [ ] Implementar módulo `trend_detector.py` en `backend/bot/` con lógica de análisis de tendencia.
  - [ ] Calcular EMA-50 y EMA-200 sobre datos de velas (`/api/v3/klines`) para detectar cruce de medias.
  - [ ] Calcular ADX (Average Directional Index) para medir fuerza de tendencia (umbral: ADX > 25 = tendencia fuerte).
  - [ ] Implementar indicador RSI en timeframe diario para detectar condiciones de sobreventa/sobrecompra extremas.
- [ ] Integrar `TrendDetector` en `GridEngine` para pausar el bot automáticamente.
  - [ ] Condición de pausa: precio debajo de EMA-200 AND ADX > 25 (tendencia bajista fuerte).
  - [ ] Condición de reanudación: precio retoma posición sobre EMA-50 por N velas consecutivas.
  - [ ] Respetar siempre el Stop Loss global aunque el bot esté "pausado".
- [ ] Agregar endpoint `/api/trend/status` en FastAPI para exponer el estado de la tendencia.
- [ ] Agregar sección "Trend Monitor" al Dashboard con semáforo visual (🟢 Lateral / 🟡 Tendencia Débil / 🔴 Tendencia Fuerte).
- [ ] Añadir parámetros configurables en el startup: `trend_detection_enabled`, `ema_fast`, `ema_slow`, `adx_threshold`.
- [ ] Backtest básico: comparar P&L del grid con/sin detección de tendencia usando datos históricos de Binance.

---

## Bitácora de Estado Actual
* **Motor**: Operativo en modo `SIMULATION` y `REAL`. Optimizado con WebSockets directos y recuperación de órdenes.
* **API/Persistencia**: WebSockets con Broadcaster y protección JWT implementados.
* **UI**: Dashboard reactivo por WebSockets.
* **Siguiente Paso Crítico**: Fase 7 (Seguridad Avanzada) o Fase 8 (Detección de Tendencia) según prioridad.

## Auditoría de Seguridad (2026-11-13) 🔐
- [x] C1, C2, A1–A4, M1–M5, B3 corregidos (ver `08_CHANGELOG.md`).
- [ ] Revisar tu `backend/.env`: `SECRET_KEY` de 32+ bytes aleatorios (si no, el servidor no arranca) y renombrar `ADMIN_DEFAULT_PASSWORD` → `ADMIN_PASSWORD` si la usabas.
- [ ] Rotar la contraseña de `admin` si alguna vez estuvo expuesta como `admin123` (el repo es público).
- [ ] Montar reverse proxy con TLS en el servidor y cerrar el puerto 8000 en el firewall.
- [ ] Añadir tests automáticos al repo (hoy no hay carpeta de tests; la verificación se hizo con un script fuera del repo).
- [ ] Revocar/regenerar tokens existentes: el JWT dura 24 h y no hay revocación por cambio de contraseña.
