package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import edu.unsa.sigitlab.repository.LaboratorioRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.*;
import java.util.ArrayList;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class SaludServiceTest {

    @Mock private EquipoRepository equipoRepository;
    @Mock private LaboratorioRepository laboratorioRepository;
    @Mock private IncidenciaRepository incidenciaRepository;

    private SaludService saludService;
    private Clock fixedClock;

    @BeforeEach
    void setUp() {
        fixedClock = Clock.fixed(Instant.parse("2026-12-01T15:00:00Z"), ZoneId.of("America/Lima"));
        saludService = new SaludService(equipoRepository, laboratorioRepository, incidenciaRepository, fixedClock);
    }

    @Test
    @DisplayName("SC-04: Equipo sin incidencias en el mes obtiene 100/100 y clasificacion SALUDABLE")
    void debeRetornarCienSinIncidencias() {
        SaludService.CalculoEquipo res = saludService.evaluarEquipo(List.of());
        assertThat(res.puntaje()).isEqualTo(100);
        assertThat(saludService.clasificar(res.puntaje())).isEqualTo("SALUDABLE");
    }

    @Test
    @DisplayName("SC-04: Aplica penalidades deterministas de prioridad, abiertas y recaida <48h")
    void debeCalcularPenalidadesYRecaidasExactas() {
        Incidencia cerrada = crearIncidencia(1L, CategoriaIncidencia.RED, PrioridadIncidencia.ALTA,
                EstadoIncidencia.CERRADA, LocalDateTime.of(2026, 12, 1, 8, 0), LocalDateTime.of(2026, 12, 1, 10, 0));
        Incidencia recaidaAbierta = crearIncidencia(2L, CategoriaIncidencia.RED, PrioridadIncidencia.MEDIA,
                EstadoIncidencia.REGISTRADA, LocalDateTime.of(2026, 12, 2, 9, 0), null);

        SaludService.CalculoEquipo res = saludService.evaluarEquipo(List.of(cerrada, recaidaAbierta));

        // 100 - 20 (ALTA) - 10 (MEDIA) - 10 (1 abierta) - 15 (1 recaida) = 45
        assertThat(res.puntaje()).isEqualTo(45);
        assertThat(res.recaidas()).isEqualTo(1);
        assertThat(res.mttrHoras()).isEqualTo(2.0);
        assertThat(saludService.clasificar(res.puntaje())).isEqualTo("CRITICO");
    }

    @Test
    @DisplayName("SC-04: El puntaje de salud nunca desciende por debajo de 0")
    void debeRespetarPisoCero() {
        List<Incidencia> muchas = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            muchas.add(crearIncidencia((long) i, CategoriaIncidencia.HARDWARE, PrioridadIncidencia.ALTA,
                    EstadoIncidencia.REGISTRADA, LocalDateTime.of(2026, 12, 1, 8 + i, 0), null));
        }
        assertThat(saludService.evaluarEquipo(muchas).puntaje()).isEqualTo(0);
    }

    @Test
    @DisplayName("SC-04: Detecta deterioro acelerado cuando el laboratorio cae >=15 puntos respecto al mes anterior")
    void debeDetectarDeterioroMensualDeLaboratorio() {
        Laboratorio lab = new Laboratorio("LAB-B", "Lab Redes", "Piso 3");
        lab.setId(2L);
        Equipo eq = new Equipo("SW-LB-01", "Switch", "SWITCH", EstadoEquipo.CON_INCIDENCIA, lab);
        eq.setId(20L);

        Incidencia incDic = crearIncidencia(5L, CategoriaIncidencia.RED, PrioridadIncidencia.ALTA,
                EstadoIncidencia.REGISTRADA, LocalDateTime.of(2026, 12, 1, 9, 0), null);
        incDic.setEquipo(eq);

        when(laboratorioRepository.findAll()).thenReturn(List.of(lab));
        when(equipoRepository.findAllByOrderByLaboratorioCodigoAscCodigoAsc()).thenReturn(List.of(eq));
        when(incidenciaRepository.findByFechaRegistroBetweenWithEquipo(any(), any())).thenReturn(List.of(incDic));

        List<SaludLaboratorioDTO> panel = saludService.generarPanelSaludMensual(YearMonth.of(2026, 12));

        assertThat(panel).hasSize(1);
        assertThat(panel.get(0).puntajePromedio()).isEqualTo(70); // 100 - 20 - 10
        assertThat(panel.get(0).puntajeMesAnterior()).isEqualTo(100);
        assertThat(panel.get(0).delta()).isEqualTo(-30);
        assertThat(panel.get(0).deterioroAcelerado()).isTrue();
    }

    @Test
    @DisplayName("SC-04: Genera serie historica de 6 meses ordenada cronologicamente")
    void debeGenerarTendenciaSeisMeses() {
        Laboratorio lab = new Laboratorio("LAB-A", "Lab Dev", "Piso 2");
        lab.setId(1L);
        Equipo eq = new Equipo("PC-LA-01", "PC 01", "PC", EstadoEquipo.OPERATIVO, lab);
        eq.setId(10L);

        when(laboratorioRepository.findAll()).thenReturn(List.of(lab));
        when(equipoRepository.findAllByOrderByLaboratorioCodigoAscCodigoAsc()).thenReturn(List.of(eq));
        when(incidenciaRepository.findByFechaRegistroBetweenWithEquipo(any(), any())).thenReturn(List.of());

        List<TendenciaMensualDTO> serie = saludService.calcularTendenciaMensual(YearMonth.of(2026, 12), 6);

        assertThat(serie).hasSize(6);
        assertThat(serie.get(0).mesIso()).isEqualTo("2026-07");
        assertThat(serie.get(5).mesIso()).isEqualTo("2026-12");
        assertThat(serie.get(5).saludGlobal()).isEqualTo(100);
    }

    private Incidencia crearIncidencia(Long id, CategoriaIncidencia cat, PrioridadIncidencia prio,
                                       EstadoIncidencia est, LocalDateTime reg, LocalDateTime cierre) {
        Incidencia i = new Incidencia();
        i.setId(id);
        i.setCategoria(cat);
        i.setPrioridad(prio);
        i.setEstado(est);
        i.setFechaRegistro(reg);
        i.setFechaCierre(cierre);
        return i;
    }
}
