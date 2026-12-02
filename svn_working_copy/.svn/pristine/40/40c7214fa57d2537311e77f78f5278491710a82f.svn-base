package edu.unsa.sigitlab.repository;

import edu.unsa.sigitlab.model.HistorialEstado;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface HistorialEstadoRepository extends JpaRepository<HistorialEstado, Long> {
    List<HistorialEstado> findByIncidenciaIdOrderByFechaCambioAsc(Long incidenciaId);
}
