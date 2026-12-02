package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.CategoriaIncidencia;
import edu.unsa.sigitlab.model.EstadoIncidencia;
import edu.unsa.sigitlab.model.Incidencia;
import edu.unsa.sigitlab.model.PrioridadIncidencia;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

/**
 * SC-04: Motor determinista de deteccion de anomalias operativas (ANO-01..ANO-04) y evaluacion SLA.
 */
@Service
public class AnomaliaService {

    public static final int UMBRAL_REINCIDENCIA_7D = 2;
    public static final int VENTANA_CORRELACION_MINUTOS = 60;
    public static final long HORAS_RECAIDA_POST_CIERRE = 48L;

    private final IncidenciaRepository incidenciaRepository;
    private final SaludService saludService;
    private final Clock clock;

    @Autowired
    public AnomaliaService(IncidenciaRepository incidenciaRepository, SaludService saludService) {
        this(incidenciaRepository, saludService, Clock.systemDefaultZone());
    }

    public AnomaliaService(IncidenciaRepository incidenciaRepository, SaludService saludService, Clock clock) {
        this.incidenciaRepository = incidenciaRepository;
        this.saludService = saludService;
        this.clock = clock;
    }

    public long metaSlaHoras(PrioridadIncidencia prioridad) {
        if (prioridad == PrioridadIncidencia.ALTA) return 4L;
        if (prioridad == PrioridadIncidencia.MEDIA) return 24L;
        return 72L;
    }

    public EstadoSla evaluarSla(Incidencia inc) {
        if (inc == null || inc.getFechaRegistro() == null) {
            return new EstadoSla("EN_PLAZO", 0, 24);
        }
        long metaHoras = metaSlaHoras(inc.getPrioridad());
        LocalDateTime referencia = inc.getEstado() == EstadoIncidencia.CERRADA && inc.getFechaCierre() != null
                ? inc.getFechaCierre()
                : LocalDateTime.now(clock);
        long minutosTranscurridos = Math.max(0L, Duration.between(inc.getFechaRegistro(), referencia).toMinutes());
        int pct = (int) Math.min(999L, Math.round((minutosTranscurridos * 100.0) / (metaHoras * 60.0)));

        if (inc.getEstado() == EstadoIncidencia.CERRADA) {
            return new EstadoSla(pct <= 100 ? "CUMPLIDO" : "FUERA_SLA", pct, metaHoras);
        }
        if (pct >= 100) return new EstadoSla("VENCIDO", pct, metaHoras);
        if (pct >= 75) return new EstadoSla("EN_RIESGO", pct, metaHoras);
        return new EstadoSla("EN_PLAZO", pct, metaHoras);
    }

    @Transactional(readOnly = true)
    public ResumenAlertasDTO obtenerResumenAlertas() {
        LocalDateTime ahora = LocalDateTime.now(clock);
        List<Incidencia> ultimos30Dias = incidenciaRepository.findByFechaRegistroBetweenWithEquipo(
                ahora.minusDays(30), ahora.plusMinutes(1));
        List<Incidencia> activas = incidenciaRepository.findActivasWithEquipo();

        List<AlertaOperativaDTO> alertas = new ArrayList<>();

        // ANO-02: Correlacion espacial por laboratorio (>=2 equipos distintos misma categoria en <=60 min)
        detectarFallaMasivaLaboratorio(ultimos30Dias, ahora, alertas);

        // ANO-03: SLA vencido o en riesgo en incidencias activas
        long sinAsignarAlta = 0;
        for (Incidencia inc : activas) {
            if (inc.getEstado() == EstadoIncidencia.REGISTRADA && inc.getPrioridad() == PrioridadIncidencia.ALTA) {
                sinAsignarAlta++;
            }
            EstadoSla sla = evaluarSla(inc);
            if ("VENCIDO".equals(sla.nivel()) || "EN_RIESGO".equals(sla.nivel())) {
                String sev = "VENCIDO".equals(sla.nivel()) ? "CRITICA" : "ALTA";
                alertas.add(new AlertaOperativaDTO(
                        "ANO-03",
                        sev,
                        ("VENCIDO".equals(sla.nivel()) ? "SLA vencido en " : "SLA en riesgo en ") + inc.getCodigo(),
                        inc.getEquipo().getCodigo() + " (" + inc.getPrioridad() + ", estado " + inc.getEstado()
                                + " — " + sla.porcentajeConsumido() + "% del limite de " + sla.metaHoras() + "h).",
                        "/incidencias/" + inc.getId()
                ));
            }
        }

        // ANO-01: Reincidencia rapida por equipo (>=2 fallas en 7 dias)
        LocalDateTime hace7Dias = ahora.minusDays(7);
        Map<Long, List<Incidencia>> en7DiasPorEquipo = ultimos30Dias.stream()
                .filter(i -> i.getFechaRegistro() != null && !i.getFechaRegistro().isBefore(hace7Dias))
                .collect(Collectors.groupingBy(i -> i.getEquipo().getId()));
        for (List<Incidencia> grupo : en7DiasPorEquipo.values()) {
            if (grupo.size() >= UMBRAL_REINCIDENCIA_7D) {
                Incidencia ref = grupo.get(grupo.size() - 1);
                alertas.add(new AlertaOperativaDTO(
                        "ANO-01",
                        "ALTA",
                        "Reincidencia rapida en " + ref.getEquipo().getCodigo(),
                        grupo.size() + " incidencias en los ultimos 7 dias ("
                                + ref.getEquipo().getLaboratorio().getCodigo() + "). Evaluar mantenimiento preventivo.",
                        "/reportes/salud"
                ));
            }
        }

        // ANO-04: Recaida post-cierre (<48h misma categoria)
        Map<Long, List<Incidencia>> porEquipo30d = ultimos30Dias.stream()
                .collect(Collectors.groupingBy(i -> i.getEquipo().getId()));
        for (List<Incidencia> grupo : porEquipo30d.values()) {
            int recaidas = saludService.contarRecaidas(grupo);
            if (recaidas > 0) {
                Incidencia ref = grupo.get(grupo.size() - 1);
                alertas.add(new AlertaOperativaDTO(
                        "ANO-04",
                        "ALTA",
                        "Recaida post-cierre detectada en " + ref.getEquipo().getCodigo(),
                        recaidas + " reapertura(s) de la misma categoria en menos de 48 horas tras un cierre.",
                        "/incidencias/" + ref.getId()
                ));
            }
        }

        // SALUD-01: Deterioro acelerado de laboratorio (>= 15 pts menos vs mes anterior) o equipos criticos
        List<SaludLaboratorioDTO> saludActual = saludService.generarPanelSaludMensual(saludService.mesActual());
        for (SaludLaboratorioDTO lab : saludActual) {
            if (lab.deterioroAcelerado()) {
                alertas.add(new AlertaOperativaDTO(
                        "SALUD-01",
                        "CRITICA",
                        "Deterioro acelerado en " + lab.codigoLaboratorio(),
                        "Salud bajo a " + lab.puntajePromedio() + "/100 (" + lab.delta() + " pts vs mes anterior).",
                        "/reportes/salud"
                ));
            } else if (lab.equiposCriticos() > 0) {
                alertas.add(new AlertaOperativaDTO(
                        "SALUD-01",
                        "MEDIA",
                        lab.equiposCriticos() + " equipo(s) en estado critico en " + lab.codigoLaboratorio(),
                        "Salud promedio del laboratorio: " + lab.puntajePromedio() + "/100.",
                        "/reportes/salud"
                ));
            }
        }

        alertas.sort(Comparator.comparingInt(a -> severidadOrden(a.severidad())));
        long criticas = alertas.stream().filter(a -> "CRITICA".equals(a.severidad())).count();
        return new ResumenAlertasDTO(alertas.size(), criticas, sinAsignarAlta, alertas);
    }

    private void detectarFallaMasivaLaboratorio(List<Incidencia> incidencias,
                                                LocalDateTime ahora,
                                                List<AlertaOperativaDTO> destino) {
        LocalDateTime limite = ahora.minusMinutes(VENTANA_CORRELACION_MINUTOS);
        List<Incidencia> recientes = incidencias.stream()
                .filter(i -> i.getFechaRegistro() != null && !i.getFechaRegistro().isBefore(limite))
                .filter(i -> i.getCategoria() == CategoriaIncidencia.RED
                        || i.getCategoria() == CategoriaIncidencia.ENERGIA_PERIFERICOS)
                .toList();

        Map<String, Set<String>> equiposPorLabCat = new LinkedHashMap<>();
        for (Incidencia inc : recientes) {
            String clave = inc.getEquipo().getLaboratorio().getCodigo() + "|" + inc.getCategoria().name();
            equiposPorLabCat.computeIfAbsent(clave, k -> new LinkedHashSet<>()).add(inc.getEquipo().getCodigo());
        }

        for (Map.Entry<String, Set<String>> entry : equiposPorLabCat.entrySet()) {
            if (entry.getValue().size() >= 2) {
                String[] partes = entry.getKey().split("\\|");
                destino.add(new AlertaOperativaDTO(
                        "ANO-02",
                        "CRITICA",
                        "Posible falla masiva de " + partes[1] + " en " + partes[0],
                        entry.getValue().size() + " equipos distintos (" + String.join(", ", entry.getValue())
                                + ") reportaron fallas en menos de 60 minutos.",
                        "/incidencias"
                ));
            }
        }
    }

    private int severidadOrden(String sev) {
        if ("CRITICA".equals(sev)) return 0;
        if ("ALTA".equals(sev)) return 1;
        return 2;
    }

    public record EstadoSla(String nivel, int porcentajeConsumido, long metaHoras) {
    }

    public record ResumenAlertasDTO(int totalAlertas, long criticas, long sinAsignarAlta, List<AlertaOperativaDTO> alertas) {
    }
}
