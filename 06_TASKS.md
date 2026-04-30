# 06_TASKS - Seguimiento de Tareas

## Fase 1: Infraestructura y Documentación 🏗️
- [x] Crear documentación base (`01_PRD`, `02_SDD`, `03_SPEC`, `04_MODEL`, `05_ARCH`, `RULES`).
- [x] Inicializar repositorio Git y configurar remote.
- [ ] Configurar entorno virtual y `requirements.txt`.
- [ ] Actualizar `.env.example` con variables de Binance.
- [ ] Estructura inicial de carpetas en `backend/`.

## Fase 2: Conectividad y Datos 🔌
- [ ] Implementar `BinanceClient` para autenticación REST.
- [ ] Implementar WebSocket Manager para recibir precios en tiempo real.
- [ ] Script de prueba de conexión y balance.

## Fase 3: Motor de Grid Trading ⚙️
- [ ] Lógica de cálculo de niveles de Grid.
- [ ] Implementar `Engine` para gestión de órdenes automáticas.
- [ ] Manejo de errores y reconexión automática.
- [ ] Lógica de "Paper Trading" (Simulación).

## Fase 4: API y Dashboard 📊
- [ ] Crear servidor FastAPI base.
- [ ] Implementar WebSocket de comunicación Backend-Frontend.
- [ ] Diseñar Dashboard con visualización de Grid y P&L.

## Fase 5: Seguridad y Pulido 🛡️
- [ ] Implementar Kill Switch (Botón de pánico).
- [ ] Sistema de Auditoría y Logs persistentes.
- [ ] Pruebas finales en Testnet de Binance.
