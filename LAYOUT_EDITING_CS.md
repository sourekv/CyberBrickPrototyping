# Jak vyplnit layout.py

Česky | [English](LAYOUT_EDITING_EN.md)

Soubor `fusion/CyberBrickRemote/layout.py` určuje výchozí sestavu desky. Ručně se v něm mění jen dvě místa: **PARAMS** (výchozí hodnoty parametrů) a **PREVIEW** (který modul ukázka osazení dá do které pozice). Zbytek souboru je výpočet, ten neměnit. Geometrie společná s dalšími výrobky (lůžka, dutiny, kanály, pásek) je ve `fusion/common/cb_geometry.py` a data modulů ve `fusion/common/modules`.

## Kdy se změna v layout.py projeví

Běžné změny sestavy se dělají v **okně**, které skript otevře při spuštění (Assembly, Manufacturing, Dimensions and shape; okno je jen anglicky). Okno se předvyplní hodnotami z **aktivního designu**; hodnoty z `layout.py` použije jen pro parametr, který v designu ještě není (např. v prázdném designu).

- **Úprava sestavy:** `layout.py` neměnit, ve Fusion spustit skript (při aktivním vygenerovaném designu), v okně změnit hodnoty, Generate.
- **Jiné výchozí hodnoty natrvalo:** změnit `layout.py`, ve Fusion otevřít nový prázdný design (File > New Design) a spustit skript, okno nabídne nové výchozí hodnoty.
- **Popisky okna** (názvy, texty seznamů, skupiny) jsou v `layout.py` v `DIALOG_LABELS`, `DIALOG_CHOICES` a `DIALOG_GROUPS`, popisy po najetí myší v `PARAMS`; vše anglicky.

## PARAMS

Každý řádek má tvar:

```
"Nazev": (vychozi_hodnota, "jednotka", "popis"),
```

Měnit jen **výchozí hodnotu** (první číslo). Název ani jednotku neměnit, popis se zobrazí v okně po najetí myší na položku.

Hodnoty bez jednotky jsou celá čísla (počty a volby), hodnoty s `"mm"` jsou milimetry s desetinnou tečkou (`2.2`, ne `2,2`).

### Assembly (sestava)

| Parametr | Co znamená | Hodnoty |
|---|---|---|
| SlotColumns | počet sloupců pozic | 1 a víc |
| SlotRows | počet řad pozic | 1 a víc |
| BatteryLeft | baterie vlevo | 0 žádná, 1 = 14500 7,4 V (s vypínačem), 2 = box 3x AAA (vypínač vestavěný) |
| BatteryRight | baterie vpravo, zrcadlově | 0 žádná, 1 = 14500, 2 = box 3x AAA; je-li vyplněná jen jedna strana, baterie je uprostřed |
| SwitchCount | vypínače vedle každé baterie 14500 | obvykle 1; box AAA vypínač nedostane, má ho vestavěný |
| PowerRowGap | mezera nad bateriemi a vypínači | v mm, výchozí 20; celá je šachta na napájecí kabely a konektory |
| CableGap | mezera pro kabel pod moduly | v mm, výchozí 4,5; bloky s dírami jsou zvýšené až k desce modulu, kabel vede pod modulem dutinou; 0 = desky v lůžku |
| TestPiece | zkušební díly vedle desky | 0 žádné, 1 = samostatný díl na každou součást použitou na desce (stejné typy jen jednou), 2 = všechny díly, i když nejsou na desce |
| ShowModules | ukázka osazení | 0 ne, 1 = zjednodušené meshe (rychlé), 2 = tělesa ze STEP (přesná, na kontrolu kolizí; jednou připravit, viz MANUAL_CS.md, Spuštění ve Fusion bod 7) |

Příklady:

| Chci | Nastavit |
|---|---|
| dvě baterie 14500, každá s vypínačem | BatteryLeft 1, BatteryRight 1 |
| vlevo 14500 s vypínačem, vpravo box AAA | BatteryLeft 1, BatteryRight 2 |
| jedna baterie 14500 uprostřed | BatteryLeft 1, BatteryRight 0 |
| dva boxy AAA, žádný vypínač | BatteryLeft 2, BatteryRight 2 |
| menší deska 3 x 2 pozice | SlotColumns 3, SlotRows 2 |

### Manufacturing (výroba, podle zkušebního tisku)

| Parametr | Kdy měnit |
|---|---|
| ScrewHoleDiameter | šroub M2,5 jde moc ztuha: zvětšit o 0,1; nedrží: zmenšit o 0,1 |
| Clearance | deska modulu nejde do lůžka: zvětšit; má vůli: zmenšit (nejméně 0,1) |
| StrapSlot, StrapWidth | pásek nejde provléknout: zvětšit |
| StrapDepth | pásek pod deskou vyčnívá: zvětšit |
| BatteryChamfer, EdgeChamfer, BedRound, StrapRound | velikost zkosení a zaoblení, 0 = bez |

Ostatní parametry (tloušťky, mezery, kanály) měnit jen výjimečně. Po změně vždy spustit kontroly níže.

## PREVIEW

Seznam určuje jen **ukázku osazení** (komponenta `Sample_fitting`, netiskne se). Na tvar desky vliv nemá, protože všechny pozice jsou stejné.

```
PREVIEW = ["J2", "TX", "TX", "J2",
           "J2", "RCK", "RCK", "J2",
           "BTN", "BTN", "BTN", "BTN"]
```

- Pořadí: od **dolní řady** (u baterií), v řadě **zleva doprava**. Rozdělení na řádky je jen pro přehled.
- Kódy modulů:

| Kód | Modul |
|---|---|
| J2 | dvouosý joystick XA011 |
| J1 | jednoosý joystick XA009 |
| BTN | tlačítko XA008 |
| RCK | třípolohová kolébka XA010 |
| TX | vysílač XA003 + XA005 |
| None | pozice zůstane v ukázce prázdná |

- Počet položek má odpovídat `SlotColumns x SlotRows`. Pozice bez položky zůstanou prázdné, přebytečné položky se nepoužijí.
- Vysílače (TX) patří do dolní řady blízko vypínačů, aby byl napájecí kabel krátký.

## Po změně

Spustit v pořadí (z kořene projektu):

```powershell
python scripts/preview_layout.py
```

```powershell
python scripts/check_thin_top.py
```

1. `preview_layout.py` nakreslí sestavy do `previews/layout_remote.png`. Pro vlastní sestavu přidat řádek do `CONFIGS` v tom skriptu, např. `("Moje sestava", {"SlotColumns": 3, "BatteryRight": 0}),`.
2. `check_thin_top.py` musí hlásit 0 tenkých míst.
3. Pak Fusion (spustit skript, v okně Generate), export STL a kontrola:

```powershell
python scripts/check_stl.py
```
