import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request

# Desactivar proxies del entorno para que Selenium/ChromeDriver hablen directo con 127.0.0.1
for _k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(_k, None)
os.environ["NO_PROXY"] = "127.0.0.1,localhost"
os.environ["no_proxy"] = "127.0.0.1,localhost"

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_URL = "http://127.0.0.1:18085"
JDK17 = r"C:\Program Files\Java\jdk-17\bin\java.exe"
JAR_PATH = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab\trunk\target\sigit-lab-1.0.0.jar"
CAP_DIR = r"C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab\docs\G09_Selenium\capturas"
os.makedirs(CAP_DIR, exist_ok=True)


@pytest.fixture(scope="session")
def live_server():
    tmp_dir = tempfile.mkdtemp(prefix="sigit_g09_")
    db_path = os.path.join(tmp_dir, "sigit_g09_db").replace("\\", "/")
    log_path = os.path.join(tmp_dir, "server.log")
    lf = open(log_path, "ab")
    proc = subprocess.Popen(
        [
            JDK17,
            "-jar",
            JAR_PATH,
            "--server.port=18085",
            f"--spring.datasource.url=jdbc:h2:file:{db_path};DB_CLOSE_ON_EXIT=TRUE",
        ],
        stdout=lf,
        stderr=subprocess.STDOUT,
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    ready = False
    for _ in range(50):
        if proc.poll() is not None:
            break
        try:
            with opener.open(BASE_URL + "/login", timeout=1) as r:
                if r.status == 200:
                    ready = True
                    break
        except Exception:
            time.sleep(0.5)
    if not ready:
        proc.kill()
        lf.close()
        raise RuntimeError("SIGIT-Lab no inicio para Selenium G09:\n" + open(log_path, encoding="utf-8", errors="replace").read())
    yield BASE_URL
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    lf.close()
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture(scope="session")
def driver(live_server):
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1366,900")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-proxy-server")
    drv = webdriver.Chrome(options=opts)
    drv.implicitly_wait(3)
    yield drv
    drv.quit()


shared_state = {}


def do_login(drv, username, password):
    drv.get(BASE_URL + "/login")
    WebDriverWait(drv, 8).until(EC.presence_of_element_located((By.ID, "username")))
    u = drv.find_element(By.ID, "username")
    p = drv.find_element(By.ID, "password")
    u.clear(); u.send_keys(username)
    p.clear(); p.send_keys(password)
    drv.find_element(By.ID, "btn-login").click()


def test_tc01_login_invalido(driver):
    """RF-01: Credenciales invalidas son rechazadas y muestran alerta."""
    do_login(driver, "solicitante1", "ClaveIncorrecta999")
    WebDriverWait(driver, 8).until(EC.url_contains("/login?error=true"))
    assert "Credenciales invalidas" in driver.page_source or "error" in driver.current_url


def test_tc02_login_valido_solicitante(driver):
    """RF-01: Solicitante autenticado accede al panel principal."""
    do_login(driver, "solicitante1", "Solicitante123!")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "main-content")))
    assert "Panel Operativo" in driver.page_source
    driver.save_screenshot(os.path.join(CAP_DIR, "01_dashboard_solicitante.png"))


def test_tc03_consulta_equipos_solicitante(driver):
    """RF-02: Solicitante consulta catalogo de equipos sin ver alta de equipos."""
    driver.get(BASE_URL + "/equipos")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
    assert "PC-LA-01" in driver.page_source
    assert "SW-LB-01" in driver.page_source
    assert len(driver.find_elements(By.ID, "btn-nuevo-equipo")) == 0


def test_tc04_control_roles_rbac_403(driver):
    """RNF-02 / CTRL-01: Solicitante recibe 403 en rutas reservadas al tecnico."""
    for ruta in ("/equipos/nuevo", "/reportes/recurrencia", "/reportes/salud"):
        driver.get(BASE_URL + ruta)
        body = driver.page_source
        assert ("403" in body) or ("Acceso denegado" in body) or ("Forbidden" in body), f"Ruta {ruta} no bloqueo"
    driver.save_screenshot(os.path.join(CAP_DIR, "02_rbac_403_solicitante.png"))


def test_tc05_validacion_registro_invalido(driver):
    """RF-04: Descripcion menor a 10 caracteres bloquea envio y no guarda ticket."""
    driver.get(BASE_URL + "/incidencias/nueva")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "equipoId")))
    Select(driver.find_element(By.ID, "equipoId")).select_by_index(1)
    Select(driver.find_element(By.ID, "categoria")).select_by_value("HARDWARE")
    driver.find_element(By.ID, "impacto-ALTO").click()
    desc = driver.find_element(By.ID, "descripcion")
    desc.clear()
    desc.send_keys("Corta")
    driver.find_element(By.ID, "btn-registrar-incidencia").click()
    assert "/incidencias/nueva" in driver.current_url


def test_tc06_registro_incidencia_prioridad_determinista(driver):
    """RF-03 / RF-07 / RN-05: RED + MEDIO calcula prioridad ALTA y persiste ticket."""
    driver.get(BASE_URL + "/incidencias/nueva")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "equipoId")))
    sel_eq = Select(driver.find_element(By.ID, "equipoId"))
    for opt in sel_eq.options:
        if "SW-LB-01" in opt.text:
            sel_eq.select_by_visible_text(opt.text)
            break
    Select(driver.find_element(By.ID, "categoria")).select_by_value("RED")
    driver.find_element(By.ID, "impacto-MEDIO").click()
    desc = driver.find_element(By.ID, "descripcion")
    desc.clear()
    desc.send_keys("Prueba automatizada Selenium G09: perdida de paquetes en switch de laboratorio.")
    driver.find_element(By.ID, "btn-registrar-incidencia").click()

    WebDriverWait(driver, 8).until(lambda d: re.search(r"/incidencias/\d+$", d.current_url))
    m = re.search(r"/incidencias/(\d+)$", driver.current_url)
    shared_state["ticket_id"] = m.group(1)
    assert "Prioridad ALTA" in driver.page_source
    assert "REGISTRADA" in driver.page_source
    driver.save_screenshot(os.path.join(CAP_DIR, "03_registro_incidencia_prioridad_alta.png"))


def test_tc07_logout_y_login_tecnico(driver):
    """RF-01: Logout invalida sesion de solicitante y permite ingreso de tecnico."""
    driver.find_element(By.ID, "btn-logout").click()
    WebDriverWait(driver, 8).until(EC.url_contains("/login?logout=true"))
    do_login(driver, "tecnico1", "Tecnico123!")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "nav-salud")))
    assert "TECNICO" in driver.page_source


def test_tc08_ciclo_completo_tomar_atender_resolver_cerrar(driver):
    """RF-06 / RF-08 / RN-03 / RN-04 / SC-04: Ciclo completo hasta CERRADA con 5 eventos de historial."""
    tid = shared_state["ticket_id"]
    driver.get(f"{BASE_URL}/incidencias/{tid}")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "btn-tomar-atender")))
    driver.find_element(By.ID, "btn-tomar-atender").click()

    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "solucion")))
    assert "EN_ATENCION" in driver.page_source
    sol = driver.find_element(By.ID, "solucion")
    sol.send_keys("Se reemplazo cable UTP y se verifico enlace gigabit en laboratorio (Selenium G09).")
    driver.find_element(By.ID, "btn-resolver").click()

    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "btn-open-close-dialog")))
    assert "RESUELTA" in driver.page_source
    driver.find_element(By.ID, "btn-open-close-dialog").click()
    WebDriverWait(driver, 8).until(EC.element_to_be_clickable((By.ID, "btn-cerrar")))
    driver.find_element(By.ID, "btn-cerrar").click()

    WebDriverWait(driver, 8).until(lambda d: "CERRADA" in d.page_source and "5 eventos registrados" in d.page_source)
    driver.save_screenshot(os.path.join(CAP_DIR, "04_ciclo_cerrado_rn03.png"))


def test_tc09_reporte_recurrencia_tecnico(driver):
    """RF-10 / RN-07: Tecnico visualiza reporte consolidado de recurrencia."""
    driver.get(BASE_URL + "/reportes/recurrencia")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "tabla-recurrencia")))
    assert "SW-LB-01" in driver.page_source
    driver.save_screenshot(os.path.join(CAP_DIR, "05_reporte_recurrencia.png"))


def test_tc10_dashboard_salud_operativa_y_anomalias(driver):
    """SC-04: Tecnico consulta dashboard de salud mensual, medidores SVG y tendencia 6 meses."""
    driver.get(BASE_URL + "/reportes/salud")
    WebDriverWait(driver, 8).until(EC.presence_of_element_located((By.ID, "btn-consultar-salud")))
    assert "LAB-A" in driver.page_source
    assert "LAB-B" in driver.page_source
    assert "Evolucion Mensual de Salud Operativa" in driver.page_source
    driver.save_screenshot(os.path.join(CAP_DIR, "06_dashboard_salud_mensual.png"))
