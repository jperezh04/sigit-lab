# Guía 03 — Documento de Diseño de Software (SDD) — SIGIT-Lab

**Proyecto:** SIGIT-Lab — Sistema web de gestión de incidencias tecnológicas en laboratorios académicos  
**Responsable de coordinación (Diseño y Modelado):** Ccorimanya Zamata José Luis  
**Fecha:** 24/11/2026  

---

## 1. Arquitectura Monolítica por Capas
SIGIT-Lab implementa una arquitectura monolítica por capas sobre Java 17 y Spring Boot 3.2.5:

1. **Presentación:** Plantillas HTML5 semánticas en servidor con **Thymeleaf** y hoja de estilos adaptable (`/css/sigitlab.css`).
2. **Control:** Controladores Spring MVC (`HomeController`, `EquipoController`, `IncidenciaController`, `ReporteController`) para recepción de peticiones HTTP, validación de parámetros y despacho de vistas.
3. **Seguridad Transversal:** **Spring Security 6** (`SecurityConfig`, `CustomUserDetailsService`, `BCryptPasswordEncoder`) con control de acceso basado en roles (`SOLICITANTE`, `TECNICO`) y protección CSRF activa.
4. **Negocio:** Servicios transaccionales (`IncidenciaService`, `PrioridadService`, `EquipoService`, `ReporteService`) que encapsulan la máquina de estados `RN-03`, las reglas `RN-01..RN-07` y la tabla determinista de prioridad `v1.0`.
5. **Acceso a Datos:** Repositorios **Spring Data JPA** (`UsuarioRepository`, `LaboratorioRepository`, `EquipoRepository`, `IncidenciaRepository`, `HistorialEstadoRepository`).
6. **Persistencia:** **H2 Database en modo archivo persistente** (`jdbc:h2:file:./data/sigitlab`) para garantizar la conservación de registros tras el reinicio (`RNF-03`).

---

## 2. Casos de Uso Detallados (Mínimo 3 completos)

### CU-01: Registrar Incidencia Tecnológica (`PB-01`, `RF-03`, `RF-04`, `RF-07`)
* **Actor principal:** `SOLICITANTE` (también accesible por `TECNICO`).
* **Precondiciones:** Usuario autenticado en sesión (`RF-01`); catálogo con al menos un laboratorio y equipo registrado.
* **Flujo principal:**
  1. El actor accede a `/incidencias/nueva`.
  2. Selecciona el equipo afectado (`equipoId`), la categoría (`HARDWARE`, `SOFTWARE`, `RED`, `ENERGIA_PERIFERICOS`), el nivel de impacto (`ALTO`, `MEDIO`, `BAJO`) e ingresa la descripción (>= 10 caracteres).
  3. El sistema valida los campos obligatorios (`RF-04`) y consulta `PrioridadService.calcularPrioridad(categoria, impacto)` (`RF-07`, `RN-05`).
  4. El sistema genera código único (`INC-YYYY-XXXX`), persiste la incidencia en estado `REGISTRADA`, marca el equipo como `CON_INCIDENCIA`, registra la entrada inicial en `HistorialEstado` y redirige a `/incidencias/{id}`.
* **Flujos alternos / excepciones:**
  * `4a.` Descripción menor a 10 caracteres, equipo inexistente o campos nulos: se rechaza el guardado (`IllegalArgumentException`), no se modifica la BD y se muestra mensaje de error en `/incidencias/nueva`.

### CU-02: Asignar e Iniciar Atención de Incidencia (`PB-02`, `RF-06`, `RN-02`, `RN-03`)
* **Actor principal:** `TECNICO`.
* **Precondiciones:** Sesión autenticada con rol `TECNICO`; existencia de incidencia en estado `REGISTRADA` o `ASIGNADA`.
* **Flujo principal:**
  1. El técnico abre `/incidencias/{id}`.
  2. En estado `REGISTRADA`, selecciona al técnico responsable y envía `POST /incidencias/{id}/asignar`. El sistema valida `RN-03` (`REGISTRADA -> ASIGNADA`), asigna `tecnicoAsignado` y registra en `HistorialEstado`.
  3. En estado `ASIGNADA`, envía `POST /incidencias/{id}/atender`. El sistema valida `RN-03` (`ASIGNADA -> EN_ATENCION`), cambia el equipo a `EN_MANTENIMIENTO` y registra en `HistorialEstado`.
* **Flujos alternos / excepciones:**
  * `2a.` Un `SOLICITANTE` intenta invocar rutas `/asignar` o `/atender`: Spring Security bloquea con **HTTP 403 Forbidden** (`RNF-02`).
  * `3a.` Se intenta una transición no consecutiva (`REGISTRADA -> EN_ATENCION`): `IncidenciaService.validarTransicion()` lanza `IllegalStateException` sin alterar el estado (`RNF-04`).

### CU-03: Registrar Solución, Cerrar y Consultar Recurrencia (`PB-03`, `RF-08`, `RF-10`, `RN-04`, `RN-07`)
* **Actor principal:** `TECNICO`.
* **Precondiciones:** Incidencia en estado `EN_ATENCION` (para solución) o `RESUELTA` (para cierre).
* **Flujo principal:**
  1. En `EN_ATENCION`, el técnico registra una descripción técnica de solución (>= 10 caracteres) vía `POST /incidencias/{id}/resolver`; el estado pasa a `RESUELTA` y se guarda en `HistorialEstado`.
  2. En `RESUELTA`, el técnico confirma y ejecuta `POST /incidencias/{id}/cerrar`; el sistema verifica que exista solución (`RN-04`), asigna `estado = CERRADA` y `fechaCierre`, restaura el equipo a `OPERATIVO` y audita en `HistorialEstado`.
  3. En `/reportes/recurrencia`, el técnico filtra por rango `desde`–`hasta`; `ReporteService` agrupa por equipo usando `COUNT(DISTINCT i.id)` (`RN-07`) mostrando incidencias totales y abiertas.
* **Flujos alternos / excepciones:**
  * `1a.` Solución vacía o < 10 caracteres: operación rechazada (`RN-04`).
  * `3a.` Rango de fechas invertido (`desde > hasta`): `ReporteService` rechaza la consulta e informa el error.

---

## 3. Diagrama de Clases y Comportamiento (Mermaid)

```mermaid
classDiagram
    class Usuario {
        +Long id
        +String username
        +String passwordHash
        +String nombreCompleto
        +RolUsuario rol
        +boolean activo
    }
    class Laboratorio {
        +Long id
        +String codigo
        +String nombre
        +String ubicacion
    }
    class Equipo {
        +Long id
        +String codigo
        +String nombre
        +String tipo
        +EstadoEquipo estadoOperativo
    }
    class Incidencia {
        +Long id
        +String codigo
        +CategoriaIncidencia categoria
        +NivelImpacto impacto
        +PrioridadIncidencia prioridad
        +EstadoIncidencia estado
        +String descripcion
        +String solucion
        +LocalDateTime fechaRegistro
        +LocalDateTime fechaCierre
    }
    class HistorialEstado {
        +Long id
        +EstadoIncidencia estadoAnterior
        +EstadoIncidencia estadoNuevo
        +String observacion
        +LocalDateTime fechaCambio
    }
    Laboratorio "1" --> "0..*" Equipo
    Equipo "1" --> "0..*" Incidencia
    Usuario "1" --> "0..*" Incidencia : solicita
    Usuario "0..1" --> "0..*" Incidencia : atiende
    Incidencia "1" --> "1..*" HistorialEstado
    Usuario "1" --> "0..*" HistorialEstado : ejecuta
```

### Máquina de Estados (`RN-03`)
```mermaid
stateDiagram-v2
    [*] --> REGISTRADA : PB-01 Registro valido (RF-03)
    REGISTRADA --> ASIGNADA : PB-02 Asignar tecnico (RF-06)
    ASIGNADA --> EN_ATENCION : PB-02 Iniciar atencion (RF-06)
    EN_ATENCION --> RESUELTA : PB-03 Registrar solucion no vacia (RF-08 / RN-04)
    RESUELTA --> CERRADA : PB-03 Verificar y cerrar (RF-08)
    CERRADA --> [*]
```

---

## 4. Modelo Lógico de Datos (5 Tablas)
| Tabla | Clave Primaria | Claves Foráneas / Restricciones |
|---|---|---|
| `usuarios` | `id` | `username UNIQUE NOT NULL`, `rol NOT NULL`, `password_hash NOT NULL` |
| `laboratorios` | `id` | `codigo UNIQUE NOT NULL` |
| `equipos` | `id` | `codigo UNIQUE NOT NULL` (`RN-06`), `laboratorio_id -> laboratorios(id)` |
| `incidencias` | `id` | `codigo UNIQUE NOT NULL`, `equipo_id -> equipos(id)`, `solicitante_id -> usuarios(id)`, `tecnico_id -> usuarios(id)` |
| `historial_estados` | `id` | `incidencia_id -> incidencias(id)`, `usuario_id -> usuarios(id)` |

---

## 5. Vistas Implementadas (Trazabilidad con Mockups)
* `/login` (`login.html`): Formulario accesible con usuario, contraseña con botón mostrar/ocultar y referencia de cuentas demo ficticias.
* `/` (`dashboard.html`): Tarjetas KPI (incidencias visibles, abiertas, resueltas, cerradas, equipos) y tabla de últimas incidencias.
* `/equipos` (`equipos/lista.html`) y `/equipos/nuevo` (`equipos/nuevo.html`): Catálogo y alta restringida a `TECNICO`.
* `/incidencias` (`incidencias/lista.html`), `/incidencias/nueva` (`incidencias/nueva.html`) y `/incidencias/{id}` (`incidencias/detalle.html`): Listado filtrado por rol, registro con validación y línea de tiempo de auditoría.
* `/reportes/recurrencia` (`reportes/recurrencia.html`): Filtro por fecha y conteo consolidado sin duplicación.
