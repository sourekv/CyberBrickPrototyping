# Builds the downloadable package dist\CyberBrickPrototyping-<version>.zip from the committed state
# (git archive of HEAD, so only tracked files: no local meshes, no 3D models, no uncommitted changes).
#
# Contents, with the project folder structure the scripts rely on:
#   fusion\CyberBrickRemote, fusion\CyberBrickReceiver   Fusion scripts of the products
#   fusion\common                                        shared code and module data (modules.json, slot.json)
#   resources\sound\*.json, SOURCE.md                    sound module data read by the receiver
#   scripts\prepare_previews.py and what it runs        makes the meshes for the sample fitting (Python 3)
#   README.md, INSTALL_*.md, MANUAL_*.md, LICENSE*       overview, install guide, manual, licences
# Not included: CyberBrickStepExport and the other scripts\ (development tools of a full clone).
#
# -WithMeshes makes the private package <name>-full.zip that also holds the local meshes for the sample
# fitting (fusion\common\modules\*.stl, resources\sound\*.stl; make them first with prepare_previews.py),
# so it only has to be unpacked and run in Fusion. Third-party models: only for passing on in person,
# never to GitHub or a release.
#
# Usage (PowerShell, in the project folder):  .\scripts\build_package.ps1 [-Version 2026-12-06] [-WithMeshes]
param([string]$Version = (Get-Date -Format 'yyyy-MM-dd'), [switch]$WithMeshes)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$name = "CyberBrickPrototyping-$Version"
$dist = Join-Path $root 'dist'
$zip = Join-Path $dist ($(if ($WithMeshes) { "$name-full.zip" } else { "$name.zip" }))

if (git -C $root status --porcelain) { Write-Host 'Note: uncommitted changes are not in the package (it is built from HEAD).' }
New-Item -ItemType Directory -Force $dist | Out-Null
if (Test-Path $zip) { Remove-Item $zip }

$paths = @('fusion/CyberBrickRemote', 'fusion/CyberBrickReceiver', 'fusion/common',
           'resources/sound/shield.json', 'resources/sound/speaker_box.json', 'resources/sound/SOURCE.md',
           'scripts/prepare_previews.py', 'scripts/download_cad.py', 'scripts/prepare_modules.py', 'scripts/import_sound.py', 'scripts/requirements.txt',
           'README.md', 'INSTALL_EN.md', 'INSTALL_CS.md', 'MANUAL_EN.md', 'MANUAL_CS.md', 'LICENSE', 'LICENSE_HARDWARE', 'LICENSE_DOCS',
           ':(glob,exclude)**/.vscode/**')
# the full package needs no mesh-making scripts: only the Fusion scripts, data, meshes and docs
if ($WithMeshes) { $paths = @($paths | Where-Object { $_ -notlike 'scripts/*' }) }
git -C $root archive --format=zip --prefix="$name/" -o $zip HEAD -- @paths
if ($LASTEXITCODE -ne 0) { throw 'git archive failed' }

Add-Type -AssemblyName System.IO.Compression.FileSystem
if ($WithMeshes) {
    $meshes = @(Get-ChildItem (Join-Path $root 'fusion\common\modules') -Filter *.stl) +
              @(Get-ChildItem (Join-Path $root 'resources\sound') -Filter *.stl)
    foreach ($need in 'RX.stl', 'SRV_horn_straight.stl', 'shield.stl', 'speaker_box_30ml.stl') {
        if (-not ($meshes | Where-Object Name -eq $need)) { throw "Mesh $need missing: run python scripts/prepare_previews.py first" }
    }
    $z = [IO.Compression.ZipFile]::Open($zip, 'Update')
    try {
        foreach ($m in $meshes) {
            $rel = $m.FullName.Substring($root.Length + 1).Replace('\', '/')
            [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($z, $m.FullName, "$name/$rel", 'Optimal') | Out-Null
        }
    } finally { $z.Dispose() }
}

$z = [IO.Compression.ZipFile]::OpenRead($zip)
try {
    $files = $z.Entries | Where-Object { $_.Name }
    $allowed = '/(fusion/common/modules|resources/sound)/[^/]+\.stl$'
    $bad = $files | Where-Object { $_.FullName -match '\.(stl|stp|step|3mf|f3d)$' -and -not ($WithMeshes -and $_.FullName -match $allowed) }
    if ($bad) { throw ('3D models in the package: ' + ($bad.FullName -join ', ')) }
    Write-Host ("{0}: {1} files, {2:N0} kB" -f $zip, $files.Count, ((Get-Item $zip).Length / 1KB))
} finally { $z.Dispose() }
