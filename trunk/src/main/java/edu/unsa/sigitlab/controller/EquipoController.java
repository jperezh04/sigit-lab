package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.model.Equipo;
import edu.unsa.sigitlab.model.EstadoEquipo;
import edu.unsa.sigitlab.service.EquipoService;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.List;

/**
 * RF-02 / RF-09: Consulta y gestion del catalogo de equipos por laboratorio.
 */
@Controller
@RequestMapping("/equipos")
public class EquipoController {

    private final EquipoService equipoService;

    public EquipoController(EquipoService equipoService) {
        this.equipoService = equipoService;
    }

    @GetMapping
    public String listar(Model model) {
        List<Equipo> equipos = equipoService.listarEquipos();
        model.addAttribute("equipos", equipos);
        model.addAttribute("laboratorios", equipoService.listarLaboratorios());
        model.addAttribute("estados", EstadoEquipo.values());
        model.addAttribute("equiposOperativos",
                equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.OPERATIVO).count());
        model.addAttribute("equiposConIncidencia",
                equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.CON_INCIDENCIA).count());
        model.addAttribute("equiposEnMantenimiento",
                equipos.stream().filter(e -> e.getEstadoOperativo() == EstadoEquipo.EN_MANTENIMIENTO).count());
        return "equipos/lista";
    }

    @GetMapping("/nuevo")
    public String formularioNuevo(Model model) {
        model.addAttribute("laboratorios", equipoService.listarLaboratorios());
        model.addAttribute("estados", EstadoEquipo.values());
        return "equipos/nuevo";
    }

    @PostMapping("/nuevo")
    public String registrar(@RequestParam String codigo,
                            @RequestParam String nombre,
                            @RequestParam String tipo,
                            @RequestParam Long laboratorioId,
                            @RequestParam(defaultValue = "OPERATIVO") EstadoEquipo estadoOperativo,
                            RedirectAttributes redirectAttributes) {
        try {
            equipoService.registrarEquipo(codigo, nombre, tipo, laboratorioId, estadoOperativo);
            redirectAttributes.addFlashAttribute("mensajeExito", "Equipo registrado correctamente.");
            return "redirect:/equipos";
        } catch (IllegalArgumentException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
            return "redirect:/equipos/nuevo";
        }
    }

    @PostMapping("/{id}/estado")
    public String cambiarEstado(@PathVariable Long id,
                                @RequestParam EstadoEquipo estadoOperativo,
                                RedirectAttributes redirectAttributes) {
        try {
            equipoService.actualizarEstadoOperativo(id, estadoOperativo);
            redirectAttributes.addFlashAttribute("mensajeExito", "Estado del equipo actualizado.");
        } catch (IllegalArgumentException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/equipos";
    }
}
