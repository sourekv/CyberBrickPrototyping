# CyberBrick Prototyping

Česky | [English](README_EN.md)

Parametrické tištěné díly pro moduly Bambu Lab CyberBrick, generované skripty pro Autodesk Fusion. Projekt se dřív jmenoval „CyberBrick Prototyping Remote Control“.

## Výrobky

| Výrobek | Fusion skript | Návod | Stav |
|---|---|---|---|
| Dálkový ovladač s univerzálními pozicemi | `fusion/CyberBrickRemote` | [MANUAL_CS.md](MANUAL_CS.md) | verze z6, ověřený tiskem |
| Deska přijímače, protějšek ovladače: přijímač se zvukovým modulem, servy, motory a světly | `fusion/CyberBrickReceiver` | `RECEIVER_CS.md` | v přípravě: deska s držáky a zkušební díly, čeká na zkušební tisk, viz zadání |

## Dokumenty

- [DEVELOPMENT_SPEC_CS.md](DEVELOPMENT_SPEC_CS.md): zadání dalšího rozvoje (přejmenování, společný kód `fusion/common`, ovladač, platforma zvuku, propojení s projektem `CyberBrickSound`).
- [CHANGE_REQUESTS_CS.md](CHANGE_REQUESTS_CS.md): jak zadávat úpravy.
- [LAYOUT_EDITING_CS.md](LAYOUT_EDITING_CS.md): jak vyplnit `layout.py`.

## Složky

| Složka | Obsah |
|---|---|
| `fusion/` | Fusion skripty výrobků a společný kód `fusion/common`: geometrie (`cb_geometry.py`), stavba ve Fusion a okno nastavení (`cb_fusion.py`), data a sítě modulů (`modules/`) |
| `scripts/` | příprava dat a kontroly, společné pro všechny výrobky |
| `resources/` | CAD od Bambu (`cad/`, stahuje `scripts/download_cad.ps1`) a `sound/`: štít a ozvučnice zvukového modulu z projektu `CyberBrickSound` (`scripts/import_sound.py`) |
| `previews/` | obrázky náhledů |

## Po naklonování

Sítě součástek pro ukázku osazení nejsou v gitu (cizí modely, viz [MANUAL_CS.md](MANUAL_CS.md), kapitola Sítě pro ukázku osazení). Vyrobí je jeden skript:

```powershell
.\scripts\prepare_previews.ps1
```

## Přejmenování složky

Skript `scripts/rename_project.ps1` přejmenuje složku na `CyberBrickPrototyping` a zkopíruje paměť Claude pro projekt. Spustit, až v projektu neběží Claude ani Fusion. Postup je v [DEVELOPMENT_SPEC_CS.md](DEVELOPMENT_SPEC_CS.md), etapa 1.

## Licence

Projekt má tři licence podle druhu díla, stejně jako projekt `CyberBrickSound` (hardware rozhodnuto 30. 11. 2026, skripty a dokumentace 1. 12. 2026):

| Co | Licence | Kde |
|---|---|---|
| Hardware: podklady pro výrobu tištěných dílů, tedy Fusion skripty výrobků s jejich `layout.py` (`fusion/`), a díly z nich vyrobené (STL, 3MF) | **CERN-OHL-S-2.0** (CERN Open Hardware Licence Version 2 - Strongly Reciprocal) | [LICENSE_HARDWARE](LICENSE_HARDWARE) |
| Software: pomocné skripty (`scripts/`) | **GNU GPL v3 nebo novější** | [LICENSE](LICENSE) |
| Dokumentace a obrázky (`*_CS.md`, `*_EN.md`, `previews/`) | **CC BY-SA 4.0** | [LICENSE_DOCS](LICENSE_DOCS) |

Cizí podklady si nechávají vlastní licenci:
- CAD modulů od Bambu (`resources/cad/`, stahuje se, není v gitu) a sítě z něj odvozené (`fusion/common/modules/*.stl`, nejsou v gitu, vyrobí je `scripts/prepare_modules.py`) podléhají podmínkám Bambu Lab;
- podklady zvukového modulu převzaté z `CyberBrickSound` (`resources/sound/`) zůstávají pod CERN-OHL-S-2.0.

Upozornění k hardwaru (CERN-OHL-S v2): The hardware design sources in `fusion/` describe Open Hardware and are licensed under the CERN-OHL-S v2. You may redistribute and modify them and make products using them under the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt). They are distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

## AI Disclosure

This project was developed with the assistance of AI tools (Anthropic's Claude), including help with code, documentation, and commit messages. All AI-generated output was reviewed and tested by the author, who remains responsible for the final result.

The software is provided "as is", without warranty of any kind. Because parts of it were AI-assisted, it may contain errors or unexpected behavior. Test it carefully before relying on it.
