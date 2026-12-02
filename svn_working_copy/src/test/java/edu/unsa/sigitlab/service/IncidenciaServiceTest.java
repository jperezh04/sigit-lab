package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.HistorialEstadoRepository;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import edu.unsa.sigitlab.repository.UsuarioRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.access.AccessDeniedException;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class IncidenciaServiceTest {

    @Mock private IncidenciaRepository incidenciaRepository;
    @Mock private EquipoRepository equipoRepository;
    @Mock private UsuarioRepository usuarioRepository;
    @Mock private HistorialEstadoRepository historialRepository;

    private PrioridadService prioridadService;
    private IncidenciaService incidenciaService;

    private Usuario solicitante1;
    private Usuario solicitante2;
    private Usuario tecnico1;
    private Equipo equipo;

    @BeforeEach
    void setUp() {
        prioridadService = new PrioridadService();
        incidenciaService = new IncidenciaService(
                incidenciaRepository, equipoRepository, usuarioRepository, historialRepository, prioridadService);

        solicitante1 = new Usuario("solicitante1", "hash", "Estudiante A", RolUsuario.SOLICITANTE);
        solicitante1.setId(1L);
        solicitante2 = new Usuario("solicitante2", "hash", "Estudiante B", RolUsuario.SOLICITANTE);
        solicitante2.setId(2L);
        tecnico1 = new Usuario("tecnico1", "hash", "Tecnico 1", RolUsuario.TECNICO);
        tecnico1.setId(3L);

        Laboratorio lab = new Laboratorio("LAB-A", "Lab A", "Piso 2");
        equipo = new Equipo("PC-LA-01", "Estacion 01", "PC", EstadoEquipo.OPERATIVO, lab);
        equipo.setId(10L);
    }

    @Test
    @DisplayName("RF-03 / RF-07: Registra incidencia valida con prioridad calculada y estado REGISTRADA")
    void debeRegistrarIncidenciaValida() {
        when(equipoRepository.findById(10L)).thenReturn(Optional.of(equipo));
        when(usuarioRepository.findByUsername("solicitante1")).thenReturn(Optional.of(solicitante1));
        when(incidenciaRepository.save(any(Incidencia.class))).thenAnswer(inv -> {
            Incidencia inc = inv.getArgument(0);
            if (inc.getId() == null) inc.setId(42L);
            return inc;
        });

        Incidencia creada = incidenciaService.registrarIncidencia(
                10L, CategoriaIncidencia.RED, NivelImpacto.MEDIO,
                "El puerto Ethernet de PC-LA-01 no detecta conexion.", "solicitante1");

        assertThat(creada.getEstado()).isEqualTo(EstadoIncidencia.REGISTRADA);
        assertThat(creada.getPrioridad()).isEqualTo(PrioridadIncidencia.ALTA);
        assertThat(creada.getCodigo()).endsWith("-0042");
        assertThat(equipo.getEstadoOperativo()).isEqualTo(EstadoEquipo.CON_INCIDENCIA);
        verify(historialRepository, times(1)).save(any(HistorialEstado.class));
    }

    @Test
    @DisplayName("RF-04: Rechaza descripcion vacia o muy corta sin guardar incidencia")
    void debeRechazarDescripcionInvalida() {
        assertThatThrownBy(() -> incidenciaService.registrarIncidencia(
                10L, CategoriaIncidencia.HARDWARE, NivelImpacto.ALTO, "Falla", "solicitante1"))
                .isInstanceOf(IllegalArgumentException.class);
        verify(incidenciaRepository, never()).save(any());
    }

    @Test
    @DisplayName("RF-05 / RN-01: Solicitante no puede ver detalle de incidencia de otro usuario")
    void debeBloquearAccesoAIncidenciaAjena() {
        Incidencia inc = new Incidencia();
        inc.setId(99L);
        inc.setSolicitante(solicitante1);

        when(usuarioRepository.findByUsername("solicitante2")).thenReturn(Optional.of(solicitante2));
        when(incidenciaRepository.findById(99L)).thenReturn(Optional.of(inc));

        assertThatThrownBy(() -> incidenciaService.obtenerDetalleAutorizado(99L, "solicitante2"))
                .isInstanceOf(AccessDeniedException.class);
    }

    @Test
    @DisplayName("RF-05 / RN-01: Solicitante consulta solo sus propias incidencias; tecnico ve todas")
    void debeFiltrarListadoSegunRol() {
        when(usuarioRepository.findByUsername("solicitante1")).thenReturn(Optional.of(solicitante1));
        when(usuarioRepository.findByUsername("tecnico1")).thenReturn(Optional.of(tecnico1));
        when(incidenciaRepository.findBySolicitanteUsernameOrderByFechaRegistroDesc("solicitante1"))
                .thenReturn(List.of(new Incidencia()));
        when(incidenciaRepository.findAllByOrderByFechaRegistroDesc())
                .thenReturn(List.of(new Incidencia(), new Incidencia()));

        assertThat(incidenciaService.listarParaUsuario("solicitante1")).hasSize(1);
        assertThat(incidenciaService.listarParaUsuario("tecnico1")).hasSize(2);
    }

    @Test
    @DisplayName("RF-06 / RF-08 / RN-03: Ejecuta flujo completo valido hasta CERRADA")
    void debeCompletarCicloDeVidaCompleto() {
        Incidencia inc = new Incidencia();
        inc.setId(15L);
        inc.setCodigo("INC-2026-0015");
        inc.setEquipo(equipo);
        inc.setSolicitante(solicitante1);
        inc.setEstado(EstadoIncidencia.REGISTRADA);

        when(usuarioRepository.findByUsername("tecnico1")).thenReturn(Optional.of(tecnico1));
        when(usuarioRepository.findById(3L)).thenReturn(Optional.of(tecnico1));
        when(incidenciaRepository.findById(15L)).thenReturn(Optional.of(inc));
        when(incidenciaRepository.save(any(Incidencia.class))).thenAnswer(inv -> inv.getArgument(0));

        incidenciaService.asignarTecnico(15L, 3L, "tecnico1");
        assertThat(inc.getEstado()).isEqualTo(EstadoIncidencia.ASIGNADA);

        incidenciaService.iniciarAtencion(15L, "tecnico1");
        assertThat(inc.getEstado()).isEqualTo(EstadoIncidencia.EN_ATENCION);
        assertThat(equipo.getEstadoOperativo()).isEqualTo(EstadoEquipo.EN_MANTENIMIENTO);

        incidenciaService.registrarSolucion(15L, "Se reemplazo cable UTP cat6 y se probo enlace.", "tecnico1");
        assertThat(inc.getEstado()).isEqualTo(EstadoIncidencia.RESUELTA);

        incidenciaService.cerrarIncidencia(15L, "tecnico1");
        assertThat(inc.getEstado()).isEqualTo(EstadoIncidencia.CERRADA);
        assertThat(inc.getFechaCierre()).isNotNull();
        assertThat(equipo.getEstadoOperativo()).isEqualTo(EstadoEquipo.OPERATIVO);
        verify(historialRepository, times(4)).save(any(HistorialEstado.class));
    }

    @Test
    @DisplayName("RNF-04 / RN-03: Rechaza transiciones invalidas sin alterar el estado actual")
    void debeRechazarTransicionesInvalidas() {
        Incidencia inc = new Incidencia();
        inc.setId(20L);
        inc.setEstado(EstadoIncidencia.REGISTRADA);

        when(usuarioRepository.findByUsername("tecnico1")).thenReturn(Optional.of(tecnico1));
        when(incidenciaRepository.findById(20L)).thenReturn(Optional.of(inc));

        assertThatThrownBy(() -> incidenciaService.iniciarAtencion(20L, "tecnico1"))
                .isInstanceOf(IllegalStateException.class);
        assertThatThrownBy(() -> incidenciaService.cerrarIncidencia(20L, "tecnico1"))
                .isInstanceOf(IllegalStateException.class);
        assertThat(inc.getEstado()).isEqualTo(EstadoIncidencia.REGISTRADA);
    }

    @Test
    @DisplayName("RN-04: Impide resolver con solucion vacia o cerrar sin solucion")
    void debeExigirSolucionAntesDeCerrar() {
        Incidencia inc = new Incidencia();
        inc.setId(21L);
        inc.setEstado(EstadoIncidencia.EN_ATENCION);

        when(usuarioRepository.findByUsername("tecnico1")).thenReturn(Optional.of(tecnico1));
        when(incidenciaRepository.findById(21L)).thenReturn(Optional.of(inc));

        assertThatThrownBy(() -> incidenciaService.registrarSolucion(21L, "   ", "tecnico1"))
                .isInstanceOf(IllegalArgumentException.class);

        inc.setEstado(EstadoIncidencia.RESUELTA);
        inc.setSolucion("");
        assertThatThrownBy(() -> incidenciaService.cerrarIncidencia(21L, "tecnico1"))
                .isInstanceOf(IllegalStateException.class);
    }

    @Test
    @DisplayName("RN-02: Bloquea a solicitante al intentar asignar incidencia")
    void debeBloquearSolicitanteEnOperacionDeTecnico() {
        when(usuarioRepository.findByUsername("solicitante1")).thenReturn(Optional.of(solicitante1));

        assertThatThrownBy(() -> incidenciaService.asignarTecnico(15L, 3L, "solicitante1"))
                .isInstanceOf(AccessDeniedException.class);
    }

    @Test
    @DisplayName("SC-04 / RN-03: tomarYAtender ejecuta ASIGNADA y EN_ATENCION auditando ambos pasos")
    void debeTomarYAtenderEnUnaTransaccionRespetandoRN03() {
        Incidencia inc = new Incidencia();
        inc.setId(30L);
        inc.setCodigo("INC-2026-0030");
        inc.setEquipo(equipo);
        inc.setSolicitante(solicitante1);
        inc.setEstado(EstadoIncidencia.REGISTRADA);

        when(usuarioRepository.findByUsername("tecnico1")).thenReturn(Optional.of(tecnico1));
        when(usuarioRepository.findById(3L)).thenReturn(Optional.of(tecnico1));
        when(incidenciaRepository.findById(30L)).thenReturn(Optional.of(inc));
        when(incidenciaRepository.save(any(Incidencia.class))).thenAnswer(inv -> inv.getArgument(0));

        Incidencia atendida = incidenciaService.tomarYAtender(30L, "tecnico1");

        assertThat(atendida.getEstado()).isEqualTo(EstadoIncidencia.EN_ATENCION);
        assertThat(atendida.getTecnicoAsignado()).isEqualTo(tecnico1);
        assertThat(equipo.getEstadoOperativo()).isEqualTo(EstadoEquipo.EN_MANTENIMIENTO);
        verify(historialRepository, times(2)).save(any(HistorialEstado.class));
    }
}
