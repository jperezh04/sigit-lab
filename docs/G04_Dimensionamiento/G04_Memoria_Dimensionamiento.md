# Guía 04 — Memoria de Dimensionamiento (NESMA, COSMIC y COCOMO)

**Proyecto:** SIGIT-Lab v1.0.0 — Calidad de Software (UNSA)  
**Responsable de coordinación (Estimaciones):** Ccorimanya Zamata José Luis  
**Libro de cálculo auditable:** `docs/G04_Dimensionamiento/G04_Dimensionamiento_SIGIT_Lab.xlsx`  

---

## 1. Resumen de Resultados Verificables
* **NESMA (FPA):** `PFSA = 83` puntos de función sin ajustar; con `TDI = 35` (`VAF = 1.00`) → **`PFA = 83.0 PF`** (`4.399 KSLOC` equivalentes en Java).
* **COSMIC (ISO/IEC 19761 — conteo separado):** 15 procesos funcionales evaluados (`CF-01` a `CF-15`) → **`81 CFP`**.
* **Conteo real de código fuente (`trunk/src/main`):** `37` archivos Java (`1979` SLOC) + recursos web (`3624` SLOC) = **`5603` SLOC (`5.603 KSLOC`)**.
* **COCOMO Orgánico (KSLOC base = `5.001`):**
  * **Base (0 %):** `13.01 PM` (`2081.6 horas`), `TDEV = 6.63 meses`, **Costo = `S/ 104,080.00`** (tarifa `S/ 50.00/h`).
  * **Escenario 1 persona:** `13.01 meses` nominales.
  * **Escenario 3 personas:** `4.34 meses` nominales.
  * **Sensibilidad ±20 %:** calculada dinámicamente con fórmulas en la pestaña `COCOMO_Costos_Soles`.

## 2. Contraste con Horas Reales y Limitaciones
La estimación COCOMO refleja un proyecto tradicional desde cero. La reducción en esfuerzo académico real se explica por el uso de Spring Boot 3.2.5 (autoconfiguración, Spring Data JPA, Spring Security), plantillas Thymeleaf y asistencia de IA declarada. La celda de horas reales en el Excel queda parametrizada para actualizarse con el cierre exacto de `Bitacora_Individual`.
