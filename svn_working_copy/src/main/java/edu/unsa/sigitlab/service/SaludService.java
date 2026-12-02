package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import edu.unsa.sigitlab.repository.LaboratorioRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.*;
import java.time.format.TextStyle;
import java.util.*;
import java.util.stream.Collectors;

/**
 * SC-04 / RF-10: Motor determinista de calculo de Salud Operativa (0-100) por equipo y laboratorio,
 * evolucion mensual (delta vs mes anterior) y serie historica sin dependencias externas.
 */
@Service
public class SaludService {

    public static final String VERSION_FORMULA = "v1.0";
    public static final int PENALIDAD_ALTA = 20;
    public static final int PENALIDAD_MEDIA = 10;
    public static final int PENALIDAD_BAJA = 5;
    public static final int PENALIDAD_ABIERTA = 10;
    public static final int PENALIDAD_RECAIDA = 15;
    public static final int UMBRAL_DETERIORO_LAB = -15;
    public static final long HORAS_RECAIDA = 48L;

    private final EquipoRepository equipoRepository;
    private final LaboratorioRepository laboratorioRepository;
    private final IncidenciaRepository incidenciaRepository;
    private final Clock clock;

    @Autowired
    public SaludService(EquipoRepository equipoRepository,
                        LaboratorioRepository laboratorioRepository,
                        IncidenciaRepository incidenciaRepository) {
        this(equipoRepository, laboratorioRepository, incidenciaRepository, Clock.systemDefaultZone());
    }

    public SaludService(EquipoRepository equipoRepository,
                        LaboratorioRepository laboratorioRepository,
                        IncidenciaRepository incidenciaRepository,
                        Clock clock) {
        this.equipoRepository = equipoRepository;
        this.laboratorioRepository = laboratorioRepository;
        this.incidenciaRepository = incidenciaRepository;
        this.clock = clock;
    }

    public YearMonth mesActual() {
        return YearMonth.now(clock);
    }

    @Transactional(readOnly = true)
    public List<SaludLaboratorioDTO> generarPanelSaludMensual(YearMonth mes) {
        YearMonth mesObjetivo = mes != null ? mes : mesActual();
        YearMonth mesAnterior = mesObjetivo.minusMonths(1);

        LocalDateTime inicioConsulta = mesAnterior.atDay(1).atStartOfDay();
        LocalDateTime finConsulta = mesObjetivo.atEndOfMonth().atTime(LocalTime.MAX);

        List<Laboratorio> laboratorios = laboratorioRepository.findAll();
        List<Equipo> equipos = equipoRepository.findAllByOrderByLaboratorioCodigoAscCodigoAsc();
        List<Incidencia> incidenciasRango = incidenciaRepository.findByFechaRegistroBetweenWithEquipo(
                inicioConsulta, finConsulta);

        Map<Long, List<Incidencia>> incMesActualPorEquipo = agruparPorEquipoEnMes(incidenciasRango, mesObjetivo);
        Map<Long, List<Incidencia>> incMesAnteriorPorEquipo = agruparPorEquipoEnMes(incidenciasRango, mesAnterior);

        Map<Long, List<Equipo>> equiposPorLab = equipos.stream()
                .collect(Collectors.groupingBy(e -> e.getLaboratorio().getId(), LinkedHashMap::new, Collectors.toList()));

        List<SaludLaboratorioDTO> resultado = new ArrayList<>();
        for (Laboratorio lab : laboratorios) {
            List<Equipo> eqLab = equiposPorLab.getOrDefault(lab.getId(), List.of());
            List<SaludEquipoDTO> saludEquipos = new ArrayList<>();

            int saludables = 0;
            int observacion = 0;
            int criticos = 0;
            int sumaActual = 0;
            int sumaAnterior = 0;
            List<Double> mttrsLab = new ArrayList<>();

            for (Equipo eq : eqLab) {
                List<Incidencia> delMes = incMesActualPorEquipo.getOrDefault(eq.getId(), List.of());
                List<Incidencia> delAnterior = incMesAnteriorPorEquipo.getOrDefault(eq.getId(), List.of());

                CalculoEquipo evalActual = evaluarEquipo(delMes);
                CalculoEquipo evalAnterior = evaluarEquipo(delAnterior);
                int delta = evalActual.puntaje() - evalAnterior.puntaje();
                String clasif = clasificar(evalActual.puntaje());

                if ("SALUDABLE".equals(clasif)) saludables++;
                else if ("OBSERVACION".equals(clasif)) observacion++;
                else criticos++;

                sumaActual += evalActual.puntaje();
                sumaAnterior += evalAnterior.puntaje();
                if (evalActual.mttrHoras() != null) {
                    mttrsLab.add(evalActual.mttrHoras());
                }

                saludEquipos.add(new SaludEquipoDTO(
                        eq.getId(),
                        eq.getCodigo(),
                        eq.getNombre(),
                        lab.getCodigo(),
                        evalActual.puntaje(),
                        evalAnterior.puntaje(),
                        delta,
                        clasif,
                        delMes.size(),
                        evalActual.abiertas(),
                        evalActual.recaidas(),
                        evalActual.mttrHoras(),
                        evalActual.desglose()
                ));
            }

            int promActual = eqLab.isEmpty() ? 100 : Math.round((float) sumaActual / eqLab.size());
            int promAnterior = eqLab.isEmpty() ? 100 : Math.round((float) sumaAnterior / eqLab.size());
            int deltaLab = promActual - promAnterior;
            Double mttrLab = mttrsLab.isEmpty() ? null
                    : redondear1Decimal(mttrsLab.stream().mapToDouble(Double::doubleValue).average().orElse(0.0));

            saludEquipos.sort(Comparator.comparingInt(SaludEquipoDTO::puntaje)
                    .thenComparing(SaludEquipoDTO::codigoEquipo));

            resultado.add(new SaludLaboratorioDTO(
                    lab.getCodigo(),
                    lab.getNombre(),
                    lab.getUbicacion(),
                    promActual,
                    promAnterior,
                    deltaLab,
                    clasificar(promActual),
                    deltaLab <= UMBRAL_DETERIORO_LAB,
                    saludables,
                    observacion,
                    criticos,
                    mttrLab,
                    saludEquipos
            ));
        }

        resultado.sort(Comparator.comparing(SaludLaboratorioDTO::codigoLaboratorio));
        return resultado;
    }

    @Transactional(readOnly = true)
    public List<TendenciaMensualDTO> calcularTendenciaMensual(YearMonth hastaMes, int cantidadMeses) {
        int totalMeses = Math.max(2, Math.min(12, cantidadMeses));
        YearMonth fin = hastaMes != null ? hastaMes : mesActual();
        YearMonth inicio = fin.minusMonths(totalMeses - 1L);

        List<Laboratorio> labs = laboratorioRepository.findAll();
        List<Equipo> equipos = equipoRepository.findAllByOrderByLaboratorioCodigoAscCodigoAsc();
        List<Incidencia> incidencias = incidenciaRepository.findByFechaRegistroBetweenWithEquipo(
                inicio.atDay(1).atStartOfDay(),
                fin.atEndOfMonth().atTime(LocalTime.MAX)
        );

        Map<Long, List<Equipo>> equiposPorLab = equipos.stream()
                .collect(Collectors.groupingBy(e -> e.getLaboratorio().getId()));

        Locale esPe = new Locale("es", "PE");
        List<TendenciaMensualDTO> serie = new ArrayList<>();

        for (int i = 0; i < totalMeses; i++) {
            YearMonth ym = inicio.plusMonths(i);
            Map<Long, List<Incidencia>> porEquipo = agruparPorEquipoEnMes(incidencias, ym);
            int totalIncMes = porEquipo.values().stream().mapToInt(List::size).sum();

            Map<String, Integer> saludPorLab = new LinkedHashMap<>();
            int sumaGlobal = 0;

            for (Laboratorio lab : labs) {
                List<Equipo> eqLab = equiposPorLab.getOrDefault(lab.getId(), List.of());
                int sumaLab = 0;
                for (Equipo eq : eqLab) {
                    int pts = evaluarEquipo(porEquipo.getOrDefault(eq.getId(), List.of())).puntaje();
                    sumaLab += pts;
                    sumaGlobal += pts;
                }
                int promLab = eqLab.isEmpty() ? 100 : Math.round((float) sumaLab / eqLab.size());
                saludPorLab.put(lab.getCodigo(), promLab);
            }

            int saludGlobal = equipos.isEmpty() ? 100 : Math.round((float) sumaGlobal / equipos.size());
            String mesNom = ym.getMonth().getDisplayName(TextStyle.SHORT, esPe).replace(".", "");
            String etiqueta = mesNom.substring(0, 1).toUpperCase(esPe) + mesNom.substring(1) + " " + ym.getYear();

            serie.add(new TendenciaMensualDTO(ym.toString(), etiqueta, saludGlobal, saludPorLab, totalIncMes));
        }

        return serie;
    }

    /**
     * Formula determinista v1.0:
     * 100 - 20*ALTA - 10*MEDIA - 5*BAJA - 10*ABIERTAS - 15*RECAIDAS (<48h), acotado [0, 100].
     */
    public CalculoEquipo evaluarEquipo(List<Incidencia> incidenciasEquipo) {
        if (incidenciasEquipo == null || incidenciasEquipo.isEmpty()) {
            return new CalculoEquipo(100, 0, 0, null, "100 (sin incidencias en el mes)");
        }

        int penPrioridad = 0;
        int abiertas = 0;
        List<Double> duracionesHoras = new ArrayList<>();

        for (Incidencia inc : incidenciasEquipo) {
            if (inc.getPrioridad() == PrioridadIncidencia.ALTA) penPrioridad += PENALIDAD_ALTA;
            else if (inc.getPrioridad() == PrioridadIncidencia.MEDIA) penPrioridad += PENALIDAD_MEDIA;
            else penPrioridad += PENALIDAD_BAJA;

            if (inc.getEstado() != EstadoIncidencia.CERRADA) {
                abiertas++;
            } else if (inc.getFechaRegistro() != null && inc.getFechaCierre() != null) {
                long minutos = Math.max(0L, Duration.between(inc.getFechaRegistro(), inc.getFechaCierre()).toMinutes());
                duracionesHoras.add(minutos / 60.0);
            }
        }

        int recaidas = contarRecaidas(incidenciasEquipo);
        int penAbiertas = abiertas * PENALIDAD_ABIERTA;
        int penRecaidas = recaidas * PENALIDAD_RECAIDA;
        int puntaje = Math.max(0, Math.min(100, 100 - penPrioridad - penAbiertas - penRecaidas));

        Double mttr = duracionesHoras.isEmpty() ? null
                : redondear1Decimal(duracionesHoras.stream().mapToDouble(Double::doubleValue).average().orElse(0.0));

        StringBuilder sb = new StringBuilder("100");
        if (penPrioridad > 0) sb.append(" - ").append(penPrioridad).append(" [prioridad]");
        if (penAbiertas > 0) sb.append(" - ").append(penAbiertas).append(" [abiertas]");
        if (penRecaidas > 0) sb.append(" - ").append(penRecaidas).append(" [recaidas]");
        sb.append(" = ").append(puntaje);

        return new CalculoEquipo(puntaje, abiertas, recaidas, mttr, sb.toString());
    }

    public int contarRecaidas(List<Incidencia> incidenciasEquipo) {
        if (incidenciasEquipo == null || incidenciasEquipo.size() < 2) {
            return 0;
        }
        List<Incidencia> ordenadas = incidenciasEquipo.stream()
                .filter(i -> i.getFechaRegistro() != null)
                .sorted(Comparator.comparing(Incidencia::getFechaRegistro))
                .toList();

        int recaidas = 0;
        Map<CategoriaIncidencia, LocalDateTime> ultimoCierrePorCategoria = new EnumMap<>(CategoriaIncidencia.class);

        for (Incidencia inc : ordenadas) {
            LocalDateTime cierrePrevio = ultimoCierrePorCategoria.get(inc.getCategoria());
            if (cierrePrevio != null && !inc.getFechaRegistro().isBefore(cierrePrevio)) {
                long horas = Duration.between(cierrePrevio, inc.getFechaRegistro()).toHours();
                if (horas <= HORAS_RECAIDA) {
                    recaidas++;
                }
            }
            if (inc.getEstado() == EstadoIncidencia.CERRADA && inc.getFechaCierre() != null) {
                ultimoCierrePorCategoria.put(inc.getCategoria(), inc.getFechaCierre());
            }
        }
        return recaidas;
    }

    public String clasificar(int puntaje) {
        if (puntaje >= 85) return "SALUDABLE";
        if (puntaje >= 60) return "OBSERVACION";
        return "CRITICO";
    }

    private Map<Long, List<Incidencia>> agruparPorEquipoEnMes(List<Incidencia> incidencias, YearMonth ym) {
        Map<Long, List<Incidencia>> mapa = new HashMap<>();
        for (Incidencia inc : incidencias) {
            if (inc.getFechaRegistro() != null && YearMonth.from(inc.getFechaRegistro()).equals(ym)) {
                mapa.computeIfAbsent(inc.getEquipo().getId(), k -> new ArrayList<>()).add(inc);
            }
        }
        return mapa;
    }

    private double redondear1Decimal(double valor) {
        return Math.round(valor * 10.0) / 10.0;
    }

    public record CalculoEquipo(int puntaje, int abiertas, int recaidas, Double mttrHoras, String desglose) {
    }
}
