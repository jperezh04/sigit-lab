import os
import glob
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
G04_DIR = os.path.join(BASE_DIR, "docs", "G04_Dimensionamiento")
os.makedirs(G04_DIR, exist_ok=True)


def count_real_sloc():
    java_files = glob.glob(os.path.join(BASE_DIR, "trunk", "src", "main", "java", "**", "*.java"), recursive=True)
    web_files = glob.glob(os.path.join(BASE_DIR, "trunk", "src", "main", "resources", "**", "*.*"), recursive=True)
    java_lines = 0
    for f in java_files:
        with open(f, encoding="utf-8", errors="ignore") as fh:
            java_lines += sum(1 for line in fh if line.strip() and not line.strip().startswith(("//", "/*", "*")))
    web_lines = 0
    for f in web_files:
        if f.endswith((".html", ".css", ".js", ".properties")):
            with open(f, encoding="utf-8", errors="ignore") as fh:
                web_lines += sum(1 for line in fh if line.strip())
    return len(java_files), java_lines, web_lines


def style_header(ws, row_idx, cols, color="0F4C81"):
    fill = PatternFill("solid", fgColor=color)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[row_idx].height = 24


def style_table_rows(ws, start_row, end_row, cols, total_row=None):
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    alt = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DBEAFE")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    for r in range(start_row, end_row + 1):
        is_tot = (r == total_row)
        for c in range(1, cols + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            cell.font = bold_font if is_tot else body_font
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if is_tot:
                cell.fill = tot_fill
            elif r % 2 == 1:
                cell.fill = alt


def auto_width(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_g04():
    num_java_files, java_sloc, web_sloc = count_real_sloc()
    total_sloc = java_sloc + web_sloc
    ksloc_real = round(total_sloc / 1000.0, 3)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # ------------------------------------------------------------------
    # HOJA 1: NESMA (FPA — Puntos de Funcion)
    # ------------------------------------------------------------------
    ws1 = wb.create_sheet("NESMA_FPA")
    ws1["A1"] = "GUÍA 04 — DIMENSIONAMIENTO NESMA (FPA) — SIGIT-Lab v1.0.0"
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="0F4C81")
    ws1["A2"] = "Método separado de COSMIC. Complejidad estándar IFPUG/NESMA (ILF/EIF/EI/EO/EQ)."
    ws1["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="475569")

    ws1.append([])
    ws1.append(["ID", "Componente Funcional (SIGIT-Lab)", "Tipo NESMA", "Complejidad", "Peso Estándar", "Justificación / Requisito"])
    style_header(ws1, 4, 6)

    nesma_items = [
        ("N-01", "Tabla usuarios (autenticación y roles)", "ILF", "Baja", 7, "RF-01, RNF-02"),
        ("N-02", "Tabla laboratorios", "ILF", "Baja", 7, "RF-02, RF-09"),
        ("N-03", "Tabla equipos (código único RN-06)", "ILF", "Baja", 7, "RF-02, RF-09"),
        ("N-04", "Tabla incidencias (ticket completo)", "ILF", "Media", 10, "RF-03..RF-08, RF-10"),
        ("N-05", "Tabla historial_estados (auditoría RN-03)", "ILF", "Baja", 7, "RF-06, RF-08, RNF-04"),
        ("N-06", "Iniciar / cerrar sesión (Spring Security)", "EI", "Baja", 3, "RF-01"),
        ("N-07", "Registrar incidencia + validación + prioridad v1.0", "EI", "Media", 4, "RF-03, RF-04, RF-07"),
        ("N-08", "Asignar técnico / iniciar atención / tomar-atender", "EI", "Media", 4, "RF-06, RN-03, SC-04"),
        ("N-09", "Registrar solución y cerrar incidencia", "EI", "Media", 4, "RF-08, RN-04"),
        ("N-10", "Registrar y actualizar estado de equipo", "EI", "Baja", 3, "RF-09, RN-06"),
        ("N-11", "Consultar catálogo de equipos", "EQ", "Baja", 3, "RF-02"),
        ("N-12", "Consultar incidencias propias / bandeja técnica", "EQ", "Media", 4, "RF-05, RN-01"),
        ("N-13", "Consultar detalle e historial de transiciones", "EQ", "Baja", 3, "RF-05, RN-03"),
        ("N-14", "Reporte consolidado de recurrencia + CSV", "EO", "Media", 5, "RF-10, RN-07"),
        ("N-15", "Dashboard de Salud Operativa (0-100) + Tendencia 6m", "EO", "Alta", 7, "SC-04, RF-10"),
        ("N-16", "API JSON de alertas y anomalías (ANO-01..04 + SLA)", "EO", "Media", 5, "SC-04"),
    ]
    for row in nesma_items:
        ws1.append(list(row))

    end_nesma = 4 + len(nesma_items)
    ws1.append(["TOTAL", "Puntos de Función Sin Ajustar (PFSA / UFP)", "", "", f"=SUM(E5:E{end_nesma})", "Suma exacta NESMA"])
    ws1.append(["VAF", "Factor de Ajuste (TDI = 35 -> 0.65 + 0.01*35)", "", "", "=0.65+0.01*35", "Entorno local persistente con seguridad RBAC"])
    ws1.append(["PFA", "Puntos de Función Ajustados (NESMA)", "", "", f"=ROUND(E{end_nesma+1}*E{end_nesma+2},2)", "Línea base NESMA"])
    ws1.append(["KSLOC_EQ", "Equivalencia estimada Java (53 LOC/PF / 1000)", "", "", f"=ROUND((E{end_nesma+3}*53)/1000,3)", "Factor Backfiring Java estándar"])
    style_table_rows(ws1, 5, end_nesma + 4, 6, total_row=end_nesma + 3)
    auto_width(ws1, [11, 44, 13, 14, 16, 38])

    # ------------------------------------------------------------------
    # HOJA 2: COSMIC (ISO/IEC 19761 — CFP)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("COSMIC_CFP")
    ws2["A1"] = "GUÍA 04 — DIMENSIONAMIENTO COSMIC (ISO/IEC 19761) — SIGIT-Lab v1.0.0"
    ws2["A1"].font = Font(name="Calibri", size=13, bold=True, color="0F4C81")
    ws2["A2"] = "Conteo independiente de NESMA basado en movimientos de datos Entry (E), Exit (X), Read (R) y Write (W)."
    ws2["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="475569")

    ws2.append([])
    ws2.append(["ID", "Proceso Funcional COSMIC", "E (Entry)", "X (Exit)", "R (Read)", "W (Write)", "CFP Total", "Requisito"])
    style_header(ws2, 4, 8)

    cosmic_items = [
        ("CF-01", "Autenticar usuario y crear sesión", 1, 1, 1, 0, "RF-01"),
        ("CF-02", "Cerrar sesión e invalidar cookie", 1, 1, 0, 0, "RF-01"),
        ("CF-03", "Listar catálogo de equipos y laboratorios", 1, 2, 2, 0, "RF-02"),
        ("CF-04", "Registrar incidencia + prioridad + actualizar equipo + historial", 1, 1, 2, 3, "RF-03, RF-04, RF-07"),
        ("CF-05", "Listar incidencias filtradas por rol", 1, 1, 2, 0, "RF-05, RN-01"),
        ("CF-06", "Consultar detalle, historial, SLA y soluciones previas", 1, 3, 4, 0, "RF-05, SC-04"),
        ("CF-07", "Asignar técnico a incidencia", 1, 1, 2, 2, "RF-06"),
        ("CF-08", "Iniciar atención técnica (EN_ATENCION)", 1, 1, 1, 3, "RF-06"),
        ("CF-09", "Tomar y atender en un clic (atómico RN-03)", 1, 1, 2, 4, "SC-04, RF-06"),
        ("CF-10", "Registrar solución (RESUELTA)", 1, 1, 1, 2, "RF-08, RN-04"),
        ("CF-11", "Verificar y cerrar incidencia (CERRADA)", 1, 1, 1, 3, "RF-08"),
        ("CF-12", "Registrar nuevo equipo (código único RN-06)", 1, 1, 2, 1, "RF-09"),
        ("CF-13", "Generar reporte de recurrencia por período", 1, 1, 2, 0, "RF-10, RN-07"),
        ("CF-14", "Generar Dashboard de Salud Mensual + Tendencia 6 meses", 1, 3, 3, 0, "SC-04, RF-10"),
        ("CF-15", "Evaluar anomalías (ANO-01..04) y entregar JSON de alertas", 1, 1, 3, 0, "SC-04"),
    ]
    for idx, (cid, name, e, x, r, w, req) in enumerate(cosmic_items, start=5):
        ws2.append([cid, name, e, x, r, w, f"=SUM(C{idx}:F{idx})", req])

    end_c = 4 + len(cosmic_items)
    ws2.append([
        "TOTAL", "Tamaño Funcional Total COSMIC (CFP)",
        f"=SUM(C5:C{end_c})", f"=SUM(D5:D{end_c})", f"=SUM(E5:E{end_c})", f"=SUM(F5:F{end_c})",
        f"=SUM(G5:G{end_c})", "Total CFP verificable"
    ])
    style_table_rows(ws2, 5, end_c + 1, 8, total_row=end_c + 1)
    auto_width(ws2, [10, 46, 11, 11, 11, 11, 13, 24])

    # ------------------------------------------------------------------
    # HOJA 3: COCOMO_Costos_Soles (Escenarios 1 y 3 personas + Sensibilidad ±20%)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("COCOMO_Costos_Soles")
    ws3["A1"] = "GUÍA 04 — ESTIMACIÓN COCOMO, ESCENARIOS (1 Y 3 PERSONAS) Y SENSIBILIDAD ±20 %"
    ws3["A1"].font = Font(name="Calibri", size=13, bold=True, color="0F4C81")
    ws3["A2"] = "Modelo COCOMO Orgánico (a=2.4, b=1.05, c=2.5, d=0.38) y tarifa académica estándar S/ 50.00/h (160 h/PM = S/ 8,000/PM)."
    ws3["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="475569")

    ws3.append([])
    ws3.append(["Parámetro Base", "Valor / Fórmula", "Unidad / Nota"])
    style_header(ws3, 4, 3)
    params = [
        ["Archivos Java de producción (trunk/src/main/java)", num_java_files, "Conteo real en repositorio v1.0.0"],
        ["SLOC reales Java (sin comentarios ni líneas vacías)", java_sloc, "Medición directa del código compilado"],
        ["SLOC reales Web (HTML/CSS/JS/Properties)", web_sloc, "Medición directa de plantillas y recursos"],
        ["KSLOC reales totales SIGIT-Lab", "=ROUND((B6+B7)/1000,3)", "Miles de líneas reales (Java + Web)"],
        ["KSLOC derivados de NESMA (53 LOC/PF)", "=NESMA_FPA!E24", "Referencia funcional NESMA"],
        ["KSLOC Base para COCOMO (promedio NESMA y Real)", "=ROUND((B8+B9)/2,3)", "Tamaño consolidado para estimación"],
        ["Coeficiente a (COCOMO Orgánico)", 2.4, "Proyecto pequeño y equipo familiarizado"],
        ["Exponente b (COCOMO Orgánico)", 1.05, "Modo orgánico"],
        ["Factor de Ajuste de Esfuerzo (EAF)", 1.00, "Nominal (producto estándar académico)"],
        ["Horas por Persona-Mes (PM)", 160, "Jornada mensual estándar"],
        ["Tarifa horaria profesional en Perú (S/ / hora)", 50.00, "Alineada a Lab 04 (S/ 50/h -> S/ 8,000/PM)"],
        ["Costo por Persona-Mes (S/ / PM)", "=B14*B15", "Soles peruanos (PEN)"],
    ]
    for p in params:
        ws3.append(p)
    style_table_rows(ws3, 5, 16, 3)
    ws3["B15"].number_format = '"S/ "#,##0.00'
    ws3["B16"].number_format = '"S/ "#,##0.00'

    # Tabla de Escenarios de Sensibilidad ±20% y 1 vs 3 personas
    ws3.append([])
    ws3.append(["Escenario", "Factor Tamaño", "KSLOC", "Esfuerzo (PM)", "Esfuerzo (Horas)", "Duración 1 Persona (meses)", "Duración 3 Personas (meses)", "Duración COCOMO TDEV (meses)", "Costo Total (S/)"])
    style_header(ws3, 18, 9)
    scen_rows = [
        ("Optimista (-20 %)", 0.80),
        ("Base (0 %)", 1.00),
        ("Pesimista (+20 %)", 1.20),
    ]
    for idx, (label, fac) in enumerate(scen_rows, start=19):
        ws3.append([
            label,
            fac,
            f"=ROUND($B$10*B{idx},3)",
            f"=ROUND($B$11*POWER(C{idx},$B$12)*$B$13,2)",
            f"=ROUND(D{idx}*$B$14,1)",
            f"=ROUND(D{idx}/1,2)",
            f"=ROUND(D{idx}/3,2)",
            f"=ROUND(2.5*POWER(D{idx},0.38),2)",
            f"=ROUND(D{idx}*$B$16,2)",
        ])
        ws3[f"B{idx}"].number_format = "0%"
        ws3[f"I{idx}"].number_format = '"S/ "#,##0.00'
    style_table_rows(ws3, 19, 21, 9, total_row=20)

    # Tabla de contraste con horas reales (transparente)
    ws3.append([])
    ws3.append(["Contraste Estimado vs. Real (Equipo Académico)", "Valor / Fórmula", "Interpretación"])
    style_header(ws3, 23, 3, color="1E40AF")
    contraste = [
        ["Esfuerzo estimado COCOMO Base (horas)", "=E20", "Referencia teórica de industria para desarrollo completo"],
        ["Esfuerzo académico registrado (horas — editable por equipo)", 96, "Referencia académica (4 integrantes x ~24h efectivas en 4 semanas; actualizar con Bitacora_Individual)"],
        ["Variación porcentual (Real vs. COCOMO Base)", "=ROUND((B25-B24)/B24,4)", "Menor esfuerzo por uso de Spring Boot starters, JPA y generación asistida"],
        ["Costo equivalente de horas registradas (S/)", "=B25*$B$15", "Valorización en soles a tarifa académica S/ 50/h"],
    ]
    for row in contraste:
        ws3.append(row)
    style_table_rows(ws3, 24, 27, 3)
    ws3["B26"].number_format = "0.0%"
    ws3["B27"].number_format = '"S/ "#,##0.00'

    auto_width(ws3, [44, 15, 13, 15, 16, 22, 22, 24, 18])

    out_xlsx = os.path.join(G04_DIR, "G04_Dimensionamiento_SIGIT_Lab.xlsx")
    wb.save(out_xlsx)

    # Memoria de calculo Markdown
    pfsa = sum(x[4] for x in nesma_items)
    pfa = round(pfsa * 1.0, 2)
    ksloc_nesma = round(pfa * 53 / 1000.0, 3)
    ksloc_base = round((ksloc_real + ksloc_nesma) / 2.0, 3)
    cfp_total = sum(e + x + r + w for _, _, e, x, r, w, _ in cosmic_items)
    pm_base = round(2.4 * (ksloc_base ** 1.05), 2)
    hrs_base = round(pm_base * 160, 1)
    tdev_base = round(2.5 * (pm_base ** 0.38), 2)
    costo_base = round(pm_base * 8000, 2)

    md_path = os.path.join(G04_DIR, "G04_Memoria_Dimensionamiento.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(
            "# Guía 04 — Memoria de Dimensionamiento (NESMA, COSMIC y COCOMO)\n\n"
            "**Proyecto:** SIGIT-Lab v1.0.0 — Calidad de Software (UNSA)  \n"
            "**Responsable de coordinación (Estimaciones):** Ccorimanya Zamata José Luis  \n"
            "**Libro de cálculo auditable:** `docs/G04_Dimensionamiento/G04_Dimensionamiento_SIGIT_Lab.xlsx`  \n\n"
            "---\n\n"
            "## 1. Resumen de Resultados Verificables\n"
            f"* **NESMA (FPA):** `PFSA = {pfsa}` puntos de función sin ajustar; con `TDI = 35` (`VAF = 1.00`) → **`PFA = {pfa} PF`** (`{ksloc_nesma} KSLOC` equivalentes en Java).\n"
            f"* **COSMIC (ISO/IEC 19761 — conteo separado):** 15 procesos funcionales evaluados (`CF-01` a `CF-15`) → **`{cfp_total} CFP`**.\n"
            f"* **Conteo real de código fuente (`trunk/src/main`):** `{num_java_files}` archivos Java (`{java_sloc}` SLOC) + recursos web (`{web_sloc}` SLOC) = **`{total_sloc}` SLOC (`{ksloc_real} KSLOC`)**.\n"
            f"* **COCOMO Orgánico (KSLOC base = `{ksloc_base}`):**\n"
            f"  * **Base (0 %):** `{pm_base} PM` (`{hrs_base} horas`), `TDEV = {tdev_base} meses`, **Costo = `S/ {costo_base:,.2f}`** (tarifa `S/ 50.00/h`).\n"
            f"  * **Escenario 1 persona:** `{pm_base} meses` nominales.\n"
            f"  * **Escenario 3 personas:** `{round(pm_base / 3, 2)} meses` nominales.\n"
            f"  * **Sensibilidad ±20 %:** calculada dinámicamente con fórmulas en la pestaña `COCOMO_Costos_Soles`.\n\n"
            "## 2. Contraste con Horas Reales y Limitaciones\n"
            "La estimación COCOMO refleja un proyecto tradicional desde cero. La reducción en esfuerzo académico real se explica "
            "por el uso de Spring Boot 3.2.5 (autoconfiguración, Spring Data JPA, Spring Security), plantillas Thymeleaf y "
            "asistencia de IA declarada. La celda de horas reales en el Excel queda parametrizada para actualizarse con el "
            "cierre exacto de `Bitacora_Individual`.\n"
        )
    print(f"G04_OK PFSA={pfsa} CFP={cfp_total} REAL_SLOC={total_sloc} KSLOC_BASE={ksloc_base} PM={pm_base} COSTO_PEN={costo_base}")


if __name__ == "__main__":
    build_g04()
