# Dictamen Final de Liberación, Limitaciones y Declaración de Integridad — SIGIT-Lab v1.0.0

**Proyecto:** SIGIT-Lab — Sistema web de gestión de incidencias tecnológicas en laboratorios académicos  
**Asignatura:** Calidad de Software — Universidad Nacional de San Agustín de Arequipa (UNSA)  
**Docente:** Ing. José Rafael Delgado Bastida  
**Versión evaluada:** `v1.0.0` (etiqueta SVN `tags/v1.0.0`, revisión `r11`)  
**Fecha del dictamen:** 01/12/2026

---

## 1. Dictamen Oficial de Liberación
**DECISIÓN: APROBADO PARA LIBERACIÓN `v1.0.0` (ENTREGABLE FINAL).**

El producto cumple integralmente los requisitos funcionales (`RF-01`–`RF-10`), no funcionales (`RNF-01`–`RNF-05`), reglas de negocio (`RN-01`–`RN-07`), controles de seguridad MAGERIT (`CTRL-01`–`CTRL-05`), innovación aprobada (`SC-04`) y umbrales cuantitativos de las nueve guías de laboratorio (`G01`–`G09`):

| Guía | Criterio Mínimo de Aceptación | Resultado Verificado en `v1.0.0` | Estado |
|---|---|---|---|
| **G01** | `>= 10` RF, `>= 5` RNF, `2` roles, `3` procesos (`PB-01..03`) | 10 RF + 5 RNF + 7 RN + 2 roles + 3 procesos (`ERS` + `RTM`) | **CUMPLE** |
| **G02** | Flujo formal, seguimiento `>= 5` RF, `>= 2` SC + 1 reprobada | 5 RF trazados + `SC-01`, `SC-02`, `SC-03` (reprobada/revertida), `SC-04` (aprobada/cerrada) | **CUMPLE** |
| **G03** | SDD, arquitectura, `4` diagramas UML, prototipos UI | SDD completo + 4 UML PNG + 6 capturas UI reales de producción | **CUMPLE** |
| **G04** | NESMA FPA, COSMIC CFP, COCOMO II y costos en S/ | `83 PFA`, `81 CFP`, `5,603 SLOC` reales, `13.01 PM` (`S/ 104,080.00`), escenarios 1 y 3 personas + `±20 %` | **CUMPLE** |
| **G05** | SVN `trunk/branches/tags`, `>= 8` rev., conflicto, tag, recuperación | `11` revisiones (`r1`–`r11`), rama `feat-sc04`, conflicto resuelto en `r9`, `tags/v1.0.0`, dump `315 KB`, `64` archivos recuperados | **CUMPLE** |
| **G06** | MAGERIT v3 (activos, amenazas, matriz antes/después, controles) | 6 activos, 8 amenazas, matriz riesgo inherente vs. residual y 5 controles implementados (`CTRL-01..05`) | **CUMPLE** |
| **G07** | `>= 15` pruebas JUnit, `>= 80 %` cobertura negocio, defecto + regresión | **41/41** JUnit 5 + MockMvc (`0` fallos), **93.45 %** cobertura en `service` (`85.82 %` global), `DEF-01` corregido y verificado | **CUMPLE** |
| **G08** | Plan `.jmx`, 4 escenarios (`p95 <= 2s`, `error <= 1%`), mejora antes/después | Plan JMeter `SIGIT_Lab_Plan_G08.jmx` + `35,693` reqs medidas (`0.0 %` error, carga `p95 = 35.5 ms`, pico 40 VU `42.7 ms`, `-77.5 %` p95 vs frío) | **CUMPLE** |
| **G09** | `>= 8` pruebas automatizadas Selenium, regresión, dictamen | **10/10** Selenium WebDriver + `pytest-html` en `26.11 s` + 6 capturas reales + regresión `SC-04` verde | **CUMPLE** |

---

## 2. Limitaciones Conocidas y Mejoras Futuras
1. **Motor H2 embebido en modo archivo:** Apropiado para laboratorios locales y concurrencia moderada (`<= 40 VU`), pero para un despliegue institucional multi-sede con escrituras concurrentes elevadas se recomienda migrar el datasource a PostgreSQL (cambio aislado en `pom.xml` y `application.properties`).
2. **Entorno de ejecución de `G08`:** Aunque se entregó el plan oficial `docs/G08_Rendimiento/SIGIT_Lab_Plan_G08.jmx` compatible con Apache JMeter 5.6.x, el binario CLI `jmeter` no estaba instalado en el equipo local; las métricas reales fueron obtenidas mediante el harness concurrente multihilo reproducible `run_g08_benchmark.py` ejecutando las mismas 4 transacciones y perfiles de carga/estrés/pico/estabilidad contra `sigit-lab-1.0.0.jar`.
3. **Notificaciones push / correo electrónico:** Las alertas (`ANO-01..04` y `SALUD-01`) operan en tiempo real dentro de la interfaz web (`/api/alertas/resumen` cada `15 s`) manteniendo la restricción **100 % offline**; en una versión futura `v2.0` con red institucional podrían acoplarse notificaciones SMTP o WebSocket.
4. **Cuentas de demostración:** Las credenciales semilla de `DataInitializer` son exclusivamente para evaluación académica y deben reemplazarse o desactivarse en despliegue real.

---

## 3. Componentes de Terceros y Licencias (Software Libre / Open Source)
| Componente | Versión | Licencia | Uso en SIGIT-Lab |
|---|---|---|---|
| Spring Boot / Spring Security / Spring Data JPA | `3.2.5` | Apache License 2.0 | Framework web, seguridad RBAC/CSRF y capa ORM |
| Hibernate ORM | `6.4.x` | LGPL 2.1 | Persistencia JPA |
| Thymeleaf | `3.1.x` | Apache License 2.0 | Motor de plantillas HTML del lado del servidor |
| H2 Database Engine | `2.2.224` | MPL 2.0 / EPL 1.0 | Base de datos relacional embebida en modo archivo |
| JUnit 5 & Mockito | `5.10.2` / `5.7.0` | EPL 2.0 / MIT | Pruebas unitarias y mocks (`G07`) |
| JaCoCo | `0.8.13` | EPL 2.0 | Medición de cobertura de código (`G07`) |
| Selenium WebDriver & `pytest` | `4.52.0` / `9.2.0` | Apache 2.0 / MIT | Pruebas E2E automatizadas (`G09`) |

---

## 4. Declaración Transparente de Uso de Asistencia de IA y Acciones Humanas Pendientes
* **Asistencia técnica empleada:** Se empleó asistencia de IA generativa como apoyo de ingeniería, refactorización, generación de pruebas automatizadas y estructuración documental bajo supervisión y verificación técnica. **Todas las ejecuciones técnicas reportadas** (`mvn test package` 41/41, JaCoCo `93.45 %`, SVN `r1`–`r11` + dump `315 KB`, benchmark `G08` de `35,693` solicitudes, y Selenium `10/10` con 6 capturas PNG) **fueron ejecutadas realmente sobre el código y binario entregados**.
* **Cero fabricación de evidencia humana:** No se inventaron firmas, actas falsas ni horas ficticias. Antes de la sustentación, los integrantes del equipo completan manualmente:
  1. Registro individual de horas reales en la hoja `Bitacora_Individual` de `SIGIT_Lab_Gestion_y_ERS_Final.xlsx`.
  2. Revisión y conformidad final de cada integrante según su rol asignado (Condori, Ccorimanya, Perez, Vera).
  3. Evidencia de carga del paquete en el aula virtual antes del cierre.
