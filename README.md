# SIGIT-Lab v1.0.0 — Sistema Web de Gestión de Incidencias Tecnológicas en Laboratorios Académicos

**Asignatura:** Calidad de Software — Universidad Nacional de San Agustín de Arequipa (UNSA)  
**Docente:** Ing. José Rafael Delgado Bastida  
**Versión de liberación:** `v1.0.0` (Etiqueta SVN `tags/v1.0.0`, revisión `r11`, 01/12/2026)

---

## Integrantes y Roles del Equipo
| Integrante | Rol Principal | Responsabilidad en el Proyecto |
|---|---|---|
| **Condori Leon Joel Isaias** | Líder de Proyecto y Requisitos | Planificación, `G01` (ERS/RTM), `G02` (CCB y cambios), `G04` (dimensionamiento) |
| **Ccorimanya Zamata José Luis** | Arquitecto y Desarrollador Backend/UI | `G03` (SDD/UML), modelo JPA/H2, servicios, vistas Thymeleaf y `SC-04` |
| **Perez Huamani Jeremy Joshua** | Ingeniero de Configuración y Seguridad | `G05` (SVN `r1`–`r11`, ramas, conflicto, tag), `G06` (MAGERIT v3), Spring Security |
| **Vera Zapacayo Jhoer Luis** | Líder de Calidad y Pruebas (QA) | `G07` (JUnit 5 + JaCoCo), `G08` (Rendimiento), `G09` (Selenium E2E) y Dictamen |

---

## Funcionalidades Principales (`v1.0.0` — 100 % Offline)
* **Autenticación y RBAC (`RF-01`, `RNF-02`, `CTRL-01`):** Roles `SOLICITANTE` y `TECNICO` con contraseñas `BCrypt`, protección CSRF y bloqueo HTTP `403`.
* **Catálogo de Equipos (`RF-02`):** Consulta y alta de estaciones/switches por laboratorio (`LAB-A`, `LAB-B`) con unicidad de código.
* **Registro y Prioridad Determinista (`RF-03`, `RF-04`, `RF-07`, `RN-05`):** Matriz auditable `4×3` (`v1.0`) con elevación automática `RED + MEDIO → ALTA`.
* **Ciclo de Vida Auditado (`RF-06`, `RF-08`, `RN-03`, `RN-04`):** Máquina estricta `REGISTRADA → ASIGNADA → EN_ATENCION → RESUELTA → CERRADA` + acción atómica **`Tomar y atender`** (`SC-04`) y sugerencia de soluciones previas.
* **Reporte de Recurrencia (`RF-10`, `RN-07`):** Ranking imprimible por equipo (`/reportes/recurrencia`).
* **Dashboard Mensual de Salud Operativa y Alertas (`SC-04`):** Índice determinista `0–100` por PC y laboratorio (`/reportes/salud?mes=YYYY-MM`), medidores SVG 100 % offline, mapa de calor, evolución de 6 meses, motor de anomalías (`ANO-01..04`, `SALUD-01`) y endpoint `/api/alertas/resumen` con badge en tiempo real.

---

## Ejecución Rápida (JDK 17)
```powershell
cd trunk
.\run_sigitlab.ps1
```
Abrir **`http://localhost:8080/login`**.

| Usuario | Contraseña | Rol |
|---|---|---|
| `solicitante1` / `solicitante2` | `Solicitante123!` | `SOLICITANTE` |
| `tecnico1` | `Tecnico123!` | `TECNICO` |

---

## Verificación Automatizada Reproducible (Resultados Verificados)
1. **Pruebas Unitarias + Integración + Cobertura (`G07`):**
   ```powershell
   $env:JAVA_HOME='C:\Program Files\Java\jdk-17'
   cd trunk
   & 'C:\Program Files\NetBeans-19\netbeans\java\maven\bin\mvn.cmd' -o -B test package
   ```
   *Resultado real:* **41/41 PASSED**, cobertura de líneas `edu.unsa.sigitlab.service` = **93.45 %** (`442/473`), global = **85.82 %** (`781/910`).
2. **Pruebas E2E Automatizadas Selenium (`G09`):**
   ```powershell
   & '..\lab09_selenium\.venv\Scripts\pytest.exe' -v docs\G09_Selenium\test_sigitlab_selenium.py `
     --html=docs\G09_Selenium\reporte_selenium_g09.html --self-contained-html
   ```
   *Resultado real:* **10/10 PASSED** en `26.11 s` + 6 capturas PNG reales en `docs/G09_Selenium/capturas/`.
3. **Pruebas de Rendimiento y Concurrencia (`G08`):**
   ```powershell
   python docs\G08_Rendimiento\run_g08_benchmark.py
   ```
   *Resultado real:* `35,693` solicitudes (`0.0 %` error), carga nominal `p95 = 35.5 ms`, estrés 25 VU `p95 = 59.4 ms`, pico 40 VU `p95 = 42.7 ms`, estabilidad `p95 = 10.3 ms` (`RNF-01 <= 2000 ms` cumplido). Plan Apache JMeter en `docs/G08_Rendimiento/SIGIT_Lab_Plan_G08.jmx`.

---

## Estructura del Repositorio y Evidencias (`G01`–`G09`)
* `trunk/` — Código fuente Spring Boot `v1.0.0`, pruebas JUnit, `run_sigitlab.ps1`, reportes Surefire y JaCoCo.
* `svn_repo_portable/` y `svn_repo_setup/sigitlab_svn_dump_v1.0.0.dump` (`315 KB`) — Repositorio SVN (`G05`, `r1`–`r11`, `tags/v1.0.0`).
* `docs/G01_Requerimientos/` — ERS IEEE 830, Matriz de Trazabilidad y guion de validación.
* `docs/G02_Gestion_Cambios/` — Gestión de requisitos y solicitudes `SC-01`–`SC-04`.
* `docs/G03_Analisis_Diseno/` — SDD y 4 diagramas UML PNG.
* `docs/G04_Dimensionamiento/` — Libro Excel NESMA, COSMIC y COCOMO II (S/) + memoria técnica.
* `docs/G05_Configuracion_SVN/` — Log completo `r1`–`r11` y evidencia de conflicto/recuperación.
* `docs/G06_Riesgos_MAGERIT/` — Análisis MAGERIT v3 y verificación de controles `CTRL-01..05`.
* `docs/G07_Pruebas_Unitarias/` — Evidencia JUnit 5 + JaCoCo y regresión `DEF-01`.
* `docs/G08_Rendimiento/` — Plan `.jmx`, script benchmark, JSON y reporte de rendimiento.
* `docs/G09_Selenium/` — Suite `pytest` + Selenium, reporte HTML autocontenido, 6 capturas y dictamen.
* `docs/Manual_Usuario.md`, `docs/Manual_Tecnico.md`, `docs/Registro_Defectos.md`, `docs/Dictamen_Liberacion_y_Limitaciones.md`, `docs/REFERENCIAS_BIBLIOGRAFICAS.md`.
* `SIGIT_Lab_Informe_Final.docx` / `SIGIT_Lab_Informe_Final.pdf` / `SIGIT_Lab_Gestion_y_ERS_Final.xlsx` / `SIGIT_Lab_Entrega_Final_v1.0.0.zip`.
