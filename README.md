# Binance Grid Trading Bot — Neural Grid 🤖📈

![Versión](https://img.shields.io/badge/version-1.0.0-blue)
![Licencia](https://img.shields.io/badge/license-MIT-green)
![Estado](https://img.shields.io/badge/status-MVP-orange)

Un bot de Grid Trading automatizado para Binance con una interfaz de usuario premium estilo **Neural Grid (Glassmorphism)**. Permite operar en rangos de precio configurables tanto en modo simulación como en el mercado real.

## ✨ Características Principales
- **Interfaz Neural Grid:** Dashboard de alta gama con estética Glassmorphism y modo oscuro.
- **Gráfico Interactivo:** Integración de TradingView Lightweight Charts para visualizar la red sobre el precio real.
- **Motor de Grid Dinámico:** Colocación automática de órdenes de compra y venta en niveles equidistantes.
- **Modos Duales:** Cambia instantáneamente entre `SIMULACIÓN` (dinero virtual) y `REAL` (Binance API).
- **Seguridad VPS:** Autenticación JWT integrada para proteger el acceso remoto.
- **Proyecciones en Tiempo Real:** Cálculo automático de ganancias estimadas por ciclo y diarias.

## 🛠️ Stack Tecnológico
- **Backend:** FastAPI (Python 3.10+)
- **Base de Datos:** SQLAlchemy + SQLite
- **Frontend:** Vanilla JS + CSS (Glassmorphism)
- **Gráficos:** TradingView Lightweight Charts
- **Exchange:** API de Binance (python-binance)

## 🚀 Inicio Rápido

1. **Requisitos:** Tener instalado Python 3.10 y un entorno virtual configurado.
2. **Variables de Entorno:** Copia el archivo `.env.example` a `.env` y completa tus credenciales.
3. **Instalación:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Ejecución:**
   ```bash
   cd backend
   python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
   ```
   Antes de arrancar, define en `.env` una `SECRET_KEY` aleatoria de al menos 32 bytes (el servidor no arranca sin ella).
5. **Acceso:** Entra a `http://localhost:8000`.
   - **Usuario:** `admin`
   - **Contraseña inicial:** la que pongas en `ADMIN_PASSWORD` del `.env`. Si la dejas vacía, se genera una aleatoria y se guarda en `backend/admin_initial_password.txt` (permisos 600; se borra al cambiarla).
   - En el primer login el sistema te obliga a cambiarla.

## 📂 Estructura del Proyecto
- `/backend/api`: Endpoints de FastAPI y lógica de autenticación.
- `/backend/bot`: El corazón del bot, motor de ejecución y calculadora de estrategia.
- `/backend/db`: Esquemas de base de datos y modelos.
- `/backend/frontend`: Dashboard HTML/JS/CSS.
- `/*.md`: Documentación técnica detallada.

## ⚠️ Descargo de Responsabilidad
El trading de criptomonedas conlleva un riesgo significativo. Este bot se proporciona tal cual, para fines educativos y de trading algorítmico. Úsalo bajo tu propio riesgo.
