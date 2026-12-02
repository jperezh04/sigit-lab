package edu.unsa.sigitlab.config;

import edu.unsa.sigitlab.model.*;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.HistorialEstadoRepository;
import edu.unsa.sigitlab.repository.IncidenciaRepository;
import edu.unsa.sigitlab.repository.LaboratorioRepository;
import edu.unsa.sigitlab.repository.UsuarioRepository;
import edu.unsa.sigitlab.service.IncidenciaService;
import edu.unsa.sigitlab.service.PrioridadService;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.time.LocalDateTime;

/**
 * Carga inicial idempotente de datos ficticios de demostracion para el escenario academico.
 * Solo inserta registros cuando la BD en archivo esta vacia para preservar RNF-03 entre reinicios.
 */
@Configuration
public class DataInitializer {

    @Bean
    CommandLineRunner cargarDatosDemo(UsuarioRepository usuarioRepository,
                                      LaboratorioRepository laboratorioRepository,
                                      EquipoRepository equipoRepository,
                                      IncidenciaRepository incidenciaRepository,
                                      HistorialEstadoRepository historialRepository,
                                      IncidenciaService incidenciaService,
                                      PrioridadService prioridadService,
                                      PasswordEncoder passwordEncoder) {
        return args -> {
            if (usuarioRepository.count() > 0) {
                return;
            }

            Usuario sol1 = usuarioRepository.save(new Usuario(
                    "solicitante1", passwordEncoder.encode("Solicitante123!"),
                    "Estudiante Demo A", RolUsuario.SOLICITANTE));
            Usuario sol2 = usuarioRepository.save(new Usuario(
                    "solicitante2", passwordEncoder.encode("Solicitante123!"),
                    "Estudiante Demo B", RolUsuario.SOLICITANTE));
            Usuario tec1 = usuarioRepository.save(new Usuario(
                    "tecnico1", passwordEncoder.encode("Tecnico123!"),
                    "Tecnico Encargado Lab", RolUsuario.TECNICO));

            Laboratorio labA = laboratorioRepository.save(
                    new Laboratorio("LAB-A", "Laboratorio de Desarrollo", "Pabellon Sistemas - Piso 2"));
            Laboratorio labB = laboratorioRepository.save(
                    new Laboratorio("LAB-B", "Laboratorio de Redes", "Pabellon Sistemas - Piso 3"));

            Equipo pcA1 = equipoRepository.save(
                    new Equipo("PC-LA-01", "Estacion Trabajo 01", "PC", EstadoEquipo.OPERATIVO, labA));
            Equipo pcA2 = equipoRepository.save(
                    new Equipo("PC-LA-02", "Estacion Trabajo 02", "PC", EstadoEquipo.OPERATIVO, labA));
            Equipo swB1 = equipoRepository.save(
                    new Equipo("SW-LB-01", "Switch Capa 2 Cisco", "SWITCH", EstadoEquipo.OPERATIVO, labB));
            Equipo pcB1 = equipoRepository.save(
                    new Equipo("PC-LB-01", "Estacion Redes 01", "PC", EstadoEquipo.OPERATIVO, labB));
            Equipo prA1 = equipoRepository.save(
                    new Equipo("PR-LA-01", "Proyector Multimedia", "PROYECTOR", EstadoEquipo.OPERATIVO, labA));

            // Tickets base ID 1..3 preservados para pruebas de propiedad (RN-01 / SigitLabIntegrationWebTest)
            Incidencia inc1 = incidenciaService.registrarIncidencia(
                    pcA1.getId(), CategoriaIncidencia.HARDWARE, NivelImpacto.ALTO,
                    "La fuente de poder de la estacion PC-LA-01 no enciende al presionar el boton.",
                    sol1.getUsername());
            incidenciaService.asignarTecnico(inc1.getId(), tec1.getId(), tec1.getUsername());
            incidenciaService.iniciarAtencion(inc1.getId(), tec1.getUsername());
            incidenciaService.registrarSolucion(inc1.getId(),
                    "Se reemplazo el cable de alimentacion y se verifico voltaje en toma.", tec1.getUsername());
            incidenciaService.cerrarIncidencia(inc1.getId(), tec1.getUsername());

            incidenciaService.registrarIncidencia(
                    swB1.getId(), CategoriaIncidencia.RED, NivelImpacto.MEDIO,
                    "Perdida intermitente de enlaces Ethernet en puertos 5 al 8 del switch.",
                    sol1.getUsername());

            incidenciaService.registrarIncidencia(
                    pcA2.getId(), CategoriaIncidencia.SOFTWARE, NivelImpacto.BAJO,
                    "El entorno IDE solicita actualizacion de JDK para compilar proyectos.",
                    sol2.getUsername());

            // Historico ficticio de meses anteriores (SC-04) para visualizar tendencia mensual de salud
            LocalDateTime ahora = LocalDateTime.now();
            crearHistoricoCerrado(incidenciaRepository, historialRepository, prioridadService,
                    "INC-2026-0901", pcA1, sol1, tec1, CategoriaIncidencia.SOFTWARE, NivelImpacto.BAJO,
                    "Actualizacion pendiente de driver de video en PC-LA-01.",
                    "Se reinstalo controlador grafico oficial y se valido resolucion.",
                    ahora.minusMonths(3).withDayOfMonth(10), 2);

            crearHistoricoCerrado(incidenciaRepository, historialRepository, prioridadService,
                    "INC-2026-1001", swB1, sol2, tec1, CategoriaIncidencia.RED, NivelImpacto.MEDIO,
                    "Latencia elevada en troncales del laboratorio de redes.",
                    "Se ajusto configuracion de puerto trunk y se limpio cache ARP.",
                    ahora.minusMonths(2).withDayOfMonth(14), 3);

            crearHistoricoCerrado(incidenciaRepository, historialRepository, prioridadService,
                    "INC-2026-1101", swB1, sol1, tec1, CategoriaIncidencia.RED, NivelImpacto.ALTO,
                    "Corte temporal de conectividad en puertos 1 al 4 del switch Cisco.",
                    "Se reinicio modulo PoE y se cambio patch cord principal.",
                    ahora.minusMonths(1).withDayOfMonth(8), 2);

            crearHistoricoCerrado(incidenciaRepository, historialRepository, prioridadService,
                    "INC-2026-1102", pcB1, sol2, tec1, CategoriaIncidencia.HARDWARE, NivelImpacto.MEDIO,
                    "Ruido excesivo en ventilador de gabinete PC-LB-01.",
                    "Se realizo limpieza interna de disipador y cambio de pasta termica.",
                    ahora.minusMonths(1).withDayOfMonth(19), 5);

            crearHistoricoCerrado(incidenciaRepository, historialRepository, prioridadService,
                    "INC-2026-1103", prA1, sol1, tec1, CategoriaIncidencia.ENERGIA_PERIFERICOS, NivelImpacto.BAJO,
                    "Cable HDMI del proyector presenta falso contacto intermitente.",
                    "Se sustituyo adaptador HDMI y se aseguro anclaje en mesa docente.",
                    ahora.minusMonths(1).withDayOfMonth(22), 1);
        };
    }

    private void crearHistoricoCerrado(IncidenciaRepository incidenciaRepository,
                                       HistorialEstadoRepository historialRepository,
                                       PrioridadService prioridadService,
                                       String codigo,
                                       Equipo equipo,
                                       Usuario solicitante,
                                       Usuario tecnico,
                                       CategoriaIncidencia categoria,
                                       NivelImpacto impacto,
                                       String descripcion,
                                       String solucion,
                                       LocalDateTime fechaRegistro,
                                       long horasResolucion) {
        Incidencia inc = new Incidencia();
        inc.setCodigo(codigo);
        inc.setEquipo(equipo);
        inc.setSolicitante(solicitante);
        inc.setTecnicoAsignado(tecnico);
        inc.setCategoria(categoria);
        inc.setImpacto(impacto);
        inc.setPrioridad(prioridadService.calcularPrioridad(categoria, impacto));
        inc.setEstado(EstadoIncidencia.CERRADA);
        inc.setDescripcion(descripcion);
        inc.setSolucion(solucion);
        inc.setFechaRegistro(fechaRegistro);
        inc.setFechaCierre(fechaRegistro.plusHours(horasResolucion));
        Incidencia guardada = incidenciaRepository.save(inc);

        historialRepository.save(new HistorialEstado(
                guardada, null, EstadoIncidencia.REGISTRADA, solicitante,
                "Registro historico de demostracion", fechaRegistro));
        historialRepository.save(new HistorialEstado(
                guardada, EstadoIncidencia.RESUELTA, EstadoIncidencia.CERRADA, tecnico,
                "Cierre historico verificado", fechaRegistro.plusHours(horasResolucion)));
    }
}
