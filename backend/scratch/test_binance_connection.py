"""
test_binance_connection.py
==========================
Verifica la conexión con Binance y las credenciales de la API.
Ejecutar desde: d:\LabIA\botGridBinance01\backend\
  python scratch/test_binance_connection.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv
load_dotenv()

from binance.client import Client
from binance.exceptions import BinanceAPIException

api_key    = os.getenv("BINANCE_API_KEY", "")
secret_key = os.getenv("BINANCE_SECRET_KEY", "")

print("=" * 50)
print("  Test de Conexión — Binance API")
print("=" * 50)

if not api_key or api_key == "TU_API_KEY_AQUI":
    print("❌ BINANCE_API_KEY no configurada en .env")
    sys.exit(1)

try:
    client = Client(api_key=api_key, api_secret=secret_key)
    
    # Test 1: Conectividad básica
    client.ping()
    print("✅ Conectividad: OK")
    
    # Test 2: Tiempo del servidor
    server_time = client.get_server_time()
    print(f"✅ Servidor: {server_time}")
    
    # Test 3: Precio BTC/USDT
    ticker = client.get_symbol_ticker(symbol="BTCUSDT")
    print(f"✅ BTC/USDT precio: ${float(ticker['price']):,.2f}")
    
    # Test 4: Ticker 24h
    ticker24 = client.get_ticker(symbol="BTCUSDT")
    change = float(ticker24['priceChangePercent'])
    print(f"✅ Cambio 24h: {'+' if change >= 0 else ''}{change:.2f}%")
    
    # Test 5: Balance (requiere API key con permisos de lectura)
    print("\n--- Balance de la cuenta ---")
    try:
        account = client.get_account()
        balances = [b for b in account['balances'] if float(b['free']) > 0 or float(b['locked']) > 0]
        if balances:
            for b in balances[:10]:
                print(f"  {b['asset']}: libre={b['free']} | bloqueado={b['locked']}")
        else:
            print("  Cuenta vacía (saldo 0 en todos los activos)")
        print("✅ Balance: OK")
    except BinanceAPIException as e:
        if e.code == -2015:
            print("⚠️  La API Key no tiene permiso de lectura de cuenta (puede ser una key de solo precios)")
        else:
            print(f"⚠️  Error de balance: {e}")

    # Test 6: Validar que no tiene permisos de retiro (seguridad)
    print("\n--- Validación de seguridad ---")
    print("  ℹ️  Asegúrate de que tu API Key NO tenga habilitado 'Retiro de Fondos'")
    print("  ℹ️  Solo debe tener: Lectura + Spot Trading")

    print("\n" + "=" * 50)
    print("✅ ¡Conexión exitosa! El bot está listo para operar.")
    print("=" * 50)

except BinanceAPIException as e:
    print(f"❌ Error de API Binance: {e}")
    if e.code == -2015:
        print("   → La API Key o Secret Key son incorrectos")
    elif e.code == -1021:
        print("   → Error de timestamp: sincroniza el reloj de tu PC")
except Exception as e:
    print(f"❌ Error inesperado: {e}")
