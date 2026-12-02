package edu.unsa.sigitlab.repository;

import edu.unsa.sigitlab.model.CategoriaIncidencia;
import edu.unsa.sigitlab.model.EstadoIncidencia;
import edu.unsa.sigitlab.model.Incidencia;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

public interface IncidenciaRepository extends JpaRepository<Incidencia, Long> {

    Optional<Incidencia> findByCodigo(String codigo);

    List<Incidencia> findBySolicitanteUsernameOrderByFechaRegistroDesc(String username);

    List<Incidencia> findAllByOrderByFechaRegistroDesc();

    List<Incidencia> findByEstadoOrderByFechaRegistroDesc(EstadoIncidencia estado);

    /**
     * Consulta optimizada con JOIN FETCH para evitar N+1 al calcular salud mensual y anomalias (G08).
     */
    @Query("SELECT i FROM Incidencia i " +
           "JOIN FETCH i.equipo e " +
           "JOIN FETCH e.laboratorio " +
           "WHERE i.fechaRegistro >= :desde AND i.fechaRegistro <= :hasta " +
           "ORDER BY i.fechaRegistro ASC")
    List<Incidencia> findByFechaRegistroBetweenWithEquipo(@Param("desde") LocalDateTime desde,
                                                          @Param("hasta") LocalDateTime hasta);

    @Query("SELECT i FROM Incidencia i " +
           "JOIN FETCH i.equipo e " +
           "JOIN FETCH e.laboratorio " +
           "WHERE i.estado <> edu.unsa.sigitlab.model.EstadoIncidencia.CERRADA " +
           "ORDER BY i.fechaRegistro ASC")
    List<Incidencia> findActivasWithEquipo();

    List<Incidencia> findTop3ByEquipoIdAndEstadoOrderByFechaCierreDesc(Long equipoId, EstadoIncidencia estado);

    List<Incidencia> findTop3ByCategoriaAndEstadoOrderByFechaCierreDesc(CategoriaIncidencia categoria, EstadoIncidencia estado);

    /**
     * RF-10 / RN-07: Cuenta incidencias distintas por equipo dentro del rango de fechas,
     * evitando duplicaciones aun cuando existan multiples registros en HistorialEstado.
     */
    @Query("SELECT i.equipo.id, i.equipo.codigo, i.equipo.nombre, i.equipo.laboratorio.codigo, " +
           "COUNT(DISTINCT i.id), " +
           "SUM(CASE WHEN i.estado <> edu.unsa.sigitlab.model.EstadoIncidencia.CERRADA THEN 1 ELSE 0 END) " +
           "FROM Incidencia i " +
           "WHERE i.fechaRegistro >= :desde AND i.fechaRegistro <= :hasta " +
           "GROUP BY i.equipo.id, i.equipo.codigo, i.equipo.nombre, i.equipo.laboratorio.codigo " +
           "ORDER BY COUNT(DISTINCT i.id) DESC, i.equipo.codigo ASC")
    List<Object[]> contarRecurrenciaPorEquipo(@Param("desde") LocalDateTime desde,
                                            @Param("hasta") LocalDateTime hasta);
}
