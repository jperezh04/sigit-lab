# Guía 06 — Análisis de Riesgos de Seguridad bajo Enfoque MAGERIT (SIGIT-Lab)

**Responsable de coordinación (Configuración y Riesgos):** Perez Huamani Jeremy Joshua (Grupo A)  
**Metodología de referencia:** MAGERIT v3 (Libro I Método, Libro II Catálogo de Elementos)  
**Fecha:** 24/11/2026  

> **Nota metodológica:** Se separan estrictamente los **riesgos de gestión del proyecto** (`RP-01` a `RP-05`: plazos, coordinación, carga técnica) de los **riesgos de seguridad sobre los activos del sistema de información** exigidos por MAGERIT (G06).

---

## 1. Inventario de Activos del Sistema (Mínimo 5 activos)
| ID Activo | Nombre del activo | Tipo MAGERIT | Propietario / Responsable | Valoración (D / I / C)* | Criticidad global |
|---|---|---|---|---|---|
| ACT-01 | Base de datos H2 en archivo (`./data/sigitlab.mv.db`) | `[D]` Datos / `[SW]` SGBD | Técnico Encargado / Config. | D:4, I:5, C:3 | **ALTA (5)** |
| ACT-02 | Módulo de Autenticación y Roles (`Spring Security` + tabla `usuarios`) | `[SW]` Servicio de seguridad | Configuración y Calidad | D:4, I:5, C:5 | **MUY ALTA (5)** |
| ACT-03 | Lógica de negocio (`IncidenciaService` y `PrioridadService`) | `[SW]` Aplicación | Equipo Desarrollo | D:4, I:5, C:2 | **ALTA (5)** |
| ACT-04 | Servidor Web Spring Boot / Endpoints HTTP (`:8080`) | `[S]` Servicio web | Configuración | D:4, I:4, C:3 | **ALTA (4)** |
| ACT-05 | Catálogo de Equipos y Laboratorios (`Equipo`, `Laboratorio`) | `[D]` Datos maestros | Técnico Encargado | D:3, I:4, C:2 | **MEDIA (4)** |
| ACT-06 | Repositorio de Código Fuente y Configuración (`pom.xml`, `application.properties`) | `[SW]` Activo de desarrollo | Perez (Configuración) | D:4, I:5, C:3 | **ALTA (5)** |

*\*Escala 1 (Muy Bajo) a 5 (Muy Alto) en Disponibilidad (D), Integridad (I) y Confidencialidad (C).*

---

## 2. Escenarios Activo–Amenaza y Análisis de Riesgo (Mínimo 8 escenarios)
Escala de probabilidad (1–5) × impacto sobre valor del activo (1–5) → Riesgo Intrínseco (1–25).  
Niveles: **Bajo (1–6)**, **Medio (7–12)**, **Alto (13–19)**, **Crítico (20–25)**.

| ID Esc. | Activo | Amenaza MAGERIT | Dimensión | Prob. | Imp. | Riesgo Intrínseco | Salvaguarda / Control propuesto | Prob. Res. | Imp. Res. | Riesgo Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| ESC-01 | ACT-02 | `[A.6]` Abuso de privilegios / acceso de `SOLICITANTE` a rutas de `TECNICO` (`/equipos/nuevo`, `/incidencias/*/cerrar`, `/reportes/**`) | C, I | 4 | 5 | **20 (Crítico)** | **CTRL-01:** RBAC en `SecurityConfig` (`hasRole("TECNICO")`) + validación `RN-01`/`RN-02` en servicio | 1 | 3 | **3 (Bajo)** |
| ESC-02 | ACT-01 | `[E.2]` Pérdida de datos por uso accidental de BD en memoria o fallo al reiniciar | D | 4 | 5 | **20 (Crítico)** | BD H2 configurada en modo archivo (`jdbc:h2:file:./data/sigitlab`) + inicializador idempotente | 1 | 3 | **3 (Bajo)** |
| ESC-03 | ACT-03 | `[E.1]` Errores de usuarios / salto de estados (`REGISTRADA -> CERRADA` o cierre sin solución) | I | 4 | 5 | **20 (Crítico)** | **CTRL-02:** Máquina de estados estricta `RN-03` + validación `RN-04` + auditoría `HistorialEstado` | 1 | 2 | **2 (Bajo)** |
| ESC-04 | ACT-02 | `[A.5]` Suplantación de identidad o robo de credenciales en texto plano | C, I | 3 | 5 | **15 (Alto)** | Hashing obligatorio con `BCryptPasswordEncoder` + invalidación de sesión/`JSESSIONID` al salir | 1 | 3 | **3 (Bajo)** |
| ESC-05 | ACT-04 | `[A.24]` Denegación de servicio / degradación de respuesta bajo carga concurrente sobre H2 | D | 3 | 4 | **12 (Medio)** | Pruebas de carga/estrés JMeter (`G08`), `open-in-view=false`, cierre limpio H2 | 2 | 3 | **6 (Bajo)** |
| ESC-06 | ACT-04 | `[A.19]` Peticiones falsificadas Cross-Site (CSRF) en formularios de cambio de estado | I | 3 | 4 | **12 (Medio)** | Protección CSRF activa por defecto en `Spring Security` en todos los `POST` | 1 | 2 | **2 (Bajo)** |
| ESC-07 | ACT-05 | `[E.1]` Duplicación de códigos de equipo o registro de incidencias sin equipo válido | I | 4 | 4 | **16 (Alto)** | Restricción `UNIQUE` en BD + validación `existsByCodigoIgnoreCase` (`RN-06`) y `RF-04` | 1 | 2 | **2 (Bajo)** |
| ESC-08 | ACT-06 | `[I.5]` Pérdida o sobrescritura de código fuente / falta de recuperación de versión estable | D, I | 3 | 5 | **15 (Alto)** | Control de versiones SVN (`trunk/branches/tags`), etiqueta `v1.0.0` y dump portable (`G05`) | 1 | 2 | **2 (Bajo)** |

---

## 3. Controles Implantados y Verificados en el Código (Mínimo 2 controles probados)
| ID Control | Descripción técnica implementada | Archivos de implementación | Evidencia de prueba ejecutada (G07) |
|---|---|---|---|
| **CTRL-01** | Control de acceso basado en roles (`RBAC`) en filtro HTTP (`SecurityConfig.java`) + validación de propiedad en capa servicio (`IncidenciaService.obtenerDetalleAutorizado` y `exigirTecnico`). | `SecurityConfig.java`, `IncidenciaService.java` | `SigitLabIntegrationWebTest#debeRechazarRutasTecnicoASolicitante` (HTTP 403 en 4 rutas protegidas) y `IncidenciaServiceTest#debeBloquearAccesoAIncidenciaAjena`. |
| **CTRL-02** | Integridad de flujo de estados (`RN-03`) y solución obligatoria (`RN-04`) con bloqueo transaccional y registro en `HistorialEstado`. Además consola H2 deshabilitada (`spring.h2.console.enabled=false`). | `IncidenciaService.java`, `application.properties` | `IncidenciaServiceTest#debeRechazarTransicionesInvalidas` y `IncidenciaServiceTest#debeExigirSolucionAntesDeCerrar`. |
