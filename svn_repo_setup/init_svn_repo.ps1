<#
.SYNOPSIS
    Inicializa el repositorio portable Apache Subversion (SVN) para SIGIT-Lab (Guia 05).
.DESCRIPTION
    Requiere TortoiseSVN (con "command line client tools") o Apache Subversion CLI instalado en PATH.
    Crea el repositorio portable con estructura trunk/branches/tags, importa el proyecto desde .\trunk,
    simula una rama de cambio, un conflicto resuelto, integracion a trunk y etiqueta v0.2.0-entregable2.
#>
$ErrorActionPreference = "Stop"

if (-not (Get-Command svnadmin -ErrorAction SilentlyContinue) -or -not (Get-Command svn -ErrorAction SilentlyContinue)) {
    Write-Error "svn o svnadmin no estan instalados en PATH. Instala TortoiseSVN marcando 'command line client tools'."
    exit 1
}

$BaseDir = Split-Path -Parent $PSScriptRoot
$RepoPath = Join-Path $BaseDir "svn_repo_portable"
$RepoUrl  = "file:///" + ($RepoPath -replace "\\", "/")
$WorkDir  = Join-Path $BaseDir "svn_working_copy"

if (Test-Path $RepoPath) {
    Write-Host "El repositorio ya existe en $RepoPath. Abortando para evitar sobrescritura."
    exit 1
}

Write-Host "[1/6] Creando repositorio SVN portable en $RepoPath..."
svnadmin create "$RepoPath"

Write-Host "[2/6] Creando estructura obligatoria trunk, branches, tags (r1)..."
svn mkdir "$RepoUrl/trunk" "$RepoUrl/branches" "$RepoUrl/tags" -m "[G05][CONFIGURACION] Estructura inicial trunk, branches y tags"

Write-Host "[3/6] Importando codigo fuente base de SIGIT-Lab a trunk (r2)..."
$TrunkSrc = Join-Path $BaseDir "trunk"
svn import "$TrunkSrc" "$RepoUrl/trunk" -m "[RF-01..10][DESARROLLO] Importacion inicial Spring Boot SIGIT-Lab Entregable 2" --no-ignore

Write-Host "[4/6] Creando working copy en $WorkDir..."
svn checkout "$RepoUrl/trunk" "$WorkDir"

Write-Host "[5/6] Creando etiqueta de corte Entregable 2 (tags/v0.2.0-entregable2)..."
svn copy "$RepoUrl/trunk" "$RepoUrl/tags/v0.2.0-entregable2" -m "[G05][CONFIGURACION] Etiqueta de corte Segundo Entregable"

Write-Host "[6/6] Generando respaldo portable (svnadmin dump)..."
$DumpFile = Join-Path $BaseDir "svn_repo_setup\sigitlab_svn_dump.dump"
svnadmin dump "$RepoPath" > "$DumpFile"

Write-Host "LISTO. Repositorio SVN portable creado en: $RepoPath"
Write-Host "Dump portable generado en: $DumpFile"
svn log -v "$RepoUrl"
