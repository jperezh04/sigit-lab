package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.service.AnomaliaService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * SC-04: Endpoint JSON protegido por ROLE_TECNICO para polling ligero de alertas operativas y anomalias.
 */
@RestController
@RequestMapping("/api/alertas")
public class AlertaApiController {

    private final AnomaliaService anomaliaService;

    public AlertaApiController(AnomaliaService anomaliaService) {
        this.anomaliaService = anomaliaService;
    }

    @GetMapping("/resumen")
    public AnomaliaService.ResumenAlertasDTO resumen() {
        return anomaliaService.obtenerResumenAlertas();
    }
}
