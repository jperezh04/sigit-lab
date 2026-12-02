package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.repository.IncidenciaRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;

/**
 * RF-10 / RN-07: Genera reportes consolidados de recurrencia de fallas por equipo y periodo.
 */
@Service
public class ReporteService {

    private final IncidenciaRepository incidenciaRepository;

    public ReporteService(IncidenciaRepository incidenciaRepository) {
        this.incidenciaRepository = incidenciaRepository;
    }

    @Transactional(readOnly = true)
    public List<RecurrenciaEquipoDTO> generarReporteRecurrencia(LocalDate fechaDesde, LocalDate fechaHasta) {
        LocalDate inicio = fechaDesde != null ? fechaDesde : LocalDate.now().minusDays(30);
        LocalDate fin = fechaHasta != null ? fechaHasta : LocalDate.now();
        if (inicio.isAfter(fin)) {
            throw new IllegalArgumentException("La fecha inicial no puede ser posterior a la fecha final.");
        }

        LocalDateTime desdeDt = inicio.atStartOfDay();
        LocalDateTime hastaDt = fin.atTime(LocalTime.MAX);

        List<Object[]> filas = incidenciaRepository.contarRecurrenciaPorEquipo(desdeDt, hastaDt);
        List<RecurrenciaEquipoDTO> resultado = new ArrayList<>();
        for (Object[] fila : filas) {
            resultado.add(new RecurrenciaEquipoDTO(
                    ((Number) fila[0]).longValue(),
                    (String) fila[1],
                    (String) fila[2],
                    (String) fila[3],
                    ((Number) fila[4]).longValue(),
                    ((Number) fila[5]).longValue()
            ));
        }
        return resultado;
    }
}
