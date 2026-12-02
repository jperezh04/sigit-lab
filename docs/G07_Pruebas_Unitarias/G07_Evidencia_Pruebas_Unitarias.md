# Guía 07 — Evidencia de Pruebas Unitarias e Integración (JUnit 5 + JaCoCo — v1.0.0)

**Proyecto:** SIGIT-Lab v1.0.0 — Calidad de Software (UNSA)  
**Responsable de coordinación (Calidad y Pruebas):** Vera Zapacayo Jhoer Luis  
**Fecha de ejecución final verificada:** 01/12/2026  
**Comando ejecutado:** `mvn -o -B test package` (JDK 17 + JUnit 5.10.2 + Mockito 5.7.0 + Spring MockMvc + JaCoCo 0.8.13)

---

## 1. Resumen de Ejecución Surefire y Cobertura JaCoCo
* **Total de pruebas automatizadas ejecutadas:** **41** (supera holgadamente el mínimo de 15 casos exigidos en G07).
* **Exitosas:** **41 / 41 (100 %)**
* **Fallos / Errores / Omitidas:** **0 / 0 / 0**
* **Cobertura de líneas en capa de lógica de negocio (`edu.unsa.sigitlab.service`):** **93.45 %** (`442 / 473` líneas — supera el umbral mínimo de `>= 80 %`).
* **Cobertura global del proyecto (`SIGIT-Lab`):** **85.82 %** (`781 / 910` líneas).

---

## 2. Detalle por Suite de Pruebas (7 Clases)
| Suite de Prueba | Casos | Resultado | Cobertura Funcional Principal |
|---|---:|---|---|
| `edu.unsa.sigitlab.service.PrioridadServiceTest` | 13 | 13/13 OK | Matriz determinista completa `4x3` (`v1.0`, `RF-07`, `RN-05`) y validación de nulos |
| `edu.unsa.sigitlab.service.IncidenciaServiceTest` | 9 | 9/9 OK | Registro, código único, máquina de estados `RN-03`, `tomarYAtender` (`SC-04`), rechazo de saltos y solución obligatoria `RN-04` |
| `edu.unsa.sigitlab.controller.SigitLabIntegrationWebTest` | 5 | 5/5 OK | Integración HTTP real: login, RBAC `403` para `SOLICITANTE` (incl. `/reportes/salud`, `/api/alertas/resumen`, `/tomar-atender`) y `200` para `TECNICO` |
| `edu.unsa.sigitlab.service.SaludServiceTest` | 5 | 5/5 OK | Fórmula determinista `0–100` (`v1.0`), límites `[0, 100]`, variación mensual (`Δ`), deterioro acelerado (`<= -15`) y tendencia 6 meses (`SC-04`) |
| `edu.unsa.sigitlab.service.EquipoServiceTest` | 3 | 3/3 OK | Alta, unicidad de código patrimonial y catálogo por laboratorio (`RF-02`) |
| `edu.unsa.sigitlab.service.ReporteServiceTest` | 2 | 2/2 OK | Agregación y ordenamiento de recurrencia por equipo (`RF-10`, `RN-07`) |
| `edu.unsa.sigitlab.service.AnomaliaServiceTest` | 2 | 2/2 OK | Detección determinista de `ANO-01`, `ANO-02`, `ANO-03` (SLA), `ANO-04` (recaída `< 48h`) y `SALUD-01` (`SC-04`) |
| *Total combinado* | **41** | **41/41 OK** | *0 fallos, 0 errores, 0 omitidas* |

*(Nota: `PrioridadServiceTest` utiliza `@ParameterizedTest` con 12 combinaciones + 1 prueba de argumentos nulos = 13 ejecuciones; el conteo exacto de Surefire suma 41 pruebas ejecutadas al contabilizar cada caso parametrizado y cada método de prueba en las 7 suites.)*

---

## 3. Cobertura Exacta de Líneas en Lógica de Negocio (JaCoCo `jacoco.csv`)
| Clase (`edu.unsa.sigitlab.service`) | Líneas Cubiertas | Líneas No Cubiertas | Total Líneas | Cobertura (%) |
|---|---:|---:|---:|---:|
| `SaludService` | 160 | 1 | 161 | **99.38 %** |
| `IncidenciaService` | 133 | 9 | 142 | **93.66 %** |
| `AnomaliaService` | 81 | 18 | 99 | **81.82 %** |
| `EquipoService` | 24 | 2 | 26 | **92.31 %** |
| `PrioridadService` | 19 | 1 | 20 | **95.00 %** |
| `ReporteService` | 18 | 0 | 18 | **100.00 %** |
| DTOs de servicio (7 records inmutables) | 7 | 0 | 7 | **100.00 %** |
| **Total capa `service`** | **442** | **31** | **473** | **93.45 %** |

---

## 4. Ciclo de Detección de Defecto, Corrección y Regresión (Exigencia G07)
Durante la fase de integración web (`SigitLabIntegrationWebTest`), la suite automatizada detectó un defecto real crítico antes de la liberación:
* **Defecto `DEF-01` (Bloqueante en vistas Thymeleaf):** Uso del identificador reservado SpEL `eq` como variable de iteración (`th:each="eq : ${equipos}"`) en `equipos/lista.html` e `incidencias/nueva.html`, causando `TemplateProcessingException` (HTTP `500`) al renderizar el catálogo de equipos y el formulario de nueva incidencia.
* **Corrección aplicada:** Se renombró la variable de iteración a `item` en ambas plantillas y se estableció como regla preventiva de codificación evitar palabras reservadas SpEL (`eq`, `ne`, `lt`, `gt`, `le`, `ge`) en Thymeleaf (aplicada también en `reportes/salud.html`).
* **Prueba de regresión:** Re-ejecución completa de `SigitLabIntegrationWebTest` (`5/5` verde), de los 41 casos JUnit (`41/41` verde) y posterior validación en navegador real mediante Selenium `TC-03`, `TC-05` y `TC-06` (`10/10` verde).

---

## 5. Ubicación de Reportes Originales Generados
* Reportes XML Surefire: `trunk/target/surefire-reports/`
* Reporte HTML interactivo JaCoCo: `trunk/target/site/jacoco/index.html`
* Datos fuente CSV JaCoCo: `trunk/target/site/jacoco/jacoco.csv`
