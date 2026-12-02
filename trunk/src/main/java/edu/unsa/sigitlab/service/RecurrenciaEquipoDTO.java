package edu.unsa.sigitlab.service;

/**
 * Fila del reporte de recurrencia de incidencias por equipo (RF-10, RN-07).
 */
public record RecurrenciaEquipoDTO(
        Long equipoId,
        String codigoEquipo,
        String nombreEquipo,
        String codigoLaboratorio,
        long totalIncidencias,
        long incidenciasAbiertas
) {
}
