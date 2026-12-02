package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.service.AnomaliaService;
import edu.unsa.sigitlab.service.RecurrenciaEquipoDTO;
import edu.unsa.sigitlab.service.ReporteService;
import edu.unsa.sigitlab.service.SaludLaboratorioDTO;
import edu.unsa.sigitlab.service.SaludService;
import edu.unsa.sigitlab.service.TendenciaMensualDTO;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.time.LocalDate;
import java.time.YearMonth;
import java.time.format.DateTimeParseException;
import java.util.List;

/**
 * RF-10 / RN-07 / SC-04: Reportes consolidados de recurrencia y dashboard de salud operativa mensual.
 */
@Controller
@RequestMapping("/reportes")
public class ReporteController {

    private final ReporteService reporteService;
    private final SaludService saludService;
    private final AnomaliaService anomaliaService;

    public ReporteController(ReporteService reporteService,
                             SaludService saludService,
                             AnomaliaService anomaliaService) {
        this.reporteService = reporteService;
        this.saludService = saludService;
        this.anomaliaService = anomaliaService;
    }

    @GetMapping("/recurrencia")
    public String recurrencia(
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate desde,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate hasta,
            Model model) {

        LocalDate fechaDesde = desde != null ? desde : LocalDate.now().minusDays(30);
        LocalDate fechaHasta = hasta != null ? hasta : LocalDate.now();

        model.addAttribute("desde", fechaDesde);
        model.addAttribute("hasta", fechaHasta);
        try {
            List<RecurrenciaEquipoDTO> filas = reporteService.generarReporteRecurrencia(fechaDesde, fechaHasta);
            long totalIncidencias = filas.stream().mapToLong(RecurrenciaEquipoDTO::totalIncidencias).sum();
            long totalAbiertas = filas.stream().mapToLong(RecurrenciaEquipoDTO::incidenciasAbiertas).sum();
            long maxPorEquipo = filas.stream().mapToLong(RecurrenciaEquipoDTO::totalIncidencias).max().orElse(1L);

            model.addAttribute("filas", filas);
            model.addAttribute("totalEquiposAfectados", filas.size());
            model.addAttribute("totalIncidenciasPeriodo", totalIncidencias);
            model.addAttribute("totalAbiertasPeriodo", totalAbiertas);
            model.addAttribute("totalCerradasPeriodo", Math.max(0L, totalIncidencias - totalAbiertas));
            model.addAttribute("maxIncidenciasEquipo", Math.max(1L, maxPorEquipo));
        } catch (IllegalArgumentException ex) {
            model.addAttribute("mensajeError", ex.getMessage());
            model.addAttribute("filas", List.of());
            model.addAttribute("totalEquiposAfectados", 0);
            model.addAttribute("totalIncidenciasPeriodo", 0L);
            model.addAttribute("totalAbiertasPeriodo", 0L);
            model.addAttribute("totalCerradasPeriodo", 0L);
            model.addAttribute("maxIncidenciasEquipo", 1L);
        }
        return "reportes/recurrencia";
    }

    @GetMapping("/salud")
    public String dashboardSalud(@RequestParam(required = false) String mes, Model model) {
        YearMonth mesSeleccionado = saludService.mesActual();
        if (mes != null && !mes.isBlank()) {
            try {
                mesSeleccionado = YearMonth.parse(mes.trim());
            } catch (DateTimeParseException ex) {
                model.addAttribute("mensajeError",
                        "Formato de mes invalido ('" + mes + "'). Se muestra el mes actual (" + mesSeleccionado + ").");
            }
        }

        List<SaludLaboratorioDTO> laboratoriosSalud = saludService.generarPanelSaludMensual(mesSeleccionado);
        List<TendenciaMensualDTO> tendencia = saludService.calcularTendenciaMensual(mesSeleccionado, 6);
        AnomaliaService.ResumenAlertasDTO resumenAlertas = anomaliaService.obtenerResumenAlertas();

        int saludGlobal = laboratoriosSalud.isEmpty() ? 100
                : (int) Math.round(laboratoriosSalud.stream().mapToInt(SaludLaboratorioDTO::puntajePromedio).average().orElse(100.0));
        int saludGlobalAnterior = laboratoriosSalud.isEmpty() ? 100
                : (int) Math.round(laboratoriosSalud.stream().mapToInt(SaludLaboratorioDTO::puntajeMesAnterior).average().orElse(100.0));
        int equiposCriticos = laboratoriosSalud.stream().mapToInt(SaludLaboratorioDTO::equiposCriticos).sum();
        int equiposSaludables = laboratoriosSalud.stream().mapToInt(SaludLaboratorioDTO::equiposSaludables).sum();

        model.addAttribute("mesSeleccionado", mesSeleccionado.toString());
        model.addAttribute("mesAnterior", mesSeleccionado.minusMonths(1).toString());
        model.addAttribute("mesSiguiente", mesSeleccionado.plusMonths(1).toString());
        model.addAttribute("saludGlobal", saludGlobal);
        model.addAttribute("deltaGlobal", saludGlobal - saludGlobalAnterior);
        model.addAttribute("equiposCriticosTotal", equiposCriticos);
        model.addAttribute("equiposSaludablesTotal", equiposSaludables);
        model.addAttribute("laboratoriosSalud", laboratoriosSalud);
        model.addAttribute("tendencia", tendencia);
        model.addAttribute("resumenAlertas", resumenAlertas);
        model.addAttribute("versionFormula", SaludService.VERSION_FORMULA);
        return "reportes/salud";
    }
}
