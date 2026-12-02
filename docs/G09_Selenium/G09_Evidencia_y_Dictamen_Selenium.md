# Guía 09 — Pruebas Automatizadas E2E con Selenium WebDriver y Dictamen (SIGIT-Lab v1.0.0)

**Proyecto:** SIGIT-Lab v1.0.0 — Calidad de Software (UNSA)  
**Responsable de coordinación (Calidad y Pruebas):** Vera Zapacayo Jhoer Luis  
**Fecha de ejecución real:** 01/12/2026  
**Entorno ejecutado:** Python `3.10.8`, `pytest 9.2.0`, `pytest-html 4.2.0`, `Selenium 4.52.0`, Google Chrome `158.0.8127.91` (`--headless=new`, `1366×900`) contra `trunk/target/sigit-lab-1.0.0.jar` en base de datos H2 en modo archivo aislada (`127.0.0.1:18085`).  
**Comando reproducido:**
```powershell
& 'C:\Users\Jeremy\.gemini\antigravity\scratch\lab09_selenium\.venv\Scripts\pytest.exe' -v `
  'docs\G09_Selenium\test_sigitlab_selenium.py' `
  --html='docs\G09_Selenium\reporte_selenium_g09.html' --self-contained-html --tb=short
```

---

## 1. Resumen Ejecutivo de Ejecución
* **Total de casos E2E automatizados:** **10** (supera el mínimo de 8 exigido en G09).
* **Aprobados:** **10 / 10 (100 %)**
* **Fallidos / Errores:** **0**
* **Duración total (incluyendo arranque real de Spring Boot + H2 + Chrome):** **26.11 s**
* **Reporte HTML autocontenido:** `docs/G09_Selenium/reporte_selenium_g09.html`
* **Evidencia visual real (6 capturas PNG):** `docs/G09_Selenium/capturas/`

---

## 2. Catálogo de Casos Automatizados y Trazabilidad

| ID Caso | Método `pytest` | Flujo / Requisito Validado | Resultado | Captura Generada |
|---|---|---|---|---|
| `TC-01` | `test_tc01_login_invalido` | `RF-01` — Rechazo de credenciales inválidas y alerta accesible | **PASSED** | — |
| `TC-02` | `test_tc02_login_valido_solicitante` | `RF-01` — Acceso autenticado como `SOLICITANTE` al Panel Operativo | **PASSED** | `01_dashboard_solicitante.png` |
| `TC-03` | `test_tc03_consulta_equipos_solicitante` | `RF-02` — Consulta de catálogo de equipos sin botón de alta | **PASSED** | — |
| `TC-04` | `test_tc04_control_roles_rbac_403` | `RNF-02 / CTRL-01` — Bloqueo HTTP `403` en `/equipos/nuevo`, `/reportes/recurrencia` y `/reportes/salud` | **PASSED** | `02_rbac_403_solicitante.png` |
| `TC-05` | `test_tc05_validacion_registro_invalido` | `RF-04` — Validación de descripción mínima (`< 10` caracteres) bloquea persistencia | **PASSED** | — |
| `TC-06` | `test_tc06_registro_incidencia_prioridad_determinista` | `RF-03 / RF-07 / RN-05` — Registro real (`RED + MEDIO -> ALTA`) en `SW-LB-01` | **PASSED** | `03_registro_incidencia_prioridad_alta.png` |
| `TC-07` | `test_tc07_logout_y_login_tecnico` | `RF-01` — Invalidación de sesión (`logout`) e ingreso como `TECNICO` | **PASSED** | — |
| `TC-08` | `test_tc08_ciclo_completo_tomar_atender_resolver_cerrar` | `RF-06 / RF-08 / RN-03 / RN-04 / SC-04` — `Tomar y atender` + solución + diálogo confirmación de cierre + 5 eventos auditados | **PASSED** | `04_ciclo_cerrado_rn03.png` |
| `TC-09` | `test_tc09_reporte_recurrencia_tecnico` | `RF-10 / RN-07` — Tabla consolidada de recurrencia con `SW-LB-01` | **PASSED** | `05_reporte_recurrencia.png` |
| `TC-10` | `test_tc10_dashboard_salud_operativa_y_anomalias` | `SC-04` — Dashboard mensual de salud `0–100`, medidores SVG, anomalías y tendencia de 6 meses | **PASSED** | `06_dashboard_salud_mensual.png` |

---

## 3. Prueba de Regresión Controlada (Cambio `SC-04`)
Tras incorporar la solicitud de cambio aprobada **`SC-04`** (Dashboard Mensual de Salud, motor determinista de anomalías `ANO-01..04` y acción rápida `Tomar y atender` en la rama SVN `branches/feat-sc04-salud-alertas` integrada en `r9`), se ejecutó la batería completa de regresión combinada:
1. **Regresión de núcleo (`TC-01` a `TC-07` y `TC-09`):** 8/8 flujos base intactos (autenticación, RBAC `403`, validaciones, prioridad `v1.0`, recurrencia).
2. **Validación del incremento `SC-04` (`TC-08` y `TC-10`):** 2/2 verifican que la acción rápida registra las transiciones legales `REGISTRADA → ASIGNADA → EN_ATENCION` sin violar `RN-03` y que `/reportes/salud` renderiza correctamente 100 % offline.
3. **Coherencia con G07:** Los 41 casos JUnit 5 + MockMvc permanecieron `41/41` en verde (`0` fallos).

---

## 4. Dictamen de Calidad de Pruebas E2E (G09)
**VEREDICTO G09: APROBADO PARA LIBERACIÓN `v1.0.0`.**  
No existen defectos críticos ni bloqueantes abiertos en los flujos de usuario final. Todos los requisitos funcionales (`RF-01`–`RF-10`), controles RBAC (`RNF-02`), reglas de negocio (`RN-01`–`RN-07`) e innovación controlada (`SC-04`) pasaron verificación automatizada de extremo a extremo sobre navegador real.
