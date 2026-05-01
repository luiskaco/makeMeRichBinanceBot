# 07_DECISIONS - Registro de Decisiones Arquitectónicas (ADR)

Este documento registra decisiones clave implementadas en la realidad del proyecto, su justificación y consecuencias.

## DEC-001: SQLite para persistencia local
- **Fecha**: 2026-04-30
- **Estado**: Aceptada e Implementada.
- **Decisión**: Usar SQLite (mediante SQLAlchemy) como base de datos local y única.
- **Justificación**: Elimina la necesidad de correr servidores extra (como PostgreSQL o Redis). Es robusto y rápido para operaciones unihilo de un bot de un solo usuario.
- **Consecuencias**: SQLite bloquea la base de datos durante las escrituras. No escalará si intentamos conectar múltiples bots escribiendo concurrentemente de manera pesada.

## DEC-002: API Polling para Frontend MVP
- **Fecha**: 2026-04-30
- **Estado**: Aceptada para Fase MVP.
- **Decisión**: El Frontend actualizará su información mediante consultas REST (`GET /api/status`) periódicas ("polling").
- **Justificación**: Acelera dramáticamente el desarrollo del MVP evitando la complejidad de manejar ciclos de vida, reconexiones y broadcasts de WebSockets hacia el navegador.
- **Consecuencias**: Ligero consumo adicional de recursos HTTP locales; latencia visual de "N segundos" según el tiempo del intervalo de polling. (Posible mejora a futuro).

## DEC-003: Librería `python-binance`
- **Fecha**: 2026-04-30
- **Estado**: Aceptada e Implementada.
- **Decisión**: Envolver todas las peticiones a Binance usando el SDK `python-binance`.
- **Justificación**: Evita tener que generar criptografía (HMAC/SHA256) manual para autenticar las firmas de las requests al exchange.
- **Consecuencias**: Nos atamos a los ritmos de actualización y bugs de esta librería externa.

## DEC-004: SIMULATION Obligatorio por defecto
- **Fecha**: 2026-04-30
- **Estado**: Aceptada.
- **Decisión**: El bot debe iniciar siempre predispuesto en modo `SIMULATION` (Paper Trading interno).
- **Justificación**: Impide que una ejecución errónea del script queme capital real.
- **Consecuencias**: Es necesario usar la API intencionalmente para alternar a `REAL`.

## DEC-005: Rechazo a "Domain Driven Design" Puro (Monolito Pragmático)
- **Fecha**: 2026-04-30
- **Estado**: Aceptada.
- **Decisión**: Descartar arquitecturas complejas de DDD propuestas inicialmente por IAs y mantener un esquema directo (`api/`, `bot/`, `db/`).
- **Justificación**: La arquitectura debe acoplarse al tamaño del problema. Un Grid Bot no es una aplicación Enterprise.
- **Consecuencias**: Código más fácil de entender de un vistazo y menor duplicación de modelos de datos.
