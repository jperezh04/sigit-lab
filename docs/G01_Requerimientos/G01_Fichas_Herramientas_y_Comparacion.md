# Guía 01 — Comparación y Fichas Técnicas de Herramientas (SIGIT-Lab)

**Proyecto:** SIGIT-Lab — Calidad de Software (UNSA)  
**Fecha:** 24/11/2026  

---

## 1. Comparación de Decisiones Tecnológicas
| Aspecto | Opción Seleccionada | Alternativa Comparada | Sustento Técnico |
|---|---|---|---|
| Plataforma Backend | **Java 17 + Spring Boot 3.2.5** | Node.js / Express | El enunciado prioriza Java para JUnit nativo, tipado estricto y trazabilidad con Maven/JaCoCo. |
| Motor de Persistencia | **H2 Database (modo archivo `./data/sigitlab`)** | H2 in-memory (`jdbc:h2:mem`) | H2 en modo archivo conserva todos los registros tras reiniciar la aplicación (`RNF-03`), sin requerir servidor externo. |
| Control de Versiones | **Apache Subversion (SVN) / TortoiseSVN** | Git | SVN es exigencia obligatoria de la Guía 05; Git se mantiene únicamente como referencia comparativa. |

---

## 2. Fichas Técnicas de Herramientas (Entregable 2)
| Herramienta | Versión Exacta | Finalidad en SIGIT-Lab | Procedencia / Licencia | Configuración y Archivos Generados |
|---|---|---|---|---|
| **Java JDK** | OpenJDK 17.0.8 | Compilación y ejecución del backend Spring Boot | Oracle/OpenJDK — GPLv2 w/ Classpath Exception | `JAVA_HOME=C:\Program Files\Java\jdk-17`; código fuente en `trunk/src/main/java` |
| **Apache Maven** | 3.x (integrado NetBeans 19) | Gestión de dependencias, ciclo de compilación, empaquetado y pruebas | Apache Software Foundation — Apache 2.0 | `trunk/pom.xml`; artefactos compilados en `trunk/target/` |
| **Spring Boot / MVC / Security / Data JPA** | 3.2.5 (Spring Security 6.2.4) | Framework web por capas, RBAC (`SOLICITANTE`/`TECNICO`), CSRF y ORM Hibernate | VMware / Broadcom — Apache 2.0 | `trunk/src/main/resources/application.properties`, `SecurityConfig.java` |
| **Thymeleaf** | 3.1 (vía Spring Boot 3.2.5) | Motor de plantillas HTML5 del lado del servidor | Thymeleaf — Apache 2.0 | `trunk/src/main/resources/templates/**/*.html` |
| **H2 Database** | 2.2.224 | Persistencia local en archivo (`./data/sigitlab.mv.db`) | H2 Group — MPL 2.0 / EPL 1.0 | `spring.datasource.url=jdbc:h2:file:./data/sigitlab` |
| **JUnit 5 + Mockito** | JUnit Jupiter 5.10.2 / Mockito 5.7.0 | Pruebas unitarias e integración (`G07`) | JUnit Team / Mockito — EPL 2.0 / MIT | `trunk/src/test/java/...`; reportes XML en `trunk/target/surefire-reports/` |
| **JaCoCo** | 0.8.13 | Medición objetiva de cobertura de líneas y ramas (`G07`) | Mountainminds / Eclipse — EPL 2.0 | Configurado en `pom.xml`; reportes en `trunk/target/site/jacoco/` |
| **Apache Subversion (SVN) / TortoiseSVN** | Planificado v1.14+ | Control de versiones `trunk/branches/tags`, ramas, conflictos y tag (`G05`) | Apache Software Foundation — Apache 2.0 | Política y script en `svn_repo_setup/` (pendiente ejecución local TortoiseSVN) |
| **Python (`matplotlib`, `python-docx`, `openpyxl`)** | Python 3.10.8 | Generación reproducible de diagramas PNG, Excel ERS y Word consolidado | PSF / BSD / MIT | `build_diagrams.py`, `build_excel_and_word.py` |
