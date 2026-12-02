package edu.unsa.sigitlab.service;

/**
 * Alerta operativa determinista generada por AnomaliaService o SaludService.
 */
public record AlertaOperativaDTO(
        String codigo,
        String severidad,
        String titulo,
        String detalle,
        String enlace
) {
}
