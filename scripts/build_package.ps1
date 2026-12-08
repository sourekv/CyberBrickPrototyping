# Builds the downloadable package dist\CyberBrickPrototyping-<version>.zip from the committed state
# (git archive of HEAD, so only tracked files: no local meshes, no 3D models, no uncommitted changes).
#
# Contents, with the project folder structure the scripts rely on:
#   fusion\CyberBrickRemote, fusion\CyberBrickReceiver   Fusion scripts of the products
#   fusion\common                                        shared code and module data (modules.json, slot.json)
#   resources\sound\*.json, SOURCE.md                    sound module data read by the receiver
#   README.md, INSTALL_*.md, MANUAL_*.md, LICENSE*       overview, install guide, manual, licences
# Not included: CyberBrickStepExport and scripts\ (they need the Bambu CAD of a full clone).
#
# Usage (PowerShell, in the project folder):  .\scripts\build_package.ps1 [-Version 2026-12-06]
param([string]$Version = (Get-Date -Format 'yyyy-MM-dd'))
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
$name = "CyberBrickPrototyping-$Version"
$dist = Join-Path $root 'dist'
$zip = Join-Path $dist "$name.zip"

if (git -C $root status --porcelain) { Write-Host 'Note: uncommitted changes are not in the package (it is built from HEAD).' }
New-Item -ItemType Directory -Force $dist | Out-Null
if (Test-Path $zip) { Remove-Item $zip }

$paths = @('fusion/CyberBrickRemote', 'fusion/CyberBrickReceiver', 'fusion/common',
           'resources/sound/shield.json', 'resources/sound/speaker_box.json', 'resources/sound/SOURCE.md',
           'README.md', 'INSTALL_EN.md', 'INSTALL_CS.md', 'MANUAL_EN.md', 'MANUAL_CS.md', 'LICENSE', 'LICENSE_HARDWARE', 'LICENSE_DOCS',
           ':(glob,exclude)**/.vscode/**')
git -C $root archive --format=zip --prefix="$name/" -o $zip HEAD -- @paths
if ($LASTEXITCODE -ne 0) { throw 'git archive failed' }

Add-Type -AssemblyName System.IO.Compression.FileSystem
$z = [IO.Compression.ZipFile]::OpenRead($zip)
try {
    $files = $z.Entries | Where-Object { $_.Name }
    $bad = $files | Where-Object { $_.FullName -match '\.(stl|stp|step|3mf|f3d)$' }
    if ($bad) { throw ('3D models in the package: ' + ($bad.FullName -join ', ')) }
    Write-Host ("{0}: {1} files, {2:N0} kB" -f $zip, $files.Count, ((Get-Item $zip).Length / 1KB))
} finally { $z.Dispose() }
