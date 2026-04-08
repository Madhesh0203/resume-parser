$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$runtimeDir = Join-Path $root ".runtime"

$backendPidFile = Join-Path $runtimeDir "backend.pid"
$frontendPidFile = Join-Path $runtimeDir "frontend.pid"

function Stop-TrackedProcess {
    param(
        [string]$PidFile,
        [string]$Name
    )

    if (-not (Test-Path -LiteralPath $PidFile)) {
        Write-Host "$Name PID file not found."
        return
    }

    $processId = Get-Content -LiteralPath $PidFile | Select-Object -First 1
    if (-not $processId) {
        Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
        Write-Host "$Name PID file was empty."
        return
    }

    try {
        Stop-Process -Id ([int]$processId) -Force -ErrorAction Stop
        Write-Host "Stopped $Name (PID $processId)."
    } catch {
        Write-Warning "Could not stop $Name (PID $processId): $($_.Exception.Message)"
    }

    Remove-Item -LiteralPath $PidFile -Force -ErrorAction SilentlyContinue
}

Stop-TrackedProcess -PidFile $backendPidFile -Name "backend"
Stop-TrackedProcess -PidFile $frontendPidFile -Name "frontend"
