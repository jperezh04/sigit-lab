package edu.unsa.sigitlab.repository;

import edu.unsa.sigitlab.model.RolUsuario;
import edu.unsa.sigitlab.model.Usuario;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {
    Optional<Usuario> findByUsername(String username);
    List<Usuario> findByRolAndActivoTrue(RolUsuario rol);
}
