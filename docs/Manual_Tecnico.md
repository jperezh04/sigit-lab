# Manual Técnico y de Despliegue — SIGIT-Lab v1.0.0

**Proyecto:** SIGIT-Lab (Calidad de Software — UNSA)  
**Versión:** `1.0.0` (`tags/v1.0.0` en SVN, revisión `r11`)  
**Fecha:** 01/12/2026

---

## 1. Arquitectura y Stack Tecnológico
SIGIT-Lab sigue una arquitectura **monolítica en capas (MVC + Servicio + Repositorio)** sobre JVM, diseñada para operar **100 % offline** sin dependencias externas en tiempo de ejecución:

| Capa | Tecnología / Versión | Responsabilidad |
|---|---|---|
| Lenguaje / Runtime | Java SE 17 (JDK 17) | Ejecución JVM y tipado estricto |
| Framework Web & DI | Spring Boot `3.2.5` (Spring MVC) | Controladores HTTP, validación Bean Validation, servidor Tomcat embebido |
| Seguridad | Spring Security 6 (`BCrypt`, CSRF, RBAC) | Autenticación basada en formulario, sesiones HTTP, autorización por roles (`SOLICITANTE`, `TECNICO`) |
| Vistas SSR | Thymeleaf 3 + HTML5 semántico + CSS/JS vanilla | Renderizado del lado del servidor, accesibilidad WCAG AA, SVG inline sin CDNs |
| Persistencia ORM | Spring Data JPA / Hibernate 6 (`open-in-view=false`) | Mapeo objeto-relacional y consultas `JOIN FETCH` anti-N+1 |
| Base de Datos | H2 `2.2.224` en **modo archivo** (`./data/sigitlab`) | Persistencia real en disco (`RNF-03`), esquema gestionado (`ddl-auto=update`) |
| Construcción y QA | Maven `3.9.x`, JUnit 5, Mockito, MockMvc, JaCoCo `0.8.13` | Compilación, empaquetado fat JAR, pruebas unitarias/integración y cobertura |
| E2E y Rendimiento | Selenium WebDriver `4.52` + `pytest`, Apache JMeter `.jmx` | Verificación automatizada de extremo a extremo y pruebas de concurrencia |

---

## 2. Estructura de Paquetes (`trunk/src/main/java/edu/unsa/sigitlab`)
* `config/` — `SecurityConfig` (RBAC, headers de seguridad, CSP, `BCryptPasswordEncoder`), `DataInitializer` (semilla idempotente de usuarios, 2 laboratorios, 4 equipos y tickets iniciales/históricos).
* `model/` — Entidades JPA: `Usuario`, `Laboratorio`, `Equipo`, `Incidencia`, `HistorialEstado` y enumeraciones `RolUsuario`, `EstadoEquipo`, `CategoriaIncidencia`, `NivelImpacto`, `Prioridad`, `EstadoIncidencia`.
* `repository/` — Repositorios Spring Data JPA. `IncidenciaRepository` expone consultas optimizadas con `JOIN FETCH` (`findByFechaRegistroBetweenWithEquipo`, `findAllWithDetailsOrderByFechaDesc`) para evitar consultas N+1.
* `service/` — Lógica de negocio pura:
  * `PrioridadService`: matriz determinista `4x3` versión `v1.0` (`RF-07`, `RN-05`).
  * `EquipoService`: gestión de catálogo y validación de código único (`RF-02`).
  * `IncidenciaService`: registro, búsqueda filtrada, máquina de estados estricta (`RN-03`), `tomarYAtender` atómico (`SC-04`), validación de solución (`RN-04`) y sugerencia de soluciones previas.
  * `ReporteService`: agregación de recurrencia por equipo (`RF-10`, `RN-07`).
  * `SaludService`: cálculo determinista mensual `0–100` (`v1.0`), variación contra mes anterior (`Δ`), MTTR y tendencia de 6 meses (`SC-04`).
  * `AnomaliaService`: detección determinista de reglas `ANO-01` (reincidencia rápida 7d), `ANO-02` (correlación en laboratorio `< 60 min`), `ANO-03` (SLA `4h/24h/72h`), `ANO-04` (recaída `< 48h`) y `SALUD-01`.
* `controller/` — `AuthController`, `DashboardController`, `EquipoController`, `IncidenciaController`, `ReporteController` (`/reportes/recurrencia`, `/reportes/salud`) y `AlertaApiController` (`/api/alertas/resumen`).

---

## 3. Configuración y Propiedades (`trunk/src/main/resources/application.properties`)
| Propiedad | Valor por defecto | Propósito |
|---|---|---|
| `server.port` | `8080` | Puerto HTTP local (sobrescribible con `--server.port=...`) |
| `spring.datasource.url` | `jdbc:h2:file:./data/sigitlab;AUTO_SERVER=TRUE` | Base de datos H2 persistente en disco (`RNF-03`) |
| `spring.jpa.open-in-view` | `false` | Evita lazy-loading implícito en vista y previene fugas de conexión |
| `spring.jpa.hibernate.ddl-auto` | `update` | Mantiene esquema sincronizado sin borrar datos entre reinicios |
| `spring.h2.console.enabled` | `false` | Deshabilitado en ejecución estándar por endurecimiento de seguridad (`G06`) |
| `server.servlet.session.cookie.http-only` | `true` | Mitiga robo de sesión por XSS |

---

## 4. Requisitos de Entorno, Compilación y Ejecución

### 4.1 Prerrequisitos
* **JDK 17** (`JAVA_HOME` apuntando a JDK 17; no usar Java 8).
* **Apache Maven 3.9+** (en el entorno local verificado: `C:\Program Files\NetBeans-19\netbeans\java\maven\bin\mvn.cmd`, modo offline `-o` soportado una vez poblado `~/.m2/repository`).
* Para pruebas E2E (`G09`): Python 3.10+, `selenium`, `pytest`, `pytest-html`, Google Chrome.

### 4.2 Comandos de Compilación, Pruebas y Despliegue
```powershell
$env:JAVA_HOME = 'C:\Program Files\Java\jdk-17'
cd trunk

# 1. Compilar, ejecutar 41 pruebas JUnit 5 + MockMvc, generar reporte JaCoCo y empaquetar JAR v1.0.0
& 'C:\Program Files\NetBeans-19\netbeans\java\maven\bin\mvn.cmd' -o -B test package

# 2. Arrancar la aplicación en modo persistente (puerto 8080)
.\run_sigitlab.ps1
# Equivalente manual:
& 'C:\Program Files\Java\jdk-17\bin\java.exe' -jar target\sigit-lab-1.0.0.jar
```

### 4.3 Contratos de Endpoints Principales
| Ruta | Método | Rol requerido | Descripción |
|---|---|---|---|
| `/login`, `/logout` | `GET`, `POST` | Público / Autenticado | Autenticación y cierre seguro con CSRF |
| `/` | `GET` | `SOLICITANTE`, `TECNICO` | Panel operativo con KPIs según rol |
| `/equipos`, `/equipos/nuevo` | `GET`, `POST` | Consulta ambos / Alta `TECNICO` | Inventario y registro de equipos (`RF-02`) |
| `/incidencias`, `/incidencias/nueva`, `/incidencias/{id}` | `GET`, `POST` | Ambos (`RN-06` filtra solicitante) | Gestión y consulta de incidencias |
| `/incidencias/{id}/tomar-atender` | `POST` | `TECNICO` | Transición atómica `REGISTRADA → ASIGNADA → EN_ATENCION` (`SC-04`) |
| `/incidencias/{id}/asignar`, `/iniciar`, `/resolver`, `/cerrar` | `POST` | `TECNICO` | Máquina de estados `RN-03` + `RN-04` |
| `/reportes/recurrencia` | `GET` | `TECNICO` | Reporte de recurrencia por equipo (`RF-10`) |
| `/reportes/salud?mes=YYYY-MM` | `GET` | `TECNICO` | Dashboard mensual de salud `0–100` y tendencia 6 meses (`SC-04`) |
| `/api/alertas/resumen` | `GET` (JSON) | `TECNICO` | Resumen en tiempo real de alertas `ANO-01..04` y `SALUD-01` |

---

## 5. Recuperación desde Control de Configuración (SVN — G05)
```powershell
# Restaurar desde dump portable (315 KB)
svnadmin create sigit_restored_repo
cmd /c "svnadmin load sigit_restored_repo < svn_repo_setup\sigitlab_svn_dump_v1.0.0.dump"

# Exportar etiqueta congelada v1.0.0 (64 archivos fuente limpios)
svn export file:///RUTA/sigit_restored_repo/tags/v1.0.0 sigit_v1_clean
```

---

## 6. Respaldo, Persistencia y Migración Futura a PostgreSQL
* **Respaldo local H2:** Con el proceso Java detenido, copie la carpeta `trunk\data\sigitlab.mv.db`.
* **Migración institucional:** Al emplear Spring Data JPA estándar, migrar a PostgreSQL solo requiere sustituir la dependencia `com.h2database:h2` por `org.postgresql:postgresql` en `pom.xml` y parametrizar `spring.datasource.url`, `username` y `password` mediante variables de entorno, sin alterar ningún servicio de negocio.
