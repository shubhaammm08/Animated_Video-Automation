# puppet-stage setup check for Windows 10/11 (PowerShell 5.1 or 7).
#
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1            # check only, changes nothing
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1 -Install   # make the venv, install edge-tts + faster-whisper
#
# The venv lives OUTSIDE the skill folder, so updating or re-zipping the skill never touches it:
#   %LOCALAPPDATA%\puppet-stage\venv
# Packages: edge-tts (~5 MB) and faster-whisper (~250 MB with its libraries); in engine\ npm install (playwright-core, ~10 MB).
# Chromium (~150 MB) is installed only when no Chrome or Chromium is found.
# Whisper MODELS are NOT downloaded here: the skill asks before any model download (large-v3 is ~3 GB).

param(
    [switch]$Install,
    [string]$VenvDir = (Join-Path $env:LOCALAPPDATA 'puppet-stage\venv')
)

$ErrorActionPreference = 'Continue'
$rows = New-Object System.Collections.Generic.List[object]
function Add-Row($name, $ok, $detail, $fix) {
    $rows.Add([pscustomobject]@{ Item = $name; Status = $(if ($ok) { 'READY' } else { 'MISSING' }); Detail = $detail; Fix = $fix })
}

# --- Node.js (the render engine needs 18+) ---
$node = Get-Command node -ErrorAction SilentlyContinue
if ($node) {
    $v = (& node --version) -replace '^v', ''
    $major = [int]($v.Split('.')[0])
    Add-Row 'Node.js 18+' ($major -ge 18) "v$v" 'winget install OpenJS.NodeJS.LTS'
} else { Add-Row 'Node.js 18+' $false 'not found' 'winget install OpenJS.NodeJS.LTS' }

# --- Playwright (the renderer drives Chrome through it) + a Chrome to drive ---
$skillDir = Split-Path -Parent $PSScriptRoot
$engineDir = Join-Path $skillDir 'engine'
function Find-PlaywrightCore {
    # same search order as engine\render.mjs: the env var, engine\node_modules, then the global npm root
    $nm = @($env:PUPPET_STAGE_NODE_MODULES, (Join-Path $engineDir 'node_modules'))
    $g = (& npm root -g 2>$null); if ($g) { $nm += $g }
    foreach ($m in ($nm | Where-Object { $_ })) {
        foreach ($pkg in 'playwright-core', 'playwright') { if (Test-Path (Join-Path $m "$pkg\package.json")) { return (Join-Path $m $pkg) } }
    }
    return $null
}
function Find-Chrome {
    $c = @($env:PUPPET_STAGE_CHROME, 'C:\Program Files\Google\Chrome\Application\chrome.exe', 'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
           (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe')) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    if (-not $c) { $c = Get-ChildItem (Join-Path $env:LOCALAPPDATA 'ms-playwright') -Recurse -Filter chrome.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
    return $c
}
$found = $null
if ($node) {
    $found = Find-PlaywrightCore
    if (-not $found -and $Install -and (Test-Path (Join-Path $engineDir 'package.json'))) {
        Write-Host 'Installing the engine packages (npm install in engine\: playwright-core, about 10 MB, no browser) ...'
        Push-Location $engineDir; & npm install --no-audit --no-fund --silent | Out-Null; Pop-Location
        $found = Find-PlaywrightCore
    }
    Add-Row 'Playwright (renderer)' ([bool]$found) $(if ($found) { $found } else { 'not found' }) 'setup.ps1 -Install (runs npm install in engine\), or set PUPPET_STAGE_NODE_MODULES'
}
$chrome = Find-Chrome
if (-not $chrome -and $Install -and $found) {
    # only when there is no Chrome or Chromium at all (about 150 MB download)
    Write-Host 'No Chrome found: installing Chromium for Playwright (about 150 MB) ...'
    Push-Location $engineDir; & npx playwright-core install chromium; Pop-Location
    $chrome = Find-Chrome
}
Add-Row 'Chrome for rendering' ([bool]$chrome) $(if ($chrome) { $chrome } else { 'not found' }) 'install Google Chrome, or: setup.ps1 -Install (runs npx playwright-core install chromium)'

# --- ffmpeg + ffprobe ---
foreach ($tool in 'ffmpeg', 'ffprobe') {
    $c = Get-Command $tool -ErrorAction SilentlyContinue
    if ($c) {
        $first = (& $tool -hide_banner -version 2>$null | Select-Object -First 1)
        Add-Row $tool $true $first 'winget install Gyan.FFmpeg'
    } else { Add-Row $tool $false 'not found' 'winget install Gyan.FFmpeg' }
}

# --- a system Python 3.9+ to build the venv from ---
$sysPy = $null
foreach ($cand in @(@('py', '-3'), @('python'), @('python3'))) {
    $exe = Get-Command $cand[0] -ErrorAction SilentlyContinue
    if (-not $exe) { continue }
    $args2 = @(); if ($cand.Count -gt 1) { $args2 = $cand[1..($cand.Count - 1)] }
    $ver = & $cand[0] @args2 -c "import sys;print('%d.%d' % sys.version_info[:2])" 2>$null
    if ($LASTEXITCODE -eq 0 -and $ver) {
        $p = [version]$ver
        if ($p -ge [version]'3.9') { $sysPy = @{ exe = $cand[0]; args = $args2; ver = $ver }; break }
    }
}
if ($sysPy) { Add-Row 'Python 3.9+' $true ("{0} {1}" -f $sysPy.exe, $sysPy.ver) 'winget install Python.Python.3.12' }
else { Add-Row 'Python 3.9+' $false 'not found' 'winget install Python.Python.3.12' }

# --- the venv and its packages ---
$venvPy = Join-Path $VenvDir 'Scripts\python.exe'
if ($Install -and $sysPy -and -not (Test-Path $venvPy)) {
    Write-Host "Creating venv at $VenvDir ..."
    New-Item -ItemType Directory -Force (Split-Path $VenvDir) | Out-Null
    & $sysPy.exe @($sysPy.args) -m venv $VenvDir
}
if ($Install -and (Test-Path $venvPy)) {
    Write-Host 'Installing edge-tts and faster-whisper into the venv (about 250 MB) ...'
    & $venvPy -m pip install --upgrade pip --quiet
    & $venvPy -m pip install --upgrade 'edge-tts>=7.0' 'faster-whisper>=1.1' --quiet
}

if (Test-Path $venvPy) {
    Add-Row 'venv' $true $VenvDir ''
    foreach ($mod in @(@('edge_tts', 'edge-tts (free test voice)'), @('faster_whisper', 'faster-whisper (word timing)'))) {
        $out = & $venvPy -I -c "import $($mod[0]) as m;print(getattr(m,'__version__','ok'))" 2>$null
        Add-Row $mod[1] ($LASTEXITCODE -eq 0) $(if ($LASTEXITCODE -eq 0) { "v$out" } else { 'not installed' }) 'setup.ps1 -Install'
    }
} else {
    Add-Row 'venv' $false "$VenvDir (not created)" 'setup.ps1 -Install'
}

# --- whisper models already on disk (nothing is downloaded here) ---
$hub = Join-Path $env:USERPROFILE '.cache\huggingface\hub'
$models = @()
if (Test-Path $hub) {
    $models = Get-ChildItem $hub -Directory -Filter 'models--*whisper*' -ErrorAction SilentlyContinue |
        ForEach-Object { ($_.Name -replace '^models--', '') -replace '--', '/' }
}
$hasUrdu = $models | Where-Object { $_ -match 'large-v3|whisper-medium$|faster-whisper-medium$' -and $_ -notmatch '\.en$' }
Add-Row 'Whisper model for Urdu/Hindi' ([bool]$hasUrdu) $(if ($models) { ($models -join ', ') } else { 'none cached' }) 'ask the user first: large-v3-turbo ~1.6 GB, large-v3 ~3 GB, medium ~1.5 GB'

$rows | Format-Table -AutoSize -Wrap | Out-String -Width 220 | Write-Host
Write-Host "Venv python: $venvPy"
Write-Host 'Run scripts as:  & "<venv python>" -I -X utf8 scripts\<name>.py ...'
$missing = @($rows | Where-Object { $_.Status -eq 'MISSING' -and $_.Item -ne 'Whisper model for Urdu/Hindi' })
if ($missing.Count -eq 0) { Write-Host 'ALL READY'; exit 0 } else { Write-Host ("MISSING: " + (($missing | ForEach-Object Item) -join ', ')); exit 1 }
