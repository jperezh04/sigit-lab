package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.CategoriaIncidencia;
import edu.unsa.sigitlab.model.NivelImpacto;
import edu.unsa.sigitlab.model.PrioridadIncidencia;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class PrioridadServiceTest {

    private final PrioridadService prioridadService = new PrioridadService();

    @ParameterizedTest(name = "{0} + {1} => {2}")
    @CsvSource({
        "HARDWARE, ALTO, ALTA",
        "HARDWARE, MEDIO, MEDIA",
        "HARDWARE, BAJO, BAJA",
        "SOFTWARE, ALTO, ALTA",
        "SOFTWARE, MEDIO, MEDIA",
        "SOFTWARE, BAJO, BAJA",
        "RED, ALTO, ALTA",
        "RED, MEDIO, ALTA",
        "RED, BAJO, BAJA",
        "ENERGIA_PERIFERICOS, ALTO, ALTA",
        "ENERGIA_PERIFERICOS, MEDIO, MEDIA",
        "ENERGIA_PERIFERICOS, BAJO, BAJA"
    })
    @DisplayName("RF-07 / RN-05: Evalua las 12 combinaciones deterministas de categoria e impacto")
    void debeCalcularMatrizCompletaDePrioridades(CategoriaIncidencia categoria,
                                                NivelImpacto impacto,
                                                PrioridadIncidencia esperada) {
        assertThat(prioridadService.calcularPrioridad(categoria, impacto)).isEqualTo(esperada);
    }

    @Test
    @DisplayName("RF-07: Rechaza categoria o impacto nulos")
    void debeRechazarParametrosNulos() {
        assertThatThrownBy(() -> prioridadService.calcularPrioridad(null, NivelImpacto.ALTO))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> prioridadService.calcularPrioridad(CategoriaIncidencia.RED, null))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
