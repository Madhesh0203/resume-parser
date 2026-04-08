param(
    [switch]$ForceRestart
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"
$runtimeDir = Join-Path $root ".runtime"
$logDir = Join-Path $root "runtime-logs"

$backendPython = Join-Path $backendDir ".venv\Scripts\python.exe"
$frontendVite = Join-Path $frontendDir "node_modules\.bin\vite.cmd"

$backendPidFile = Join-Path $runtimeDir "backend.pid"
$frontendPidFile = Join-Path $runtimeDir "frontend.pid"

$backendLog = Join-Path $logDir "backend.log"
$backendErr = Join-Path $logDir "backend.err.log"
$frontendLog = Join-Path $logDir "frontend.log"
$frontendErr = Join-Path $logDir "frontend.err.log"

function Ensure-Directory {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        New-Item -ItemType Directory -Path $Path | Out-Null
    }
}

function Stop-PortProcess {
    param([int]$Port)

    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if (-not $connections) {
        return
    }

    $processIds = $connections | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($processId in $processIds) {
        try {
            Stop-Process -Id $processId -Force -ErrorAction Stop
            Write-Host "Stopped existing process on port $Port (PID $processId)."
        } catch {
            Write-Warning "Could not stop process $processId on port ${Port}: $($_.Exception.Message)"
        }
    }
}

function Wait-ForUrl {
    param(
        [string]$Url,
        [int]$Retries = 30
    )

    for ($attempt = 0; $attempt -lt $Retries; $attempt++) {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            return $response.StatusCode
        } catch {
            Start-Sleep -Seconds 1
        }
    }

    return $null
}

if (-not (Test-Path -LiteralPath $backendPython)) {
    throw "Backend virtual environment not found. Run the backend setup in README first."
}

if (-not (Test-Path -LiteralPath $frontendVite)) {
    throw "Frontend dependencies not found. Run npm install in the frontend folder first."
}

Ensure-Directory -Path $runtimeDir
Ensure-Directory -Path $logDir

if ($ForceRestart) {
    Stop-PortProcess -Port 8000
    Stop-PortProcess -Port 5173
}

$backendRunning = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
$frontendRunning = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue

if (-not $backendRunning) {
    $backendProcess = Start-Process `
        -FilePath $backendPython `
        -ArgumentList "-m", "uvicorn", "main:app", "--reload", "--host", "127.0.0.1", "--port", "8000" `
        -WorkingDirectory $backendDir `
        -RedirectStandardOutput $backendLog `
        -RedirectStandardError $backendErr `
        -PassThru
    $backendProcess.Id | Set-Content -LiteralPath $backendPidFile
    Write-Host "Started backend (PID $($backendProcess.Id))."
} else {
    Write-Host "Backend already running on http://127.0.0.1:8000"
}

if (-not $frontendRunning) {
    $frontendProcess = Start-Process `
        -FilePath $frontendVite `
        -ArgumentList "--host", "127.0.0.1", "--port", "5173" `
        -WorkingDirectory $frontendDir `
        -RedirectStandardOutput $frontendLog `
        -RedirectStandardError $frontendErr `
        -PassThru
    $frontendProcess.Id | Set-Content -LiteralPath $frontendPidFile
    Write-Host "Started frontend (PID $($frontendProcess.Id))."
} else {
    Write-Host "Frontend already running on http://127.0.0.1:5173"
}

$backendStatus = Wait-ForUrl -Url "http://127.0.0.1:8000/health"
$frontendStatus = Wait-ForUrl -Url "http://127.0.0.1:5173"

if ($backendStatus -eq 200) {
    Write-Host "Backend ready at http://127.0.0.1:8000"
} else {
    Write-Warning "Backend did not become ready. Check $backendErr"
}

if ($frontendStatus -eq 200) {
    Write-Host "Frontend ready at http://127.0.0.1:5173"
} else {
    Write-Warning "Frontend did not become ready. Check $frontendErr"
}

Write-Host ""
Write-Host "Logs:"
Write-Host "  $backendLog"
Write-Host "  $backendErr"
Write-Host "  $frontendLog"
Write-Host "  $frontendErr"
