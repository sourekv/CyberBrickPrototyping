# Dálkový ovladač CyberBrick

Česky | [English](MANUAL_EN.md) | Přehled projektu: [README.md](README.md#česky)

Parametrická deska ovladače pro moduly Bambu Lab CyberBrick s jednotnými pozicemi. Inspirace: deska od MalcTheOracle (`resources/PrototypingRemote_OneButtonRocker.3mf`).

Od 3. 12. 2026 je v projektu anglicky všechno kromě české dokumentace (`*_CS.md`): názvy souborů, komentáře v kódu, výpisy skriptů, náhledové obrázky i názvy komponent a těles ve Fusion. Přejmenované soubory: `fusion/common/modules/modules.json` a `slot.json` (dřív `moduly.json` a `pozice.json`), náhledy v `previews/` a lokální sítě `MOT_standing.stl` a `SRV_horn_*.stl`; úplný seznam je ve skriptu `scripts/rename_files_en.py`. Dříve vyrobené lokální sítě přejmenuje ten skript, nebo je znovu vyrobí `scripts/prepare_previews.py`.

## Jak to funguje

- Deska je mřížka stejných **pozic**. Do každé pozice jde přišroubovat kterýkoli z těchto prvků: dvouosý joystick XA011, jednoosý joystick XA009, tlačítko XA008, třípolohová kolébka XA010 nebo vysílač XA003 + XA005.
- Každý prvek leží v pozici na svém místě, aby jeho díry padly na společnou sadu 9 děr. Prvek se přišroubuje šrouby M2,5x6 (AA050) přímo do desky.
- Pozice má mělké lůžko desky plošného spoje a pod ním jednu souvislou dutinu se všemi rohy zaoblenými (vlevo nahoře 1 mm, jinde 1,5 mm): svislé hrany vlevo a vpravo, vpravo jeden odskok kolem nožiček joysticku a tlačítka, nahoře ústí do lůžka, dole sahá pod vysílač. Dutina obsahuje vývody všech prvků. Materiál kolem ní tvoří okraj lůžka a bloky s dírami pro šrouby, kolem děr zůstává aspoň 1 mm. Tvar je v `scripts/prepare_slot.py` (CAV_POLY), skript ho zkontroluje.
- Vnější rohy lůžek pozic a vypínačů jsou zaoblené (BedRound 3 mm). Kde je roh desky plošného spoje blízko, zaoblení se samo zmenší: pozice dole 2,5 mm, vypínač vlevo 0,6 mm. Spočítá to `scripts/prepare_slot.py` ze skutečných obrysů desek, náhled `previews/bed_corners.png`. Rohy bloků s dírami, kde se kanály kříží, mají stejný poloměr jako roh lůžka; kde se dutina otevírá do kanálu, jsou zaoblené 1,5 mm. Všechny rohy kanálů jsou zaoblené: konce u okraje mřížky poloměrem 3 mm (kanály nad a pod mřížkou 2,75 mm). Kde konec kanálu leží na hraně lůžka pozice, je roh zaoblený jen pod lůžkem (výplň lícuje s horní plochou bloků) a nahoře zůstává rovná hrana lůžka, jinak by tam zůstal tenký břit. Rohy lůžek, které leží přímo na hraně kanálu, jsou ostré (zaoblení by nechalo tenký břit), roh bloku tam zaoblí zaoblení křížení. Tenká místa nahoře i pod lůžky hledá `scripts/check_thin_top.py`.
- Kabely: mezery mezi pozicemi jsou celé vyříznuté jako kanály (bez tenkých stěn), svislé jen mezi nejnižší a nejvyšší řadou kanálů. Dutina pozice se otevírá nahoru a dolů do kanálu (horní řada do kanálu nad mřížkou, dolní do kanálu pod ní). Deska plošného spoje leží na blocích s dírami a drží ji šrouby. Nad mřížkou a pod ní vede kanál přes celou šířku mřížky, ten dolní je šachta na napájecí kabely a konektory přes celou mezeru nad bateriemi a vypínači (PowerRowGap 20 mm), se stěnou k jejich lůžkům (1,5 mm, u otvorů pro pásek 2,5 mm se zkosením). Ta jsou bez kanálů, kabely baterie i vypínače vedou horem (konektory vypínače jsou na horní straně).
- Zvýšené bloky pod moduly (CableGap 4,5 mm): bloky s dírami vlevo a vpravo od dutiny jsou souvisle zvýšené až k desce modulu, která na nich leží 4,5 mm nad horní plochou desky. Pod modulem zůstává volná dutina uprostřed pozice, otevřená nahoru i dolů do kanálů. Napájecí kabel z vypínače do vysílače tak vede pod moduly podélně skrz dutiny a spodní pozice jdou osadit; vývody modulů sahají do dutiny jen asi 3 mm pod desku modulu. Svislé vypouklé rohy bloků jsou zaoblené všechny stejně, 3 mm (BedRound), i u ústí dutiny do kanálu. Kde je hrana souvislá (po obou stranách kanál nebo dutina), jde zaoblení až na dno kanálu; kde blok navazuje na plný okraj desky, jen nad horní plochou. Zaoblený konec kanálu u rohu bloku jde až k horní ploše desky (bez zvýšených bloků končí o hloubku lůžka níž). Kolem děr zůstává stěna 1 mm. Dutina je pak vždy průchozí nahoru i dolů: pod mřížkou vede kanál i na desce bez baterií a na zkušebním dílu Pozice. CableGap 0 = desky v lůžku jako dřív.
- Závěrečné okno skriptu ukazuje verzi skriptu. Když neodpovídá poslední úpravě, Fusion spustil starší načtenou verzi: skript zastavit nebo Fusion restartovat a spustit znovu.
- Vypínač XA007 a baterie mají vlastní lůžka v jedné řadě pod pozicemi (blíž k uživateli), vypínač hned vedle baterie. Baterie se zadají po stranách: BatteryLeft a BatteryRight, každá 0 = žádná, 1 = 14500, 2 = box 3x AAA. Dvě baterie 14500 mají každá vlastní vypínač a pásek: baterie u levého a pravého kraje, vypínače mezi nimi; pravá skupina je zrcadlová (vypínač otočený o 180 stupňů, díra pro šroub vlevo). Každý vysílač tak má vlastní napájení. Box 3x AAA má vypínač vestavěný, lůžko vypínače vedle něj není. Např. BatteryLeft 1 a BatteryRight 2 = vlevo 14500 s vypínačem, vpravo box AAA. Je-li vyplněná jen jedna strana, baterie je uprostřed.
- Lůžko vypínače má pod deskou plošného spoje stejně jako pozice jednu dutinu: obdélník se zaoblenými rohy (14,1 x 29,6 mm, poloměr 1,5 mm). Díra pro šroub je v plném materiálu vpravo od dutiny, kolem díry zůstává 1,15 mm.
- Baterii drží pásek se suchým zipem (14 mm široký, asi 1 mm silný). Vede přes baterii, dolů dvěma otvory 2 x 15 mm těsně vedle dlouhých stran lůžka (zasahují 2,5 mm do lůžka, kde je oblouk lůžka protíná asi pod 45 stupni, takže nezůstane tenké žebro; vnější rohy zaoblené). Řada baterie je od mřížky tak daleko, aby mezi otvorem a kanálem zůstala stěna 2,5 mm (po zkosení 1,5 mm). Pod deskou vede pásek drážkou hlubokou 1,5 mm. Hrana, přes kterou se pásek ohýbá z otvoru do drážky, je zaoblená (0,8 mm), takže deska leží rovně. Dno lůžka je kvůli drážce o 1,5 mm výš (2,7 mm). Vypnout jde parametrem Strap. Horní hrana lůžka baterie i otvorů pro pásek je zkosená 1 mm (BatteryChamfer).
- Lůžko baterie 14500 kopíruje její průřez jako u desky MalcTheOracle: rovné dno a po stranách oblouky o poloměru zaoblení baterie (7,37 mm) plus vůle, konce rovné. Box 3x AAA má obdélníkové lůžko jen na tělo (62,9 x 37 mm plus vůle), vycentrované na tělo; samotný box (bez vypínače) stojí uprostřed volného místa mezi druhou skupinou a krajem desky. Box leží vzhůru nohama, aby jeho vestavěný vypínač byl nahoře, a je otočený kabelem ke středu desky (k vypínači a vysílačům); kabel vede nad deskou.
- Pozice má 34,6 x 32,1 mm. Výchozí deska (4 x 3 pozice pro 4 joysticky, 4 tlačítka, 2 kolébky a 2 vysílače, dvě baterie 14500 s vypínačem) má 177 x 178 x 10 mm (s jednou baterií 169 x 178 mm, se 14500 a boxem AAA 169 x 183 mm), bez zvýšených bloků pod moduly.
- Ukázkové osazení má vysílače v dolní řadě hned nad vypínačem a baterií, aby napájecí kabel byl krátký (od vypínače k bližšímu vysílači asi 16 mm po hranách, k druhému 58 mm; přívod baterie má 108 mm). Spočítá to `scripts/cable_reach.py`.

Kam který prvek položit (posun středu desky plošného spoje od středu pozice, X vpravo, Y od uživatele):

| Prvek | Posun (mm) | Použité díry (mm) |
|---|---|---|
| Joystick (oba typy) | 0 / +2,5 | (-14; 0), (14; 0) |
| Tlačítko | +2,5 / 0 | (-9; 0), (14; 0) |
| Kolébka | 0 / +4,25 | (-10,5; 6,5), (10,5; 6,5) |
| Vysílač | 0 / 0 | (±14; ±12,5) |

## Spuštění ve Fusion

1. Utilities > Add-Ins > Scripts and Add-Ins > ikona + (Create/Link) > vybrat složku `fusion/CyberBrickRemote`. Složka `fusion/common` (společný kód a data modulů) se nepřipojuje, skript si ji načte sám; musí zůstat vedle.
2. Spustit skript `CyberBrickRemote`. Otevře se okno s nastavením: nahoře Assembly (sestava: pozice, baterie vlevo a vpravo, vypínače, ukázka osazení, zkušební díly), pod ním sbalené skupiny Manufacturing (výroba) a Dimensions and shape (rozměry a tvar). Po najetí myší na položku se ukáže její popis. Tlačítko Generate vytvoří nový design. Okno, popisy i závěrečné zprávy skriptů jsou jen anglicky (od 2. 12. 2026); názvy komponent, těles, náčrtů a prvků ve Fusion jsou také anglicky (`Remote_board`, `Board`, `Test_piece_...`); designy vygenerované dřív mají staré české názvy, dokud se nevygenerují znovu.
3. Úprava: skript spustit znovu, zatímco je vygenerovaný design aktivní. Okno nabídne jeho hodnoty, stačí změnit, co je potřeba, a Generate. V prázdném designu nabídne výchozí hodnoty z `layout.py`. Hodnoty jsou v designu uložené i jako parametry (Modify > Change Parameters).
4. Komponenty: `Remote_board` (těleso `Board`), zkušební díly `Test_piece_...` a `Sample_fitting` (jen náhled součástek, oranžově, netisknout). Ukázka používá zjednodušené meshe ze STL (rychlé a malé); s ShowModules 2 tělesa ze STEP.
5. Tisk: pravý klik na těleso `Board` > Save As Mesh.
6. Zkušební díly: skript vytvoří samostatný díl na každou součást použitou na desce, každý typ jednou: `Test_piece_Slot` (díry pro šrouby a vůle desek, 45 x 53 mm, s CableGap 0 45 x 48 mm), `Test_piece_Switch` (31 x 43 mm), `Test_piece_Battery_14500` (lůžko s páskem, 62 x 39 mm) a `Test_piece_Box_AAA` (74 x 48 mm). Komponenta i těleso mají stejný název, leží ve sloupci vpravo od desky, se stejnými parametry. Tisk: pravý klik na těleso > Save As Mesh, název souboru stejný jako těleso (kontrola `check_stl.py` najde všechny `Test_piece*.stl`). TestPiece 0 = bez zkušebních dílů, TestPiece 2 = všechny čtyři díly, i když součást na desce není (např. box AAA k desce se dvěma bateriemi 14500).
7. Ukázka ze STEP (ShowModules 2), jednou předem: STEP od Bambu má jiný počátek a natočení než STL, ze kterých se počítala deska. Proto:
   1. Ve Fusion přidat a spustit skript `fusion/CyberBrickStepExport` (stejně jako v bodě 1). Importuje STEP každého modulu a uloží ho jako STL do `resources/step_stl` (pár minut, otevírá a zavírá dočasné designy).
   2. Spustit `python scripts/align_step.py`. Srovná každý STEP s původním STL a zapíše převod do `fusion/common/modules/modules.json`; vypíše odchylku (má být pod 0,2 mm).
   3. Spustit `CyberBrickRemote` a v okně zvolit Sample fitting: STEP bodies (exact). Moduly bez převodu se vloží jako mesh a závěrečné okno je vyjmenuje.

## Otvory zkušebních dílů a prvky

Díly jsou v tisku natočené stejně jako na desce: X vpravo, Y od uživatele (horní okraj dílu je dál od uživatele). Mapa děr dílu Pozice je v `previews/test_piece_holes.png` (vytvoří `scripts/preview_test_holes.py`).

![Mapa děr zkušebního dílu Pozice](previews/test_piece_holes.png)

**Zkušební díl Pozice** (`Test_piece_Slot`): mělké lůžko desky plošného spoje, pod ním dutina pro vývody prvků (svislý pruh uprostřed, vpravo s odskokem) a 9 děr pro šrouby M2,5. Souřadnice jsou od středu pozice v mm, písmena shora dolů a zleva doprava:

| Díra | Poloha (X; Y) | Prvek |
|---|---|---|
| A | (-14; 12,5) | vysílač XA003 + XA005 |
| B | (14; 12,5) | vysílač |
| C | (-10,5; 6,5) | kolébka XA010 |
| D | (10,5; 6,5) | kolébka |
| E | (-14; 0) | joystick XA011 i XA009 |
| F | (-9; 0) | tlačítko XA008 |
| G | (14; 0) | joystick i tlačítko (společná díra) |
| H | (-14; -12,5) | vysílač |
| I | (14; -12,5) | vysílač |

Prvek se do pozice přišroubuje takto:
- vysílač: 4 rohové díry A, B, H, I, deska leží uprostřed lůžka;
- joystick: E a G, deska posunutá o 2,5 mm od uživatele;
- tlačítko: F a G, deska posunutá o 2,5 mm vpravo;
- kolébka: C a D, deska posunutá o 4,25 mm od uživatele.

Při CableGap nad 0 má díl Pozice bloky s dírami zvýšené až k desce modulu a díry začínají na jejich horní ploše.

Na zkušebním dílu se tak ověří:
- díry pro šroub (ScrewHoleDiameter): šroub M2,5 musí jít zašroubovat a držet;
- vůle lůžka kolem desek (Clearance): nejtěsnější je vysílač, ten zabere celé lůžko 34 x 31 mm;
- dutina: vývody všech prvků se do ní vejdou.

**Zkušební díl Vypínač** (`Test_piece_Switch`):
- lůžko desky XA007, konektory nahoře;
- pod lůžkem dutina 14,1 x 29,6 mm pro vývody;
- jedna díra pro šroub M2,5 vpravo od dutiny (7,25 mm od středu lůžka).

Na desce je pravá skupina zrcadlová, tam je díra vlevo.

**Zkušební díl Baterie 14500** (`Test_piece_Battery_14500`):
- lůžko kopírující průřez baterie;
- nad lůžkem a pod ním (podél dlouhých stran) dva průchozí otvory 2 x 15 mm pro pásek se suchým zipem (StrapSlot, StrapWidth);
- zespodu je spojuje drážka hluboká 1,5 mm (StrapDepth).

Žádná díra pro šroub tu není. Ověří se, že baterie jde do lůžka a pásek projde otvory a drážkou, aniž by se díl na stole kolébal.

**Zkušební díl Box AAA** (`Test_piece_Box_AAA`):
- obdélníkové lůžko na tělo boxu XA012 (62,9 x 37 mm plus vůle), bez děr pro šrouby;
- stejně jako u baterie 14500 dva otvory pro pásek nad lůžkem a pod ním a drážka zespodu;
- box se vkládá vzhůru nohama (vestavěný vypínač nahoře), kabel vede nad deskou.

Ověří se, že box jde do lůžka a pásek ho drží.

**Tisk drážky pro pásek:** drážka je stejně široká jako otvory (15 mm) a na koncích má stejný tvar, takže stěny otvorů jdou svisle od horní plochy až k podložce bez převisu. Strop drážky (1,5 mm nad podložkou, asi 15 x 33 mm) se tiskne jako most přes vzduch. Opírá se o oba boky drážky, vzdálené 15 mm, a konce ústí do otvorů pro pásek. Slicer ho natáhne bez podpěr, podpěry pod ním nejsou potřeba. Zaoblená hrana u otvorů (StrapRound) je malý převis do 0,2 mm.

## Přijímač: kotouče motoru a tolerance díry

Skript `CyberBrickReceiver` vytvoří vedle desky přijímače ke každému motoru 030 právě jeden kotouč (komponenta `Motor_discs`, tělesa `Disc_1`, `Disc_2`, ...). Kotouč se nalisuje na hřídel 1,5 mm, díra má výchozí průměr `DiscHole` 1,4 mm. Tisk naplocho, nábojem nahoru: pravý klik na těleso > Save As Mesh.

Jak pevně kotouč na hřídeli drží, záleží na tiskárně (díry malého průměru vycházejí menší). Proto je ve skupině Manufacturing volba **Test discs (hole tolerance)** (zkušební kotouče, `DiscHoleTest`):

1. Zaškrtnout Test discs a Generate. Vedle kotoučů motorů přibude komponenta `Test_discs` se třemi kotouči s dírou `DiscHole` − krok, `DiscHole` a `DiscHole` + krok (krok `DiscHoleStep`, výchozí 0,1 mm, tedy 1,3 / 1,4 / 1,5 mm). Kotouče jsou označené 1 / 2 / 3 výstupky u okraje naproti zářezu (1 = nejmenší díra), závěrečné okno vypíše průměry.
2. Vytisknout je a nasadit na hřídel motoru. Správný je kotouč, který jde nasadit rukou a při běhu motoru neprokluzuje.
3. Průměr jeho díry zapsat do `DiscHole` (skupina Manufacturing), zkušební kotouče vypnout a vygenerovat znovu. Když nesedí ani jeden, posunout `DiscHole` o krok směrem k lepšímu a zkoušku opakovat, případně zmenšit krok.

## Sítě pro ukázku osazení

Ukázka osazení (ShowModules 1) vkládá na desku zjednodušené sítě součástek. **Sítě nejsou v gitu ani v balíčku ke stažení; každý si je vyrobí sám jedním skriptem (v naklonovaném repozitáři i v rozbaleném balíčku, na Windows, macOS i Linuxu):**

```
python scripts/prepare_previews.py
```

Potřebuje Python 3 s balíčky ze `scripts/requirements.txt` (`pip install -r scripts/requirements.txt`); git není potřeba. Na macOS se místo `python` a `pip` píše `python3` a `pip3`.

Skript jde spustit znovu, stahuje jen to, co chybí. Postupně:
1. stáhne CAD modulů od Bambu (`scripts/download_cad.py`) a vyrobí z něj sítě modulů (`scripts/prepare_modules.py`, `fusion/common/modules/*.stl`), včetně tří pák serva (rovná, křížová, jednostranná) nasazených na hřídeli;
2. stáhne podklady projektu [CyberBrickSound](https://github.com/sourekv/CyberBrickSound) ve verzi (commitu) uvedené v `resources/sound/SOURCE.md` do `resources/sound/source/`, aby sítě odpovídaly datům projektu;
3. stáhne model ESP32-S3-Zero od Waveshare (STEP) do `resources/sound`;
4. vyrobí síť štítu zvukového modulu i s deskou Zero a sítě ozvučnice (`scripts/import_sound.py --meshes-only`, data v gitu nemění). Síť štítu potřebuje KiCad 8 nebo novější (`kicad-cli`; skript ho najde v obvyklé instalaci na Windows i macOS, jinak přes proměnnou `KICAD_DIR`); bez něj ji skript vynechá a napíše to, zbytek ukázky funguje.

Páku serva v ukázce přijímače vybírá volba **Servo horn (sample)** (`ServoHorn`) ve skupině Assembly: none = žádná, straight = rovná (výchozí), cross = křížová, single-sided = jednostranná. Páka je jen v ukázce, desku nemění.

Bez sítí se deska vygeneruje celá, jen ukázka osazení zůstane prázdná a závěrečné okno vypíše, co chybí.

**Proč sítě nejsou v gitu:** jde o cizí modely, které nemáme právo šířit dál ani pod licencí tohoto projektu:
- CAD modulů CyberBrick a sítě z něj odvozené patří Bambu Lab a podléhají jejím podmínkám; Bambu je zveřejňuje ke stažení na své wiki, ne k dalšímu šíření;
- model ESP32-S3-Zero zveřejňuje Waveshare bez uvedené licence;
- síť štítu obsahuje i 3D modely součástek z knihoven KiCadu a desku Zero.

Proto repozitář obsahuje jen skripty a data (JSON) a sítě se vyrábějí lokálně z původních zdrojů. Platí to pro všechny 3D modely v projektu: STL, STEP ani 3MF do gitu nepatří (`.gitignore`).

## Parametry

Výchozí hodnoty skupiny Manufacturing (díry pro šrouby, vůle, pásek) jsou ověřené tiskem celé desky 30. 11. 2026: moduly, vypínač i baterie s páskem sedí bez úprav. Zkušební díl Box AAA (TestPiece 2) je ověřený tiskem téhož dne: krabička na baterie AAA sedí správně. Zkušební díl Pozice se zvýšenými bloky (CableGap 4,5 mm, verze z6) je také ověřený: napájecí kabel projde dutinou pod modulem a šrouby v blocích drží.

| Parametr | Výchozí | Význam |
|---|---|---|
| SlotColumns | 4 | počet sloupců pozic |
| SlotRows | 3 | počet řad pozic |
| SwitchCount | 1 | počet vypínačů vedle každé baterie 14500 (box AAA má vypínač vestavěný) |
| PowerRowGap | 20 mm | mezera mezi lůžky baterií a vypínačů a spodní řadou pozic; celá je šachta na napájecí kabely a konektory se stěnou k lůžkům; nejméně ModuleGap |
| CableGap | 4,5 mm | mezera pod deskami modulů v pozicích pro kabel vedený horem; bloky s dírami jsou zvýšené až k desce modulu, kabel vede pod modulem dutinou, 0 = desky v lůžku |
| BatteryLeft | 1 | baterie vlevo: 0 žádná, 1 = 14500 7,4 V PC003 (s vypínačem XA007), 2 = box 3x AAA XA012 (vypínač vestavěný) |
| BatteryRight | 2 | baterie vpravo, zrcadlově: 0 žádná, 1 = 14500, 2 = box 3x AAA; je-li vyplněná jen jedna strana, baterie je uprostřed |
| BoardThickness | 10 mm | tloušťka desky |
| FloorThickness | 1,2 mm | nejtenčí dno pod dutinami a baterií |
| PcbRecess | 1,6 mm | hloubka lůžka desky plošného spoje |
| Clearance | 0,3 mm | vůle kolem desek plošných spojů a baterie |
| BedRound | 3 mm | zaoblení rohů lůžek pozic a vypínačů (kde to deska plošného spoje vyžaduje, menší) a stejně i vnějších rohů stěn mezi kanály a konců kanálů (0 = ostré) |
| Ledge | 1,2 mm | okraj lůžka, na kterém leží deska plošného spoje nad dutinou |
| BossDiameter | 6 mm | sloupek pod montážní dírou (v pozici se zmenší, kde by zasáhl do vývodů) |
| ScrewHoleDiameter | 2,2 mm | díra pro šroub M2,5 (závit se vyřízne do plastu) |
| ScrewHoleDepth | 6 mm | hloubka díry pro šroub |
| CavityMargin | 0,6 mm | rezerva pod vývody v dutině (dutina je hluboká podle vysílače, 6,8 mm) |
| ModuleGap | 7 mm | mezera mezi pozicemi a lůžky (vede v ní kanál) |
| Passages | 1 | 1 = kanály pro kabely přes celé mezery, dutiny do nich otevřené, 0 = bez kanálů |
| ChannelWidth | 4 mm | kanály nad mřížkou a pod ní jsou široké ModuleGap / 2 + ChannelWidth / 2, stěna k lůžkům baterie a vypínače je (ModuleGap - ChannelWidth) / 2 |
| EdgeMargin | 5 mm | okraj desky |
| RectOutline | 1 | obrys desky: 1 = obdélník se zaoblenými rohy, 0 = obálka prvků se zkosenými rohy |
| EdgeChamfer | 1 mm | zkosení horní a spodní obvodové hrany desky, 0 = bez zkosení |
| ShowModules | 1 | ukázka osazení: 0 = jen deska, 1 = zjednodušené meshe (rychlé), 2 = tělesa ze STEP (přesná, na kontrolu kolizí; jednou připravit, viz Spuštění ve Fusion bod 7) |
| Strap | 1 | 1 = pásek se suchým zipem přes baterii (otvory vedle lůžka a drážka zespodu), 0 = bez pásku |
| StrapWidth | 14 mm | šířka pásku (otvor je o 1 mm delší) |
| StrapSlot | 2 mm | šířka otvoru pro pásek |
| StrapDepth | 1,5 mm | hloubka drážky pro pásek na spodku desky, o tolik výš leží baterie |
| BatteryChamfer | 1 mm | zkosení horní hrany lůžka baterie a otvorů pro pásek, 0 = bez |
| StrapRound | 0,8 mm | zaoblení hrany, přes kterou se pásek ohýbá do drážky, 0 = bez |
| TestPiece | 1 | zkušební díly vpravo od desky: 0 = žádné, 1 = samostatný díl na každou součást použitou na desce (stejné typy jen jednou), 2 = všechny díly (pozice, vypínač, baterie 14500, box AAA), i když nejsou na desce |

## Skripty

| Skript | Co dělá |
|---|---|
| `scripts/prepare_previews.py` | připraví všechny sítě pro ukázku osazení, i v rozbaleném balíčku (viz Sítě pro ukázku osazení) |
| `scripts/download_cad.py` | stáhne CAD modely součástek z Bambu wiki do `resources/cad` |
| `scripts/measure_parts.py` | rozměry STL součástek |
| `scripts/analyze_pcbs.py` | obrysy desek a díry (`resources/pcb_analysis.json`) |
| `scripts/prepare_modules.py` | data modulů a zjednodušené náhledy do `fusion/common/modules` (společné pro všechny výrobky) |
| `scripts/common_slot_search.py` | hledá posunutí prvků pro společnou sadu děr |
| `scripts/common_slot.py` | kontrola jednotné pozice, obrázek `previews/common_slot.png` |
| `scripts/prepare_slot.py` | data jednotné pozice `fusion/common/modules/slot.json` (díry, dutina pozice, dutina vypínače) |
| `scripts/find_connectors.py` | výpis těles modulů, hledání konektorů |
| `scripts/preview_slot_posts.py` | obrázek dutiny pozice a lůžka vypínače `previews/slot_posts.png` |
| `scripts/preview_boss_options.py` | porovnání variant sloupků `previews/boss_options.png` |
| `scripts/preview_bed_corners.py` | zaoblení rohů lůžek proti obrysům desek `previews/bed_corners.png` |
| `scripts/cable_reach.py` | délka přívodu baterie a vzdálenosti k vypínači a vysílačům |
| `scripts/check_stl.py` | kontrola exportu z Fusion: rozměry, uzavřenost, tenká místa v řezech |
| `scripts/check_thin_top.py` | hledá tenká místa (pod 0,8 mm) nahoře a pod lůžky, na desce i zkušebním dílu |
| `scripts/check_sketch_profiles.py` | kontrola, že náčrty kanálů neuzavírají navíc plochu (simulace profilů Fusion) |
| `scripts/preview_battery_bed.py` | průřez lůžkem baterie `previews/battery_bed.png` |
| `scripts/ref_battery_bed.py` | rozbor lůžka baterie v referenční desce `previews/battery_reference.png` |
| `fusion/CyberBrickStepExport` | Fusion skript: STEP modulů uloží jako STL do `resources/step_stl` (pro ShowModules 2) |
| `scripts/align_step.py` | srovná STEP s STL, zapíše převod STEP do rámce desky (`step_to_board`) |
| `scripts/preview_modules.py` | obrázek modulů `previews/modules.png` |
| `scripts/preview_layout.py` | obrázek sestav desky `previews/layout_remote.png`; s argumentem `receiver` sestavy desky přijímače `previews/layout_receiver.png` (kreslí `scripts/preview_receiver.py`) |
| `scripts/preview_motor_disc.py` | kotouč na hřídel motoru 030 a řezy držáky motoru na desce přijímače (věž, motor nastojato) `previews/motor_disc.png` |
| `scripts/preview_receiver_concepts.py` | řez třemi pojetími desky přijímače (plná deska, kabely pod deskou, kabely nahoře) `previews/board_concepts.png` |
| `scripts/preview_test_holes.py` | mapa děr zkušebního dílu Pozice a prvků k nim `previews/test_piece_holes.png` |
| `scripts/mesh_info.py` | rozměry meshe z 3MF |
| `scripts/product.py` | seznam výrobků pro skripty; kontroly a náhledy berou jako první argument výrobek (`remote` = ovladač, výchozí) |
| `scripts/import_sound.py` | převezme štít a ozvučnici zvukového modulu z `..\CyberBrickSound` do `resources/sound` (JSON v gitu, STL jen lokálně); deska ESP32-S3-Zero se do sítě štítu přidá ze STEP modelu od Waveshare, který se jednou ručně stáhne do `resources/sound/ESP32-S3-Zero_v2.stp` ([odkaz](https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero_v2-138eb3753cf14afa3252058c380ca416.stp), git ho ignoruje) |
| `scripts/compare_stl.py` | porovná dva exporty z Fusion (rozměry, objem, největší odchylka povrchu) |
| `scripts/trace_fusion.py` | spustí Fusion skript bez Fusion a zapíše volání API; dva záznamy před změnou kódu a po ní musí být stejné; argument `receiver` pro desku přijímače |
| `scripts/rename_script_folders.py` | přejmenuje složky Fusion skriptů na `CyberBrickRemote`, `CyberBrickReceiver`, `CyberBrickStepExport` (jednou, 1. 12. 2026); ve Fusion pak skripty odebrat a přidat znovu |
| `scripts/rename_project.ps1` | přejmenuje složku projektu na `CyberBrickPrototyping` a zkopíruje paměť Claude (jednou, hotovo; postup v `DEVELOPMENT_SPEC_CS.md`, etapa 1) |

Sítě modulů `fusion/common/modules/*.stl` jsou odvozené z CAD od Bambu, a proto nejsou v gitu. Spolu se sítěmi zvukového modulu je vyrobí `scripts/prepare_previews.py` (viz Sítě pro ukázku osazení); bez nich se nevloží ukázka osazení ze sítí (ShowModules 1).

Pořadí při změně dat: `prepare_modules.py`, pak `prepare_slot.py`; pro ukázku ze STEP navíc `CyberBrickStepExport` ve Fusion a `align_step.py`.

Jak zadávat úpravy: `CHANGE_REQUESTS_CS.md`. Jak vyplnit `layout.py` (výchozí parametry a ukázkové osazení): `LAYOUT_EDITING_CS.md`.
