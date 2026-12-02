# Política de Gestión de Configuración y Control de Versiones (Guía 05 — SVN)

**Proyecto:** SIGIT-Lab — Sistema web de gestión de incidencias tecnológicas en laboratorios académicos  
**Responsable de coordinación (Configuración y Riesgos):** Perez Huamani Jeremy Joshua (Grupo A)  
**Participación transversal:** Condori Leon Joel Isaias, Ccorimanya Zamata José Luis, Perez Huamani Jeremy Joshua, Vera Zapacayo Jhoer Luis  
**Fecha de referencia:** 24/11/2026  

---

## 1. Herramienta Obligatoria y Estructura Estándar
Conforme al documento del docente, el repositorio oficial obligatorio es **Apache Subversion (SVN) / TortoiseSVN** (Git se documenta únicamente como comparación técnica).

Estructura obligatoria del repositorio portable (`svn-repo-sigitlab`):
```text
/
├── trunk/          # Línea principal estable compilable (Spring Boot + Maven)
├── branches/       # Ramas de desarrollo/corrección por requisito o cambio (ej. feat-RF07-prioridad)
└── tags/           # Hitos congelados de liberación (v0.2.0-entregable2, v1.0.0)
```

---

## 2. Convención Obligatoria de Mensajes de Commit (Trazabilidad)
Todo commit debe incluir identificador de guía/requisito, rol desempeñado y resumen verificable:

```text
[ID-REQ/GUIA] [ROL] Descripción corta y verificable del cambio
```

**Ejemplos válidos:**
* `[RF-01][DESARROLLO] Configura SecurityConfig con roles SOLICITANTE y TECNICO y BCrypt`
* `[RF-07][ANALISIS] Versiona tabla de decision v1.0 con excepcion RED+MEDIO->ALTA`
* `[G07][CALIDAD] Agrega 19 casos JUnit y reporte JaCoCo para capa service`
* `[G05][CONFIGURACION] Crea tag v1.0.0 tras aprobacion de pruebas de regresion`

---

## 3. Plan de Evidencias Mínimas para G05 (Mínimo 8 revisiones)
| Revisión planificada | Rama / Ruta | Autor / Rol documentado | Evidencia esperada |
|---|---|---|---|
| r1 | `/trunk`, `/branches`, `/tags` | Perez (Configuración) | Creación de estructura base SVN |
| r2 | `/trunk/pom.xml`, entidades JPA | Ccorimanya (Desarrollo) | Importación inicial del modelo y persistencia H2 en archivo |
| r3 | `/trunk/.../PrioridadService` | Condori (Desarrollo) | Implementación de tabla de decisión `v1.0` (`RF-07`) |
| r4 | `/trunk/.../IncidenciaService` | Perez (Desarrollo) | Máquina de estados `RN-03` y validaciones `RF-04`, `RF-08` |
| r5 | `/trunk/.../SecurityConfig` y vistas | Vera (Desarrollo) | Autenticación/autorización `RF-01`, `RNF-02` |
| r6 | `/branches/sc01-prioridad-red` | Condori / Perez | Creación de rama para cambio `SC-01` y edición concurrente |
| r7 | `/branches/sc01-prioridad-red` -> `/trunk` | Perez (Configuración) | Conflicto controlado en `PrioridadService` y resolución con `svn resolve` / TortoiseMerge |
| r8 | `/trunk/src/test/...` | Vera (Evaluador Calidad) | Suite JUnit (`G07`) + reporte de cobertura JaCoCo |
| r9 | `/tags/v1.0.0` | Perez (Configuración) | Etiqueta oficial de liberación (`svn copy ^/trunk ^/tags/v1.0.0`) y prueba de recuperación limpia (`svn export` / `checkout`) |

---

## 4. Comparación Técnica: Apache Subversion (SVN) vs. Git
| Criterio | Apache Subversion (SVN) | Git |
|---|---|---|
| Modelo | Centralizado (repositorio único con revisiones numéricas globales `r1, r2...`) | Distribuido (cada clon posee historial completo por hash SHA) |
| Estructura de ramas/tags | Directorios explícitos (`/trunk`, `/branches`, `/tags`) | Punteros ligeros internos (refs) |
| Trazabilidad en aula | Revisión entera secuencial fácil de auditar por número `rN` y exportar portable con `svnadmin dump` | Requiere inspeccionar hashes y ramas locales/remotas |
| Decisión del curso | **Obligatorio como repositorio oficial de G05** | **Solo referencia comparativa** |

---

## 5. Estado Real al 24/11/2026
* **Preparado:** Layout `/trunk`, `/branches`, `/tags`, política de commits y script de inicialización/simulación (`init_svn_repo.ps1`).
* **Pendiente de ejecución local en máquina con TortoiseSVN:** Instalar TortoiseSVN (con *command line client tools* habilitado) y ejecutar `init_svn_repo.ps1` para generar el repositorio portable real y las revisiones `r1..rN` acreditadas por los cuatro integrantes.
