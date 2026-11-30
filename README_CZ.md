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
| `fusion/` | Fusion skripty výrobků, později i společný kód `fusion/common` |
| `scripts/` | příprava dat a kontroly, společné pro všechny výrobky |
| `podklady/` | CAD od Bambu (`cad/`, stahuje `scripts/download_cad.ps1`), později `sound/` z projektu `cyberbrick_sound` |
| `nahledy/` | obrázky náhledů |

## Přejmenování složky

Skript `scripts/rename_project.ps1` přejmenuje složku na `CyberBrickPrototyping` a zkopíruje paměť Claude pro projekt. Spustit, až v projektu neběží Claude ani Fusion. Postup je v [DEVELOPMENT_SPEC_CZ.md](DEVELOPMENT_SPEC_CZ.md), etapa 1.
