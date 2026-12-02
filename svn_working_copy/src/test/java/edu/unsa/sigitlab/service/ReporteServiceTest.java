package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.repository.IncidenciaRepository;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDate;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class ReporteServiceTest {

    @Mock
    private IncidenciaRepository incidenciaRepository;

    @InjectMocks
    private ReporteService reporteService;

    @Test
    @DisplayName("RF-10 / RN-07: Construye filas de recurrencia por equipo sin duplicar tickets")
    void debeGenerarReporteRecurrencia() {
        List<Object[]> filasMock = List.of(
                new Object[]{1L, "SW-LB-01", "Switch Capa 2 Cisco", "LAB-B", 4L, 2L},
                new Object[]{2L, "PC-LA-01", "Estacion Trabajo 01", "LAB-A", 2L, 0L}
        );
        when(incidenciaRepository.contarRecurrenciaPorEquipo(any(), any())).thenReturn(filasMock);

        List<RecurrenciaEquipoDTO> resultado = reporteService.generarReporteRecurrencia(
                LocalDate.of(2026, 11, 1), LocalDate.of(2026, 11, 24));

        assertThat(resultado).hasSize(2);
        assertThat(resultado.get(0).codigoEquipo()).isEqualTo("SW-LB-01");
        assertThat(resultado.get(0).totalIncidencias()).isEqualTo(4L);
        assertThat(resultado.get(0).incidenciasAbiertas()).isEqualTo(2L);
    }

    @Test
    @DisplayName("RF-10: Rechaza rango de fechas invertido")
    void debeRechazarRangoInvertido() {
        assertThatThrownBy(() -> reporteService.generarReporteRecurrencia(
                LocalDate.of(2026, 11, 25), LocalDate.of(2026, 11, 1)))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
