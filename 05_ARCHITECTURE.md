# 05_ARCHITECTURE - Arquitectura del Sistema

## 1. Diagrama de Componentes
El sistema sigue un flujo de eventos basado en WebSockets para minimizar la latencia.

```mermaid
graph TD
    A[Binance API] <-->|WebSockets / REST| B[Exchange Client]
    B <--> C[Grid Engine]
    C <--> D[Database - SQLite]
    C <--> E[FastAPI Server]
    E <-->|WebSockets| F[Web Dashboard]
    E <--> G[Admin UI]
```

## 2. Capas de la Aplicación

### 2.1. Capa de Infraestructura
Encargada de la comunicación con servicios externos (Binance) y la base de datos local. Implementa el patrón **Repository** para abstraer el acceso a datos.

### 2.2. Capa de Dominio (Lógica)
Contiene la lógica matemática del Grid. Es agnóstica al exchange, lo que permite cambiar Binance por otro exchange en el futuro con cambios mínimos.

### 2.3. Capa de Aplicación (API)
Gestiona la orquestación, seguridad (JWT) y la comunicación en tiempo real con el usuario final.

## 3. Estrategia de Concurrencia
El `Grid Engine` corre en un hilo (thread) dedicado para no bloquear el servidor API, permitiendo que la interfaz sea siempre responsiva.
