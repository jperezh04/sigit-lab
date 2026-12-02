package edu.unsa.sigitlab.repository;

import edu.unsa.sigitlab.model.Equipo;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface EquipoRepository extends JpaRepository<Equipo, Long> {
    Optional<Equipo> findByCodigoIgnoreCase(String codigo);
    boolean existsByCodigoIgnoreCase(String codigo);
    List<Equipo> findAllByOrderByLaboratorioCodigoAscCodigoAsc();
}
