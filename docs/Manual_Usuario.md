# Manual de Usuario — SIGIT-Lab v1.0.0

**Sistema web de gestión de incidencias tecnológicas en laboratorios académicos**  
**Universidad Nacional de San Agustín de Arequipa (UNSA) — Calidad de Software**  
**Versión del producto:** `1.0.0` | **Fecha:** 01/12/2026 | **Operación:** 100 % local / offline

---

## 1. Propósito y Alcance
SIGIT-Lab permite registrar, priorizar de manera determinista, asignar, atender, resolver y auditar incidencias de hardware, software, red y periféricos en los laboratorios académicos de la escuela profesional, incorporando además un panel mensual de **Salud Operativa por Laboratorio y PC (`0–100`)** y alertas deterministas de anomalías (`ANO-01..04`).

## 2. Acceso al Sistema y Cuentas de Prueba
1. Inicie la aplicación ejecutando `trunk\run_sigitlab.ps1` (o `java -jar trunk\target\sigit-lab-1.0.0.jar` con JDK 17).
2. Abra su navegador web en **`http://localhost:8080/login`**.
3. Ingrese sus credenciales institucionales. Para pruebas académicas se cargan de forma segura (BCrypt) las siguientes cuentas iniciales:

| Usuario | Contraseña de demostración | Rol | Permisos principales |
|---|---|---|---|
| `solicitante1` | `Solicitante123!` | `SOLICITANTE` | Registrar incidencias, consultar sus propios tickets y ver catálogo de equipos |
| `solicitante2` | `Solicitante123!` | `SOLICITANTE` | Registrar incidencias y consultar únicamente sus propios tickets (`RN-06`) |
| `tecnico1` | `Tecnico123!` | `TECNICO` | Gestión completa de tickets, alta de equipos, Reporte de Recurrencia, Dashboard de Salud y Alertas |

> **Seguridad (`RNF-02`):** Todo intento de un `SOLICITANTE` por acceder a rutas reservadas al técnico (`/equipos/nuevo`, `/reportes/recurrencia`, `/reportes/salud`, `/api/alertas/resumen`) es bloqueado automáticamente por Spring Security con código HTTP **`403 Forbidden`**.

---

## 3. Guía para el Rol Solicitante (`SOLICITANTE`)

### 3.1 Panel Operativo y Consulta de Equipos
* Al iniciar sesión verá el **Panel Operativo** con el conteo de sus incidencias registradas y accesos rápidos.
* En **Equipos** (`/equipos`) puede consultar el inventario por laboratorio (`LAB-A`, `LAB-B`), ubicación y estado operativo (`OPERATIVO`, `CON_INCIDENCIA`, `EN_MANTENIMIENTO`, `BAJA`).

### 3.2 Registrar una Nueva Incidencia (`RF-03`, `RF-04`, `RF-07`)
1. Pulse **Nueva Incidencia** (`/incidencias/nueva`).
2. Seleccione el **Equipo afectado** (ej. `PC-LA-01`, `SW-LB-01`).
3. Elija la **Categoría** (`HARDWARE`, `SOFTWARE`, `RED` o `PERIFERICO`) y el **Nivel de impacto** (`ALTO`, `MEDIO`, `BAJO`).
4. Redacte una **Descripción técnica clara** (mínimo `10` caracteres, máximo `1000`).
5. Pulse **Registrar incidencia**. El sistema calcula automáticamente la **Prioridad determinista (`v1.0`)**:
   * Impacto `ALTO` → Prioridad **`ALTA`**
   * Categoría `RED` + Impacto `MEDIO` → Elevación automática a **`ALTA`** (`RN-05`)
   * Demás combinaciones `MEDIO` → **`MEDIA`**; Impacto `BAJO` → **`BAJA`**
6. El ticket se crea con código único (`INC-YYYY-XXXX`), estado inicial `REGISTRADA` y registro en historial auditable (`RN-03`).

### 3.3 Seguimiento de Sus Incidencias (`RF-05`, `RN-06`)
* En **Incidencias** (`/incidencias`) puede filtrar por código, estado o prioridad.
* Por privacidad y control de acceso, un solicitante visualiza exclusivamente las incidencias que él mismo registró.

---

## 4. Guía para el Rol Técnico Encargado (`TECNICO`)

### 4.1 Ciclo de Vida Estricto de Atención (`RF-06`, `RF-08`, `RN-03`, `RN-04`)
Todo ticket sigue una máquina de estados estricta sin saltos ilegales:
`REGISTRADA` → `ASIGNADA` → `EN_ATENCION` → `RESUELTA` → `CERRADA`

1. **Acción rápida `Tomar y atender` (`SC-04`):** En el detalle de una incidencia `REGISTRADA`, el botón **Tomar y atender** ejecuta de manera atómica `REGISTRADA → ASIGNADA → EN_ATENCION`, quedando ambos eventos registrados con fecha, usuario y comentario en el historial de auditoría.
2. **Atención paso a paso:** También puede ejecutar **Asignarme incidencia** y luego **Iniciar atención**.
3. **Soluciones previas sugeridas:** Si el equipo tuvo fallas cerradas anteriormente, el detalle muestra un bloque colapsable con soluciones exitosas previas y un botón **Copiar al campo solución**.
4. **Resolver (`RN-04`):** Para pasar a `RESUELTA` es obligatorio describir la solución aplicada (`>= 10` caracteres).
5. **Cerrar (`RF-08`):** Con la incidencia en `RESUELTA`, pulse **Cerrar incidencia** y confirme en el diálogo nativo de verificación. Si no hay otras incidencias abiertas en el equipo, su estado vuelve automáticamente a `OPERATIVO`.

### 4.2 Gestión de Catálogo de Equipos (`RF-02`)
* Desde **Equipos → Registrar equipo** (`/equipos/nuevo`) puede incorporar nuevas estaciones o equipos de red validando unicidad del código patrimonial.

### 4.3 Reporte de Recurrencia (`RF-10`, `RN-07`)
* En **Recurrencia** (`/reportes/recurrencia`) se ordenan los equipos por volumen total de incidencias, abiertas, cerradas y porcentaje de recurrencia, con botón **Imprimir reporte** apto para PDF/impresión sin estilos de navegación.

### 4.4 Dashboard Mensual de Salud Operativa y Alertas (`SC-04`)
* En **Salud** (`/reportes/salud`) el técnico dispone de:
  * **Selector de mes (`YYYY-MM`)** y navegación `← Mes anterior` / `Mes siguiente →`.
  * **Indicadores globales:** Salud global (`0–100`), variación (`Δ`) frente al mes anterior, equipos saludables (`>= 85`), equipos críticos (`< 60`) y alertas activas.
  * **Motor de Anomalías (`ANO-01..04` y `SALUD-01`):** Detecta reincidencia rápida (`>= 2` tickets en 7 días), correlación de laboratorio (`>= 2` equipos en `< 60 min`), SLA en riesgo/vencido (`ALTA 4h`, `MEDIA 24h`, `BAJA 72h`), recaída post-cierre (`< 48h`) y deterioro acelerado de laboratorio (`Δ <= -15 pts`).
  * **Mapa de calor por estación y evolución de 6 meses:** Gráficos SVG 100 % offline + tabla accesible y detalle desplegable de la fórmula determinista `v1.0`.
  * **Badge de alertas en la barra superior:** Consulta `/api/alertas/resumen` cada `15 s` sin recargar la página.

---

## 5. Solución Rápida de Problemas Comunes
* **Error "Credenciales inválidas":** Verifique mayúsculas/minúsculas y pulse el botón **Mostrar** junto al campo contraseña.
* **No puedo cerrar una incidencia:** Verifique que se encuentre en estado `RESUELTA` y cuente con solución registrada (`RN-04`).
* **Puerto `8080` ocupado:** Ejecute `java -jar trunk\target\sigit-lab-1.0.0.jar --server.port=8090` y acceda a `http://localhost:8090`.
