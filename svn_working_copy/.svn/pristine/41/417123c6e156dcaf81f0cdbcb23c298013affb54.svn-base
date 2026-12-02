package edu.unsa.sigitlab.controller;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestBuilders.formLogin;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@TestPropertySource(properties = {
        "spring.datasource.url=jdbc:h2:mem:sigitlab_test;DB_CLOSE_DELAY=-1",
        "spring.jpa.hibernate.ddl-auto=create-drop"
})
class SigitLabIntegrationWebTest {

    @Autowired
    private MockMvc mockMvc;

    @Test
    @DisplayName("RF-01: Redirige a /login cuando no hay sesion")
    void debeRedirigirALoginSinSesion() throws Exception {
        mockMvc.perform(get("/incidencias"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrlPattern("**/login"));
    }

    @Test
    @DisplayName("RF-01: Autentica usuario demo valido y rechaza credenciales invalidas")
    void debeAutenticarYRechazarCredenciales() throws Exception {
        mockMvc.perform(formLogin("/login").user("solicitante1").password("Solicitante123!"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("/"));

        mockMvc.perform(formLogin("/login").user("solicitante1").password("ClaveIncorrecta"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("/login?error=true"));
    }

    @Test
    @WithMockUser(username = "solicitante1", roles = {"SOLICITANTE"})
    @DisplayName("RNF-02: Bloquea rutas de tecnico para sesion SOLICITANTE con HTTP 403")
    void debeRechazarRutasTecnicoASolicitante() throws Exception {
        mockMvc.perform(get("/equipos")).andExpect(status().isOk());
        mockMvc.perform(get("/incidencias/nueva")).andExpect(status().isOk());

        mockMvc.perform(get("/equipos/nuevo")).andExpect(status().isForbidden());
        mockMvc.perform(get("/reportes/recurrencia")).andExpect(status().isForbidden());
        mockMvc.perform(get("/reportes/salud")).andExpect(status().isForbidden());
        mockMvc.perform(get("/api/alertas/resumen")).andExpect(status().isForbidden());
        mockMvc.perform(post("/incidencias/1/asignar").with(csrf())).andExpect(status().isForbidden());
        mockMvc.perform(post("/incidencias/2/tomar-atender").with(csrf())).andExpect(status().isForbidden());
        mockMvc.perform(post("/incidencias/1/cerrar").with(csrf())).andExpect(status().isForbidden());
    }

    @Test
    @WithMockUser(username = "tecnico1", roles = {"TECNICO"})
    @DisplayName("RF-09 / RF-10 / SC-04: Permite a TECNICO acceder a equipos, recurrencia, salud y alertas JSON")
    void debePermitirRutasTecnicoATecnico() throws Exception {
        mockMvc.perform(get("/")).andExpect(status().isOk());
        mockMvc.perform(get("/incidencias")).andExpect(status().isOk());
        mockMvc.perform(get("/incidencias/1")).andExpect(status().isOk());
        mockMvc.perform(get("/equipos/nuevo")).andExpect(status().isOk());
        mockMvc.perform(get("/reportes/recurrencia")).andExpect(status().isOk());
        mockMvc.perform(get("/reportes/salud")).andExpect(status().isOk());
        mockMvc.perform(get("/reportes/salud").param("mes", "invalido")).andExpect(status().isOk());
        mockMvc.perform(get("/api/alertas/resumen"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.totalAlertas").isNumber())
                .andExpect(jsonPath("$.alertas").isArray());
    }

    @Test
    @WithMockUser(username = "solicitante1", roles = {"SOLICITANTE"})
    @DisplayName("RF-03 / RF-05 / RN-01: Solicitante ve su detalle propio y recibe 403 en detalle ajeno")
    void debeValidarPropiedadDeIncidenciaEnDetalle() throws Exception {
        mockMvc.perform(get("/incidencias")).andExpect(status().isOk());
        mockMvc.perform(get("/incidencias/1")).andExpect(status().isOk());
        mockMvc.perform(get("/incidencias/3")).andExpect(status().isForbidden());
    }

    @Test
    @DisplayName("Recursos estaticos CSS, JS y favicon accesibles sin sesion para /login")
    void debeServirRecursosEstaticosPublicos() throws Exception {
        mockMvc.perform(get("/login")).andExpect(status().isOk());
        mockMvc.perform(get("/css/sigitlab.css")).andExpect(status().isOk());
        mockMvc.perform(get("/js/sigitlab.js")).andExpect(status().isOk());
        mockMvc.perform(get("/favicon.svg")).andExpect(status().isOk());
    }

    @Test
    @WithMockUser(username = "tecnico1", roles = {"TECNICO"})
    @DisplayName("RF-03 / RF-09: Preseleccion de equipo en formulario y cambio rapido de estado por TECNICO")
    void debePreseleccionarEquipoYActualizarEstadoRapido() throws Exception {
        mockMvc.perform(get("/incidencias/nueva").param("equipoId", "1"))
                .andExpect(status().isOk())
                .andExpect(model().attribute("equipoPreseleccionado", 1L));

        mockMvc.perform(post("/equipos/1/estado")
                        .with(csrf())
                        .param("estadoOperativo", "EN_MANTENIMIENTO"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("/equipos"));
    }
}
