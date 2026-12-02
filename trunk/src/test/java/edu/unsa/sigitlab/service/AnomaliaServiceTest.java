package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.*;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class AnomaliaServiceTest {

    @Mock private IncidenciaRepository incidenciaRepository;
    @Mock private SaludService saludService;

    private AnomaliaService anomaliaService;
    private LocalDateTime ahoraFijo;

    @BeforeEach
    void setUp() {
        ZoneId zone = ZoneId.of("America/Lima");
        ahoraFijo = LocalDateTime.of(2026, 12, 1, 12, 0);
        Clock fixedClock = Clock.fixed(ahoraFijo.atZone(zone).toInstant(), zone);
        anomaliaService = new AnomaliaService(incidenciaRepository, saludService, fixedClock);
    }

    @Test
    @DisplayName("ANO-03: Evalua SLA determinista en niveles EN_PLAZO, EN_RIESGO y VENCIDO")
    void debeEvaluarSlaPorPrioridad() {
        Incidencia altaEnRiesgo = new Incidencia();
        altaEnRiesgo.setPrioridad(PrioridadIncidencia.ALTA); // meta 4h -> 75% = 3h
        altaEnRiesgo.setEstado(EstadoIncidencia.REGISTRADA);
        altaEnRiesgo.setFechaRegistro(ahoraFijo.minusHours(3).minusMinutes(10));

        Incidencia altaVencida = new Incidencia();
        altaVencida.setPrioridad(PrioridadIncidencia.ALTA);
        altaVencida.setEstado(EstadoIncidencia.EN_ATENCION);
        altaVencida.setFechaRegistro(ahoraFijo.minusHours(5));

        assertThat(anomaliaService.evaluarSla(altaEnRiesgo).nivel()).isEqualTo("EN_RIESGO");
        assertThat(anomaliaService.evaluarSla(altaVencida).nivel()).isEqualTo("VENCIDO");
    }

    @Test
    @DisplayName("ANO-01 y ANO-02: Detecta falla masiva en laboratorio (>=2 equipos distintos <60min) y reincidencia rapida")
    void debeDetectarAnomaliasDeLaboratorioYReincidencia() {
        Laboratorio labB = new Laboratorio("LAB-B", "Lab Redes", "Piso 3");
        Equipo sw1 = new Equipo("SW-LB-01", "Switch 1", "SWITCH", EstadoEquipo.CON_INCIDENCIA, labB);
        sw1.setId(1L);
        Equipo pc1 = new Equipo("PC-LB-01", "PC Redes 1", "PC", EstadoEquipo.CON_INCIDENCIA, labB);
        pc1.setId(2L);

        Incidencia i1 = new Incidencia();
        i1.setId(10L); i1.setCodigo("INC-10"); i1.setEquipo(sw1);
        i1.setCategoria(CategoriaIncidencia.RED); i1.setPrioridad(PrioridadIncidencia.ALTA);
        i1.setEstado(EstadoIncidencia.REGISTRADA); i1.setFechaRegistro(ahoraFijo.minusMinutes(25));

        Incidencia i2 = new Incidencia();
        i2.setId(11L); i2.setCodigo("INC-11"); i2.setEquipo(pc1);
        i2.setCategoria(CategoriaIncidencia.RED); i2.setPrioridad(PrioridadIncidencia.ALTA);
        i2.setEstado(EstadoIncidencia.REGISTRADA); i2.setFechaRegistro(ahoraFijo.minusMinutes(10));

        Incidencia i3 = new Incidencia();
        i3.setId(12L); i3.setCodigo("INC-12"); i3.setEquipo(sw1);
        i3.setCategoria(CategoriaIncidencia.RED); i3.setPrioridad(PrioridadIncidencia.ALTA);
        i3.setEstado(EstadoIncidencia.CERRADA); i3.setFechaRegistro(ahoraFijo.minusDays(2));
        i3.setFechaCierre(ahoraFijo.minusDays(2).plusHours(1));

        when(incidenciaRepository.findByFechaRegistroBetweenWithEquipo(any(), any())).thenReturn(List.of(i3, i1, i2));
        when(incidenciaRepository.findActivasWithEquipo()).thenReturn(List.of(i1, i2));
        when(saludService.contarRecaidas(any())).thenReturn(0);
        when(saludService.mesActual()).thenReturn(YearMonth.of(2026, 12));
        when(saludService.generarPanelSaludMensual(any())).thenReturn(List.of());

        AnomaliaService.ResumenAlertasDTO resumen = anomaliaService.obtenerResumenAlertas();

        assertThat(resumen.alertas().stream().map(AlertaOperativaDTO::codigo))
                .contains("ANO-02", "ANO-01");
        assertThat(resumen.sinAsignarAlta()).isEqualTo(2);
    }
}
