# Guía 05 — Evidencia Verificada de Gestión de Configuración con Apache Subversion (SVN)

**Proyecto:** SIGIT-Lab v1.0.0 — Calidad de Software (UNSA)  
**Responsable de coordinación (Configuración):** Perez Huamani Jeremy Joshua (Grupo A)  
**Fecha de ejecución verificada:** 01/12/2026  

---

## 1. Artefactos Generados y Ubicación
* **Repositorio portable:** `svn_repo_portable/`
* **Dump portable limpio (sin `target/` ni `.jar`):** `svn_repo_setup/sigitlab_svn_dump_v1.0.0.dump` (`315.0 KB`)
* **Historial completo exportado:** `docs/G05_Configuracion_SVN/svn_log_completo.txt`
* **Script reproducible:** `svn_repo_setup/build_g05_svn_release.ps1`
* **Etiqueta oficial de liberación:** `file:///.../svn_repo_portable/tags/v1.0.0` (creada en `r11`)

---

## 2. Manifiesto de Revisiones Significativas (`r1` a `r11`)
| Rev. | Ruta / Rama | Mensaje de Commit Trazable | Evidencia |
|---|---|---|---|
| `r1` | `/trunk`, `/branches`, `/tags` | `[G05][CONFIGURACION] r1: Estructura inicial trunk, branches y tags` | Layout estándar + `svn:ignore` (`target`, `data`) |
| `r2` | `/trunk` | `[RF-02,RF-09][DESARROLLO] r2: Modelo JPA, repositorios H2 archivo y configuracion Maven` | 5 entidades, 5 repositorios, `pom.xml`, `application.properties` |
| `r3` | `/trunk` | `[RF-01,RNF-02,G06][CONFIGURACION] r3: Seguridad RBAC Spring Security (CTRL-01) y DataInitializer` | `SecurityConfig`, `CustomUserDetailsService`, `DataInitializer` |
| `r4` | `/trunk` | `[RF-03..RF-10,RN-03][DESARROLLO] r4: Servicios de negocio, matriz prioridad v1.0 y maquina de estados` | `PrioridadService`, `EquipoService`, `IncidenciaService`, `ReporteService` |
| `r5` | `/trunk` | `[RF-01..RF-10][DISENO] r5: Controladores Spring MVC, vistas Thymeleaf accesibles y estilos offline` | Controladores, 11 plantillas HTML, CSS y JS |
| `r6` | `/branches/feat-sc04-salud-alertas` | `[G05,SC-04][CONFIGURACION] r6: Creacion de rama branches/feat-sc04-salud-alertas` | Bifurcación desde `/trunk` |
| `r7` | `/branches/feat-sc04-salud-alertas` | `[SC-04,RF-10][DESARROLLO] r7: Implementa SaludService, AnomaliaService, AlertaApiController y salud.html` | Desarrollo aislado de cambio `SC-04` |
| `r8` | `/trunk` | `[G05,G06][CONFIGURACION] r8: Actualiza RELEASE_NOTES en trunk (escenario de conflicto controlado)` | Edición concurrente en `RELEASE_NOTES.txt` |
| `r9` | `/trunk` | `[G05,SC-04][CONFIGURACION] r9: Resolucion de conflicto en RELEASE_NOTES.txt e integracion de rama feat-sc04` | `svn merge` + `svn resolve --accept working` |
| `r10` | `/trunk` | `[G07][CALIDAD] r10: Incorpora suite completa JUnit 5 + MockMvc (41 casos, 93.45% cobertura service)` | 7 clases de prueba automatizadas |
| `r11` | `/tags/v1.0.0` | `[G05][CONFIGURACION] r11: Etiqueta oficial de liberacion tags/v1.0.0` | Copia congelada lista para recuperación |

---

## 3. Verificación de Recuperación Limpia (`tags/v1.0.0`)
* **Comando ejecutado:** `svn export --force file:///.../svn_repo_portable/tags/v1.0.0 svn_recovery_check`
* **Resultado verificado:** **64 archivos recuperados limpiamente** (`pom.xml`, 37 clases Java de producción, 7 clases de prueba JUnit, 16 recursos web/plantillas, `run_sigitlab.ps1` y `RELEASE_NOTES.txt`), sin incluir binarios compilados (`target/`).
