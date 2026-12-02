package edu.unsa.sigitlab.controller;

import edu.unsa.sigitlab.model.Usuario;
import edu.unsa.sigitlab.repository.UsuarioRepository;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.ControllerAdvice;
import org.springframework.web.bind.annotation.ModelAttribute;

/**
 * Expone informacion basica de sesion, rol y ruta activa en todas las plantillas Thymeleaf.
 */
@ControllerAdvice
public class GlobalModelAttributes {

    private final UsuarioRepository usuarioRepository;

    public GlobalModelAttributes(UsuarioRepository usuarioRepository) {
        this.usuarioRepository = usuarioRepository;
    }

    @ModelAttribute("usuarioActual")
    public String usuarioActual(Authentication authentication) {
        return authentication != null ? authentication.getName() : null;
    }

    @ModelAttribute("nombreCompletoActual")
    public String nombreCompletoActual(Authentication authentication) {
        if (authentication == null) {
            return null;
        }
        return usuarioRepository.findByUsername(authentication.getName())
                .map(Usuario::getNombreCompleto)
                .orElse(authentication.getName());
    }

    @ModelAttribute("esTecnico")
    public boolean esTecnico(Authentication authentication) {
        if (authentication == null) {
            return false;
        }
        return authentication.getAuthorities().stream()
                .anyMatch(a -> "ROLE_TECNICO".equals(a.getAuthority()));
    }

    @ModelAttribute("rutaActual")
    public String rutaActual(HttpServletRequest request) {
        return request != null ? request.getRequestURI() : "/";
    }
}
