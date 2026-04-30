# 02_SDD - Software Design Description

## 1. Introducción
Este documento describe el diseño de alto nivel del **Binance Grid Trading Bot**. Proporciona una visión detallada de cómo se traducen los requisitos del PRD en una solución de software estructurada.

## 2. Restricciones del Diseño
*   **Seguridad**: Las credenciales deben manejarse fuera del código fuente.
*   **Rendimiento**: El bot debe procesar actualizaciones de precio en menos de 100ms para evitar desfases en el grid.
*   **Disponibilidad**: El sistema debe manejar reconexiones automáticas si se pierde la conexión con la API de Binance.

## 3. Diseño del Sistema
El sistema sigue un patrón de **Arquitectura de Microservicios Monolíticos** (Modular), donde cada componente tiene una responsabilidad clara:

### 3.1. Módulo de Trading (Core)
Responsable de la lógica del Grid, colocación de órdenes y monitoreo de estados. Utiliza una **Máquina de Estados** para gestionar la transición entre IDLE, RUNNING, PAUSED y EMERGENCY_STOP.

### 3.2. Módulo de Interfaz (API)
Proporciona acceso externo al estado del bot y permite el control remoto. Implementa autenticación basada en JWT para asegurar los endpoints.

### 3.3. Módulo de Persistencia
Gestiona el almacenamiento de la configuración y el historial de transacciones utilizando SQLite.

## 4. Interfases de Usuario
*   **Dashboard Web**: Una SPA (Single Page Application) reactiva que consume la API del backend.
*   **Logs en Tiempo Real**: Visualización de eventos críticos directamente en la interfaz.

## 5. Diseño de Componentes (Low-Level)
Detallado en `03_SYSTEM_SPEC.md`.
