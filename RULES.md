# RULES - Normas de Desarrollo

Este documento establece las reglas obligatorias para el desarrollo del proyecto **botGridBinance01**. Todo agente (IA o humano) debe cumplir estas normas.

## 1. Documentación Exhaustiva
*   Cualquier cambio significativo en la lógica o arquitectura debe reflejarse en los archivos `.md` correspondientes (`01_PROJECT_PRD.md`, `03_SYSTEM_SPEC.md`, etc.).
*   Los archivos de documentación deben estar numerados para mantener el orden.

## 2. Estructura de Archivos
*   Se debe respetar la estructura de carpetas actual (`backend/bot`, `backend/api`, `backend/db`, `backend/frontend`).
*   No se deben crear nuevos archivos `.md` en la raíz sin una justificación clara y aprobación del usuario.

## 3. Persistencia en Git
*   Cada vez que se complete una tarea estable o un conjunto de cambios coherentes, se debe realizar:
    *   `git add .`
    *   `git commit -m "descripción clara del cambio"`
    *   `git push`

## 4. Aprobación de Cambios
*   Antes de realizar cambios profundos en el código (especialmente en la lógica financiera o de ejecución), se debe presentar un **Plan de Implementación** y esperar la aprobación del usuario.

## 5. Gestión de Errores
*   Ante un error inesperado o comportamiento errático, **detenerse y analizar**.
*   Proponer una solución definitiva en lugar de parches rápidos.
*   Documentar el error y la solución en el `08_CHANGELOG.md` si es relevante.

## 6. Seguridad
*   **NUNCA** incluir claves privadas o API keys directamente en el código. Usar siempre el archivo `.env`.
*   Mantener el archivo `.env.example` actualizado con las variables necesarias.
