# 🖥️ Guía de Gestión del Servidor (GCP) - Grid Bot

Esta guía contiene todos los comandos necesarios para mantener tu bot funcionando en Google Cloud sin errores.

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

# 3. Lanzar el servidor
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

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
4. Vuelve a arrancar: `uvicorn api.main:app --host 0.0.0.0 --port 8000`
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
