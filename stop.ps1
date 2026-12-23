<#
.SYNOPSIS
    Stops the EquipPulse Docker Compose stack while preserving persistent database volume.
#>
$ErrorActionPreference = "Stop"

Write-Host "Stopping EquipPulse containers (preserving database volume)..." -ForegroundColor Cyan
docker compose down
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to stop EquipPulse containers."
    exit 1
}
Write-Host "EquipPulse stopped cleanly." -ForegroundColor Green
