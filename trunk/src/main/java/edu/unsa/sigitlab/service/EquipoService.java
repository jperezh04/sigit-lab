package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.Equipo;
import edu.unsa.sigitlab.model.EstadoEquipo;
import edu.unsa.sigitlab.model.Laboratorio;
import edu.unsa.sigitlab.repository.EquipoRepository;
import edu.unsa.sigitlab.repository.LaboratorioRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * RF-02 / RF-09 / RN-06: Consulta y gestion del catalogo de equipos de laboratorio.
 */
@Service
public class EquipoService {

    private final EquipoRepository equipoRepository;
    private final LaboratorioRepository laboratorioRepository;

    public EquipoService(EquipoRepository equipoRepository, LaboratorioRepository laboratorioRepository) {
        this.equipoRepository = equipoRepository;
        this.laboratorioRepository = laboratorioRepository;
    }

    @Transactional(readOnly = true)
    public List<Equipo> listarEquipos() {
        return equipoRepository.findAllByOrderByLaboratorioCodigoAscCodigoAsc();
    }

    @Transactional(readOnly = true)
    public List<Laboratorio> listarLaboratorios() {
        return laboratorioRepository.findAll();
    }

    @Transactional(readOnly = true)
    public Equipo obtenerPorId(Long id) {
        return equipoRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Equipo no encontrado con ID: " + id));
    }

    @Transactional
    public Equipo registrarEquipo(String codigo, String nombre, String tipo, Long laboratorioId, EstadoEquipo estado) {
        String codigoNormalizado = normalizarObligatorio(codigo, "El codigo de equipo es obligatorio.").toUpperCase();
        String nombreLimpio = normalizarObligatorio(nombre, "El nombre del equipo es obligatorio.");
        String tipoLimpio = normalizarObligatorio(tipo, "El tipo de equipo es obligatorio.");

        if (equipoRepository.existsByCodigoIgnoreCase(codigoNormalizado)) {
            throw new IllegalArgumentException("Ya existe un equipo registrado con el codigo: " + codigoNormalizado);
        }

        Laboratorio laboratorio = laboratorioRepository.findById(laboratorioId)
                .orElseThrow(() -> new IllegalArgumentException("El laboratorio seleccionado no existe."));

        EstadoEquipo estadoFinal = estado != null ? estado : EstadoEquipo.OPERATIVO;
        Equipo equipo = new Equipo(codigoNormalizado, nombreLimpio, tipoLimpio, estadoFinal, laboratorio);
        return equipoRepository.save(equipo);
    }

    @Transactional
    public Equipo actualizarEstadoOperativo(Long equipoId, EstadoEquipo nuevoEstado) {
        if (nuevoEstado == null) {
            throw new IllegalArgumentException("El estado operativo es obligatorio.");
        }
        Equipo equipo = obtenerPorId(equipoId);
        equipo.setEstadoOperativo(nuevoEstado);
        return equipoRepository.save(equipo);
    }

    private String normalizarObligatorio(String valor, String mensajeError) {
        if (valor == null || valor.trim().isEmpty()) {
            throw new IllegalArgumentException(mensajeError);
        }
        return valor.trim();
    }
}
