# Pripravi vsechny site pro ukazku osazeni (ShowModules 1) po naklonovani repozitare.
# Site nejsou v gitu kvuli licencim (viz MANUAL_CS.md, kapitola Site pro ukazku osazeni), proto si je
# kazdy vyrobi sam z puvodnich zdroju. Skript jde spustit znovu, hotove kroky preskoci nebo obnovi.
#
#   1. CAD modulu od Bambu (scripts/download_cad.ps1) a z nich site modulu a paky serva (scripts/prepare_modules.py)
#   2. projekt CyberBrickSound vedle tohoto (git clone, kdyz chybi)
#   3. model ESP32-S3-Zero od Waveshare (STEP, kdyz chybi)
#   4. stit a ozvucnice zvukoveho modulu (scripts/import_sound.py; stit potrebuje KiCad 8 nebo novejsi)
#
# Pouziti (PowerShell, ve slozce projektu):  .\scripts\prepare_previews.ps1
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
$sound = Join-Path $root '..\CyberBrickSound'
$zeroStep = Join-Path $root 'resources\sound\ESP32-S3-Zero_v2.stp'
$zeroUrl = 'https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero_v2-138eb3753cf14afa3252058c380ca416.stp'

function Invoke-Python([string]$script, [string[]]$arguments = @()) {
    python (Join-Path $PSScriptRoot $script) @arguments
    if ($LASTEXITCODE -ne 0) { throw "Selhalo: $script" }
}

Write-Host '1/4 CAD modulu od Bambu a site modulu'
& (Join-Path $PSScriptRoot 'download_cad.ps1')
Invoke-Python 'prepare_modules.py'

Write-Host '2/4 Projekt CyberBrickSound'
if (-not (Test-Path (Join-Path $sound 'hardware\shield\shield.kicad_pcb'))) {
    git clone https://github.com/sourekv/CyberBrickSound.git $sound
    if ($LASTEXITCODE -ne 0) { throw 'Naklonovani CyberBrickSound selhalo' }
} else {
    Write-Host '  uz je vedle projektu, pouzije se, jak je'
}

Write-Host '3/4 Model ESP32-S3-Zero od Waveshare'
if (-not (Test-Path $zeroStep)) {
    New-Item -ItemType Directory -Force (Split-Path $zeroStep) | Out-Null
    curl.exe -sSfL -o $zeroStep $zeroUrl
    if ($LASTEXITCODE -ne 0) { throw 'Stazeni modelu ESP32-S3-Zero selhalo' }
} else {
    Write-Host '  uz je stazeny'
}

Write-Host '4/4 Stit a ozvucnice zvukoveho modulu'
Invoke-Python 'import_sound.py' @($sound)

$missing = @()
foreach ($f in @('fusion\common\modules\RX.stl', 'fusion\common\modules\MOT_standing.stl', 'fusion\common\modules\SRV_horn_straight.stl', 'resources\sound\shield.stl',
                 'resources\sound\speaker_box_30ml.stl', 'resources\sound\speaker_box_cap.stl')) {
    if (-not (Test-Path (Join-Path $root $f))) { $missing += $f }
}
if ($missing) {
    Write-Host ('Chybi: ' + ($missing -join ', ') + ' (stit bez KiCadu nevznikne, viz vypis vyse)')
    exit 1
}
Write-Host 'Hotovo: site pro ukazku osazeni jsou pripravene.'
