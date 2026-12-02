<#
.SYNOPSIS
    Ejecuta SIGIT-Lab localmente usando JDK 17 (requerido por Spring Boot 3.2.5).
#>
$ErrorActionPreference = "Stop"

$Jdk17 = "C:\Program Files\Java\jdk-17"
if (Test-Path $Jdk17) {
    $env:JAVA_HOME = $Jdk17
    $env:Path = "$Jdk17\bin;$env:Path"
}

$JarPath = Join-Path $PSScriptRoot "target\sigit-lab-1.0.0.jar"
if (Test-Path $JarPath) {
    Write-Host "Iniciando SIGIT-Lab en http://localhost:8080 (H2 archivo en .\data\sigitlab)..."
    Set-Location $PSScriptRoot
    & "$Jdk17\bin\java.exe" -jar "$JarPath"
} else {
    $MvnCmd = "C:\Program Files\NetBeans-19\netbeans\java\maven\bin\mvn.cmd"
    if (Test-Path $MvnCmd) {
        Set-Location $PSScriptRoot
        & $MvnCmd spring-boot:run
    } else {
        mvn spring-boot:run
    }
}
