# Prejmenuje slozku projektu na CyberBrickPrototyping a zkopiruje pamet Claude.
# Spustit, az v projektu nebezi Claude ani Fusion (jinak je slozka zamcena).
# Puvodni pamet zustane, jen se zkopiruje do slozky nove cesty.
$ErrorActionPreference = 'Stop'
$projects = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent    # slozka nad projektem
$old = Join-Path $projects 'CyberBrick Prototyping Remote Control'
$new = Join-Path $projects 'CyberBrickPrototyping'
$memRoot = Join-Path $env:USERPROFILE '.claude\projects'
# pamet Claude je ve slozce pojmenovane podle cesty: kazdy znak krome pismen a cislic je pomlcka
$oldMem = Join-Path $memRoot (($old -replace '[^A-Za-z0-9]', '-') + '\memory')
$newMem = Join-Path $memRoot (($new -replace '[^A-Za-z0-9]', '-') + '\memory')

if (-not (Test-Path $old)) { throw "Slozka neexistuje: $old" }
if (Test-Path $new) { throw "Cilova slozka uz existuje: $new" }
$dirty = git -C $old status --porcelain
if ($dirty) { throw "V gitu jsou neulozene zmeny, nejdriv commit:`n$dirty" }

Rename-Item -LiteralPath $old -NewName (Split-Path $new -Leaf)
Write-Host "Slozka prejmenovana: $new"

if (Test-Path $oldMem) {
    New-Item -ItemType Directory -Force $newMem | Out-Null
    Copy-Item -Path (Join-Path $oldMem '*') -Destination $newMem -Recurse -Force
    Write-Host "Pamet Claude zkopirovana do $newMem"
}

Write-Host ''
Write-Host 'Dale rucne:'
Write-Host '1. Fusion: Scripts and Add-Ins, odpojit CyberBrick_Remote a CyberBrick_StepExport,'
Write-Host "   pripojit znovu z $new\fusion (ikona +)."
Write-Host "2. Claude: otevrit novou konverzaci ve slozce $new."
