# Zips the skill into ...\skill\puppet.zip (top folder puppet/, the skill's name) with forward-slash entry names
# (opens on Windows, Mac and Linux). The working folder may have another name (puppet-stage); the ZIP always says puppet.
#   powershell -ExecutionPolicy Bypass -File scripts\package.ps1 [-Out <zip path>]
# Left out: venvs, caches, node_modules, render outputs (out\ folders, videos), logs, any music file (music is never
# shipped), any Mixkit or local-only file, READY notes, and sibling work copies (only assets, engine, library,
# references and scripts are packed). Kept: the CC0 sounds (assets\sfx, assets\indian), engine\fonts with their OFL
# texts, the example plans and the small stills in engine\examples\stills.
param([string]$Out = '')

$skill = Split-Path -Parent $PSScriptRoot
if (-not $Out) { $Out = Join-Path (Split-Path -Parent $skill) 'puppet.zip' }

$py = $null
foreach ($cand in @(@('py', '-3'), @('python'), @('python3'))) {
    if (Get-Command $cand[0] -ErrorAction SilentlyContinue) { $py = $cand; break }
}
if (-not $py) { Write-Error 'Python 3 not found (needed to write the zip)'; exit 1 }

$code = @'
import os, sys, zipfile
skill, out = sys.argv[1], sys.argv[2]
root_name = "puppet"  # the skill's name (SKILL.md name:), whatever the working folder is called
skip_dirs = {".venv", "venv", "__pycache__", "node_modules", ".git", "out", "renders", "cache", ".cache", "sound-effects-cache", "_tests", "tmp"}
skip_ext = {".mp4", ".mov", ".mkv", ".webm", ".log", ".pyc", ".zip", ".m4a", ".aac"}
music_ext = {".mp3", ".wav", ".flac"}
keep_top = {"assets", "engine", "library", "references", "scripts"}
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for dp, dns, fns in os.walk(skill):
        # top level: only the skill's own folders (a sibling work copy such as engine-myth\ is not part of this skill)
        dns[:] = sorted(d for d in dns if d not in skip_dirs and (dp != skill or d in keep_top))
        rel_dir = os.path.relpath(dp, skill).replace("\\", "/")
        for fn in sorted(fns):
            ext = os.path.splitext(fn)[1].lower()
            if ext in skip_ext or fn in ("Thumbs.db", ".DS_Store", "desktop.ini") or fn.upper().startswith("READY"):
                continue
            # music never ships; sound effects ship only from assets/sfx and assets/indian (CC0, see their CREDITS.txt)
            if ext in music_ext and not rel_dir.startswith(("assets/sfx", "assets/indian")):
                continue
            # never a Mixkit (or other "free but no redistribution") file, nor a local-only file
            if "mixkit" in fn.lower() or "not_shippable" in fn.lower() or "local_only" in fn.lower():
                continue
            # assets/fonts is a working copy of fonts that ship in engine/fonts
            if rel_dir == "assets/fonts" or rel_dir.startswith("assets/fonts/"):
                continue
            arc = root_name + "/" + (fn if rel_dir == "." else rel_dir + "/" + fn)
            z.write(os.path.join(dp, fn), arc)
            n += 1
print(f"{n} files -> {out} ({os.path.getsize(out) / 1e6:.1f} MB)")
'@
$tmp = Join-Path $env:TEMP 'puppet_stage_pack.py'
[IO.File]::WriteAllText($tmp, $code, (New-Object Text.UTF8Encoding $false))
$pyArgs = @(); if ($py.Count -gt 1) { $pyArgs = $py[1..($py.Count - 1)] }
if (Test-Path $Out) { Remove-Item $Out -Force }
& $py[0] @pyArgs -I -X utf8 $tmp $skill $Out
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Remove-Item $tmp -Force
& $py[0] @pyArgs -I -m zipfile -t $Out | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host 'zip test: OK' } else { Write-Host 'zip test: FAILED'; exit 1 }
