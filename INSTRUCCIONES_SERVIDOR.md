# 🖥️ Guía de Gestión del Servidor (GCP) - Grid Bot

Esta guía contiene todos los comandos necesarios para mantener tu bot funcionando en Google Cloud sin errores.

---

## 🔑 0. Clonar el repositorio con SSH (Nuevo VPS)

Si estás configurando un VPS desde cero, sigue estos pasos para clonar el proyecto usando GitHub y llaves SSH.

1. **Generar una llave SSH en el servidor:**
   ```bash
   ssh-keygen -t ed25519 -C "tu_correo@ejemplo.com"
   ```
   *(Presiona `Enter` a todo para dejar los valores por defecto).*

2. **Mostrar y copiar la llave pública:**
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
   *Copia todo el texto que empieza con `ssh-ed25519...`*

3. **Agregar la llave a GitHub:**
   - Ve a **GitHub** > **Settings** > **SSH and GPG keys** (o entra a [https://github.com/settings/keys](https://github.com/settings/keys)).
   - Haz clic en **New SSH key**.
   - Ponle un título (ej: `VPS Bot Binance`) y pega la llave en "Key". Guarda.

4. **Probar la conexión con GitHub:**
   ```bash
   ssh -T git@github.com
   ```
   *(Si te pregunta `Are you sure you want to continue connecting?`, escribe `yes`. Debe decirte "Hi luiskaco! You've successfully authenticated...")*

5. **Clonar el proyecto:**
   ```bash
   git clone git@github.com:luiskaco/makeMeRichBinanceBot.git botGridBinance01
   cd botGridBinance01
   ```

6. **Ejecutar el script de instalación automática:**
   En lugar de instalar todo manualmente, puedes usar el script de despliegue que configurará el entorno, instalará dependencias y creará el archivo `.env`:
   ```bash
   chmod +x deploy_gcp.sh
   ./deploy_gcp.sh
   ```

---

## ⚙️ 0.1. Configuración Inicial (Variables de Entorno)

Antes de arrancar el bot por primera vez o si ves un error de `SECRET_KEY`, debes asegurarte de que el archivo `.env` esté configurado:

1. Entra a la carpeta del backend:
   ```bash
   cd ~/botGridBinance01/backend
   ```
2. Si no existe el archivo `.env`, créalo copiando el ejemplo:
   ```bash
   cp .env.example .env
   ```
3. Edita el archivo:
   ```bash
   nano .env
   ```
4. Define `SECRET_KEY` con un valor aleatorio de **al menos 32 bytes**. El servidor no arranca si está vacía, si es el valor de la plantilla o si es corta. Para generarla:
   ```bash
   python3 -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
5. `ADMIN_PASSWORD` (opcional): contraseña inicial del usuario `admin`. Si la dejas vacía, se genera una aleatoria y se guarda en `backend/admin_initial_password.txt` (permisos 600; se borra sola al cambiarla). Si la pierdes antes de entrar, borra `grid_bot.db` y reinicia para regenerarla. En ambos casos el sistema te obliga a cambiarla en el primer login.
6. `ALLOWED_ORIGINS` (opcional): orígenes CORS permitidos, separados por coma. Vacío = solo mismo origen (recomendado).

---

## 🚀 1. Cómo Arrancar el Bot

Cada vez que entres al servidor por SSH, sigue este orden exacto:

```bash
# Entrar a la carpeta
cd ~/botGridBinance01

# 1. Activar el entorno virtual (IMPORTANTE)
source venv/bin/activate

# 2. Entrar al backend
cd backend

# 3. Lanzar el servidor (solo escucha en local; el acceso externo va por el reverse proxy)
uvicorn api.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips=127.0.0.1
```

### 🔒 Acceso externo: reverse proxy con TLS (obligatorio)

**No expongas `0.0.0.0:8000` directamente a internet.** El tráfico iría sin cifrar: el token de sesión y la contraseña viajarían en texto plano. Publica el bot detrás de un reverse proxy con HTTPS y deja uvicorn solo en `127.0.0.1`.

Ejemplo con Caddy (obtiene y renueva el certificado solo). Instalación: `sudo apt install caddy`. Edita `/etc/caddy/Caddyfile`:

```
bot.tu-dominio.com {
    reverse_proxy 127.0.0.1:8000
}
```

```bash
sudo systemctl reload caddy
```

Con Nginx, el equivalente es un `server` con `listen 443 ssl` y `proxy_pass http://127.0.0.1:8000;`, más las cabeceras `X-Forwarded-For` y `Upgrade`/`Connection` (el dashboard usa WebSocket en `/api/ws/status`).

Notas:
- `--proxy-headers --forwarded-allow-ips=127.0.0.1` hace que el límite de intentos de login (5/minuto por IP) vea la IP real del cliente y no la del proxy.
- En el firewall de la nube (GCP) abre solo los puertos 80/443, no el 8000.
- Si no tienes dominio, accede por túnel SSH: `ssh -L 8000:127.0.0.1:8000 usuario@servidor` y abre `http://localhost:8000`.

*Si ves un `(venv)` al inicio de tu línea de comandos, lo hiciste bien.*

---

## 💻 2. Cómo Arrancar en Windows (Local)
Si estás usando **PowerShell** en Windows (lo recomendado), los comandos son:

1. **Entrar a la carpeta:** `cd D:\LabIA\botGridBinance01`
2. **Activar entorno:** `.\venv\Scripts\Activate.ps1`
3. **Entrar al backend:** `cd backend`
4. **Lanzar bot:** `uvicorn api.main:app --reload`

*Nota: Si Windows te da un error de seguridad (Execution Policy) al activar el entorno, puedes solucionarlo ejecutando esto una sola vez:*
`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

*O también puedes arrancar saltándote la política directamente con:*
`powershell -ExecutionPolicy ByPass -File .\venv\Scripts\Activate.ps1`

---

## 🛠️ 3. Solución de Errores Comunes

### Error: `uvicorn: command not found`

**Causa:** No has activado el entorno virtual.
**Solución:** Ejecuta `source venv/bin/activate` antes de lanzar el bot.

### Error: `Externally Managed Environment`

**Causa:** Intentaste usar `pip install` fuera del entorno virtual.
**Solución:** Activa el entorno (`source venv/bin/activate`) y luego usa `pip install`.

### Error: `ModuleNotFoundError: No module named 'backend'`

**Causa:** Python no encuentra la ruta del proyecto al ejecutar scripts de la carpeta `scratch`.
**Solución:** Ejecuta `export PYTHONPATH=$PYTHONPATH:.` antes del script.

---

## 🔄 3. Actualizar el Bot y GitHub

### Subir cambios a GitHub desde el servidor

```bash
cd ~/botGridBinance01
git add .
git commit -m "Descripción de los cambios"
git push origin master
```

### Bajar cambios desde GitHub (Actualizar servidor)

```bash
cd ~/botGridBinance01
git pull origin master
```

---

## 🧹 4. Mantenimiento de Base de Datos

### Reiniciar historial de órdenes y P&L

```bash
cd ~/botGridBinance01
source venv/bin/activate
export PYTHONPATH=$PYTHONPATH:.
python3 backend/scratch/reset_db.py
```

### Borrado total (Hard Reset)

```bash
rm ~/botGridBinance01/backend/grid_bot.db
```

---

## 🌐 5. Acceso al Dashboard

* **URL:** `http://TU_IP_PUBLICA:8000`
* **Puerto Firewall:** Asegúrate de que el puerto **8000** esté abierto en la consola de Google Cloud (VPC Network -> Firewall).

---

## 🕒 6. Mantener el Bot corriendo 24/7 (Screen)

Para que el bot no se apague al cerrar la ventana de SSH, usamos `screen`.

### Comandos básicos

1. **Crear sesión:** `screen -S bot`
2. **Salir de la sesión (sin apagar el bot):** Presiona `Ctrl + A` y luego `D`.
3. **Volver a entrar:** `screen -r bot`
4. **Volver a entrar si aparece como "Attached":** `screen -d -r bot`
   *(Usa esto si el comando normal te da error o si la sesión se quedó bloqueada).*
5. **Listar sesiones activas:** `screen -ls`

### Cómo detener el bot y hacer cambios

instalar screen: sudo apt install screen

1. Entra a la sesión: `screen -r bot`
2. Detén el bot: Presiona `Ctrl + C`.
3. Haz tus cambios (ej: `git pull`).
4. Vuelve a arrancar: `uvicorn api.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips=127.0.0.1`
5. Sal de la sesión: `Ctrl + A` y luego `D`.

### Cómo cerrar la sesión definitivamente

Si ya no quieres usar esa ventana de screen, entra en ella (`screen -r bot`) y escribe:

```bash
exit
```

---

## 💡 7. Tips de Oro

* **Ver logs en vivo:** Si el bot está en screen, entra con `screen -r bot` para ver qué está haciendo en tiempo real.
* **IP Pública:** Recuerda que si reinicias tu instancia en Google Cloud, la IP podría cambiar (a menos que sea estática).
* **Seguridad:** Nunca compartas tu archivo `.env` ni lo subas a GitHub, ya que contiene tus llaves de Binance.
