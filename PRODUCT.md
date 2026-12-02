# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

1. **Solicitantes (Estudiantes y Docentes de Laboratorio — UNSA):** Reportan fallas de hardware, software, red o energía/periféricos durante sesiones académicas en los laboratorios `LAB-A` (Desarrollo) y `LAB-B` (Redes) y consultan el estado únicamente de sus propios tickets (`RN-01`).
2. **Técnico Encargado de Laboratorio:** Gestiona el catálogo de equipos (`RF-09`), prioriza y atiende la bandeja completa de incidencias siguiendo la máquina de estados estricta (`RF-06`, `RF-08`, `RN-03`, `RN-04`) y analiza la recurrencia de fallas por equipo y periodo (`RF-10`, `RN-07`).

## Product Purpose

SIGIT-Lab centraliza el registro, clasificación determinista de prioridad, atención técnica trazable y análisis de recurrencia de incidencias tecnológicas en laboratorios académicos de la Universidad Nacional de San Agustín de Arequipa (UNSA — Calidad de Software). El éxito significa cero tickets perdidos entre reinicios (`RNF-03`), cero saltos de estado ilegales (`RN-03`), separación estricta de permisos por rol (`RNF-02`) y visibilidad inmediata del estado operativo real de cada laboratorio.

## Positioning

A diferencia de mesas de ayuda genéricas o hojas de cálculo informales, SIGIT-Lab aplica una **matriz de prioridad determinista y versionada (`v1.0`, `RF-07 / RN-05`)** sin heurísticas opacas, una **máquina de estados estricta de 5 etapas con auditoría inmutable (`HistorialEstado`)** y **sincronización automática del estado operativo del equipo** (`OPERATIVO` ↔ `CON_INCIDENCIA` ↔ `EN_MANTENIMIENTO`).

## Operating Context

- Ejecución local y demostración en aula/laboratorio académico sobre Spring Boot 3.2.5 (Java 17), Thymeleaf, Spring Security 6, Spring Data JPA y H2 en modo archivo persistente (`./data/sigitlab.mv.db`).
- Debe operar **100 % sin conexión a internet** (sin depender de CDNs externos para fuentes, iconos o scripts).
- Uso en pantallas de escritorio de laboratorio y consulta rápida desde móvil o tablet durante recorridos técnicos.

## Capabilities and Constraints

- **Requisitos funcionales:** `RF-01` (Login/Logout RBAC), `RF-02` (Catálogo equipos), `RF-03` y `RF-04` (Registro y validación de incidencia), `RF-05` (Seguimiento propio del solicitante), `RF-06` (Asignación y atención técnica), `RF-07` (Cálculo determinista de prioridad `4×3`), `RF-08` (Registro de solución obligatoria y cierre), `RF-09` (Alta y actualización de estado de equipos), `RF-10` (Reporte de recurrencia sin duplicación por periodo).
- **Reglas de negocio:** `RN-01` (aislamiento de solicitante), `RN-02` (operaciones exclusivas de técnico), `RN-03` (transiciones consecutivas `REGISTRADA → ASIGNADA → EN_ATENCION → RESUELTA → CERRADA`), `RN-04` (solución >= 10 caracteres antes de cerrar), `RN-05` (excepción `RED + MEDIO → ALTA`), `RN-06` (código de equipo único), `RN-07` (`COUNT(DISTINCT i.id)`).
- **Seguridad MAGERIT:** `CTRL-01` (RBAC + HTTP 403), `CTRL-02` (máquina de estados + consola H2 deshabilitada), BCrypt y CSRF habilitado en todos los formularios `POST`.

## Brand Commitments

- Identidad institucional sobria vinculada a la **Universidad Nacional de San Agustín de Arequipa (UNSA)** — Programa de Calidad de Software.
- Idioma: **Español** claro, preciso y técnico en todas las etiquetas, mensajes de error y acciones.

## Evidence on Hand

- Datos iniciales idempotentes cargados por `DataInitializer`: usuarios ficticios de demostración (`solicitante1`, `solicitante2`, `tecnico1`), laboratorios (`LAB-A`, `LAB-B`), 5 equipos (`PC-LA-01`, `PC-LA-02`, `SW-LB-01`, `PC-LB-01`, `PR-LA-01`) y 3 incidencias de ejemplo en distintos estados.
- Suite de pruebas reales en `trunk/src/test/` (JUnit 5 + Mockito + MockMvc + JaCoCo).

## Product Principles

1. **Trazabilidad visible en cada pantalla:** el usuario siempre ve en qué etapa del ciclo `RN-03` se encuentra un ticket y por qué tiene su prioridad `v1.0`.
2. **Operación sin fricción para el técnico:** filtros inmediatos, lectura tabular de alta precisión y acciones claras sin menús ocultos ni modales innecesarios.
3. **Resiliencia sin internet:** cero dependencias externas de fuentes o scripts; degradación limpia con o sin JavaScript.
4. **Seguridad honesta y comprensible:** los controles RBAC, CSRF y validaciones de negocio se comunican con mensajes claros orientados a la recuperación.

## Accessibility & Inclusion

- Cumplimiento WCAG 2.1 AA: contraste mínimo 4.5:1 en texto, 3:1 en controles y estados, navegación completa por teclado con skip-link, `:focus-visible`, regiones `aria-live`, etiquetas explícitas, tablas responsivas con `scope` y soporte de `prefers-reduced-motion` y `forced-colors`.
