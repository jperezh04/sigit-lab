package edu.unsa.sigitlab.service;

import java.util.Map;

/**
 * Punto mensual para la serie historica de salud operativa (ultimos N meses).
 */
public record TendenciaMensualDTO(
        String mesIso,
        String mesEtiqueta,
        int saludGlobal,
        Map<String, Integer> saludPorLaboratorio,
        int totalIncidencias
) {
}
