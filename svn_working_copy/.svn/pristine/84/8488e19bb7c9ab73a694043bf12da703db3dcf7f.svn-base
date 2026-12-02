package edu.unsa.sigitlab.model;

import jakarta.persistence.*;

/**
 * Equipo identificable dentro de un laboratorio academico (RN-06: codigo unico).
 */
@Entity
@Table(name = "equipos")
public class Equipo {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 30)
    private String codigo;

    @Column(nullable = false, length = 100)
    private String nombre;

    @Column(nullable = false, length = 40)
    private String tipo;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 25)
    private EstadoEquipo estadoOperativo = EstadoEquipo.OPERATIVO;

    @ManyToOne(optional = false, fetch = FetchType.EAGER)
    @JoinColumn(name = "laboratorio_id", nullable = false)
    private Laboratorio laboratorio;

    public Equipo() {
    }

    public Equipo(String codigo, String nombre, String tipo, EstadoEquipo estadoOperativo, Laboratorio laboratorio) {
        this.codigo = codigo;
        this.nombre = nombre;
        this.tipo = tipo;
        this.estadoOperativo = estadoOperativo;
        this.laboratorio = laboratorio;
    }

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getCodigo() {
        return codigo;
    }

    public void setCodigo(String codigo) {
        this.codigo = codigo;
    }

    public String getNombre() {
        return nombre;
    }

    public void setNombre(String nombre) {
        this.nombre = nombre;
    }

    public String getTipo() {
        return tipo;
    }

    public void setTipo(String tipo) {
        this.tipo = tipo;
    }

    public EstadoEquipo getEstadoOperativo() {
        return estadoOperativo;
    }

    public void setEstadoOperativo(EstadoEquipo estadoOperativo) {
        this.estadoOperativo = estadoOperativo;
    }

    public Laboratorio getLaboratorio() {
        return laboratorio;
    }

    public void setLaboratorio(Laboratorio laboratorio) {
        this.laboratorio = laboratorio;
    }
}
