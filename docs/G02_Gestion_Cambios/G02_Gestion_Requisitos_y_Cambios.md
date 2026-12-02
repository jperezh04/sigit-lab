# Guía 02 — Gestión de Requisitos y Control de Cambios (SIGIT-Lab)

**Responsable de coordinación:** Condori Leon Joel Isaias  
**Proyecto:** SIGIT-Lab (Calidad de Software — UNSA)  
**Fecha de actualización:** 01/12/2026 (Línea base `v1.0.0`)  

---

## 1. Flujo de Estados del Requisito (G02)
Todo requisito y solicitud de cambio sigue el ciclo formal:
`REGISTRADO` → `ANALIZADO` → `APROBADO / RECHAZADO` → `IMPLEMENTADO` → `VERIFICADO` → `CERRADO`

---

## 2. Seguimiento de Cinco Requisitos Clave (Muestra Trazable G02)
| ID | Requisito | Estado al 24/11/2026 | Artefacto de diseño | Implementación / Código | Verificación (G07) |
|---|---|---|---|---|---|
| RF-01 | Iniciar y cerrar sesión por rol | VERIFICADO | SDD Sec. 4 / `SecurityConfig` | `SecurityConfig.java`, `CustomUserDetailsService.java` | `SigitLabIntegrationWebTest` |
| RF-03 | Registrar incidencia persistente | VERIFICADO | `CU-01` / `Incidencia` | `IncidenciaService.registrarIncidencia()` | `IncidenciaServiceTest#debeRegistrarIncidenciaValida` |
| RF-06 | Asignar y atender incidencia | VERIFICADO | `CU-02` / Máquina de estados `RN-03` | `IncidenciaService.asignarTecnico()` / `iniciarAtencion()` | `IncidenciaServiceTest#debeCompletarCicloDeVidaCompleto` |
| RF-07 | Calcular prioridad determinista | VERIFICADO | Tabla decisión `v1.0` (`RN-05`) | `PrioridadService.calcularPrioridad()` | `PrioridadServiceTest` (12 combinaciones) |
| RF-08 | Registrar solución y cerrar | VERIFICADO | `CU-03` / `RN-04` | `IncidenciaService.registrarSolucion()` / `cerrarIncidencia()` | `IncidenciaServiceTest#debeExigirSolucionAntesDeCerrar` |

---

## 3. Registro de Solicitudes de Cambio (SC)
*(Nota de integridad: las solicitudes SC-01 y SC-02 reflejan decisiones técnicas reales incorporadas al diseño e implementación del producto; SC-03 documenta el caso de cambio implementado y reprobado requerido por G02 para verificar la detección por regresión antes de pasar a cierre.)*

| ID Cambio | Solicitante / Fecha | Descripción del cambio | Requisito afectado | Decisión (CCB) | Resultado de verificación | Estado |
|---|---|---|---|---|---|---|
| SC-01 | Condori / 19/11/2026 | Formalizar la elevación de prioridad `RED + MEDIO -> ALTA` dentro de matriz completa `4x3` versionada (`v1.0`) para eliminar ambigüedad. | RF-07, RN-05 | **APROBADO** | `PrioridadServiceTest` valida las 12 combinaciones (100 % verde). | VERIFICADO |
| SC-02 | Perez / 21/11/2026 | Definir explícitamente `RN-03` (máquina estricta de estados sin saltos + auditoría obligatoria en `HistorialEstado`) y corregir métrica `RNF-01` sincronizada. | RF-06, RF-08, RN-03, RNF-01, RNF-04 | **APROBADO** | `IncidenciaServiceTest#debeRechazarTransicionesInvalidas` verifica rechazo de saltos y preservación de estado. | VERIFICADO |
| SC-03 *(Caso controlado G02)* | Vera / 24/11/2026 | Propuesta de permitir cierre directo desde `EN_ATENCION` sin pasar por `RESUELTA` ni exigir solución obligatoria para agilizar tickets menores. | RF-08, RN-03, RN-04, RNF-04 | **IMPLEMENTADO EN PRUEBA Y REPROBADO** | Al evaluarse contra `RN-04` y `RNF-04`, viola integridad y trazabilidad de solución; rechazado en comité de cambios y revertido. | RECHAZADO / REVERTIDO |
| SC-04 *(Innovación controlada v1.0.0)* | Perez / 01/12/2026 | Incorporar Dashboard Mensual de Salud Operativa por Laboratorio/PC (`0–100`, fórmula determinista `v1.0`, evolución 6 meses), detección determinista de anomalías (`ANO-01..04`), alertas en tiempo real (`/api/alertas/resumen`), acción rápida `Tomar y atender` respetando `RN-03`, y sugerencia de soluciones previas en el mismo equipo. | RF-06, RF-10, RNF-01, RNF-02, RNF-05 | **APROBADO (CCB)** | Desarrollado en rama SVN `branches/feat-sc04-salud-alertas` (`r6`–`r7`), integrado a `trunk` con resolución de conflicto en `r9`, validado por 41 pruebas JUnit (`93.45 %` cobertura `service`) y suite E2E Selenium `TC-08`/`TC-10` (100 % verde). | CERRADO |
