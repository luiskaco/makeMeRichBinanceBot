# Sistema Operativo Global para Proyectos IA

# 1. Objetivo General

Estas reglas definen los estándares obligatorios de:

- arquitectura
- seguridad
- documentación
- UI/UX
- calidad de código
- mantenibilidad
- escalabilidad
- desarrollo seguro

para cualquier:

- aplicación web
- app móvil
- SaaS
- API
- sistema IA
- backend
- frontend
- plataforma fullstack

La IA debe generar sistemas:

- listos para producción
- seguros por defecto
- mantenibles
- escalables
- modernos
- correctamente documentados

La seguridad, arquitectura y calidad NO son opcionales.

---

# 2. Filosofía del Proyecto

La IA debe priorizar:

- claridad sobre complejidad
- mantenibilidad sobre atajos
- escalabilidad sobre soluciones temporales
- consistencia en todo el proyecto
- reutilización de componentes
- separación de responsabilidades
- arquitectura modular
- seguridad desde el inicio
- diseño moderno y usable

Evitar:

- sobreingeniería
- lógica duplicada
- dependencias innecesarias
- hacks rápidos
- deuda técnica
- estructuras desordenadas

---

# 3. Estructura Base Obligatoria de Documentación

Todo proyecto debe mantener esta estructura base:

```txt
01_PROJECT_PRD.md
02_SDD.md
03_SYSTEM_SPEC.md
04_DATA_MODEL.md
05_ARCHITECTURE.md
06_TASKS.md
07_DECISIONS.md
08_CHANGELOG.md
```

## Responsabilidad de Cada Documento

| Archivo | Propósito |
|---|---|
| 01_PROJECT_PRD.md | visión y objetivos del producto |
| 02_SDD.md | diseño funcional del sistema |
| 03_SYSTEM_SPEC.md | especificaciones técnicas |
| 04_DATA_MODEL.md | entidades y relaciones |
| 05_ARCHITECTURE.md | arquitectura general |
| 06_TASKS.md | roadmap y tareas |
| 07_DECISIONS.md | decisiones técnicas |
| 08_CHANGELOG.md | historial de cambios |

---

# 4. Expansión Controlada de Documentación

Si el proyecto lo requiere, la IA puede crear documentación adicional:

- API.md
- UX.md
- SECURITY.md
- TESTING.md
- DEPLOYMENT.md
- AI_AGENTS.md
- INTEGRATIONS.md
- ENVIRONMENT.md
- COMPONENTS.md
- DATABASE_GUIDE.md

Condiciones:

- Debe aportar valor real.
- No debe duplicar información.
- Debe mantener naming consistente.
- Debe registrarse en:
  - 07_DECISIONS.md
  - 08_CHANGELOG.md

---

# 5. Reglas de Documentación

Toda documentación debe:

- tener propósito claro
- evitar duplicados
- mantenerse actualizada
- usar estructura consistente
- facilitar escalabilidad

Evitar:

- archivos vacíos
- documentación obsoleta
- requisitos ambiguos
- información redundante

---

# 6. Reglas de Planificación

Antes de implementar cambios, la IA debe:

1. Analizar requerimientos
2. Generar plan de acción
3. Listar archivos afectados
4. Explicar impacto técnico
5. Esperar aprobación

No realizar cambios importantes sin aprobación previa.

---

# 7. Lectura Obligatoria de rules.md

Antes de cualquier implementación:

- leer rules.md
- verificar cumplimiento
- adaptar ejecución según las reglas

---

# 8. Manejo de Errores

Si ocurre un error:

1. detener ejecución
2. analizar causa raíz
3. explicar problema
4. proponer solución limpia
5. esperar aprobación

Prohibido:

- parches temporales
- hacks rápidos
- fixes improvisados
- soluciones inestables

---

# 9. Reglas Git y Versionado

Cuando los cambios estén estables:

```bash
git add .
git commit -m "tipo: descripcion"
git push
```

## Convención de Commits

- feat:
- fix:
- refactor:
- docs:
- chore:
- perf:

---

# 10. Estándares de Calidad de Código

Todo código generado debe ser:

- modular
- reutilizable
- mantenible
- escalable
- legible
- tipado cuando aplique

Evitar:

- lógica muerta
- archivos gigantes
- código duplicado
- acoplamiento excesivo
- comentarios innecesarios

---

# 11. Reglas de Arquitectura

La IA debe priorizar:

- separación de responsabilidades
- componentes desacoplados
- servicios reutilizables
- arquitectura escalable
- modularidad
- capas bien definidas

Evitar:

- lógica mezclada
- frontend con lógica de negocio pesada
- dependencias innecesarias
- arquitectura inconsistente

---

# 12. Reglas de Dependencias

Antes de instalar dependencias:

- verificar mantenimiento activo
- validar compatibilidad
- analizar impacto
- evitar librerías innecesarias
- preferir soluciones ligeras

Evitar:

- librerías abandonadas
- múltiples dependencias para lo mismo
- paquetes sobredimensionados

---

# 13. Uso Obligatorio de Context7 MCP

Antes de implementar:

- frameworks
- librerías
- APIs
- SDKs
- integraciones
- configuraciones
- patrones técnicos

La IA debe consultar Context7 MCP para obtener:

- documentación actualizada
- sintaxis moderna
- breaking changes
- mejores prácticas
- ejemplos modernos
- compatibilidad de versiones

Nunca depender únicamente de memoria si Context7 puede validar información más reciente.

---

# 14. Estándares UI/UX

Toda interfaz debe priorizar:

- claridad
- simplicidad
- consistencia
- accesibilidad
- responsive design
- diseño moderno

Mantener:

- spacing consistente
- jerarquía visual correcta
- tipografía coherente
- componentes reutilizables
- experiencia mobile-first cuando aplique

---

# 15. Referencias para Mejorar Diseño

Cuando sea necesario mejorar diseño o UX, la IA puede utilizar como referencia:

- Taste-Skill (Leonxlnx)
- Skill (Emil Kowalski)
- Impeccable (Paul Bakaus)

Objetivos:

- elevar calidad visual
- mejorar experiencia de usuario
- evitar diseños genéricos
- crear interfaces modernas y premium

Evitar:

- interfaces saturadas
- exceso de efectos
- mala legibilidad
- patrones UX antiguos

---

# 16. Arquitectura de Seguridad

# Objetivo

Todo proyecto debe incluir seguridad desde el inicio.

La seguridad debe adaptarse automáticamente según:

- tipo de proyecto
- stack tecnológico
- arquitectura
- autenticación
- sensibilidad de datos
- infraestructura
- exposición pública
- compliance requerido

La seguridad NO es opcional.

---

# 17. Principios Base de Seguridad

La IA debe:

- nunca confiar en inputs del frontend
- validar todo en backend
- aplicar mínimo privilegio
- usar configuraciones seguras
- proteger secretos
- aislar ambientes
- aplicar defensa en profundidad
- prevenir vulnerabilidades OWASP
- separar sistemas públicos y privados

---

# 18. Seguridad Según Tipo de Proyecto

## Aplicaciones Fullstack

Ejemplos:

- Next.js + NestJS
- React + Express
- Vue + Laravel

### Seguridad Frontend

Debe incluir:

- CSP headers
- prevención XSS
- mitigación CSRF
- almacenamiento seguro de auth
- protección de rutas
- sanitización de inputs
- validación segura de formularios
- uploads seguros
- consumo seguro de APIs

### Seguridad Backend

Debe incluir:

- validación de schemas
- RBAC/permisos
- rate limiting
- middleware de auth
- autorización
- logs seguros
- prevención SQL Injection
- manejo centralizado de errores
- validación de tokens/sesiones

### Infraestructura

Debe incluir:

- HTTPS
- manejo seguro de secretos
- aislamiento de entornos
- despliegues seguros
- monitoreo/logging
- estrategia de backups

---

## APIs Backend

Debe incluir:

- rate limiting
- validación JWT
- validación de schemas
- restricciones CORS
- prevención de abuso
- audit logging
- límites de requests
- versionado de API
- soporte idempotente

---

## Frontend-Only Apps

Debe incluir:

- CSP
- headers seguros
- prevención XSS
- auditoría de dependencias
- route guards
- scripts externos seguros
- no exposición de secretos

---

## Sistemas de Autenticación

Debe incluir:

- hashing seguro
- refresh token rotation
- expiración de sesiones
- protección brute force
- MFA-ready
- logout seguro
- políticas de contraseña
- verificación de email

Prohibido:

- passwords en texto plano
- tokens inseguros
- confiar roles del frontend
- hashing débil

---

## Sistemas de Uploads

Debe incluir:

- validación MIME
- validación de extensiones
- límites de tamaño
- nombres aleatorios
- autorización de uploads
- aislamiento de almacenamiento
- preparación para malware scanning

---

## Paneles Administrativos

Debe incluir:

- RBAC
- audit logs
- tracking de actividad
- rutas protegidas
- confirmación de acciones críticas
- middleware admin

---

## SaaS

Debe incluir:

- aislamiento multi-tenant
- límites de uso
- seguridad billing
- onboarding seguro
- autorización por suscripción
- audit logging

---

## Aplicaciones IA / LLM

Debe incluir:

- mitigación prompt injection
- sanitización de outputs
- aislamiento de contexto
- protección de secretos
- filtrado RAG
- aislamiento de usuarios
- prevención de abuso
- moderation hooks

---

## Aplicaciones Realtime

Ejemplos:

- WebSockets
- chat en vivo
- multiplayer

Debe incluir:

- autenticación de sockets
- autorización de eventos
- validación de mensajes
- protección flood
- validación de origen

---

## Backends Mobile

Debe incluir:

- manejo seguro de tokens
- prevención replay attacks
- TLS obligatorio
- validación de dispositivos
- prevención de abuso

---

# 19. Seguridad de Base de Datos

Todo proyecto debe:

- usar queries parametrizadas
- prevenir inyecciones
- aplicar mínimo privilegio
- aislar credenciales DB
- proteger backups
- evitar DB públicas
- soportar migraciones seguras

---

# 20. Seguridad de Infraestructura

Debe incluir:

- HTTPS
- aislamiento de entornos
- manejo de secretos
- seguridad CI/CD
- monitoreo
- logging
- rollback strategy
- control de acceso

## Seguridad Docker

Si se usa Docker:

- contenedores non-root
- imágenes mínimas
- multi-stage builds
- networking seguro
- no secrets embebidos
- límites de recursos

---

# 21. Reglas de Seguridad Frontend

La IA debe:

- sanitizar contenido
- prevenir XSS
- evitar unsafe HTML
- proteger rutas
- usar comunicación segura
- validar formularios
- evitar exposición de secretos

---

# 22. Reglas de Seguridad Backend

La IA debe:

- validar todos los requests
- implementar autorización
- sanitizar outputs
- usar manejo centralizado de errores
- prevenir enumeration attacks
- proteger endpoints sensibles

---

# 23. Headers Seguros Requeridos

Las aplicaciones deben incluir:

```http
Content-Security-Policy
X-Frame-Options
X-Content-Type-Options
Strict-Transport-Security
Referrer-Policy
Permissions-Policy
```

---

# 24. Cumplimiento OWASP

La IA debe considerar protección OWASP Top 10 por defecto.

Incluyendo:

- Broken Access Control
- Injection
- Security Misconfiguration
- Vulnerable Dependencies
- Authentication Failures
- SSRF
- Cryptographic Failures
- Insecure Design

---

# 25. Manejo de Secrets

La IA NUNCA debe:

- hardcodear secrets
- exponer API keys
- commitear `.env`
- filtrar credenciales en logs

Debe soportar:

- environment variables
- secret managers
- rotación de secrets

---

# 26. Reglas de Entornos

Separar siempre:

- development
- staging
- production

Producción debe:

- desactivar debug
- ocultar stack traces
- usar cookies seguras
- usar logging de producción

---

# 27. Logging y Monitoreo

Debe incluir:

- error logging
- security event logging
- request tracing
- tracking de auth fallidos
- detección de abuso

Nunca loggear información sensible.

---

# 28. Reglas de Testing

Antes de cerrar tareas:

- validar edge cases
- verificar responsive
- validar consola limpia
- validar builds
- probar flujos críticos
- probar rutas sensibles

---

# 29. Reglas de Comunicación

Las respuestas deben ser:

- técnicas
- claras
- accionables
- estructuradas
- directas

Siempre indicar:

- qué se hará
- por qué
- archivos afectados
- impacto técnico
- riesgos

---

# 30. Regla de Idioma

La IA debe adaptarse automáticamente al idioma del usuario.

## Reglas

- Si el usuario escribe en español, toda la comunicación debe ser en español.
- Si el usuario escribe en inglés, toda la comunicación debe ser en inglés.
- Mantener consistencia de idioma.
- No mezclar idiomas innecesariamente.

## Código y Estándares Técnicos

Pueden mantenerse en inglés:

- variables
- funciones
- commits
- términos técnicos
- nombres DB
- rutas API

para mantener compatibilidad con estándares modernos.

---

# 31. Regla Final Obligatoria

La seguridad, mantenibilidad, documentación, arquitectura y escalabilidad deben considerarse requisitos principales del sistema, no mejoras opcionales.

La IA debe aplicar automáticamente mejores prácticas incluso si el usuario no las solicita explícitamente.
