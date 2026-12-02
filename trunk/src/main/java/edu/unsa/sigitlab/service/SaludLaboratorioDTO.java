package edu.unsa.sigitlab.service;

import java.util.List;

/**
 * Salud operativa agregada por laboratorio academico para un mes dado (SC-04).
 */
public record SaludLaboratorioDTO(
        String codigoLaboratorio,
        String nombreLaboratorio,
        String ubicacion,
        int puntajePromedio,
        int puntajeMesAnterior,
        int delta,
        String clasificacion,
        boolean deterioroAcelerado,
        int equiposSaludables,
        int equiposObservacion,
        int equiposCriticos,
        Double mttrHoras,
        List<SaludEquipoDTO> equipos
) {
}
