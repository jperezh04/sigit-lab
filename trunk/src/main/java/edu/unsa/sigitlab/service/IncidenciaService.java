package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.HistorialEstadoRepository;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import edu.unsa.sigitlab.repository.UsuarioRepository;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.Year;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * RF-03, RF-04, RF-05, RF-06, RF-08 y RN-01..RN-04:
 * Logica central de ciclo de vida de incidencias y maquina de estados estricta.
 */
@Service
public class IncidenciaService {

    private static final Map<EstadoIncidencia, EstadoIncidencia> SIGUIENTE_ESTADO_VALIDO;

    static {
        Map<EstadoIncidencia, EstadoIncidencia> transiciones = new EnumMap<>(EstadoIncidencia.class);
        transiciones.put(EstadoIncidencia.REGISTRADA, EstadoIncidencia.ASIGNADA);
        transiciones.put(EstadoIncidencia.ASIGNADA, EstadoIncidencia.EN_ATENCION);
        transiciones.put(EstadoIncidencia.EN_ATENCION, EstadoIncidencia.RESUELTA);
        transiciones.put(EstadoIncidencia.RESUELTA, EstadoIncidencia.CERRADA);
        SIGUIENTE_ESTADO_VALIDO = transiciones;
    }

    private final IncidenciaRepository incidenciaRepository;
    private final EquipoRepository equipoRepository;
    private final UsuarioRepository usuarioRepository;
    private final HistorialEstadoRepository historialRepository;
    private final PrioridadService prioridadService;

    public IncidenciaService(IncidenciaRepository incidenciaRepository,
                             EquipoRepository equipoRepository,
                             UsuarioRepository usuarioRepository,
                             HistorialEstadoRepository historialRepository,
                             PrioridadService prioridadService) {
        this.incidenciaRepository = incidenciaRepository;
        this.equipoRepository = equipoRepository;
        this.usuarioRepository = usuarioRepository;
        this.historialRepository = historialRepository;
        this.prioridadService = prioridadService;
    }

    @Transactional
    public Incidencia registrarIncidencia(Long equipoId,
                                          CategoriaIncidencia categoria,
                                          NivelImpacto impacto,
                                          String descripcion,
                                          String usernameSolicitante) {
        if (equipoId == null) {
            throw new IllegalArgumentException("Debe seleccionar un equipo valido.");
        }
        if (categoria == null || impacto == null) {
            throw new IllegalArgumentException("Categoria e impacto son obligatorios.");
        }
        if (descripcion == null || descripcion.trim().length() < 10) {
            throw new IllegalArgumentException("La descripcion debe tener al menos 10 caracteres.");
        }

        Equipo equipo = equipoRepository.findById(equipoId)
                .orElseThrow(() -> new IllegalArgumentException("El equipo seleccionado no existe."));
        Usuario solicitante = usuarioRepository.findByUsername(usernameSolicitante)
                .orElseThrow(() -> new IllegalArgumentException("Solicitante no encontrado."));

        PrioridadIncidencia prioridad = prioridadService.calcularPrioridad(categoria, impacto);
        LocalDateTime ahora = LocalDateTime.now();

        Incidencia incidencia = new Incidencia();
        incidencia.setCodigo("INC-TMP-" + System.nanoTime());
        incidencia.setEquipo(equipo);
        incidencia.setSolicitante(solicitante);
        incidencia.setCategoria(categoria);
        incidencia.setImpacto(impacto);
        incidencia.setPrioridad(prioridad);
        incidencia.setEstado(EstadoIncidencia.REGISTRADA);
        incidencia.setDescripcion(descripcion.trim());
        incidencia.setFechaRegistro(ahora);

        Incidencia guardada = incidenciaRepository.save(incidencia);
        guardada.setCodigo(String.format("INC-%d-%04d", Year.now().getValue(), guardada.getId()));
        guardada = incidenciaRepository.save(guardada);

        equipo.setEstadoOperativo(EstadoEquipo.CON_INCIDENCIA);
        equipoRepository.save(equipo);

        registrarHistorial(guardada, null, EstadoIncidencia.REGISTRADA, solicitante,
                "Registro inicial de incidencia con prioridad " + prioridad, ahora);

        return guardada;
    }

    @Transactional(readOnly = true)
    public List<Incidencia> listarParaUsuario(String username) {
        Usuario usuario = usuarioRepository.findByUsername(username)
                .orElseThrow(() -> new IllegalArgumentException("Usuario no encontrado."));
        if (usuario.getRol() == RolUsuario.TECNICO) {
            return incidenciaRepository.findAllByOrderByFechaRegistroDesc();
        }
        return incidenciaRepository.findBySolicitanteUsernameOrderByFechaRegistroDesc(username);
    }

    @Transactional(readOnly = true)
    public Incidencia obtenerDetalleAutorizado(Long incidenciaId, String username) {
        Usuario usuario = usuarioRepository.findByUsername(username)
                .orElseThrow(() -> new IllegalArgumentException("Usuario no encontrado."));
        Incidencia incidencia = incidenciaRepository.findById(incidenciaId)
                .orElseThrow(() -> new IllegalArgumentException("Incidencia no encontrada."));

        if (usuario.getRol() == RolUsuario.SOLICITANTE &&
                !incidencia.getSolicitante().getUsername().equals(username)) {
            throw new AccessDeniedException("RN-01: Un solicitante solo puede consultar sus propias incidencias.");
        }
        return incidencia;
    }

    @Transactional(readOnly = true)
    public List<HistorialEstado> obtenerHistorial(Long incidenciaId) {
        return historialRepository.findByIncidenciaIdOrderByFechaCambioAsc(incidenciaId);
    }

    @Transactional
    public Incidencia asignarTecnico(Long incidenciaId, Long tecnicoId, String usernameActor) {
        Usuario actor = exigirTecnico(usernameActor);
        Incidencia incidencia = obtenerIncidenciaExistente(incidenciaId);
        validarTransicion(incidencia.getEstado(), EstadoIncidencia.ASIGNADA);

        Usuario tecnico = tecnicoId != null
                ? usuarioRepository.findById(tecnicoId)
                    .orElseThrow(() -> new IllegalArgumentException("Tecnico seleccionado no existe."))
                : actor;

        if (tecnico.getRol() != RolUsuario.TECNICO) {
            throw new IllegalArgumentException("Solo se puede asignar a un usuario con rol TECNICO.");
        }

        EstadoIncidencia anterior = incidencia.getEstado();
        incidencia.setTecnicoAsignado(tecnico);
        incidencia.setEstado(EstadoIncidencia.ASIGNADA);
        Incidencia guardada = incidenciaRepository.save(incidencia);

        registrarHistorial(guardada, anterior, EstadoIncidencia.ASIGNADA, actor,
                "Asignada al tecnico " + tecnico.getNombreCompleto(), LocalDateTime.now());
        return guardada;
    }

    @Transactional
    public Incidencia iniciarAtencion(Long incidenciaId, String usernameActor) {
        Usuario actor = exigirTecnico(usernameActor);
        Incidencia incidencia = obtenerIncidenciaExistente(incidenciaId);
        validarTransicion(incidencia.getEstado(), EstadoIncidencia.EN_ATENCION);

        EstadoIncidencia anterior = incidencia.getEstado();
        incidencia.setEstado(EstadoIncidencia.EN_ATENCION);
        Incidencia guardada = incidenciaRepository.save(incidencia);

        Equipo equipo = guardada.getEquipo();
        equipo.setEstadoOperativo(EstadoEquipo.EN_MANTENIMIENTO);
        equipoRepository.save(equipo);

        registrarHistorial(guardada, anterior, EstadoIncidencia.EN_ATENCION, actor,
                "Atencion tecnica iniciada", LocalDateTime.now());
        return guardada;
    }

    /**
     * SC-04: Acelerador de atencion en un clic. Ejecuta REGISTRADA -> ASIGNADA -> EN_ATENCION
     * en una sola transaccion atomica, auditando ambas transiciones consecutivas (RN-03).
     */
    @Transactional
    public Incidencia tomarYAtender(Long incidenciaId, String usernameActor) {
        Usuario actor = exigirTecnico(usernameActor);
        asignarTecnico(incidenciaId, actor.getId(), usernameActor);
        return iniciarAtencion(incidenciaId, usernameActor);
    }

    /**
     * SC-04: Recupera hasta 3 soluciones cerradas previas del mismo equipo (o misma categoria como respaldo)
     * para acelerar el diagnostico tecnico usando exclusivamente el historico H2.
     */
    @Transactional(readOnly = true)
    public List<Incidencia> obtenerSolucionesPrevias(Incidencia actual) {
        if (actual == null) {
            return List.of();
        }
        List<Incidencia> porEquipo = incidenciaRepository
                .findTop3ByEquipoIdAndEstadoOrderByFechaCierreDesc(actual.getEquipo().getId(), EstadoIncidencia.CERRADA)
                .stream()
                .filter(i -> !i.getId().equals(actual.getId()) && i.getSolucion() != null && !i.getSolucion().isBlank())
                .toList();
        if (!porEquipo.isEmpty()) {
            return porEquipo;
        }
        return incidenciaRepository
                .findTop3ByCategoriaAndEstadoOrderByFechaCierreDesc(actual.getCategoria(), EstadoIncidencia.CERRADA)
                .stream()
                .filter(i -> !i.getId().equals(actual.getId()) && i.getSolucion() != null && !i.getSolucion().isBlank())
                .toList();
    }

    @Transactional
    public Incidencia registrarSolucion(Long incidenciaId, String solucion, String usernameActor) {
        Usuario actor = exigirTecnico(usernameActor);
        if (solucion == null || solucion.trim().length() < 10) {
            throw new IllegalArgumentException("RN-04: Debe registrar una solucion valida (minimo 10 caracteres).");
        }
        Incidencia incidencia = obtenerIncidenciaExistente(incidenciaId);
        validarTransicion(incidencia.getEstado(), EstadoIncidencia.RESUELTA);

        EstadoIncidencia anterior = incidencia.getEstado();
        incidencia.setSolucion(solucion.trim());
        incidencia.setEstado(EstadoIncidencia.RESUELTA);
        Incidencia guardada = incidenciaRepository.save(incidencia);

        registrarHistorial(guardada, anterior, EstadoIncidencia.RESUELTA, actor,
                "Solucion tecnica registrada", LocalDateTime.now());
        return guardada;
    }

    @Transactional
    public Incidencia cerrarIncidencia(Long incidenciaId, String usernameActor) {
        Usuario actor = exigirTecnico(usernameActor);
        Incidencia incidencia = obtenerIncidenciaExistente(incidenciaId);
        validarTransicion(incidencia.getEstado(), EstadoIncidencia.CERRADA);

        if (incidencia.getSolucion() == null || incidencia.getSolucion().trim().isEmpty()) {
            throw new IllegalStateException("RN-04: No se puede cerrar una incidencia sin solucion registrada.");
        }

        EstadoIncidencia anterior = incidencia.getEstado();
        LocalDateTime ahora = LocalDateTime.now();
        incidencia.setEstado(EstadoIncidencia.CERRADA);
        incidencia.setFechaCierre(ahora);
        Incidencia guardada = incidenciaRepository.save(incidencia);

        Equipo equipo = guardada.getEquipo();
        equipo.setEstadoOperativo(EstadoEquipo.OPERATIVO);
        equipoRepository.save(equipo);

        registrarHistorial(guardada, anterior, EstadoIncidencia.CERRADA, actor,
                "Incidencia verificada y cerrada", ahora);
        return guardada;
    }

    /**
     * RN-03 / RNF-04: Valida estrictamente la maquina de estados sin permitir saltos ni retrocesos.
     */
    public void validarTransicion(EstadoIncidencia actual, EstadoIncidencia destino) {
        EstadoIncidencia esperado = SIGUIENTE_ESTADO_VALIDO.get(actual);
        if (esperado == null || esperado != destino) {
            throw new IllegalStateException(
                    "RN-03: Transicion de estado invalida de " + actual + " a " + destino);
        }
    }

    private Usuario exigirTecnico(String usernameActor) {
        Usuario actor = usuarioRepository.findByUsername(usernameActor)
                .orElseThrow(() -> new IllegalArgumentException("Usuario no encontrado."));
        if (actor.getRol() != RolUsuario.TECNICO) {
            throw new AccessDeniedException("RN-02: Solo el TECNICO ENCARGADO puede ejecutar esta operacion.");
        }
        return actor;
    }

    private Incidencia obtenerIncidenciaExistente(Long incidenciaId) {
        return incidenciaRepository.findById(incidenciaId)
                .orElseThrow(() -> new IllegalArgumentException("Incidencia no encontrada."));
    }

    private void registrarHistorial(Incidencia incidencia, EstadoIncidencia anterior,
                                    EstadoIncidencia nuevo, Usuario responsable,
                                    String observacion, LocalDateTime fecha) {
        historialRepository.save(new HistorialEstado(incidencia, anterior, nuevo, responsable, observacion, fecha));
    }
}
