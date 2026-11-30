# CyberBrick Prototyping

Česky | [English](README_EN.md)

Parametrické tištěné díly pro moduly Bambu Lab CyberBrick, generované skripty pro Autodesk Fusion. Projekt se dřív jmenoval „CyberBrick Prototyping Remote Control“.

## Výrobky

| Výrobek | Fusion skript | Návod | Stav |
|---|---|---|---|
| Dálkový ovladač s univerzálními pozicemi | `fusion/CyberBrick_Remote` | [MANUAL_CZ.md](MANUAL_CZ.md) | verze z6, ověřený tiskem |
| Platforma pro testování zvukového modulu | `fusion/CyberBrick_SoundTest` | `SOUND_PLATFORM_CZ.md` | v přípravě, viz zadání |

## Dokumenty

- [DEVELOPMENT_SPEC_CZ.md](DEVELOPMENT_SPEC_CZ.md): zadání dalšího rozvoje (přejmenování, společný kód `fusion/common`, ovladač, platforma zvuku, propojení s projektem `cyberbrick_sound`).
- [CHANGE_REQUESTS_CZ.md](CHANGE_REQUESTS_CZ.md): jak zadávat úpravy.
- [LAYOUT_EDITING_CZ.md](LAYOUT_EDITING_CZ.md): jak vyplnit `layout.py`.

## Složky

| Složka | Obsah |
|---|---|
| `fusion/` | Fusion skripty výrobků a společný kód `fusion/common`: geometrie (`cb_geometry.py`), stavba ve Fusion a okno nastavení (`cb_fusion.py`), data a sítě modulů (`moduly/`) |
| `scripts/` | příprava dat a kontroly, společné pro všechny výrobky |
| `podklady/` | CAD od Bambu (`cad/`, stahuje `scripts/download_cad.ps1`) a `sound/`: štít a ozvučnice zvukového modulu z projektu `cyberbrick_sound` (`scripts/import_sound.py`) |
| `nahledy/` | obrázky náhledů |

## Přejmenování složky

Skript `scripts/rename_project.ps1` přejmenuje složku na `CyberBrickPrototyping` a zkopíruje paměť Claude pro projekt. Spustit, až v projektu neběží Claude ani Fusion. Postup je v [DEVELOPMENT_SPEC_CZ.md](DEVELOPMENT_SPEC_CZ.md), etapa 1.

## Licence

Hardware projektu má stejnou licenci jako hardware projektu `cyberbrick_sound` (rozhodnuto 30. 11. 2026):

**CERN Open Hardware Licence Version 2 - Strongly Reciprocal (CERN-OHL-S-2.0)**, plné znění v [LICENSE_HARDWARE](LICENSE_HARDWARE).

Pod touto licencí jsou podklady pro výrobu tištěných dílů: Fusion skripty výrobků s jejich `layout.py` (`fusion/`) a díly z nich vyrobené (STL, 3MF).

Cizí podklady si nechávají vlastní licenci:
- CAD modulů od Bambu (`podklady/cad/`, stahuje se, není v gitu) a sítě z něj odvozené (`fusion/common/moduly/*.stl`, nejsou v gitu, vyrobí je `scripts/prepare_modules.py`) podléhají podmínkám Bambu Lab;
- podklady zvukového modulu převzaté z `cyberbrick_sound` (`podklady/sound/`) zůstávají pod CERN-OHL-S-2.0.

Licence pomocných skriptů v `scripts/` a dokumentace zatím není určená.

This documentation describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify this documentation and make products using it under the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt). This documentation is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.
