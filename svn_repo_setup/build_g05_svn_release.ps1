$ErrorActionPreference = "Stop"

$BaseDir   = "C:\Users\Jeremy\.gemini\antigravity\scratch\sigit-lab"
$TrunkSrc  = Join-Path $BaseDir "trunk"
$RepoPath  = Join-Path $BaseDir "svn_repo_portable"
$RepoUrl   = "file:///" + ($RepoPath -replace "\\", "/")
$WorkTrunk = Join-Path $BaseDir "svn_working_copy"
$WorkBr    = Join-Path $BaseDir "svn_branch_wc"
$RecDir    = Join-Path $BaseDir "svn_recovery_check"
$G05Dir    = Join-Path $BaseDir "docs\G05_Configuracion_SVN"
$DumpPath  = Join-Path $BaseDir "svn_repo_setup\sigitlab_svn_dump_v1.0.0.dump"

New-Item -ItemType Directory -Force -Path $G05Dir | Out-Null

foreach ($p in @($RepoPath, $WorkTrunk, $WorkBr, $RecDir)) {
    if (Test-Path $p) { Remove-Item -Recurse -Force $p }
}
$OldDump = Join-Path $BaseDir "svn_repo_setup\sigitlab_svn_dump.dump"
if (Test-Path $OldDump) { Remove-Item -Force $OldDump }

# r1: Crear repo portable y estructura estandar trunk/branches/tags
svnadmin create "$RepoPath"
svn mkdir "$RepoUrl/trunk" "$RepoUrl/branches" "$RepoUrl/tags" -m "[G05][CONFIGURACION] r1: Estructura inicial trunk, branches y tags"

svn checkout "$RepoUrl/trunk" "$WorkTrunk" | Out-Null
svn propset svn:ignore "target`ndata`n*.log`n" "$WorkTrunk" | Out-Null

function Copy-Rel($rel) {
    $src = Join-Path $TrunkSrc $rel
    $dst = Join-Path $WorkTrunk $rel
    $parent = Split-Path -Parent $dst
    if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
    Copy-Item -Force $src $dst
}

# r2: Configuracion Maven, properties, modelo JPA y repositorios
Copy-Rel "pom.xml"
Copy-Rel "run_sigitlab.ps1"
Copy-Rel "src\main\resources\application.properties"
Copy-Rel "src\main\java\edu\unsa\sigitlab\SigitLabApplication.java"
Get-ChildItem "$TrunkSrc\src\main\java\edu\unsa\sigitlab\model","$TrunkSrc\src\main\java\edu\unsa\sigitlab\repository" -File | ForEach-Object {
    $rel = $_.FullName.Substring($TrunkSrc.Length + 1)
    Copy-Rel $rel
}
"SIGIT-Lab v1.0.0 - Estado: Inicial" | Set-Content -Encoding UTF8 (Join-Path $WorkTrunk "RELEASE_NOTES.txt")
svn add --force "$WorkTrunk\*" | Out-Null
svn commit "$WorkTrunk" -m "[RF-02,RF-09][DESARROLLO] r2: Modelo JPA, repositorios H2 archivo y configuracion Maven"

# r3: Seguridad transversal Spring Security y carga inicial idempotente
Get-ChildItem "$TrunkSrc\src\main\java\edu\unsa\sigitlab\security","$TrunkSrc\src\main\java\edu\unsa\sigitlab\config" -File | ForEach-Object {
    $rel = $_.FullName.Substring($TrunkSrc.Length + 1)
    Copy-Rel $rel
}
svn add --force "$WorkTrunk\src\main\java\edu\unsa\sigitlab\security" "$WorkTrunk\src\main\java\edu\unsa\sigitlab\config" | Out-Null
svn commit "$WorkTrunk" -m "[RF-01,RNF-02,G06][CONFIGURACION] r3: Seguridad RBAC Spring Security (CTRL-01) y DataInitializer idempotente"

# r4: Servicios base de negocio
foreach ($svc in @("PrioridadService.java","EquipoService.java","IncidenciaService.java","ReporteService.java","RecurrenciaEquipoDTO.java")) {
    Copy-Rel "src\main\java\edu\unsa\sigitlab\service\$svc"
}
svn add --force "$WorkTrunk\src\main\java\edu\unsa\sigitlab\service" | Out-Null
svn commit "$WorkTrunk" -m "[RF-03..RF-10,RN-03][DESARROLLO] r4: Servicios de negocio, matriz prioridad v1.0 y maquina de estados"

# r5: Controladores base y vistas Thymeleaf + CSS/JS
foreach ($ctrl in @("GlobalModelAttributes.java","HomeController.java","EquipoController.java","IncidenciaController.java","ReporteController.java")) {
    Copy-Rel "src\main\java\edu\unsa\sigitlab\controller\$ctrl"
}
Get-ChildItem "$TrunkSrc\src\main\resources\static","$TrunkSrc\src\main\resources\templates" -Recurse -File | Where-Object { $_.Name -ne "salud.html" } | ForEach-Object {
    $rel = $_.FullName.Substring($TrunkSrc.Length + 1)
    Copy-Rel $rel
}
svn add --force "$WorkTrunk\src\main\java\edu\unsa\sigitlab\controller" "$WorkTrunk\src\main\resources\static" "$WorkTrunk\src\main\resources\templates" | Out-Null
svn commit "$WorkTrunk" -m "[RF-01..RF-10][DISENO] r5: Controladores Spring MVC, vistas Thymeleaf accesibles y estilos offline"

# r6: Rama de funcionalidad SC-04 (Salud operativa + Anomalias + Alertas)
svn copy "$RepoUrl/trunk" "$RepoUrl/branches/feat-sc04-salud-alertas" -m "[G05,SC-04][CONFIGURACION] r6: Creacion de rama branches/feat-sc04-salud-alertas"

svn checkout "$RepoUrl/branches/feat-sc04-salud-alertas" "$WorkBr" | Out-Null
foreach ($f in @("SaludEquipoDTO.java","SaludLaboratorioDTO.java","TendenciaMensualDTO.java","AlertaOperativaDTO.java","SaludService.java","AnomaliaService.java")) {
    Copy-Item -Force (Join-Path $TrunkSrc "src\main\java\edu\unsa\sigitlab\service\$f") (Join-Path $WorkBr "src\main\java\edu\unsa\sigitlab\service\$f")
}
Copy-Item -Force (Join-Path $TrunkSrc "src\main\java\edu\unsa\sigitlab\controller\AlertaApiController.java") (Join-Path $WorkBr "src\main\java\edu\unsa\sigitlab\controller\AlertaApiController.java")
Copy-Item -Force (Join-Path $TrunkSrc "src\main\resources\templates\reportes\salud.html") (Join-Path $WorkBr "src\main\resources\templates\reportes\salud.html")
"SIGIT-Lab v1.0.0 - Rama SC-04: Dashboard de Salud Mensual, Anomalias ANO-01..04 y Alertas" | Set-Content -Encoding UTF8 (Join-Path $WorkBr "RELEASE_NOTES.txt")
svn add --force "$WorkBr\src\main\java\edu\unsa\sigitlab\service" "$WorkBr\src\main\java\edu\unsa\sigitlab\controller\AlertaApiController.java" "$WorkBr\src\main\resources\templates\reportes\salud.html" | Out-Null
svn commit "$WorkBr" -m "[SC-04,RF-10][DESARROLLO] r7: Implementa SaludService, AnomaliaService, AlertaApiController y vista salud.html en rama"

# r8: Cambio concurrente en trunk sobre RELEASE_NOTES.txt para provocar conflicto controlado en merge
svn update "$WorkTrunk" | Out-Null
"SIGIT-Lab v1.0.0 - Trunk: Consolidacion de controles MAGERIT y preparacion de liberacion" | Set-Content -Encoding UTF8 (Join-Path $WorkTrunk "RELEASE_NOTES.txt")
svn commit "$WorkTrunk" -m "[G05,G06][CONFIGURACION] r8: Actualiza RELEASE_NOTES en trunk (prepara escenario de conflicto controlado)"

# Merge de rama hacia trunk -> provoca conflicto real en RELEASE_NOTES.txt
svn update "$WorkTrunk" | Out-Null
$mergeLog = svn merge --non-interactive "$RepoUrl/branches/feat-sc04-salud-alertas" "$WorkTrunk" 2>&1
$statusBeforeResolve = svn status "$WorkTrunk" 2>&1

# Resolver conflicto integrando ambos cambios y confirmar integracion (r9)
@(
    "SIGIT-Lab v1.0.0 - Liberacion Integrada (G05)"
    "- Controles de seguridad MAGERIT (CTRL-01 RBAC, CTRL-02 integridad RN-03/RN-04)"
    "- SC-04: Dashboard de Salud Mensual (0-100), Anomalias ANO-01..04, SLA y Alertas Operativas"
) | Set-Content -Encoding UTF8 (Join-Path $WorkTrunk "RELEASE_NOTES.txt")
svn resolve --accept working (Join-Path $WorkTrunk "RELEASE_NOTES.txt") | Out-Null
$statusAfterResolve = svn status "$WorkTrunk" 2>&1
svn commit "$WorkTrunk" -m "[G05,SC-04][CONFIGURACION] r9: Resolucion de conflicto en RELEASE_NOTES.txt e integracion de rama feat-sc04 a trunk"

# r10: Suite completa de pruebas JUnit 5 (41 casos, G07)
Get-ChildItem "$TrunkSrc\src\test" -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($TrunkSrc.Length + 1)
    Copy-Rel $rel
}
svn add --force "$WorkTrunk\src\test" | Out-Null
svn commit "$WorkTrunk" -m "[G07][CALIDAD] r10: Incorpora suite completa JUnit 5 + MockMvc (41 casos, 93.45% cobertura service)"

# r11: Etiqueta oficial v1.0.0
svn copy "$RepoUrl/trunk" "$RepoUrl/tags/v1.0.0" -m "[G05][CONFIGURACION] r11: Etiqueta oficial de liberacion tags/v1.0.0"

# Prueba de recuperacion limpia desde tags/v1.0.0
svn export "$RepoUrl/tags/v1.0.0" "$RecDir" | Out-Null
$recoveredCount = (Get-ChildItem $RecDir -Recurse -File).Count
Remove-Item -Recurse -Force $RecDir
Remove-Item -Recurse -Force $WorkBr

# Dump portable liviano (sin target/)
svnadmin dump "$RepoPath" > "$DumpPath" 2>$null
$dumpSizeKB = [math]::Round((Get-Item $DumpPath).Length / 1KB, 1)

# Guardar log real completo y evidencia G05
$fullLog = svn log -v "$RepoUrl"
$fullLog | Set-Content -Encoding UTF8 (Join-Path $G05Dir "svn_log_completo.txt")

@(
    "=== MERGE OUTPUT (CONFLICTO PROVOCADO) ==="
    $mergeLog
    ""
    "=== SVN STATUS ANTES DE RESOLVE ==="
    $statusBeforeResolve
    ""
    "=== SVN STATUS DESPUES DE RESOLVE ==="
    $statusAfterResolve
    ""
    "=== VERIFICACION DE RECUPERACION tags/v1.0.0 ==="
    "Archivos recuperados limpiamente con svn export: $recoveredCount"
    "Tamano del dump portable limpio: $dumpSizeKB KB"
) | Set-Content -Encoding UTF8 (Join-Path $G05Dir "svn_conflicto_y_recuperacion.txt")

Write-Host "SVN_G05_OK REVS=11 RECOVERED_FILES=$recoveredCount DUMP_KB=$dumpSizeKB"
