package edu.unsa.sigitlab.service;

import edu.unsa.sigitlab.model.CategoriaIncidencia;
import edu.unsa.sigitlab.model.NivelImpacto;
import edu.unsa.sigitlab.model.PrioridadIncidencia;
import org.springframework.stereotype.Service;

import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;

/**
 * RF-07 / RN-05: Servicio determinista de calculo de prioridad mediante tabla de decision versionada.
 * No utiliza IA ni modelos probabilisticos; cada combinacion Categoria x Impacto es explicita.
 */
@Service
public class PrioridadService {

    public static final String VERSION_REGLAS = "v1.0";

    private final Map<CategoriaIncidencia, Map<NivelImpacto, PrioridadIncidencia>> tablaDecision;

    public PrioridadService() {
        Map<CategoriaIncidencia, Map<NivelImpacto, PrioridadIncidencia>> matriz =
                new EnumMap<>(CategoriaIncidencia.class);

        for (CategoriaIncidencia categoria : CategoriaIncidencia.values()) {
            Map<NivelImpacto, PrioridadIncidencia> fila = new EnumMap<>(NivelImpacto.class);
            fila.put(NivelImpacto.ALTO, PrioridadIncidencia.ALTA);
            fila.put(NivelImpacto.MEDIO, PrioridadIncidencia.MEDIA);
            fila.put(NivelImpacto.BAJO, PrioridadIncidencia.BAJA);
            matriz.put(categoria, fila);
        }

        // Excepcion aprobada en linea base v1.0: RED con impacto MEDIO se eleva a ALTA
        // porque afecta la conectividad de multiples estaciones en un laboratorio.
        matriz.get(CategoriaIncidencia.RED).put(NivelImpacto.MEDIO, PrioridadIncidencia.ALTA);

        Map<CategoriaIncidencia, Map<NivelImpacto, PrioridadIncidencia>> inmutable =
                new EnumMap<>(CategoriaIncidencia.class);
        matriz.forEach((k, v) -> inmutable.put(k, Collections.unmodifiableMap(v)));
        this.tablaDecision = Collections.unmodifiableMap(inmutable);
    }

    public PrioridadIncidencia calcularPrioridad(CategoriaIncidencia categoria, NivelImpacto impacto) {
        if (categoria == null || impacto == null) {
            throw new IllegalArgumentException("La categoria y el nivel de impacto son obligatorios.");
        }
        PrioridadIncidencia prioridad = tablaDecision.get(categoria).get(impacto);
        if (prioridad == null) {
            throw new IllegalStateException("Combinacion no definida en tabla " + VERSION_REGLAS);
        }
        return prioridad;
    }

    public Map<CategoriaIncidencia, Map<NivelImpacto, PrioridadIncidencia>> obtenerTablaDecision() {
        return tablaDecision;
    }
}
