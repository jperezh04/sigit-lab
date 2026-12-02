package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.UsuarioRepository;
import edu.unsa.sigitlab.service.AnomaliaService;
import edu.unsa.sigitlab.service.EquipoService;
import edu.unsa.sigitlab.service.IncidenciaService;
import edu.unsa.sigitlab.service.PrioridadService;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

import java.util.List;

/**
 * RF-03, RF-04, RF-05, RF-06, RF-07, RF-08: Flujo web de gestion de incidencias.
 */
@Controller
@RequestMapping("/incidencias")
public class IncidenciaController {

    private final IncidenciaService incidenciaService;
    private final EquipoService equipoService;
    private final PrioridadService prioridadService;
    private final UsuarioRepository usuarioRepository;
    private final AnomaliaService anomaliaService;

    public IncidenciaController(IncidenciaService incidenciaService,
                                EquipoService equipoService,
                                PrioridadService prioridadService,
                                UsuarioRepository usuarioRepository,
                                AnomaliaService anomaliaService) {
        this.incidenciaService = incidenciaService;
        this.equipoService = equipoService;
        this.prioridadService = prioridadService;
        this.usuarioRepository = usuarioRepository;
        this.anomaliaService = anomaliaService;
    }

    @GetMapping
    public String listar(Authentication authentication, Model model) {
        List<Incidencia> incidencias = incidenciaService.listarParaUsuario(authentication.getName());
        model.addAttribute("incidencias", incidencias);
        model.addAttribute("estados", EstadoIncidencia.values());
        model.addAttribute("prioridades", PrioridadIncidencia.values());
        model.addAttribute("categorias", CategoriaIncidencia.values());
        model.addAttribute("totalAbiertas", incidencias.stream()
                .filter(i -> i.getEstado() != EstadoIncidencia.CERRADA && i.getEstado() != EstadoIncidencia.RESUELTA)
                .count());
        model.addAttribute("totalAlta", incidencias.stream()
                .filter(i -> i.getPrioridad() == PrioridadIncidencia.ALTA && i.getEstado() != EstadoIncidencia.CERRADA)
                .count());
        return "incidencias/lista";
    }

    @GetMapping("/nueva")
    public String formularioNueva(@RequestParam(required = false) Long equipoId, Model model) {
        model.addAttribute("equipos", equipoService.listarEquipos());
        model.addAttribute("equipoPreseleccionado", equipoId);
        model.addAttribute("categorias", CategoriaIncidencia.values());
        model.addAttribute("impactos", NivelImpacto.values());
        model.addAttribute("tablaPrioridad", prioridadService.obtenerTablaDecision());
        model.addAttribute("versionReglas", PrioridadService.VERSION_REGLAS);
        return "incidencias/nueva";
    }

    @PostMapping("/nueva")
    public String registrar(@RequestParam(required = false) Long equipoId,
                            @RequestParam(required = false) CategoriaIncidencia categoria,
                            @RequestParam(required = false) NivelImpacto impacto,
                            @RequestParam(required = false) String descripcion,
                            Authentication authentication,
                            RedirectAttributes redirectAttributes) {
        try {
            Incidencia creada = incidenciaService.registrarIncidencia(
                    equipoId, categoria, impacto, descripcion, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito",
                    "Incidencia " + creada.getCodigo() + " registrada con prioridad " + creada.getPrioridad() + ".");
            return "redirect:/incidencias/" + creada.getId();
        } catch (IllegalArgumentException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
            return "redirect:/incidencias/nueva";
        }
    }

    @GetMapping("/{id}")
    public String detalle(@PathVariable Long id, Authentication authentication, Model model) {
        Incidencia incidencia = incidenciaService.obtenerDetalleAutorizado(id, authentication.getName());
        model.addAttribute("incidencia", incidencia);
        model.addAttribute("historial", incidenciaService.obtenerHistorial(id));
        model.addAttribute("tecnicos", usuarioRepository.findByRolAndActivoTrue(RolUsuario.TECNICO));
        model.addAttribute("estadosCiclo", EstadoIncidencia.values());
        model.addAttribute("estadoSla", anomaliaService.evaluarSla(incidencia));
        model.addAttribute("solucionesPrevias", incidenciaService.obtenerSolucionesPrevias(incidencia));
        return "incidencias/detalle";
    }

    @PostMapping("/{id}/tomar-atender")
    public String tomarYAtender(@PathVariable Long id,
                                Authentication authentication,
                                RedirectAttributes redirectAttributes) {
        try {
            incidenciaService.tomarYAtender(id, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito",
                    "Incidencia asignada y pasada a EN_ATENCION en un paso (ambas transiciones auditadas en RN-03).");
        } catch (RuntimeException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/incidencias/" + id;
    }

    @PostMapping("/{id}/asignar")
    public String asignar(@PathVariable Long id,
                          @RequestParam(required = false) Long tecnicoId,
                          Authentication authentication,
                          RedirectAttributes redirectAttributes) {
        try {
            incidenciaService.asignarTecnico(id, tecnicoId, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito", "Incidencia asignada correctamente.");
        } catch (RuntimeException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/incidencias/" + id;
    }

    @PostMapping("/{id}/atender")
    public String atender(@PathVariable Long id,
                          Authentication authentication,
                          RedirectAttributes redirectAttributes) {
        try {
            incidenciaService.iniciarAtencion(id, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito", "Atencion iniciada.");
        } catch (RuntimeException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/incidencias/" + id;
    }

    @PostMapping("/{id}/resolver")
    public String resolver(@PathVariable Long id,
                           @RequestParam(required = false) String solucion,
                           Authentication authentication,
                           RedirectAttributes redirectAttributes) {
        try {
            incidenciaService.registrarSolucion(id, solucion, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito", "Solucion registrada. Incidencia RESUELTA.");
        } catch (RuntimeException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/incidencias/" + id;
    }

    @PostMapping("/{id}/cerrar")
    public String cerrar(@PathVariable Long id,
                         Authentication authentication,
                         RedirectAttributes redirectAttributes) {
        try {
            incidenciaService.cerrarIncidencia(id, authentication.getName());
            redirectAttributes.addFlashAttribute("mensajeExito", "Incidencia CERRADA satisfactoriamente.");
        } catch (RuntimeException ex) {
            redirectAttributes.addFlashAttribute("mensajeError", ex.getMessage());
        }
        return "redirect:/incidencias/" + id;
    }
}
