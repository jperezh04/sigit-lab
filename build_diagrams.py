import os
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.environ.get("TEMP", "."), "mpl_cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def _box(ax, x, y, w, h, text, fc="#F8FAFC", ec="#334155", fs=9, bold=False, tc="#0F172A"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor=fc, edgecolor=ec, linewidth=1.6
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        fontweight="bold" if bold else "normal", color=tc
    )


def _arrow(ax, x1, y1, x2, y2, style="-|>", ls="-", color="#334155", label=None, lx=0, ly=0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle=style, lw=1.4, color=color, linestyle=ls)
    )
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label,
                ha="center", va="center", fontsize=8, color="#1E293B",
                bbox=dict(boxstyle="round,pad=0.15", fc="#FFFFFF", ec="none", alpha=0.85))


def gen_organigrama(out_path):
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.94, "SIGIT-Lab | Organigrama y Roles Transversales (G01)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F4C81")

    _box(ax, 0.30, 0.77, 0.40, 0.10,
         "Asignatura Calidad de Software — UNSA\nDocente: Ing. José Rafael Delgado Bastida",
         fc="#DBEAFE", ec="#1D4ED8", fs=9.5, bold=True)
    _box(ax, 0.32, 0.58, 0.36, 0.09,
         "Equipo SIGIT-Lab (4 Integrantes)\nTodos documentan: Analista · Dev · Config · Calidad",
         fc="#FEF3C7", ec="#B45309", fs=9, bold=True)
    _arrow(ax, 0.50, 0.77, 0.50, 0.67)

    miembros = [
        (0.03, "Condori Leon\nJoel Isaias", "Coord. Requisitos\ny Cambios (G01, G02)", "#E0F2FE", "#0369A1"),
        (0.275, "Ccorimanya Zamata\nJosé Luis", "Coord. Diseño, UML\ny Estimaciones (G03, G04)", "#ECFDF5", "#047857"),
        (0.52, "Perez Huamani\nJeremy Joshua (Grp A)", "Coord. Configuración SVN\ny Riesgos MAGERIT (G05, G06)", "#F3E8FF", "#7E22CE"),
        (0.765, "Vera Zapacayo\nJhoer Luis", "Coord. Pruebas JUnit/JMeter/\nSelenium y Calidad (G07-G09)", "#FFE4E6", "#BE123C"),
    ]
    for x, nombre, coord, fc, ec in miembros:
        _box(ax, x, 0.27, 0.21, 0.20, f"{nombre}\n\n{coord}", fc=fc, ec=ec, fs=8.3, bold=True)
        _arrow(ax, 0.50, 0.58, x + 0.105, 0.47)

    _box(ax, 0.08, 0.06, 0.84, 0.12,
         "Regla de Participación Transversal: Cada estudiante asume y documenta evidencia real en los 4 roles\n"
         "(Analista de Requisitos · Desarrollador Java · Responsable de Configuración SVN · Evaluador de Calidad)",
         fc="#F1F5F9", ec="#475569", fs=8.8)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def gen_arquitectura(out_path):
    fig, ax = plt.subplots(figsize=(10, 6.8), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.95, "SIGIT-Lab | Arquitectura Monolítica por Capas (G03)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F4C81")

    _box(ax, 0.24, 0.81, 0.52, 0.08, "Cliente Web (Navegador HTTP)\nRoles: SOLICITANTE | TECNICO ENCARGADO", fc="#DBEAFE", ec="#1D4ED8", fs=9, bold=True)
    _box(ax, 0.24, 0.67, 0.52, 0.09, "PRESENTACIÓN\nPlantillas Thymeleaf + CSS Adaptable (/css/sigitlab.css)", fc="#F8FAFC", ec="#475569", fs=9)
    _box(ax, 0.16, 0.52, 0.48, 0.09, "CONTROL (Spring MVC)\nHomeController · EquipoController · IncidenciaController · ReporteController", fc="#F8FAFC", ec="#475569", fs=8.5)
    _box(ax, 0.68, 0.52, 0.29, 0.09, "SEGURIDAD TRANSVERSAL\nSpring Security 6 (RBAC, BCrypt, CSRF)", fc="#FEF3C7", ec="#B45309", fs=8.5, bold=True)
    _box(ax, 0.16, 0.36, 0.68, 0.10, "NEGOCIO (Servicios Transaccionales)\nIncidenciaService (RN-01..04) · PrioridadService (v1.0) · EquipoService · ReporteService", fc="#DCFCE7", ec="#15803D", fs=8.8, bold=True)
    _box(ax, 0.24, 0.21, 0.52, 0.09, "ACCESO A DATOS\nRepositorios Spring Data JPA (Hibernate)", fc="#F8FAFC", ec="#475569", fs=9)
    _box(ax, 0.24, 0.06, 0.52, 0.09, "PERSISTENCIA EN ARCHIVO\nH2 Database (jdbc:h2:file:./data/sigitlab) — Sobrevive reinicios (RNF-03)", fc="#F3E8FF", ec="#7E22CE", fs=8.8, bold=True)

    _arrow(ax, 0.50, 0.81, 0.50, 0.76)
    _arrow(ax, 0.50, 0.67, 0.40, 0.61)
    _arrow(ax, 0.64, 0.565, 0.68, 0.565, style="-", ls="--", color="#B45309")
    _arrow(ax, 0.40, 0.52, 0.40, 0.46)
    _arrow(ax, 0.50, 0.36, 0.50, 0.30)
    _arrow(ax, 0.50, 0.21, 0.50, 0.15)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def gen_casos_uso(out_path):
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.95, "SIGIT-Lab | Diagrama de Casos de Uso (G03)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F4C81")

    boundary = FancyBboxPatch((0.23, 0.06), 0.54, 0.83, boxstyle="round,pad=0.01", fc="#F8FAFC", ec="#0F4C81", lw=1.8)
    ax.add_patch(boundary)
    ax.text(0.50, 0.86, "Sistema SIGIT-Lab", ha="center", va="center", fontsize=10, fontweight="bold", color="#0F4C81")

    _box(ax, 0.03, 0.54, 0.15, 0.14, "Actor:\nSOLICITANTE", fc="#DBEAFE", ec="#1D4ED8", fs=9.5, bold=True)
    _box(ax, 0.82, 0.36, 0.15, 0.14, "Actor:\nTECNICO\nENCARGADO", fc="#FCE7F3", ec="#BE185D", fs=9.5, bold=True)

    ucs = [
        (0.32, 0.74, "UC-01: Iniciar / Cerrar Sesión (RF-01)"),
        (0.32, 0.63, "UC-02: Consultar Catálogo Equipos (RF-02)"),
        (0.32, 0.52, "UC-03: Registrar Incidencia + Prioridad (RF-03, RF-04, RF-07)"),
        (0.32, 0.41, "UC-04: Consultar Incidencias Propias (RF-05)"),
        (0.32, 0.30, "UC-05: Asignar e Iniciar Atención (RF-06)"),
        (0.32, 0.19, "UC-06: Registrar Solución y Cerrar (RF-08)"),
        (0.32, 0.08, "UC-07: Gestionar Equipos (RF-09) y Recurrencia (RF-10)"),
    ]
    for x, y, lbl in ucs:
        _box(ax, x, y, 0.36, 0.075, lbl, fc="#FFFFFF", ec="#475569", fs=8.2)

    for uy in [0.775, 0.665, 0.555, 0.445]:
        _arrow(ax, 0.18, 0.61, 0.32, uy, style="-", color="#1D4ED8")
    for uy in [0.775, 0.665, 0.335, 0.225, 0.115]:
        _arrow(ax, 0.82, 0.43, 0.68, uy, style="-", color="#BE185D")

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def gen_estados(out_path):
    fig, ax = plt.subplots(figsize=(11, 3.8), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.90, "SIGIT-Lab | Máquina de Estados Estricta de Incidencia (RN-03 / RNF-04)",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F4C81")

    states = [
        (0.03, "REGISTRADA", "#DBEAFE", "#1D4ED8"),
        (0.22, "ASIGNADA", "#E0E7FF", "#4338CA"),
        (0.41, "EN_ATENCION", "#FEF3C7", "#B45309"),
        (0.60, "RESUELTA", "#DCFCE7", "#15803D"),
        (0.79, "CERRADA", "#E2E8F0", "#334155"),
    ]
    for x, name, fc, ec in states:
        _box(ax, x, 0.45, 0.15, 0.20, name, fc=fc, ec=ec, fs=9, bold=True)

    _arrow(ax, 0.18, 0.55, 0.22, 0.55, label="asignar\n(TECNICO)", ly=0.14)
    _arrow(ax, 0.37, 0.55, 0.41, 0.55, label="atender\n(TECNICO)", ly=0.14)
    _arrow(ax, 0.56, 0.55, 0.60, 0.55, label="resolver\n(RN-04)", ly=0.14)
    _arrow(ax, 0.75, 0.55, 0.79, 0.55, label="cerrar\n(RN-04)", ly=0.14)

    _box(ax, 0.12, 0.10, 0.76, 0.17,
         "Toda transición no consecutiva o retroceso es rechazada por IncidenciaService.validarTransicion()\n"
         "sin alterar el estado. Cada paso válido genera auditoría obligatoria en HistorialEstado.",
         fc="#FEF2F2", ec="#B91C1C", fs=8.5)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def gen_modelo_datos(out_path):
    fig, ax = plt.subplots(figsize=(11, 5.8), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.94, "SIGIT-Lab | Modelo Relacional de Datos H2 (G03)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F4C81")

    _box(ax, 0.04, 0.62, 0.24, 0.22,
         "laboratorios\n-----------------\nPK id\nUQ codigo\nnombre\nubicacion", fc="#EFF6FF", ec="#1D4ED8", fs=8.3)
    _box(ax, 0.38, 0.62, 0.25, 0.24,
         "equipos\n-----------------\nPK id\nUQ codigo (RN-06)\nnombre, tipo\nestado_operativo\nFK laboratorio_id", fc="#ECFDF5", ec="#047857", fs=8.3)
    _box(ax, 0.72, 0.62, 0.24, 0.24,
         "usuarios\n-----------------\nPK id\nUQ username\npassword_hash\nnombre_completo\nrol, activo", fc="#FEF3C7", ec="#B45309", fs=8.3)
    _box(ax, 0.25, 0.12, 0.31, 0.34,
         "incidencias\n-----------------\nPK id\nUQ codigo\nFK equipo_id\nFK solicitante_id\nFK tecnico_id (nullable)\ncategoria, impacto, prioridad\nestado, descripcion, solucion\nfecha_registro, fecha_cierre", fc="#F3E8FF", ec="#7E22CE", fs=8.1)
    _box(ax, 0.65, 0.16, 0.30, 0.27,
         "historial_estados\n-----------------\nPK id\nFK incidencia_id\nFK usuario_id\nestado_anterior\nestado_nuevo\nobservacion, fecha_cambio", fc="#FFE4E6", ec="#BE123C", fs=8.2)

    _arrow(ax, 0.28, 0.73, 0.38, 0.73, label="1 : N", ly=0.04)
    _arrow(ax, 0.48, 0.62, 0.42, 0.46, label="1 : N", lx=-0.04)
    _arrow(ax, 0.76, 0.62, 0.56, 0.36, label="1 : N", lx=-0.03, ly=0.04)
    _arrow(ax, 0.56, 0.29, 0.65, 0.29, label="1 : N", ly=0.04)
    _arrow(ax, 0.84, 0.62, 0.82, 0.43, label="1 : N", lx=0.04)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def gen_clases(out_path):
    fig, ax = plt.subplots(figsize=(11.5, 6.6), dpi=180)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.95, "SIGIT-Lab | Diagrama de Clases de Dominio y Servicios (G03)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F4C81")

    _box(ax, 0.03, 0.65, 0.22, 0.22,
         "Laboratorio\n-----------------\n- id: Long\n- codigo: String\n- nombre: String\n- ubicacion: String",
         fc="#EFF6FF", ec="#1D4ED8", fs=8.0)
    _box(ax, 0.34, 0.63, 0.26, 0.25,
         "Equipo\n-----------------\n- id: Long\n- codigo: String\n- nombre: String\n- tipo: String\n- estadoOperativo: EstadoEquipo",
         fc="#ECFDF5", ec="#047857", fs=8.0)
    _box(ax, 0.70, 0.63, 0.27, 0.25,
         "Usuario\n-----------------\n- id: Long\n- username: String\n- passwordHash: String\n- nombreCompleto: String\n- rol: RolUsuario",
         fc="#FEF3C7", ec="#B45309", fs=8.0)

    _box(ax, 0.30, 0.21, 0.33, 0.33,
         "Incidencia\n-----------------\n- id: Long / codigo: String\n- categoria: CategoriaIncidencia\n- impacto: NivelImpacto\n- prioridad: PrioridadIncidencia\n- estado: EstadoIncidencia\n- descripcion / solucion: String\n- fechaRegistro / fechaCierre",
         fc="#F3E8FF", ec="#7E22CE", fs=8.0)
    _box(ax, 0.70, 0.25, 0.27, 0.26,
         "HistorialEstado\n-----------------\n- id: Long\n- estadoAnterior: EstadoIncidencia\n- estadoNuevo: EstadoIncidencia\n- observacion: String\n- fechaCambio: LocalDateTime",
         fc="#FFE4E6", ec="#BE123C", fs=8.0)

    _box(ax, 0.03, 0.04, 0.94, 0.11,
         "Capa de Servicios (@Service): PrioridadService.calcularPrioridad() [v1.0]  |  "
         "IncidenciaService (registrar, asignar, iniciarAtencion, registrarSolucion, cerrar, validarTransicion)  |  "
         "EquipoService  |  ReporteService.generarReporteRecurrencia()",
         fc="#F1F5F9", ec="#334155", fs=8.1, bold=True)

    _arrow(ax, 0.25, 0.76, 0.34, 0.76, label="1..*", ly=0.04)
    _arrow(ax, 0.47, 0.63, 0.47, 0.54, label="1..*", lx=0.03)
    _arrow(ax, 0.70, 0.70, 0.63, 0.44, label="solicita / atiende", lx=-0.03, ly=0.04)
    _arrow(ax, 0.63, 0.38, 0.70, 0.38, label="1..*", ly=0.04)
    _arrow(ax, 0.835, 0.63, 0.835, 0.51, label="audita", lx=0.04)

    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    base = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
    gen_organigrama(os.path.join(base, "docs", "G01_Requerimientos", "organigrama_sigitlab.png"))
    gen_arquitectura(os.path.join(base, "docs", "G03_Analisis_Diseno", "arquitectura_capas.png"))
    gen_casos_uso(os.path.join(base, "docs", "G03_Analisis_Diseno", "casos_de_uso_sigitlab.png"))
    gen_estados(os.path.join(base, "docs", "G03_Analisis_Diseno", "diagrama_estados_incidencia.png"))
    gen_modelo_datos(os.path.join(base, "docs", "G03_Analisis_Diseno", "modelo_datos_sigitlab.png"))
    gen_clases(os.path.join(base, "docs", "G03_Analisis_Diseno", "diagrama_clases_sigitlab.png"))
    print("DIAGRAMS_OK")
