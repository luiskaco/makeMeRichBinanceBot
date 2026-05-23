---
trigger: always_on
---

# 04 - Protocolo de Seguridad

## 1. Seguridad de Aplicaciones

- [cite_start]Fullstack: Implementar CSP, prevención XSS/CSRF, sanitización y validación segura[cite: 14].
- [cite_start]Backend/API: JWT, rate limiting, validación de schemas y auditoría de logs[cite: 14, 15].
- [cite_start]Auth: Refresh token rotation, protección brute force y hashing seguro[cite: 15].

## 2. Infraestructura y Datos

- [cite_start]DB: Queries parametrizadas, prevenir inyecciones y evitar bases de datos públicas[cite: 16].
- [cite_start]Docker: Contenedores non-root, imágenes mínimas y multi-stage builds[cite: 16, 17].
- [cite_start]Secrets: No hardcodear keys, no commitear .env y separar entornos [dev/prod](cite: 17, 18).

## 3. Seguridad Avanzada y Headers

- [cite_start]Aplicaciones IA: Mitigación de prompt injection y filtrado RAG[cite: 16].
- [cite_start]SaaS: Aislamiento multi-tenant y límites de uso por suscripción[cite: 16].
- [cite_start]Headers Recomendados: CSP, X-Frame-Options, HSTS y Referrer-Policy[cite: 17].
