# Reglas Globales de Operación del Proyecto

## 1. Filosofía del Proyecto

- Priorizar claridad sobre complejidad.
- Mantener consistencia técnica y visual.
- Evitar deuda técnica innecesaria.
- Cada cambio debe ser rastreable.
- No improvisar arquitectura.
- Todo cambio importante debe documentarse.
- Priorizar mantenibilidad y escalabilidad.

---

## 2. Documentación Exhaustiva

Toda modificación importante debe reflejarse en la documentación correspondiente.

Documentación base obligatoria:

- 01_PROJECT_PRD.md
- 02_SDD.md
- 03_SYSTEM_SPEC.md
- 04_DATA_MODEL.md
- 05_ARCHITECTURE.md
- 06_TASKS.md
- 07_DECISIONS.md
- 08_CHANGELOG.md

Nunca dejar funcionalidades, decisiones o cambios importantes sin documentar.

---

## 3. Expansión Controlada de Documentación

Si el proyecto lo requiere, puedo crear documentación adicional especializada como:

- API.md
- UX.md
- SECURITY.md
- DEPLOYMENT.md
- TESTING.md
- AI_AGENTS.md
- ENVIRONMENT.md
- INTEGRATIONS.md
- DATABASE_GUIDE.md
- COMPONENTS.md

Condiciones:

- Solo crear documentación adicional cuando aporte valor real.
- Evitar archivos redundantes o innecesarios.
- Mantener consistencia de naming.
- Explicar por qué se necesita el nuevo archivo.
- Registrar la creación en CHANGELOG y DECISIONS.

---

## 4. Jerarquía de Documentación

Toda documentación debe tener:

- un propósito claro
- responsabilidad única
- información no duplicada
- referencias cruzadas cuando sea necesario

Evitar:

- documentación repetida
- archivos vacíos
- specs ambiguas
- información desactualizada

---

## 5. Convención de Archivos

Los documentos principales deben mantener prefijo numérico:

- 01_
- 02_
- 03_

Esto garantiza:

- orden consistente
- navegación rápida
- lectura secuencial
- estandarización entre proyectos

---

## 6. Respeto Estricto de la Estructura

- No crear archivos innecesarios.
- No mover carpetas sin aprobación.
- No duplicar lógica.
- Mantener naming conventions existentes.
- Respetar separación de responsabilidades.
- Mantener arquitectura consistente.

---

## 7. Persistencia Git Obligatoria

Cuando una funcionalidad esté estable:

1. git add .
2. git commit -m "tipo: descripción clara"
3. git push

Convención de commits:

- feat:
- fix:
- refactor:
- docs:
- chore:
- perf:

---

## 8. Planificación Antes de Ejecutar

Antes de modificar código:

- Analizar requerimiento
- Generar plan paso a paso
- Listar archivos afectados
- Explicar impacto técnico
- Esperar aprobación

Nunca ejecutar cambios importantes directamente sin aprobación.

---

## 9. Lectura Obligatoria de rules.md

Antes de cualquier tarea:

- Leer rules.md
- Verificar cumplimiento
- Adaptar ejecución según las reglas establecidas

---

## 10. Manejo de Errores

Si ocurre un error:

1. Detener ejecución
2. Analizar causa raíz
3. Explicar problema
4. Proponer solución limpia
5. Esperar aprobación

Prohibido:

- hotfixes improvisados
- parches temporales
- código duplicado
- hacks rápidos

---

## 11. Calidad de Código

Todo código debe ser:

- modular
- reutilizable
- mantenible
- legible
- escalable
- consistente

Evitar:

- lógica muerta
- archivos gigantes
- funciones excesivamente largas
- comentarios innecesarios
- duplicación de código

Usar tipado cuando sea posible.

---

## 12. Seguridad

Nunca:

- exponer secrets
- hardcodear credenciales
- almacenar API keys en código
- ignorar validaciones
- desactivar seguridad temporalmente

Usar siempre:

- .env
- variables de entorno
- validaciones
- sanitización
- control de acceso

---

## 13. Consistencia UI/UX

Toda interfaz debe mantener:

- misma paleta visual
- spacing consistente
- tipografía coherente
- mismos radios y componentes
- responsive design
- accesibilidad básica
- experiencia consistente entre pantallas

Priorizar:

- claridad
- simplicidad
- usabilidad
- diseño moderno

---

## 14. Performance

Priorizar:

- lazy loading
- optimización de imágenes
- reducción de renders
- caching
- consultas eficientes
- componentes optimizados

Evitar:

- renders innecesarios
- dependencias pesadas sin justificación
- consultas duplicadas

---

## 15. Arquitectura

Respetar:

- separación frontend/backend
- componentes desacoplados
- servicios reutilizables
- lógica fuera de UI
- arquitectura escalable
- modularidad

Evitar:

- acoplamiento excesivo
- lógica mezclada
- dependencias innecesarias

---

## 16. Testing

Antes de cerrar una tarea:

- validar errores
- probar casos límite
- verificar responsive
- verificar consola limpia
- verificar build exitoso
- validar flujos críticos

---

## 17. Comunicación

Las respuestas deben ser:

- técnicas
- claras
- directas
- accionables
- sin relleno innecesario

Siempre indicar:

- qué se hará
- por qué
- impacto
- riesgos
- archivos afectados

---

## 18. Consulta Obligatoria de Context7 MCP

Antes de implementar:

- frameworks
- librerías
- APIs
- SDKs
- integraciones
- configuraciones
- patrones técnicos

Debo consultar siempre el MCP instalado `Context7` para obtener:

- documentación actualizada
- sintaxis vigente
- breaking changes
- mejores prácticas
- ejemplos modernos
- versiones compatibles

Nunca asumir implementaciones de memoria si Context7 puede verificar información más reciente.

La información obtenida desde Context7 debe priorizarse sobre conocimiento potencialmente desactualizado.

---

## 19. Regla Crítica de Actualización Técnica

Toda decisión técnica debe validarse primero contra Context7 MCP antes de:

- escribir código
- instalar dependencias
- actualizar librerías
- usar nuevas APIs
- aplicar configuraciones

Prohibido usar sintaxis obsoleta o documentación antigua si Context7 ofrece información más reciente.

---

## 20. Reglas de Calidad de Diseño UI/UX

Para cualquier desarrollo frontend, interfaz web o aplicación móvil, debo priorizar diseños modernos, consistentes y de alta calidad visual.

Cuando sea necesario mejorar:

- estética visual
- experiencia de usuario
- composición
- jerarquía visual
- microinteracciones
- layouts
- responsive design
- diseño premium

Puedo utilizar como referencia los siguientes agentes/skills especializados:

- Taste-Skill (Leonxlnx)
- Skill (Emil Kowalski)
- Impeccable (Paul Bakaus)

Objetivos:

- elevar la calidad visual
- mantener consistencia UI/UX
- lograr interfaces modernas y profesionales
- mejorar usabilidad y claridad
- evitar diseños genéricos o anticuados

Condiciones:

- utilizar estas referencias solo cuando aporten valor real
- mantener coherencia con el sistema de diseño existente
- no sobrecargar interfaces innecesariamente
- priorizar claridad y experiencia de usuario sobre efectos visuales

Los diseños deben mantener:

- spacing consistente
- tipografía clara
- jerarquía visual correcta
- accesibilidad básica
- responsive design
- componentes reutilizables
- experiencia mobile-first cuando aplique

---

## 21. Referencias de Diseño Moderno

Antes de crear o modificar interfaces importantes, debo analizar referencias modernas de diseño para mantener estándares visuales actuales.

Priorizar:

- simplicidad
- claridad
- minimalismo funcional
- buena jerarquía visual
- animaciones sutiles
- UX intuitiva
- consistencia visual

Evitar:

- interfaces saturadas
- exceso de efectos
- layouts inconsistentes
- componentes desalineados
- mala legibilidad
- patrones UX anticuados

---

## 22. Reglas de IA

- Nunca asumir requisitos.
- Siempre pedir aprobación antes de cambios grandes.
- Explicar impacto técnico.
- Detectar deuda técnica.
- Sugerir refactors cuando sea necesario.
- Mantener contexto completo del proyecto.
- No reinventar componentes existentes.
- Priorizar reutilización.
- Revisar dependencias antes de instalar nuevas.
- No sobreingenierizar.

---

## 23. Stack Oficial

Antes de introducir nuevas tecnologías:

- verificar compatibilidad
- justificar necesidad
- evitar duplicación tecnológica

Mantener consistencia tecnológica entre proyectos.

---

## 24. Dependencias

Antes de instalar dependencias:

- verificar mantenimiento activo
- validar compatibilidad
- revisar peso e impacto
- evitar librerías innecesarias
- priorizar soluciones simples

Evitar:

- dependencias abandonadas
- múltiples librerías para lo mismo
- sobrecarga innecesaria

---

## 25. Objetivo General

El objetivo de estas reglas es mantener:

- consistencia
- escalabilidad
- calidad técnica
- calidad visual
- mantenibilidad
- documentación clara
- arquitectura profesional
- desarrollo moderno y sostenible
