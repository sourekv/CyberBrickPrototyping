# Jak vyplnit layout.py

Soubor `fusion/CyberBrick_Remote/layout.py` určuje výchozí sestavu desky. Ručně se v něm mění jen dvě místa: **PARAMS** (výchozí hodnoty parametrů) a **PREVIEW** (který modul ukázka osazení dá do které pozice). Zbytek souboru je výpočet, ten neměnit.

## Kdy se změna v layout.py projeví

Fusion skript vezme parametry z **aktivního designu**. Hodnoty z `layout.py` použije jen pro parametr, který v designu ještě není.

- **Nová sestava:** změnit `layout.py`, ve Fusion otevřít nový prázdný design (File > New Design) a spustit skript. Vznikne design s novými výchozími hodnotami.
- **Úprava existující sestavy:** `layout.py` neměnit, ve Fusion Modify > Change Parameters, změnit hodnotu a spustit skript znovu při aktivním designu.

## PARAMS

Každý řádek má tvar:

```
"Nazev": (vychozi_hodnota, "jednotka", "popis"),
```

Měnit jen **výchozí hodnotu** (první číslo). Název ani jednotku neměnit, popis se zobrazí ve Fusion v Change Parameters.

Hodnoty bez jednotky jsou celá čísla (počty a volby), hodnoty s `"mm"` jsou milimetry s desetinnou tečkou (`2.2`, ne `2,2`).

### Sestava

| Parametr | Co znamená | Hodnoty |
|---|---|---|
| SlotColumns | počet sloupců pozic | 1 a víc |
| SlotRows | počet řad pozic | 1 a víc |
| BatteryCount | 1. krok: kolik baterií | 0 žádná, 1 = jedna uprostřed, 2 = u každého kraje jedna |
| BatteryType | 2. krok: jaký typ | 1 = 14500 7,4 V (s vypínačem), 2 = box 3x AAA (vypínač vestavěný) |
| BatteryType2 | jen pro dvě různé baterie: typ vpravo | 0 = stejný jako BatteryType, 1 = 14500, 2 = box 3x AAA |
| SwitchCount | vypínače vedle každé baterie 14500 | obvykle 1; box AAA vypínač nedostane, má ho vestavěný |
| TestPiece | zkušební díly vedle desky | 0 žádné, 1 = samostatný díl na každou součást použitou na desce (stejné typy jen jednou) |
| ShowModules | ukázka osazení | 0 ne, 1 = zjednodušené meshe (rychlé), 2 = tělesa ze STEP (přesná, na kontrolu kolizí; jednou připravit, viz NAVOD.md, Spuštění ve Fusion bod 7) |

Příklady:

| Chci | Nastavit |
|---|---|
| dvě baterie 14500, každá s vypínačem | BatteryCount 2, BatteryType 1, BatteryType2 0 |
| vlevo 14500 s vypínačem, vpravo box AAA | BatteryCount 2, BatteryType 1, BatteryType2 2 |
| jedna baterie 14500 uprostřed | BatteryCount 1, BatteryType 1 |
| dva boxy AAA, žádný vypínač | BatteryCount 2, BatteryType 2, BatteryType2 0 |
| menší deska 3 x 2 pozice | SlotColumns 3, SlotRows 2 |

### Výroba (podle zkušebního tisku)

| Parametr | Kdy měnit |
|---|---|
| ScrewHoleDiameter | šroub M2,5 jde moc ztuha: zvětšit o 0,1; nedrží: zmenšit o 0,1 |
| Clearance | deska modulu nejde do lůžka: zvětšit; má vůli: zmenšit (nejméně 0,1) |
| StrapSlot, StrapWidth | pásek nejde provléknout: zvětšit |
| StrapDepth | pásek pod deskou vyčnívá: zvětšit |
| BatteryChamfer, EdgeChamfer, BedRound, StrapRound | velikost zkosení a zaoblení, 0 = bez |

Ostatní parametry (tloušťky, mezery, kanály) měnit jen výjimečně. Po změně vždy spustit kontroly níže.

## PREVIEW

Seznam určuje jen **ukázku osazení** (komponenta `Ukazka_osazeni`, netiskne se). Na tvar desky vliv nemá, protože všechny pozice jsou stejné.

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

1. `preview_layout.py` nakreslí sestavy do `nahledy/rozlozeni.png`. Pro vlastní sestavu přidat řádek do `CONFIGS` v tom skriptu, např. `("Moje sestava", {"SlotColumns": 3, "BatteryCount": 1}),`.
2. `check_thin_top.py` musí hlásit 0 tenkých míst.
3. Pak Fusion (nový design, spustit skript), export STL a kontrola:

```powershell
python scripts/check_stl.py
```
