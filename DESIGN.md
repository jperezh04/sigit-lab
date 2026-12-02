# Design System — SIGIT-Lab

## Mode & Visual World

- **Surface Mode:** `Operate` (Consola operativa de incidencias y activos de laboratorios académicos).
- **Physical Scene:** Laboratorios de cómputo y redes del Pabellón de Sistemas (UNSA) bajo iluminación diurna/fluorescente, con necesidad de escaneo rápido de códigos de activos, prioridades y colas de atención, más soporte de tema oscuro opcional para trabajo prolongado.
- **Color Strategy:** **Committed Shell + Warm Technical Surface** — barra/encabezado institucional de grafito profundo (`#171b24`) con acento **Guinda UNSA (`#8c1d40`)** sobre papel técnico cálido (`#f5f3ee`) y láminas blancas limpias (`#ffffff`).

## Tokens

### Surfaces & Ink (Light Mode)
| Token | Value | Role |
|---|---|---|
| `--bg-canvas` | `#f5f3ee` | Fondo principal de trabajo (papel técnico cálido) |
| `--bg-surface` | `#ffffff` | Contenedores principales, tablas y formularios |
| `--bg-subtle` | `#eceae2` | Barras de herramientas, cabeceras de tabla y celdas secundarias |
| `--bg-shell` | `#171b24` | Barra superior institucional |
| `--ink-primary` | `#181c24` | Texto principal (contraste > 15:1 sobre blanco) |
| `--ink-secondary` | `#475063` | Metadatos, etiquetas secundarias y textos de ayuda |
| `--border-subtle` | `#ddd9cf` | Bordes estructurales de tablas y secciones |
| `--border-strong` | `#6c7486` | Bordes de controles de formulario (contraste ≥ 4.5:1) |

### Institutional Accent
| Token | Value | Role |
|---|---|---|
| `--accent` | `#8c1d40` | Guinda UNSA — acciones primarias, estado activo, foco de marca |
| `--accent-hover` | `#701532` | Hover de acciones primarias |
| `--accent-soft` | `#fbf0f3` | Fondo suave de selección y celdas destacadas |
| `--accent-border` | `#e4b4c2` | Borde de realce en matriz y badges activos |

### Semantic State Tokens (WCAG AA + Non-Color Signifiers)
- **Crítico / Alta / Con Incidencia:** Ink `#991b1b`, Bg `#fef2f2`, Border `#fecaca`, Dot `#dc2626`
- **Alerta / Media / En Atención / En Mantenimiento:** Ink `#92400e`, Bg `#fffbeb`, Border `#fde68a`, Dot `#d97706`
- **Operativo / Baja / Cerrada / Éxito:** Ink `#166534`, Bg `#f0fdf4`, Border `#bbf7d0`, Dot `#16a34a`
- **Registrada / Info:** Ink `#1d4ed8`, Bg `#eff6ff`, Border `#bfdbfe`, Dot `#2563eb`
- **Asignada:** Ink `#4338ca`, Bg `#eef2ff`, Border `#c7d2fe`, Dot `#4f46e5`
- **Resuelta:** Ink `#0f766e`, Bg `#f0fdfa`, Border `#99f6e4`, Dot `#0d9488`

## Typography

- **UI Family:** `'Segoe UI Variable', 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif` (cero dependencias externas para operación 100 % offline).
- **Monospace Family (strictly for asset codes, ticket IDs, timestamps, tabular data):** `'Cascadia Code', 'Consolas', 'SFMono-Regular', ui-monospace, monospace` con `font-variant-numeric: tabular-nums`.
- **Fixed Rem Scale (Operate Mode, tight ratio 1.15–1.2):**
  - `h1`: `1.625rem` (26px), `font-weight: 700`, `letter-spacing: -0.025em`
  - `h2`: `1.1875rem` (19px), `font-weight: 700`, `letter-spacing: -0.015em`
  - `h3`: `1rem` (16px), `font-weight: 600`
  - Body: `0.9375rem` (15px), `line-height: 1.55`, prose measure `68ch`
  - Inputs/Controls: `max(1rem, 1em)` (mínimo 16px para evitar zoom automático en iOS)

## Signature Moves

1. **Mapa Operativo de Laboratorios (Dashboard):** Grilla estructurada por laboratorio (`LAB-A`, `LAB-B`) donde cada equipo aparece como ficha táctica con código monoespaciado, estado en tiempo real y acceso directo a reporte de incidencia.
2. **Matriz Interactiva de Prioridad Determinista `v1.0` (`RF-07 / RN-05`):** En `/incidencias/nueva`, la tabla de decisión `4×3` reacciona en vivo a la categoría e impacto elegidos, resaltando la celda exacta y la regla `SC-01` (`RED + MEDIO → ALTA`).
3. **Stepper de Ciclo de Vida `RN-03`:** En `/incidencias/{id}`, una barra secuencial de 5 pasos (`REGISTRADA → ASIGNADA → EN_ATENCION → RESUELTA → CERRADA`) con `aria-current="step"` muestra el avance exacto y la acción técnica siguiente.
4. **Reporte de Recurrencia Imprimible y Exportable:** En `/reportes/recurrencia`, barras proporcionales en tabla, presets rápidos de fechas, exportación CSV con BOM UTF-8 y hoja de estilos `@media print`.

## Craft Floor & Accessibility Guarantees

- Sin kickers/eyebrows sobre encabezados, sin tarjetas anidadas, sin bordes decorativos unilaterales, sin emojis como iconos (iconografía SVG vectorial consistente de trazo `1.75px`).
- Navegación con un único `<nav>` semántico que colapsa a Popover nativo (`popover="auto"`) mediante `ResizeObserver` y marca la ruta activa con `aria-current="page"`.
- Tablas en contenedor con `container-type: inline-size`, `tabindex="0"`, `role="region"`, encabezados pegajosos y modo apilado en pantallas estrechas.
- Cero JavaScript inline (`onclick`) para compatibilidad estricta con CSP.
