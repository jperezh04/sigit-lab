# Registro Consolidado de Defectos y Acciones Correctivas — SIGIT-Lab v1.0.0

**Proyecto:** SIGIT-Lab (Calidad de Software — UNSA)  
**Responsable de Calidad y Pruebas:** Vera Zapacayo Jhoer Luis  
**Fecha de corte:** 01/12/2026 | **Versión evaluada:** `v1.0.0`

---

## 1. Resumen de Estado de Defectos
* **Total de defectos/hallazgos registrados en el ciclo:** **6**
* **Cerrados y verificados por regresión:** **6 / 6 (100 %)**
* **Defectos Críticos o Altos abiertos al cierre:** **0**

---

## 2. Bitácora Detallada de Defectos Reales Detectados

| ID | Fase / Guía | Severidad | Componente | Descripción del Defecto | Causa Raíz | Corrección Aplicada | Verificación de Regresión | Estado |
|---|---|---|---|---|---|---|---|---|
| `DEF-01` | G07 (Integración) | **Crítica** | `equipos/lista.html`, `incidencias/nueva.html` | HTTP `500` (`TemplateProcessingException`) al abrir catálogo de equipos o registro de incidencias. | Variable de bucle Thymeleaf nombrada `eq`, colisionando con el operador reservado SpEL `eq`. | Renombrado de variable de iteración a `item` en plantillas Thymeleaf. | `SigitLabIntegrationWebTest` (`5/5`) y Selenium `TC-03`/`TC-06` en verde. | **CERRADO** |
| `DEF-02` | G02 (Control de Cambios) | **Alta** | `IncidenciaService` (`SC-03`) | Propuesta `SC-03` permitía cerrar directamente desde `EN_ATENCION` sin solución ni estado `RESUELTA`. | Violación directa de `RN-03`, `RN-04` y `RNF-04`. | Cambio reprobado por comité CCB y revertido; blindaje en máquina de estados. | `IncidenciaServiceTest#debeRechazarTransicionesInvalidas` y `debeExigirSolucionAntesDeCerrar`. | **CERRADO** |
| `DEF-03` | G07 / RNF-03 | **Media** | Script de verificación y cierre H2 | Al finalizar bruscamente el proceso JVM justo después de un `POST`, el buffer `WRITE_DELAY` (500 ms) de H2 podía no volcar a disco si el proceso se mataba inmediatamente. | Terminación forzada (`TerminateProcess`) inmediata antes del flush a disco de H2. | Cierre limpio y verificación real de persistencia `INC-2026-0004` tras reinicio completo. | Script `verify_rnf03.py` verificó persistencia en disco tras reinicio (`OK`). | **CERRADO** |
| `DEF-04` | G08 (Rendimiento) | **Media** | `IncidenciaRepository` / `SaludService` | Posible patrón de consultas N+1 al iterar `Incidencia -> Equipo -> Laboratorio` en el cálculo mensual de salud y alertas. | Carga perezosa (`LAZY`) con `open-in-view=false`. | Implementación de consultas JPQL con `JOIN FETCH` (`findByFechaRegistroBetweenWithEquipo`, `findAllWithDetailsOrderByFechaDesc`). | Benchmark G08: `p95 = 35.5 ms` en carga nominal (`0 %` error). | **CERRADO** |
| `DEF-05` | G05 (Configuración) | **Media** | `svn_repo_setup` | El volcado SVN inicial incluía artefactos compilados (`target/` y `.jar`), inflando el dump a `115 MB`. | Falta de `svn:ignore` antes de la importación inicial. | Reconstrucción limpia del repositorio con `svn:ignore` (`target`, `data`) y exportación de dump limpio (`315.0 KB`, `r1`–`r11`). | `svn export tags/v1.0.0` recuperó exactamente `64` archivos fuente limpios. | **CERRADO** |
| `DEF-06` | G09 (Selenium E2E) | **Baja** | `test_sigitlab_selenium.py` | Fallo de conexión a `localhost` y desajuste de ChromeDriver `156` frente a Chrome `158` en entorno con proxy HTTP. | Variables de proxy heredadas interceptando loopback + driver desactualizado en caché local. | Limpieza de variables proxy para `127.0.0.1`, `--no-proxy-server` y actualización automática vía Selenium Manager. | `pytest` ejecutó **10/10 PASSED** en `26.11 s` con 6 capturas reales. | **CERRADO** |
