# Guía 01 — Instrumentos de Elicitación y Lista de Revisión Cruzada de la ERS

**Proyecto:** SIGIT-Lab — Calidad de Software (UNSA)  
**Estado de referencia:** 24/11/2026  

> **Declaración de transparencia:** El proyecto se desarrolla sobre un **escenario académico representado**. Los instrumentos siguientes están listos para aplicarse a participantes representados (o docentes/estudiantes del entorno de laboratorio), debiendo registrarse las respuestas reales obtenidas y las firmas/conformidad de los cuatro integrantes antes de emitir la línea base final.

---

## Técnica 1: Guion de Entrevista Semiestructurada (Usuario Representado — Rol Técnico / Docente de Lab)
* **Objetivo:** Validar el flujo de atención de incidencias, criterios de prioridad y necesidad de reporte de recurrencia.
* **Duración estimada:** 15 minutos.
* **Preguntas guía:**
  1. ¿Cómo se reportan actualmente las fallas de hardware, software o red en los laboratorios de cómputo y qué datos suelen omitirse? *(Deriva RF-03, RF-04)*
  2. ¿Por qué es necesario identificar cada estación por un código único? *(Deriva RF-02, RF-09, RN-06)*
  3. ¿Qué criterios determinan que una falla de red de impacto medio deba priorizarse por encima de una falla individual de software? *(Deriva RF-07, RN-05)*
  4. ¿Qué validaciones mínimas deberían impedirse antes de dar por cerrada una incidencia? *(Deriva RF-08, RN-03, RN-04)*
  5. ¿Qué período e indicadores resultan útiles para identificar equipos con fallas recurrentes? *(Deriva RF-10, RN-07)*
* **Registro de aplicación:** `[ ] Aplicada` — Fecha: `____/____/2026` — Participante representado: `____________________` — Hallazgos clave: `________________________________________`

---

## Técnica 2: Ficha de Observación / Cuestionario Estructurado (Usuario Representado — Rol Solicitante)
* **Objetivo:** Evaluar facilidad de registro de incidencias, comprensión de categorías/impactos y seguimiento del estado del ticket (`RNF-05`).
* **Ítems de verificación:**
  1. Tiempo estimado para iniciar sesión y localizar el código del equipo en el catálogo (`RF-01`, `RF-02`).
  2. Claridad en la selección de categoría (`HARDWARE`, `SOFTWARE`, `RED`, `ENERGIA_PERIFERICOS`) e impacto (`ALTO`, `MEDIO`, `BAJO`).
  3. Comprensión de los mensajes de error cuando la descripción es insuficiente (`RF-04`).
  4. Facilidad para consultar únicamente sus propias incidencias y su historial de cambios (`RF-05`, `RN-01`).
* **Registro de aplicación:** `[ ] Aplicada` — Fecha: `____/____/2026` — Participante representado: `____________________` — Hallazgos clave: `________________________________________`

---

## Lista de Revisión Cruzada de la ERS (Línea Base `LB-02`)
| Criterio de inspección G01 | Estado | Observación / Conflicto resuelto |
|---|---|---|
| 10 RF completos con criterio de aceptación verificable | Conforme | RF-01 a RF-10 alineados entre Word, Excel y código |
| 5 RNF medibles y sincronizados | Conforme | RNF-01 completado (`p95 <= 2 s`, `error <= 1 %`, 10 usuarios / 5 min) |
| Reglas de negocio completas sin campos vacíos | Conforme | `RN-03` completada (máquina de estados estricta + `HistorialEstado`) |
| Matriz de prioridad sin ambigüedades | Conforme | Tabla `v1.0` de 12 combinaciones (`4 categorías x 3 impactos`) cerrada |
| Mapeo RF–PB sin asociaciones forzadas | Conforme | `RF-09` (soporte catálogo) y `RF-10` (reporte transversal) clasificados correctamente |

**Conformidad del equipo (completar/firmar por los 4 integrantes):**
* Condori Leon Joel Isaias (Requisitos y Cambios): `[ ] Revisado y conforme` — Fecha: `24/11/2026`
* Ccorimanya Zamata José Luis (Diseño y Modelado): `[ ] Revisado y conforme` — Fecha: `24/11/2026`
* Perez Huamani Jeremy Joshua (Configuración y Riesgos): `[ ] Revisado y conforme` — Fecha: `24/11/2026`
* Vera Zapacayo Jhoer Luis (Pruebas y Calidad): `[ ] Revisado y conforme` — Fecha: `24/11/2026`
