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

## 🛠️ 2. Solución de Errores Comunes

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

### Subir cambios a GitHub desde el servidor:
```bash
cd ~/botGridBinance01
git add .
git commit -m "Descripción de los cambios"
git push origin master
```

### Bajar cambios desde GitHub (Actualizar servidor):
```bash
cd ~/botGridBinance01
git pull origin master
```

---

## 🧹 4. Mantenimiento de Base de Datos

### Reiniciar historial de órdenes y P&L:
```bash
cd ~/botGridBinance01
source venv/bin/activate
export PYTHONPATH=$PYTHONPATH:.
python3 backend/scratch/reset_db.py
```

### Borrado total (Hard Reset):
```bash
rm ~/botGridBinance01/backend/grid_bot.db
```

---

## 🌐 5. Acceso al Dashboard
*   **URL:** `http://TU_IP_PUBLICA:8000`
*   **Puerto Firewall:** Asegúrate de que el puerto **8000** esté abierto en la consola de Google Cloud (VPC Network -> Firewall).

---

## 🕒 6. Mantener el Bot corriendo 24/7
Para que el bot no se apague al cerrar la ventana de SSH:

1. Instala screen: `sudo apt install screen`
2. Crea una sesión: `screen -S bot`
3. Arranca el bot normalmente.
4. Presiona `Ctrl + A` y luego `D` para salir (el bot seguirá corriendo).
5. Para volver a entrar: `screen -r bot`
