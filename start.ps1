<#
.SYNOPSIS
    Starts the EquipPulse application stack using Docker Compose on Windows 11.
#>
$ErrorActionPreference = "Stop"

Write-Host "Starting EquipPulse via Docker Compose..." -ForegroundColor Cyan
docker compose up -d --build
if ($LASTEXITCODE -ne 0) {
    Write-Error "Docker Compose failed to start. Ensure Docker Desktop is running with Linux containers."
    exit 1
}

Write-Host "Waiting for services to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
.\verify.ps1
