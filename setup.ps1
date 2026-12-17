<#
VideoLeaf setup script (Windows PowerShell 5.1 or PowerShell 7).

    .\setup.ps1                  create .venv, install deps, Chromium and models
    .\setup.ps1 -SkipBrowser     do not download the Playwright Chromium browser
    .\setup.ps1 -SkipModels      do not download FFmpeg / whisper / llama / models
    .\setup.ps1 -Python C:\Path\python.exe

The script is ASCII-only so it runs under Windows PowerShell 5.1 with any
system code page. Every path is quoted, so directories containing spaces or
non-ASCII characters are supported.
#>
[CmdletBinding()]
param(
    [switch]$SkipModels,
    [switch]$SkipBrowser,
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $Root
$Venv = Join-Path $Root ".venv"
$VenvPython = Join-Path $Venv "Scripts\python.exe"

function Write-Step([string]$Text) {
    Write-Host ""
    Write-Host "==> $Text" -ForegroundColor Cyan
}

function Invoke-Checked([string]$Exe, [string[]]$Arguments) {
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed (exit $LASTEXITCODE): $Exe $($Arguments -join ' ')"
    }
}

function Test-Python([string]$Exe, [string[]]$Prefix) {
    try {
        $all = @($Prefix) + @("-c", "import sys;sys.exit(0 if sys.version_info>=(3,11) else 1)")
        & $Exe @all *> $null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

Write-Host "VideoLeaf setup" -ForegroundColor Green
Write-Host "Project directory: $Root"
Write-Host "Windows: $([System.Environment]::OSVersion.VersionString)  (64-bit: $([Environment]::Is64BitOperatingSystem))"

if (-not [Environment]::Is64BitOperatingSystem) {
    throw "VideoLeaf needs 64-bit Windows 10 (build 19041 or newer) or Windows 11. The bundled whisper.cpp / llama.cpp runtimes are x64 only."
}

# --- 1. Find a suitable Python (3.11+, 3.14 recommended) -------------------
Write-Step "Looking for Python"
$pyExe = $null
$pyPrefix = @()
if ($Python -ne "") {
    if (-not (Test-Path -LiteralPath $Python)) { throw "Python not found at: $Python" }
    if (-not (Test-Python $Python @())) { throw "Python at $Python is not 3.11+ (or cannot be executed)." }
    $pyExe = $Python
} else {
    $candidates = @(
        @("py", "-3.14"),
        @("py", "-3.13"),
        @("py", "-3.12"),
        @("py", "-3.11"),

        @("python", ""),
        @("python3", "")
    )
    foreach ($candidate in $candidates) {
        $exe = $candidate[0]
        $prefix = @()
        if ($candidate.Count -gt 1 -and $candidate[1] -ne "") { $prefix = @($candidate[1]) }
        $cmd = Get-Command $exe -ErrorAction SilentlyContinue
        if ($null -eq $cmd) { continue }
        if (Test-Python $exe $prefix) {
            $pyExe = $exe
            $pyPrefix = $prefix
            break
        }
    }
}
if ($null -eq $pyExe) {
    throw "No Python 3.11+ found. Install Python 3.14 x64 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then re-run setup.ps1."
}
$versionText = (& $pyExe @($pyPrefix + @("-c", "import sys;print('.'.join(map(str,sys.version_info[:3])))"))).Trim()
Write-Host "Using Python $versionText ($pyExe $($pyPrefix -join ' '))"
if (-not $versionText.StartsWith("3.14")) {
    Write-Host "Note: requirements.txt is tested with Python 3.14; other 3.11+ versions may work but are not validated." -ForegroundColor Yellow
}

# --- 2. Create the virtual environment --------------------------------------
Write-Step "Creating virtual environment (.venv)"
if (-not (Test-Path -LiteralPath $VenvPython)) {
    $venvArgs = @($pyPrefix) + @("-m", "venv", $Venv)
    Invoke-Checked $pyExe $venvArgs
    if (-not (Test-Path -LiteralPath $VenvPython)) { throw "Virtual environment creation failed: $VenvPython not found." }
    Write-Host "Created $Venv"
} else {
    Write-Host "Reusing existing virtual environment."
}

# --- 3. Install dependencies ------------------------------------------------
Write-Step "Installing Python dependencies"
Invoke-Checked $VenvPython @("-m", "pip", "install", "--upgrade", "pip")
Invoke-Checked $VenvPython @("-m", "pip", "install", "-r", (Join-Path $Root "requirements.txt"))

# --- 4. Playwright Chromium (browser assistant / screenshots) ---------------
if (-not $SkipBrowser) {
    Write-Step "Installing Playwright Chromium"
    Invoke-Checked $VenvPython @("-m", "playwright", "install", "chromium")
} else {
    Write-Host "Skipping Playwright Chromium (-SkipBrowser)."
}

# --- 5. Data directories ----------------------------------------------------
Write-Step "Creating data directories"
foreach ($dir in @("library", "runtime")) {
    $path = Join-Path $Root $dir
    if (-not (Test-Path -LiteralPath $path)) { New-Item -ItemType Directory -Path $path | Out-Null }
}

# --- 6. Runtime and local models -------------------------------------------
if (-not $SkipModels) {
    Write-Step "Downloading FFmpeg, whisper.cpp, llama.cpp and local models (~2.2 GB)"
    Invoke-Checked $VenvPython @((Join-Path $Root "download_models.py"))
} else {
    Write-Host "Skipping model download (-SkipModels). Run download_models.py later."
}

# --- 7. Environment summary -------------------------------------------------
Write-Step "Environment summary"
$edgeCandidates = @()
if (${env:ProgramFiles(x86)}) { $edgeCandidates += (Join-Path ${env:ProgramFiles(x86)} "Microsoft\Edge\Application\msedge.exe") }
if ($env:ProgramFiles) { $edgeCandidates += (Join-Path $env:ProgramFiles "Microsoft\Edge\Application\msedge.exe") }
$edge = $edgeCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if ($edge) { Write-Host "Microsoft Edge: found" } else { Write-Host "Microsoft Edge: NOT found (VideoLeaf will fall back to the default browser)" -ForegroundColor Yellow }
$ocr = Test-Path -LiteralPath (Join-Path $env:WINDIR "System32\WinMetadata\Windows.Media.winmd")
if ($ocr) { Write-Host "Windows OCR (Windows.Media.Ocr): available" } else { Write-Host "Windows OCR metadata not found; OCR will fall back to notes-only" -ForegroundColor Yellow }
if (-not $SkipModels) {
    & $VenvPython (Join-Path $Root "download_models.py") --check
    if ($LASTEXITCODE -ne 0) { throw "Runtime verification failed. Re-run download_models.py." }
}

Write-Host ""
Write-Host "Setup finished." -ForegroundColor Green
Write-Host "Start the app with:  start.bat"
Write-Host "Or launch the launcher build:  powershell -ExecutionPolicy Bypass -File .\build.ps1"
