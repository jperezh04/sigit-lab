package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.model.Equipo;
import edu.unsa.sigitlab.model.EstadoEquipo;
import edu.unsa.sigitlab.model.EstadoIncidencia;
import edu.unsa.sigitlab.model.Incidencia;
import edu.unsa.sigitlab.model.PrioridadIncidencia;
import edu.unsa.sigitlab.service.EquipoService;
import edu.unsa.sigitlab.service.IncidenciaService;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

import java.util.List;

@Controller
public class HomeController {

    private final IncidenciaService incidenciaService;
    private final EquipoService equipoService;

    public HomeController(IncidenciaService incidenciaService, EquipoService equipoService) {
        this.incidenciaService = incidenciaService;
        this.equipoService = equipoService;
    }

    @GetMapping("/login")
    public String login() {
        return "login";
    }

    @GetMapping("/")
    public String dashboard(Authentication authentication, Model model) {
        List<Incidencia> incidencias = incidenciaService.listarParaUsuario(authentication.getName());
        List<Equipo> equipos = equipoService.listarEquipos();

        long registradas = incidencias.stream().filter(i -> i.getEstado() == EstadoIncidencia.REGISTRADA).count();
        long asignadas = incidencias.stream().filter(i -> i.getEstado() == EstadoIncidencia.ASIGNADA).count();
        long enAtencion = incidencias.stream().filter(i -> i.getEstado() == EstadoIncidencia.EN_ATENCION).count();
        long abiertas = registradas + asignadas + enAtencion;
        long resueltas = incidencias.stream().filter(i -> i.getEstado() == EstadoIncidencia.RESUELTA).count();
        long cerradas = incidencias.stream().filter(i -> i.getEstado() == EstadoIncidencia.CERRADA).count();
        long altaPrioridadActiva = incidencias.stream()
                .filter(i -> i.getPrioridad() == PrioridadIncidencia.ALTA && i.getEstado() != EstadoIncidencia.CERRADA)
                .count();

        long equiposOperativos = equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.OPERATIVO).count();
        long equiposConIncidencia = equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.CON_INCIDENCIA).count();
        long equiposEnMantenimiento = equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.EN_MANTENIMIENTO).count();

        model.addAttribute("totalIncidencias", incidencias.size());
        model.addAttribute("incidenciasRegistradas", registradas);
        model.addAttribute("incidenciasAsignadas", asignadas);
        model.addAttribute("incidenciasEnAtencion", enAtencion);
        model.addAttribute("incidenciasAbiertas", abiertas);
        model.addAttribute("incidenciasResueltas", resueltas);
        model.addAttribute("incidenciasCerradas", cerradas);
        model.addAttribute("incidenciasAltaActivas", altaPrioridadActiva);

        model.addAttribute("totalEquipos", equipos.size());
        model.addAttribute("equiposOperativos", equiposOperativos);
        model.addAttribute("equiposConIncidencia", equiposConIncidencia);
        model.addAttribute("equiposEnMantenimiento", equiposEnMantenimiento);
        model.addAttribute("equipos", equipos);
        model.addAttribute("laboratorios", equipoService.listarLaboratorios());
        model.addAttribute("recientes", incidencias.stream().limit(6).toList());
        return "dashboard";
    }
}
