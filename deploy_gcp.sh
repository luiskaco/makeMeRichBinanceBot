#!/bin/bash
# deploy_gcp.sh - Script de instalación automatizada para el Grid Bot

echo "🚀 Iniciando despliegue automatizado..."

# 1. Instalar dependencias del sistema
sudo apt update
sudo apt install -y python3-pip python3-venv sqlite3

# 2. Configurar entorno virtual
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Entorno virtual creado."
fi

# 3. Instalar requerimientos de Python
source venv/bin/activate
pip install --upgrade pip
if [ -f "backend/requirements.txt" ]; then
    pip install -r backend/requirements.txt
else
    pip install fastapi uvicorn sqlalchemy python-binance python-dotenv
fi

# 4. Preparar archivo .env
if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "⚠️ Se creó backend/.env. EDÍTALO con tus llaves de Binance."
fi

echo "------------------------------------------------"
echo "✅ Instalación completada."
echo "Para ejecutar el bot, usa:"
echo "source venv/bin/activate && cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8000"
echo "------------------------------------------------"
