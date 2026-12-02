package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.Equipo;
import edu.unsa.sigitlab.model.EstadoEquipo;
import edu.unsa.sigitlab.model.Laboratorio;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.LaboratorioRepository;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class EquipoServiceTest {

    @Mock
    private EquipoRepository equipoRepository;

    @Mock
    private LaboratorioRepository laboratorioRepository;

    @InjectMocks
    private EquipoService equipoService;

    @Test
    @DisplayName("RF-09 / RN-06: Registra equipo nuevo con codigo normalizado en mayusculas")
    void debeRegistrarEquipoConCodigoUnico() {
        Laboratorio lab = new Laboratorio("LAB-A", "Lab Desarrollo", "Piso 2");
        lab.setId(1L);
        when(equipoRepository.existsByCodigoIgnoreCase("PC-LA-99")).thenReturn(false);
        when(laboratorioRepository.findById(1L)).thenReturn(Optional.of(lab));
        when(equipoRepository.save(any(Equipo.class))).thenAnswer(inv -> inv.getArgument(0));

        Equipo creado = equipoService.registrarEquipo("pc-la-99", "Estacion 99", "PC", 1L, null);

        assertThat(creado.getCodigo()).isEqualTo("PC-LA-99");
        assertThat(creado.getEstadoOperativo()).isEqualTo(EstadoEquipo.OPERATIVO);
        verify(equipoRepository).save(any(Equipo.class));
    }

    @Test
    @DisplayName("RN-06: Rechaza registro de equipo con codigo duplicado")
    void debeRechazarCodigoDuplicado() {
        when(equipoRepository.existsByCodigoIgnoreCase("PC-LA-01")).thenReturn(true);

        assertThatThrownBy(() -> equipoService.registrarEquipo("PC-LA-01", "Duplicado", "PC", 1L, EstadoEquipo.OPERATIVO))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("PC-LA-01");
    }

    @Test
    @DisplayName("RF-09: Actualiza estado operativo de equipo existente")
    void debeActualizarEstadoOperativo() {
        Laboratorio lab = new Laboratorio("LAB-A", "Lab Desarrollo", "Piso 2");
        Equipo eq = new Equipo("PC-LA-01", "Estacion 01", "PC", EstadoEquipo.OPERATIVO, lab);
        eq.setId(10L);
        when(equipoRepository.findById(10L)).thenReturn(Optional.of(eq));
        when(equipoRepository.save(any(Equipo.class))).thenAnswer(inv -> inv.getArgument(0));

        Equipo actualizado = equipoService.actualizarEstadoOperativo(10L, EstadoEquipo.EN_MANTENIMIENTO);

        assertThat(actualizado.getEstadoOperativo()).isEqualTo(EstadoEquipo.EN_MANTENIMIENTO);
    }
}
