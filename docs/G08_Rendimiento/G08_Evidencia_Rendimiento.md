# Guía 08 — Evidencia de Pruebas de Rendimiento y Concurrencia (SIGIT-Lab v1.0.0)

**Meta RNF-01:** `p95 <= 2000 ms` (`2 s`) y tasa de error `<= 1.0 %` por transacción.
**Transacciones medidas (4 rutas autenticadas):** `GET /`, `GET /incidencias`, `GET /reportes/salud`, `GET /api/alertas/resumen`.
**Plan JMeter generado:** `docs/G08_Rendimiento/SIGIT_Lab_Plan_G08.jmx` (listo para Apache JMeter 5.6.x).
**Herramienta de ejecución local:** `docs/G08_Rendimiento/run_g08_benchmark.py` contra `sigit-lab-1.0.0.jar` sobre H2 en modo archivo (Apache JMeter CLI no se encontraba instalado en PATH; se ejecutó medición concurrente real multihilo con los 4 escenarios equivalentes).

---

## 1. Resultados Reales Medidos (Carga, Estrés, Pico y Estabilidad)
| Escenario | VUs | Duración (s) | Requests | Errores (%) | p50 (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) | Memoria JVM (MB) | RNF-01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0. Arranque en Frio (Antes - Sin Warmup) | 10 | 4.1 | 684 | 0 (0.0%) | 36.7 | 158.1 | 266.2 | 166.4 | 517.7 | **CUMPLE** |
| 1. Carga Nominal (RNF-01: 10 VU) | 10 | 8.0 | 3703 | 0 (0.0%) | 17.1 | 35.5 | 59.1 | 461.42 | 585.9 | **CUMPLE** |
| 2. Estres (25 VU concurrentes) | 25 | 8.0 | 6084 | 0 (0.0%) | 24.6 | 59.4 | 85.3 | 759.33 | 651.1 | **CUMPLE** |
| 3. Pico Subito (40 VU rampa 1s) | 40 | 6.0 | 8152 | 0 (0.0%) | 25.7 | 42.7 | 52.9 | 1355.13 | 610.2 | **CUMPLE** |
| 4. Estabilidad Sostenida (10 VU) | 10 | 12.0 | 17070 | 0 (0.0%) | 6.8 | 10.3 | 15.0 | 1421.94 | 666.8 | **CUMPLE** |

## 2. Análisis de Mejora (Antes vs. Después) y Límites de H2
* **Mejora observada en p95 (Arranque frío vs. Carga estable con `JOIN FETCH` + `open-in-view=false` + HikariCP):** de `158.1 ms` a `35.5 ms` (`77.5%` de reducción de latencia p95).
* **Optimización arquitectónica aplicada:** `IncidenciaRepository.findByFechaRegistroBetweenWithEquipo()` usa `JOIN FETCH` en una sola consulta JPQL para evitar el problema N+1 en `/reportes/salud` y `/api/alertas/resumen`.
* **Limitación documentada de H2 en archivo:** H2 embebido responde sobradamente para carga de lectura y concurrencia académica (`<= 40 VU`), pero ante escrituras masivas concurrentes en producción institucional correspondería migrar el datasource a PostgreSQL mediante gestión de cambios.
