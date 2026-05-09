# 02_SDD - Software Design Description

## 1. Introducción
Este documento detalla el diseño técnico del **Binance Grid Trading Bot**. El sistema está diseñado como un "Monolito Modular" optimizado para alta resiliencia, baja latencia en la toma de decisiones y seguridad en el manejo de capital.

## 2. Principios de Diseño
- **Resiliencia (Auto-Resume):** El bot debe ser capaz de recuperar su estado operativo tras un fallo del sistema o reinicio del servidor consultando la base de datos.
- **Abstracción de Exchange:** Uso de una interfaz unificada para permitir el intercambio entre `SIMULATION` (Paper Trading) y `REAL` (Binance API) de forma transparente.
- **Optimización de Recursos (Batching):** Minimizar el consumo de la cuota de API de Binance mediante consultas por lotes (`get_open_orders`) en lugar de consultas individuales por nivel.
- **Seguridad de Capital:** Implementación de capas de validación de riesgo (SL/TP) antes y durante la ejecución.

## 3. Arquitectura del Motor de Trading (`GridEngine`)

### 3.1. El Bucle de Control (Tick Logic)
El corazón del bot reside en un hilo independiente (`threading.Thread`) que ejecuta un ciclo de verificación cada `TICK_INTERVAL` segundos.
1. **Verificación de Riesgo:** Se comprueban los umbrales de Stop Loss y Take Profit contra el precio actual de mercado.
2. **Sincronización de Órdenes:** 
   - En modo **REAL**, se descarga el estado actual de todas las órdenes abiertas en el exchange en una sola llamada (Batching).
   - Se comparan contra las órdenes marcadas como `OPEN` en la base de datos local.
3. **Detección de Ejecución:** Cualquier orden local que ya no aparezca en el exchange se marca como `FILLED`.
4. **Reequilibrio Dinámico:** Por cada orden ejecutada, el motor calcula y coloca inmediatamente la orden contraparte en el nivel correspondiente.

### 3.2. Gestión de Estados
El bot implementa una máquina de estados finitos persistida en la tabla `BotState`:
- `IDLE`: Esperando configuración.
- `RUNNING`: Ciclo de tick activo.
- `PAUSED`: Bucle suspendido, pero órdenes mantenidas en el exchange.
- `BLOCKED`: Parada de seguridad (Emergency Stop) activada.

## 4. Estrategia y Modelado (`GridCalculator`)
El módulo `strategy.py` es puramente matemático y agnóstico a la red:
- **Grid Aritmético:** $P_n = P_{min} + n \times \Delta P$. Ideal para mercados en rango lateral.
- **Grid Geométrico:** $P_n = P_{min} \times (1 + r)^n$. Ideal para capturar movimientos porcentuales constantes en activos volátiles.
- **Cálculo de P&L:** La ganancia se realiza únicamente al completar un ciclo (Compra en Nivel A + Venta en Nivel A+1).

## 5. Persistencia y Recuperación de Datos
Se utiliza **SQLite** para garantizar que el estado sobreviva a cortes de energía:
- **`GridConfig`**: Almacena los parámetros de configuración (rango, niveles, capital).
- **`GridOrder`**: Registro detallado de cada orden, su estado en el exchange y su vinculación con órdenes contraparte (ciclos).
- **`EquitySnapshot`**: Captura periódica del valor total de la cuenta para análisis de rendimiento histórico.

## 6. Interfaz de Comunicación (FastAPI)
La API actúa como puente entre el motor y el Dashboard:
- **Lifespan Management:** Al iniciar la aplicación, FastAPI dispara el método `engine.resume()` para verificar si había una sesión previa activa.
- **Seguridad:** Implementación de autenticación JWT y roles para acceso restringido al panel de control en despliegues en la nube (GCP).

## 7. Manejo de Errores y Seguridad
- **Rate Limit Protection:** El sistema calcula el peso de las llamadas a la API de Binance para evitar el baneo de la IP.
- **Validación Preventiva:** El endpoint `/api/grid/start` rechaza configuraciones donde el precio actual ya ha cruzado el SL o el TP.
- **Cierre Limpio:** En caso de señal de terminación (SIGTERM), el bot intenta cancelar órdenes abiertas antes de apagarse.
