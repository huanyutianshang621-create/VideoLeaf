<#
Build the small Windows launchers from Launcher.cs without Visual Studio:

    .\build.ps1

Outputs (next to app.py, where they look for .venv and app.py):
    VideoLeaf.exe          starts the app in an Edge/Chrome app window
    VideoLeafBrowser.exe   starts the app with a dedicated browser profile (--browser)

Uses the C# compiler that ships with .NET Framework 4.x on Windows 10/11.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $Root
$Source = Join-Path $Root "Launcher.cs"
if (-not (Test-Path -LiteralPath $Source)) { throw "Launcher.cs not found next to build.ps1." }

$cscCandidates = @(
    (Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"),
    (Join-Path $env:WINDIR "Microsoft.NET\Framework\v4.0.30319\csc.exe")
)
$csc = $cscCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $csc) {
    throw "csc.exe (.NET Framework 4.x) was not found. Install the .NET Framework 4.x Developer Pack or build on Windows 10/11 with the built-in compiler."
}
Write-Host "Compiler: $csc"

function Build-Launcher([string]$OutputName) {
    $out = Join-Path $Root $OutputName
    & $csc /nologo /target:winexe /optimize+ "/r:System.Windows.Forms.dll" "/out:$out" $Source
    if ($LASTEXITCODE -ne 0) { throw "Compiling $OutputName failed (exit $LASTEXITCODE)." }
    if (-not (Test-Path -LiteralPath $out)) { throw "Compiler did not produce $out." }
    $size = (Get-Item -LiteralPath $out).Length
    Write-Host ("Built {0} ({1} bytes)" -f $OutputName, $size)
    return $out
}

Build-Launcher "VideoLeaf.exe" | Out-Null
Build-Launcher "VideoLeafBrowser.exe" | Out-Null
Write-Host ""
Write-Host "Launchers built in $Root. Run VideoLeaf.exe after setup.ps1 has prepared .venv and runtime."
