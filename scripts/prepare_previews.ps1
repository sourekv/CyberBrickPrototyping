# Prepares all meshes for the sample fitting (ShowModules 1) after cloning the repository.
# The meshes are not in git because of their licences (see MANUAL_EN.md, chapter on the meshes for the
# sample fitting), so everyone makes them from the original sources. The script can be run again; it
# skips or refreshes the finished steps.
#
#   1. module CAD from Bambu (scripts/download_cad.ps1) and from it the module meshes and servo horns (scripts/prepare_modules.py)
#   2. the CyberBrickSound project next to this one (git clone when missing)
#   3. the ESP32-S3-Zero model from Waveshare (STEP, when missing)
#   4. shield and speaker box of the sound module (scripts/import_sound.py; the shield needs KiCad 8 or newer)
#
# Usage (PowerShell, in the project folder):  .\scripts\prepare_previews.ps1
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
$sound = Join-Path $root '..\CyberBrickSound'
$zeroStep = Join-Path $root 'resources\sound\ESP32-S3-Zero_v2.stp'
$zeroUrl = 'https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero_v2-138eb3753cf14afa3252058c380ca416.stp'

function Invoke-Python([string]$script, [string[]]$arguments = @()) {
    python (Join-Path $PSScriptRoot $script) @arguments
    if ($LASTEXITCODE -ne 0) { throw "Failed: $script" }
}

Write-Host '1/4 Module CAD from Bambu and module meshes'
& (Join-Path $PSScriptRoot 'download_cad.ps1')
Invoke-Python 'prepare_modules.py'

Write-Host '2/4 CyberBrickSound project'
if (-not (Test-Path (Join-Path $sound 'hardware\shield\shield.kicad_pcb'))) {
    git clone https://github.com/sourekv/CyberBrickSound.git $sound
    if ($LASTEXITCODE -ne 0) { throw 'Cloning CyberBrickSound failed' }
} else {
    Write-Host '  already next to the project, used as it is'
}

Write-Host '3/4 ESP32-S3-Zero model from Waveshare'
if (-not (Test-Path $zeroStep)) {
    New-Item -ItemType Directory -Force (Split-Path $zeroStep) | Out-Null
    curl.exe -sSfL -o $zeroStep $zeroUrl
    if ($LASTEXITCODE -ne 0) { throw 'Download of the ESP32-S3-Zero model failed' }
} else {
    Write-Host '  already downloaded'
}

Write-Host '4/4 Shield and speaker box of the sound module'
Invoke-Python 'import_sound.py' @($sound)

$missing = @()
foreach ($f in @('fusion\common\modules\RX.stl', 'fusion\common\modules\MOT_standing.stl', 'fusion\common\modules\SRV_horn_straight.stl', 'resources\sound\shield.stl',
                 'resources\sound\speaker_box_30ml.stl', 'resources\sound\speaker_box_cap.stl')) {
    if (-not (Test-Path (Join-Path $root $f))) { $missing += $f }
}
if ($missing) {
    Write-Host ('Missing: ' + ($missing -join ', ') + ' (the shield is not made without KiCad, see the output above)')
    exit 1
}
Write-Host 'Done: the meshes for the sample fitting are ready.'
