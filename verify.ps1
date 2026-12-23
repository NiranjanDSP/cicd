<#
.SYNOPSIS
    Verifies EquipPulse container status, backend health, database connectivity, and frontend availability.
#>
$ErrorActionPreference = "Stop"

Write-Host "=== EquipPulse Verification ===" -ForegroundColor Cyan

Write-Host "`n[1/4] Checking Docker containers..." -ForegroundColor Yellow
docker compose ps

Write-Host "`n[2/4] Checking Backend /health..." -ForegroundColor Yellow
$health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 10
$health | ConvertTo-Json -Compress

if ($health.status -ne "healthy" -or $health.database -ne "connected") {
    Write-Error "Backend or Database health check failed!"
    exit 1
}

Write-Host "`n[3/4] Checking Frontend (http://localhost:8080)..." -ForegroundColor Yellow
$fe = Invoke-WebRequest -Uri "http://localhost:8080" -UseBasicParsing -TimeoutSec 10
Write-Host "Frontend HTTP Status: $($fe.StatusCode)" -ForegroundColor Green

Write-Host "`n[4/4] Checking Swagger Docs (http://localhost:8000/docs)..." -ForegroundColor Yellow
$docs = Invoke-WebRequest -Uri "http://localhost:8000/docs" -UseBasicParsing -TimeoutSec 10
Write-Host "Swagger UI HTTP Status: $($docs.StatusCode)" -ForegroundColor Green

Write-Host "`nAll EquipPulse checks passed!" -ForegroundColor Green
