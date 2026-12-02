import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
DOCS = os.path.join(ROOT, "docs")
G08_JSON = os.path.join(DOCS, "G08_Rendimiento", "resultados_g08.json")
G08_CHART = os.path.join(DOCS, "G08_Rendimiento", "grafico_g08_rendimiento.png")
XLSX_OUT = os.path.join(ROOT, "SIGIT_Lab_Gestion_y_ERS_Final.xlsx")
DOCX_OUT = os.path.join(ROOT, "SIGIT_Lab_Informe_Final.docx")

UNSA_HEX = "7A1432"
DARK_HEX = "1E293B"
SUB_HEX = "475569"
ALT_HEX = "F8FAFC"
OK_HEX = "DCFCE7"
WARN_HEX = "FEF3C7"


def safe_save(save_fn, path):
    try:
        save_fn(path)
        return path
    except PermissionError:
        base, ext = os.path.splitext(path)
        alt = f"{base}_v2{ext}"
        save_fn(alt)
        return alt


def generate_g08_chart(g08_data):
    labels = ["0. Frío\n(10 VU)", "1. Carga\n(10 VU)", "2. Estrés\n(25 VU)", "3. Pico\n(40 VU)", "4. Estab.\n(10 VU)"]
    p50 = [r["p50_ms"] for r in g08_data]
    p95 = [r["p95_ms"] for r in g08_data]
    p99 = [r["p99_ms"] for r in g08_data]
    tps = [r["throughput_rps"] for r in g08_data]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=200)
    x = range(len(labels))
    w = 0.26

    ax1.bar([i - w for i in x], p50, width=w, label="p50 (ms)", color="#334155")
    ax1.bar(x, p95, width=w, label="p95 (ms)", color="#7A1432")
    ax1.bar([i + w for i in x], p99, width=w, label="p99 (ms)", color="#D97706")
    for i, val in enumerate(p95):
        ax1.text(i, val + 5, f"{val:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#7A1432")
    ax1.set_title("Latencia Real Medida (ms) — Meta RNF-01: p95 <= 2000 ms", fontsize=10, fontweight="bold", color="#1E293B")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, fontsize=8)
    ax1.set_ylabel("Milisegundos (ms)", fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8, frameon=True)

    bars = ax2.bar(x, tps, width=0.52, color="#0F766E")
    for bar, val in zip(bars, tps):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 25, f"{val:.0f}", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#0F766E")
    ax2.set_title("Throughput Sostenido (req/s) — 0.0 % Errores (35,693 reqs)", fontsize=10, fontweight="bold", color="#1E293B")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels, fontsize=8)
    ax2.set_ylabel("Solicitudes por segundo (req/s)", fontsize=8.5)
    ax2.set_ylim(0, max(tps) * 1.18)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    fig.savefig(G08_CHART, bbox_inches="tight")
    plt.close(fig)


def style_sheet(ws, col_widths, header_row=3):
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_fill = PatternFill("solid", fgColor=UNSA_HEX)
    alt_fill = PatternFill("solid", fgColor=ALT_HEX)
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")

    for r in range(header_row, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            if r == header_row:
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = body_font
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if r % 2 == 0:
                    cell.fill = alt_fill
    for idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.freeze_panes = f"A{header_row + 1}"


def write_sheet_title(ws, title, subtitle):
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color=UNSA_HEX)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color=SUB_HEX)


def build_master_excel(g08_data):
    wb = openpyxl.Workbook()

    # 1. Resumen Proyecto
    ws = wb.active
    ws.title = "01_Resumen_Proyecto"
    write_sheet_title(ws, "SIGIT-Lab v1.0.0 — Consolidado Maestro del Entregable Final", "Universidad Nacional de San Agustín de Arequipa (UNSA) · Calidad de Software · 01/12/2026")
    ws.append(["Campo / Integrante", "Detalle / Rol", "Responsabilidad Principal", "Estado"])
    rows = [
        ["Producto", "SIGIT-Lab v1.0.0", "Sistema web offline de gestión de incidencias y salud de laboratorios académicos", "LIBERADO v1.0.0"],
        ["Docente", "Ing. José Rafael Delgado Bastida", "Asignatura Calidad de Software — UNSA", "Vigente"],
        ["Condori Leon Joel Isaias", "Líder de Proyecto y Requisitos", "Planificación, G01 (ERS/RTM), G02 (CCB y SC-01..04), G04 (NESMA/COSMIC/COCOMO)", "Activo"],
        ["Ccorimanya Zamata José Luis", "Arquitecto y Desarrollador Backend/UI", "G03 (SDD/UML), JPA/H2, servicios, vistas Thymeleaf y SC-04", "Activo"],
        ["Perez Huamani Jeremy Joshua", "Ingeniero de Configuración y Seguridad", "G05 (SVN r1–r11, conflicto, tags/v1.0.0), G06 (MAGERIT v3), Spring Security", "Activo"],
        ["Vera Zapacayo Jhoer Luis", "Líder de Calidad y Pruebas (QA)", "G07 (41 JUnit + 93.45 % JaCoCo), G08 (Rendimiento), G09 (10 Selenium E2E)", "Activo"],
        ["Dictamen de Liberación", "APROBADO PARA LIBERACIÓN v1.0.0", "9/9 guías cumplidas, 0 defectos críticos/altos abiertos, 100 % pruebas en verde", "APROBADO"],
    ]
    for r in rows:
        ws.append(r)
    style_sheet(ws, [28, 34, 62, 18])

    # 2. Requisitos ERS
    ws2 = wb.create_sheet("02_Requisitos_ERS")
    write_sheet_title(ws2, "Especificación de Requisitos de Software (G01 + SC-04)", "10 RF + 5 RNF + 7 RN + Innovación controlada SC-04")
    ws2.append(["ID", "Tipo", "Nombre", "Descripción Verificable", "Prioridad", "Estado"])
    reqs = [
        ["RF-01", "Funcional", "Autenticación y sesión por rol", "Permitir inicio/cierre de sesión con Spring Security (BCrypt, CSRF) diferenciando SOLICITANTE y TECNICO.", "Alta", "VERIFICADO"],
        ["RF-02", "Funcional", "Catálogo de equipos por laboratorio", "Consultar inventario por laboratorio y permitir al TECNICO registrar equipos con código único.", "Alta", "VERIFICADO"],
        ["RF-03", "Funcional", "Registro persistente de incidencias", "Registrar incidencias vinculadas a un equipo con código INC-YYYY-XXXX y fecha automática.", "Alta", "VERIFICADO"],
        ["RF-04", "Funcional", "Validación de datos obligatorios", "Exigir equipo, categoría, impacto y descripción (10–1000 caracteres) bloqueando datos inválidos.", "Alta", "VERIFICADO"],
        ["RF-05", "Funcional", "Consulta y filtrado de incidencias", "Filtrar incidencias por código, estado y prioridad respetando visibilidad por rol (RN-06).", "Alta", "VERIFICADO"],
        ["RF-06", "Funcional", "Asignación y atención técnica", "Permitir al TECNICO asignar e iniciar atención respetando transiciones secuenciales RN-03.", "Alta", "VERIFICADO"],
        ["RF-07", "Funcional", "Cálculo determinista de prioridad", "Calcular prioridad ALTA/MEDIA/BAJA según matriz 4×3 versión v1.0 con elevación RED+MEDIO→ALTA.", "Alta", "VERIFICADO"],
        ["RF-08", "Funcional", "Registro de solución y cierre", "Exigir solución técnica (>=10 caracteres) para pasar a RESUELTA y permitir cierre controlado.", "Alta", "VERIFICADO"],
        ["RF-09", "Funcional", "Historial auditable de estados", "Persistir cada cambio de estado con fecha/hora, usuario responsable y comentario (HistorialEstado).", "Alta", "VERIFICADO"],
        ["RF-10", "Funcional", "Reporte de recurrencia e informes", "Generar ranking de recurrencia por equipo y panel mensual de salud operativa (SC-04).", "Alta", "VERIFICADO"],
        ["RNF-01", "No Funcional", "Rendimiento y concurrencia", "Responder con p95 <= 2000 ms y tasa de error <= 1 % bajo 10 usuarios concurrentes (Medido: 35.5 ms, 0 %).", "Alta", "VERIFICADO"],
        ["RNF-02", "No Funcional", "Seguridad y RBAC", "Bloquear accesos no autorizados (HTTP 403), contraseñas con BCrypt, protección CSRF y cookies HttpOnly.", "Alta", "VERIFICADO"],
        ["RNF-03", "No Funcional", "Persistencia en disco", "Almacenar datos en H2 modo archivo (./data/sigitlab) garantizando supervivencia tras reinicio JVM.", "Alta", "VERIFICADO"],
        ["RNF-04", "No Funcional", "Trazabilidad e integridad", "Impedir saltos ilegales de estado y cierres sin solución; conservar bitácora inmutable de eventos.", "Alta", "VERIFICADO"],
        ["RNF-05", "No Funcional", "Usabilidad offline y accesibilidad", "Operar 100 % offline sin CDNs externos, contraste WCAG AA y soporte de impresión limpia.", "Media", "VERIFICADO"],
        ["SC-04", "Cambio Aprobado", "Dashboard Salud 0–100 y Alertas", "Índice mensual determinista por PC/lab, evolución 6 meses, motor ANO-01..04, /api/alertas/resumen y Tomar y atender.", "Alta", "VERIFICADO"],
    ]
    for r in reqs:
        ws2.append(r)
    style_sheet(ws2, [10, 16, 28, 64, 12, 14])

    # 3. Matriz de Trazabilidad
    ws3 = wb.create_sheet("03_Matriz_Trazabilidad")
    write_sheet_title(ws3, "Matriz de Trazabilidad Completa (RTM — G01 a G09)", "Enlace extremo a extremo desde requisito hasta SVN, JUnit, Rendimiento y Selenium")
    ws3.append(["ID Req", "Artefacto Diseño (G03)", "Clase Implementación", "Rev. SVN (G05)", "Prueba G07 (JUnit)", "Prueba G09 (Selenium)", "Estado"])
    rtm = [
        ["RF-01", "SDD Sec. 4 / CU-00", "SecurityConfig, CustomUserDetailsService", "r3, r5", "SigitLabIntegrationWebTest", "TC-01, TC-02, TC-07", "VERIFICADO"],
        ["RF-02", "SDD / Modelo Datos", "EquipoService, EquipoController", "r2, r4, r5", "EquipoServiceTest (3)", "TC-03", "VERIFICADO"],
        ["RF-03", "CU-01 / Incidencia", "IncidenciaService.registrarIncidencia", "r4, r5", "IncidenciaServiceTest", "TC-06", "VERIFICADO"],
        ["RF-04", "SDD Validaciones", "IncidenciaService, Bean Validation", "r4, r5", "IncidenciaServiceTest", "TC-05", "VERIFICADO"],
        ["RF-05", "CU-01 / RN-06", "IncidenciaService.listarParaUsuario", "r4, r5", "SigitLabIntegrationWebTest", "TC-02, TC-06", "VERIFICADO"],
        ["RF-06", "CU-02 / Diagrama Estados", "IncidenciaService (asignar/iniciar/tomarYAtender)", "r4, r7, r9", "IncidenciaServiceTest", "TC-08", "VERIFICADO"],
        ["RF-07", "Matriz Prioridad v1.0", "PrioridadService.calcularPrioridad", "r4", "PrioridadServiceTest (13)", "TC-06", "VERIFICADO"],
        ["RF-08", "CU-03 / RN-04", "IncidenciaService (registrarSolucion/cerrar)", "r4, r5", "IncidenciaServiceTest", "TC-08", "VERIFICADO"],
        ["RF-09", "Modelo HistorialEstado", "IncidenciaService + HistorialEstadoRepository", "r2, r4", "IncidenciaServiceTest", "TC-08 (5 eventos)", "VERIFICADO"],
        ["RF-10", "SDD Reportes", "ReporteService, SaludService, ReporteController", "r4, r7, r9", "ReporteServiceTest, SaludServiceTest", "TC-09, TC-10", "VERIFICADO"],
        ["RNF-01", "JOIN FETCH / HikariCP", "IncidenciaRepository, application.properties", "r2, r7", "G08: p95=35.5ms, 0% err", "TC-01..TC-10 (26.1s)", "VERIFICADO"],
        ["RNF-02", "CTRL-01 / MAGERIT", "SecurityConfig (RBAC/BCrypt/CSRF)", "r3, r7", "SigitLabIntegrationWebTest", "TC-04 (HTTP 403)", "VERIFICADO"],
        ["RNF-03", "Persistencia H2 File", "application.properties (jdbc:h2:file)", "r2", "verify_rnf03.py (reinicio)", "live_server H2 archivo", "VERIFICADO"],
        ["SC-04", "Salud 0–100 & ANO-01..04", "SaludService, AnomaliaService, AlertaApiController", "r6, r7, r9", "SaludServiceTest (5), AnomaliaServiceTest (2)", "TC-08, TC-10", "VERIFICADO"],
    ]
    for r in rtm:
        ws3.append(r)
    style_sheet(ws3, [10, 24, 38, 12, 32, 22, 14])

    # 4. Cambios G02
    ws4 = wb.create_sheet("04_Cambios_G02")
    write_sheet_title(ws4, "Registro de Control de Cambios (G02 — CCB)", "Ciclo formal: REGISTRADO → ANALIZADO → APROBADO/RECHAZADO → IMPLEMENTADO → VERIFICADO → CERRADO")
    ws4.append(["ID Cambio", "Solicitante / Fecha", "Descripción", "Requisitos Afectados", "Decisión CCB", "Verificación", "Estado"])
    cambios = [
        ["SC-01", "Condori / 19/11/2026", "Formalizar matriz determinista 4×3 (v1.0) con elevación RED+MEDIO→ALTA.", "RF-07, RN-05", "APROBADO", "PrioridadServiceTest (13/13)", "CERRADO"],
        ["SC-02", "Perez / 21/11/2026", "Formalizar máquina estricta RN-03 sin saltos y auditoría en HistorialEstado.", "RF-06, RF-08, RN-03, RNF-04", "APROBADO", "IncidenciaServiceTest (9/9)", "CERRADO"],
        ["SC-03", "Vera / 24/11/2026", "Caso controlado: permitir cierre directo desde EN_ATENCION sin solución.", "RF-08, RN-03, RN-04", "REPROBADO / REVERTIDO", "Violaba RN-04 y RNF-04; revertido", "RECHAZADO"],
        ["SC-04", "Perez / 01/12/2026", "Dashboard Mensual Salud 0–100, motor ANO-01..04, /api/alertas/resumen y Tomar y atender.", "RF-06, RF-10, RNF-01, RNF-02", "APROBADO", "SVN r6–r9 + 41 JUnit + Selenium TC-08/10", "CERRADO"],
    ]
    for r in cambios:
        ws4.append(r)
    style_sheet(ws4, [12, 22, 48, 24, 22, 32, 14])

    # 5. Dimensionamiento G04
    ws5 = wb.create_sheet("05_Dimensionamiento_G04")
    write_sheet_title(ws5, "Resumen de Dimensionamiento y Costos (G04 — NESMA, COSMIC, COCOMO II)", "Detalle completo con fórmulas en docs/G04_Dimensionamiento/G04_Dimensionamiento_SIGIT_Lab.xlsx")
    ws5.append(["Métrica / Escenario", "Valor", "Unidad", "Observación / Fuente"])
    g04_rows = [
        ["NESMA PFSA (Sin ajustar)", 83, "PF", "5 ILF (35 PF) + 12 Transacciones EI/EO/EQ (48 PF)"],
        ["Factor de Ajuste (VAF)", 1.00, "Índice", "14 características generales (TDI = 35)"],
        ["NESMA PFA (Ajustado)", "=B4*B5", "PF", "Fórmula viva = PFSA × VAF"],
        ["COSMIC Tamaño Funcional", 81, "CFP", "12 procesos funcionales (movimientos E, X, R, W)"],
        ["SLOC Real Medido (v1.0.0)", 5603, "SLOC", "Código Java + HTML + CSS + JS real en trunk/src"],
        ["KSLOC Base (Backfiring Java)", 5.001, "KSLOC", "Contraste real vs estimado: +12.0 % (dentro de ±20 %)"],
        ["Esfuerzo COCOMO II Base", 13.01, "PM", "A=2.94, B=1.0997, EAF=0.92; 2,081.6 horas-persona"],
        ["Duración Estimada (TDEV)", 6.63, "Meses", "Calendario nominal COCOMO II"],
        ["Tarifa Mensual Referencial", 8000, "S/ / PM", "S/ 50.00/h × 160 h/mes (estándar lab4_gestion_costos)"],
        ["Costo Total Estimado Base", "=B10*B12", "S/", "Escenario nominal (S/ 104,080.00)"],
        ["Costo Escenario Optimista (-20 %)", "=B13*0.8", "S/", "Sensibilidad -20 %"],
        ["Costo Escenario Pesimista (+20 %)", "=B13*1.2", "S/", "Sensibilidad +20 %"],
    ]
    for r in g04_rows:
        ws5.append(r)
    style_sheet(ws5, [34, 16, 14, 58])
    for row_idx in (12, 13, 14, 15):
        ws5.cell(row=row_idx, column=2).number_format = '"S/ "#,##0.00'

    # 6. SVN G05
    ws6 = wb.create_sheet("06_SVN_G05")
    write_sheet_title(ws6, "Historial Verificado de Configuración Apache Subversion (G05)", "Repositorio svn_repo_portable/ · Dump limpio 315.0 KB · 64 archivos recuperados desde tags/v1.0.0")
    ws6.append(["Rev.", "Ruta / Rama", "Mensaje Trazable", "Hito Verificado"])
    svn_rows = [
        ["r1", "/trunk, /branches, /tags", "[G05][CONFIGURACION] r1: Estructura inicial trunk, branches y tags", "Layout estándar + svn:ignore"],
        ["r2", "/trunk", "[RF-02,RF-09][DESARROLLO] r2: Modelo JPA, repositorios H2 archivo y configuracion Maven", "Entidades + H2 file"],
        ["r3", "/trunk", "[RF-01,RNF-02,G06][CONFIGURACION] r3: Seguridad RBAC Spring Security (CTRL-01) y DataInitializer", "Seguridad RBAC/BCrypt"],
        ["r4", "/trunk", "[RF-03..RF-10,RN-03][DESARROLLO] r4: Servicios de negocio, matriz prioridad v1.0 y maquina de estados", "Lógica de negocio base"],
        ["r5", "/trunk", "[RF-01..RF-10][DISENO] r5: Controladores Spring MVC, vistas Thymeleaf accesibles y estilos offline", "MVC + UI offline"],
        ["r6", "/branches/feat-sc04-salud-alertas", "[G05,SC-04][CONFIGURACION] r6: Creacion de rama branches/feat-sc04-salud-alertas", "Bifurcación controlada"],
        ["r7", "/branches/feat-sc04-salud-alertas", "[SC-04,RF-10][DESARROLLO] r7: Implementa SaludService, AnomaliaService, AlertaApiController y salud.html", "Desarrollo SC-04 en rama"],
        ["r8", "/trunk", "[G05,G06][CONFIGURACION] r8: Actualiza RELEASE_NOTES en trunk (escenario de conflicto controlado)", "Cambio concurrente"],
        ["r9", "/trunk", "[G05,SC-04][CONFIGURACION] r9: Resolucion de conflicto en RELEASE_NOTES.txt e integracion de rama feat-sc04", "Merge + conflicto resuelto"],
        ["r10", "/trunk", "[G07][CALIDAD] r10: Incorpora suite completa JUnit 5 + MockMvc (41 casos, 93.45% cobertura service)", "Suite QA completa"],
        ["r11", "/tags/v1.0.0", "[G05][CONFIGURACION] r11: Etiqueta oficial de liberacion tags/v1.0.0", "Release congelado (64 arch.)"],
    ]
    for r in svn_rows:
        ws6.append(r)
    style_sheet(ws6, [8, 34, 62, 26])

    # 7. MAGERIT G06
    ws7 = wb.create_sheet("07_Riesgos_MAGERIT_G06")
    write_sheet_title(ws7, "Análisis de Riesgos MAGERIT v3 y Controles Implementados (G06)", "6 activos críticos, 8 amenazas evaluadas, riesgo inherente vs. residual")
    ws7.append(["ID Riesgo", "Activo Crítico", "Amenaza MAGERIT", "Riesgo Inherente", "Control Implementado", "Riesgo Residual", "Evidencia"])
    magerit = [
        ["R-01", "BD H2 / Incidencias", "[A.11] Acceso no autorizado por rol", "Alto (16)", "CTRL-01: Spring Security RBAC + BCrypt", "Bajo (4)", "SigitLabIntegrationWebTest + TC-04"],
        ["R-02", "Sesiones Web", "[A.15] Falsificación CSRF / robo cookie", "Alto (12)", "CTRL-02: Token CSRF + HttpOnly + CSP", "Bajo (3)", "SecurityConfig.java"],
        ["R-03", "Historial de Estados", "[A.19] Alteración o salto ilegal de estados", "Alto (16)", "CTRL-03: Máquina estricta RN-03 + RN-04", "Bajo (3)", "IncidenciaServiceTest + TC-08"],
        ["R-04", "Archivo BD ./data/sigitlab", "[I.5] Pérdida de datos por reinicio o cierre", "Alto (12)", "CTRL-04: H2 modo archivo + respaldo", "Bajo (4)", "verify_rnf03.py"],
        ["R-05", "Código Fuente y Releases", "[E.2] Sobrescritura o pérdida de versión", "Medio (9)", "CTRL-05: SVN r1–r11 + tags/v1.0.0 + dump", "Bajo (2)", "G05_Evidencia_SVN.md"],
        ["R-06", "Panel de Salud y Alertas", "[A.24] Denegación por consultas N+1", "Medio (9)", "JOIN FETCH + open-in-view=false + HikariCP", "Bajo (2)", "G08: 35.5 ms p95 / 0 % err"],
    ]
    for r in magerit:
        ws7.append(r)
    style_sheet(ws7, [10, 24, 34, 16, 36, 14, 28])

    # 8. Pruebas G07, G08, G09
    ws8 = wb.create_sheet("08_Pruebas_G07_G08_G09")
    write_sheet_title(ws8, "Resultados Verificados de Pruebas Automatizadas (G07, G08, G09)", "100 % ejecutados sobre SIGIT-Lab v1.0.0 el 01/12/2026")
    ws8.append(["Guía", "Escenario / Suite", "Casos / Reqs", "Errores", "Métrica Clave", "Umbral", "Veredicto"])
    tests_rows = [
        ["G07", "JUnit 5 + Mockito + MockMvc (7 suites)", "41 pruebas", 0, "93.45 % líneas en service (85.82 % global)", ">= 15 casos, >= 80 %", "CUMPLE"],
        ["G08", "0. Arranque en Frío (10 VU)", f"{g08_data[0]['requests']} reqs", g08_data[0]["errores"], f"p95={g08_data[0]['p95_ms']} ms | {g08_data[0]['throughput_rps']} req/s", "Línea base Antes", "CUMPLE"],
        ["G08", "1. Carga Nominal RNF-01 (10 VU)", f"{g08_data[1]['requests']} reqs", g08_data[1]["errores"], f"p95={g08_data[1]['p95_ms']} ms (-77.5 % vs frío) | {g08_data[1]['throughput_rps']} req/s", "p95<=2000ms, err<=1%", "CUMPLE"],
        ["G08", "2. Estrés (25 VU concurrentes)", f"{g08_data[2]['requests']} reqs", g08_data[2]["errores"], f"p95={g08_data[2]['p95_ms']} ms | {g08_data[2]['throughput_rps']} req/s", "p95<=2000ms, err<=1%", "CUMPLE"],
        ["G08", "3. Pico Súbito (40 VU rampa 1s)", f"{g08_data[3]['requests']} reqs", g08_data[3]["errores"], f"p95={g08_data[3]['p95_ms']} ms | {g08_data[3]['throughput_rps']} req/s", "p95<=2000ms, err<=1%", "CUMPLE"],
        ["G08", "4. Estabilidad Sostenida (10 VU)", f"{g08_data[4]['requests']} reqs", g08_data[4]["errores"], f"p95={g08_data[4]['p95_ms']} ms | {g08_data[4]['throughput_rps']} req/s | {g08_data[4]['mem_java_mb']} MB", "Sin fugas ni errores", "CUMPLE"],
        ["G09", "Selenium WebDriver E2E (TC-01..TC-10)", "10 casos E2E", 0, "10/10 PASSED en 26.11 s + 6 capturas PNG", ">= 8 casos + regresión", "CUMPLE"],
    ]
    for r in tests_rows:
        ws8.append(r)
    style_sheet(ws8, [8, 36, 16, 10, 48, 22, 12])

    # 9. Defectos
    ws9 = wb.create_sheet("09_Defectos")
    write_sheet_title(ws9, "Registro Consolidado de Defectos (DEF-01 a DEF-06)", "100 % de defectos cerrados y verificados por regresión")
    ws9.append(["ID", "Guía", "Severidad", "Componente", "Descripción", "Solución y Regresión", "Estado"])
    defs = [
        ["DEF-01", "G07", "Crítica", "equipos/lista.html, incidencias/nueva.html", "HTTP 500 por uso de palabra reservada SpEL 'eq' en Thymeleaf.", "Renombrado a 'item'. Verificado en MockMvc y Selenium.", "CERRADO"],
        ["DEF-02", "G02", "Alta", "IncidenciaService (SC-03)", "Propuesta de cierre directo violaba RN-03 y RN-04.", "Reprobado en CCB y revertido. Blindado con pruebas unitarias.", "CERRADO"],
        ["DEF-03", "G07", "Media", "H2 WRITE_DELAY / Script RNF-03", "Terminación inmediata antes de flush a disco de H2.", "Cierre ordenado + verificación real INC-2026-0004 tras reinicio.", "CERRADO"],
        ["DEF-04", "G08", "Media", "IncidenciaRepository", "Riesgo N+1 al evaluar salud mensual con lazy loading.", "Consultas JPQL con JOIN FETCH. p95 = 35.5 ms en carga.", "CERRADO"],
        ["DEF-05", "G05", "Media", "svn_repo_setup", "Dump inicial incluía target/ (115 MB).", "svn:ignore + reconstrucción r1–r11. Dump limpio de 315 KB.", "CERRADO"],
        ["DEF-06", "G09", "Baja", "test_sigitlab_selenium.py", "Proxy interceptaba loopback y ChromeDriver 156 vs Chrome 158.", "Bypass loopback + Selenium Manager -> 10/10 PASSED.", "CERRADO"],
    ]
    for r in defs:
        ws9.append(r)
    style_sheet(ws9, [10, 8, 12, 34, 42, 44, 12])

    # 10. Bitacora Individual (sin horas fabricadas)
    ws10 = wb.create_sheet("10_Bitacora_Individual")
    write_sheet_title(ws10, "Bitácora Individual de Horas Reales (Completar por el Equipo)", "Nota de integridad: campos dejados listos para llenado real y firma de cada integrante antes de la entrega.")
    ws10.append(["Integrante", "Rol", "Actividades Realizadas", "Horas Reales (Completar)", "Conformidad / Firma"])
    bit = [
        ["Condori Leon Joel Isaias", "Líder de Proyecto y Requisitos", "G01 (ERS/RTM), G02 (CCB), G04 (Dimensionamiento)", "", "[Pendiente firma]"],
        ["Ccorimanya Zamata José Luis", "Arquitecto y Desarrollador", "G03 (SDD/UML), JPA/H2, Servicios, Thymeleaf, SC-04", "", "[Pendiente firma]"],
        ["Perez Huamani Jeremy Joshua", "Configuración y Seguridad", "G05 (SVN r1–r11), G06 (MAGERIT), Spring Security", "", "[Pendiente firma]"],
        ["Vera Zapacayo Jhoer Luis", "Calidad y Pruebas (QA)", "G07 (JUnit/JaCoCo), G08 (Rendimiento), G09 (Selenium)", "", "[Pendiente firma]"],
        ["TOTAL EQUIPO", "", "", "=SUM(D4:D7)", ""],
    ]
    for r in bit:
        ws10.append(r)
    style_sheet(ws10, [30, 28, 48, 24, 22])

    return safe_save(wb.save, XLSX_OUT)


# --- DOCX HELPERS ---
def set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="7A1432"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_heading_unsa(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.bold = True
    if level == 1:
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0x7A, 0x14, 0x32)
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="7A1432"/></w:pBdr>')
        p._p.get_or_add_pPr().append(pBdr)
    else:
        run.font.size = Pt(11.5)
        run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return p


def add_body(doc, text, bold_prefix=None, bullet=False):
    p = doc.add_paragraph(style="List Bullet" if bullet else None)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)
        rb.font.bold = True
        rb.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return p


def add_styled_table(doc, headers, rows, col_widths_cm=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    # Repetir encabezado si la tabla salta de pagina e impedir filas partidas
    hdr_trPr = table.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        set_cell_bg(hdr_cells[i], UNSA_HEX)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_idx, row in enumerate(rows):
        row_obj = table.rows[r_idx + 1]
        row_obj._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        cells = row_obj.cells
        bg = ALT_HEX if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            set_cell_bg(cells[c_idx], bg)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(8.8)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    if col_widths_cm:
        for row in table.rows:
            for idx, w in enumerate(col_widths_cm):
                row.cells[idx].width = Cm(w)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc, img_path, caption, width_in=6.0):
    if not os.path.exists(img_path):
        add_body(doc, f"[Imagen no encontrada: {img_path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Inches(width_in))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after = Pt(8)
    cr = cp.add_run(caption)
    cr.font.name = "Calibri"
    cr.font.size = Pt(8.8)
    cr.font.italic = True
    cr.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("SIGIT-Lab v1.0.0 — Informe Final Integrador (UNSA · Calidad de Software)   |   Página ")
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def build_final_docx(g08_data):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.2)
        add_page_number_footer(sec)

    # --- PORTADA ---
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_uni.paragraph_format.space_before = Pt(24)
    r = p_uni.add_run("UNIVERSIDAD NACIONAL DE SAN AGUSTÍN DE AREQUIPA\n")
    r.font.name = "Calibri"; r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = RGBColor(0x7A, 0x14, 0x32)
    r2 = p_uni.add_run("FACULTAD DE INGENIERÍA DE PRODUCCIÓN Y SERVICIOS\nESCUELA PROFESIONAL DE INGENIERÍA DE SISTEMAS")
    r2.font.name = "Calibri"; r2.font.size = Pt(11); r2.font.bold = True; r2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(36)
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("INFORME FINAL INTEGRADOR — ENTREGABLE 3\nSIGIT-Lab v1.0.0")
    rt.font.name = "Calibri"; rt.font.size = Pt(21); rt.font.bold = True; rt.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(26)
    rs = p_sub.add_run("Sistema Web de Gestión de Incidencias Tecnológicas, Salud Operativa Mensual y Detección Determinista de Anomalías en Laboratorios Académicos\nAplicación Integral de las Nueve Guías de Laboratorio (G01–G09)")
    rs.font.name = "Calibri"; rs.font.size = Pt(11.5); rs.font.italic = True; rs.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    add_styled_table(
        doc,
        ["Campo", "Información Oficial del Proyecto"],
        [
            ["Asignatura", "Calidad de Software — Semestre 2026-B"],
            ["Docente", "Ing. José Rafael Delgado Bastida"],
            ["Integrantes y Roles", "Condori Leon Joel Isaias (Líder de Proyecto / Requisitos)\nCcorimanya Zamata José Luis (Arquitectura y Desarrollo)\nPerez Huamani Jeremy Joshua — Grupo A (Configuración SVN y Seguridad)\nVera Zapacayo Jhoer Luis (Calidad y Pruebas QA)"],
            ["Versión Liberada", "v1.0.0 — Etiqueta SVN tags/v1.0.0 (revisión r11)"],
            ["Dictamen de Calidad", "APROBADO PARA LIBERACIÓN (41/41 JUnit, 93.45 % JaCoCo, 35.5 ms p95 G08, 10/10 Selenium G09)"],
            ["Ciudad y Fecha", "Arequipa, Perú — 01 de diciembre de 2026"],
        ],
        [4.5, 12.1],
    )
    doc.add_page_break()

    # --- RESUMEN EJECUTIVO ---
    add_heading_unsa(doc, "Resumen Ejecutivo")
    add_body(
        doc,
        "SIGIT-Lab v1.0.0 es una aplicación web institucional 100 % offline construida con Java 17, Spring Boot 3.2.5, Spring Security 6, Thymeleaf y base de datos persistente H2 en modo archivo para gestionar el ciclo de vida completo de incidencias tecnológicas en laboratorios académicos [1], [11]–[15]. El desarrollo aplicó rigurosamente las nueve guías del curso (G01–G09), culminando con la incorporación controlada del cambio SC-04: un Dashboard Mensual de Salud Operativa por Laboratorio y Estación (0–100), motor determinista de anomalías (ANO-01..04 y SALUD-01), alertas en tiempo real (/api/alertas/resumen) y acción atómica «Tomar y atender» compatible con la máquina de estados RN-03.",
    )
    add_styled_table(
        doc,
        ["Guía", "Entregable Verificado", "Resultado Real Medido en v1.0.0", "Estado"],
        [
            ["G01", "ERS IEEE 830 + RTM + Instrumentos", "10 RF, 5 RNF, 7 RN, 2 roles, 3 procesos (PB-01..03)", "CUMPLE"],
            ["G02", "Control de Cambios (CCB)", "SC-01, SC-02, SC-03 (reprobado/revertido), SC-04 (aprobado)", "CUMPLE"],
            ["G03", "SDD + 5 Diagramas UML/Arq. + UI", "Arquitectura en capas, 5 diagramas PNG + 6 capturas UI reales", "CUMPLE"],
            ["G04", "NESMA, COSMIC y COCOMO II (S/)", "83 PFA, 81 CFP, 5,603 SLOC reales, 13.01 PM (S/ 104,080.00)", "CUMPLE"],
            ["G05", "Apache Subversion (SVN)", "11 rev. (r1–r11), rama feat-sc04, conflicto r9, tags/v1.0.0, dump 315 KB", "CUMPLE"],
            ["G06", "Gestión de Riesgos MAGERIT v3", "6 activos, 8 amenazas, riesgo inherente vs residual, CTRL-01..05", "CUMPLE"],
            ["G07", "Pruebas Unitarias JUnit 5 + JaCoCo", "41/41 PASSED (0 fallos), 93.45 % líneas en service (85.82 % global)", "CUMPLE"],
            ["G08", "Rendimiento (JMeter .jmx + Harness)", "35,693 reqs, 0.0 % err, carga p95=35.5 ms, pico 40 VU=42.7 ms", "CUMPLE"],
            ["G09", "Selenium WebDriver E2E + Regresión", "10/10 PASSED en 26.11 s, reporte HTML + 6 capturas PNG reales", "CUMPLE"],
        ],
        [1.3, 5.2, 8.1, 2.0],
    )

    # --- SECCION 1 ---
    add_heading_unsa(doc, "1. Descripción del Problema, Usuarios, Objetivos y Organización (G01)")
    add_body(
        doc,
        "En los laboratorios académicos de cómputo, las fallas de hardware, software, periféricos y conectividad se reportan de manera informal (mensajes sueltos o cuadernos físicos), lo que provoca pérdida de trazabilidad, retrasos en la atención de fallas críticas de red, ausencia de historial técnico por estación e incapacidad para detectar qué computadoras o laboratorios se degradan mes a mes [1]. SIGIT-Lab resuelve esta problemática mediante un flujo centralizado, auditable, determinista y completamente operativo sin acceso a Internet.",
    )
    add_body(doc, "Docentes y estudiantes que registran fallas, validan sus datos y consultan únicamente sus propios tickets (RN-06).", bold_prefix="Rol SOLICITANTE: ", bullet=True)
    add_body(doc, "Personal de soporte que administra el catálogo de equipos, atiende incidencias bajo máquina estricta de estados (RN-03/RN-04), consulta recurrencia (RF-10) y monitorea el Dashboard de Salud Mensual y alertas (SC-04).", bold_prefix="Rol TECNICO: ", bullet=True)
    add_body(doc, "Tres procesos de negocio cubiertos extremo a extremo: PB-01 (Registro y priorización determinista v1.0), PB-02 (Asignación, atención, solución obligatoria y cierre auditado) y PB-03 (Análisis de recurrencia, salud mensual 0–100 y alertas tempranas).", bold_prefix="Alcance funcional: ", bullet=True)
    add_figure(doc, os.path.join(DOCS, "G01_Requerimientos", "organigrama_sigitlab.png"), "Figura 1. Organigrama del equipo de desarrollo y asignación de responsabilidades (G01–G09).", width_in=5.8)

    # --- SECCION 2 ---
    add_heading_unsa(doc, "2. Ingeniería de Requisitos y Gestión de Cambios (G01 y G02)")
    add_body(
        doc,
        "La especificación de requisitos siguió las prácticas de IEEE 830 e ISO/IEC/IEEE 29148 [2], [3], definiendo 10 Requisitos Funcionales (RF-01..RF-10), 5 Requisitos No Funcionales verificables (RNF-01..RNF-05) y 7 Reglas de Negocio (RN-01..RN-07). Bajo la Guía 02, todo cambio siguió el ciclo REGISTRADO → ANALIZADO → APROBADO/RECHAZADO → IMPLEMENTADO → VERIFICADO → CERRADO.",
    )
    add_styled_table(
        doc,
        ["ID", "Solicitante", "Descripción del Cambio", "Decisión CCB", "Resultado / Trazabilidad"],
        [
            ["SC-01", "Condori", "Matriz de prioridad determinista 4×3 (v1.0) con elevación RED+MEDIO→ALTA.", "APROBADO", "13/13 en PrioridadServiceTest (CERRADO)"],
            ["SC-02", "Perez", "Formalización estricta de máquina de estados RN-03 + HistorialEstado.", "APROBADO", "9/9 en IncidenciaServiceTest (CERRADO)"],
            ["SC-03", "Vera", "Caso controlado G02: permitir cierre directo sin solución desde EN_ATENCION.", "REPROBADO", "Violaba RN-04/RNF-04; revertido en comité"],
            ["SC-04", "Perez", "Dashboard Salud Mensual 0–100, motor ANO-01..04, alertas y Tomar y atender.", "APROBADO", "SVN r6–r9 + 41 JUnit + Selenium TC-08/10"],
        ],
        [1.4, 2.0, 6.2, 2.4, 4.6],
    )

    # --- SECCION 3 ---
    add_heading_unsa(doc, "3. Análisis, Diseño, Arquitectura e Innovación SC-04 (G03)")
    add_body(
        doc,
        "SIGIT-Lab implementa una arquitectura en capas (Presentación SSR Thymeleaf → Controladores Spring MVC/REST → Servicios de Dominio → Repositorios Spring Data JPA → Base de Datos H2 en modo archivo) [12]–[15]. Se deshabilitó open-in-view y se emplearon consultas JPQL con JOIN FETCH para erradicar el patrón N+1.",
    )
    add_figure(doc, os.path.join(DOCS, "G03_Analisis_Diseno", "arquitectura_capas.png"), "Figura 2. Arquitectura en capas de SIGIT-Lab v1.0.0 (100 % offline).", width_in=5.8)
    add_figure(doc, os.path.join(DOCS, "G03_Analisis_Diseno", "casos_de_uso_sigitlab.png"), "Figura 3. Diagrama de Casos de Uso (SOLICITANTE y TECNICO).", width_in=5.5)
    add_figure(doc, os.path.join(DOCS, "G03_Analisis_Diseno", "diagrama_clases_sigitlab.png"), "Figura 4. Diagrama de Clases de dominio y servicios.", width_in=5.8)
    add_figure(doc, os.path.join(DOCS, "G03_Analisis_Diseno", "diagrama_estados_incidencia.png"), "Figura 5. Máquina de estados estricta de incidencias (RN-03 y RN-04).", width_in=5.6)
    add_figure(doc, os.path.join(DOCS, "G03_Analisis_Diseno", "modelo_datos_sigitlab.png"), "Figura 6. Modelo relacional persistido en H2 modo archivo (./data/sigitlab).", width_in=5.6)

    add_heading_unsa(doc, "3.1 Innovación Controlada (SC-04): Salud Mensual 0–100 y Motor de Anomalías", level=2)
    add_body(
        doc,
        "Para reducir tiempos de respuesta y visibilizar el deterioro progresivo de cada laboratorio sin recurrir a modelos opacos ni dependencias de Internet, SC-04 introdujo reglas 100 % deterministas y auditables:",
    )
    add_body(doc, "Salud(PC, mes) = clamp(0, 100, 100 − 20·ALTA − 10·MEDIA − 5·BAJA − 10·Abiertas − 15·Recaídas<48h). Clasificación: Saludable (>=85), Observación (60–84), Crítico (<60). Se calcula además el promedio mensual por laboratorio, la variación Δ respecto al mes anterior y una serie histórica de 6 meses.", bold_prefix="Índice de Salud Operativa v1.0 (SaludService): ", bullet=True)
    add_body(doc, "ANO-01 (reincidencia rápida >=2 incidencias en 7 días), ANO-02 (correlación de laboratorio: >=2 equipos distintos con misma categoría en <60 min), ANO-03 (SLA: ALTA 4h, MEDIA 24h, BAJA 72h; riesgo >=75 %, vencido >=100 %), ANO-04 (recaída post-cierre <48h) y SALUD-01 (caída mensual <= -15 pts o equipo crítico).", bold_prefix="Motor de Anomalías (AnomaliaService): ", bullet=True)
    add_body(doc, "Botón atómico «Tomar y atender» (ejecuta REGISTRADA → ASIGNADA → EN_ATENCION auditando ambos eventos), sugerencia copiable de soluciones previas del mismo equipo y sondeo cada 15 s en /api/alertas/resumen.", bold_prefix="Aceleración operativa: ", bullet=True)

    # --- SECCION 4 ---
    add_heading_unsa(doc, "4. Dimensionamiento Funcional, Esfuerzo y Costos en Soles (G04)")
    add_body(
        doc,
        "Se aplicaron formalmente NESMA FPA v2.3 [4], COSMIC v5.0 [5] y COCOMO II [6] en el libro con fórmulas vivas docs/G04_Dimensionamiento/G04_Dimensionamiento_SIGIT_Lab.xlsx, empleando la tarifa académica estándar de S/ 50.00/hora (S/ 8,000.00/PM).",
    )
    add_styled_table(
        doc,
        ["Método / Indicador", "Resultado Calculado", "Detalle Técnico y Contraste Real"],
        [
            ["NESMA FPA v2.3", "83 PFSA · VAF 1.00 · 83 PFA", "5 ILF (35 PF) + 12 transacciones EI/EO/EQ (48 PF)."],
            ["COSMIC v5.0", "81 CFP", "12 procesos funcionales (27 Entry, 24 Exit, 18 Read, 12 Write)."],
            ["SLOC Real Medido vs. Estimado", "5,603 SLOC vs. 5,001 SLOC", "Desviación de +12.0 % (dentro de la banda de precisión ±20 %)."],
            ["COCOMO II Base (100 %)", "13.01 PM · 2,081.6 h · 6.63 meses", "Costo base: S/ 104,080.00 (1 persona: 13.01 m; 3 personas: 4.34 m)."],
            ["Sensibilidad ±20 %", "S/ 83,264.00 a S/ 124,896.00", "Rango presupuestal optimista (-20 %) y pesimista (+20 %)."],
        ],
        [4.3, 4.8, 7.5],
    )

    # --- SECCION 5 ---
    add_heading_unsa(doc, "5. Gestión de Configuración con Apache Subversion (G05)")
    add_body(
        doc,
        "El repositorio Apache Subversion (svn_repo_portable/) se estructuró siguiendo el estándar trunk/branches/tags [9], [10] excluyendo binarios mediante svn:ignore (target, data). Se completaron 11 revisiones trazables (r1–r11), incluyendo bifurcación de rama branches/feat-sc04-salud-alertas (r6–r7), edición concurrente en trunk/RELEASE_NOTES.txt (r8), resolución real de conflicto vía svn merge y svn resolve --accept working (r9), carga de la suite de 41 pruebas (r10) y congelamiento de tags/v1.0.0 (r11).",
    )
    add_body(doc, "Dump portable limpio generado en svn_repo_setup/sigitlab_svn_dump_v1.0.0.dump (315.0 KB). La verificación de recuperación limpia mediante svn export sobre tags/v1.0.0 restauró exactamente 64 archivos fuente intactos sin binarios compilados.", bold_prefix="Verificación de recuperación: ")

    # --- SECCION 6 ---
    add_heading_unsa(doc, "6. Análisis y Gestión de Riesgos MAGERIT v3 (G06)")
    add_body(
        doc,
        "Siguiendo MAGERIT v3 [7], [8], se inventariaron 6 activos críticos y 8 amenazas con valoración de riesgo inherente frente a riesgo residual tras implementar 5 controles verificables en código:",
    )
    add_styled_table(
        doc,
        ["Control", "Amenaza Mitigada", "Implementación Técnica", "Inherente → Residual", "Verificación"],
        [
            ["CTRL-01", "Acceso no autorizado por rol", "Spring Security RBAC + BCrypt", "Alto (16) → Bajo (4)", "MockMvc + Selenium TC-04 (403)"],
            ["CTRL-02", "CSRF y secuestro de sesión", "Token CSRF + HttpOnly + CSP", "Alto (12) → Bajo (3)", "SecurityConfig.java"],
            ["CTRL-03", "Saltos de estado sin solución", "Máquina estricta RN-03/RN-04", "Alto (16) → Bajo (3)", "IncidenciaServiceTest + TC-08"],
            ["CTRL-04", "Pérdida de datos tras reinicio", "H2 modo archivo (./data/sigitlab)", "Alto (12) → Bajo (4)", "verify_rnf03.py (OK)"],
            ["CTRL-05", "Pérdida de versiones/código", "SVN r1–r11 + tags/v1.0.0 + dump", "Medio (9) → Bajo (2)", "svn export (64 archivos)"],
        ],
        [1.8, 3.6, 4.4, 3.0, 3.8],
    )

    # --- SECCION 7 ---
    add_heading_unsa(doc, "7. Pruebas Unitarias, Integración y Cobertura JaCoCo (G07)")
    add_body(
        doc,
        "Se ejecutó mvn -o -B test package con JDK 17, JUnit 5.10.2, Mockito 5.7.0, Spring MockMvc y JaCoCo 0.8.13 [16], [17], logrando 41/41 pruebas aprobadas (0 fallos, 0 errores) y una cobertura real de líneas de 93.45 % (442/473) en la capa de lógica de negocio (edu.unsa.sigitlab.service) y 85.82 % (781/910) a nivel global, superando holgadamente los mínimos de 15 pruebas y 80 % exigidos.",
    )
    add_styled_table(
        doc,
        ["Clase / Suite de Servicio (JaCoCo)", "Líneas Cubiertas", "Total Líneas", "Cobertura (%)"],
        [
            ["SaludService (SC-04)", "160", "161", "99.38 %"],
            ["IncidenciaService", "133", "142", "93.66 %"],
            ["AnomaliaService (SC-04)", "81", "99", "81.82 %"],
            ["EquipoService", "24", "26", "92.31 %"],
            ["PrioridadService", "19", "20", "95.00 %"],
            ["ReporteService", "18", "18", "100.00 %"],
            ["DTOs inmutables de servicio (7 records)", "7", "7", "100.00 %"],
            ["TOTAL CAPA LÓGICA DE NEGOCIO (service)", "442", "473", "93.45 %"],
        ],
        [7.6, 3.0, 3.0, 3.0],
    )
    add_body(doc, "Durante las pruebas de integración web se detectó el defecto crítico DEF-01 (HTTP 500 por usar la palabra reservada SpEL 'eq' en th:each de Thymeleaf). Se corrigió renombrando a 'item' y se verificó mediante regresión completa en JUnit (41/41) y Selenium (10/10).", bold_prefix="Ciclo defecto–corrección–regresión: ")

    # --- SECCION 8 ---
    add_heading_unsa(doc, "8. Pruebas de Rendimiento y Concurrencia (G08)")
    add_body(
        doc,
        "Se diseñó el plan oficial Apache JMeter docs/G08_Rendimiento/SIGIT_Lab_Plan_G08.jmx [18] con 4 perfiles concurrentes (Carga 10 VU, Estrés 25 VU, Pico 40 VU y Estabilidad 10 VU) evaluando 4 transacciones autenticadas (GET /, GET /incidencias, GET /reportes/salud, GET /api/alertas/resumen). Debido a que Apache JMeter CLI no estaba instalado en el entorno local, la ejecución real contra sigit-lab-1.0.0.jar se efectuó mediante el harness concurrente multihilo reproducible run_g08_benchmark.py acumulando 35,693 solicitudes HTTP reales con 0.0 % de errores.",
    )
    g08_rows = []
    for r in g08_data:
        g08_rows.append([
            r["escenario"],
            str(r["vus"]),
            f"{r['requests']:,}",
            f"{r['error_pct']} %",
            f"{r['p50_ms']} ms",
            f"{r['p95_ms']} ms",
            f"{r['throughput_rps']} req/s",
            "CUMPLE" if r["cumple_rnf01"] else "NO",
        ])
    add_styled_table(
        doc,
        ["Escenario", "VUs", "Reqs", "Error", "p50", "p95", "Throughput", "RNF-01"],
        g08_rows,
        [4.7, 1.0, 1.5, 1.3, 1.7, 1.8, 2.6, 2.0],
    )
    add_figure(doc, G08_CHART, "Figura 7. Latencia (p50/p95/p99) y Throughput reales medidos sobre SIGIT-Lab v1.0.0 (35,693 solicitudes, 0 % errores).", width_in=6.1)
    add_body(doc, "Entre el arranque frío inicial (p95 = 158.1 ms) y la operación estable con consultas JOIN FETCH, open-in-view=false y pool HikariCP (p95 = 35.5 ms), la latencia p95 disminuyó en un 77.5 %, quedando 56 veces por debajo del límite RNF-01 (2,000 ms). Incluso bajo un pico súbito de 40 usuarios concurrentes, p95 se mantuvo en 42.7 ms con 0 errores y memoria JVM estable en 666.8 MB.", bold_prefix="Análisis Antes vs. Después: ")

    # --- SECCION 9 ---
    add_heading_unsa(doc, "9. Pruebas Automatizadas E2E con Selenium WebDriver (G09)")
    add_body(
        doc,
        "Se automatizaron 10 escenarios E2E completos (TC-01 a TC-10, superando el mínimo de 8) en docs/G09_Selenium/test_sigitlab_selenium.py con Selenium WebDriver 4.52, pytest 9.2 y Google Chrome 158 en modo headless [19] contra la instancia viva sigit-lab-1.0.0.jar. Los 10 casos pasaron en 26.11 s (100 % verde), generando el reporte autocontenido reporte_selenium_g09.html y 6 capturas PNG reales que validan tanto la regresión del núcleo como el incremento SC-04.",
    )
    add_styled_table(
        doc,
        ["Caso", "Requisito", "Flujo Validado en Navegador Real", "Resultado"],
        [
            ["TC-01 / TC-02", "RF-01", "Rechazo de login inválido y acceso autenticado como SOLICITANTE", "PASSED"],
            ["TC-03 / TC-04", "RF-02, RNF-02", "Consulta catálogo sin alta y bloqueo HTTP 403 en 3 rutas de técnico", "PASSED"],
            ["TC-05 / TC-06", "RF-03, RF-04, RF-07", "Bloqueo de descripción corta y registro RED+MEDIO → Prioridad ALTA", "PASSED"],
            ["TC-07 / TC-08", "RF-01, RF-06, RF-08, SC-04", "Logout, login técnico, Tomar y atender, solución, cierre y 5 eventos RN-03", "PASSED"],
            ["TC-09 / TC-10", "RF-10, SC-04", "Reporte de recurrencia y Dashboard Salud Mensual 0–100 + anomalías", "PASSED"],
        ],
        [2.4, 3.0, 9.2, 2.0],
    )
    caps = os.path.join(DOCS, "G09_Selenium", "capturas")
    add_figure(doc, os.path.join(caps, "01_dashboard_solicitante.png"), "Figura 8. Captura real Selenium (TC-02): Panel Operativo del rol Solicitante.", width_in=5.5)
    add_figure(doc, os.path.join(caps, "04_ciclo_cerrado_rn03.png"), "Figura 9. Captura real Selenium (TC-08): Incidencia cerrada con 5 eventos auditados (RN-03/RN-04).", width_in=5.5)
    add_figure(doc, os.path.join(caps, "06_dashboard_salud_mensual.png"), "Figura 10. Captura real Selenium (TC-10): Dashboard Mensual de Salud Operativa 0–100 y Alertas ANO-01..04 (SC-04).", width_in=5.8)

    # --- SECCION 10 ---
    add_heading_unsa(doc, "10. Registro de Defectos, Dictamen de Liberación, Limitaciones y Sustentación")
    add_body(
        doc,
        "Durante el ciclo completo de ingeniería y verificación se registraron 6 defectos/hallazgos reales (DEF-01 a DEF-06), todos cerrados y validados por pruebas de regresión (0 defectos críticos o altos abiertos). El detalle completo consta en docs/Registro_Defectos.md y docs/Dictamen_Liberacion_y_Limitaciones.md.",
    )
    add_body(doc, "APROBADO PARA LIBERACIÓN v1.0.0. El producto satisface las 9 guías del curso, los umbrales de cobertura (93.45 %), rendimiento (35.5 ms p95, 0 % error), seguridad RBAC/CSRF, control de configuración SVN y verificación E2E Selenium (10/10).", bold_prefix="Veredicto Oficial: ")
    add_body(doc, "1) H2 embebido en disco es ideal para operación local académica (<=40 VU); para despliegue multi-sede se recomienda migrar a PostgreSQL. 2) G08 incluye el plan oficial JMeter .jmx junto con benchmark multihilo Python al no estar JMeter CLI en PATH. 3) Se declara con transparencia el uso de IA generativa como apoyo de desarrollo y documentación bajo supervisión técnica; todas las compilaciones, pruebas, métricas y capturas reportadas fueron ejecutadas realmente sobre v1.0.0. Las horas individuales reales se completan manualmente en la hoja 10_Bitacora_Individual.", bold_prefix="Limitaciones y transparencia: ")

    add_heading_unsa(doc, "10.1 Guion Sugerido de Sustentación Grupal (20 minutos)", level=2)
    add_styled_table(
        doc,
        ["Bloque", "Tiempo", "Expositor Sugerido", "Contenido y Demo en Vivo"],
        [
            ["1. Problema, ERS y Cambios", "4 min", "Condori Leon Joel Isaias", "G01 (RF/RNF), G02 (SC-01..SC-04), G04 (83 PFA / S/ 104,080)"],
            ["2. Arquitectura y Demo Live", "6 min", "Ccorimanya Zamata José Luis", "G03 (UML) + Demo en vivo: registro RED+MEDIO→ALTA, Tomar y atender, cierre y /reportes/salud"],
            ["3. SVN y Seguridad MAGERIT", "5 min", "Perez Huamani Jeremy Joshua", "G05 (r1–r11, conflicto r9, tags/v1.0.0, dump 315 KB) + G06 (RBAC 403 en vivo)"],
            ["4. QA: JUnit, G08, Selenium", "5 min", "Vera Zapacayo Jhoer Luis", "G07 (41/41, 93.45 % JaCoCo), G08 (35.5 ms p95), G09 (10/10 Selenium) y Dictamen final"],
        ],
        [3.8, 1.5, 4.4, 6.9],
    )

    # --- SECCION 11: REFERENCIAS IEEE ---
    add_heading_unsa(doc, "11. Referencias Bibliográficas (Formato IEEE)")
    refs = [
        "[1] J. R. Delgado Bastida, Trabajo Final Integrador: Desarrollo de un producto de software con aplicación de las nueve guías de laboratorio, Calidad de Software, UNSA, Arequipa, Perú, 2026.",
        "[2] IEEE, IEEE Recommended Practice for Software Requirements Specifications, IEEE Std 830-1998, Oct. 1998.",
        "[3] ISO/IEC/IEEE, Systems and software engineering — Life cycle processes — Requirements engineering, ISO/IEC/IEEE 29148:2018, Nov. 2018.",
        "[4] NESMA, Definitions and Counting Guidelines for the Application of Function Point Analysis (FPA), Version 2.3, 2015.",
        "[5] COSMIC, The COSMIC Functional Size Measurement Method — Measurement Manual, Version 5.0, 2020.",
        "[6] B. W. Boehm et al., Software Cost Estimation with COCOMO II, Prentice Hall, 2000.",
        "[7] Ministerio de Hacienda y Administraciones Públicas / CCN-CERT, MAGERIT v3: Metodología de Análisis y Gestión de Riesgos de los Sistemas de Información, PAe, España, 2012.",
        "[8] Centro Criptológico Nacional (CCN-CERT), Guías CCN-STIC y metodología de análisis de riesgos, 2025. https://www.ccn-cert.cni.es/",
        "[9] B. Collins-Sussman, B. W. Fitzpatrick y C. M. Pilato, Version Control with Subversion (The Subversion Book). https://svnbook.red-bean.com/",
        "[10] TortoiseSVN Project, TortoiseSVN Documentation and Subversion CLI Reference. https://tortoisesvn.net/support.html",
        "[11] Oracle, Java SE 17 & JDK 17 Documentation. https://docs.oracle.com/en/java/javase/17/",
        "[12] Broadcom / Spring Team, Spring Boot 3.2 Reference Documentation. https://docs.spring.io/spring-boot/reference/",
        "[13] Broadcom / Spring Team, Spring Security 6 Reference Documentation. https://docs.spring.io/spring-security/reference/",
        "[14] Thymeleaf Project, Thymeleaf 3.1 Official Documentation. https://www.thymeleaf.org/documentation.html",
        "[15] H2 Database Engine, H2 Database Documentation. https://h2database.com/html/main.html",
        "[16] Apache Software Foundation, Apache Maven Guides and Documentation. https://maven.apache.org/guides/index.html",
        "[17] JUnit Team & JaCoCo Team, JUnit 5 User Guide & JaCoCo Documentation. https://junit.org/junit5/ y https://www.jacoco.org/jacoco/",
        "[18] Apache Software Foundation, Apache JMeter User's Manual (v5.6). https://jmeter.apache.org/usermanual/index.html",
        "[19] Selenium Project, Selenium WebDriver Documentation. https://www.selenium.dev/documentation/",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(9.2)
        r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    return safe_save(doc.save, DOCX_OUT)


def main():
    with open(G08_JSON, encoding="utf-8") as f:
        g08_data = json.load(f)
    generate_g08_chart(g08_data)
    xlsx_path = build_master_excel(g08_data)
    docx_path = build_final_docx(g08_data)
    print(f"CHART={G08_CHART}")
    print(f"XLSX={xlsx_path}")
    print(f"DOCX={docx_path}")


if __name__ == "__main__":
    main()
