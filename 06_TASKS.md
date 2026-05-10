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

## Fase 7: Seguridad Avanzada y Hardening 🔐
- [ ] Implementar **Autenticación de Dos Factores (2FA)** mediante TOTP (Google Authenticator).
- [ ] Implementar sistema de **Refresh Tokens** para sesiones persistentes seguras.
- [ ] Añadir lógica de **Bloqueo de Cuenta** tras N intentos fallidos de login (Anti-Brute Force).
- [ ] Migrar almacenamiento de JWT en el Frontend a **HttpOnly Cookies** para mitigar XSS.
- [ ] Implementar **Password Complexity Validator** (requisitos de símbolos, números y mayúsculas).

---

## Bitácora de Estado Actual
* **Motor**: Operativo en modo `SIMULATION` y `REAL`. Optimizado con WebSockets directos y recuperación de órdenes.
* **API/Persistencia**: WebSockets con Broadcaster y protección JWT implementados.
* **UI**: Dashboard reactivo por WebSockets.
* **Siguiente Paso Crítico**: Cerrar el ciclo actual y planificar Fase 7 (Seguridad Avanzada) si se requiere.
