# Zadání: rozvoj projektu a platforma pro zvukový modul

Česky | [English](DEVELOPMENT_SPEC_EN.md)

Stav 30. 11. 2026. Zadání pro další práci: přejmenování projektu, společný kód pro více výrobků, rozvoj dálkového ovladače a nový výrobek, platforma pro testování zvukového modulu z projektu `CyberBrickSound`.

## Cíl

1. Z projektu „CyberBrick Prototyping Remote Control“ se stane společný projekt pro tištěné díly CyberBrick s více výrobky. První dva: **dálkový ovladač** (hotový, ověřený tiskem) a **platforma pro testování zvukového modulu** (nová).
2. Výrobky sdílejí kód, data modulů a kontrolní skripty ve `fusion/common` a `scripts/`. Každý výrobek má vlastní Fusion skript, okno nastavení a verzi.
3. Ovladač se přesunem nezmění: deska i zkušební díly vyjdou stejně jako ve verzi z6.

## Výchozí stav

**Dálkový ovladač** (`fusion/CyberBrickRemote`, verze z6):

- Celá výchozí deska je vytištěná a osazená. Moduly, vypínač i baterie 14500 s páskem sedí, výchozí hodnoty skupiny Manufacturing (výroba) platí.
- Ověřené jsou i zkušební díly Box AAA a Pozice se zvýšenými bloky (CableGap 4,5 mm).
- Data modulů: `modules/modules.json`, `modules/slot.json` a zjednodušené sítě `modules/*.stl`. Vyrábí je `scripts/prepare_modules.py` a `scripts/prepare_slot.py` z oficiálních CAD od Bambu (`scripts/download_cad.ps1`).

**Zvukový modul** (projekt `CyberBrickSound` v sousední složce `..\CyberBrickSound`, samostatný git, licence hardware CERN-OHL-S-2.0):

- Štít rev A: deska 29 x 30 mm, čtyři díry 2,7 mm s roztečí 23,0 x 24,0 mm, 3 mm od okrajů. Je to **stejný půdorys a stejné díry jako štít přijímače XA004**.
- Na štítu sedí v patici ESP32-S3-Zero (18 x 23,5 mm), celá sestava je vysoká asi 14 mm.
- J1 je pravoúhlý kolík S, V, G na straně s USB. Kabel z něj vede do konektoru S4 přijímače a přivádí data i napájení.
- J2 je JST SH 1,0 mm pro reproduktor, na protější straně. Kabel IC007 má 20 cm.
- USB-C a tlačítka Boot/Reset desky Zero musí zůstat přístupné. Stavová RGB LED a červená LED napájení mají být vidět.
- Ozvučnice pro 40mm reproduktor (`hardware/speaker_box/`): válec se závitovým víčkem, průměr 46,7 mm, výška 53,8 mm (30 ml) nebo 39,2 mm (15 ml), víčko 51,5 x 10 mm. Kabel vychází bokem.
- Odběr modulu je asi 57 mA naprázdno a 105 mA při plném plynu, napájení jde z konektoru S4 přijímače (4,94 V).

**Přijímač XA003 + XA004**: model CAD stahuje `scripts/download_cad.ps1` (commit 705906b). Půdorys je 29 x 30 mm, výška sestavy 21,5 mm.

## Etapa 1: přejmenování projektu

Nový název: **`CyberBrickPrototyping`**, složka `CyberBrickPrototyping` vedle ostatních projektů (`..\CyberBrickPrototyping`).

1. Složku přejmenovat ve chvíli, kdy v ní neběží žádná konverzace Claude ani Fusion. Git historie zůstane, protože se přejmenuje celá složka i s `.git`.
2. Ve Fusion odpojit `fusion/CyberBrick_Remote` a `fusion/CyberBrick_StepExport` ze staré cesty a znovu připojit z nové (Scripts and Add-Ins > ikona +).
3. Paměť Claude pro projekt je uložená podle cesty ke složce. Soubory z `%USERPROFILE%\.claude\projects\<stará cesta>\memory\` (cesta ke složce, v níž je každý znak kromě písmen a číslic nahrazený pomlčkou) zkopírovat do složky nové cesty a pokračovat v konverzaci otevřené v nové složce.
4. Dokumentaci rozdělit:
   - `README.md` (dvojjazyčný, od 6. 12. 2026; dřív `README_CS.md` a `README_EN.md`): přehled projektu, seznam výrobků, společné části a odkazy;
   - `MANUAL_CS.md` / `MANUAL_EN.md` zůstane návodem k dálkovému ovladači, nadpis „Dálkový ovladač“;
   - nový návod `RECEIVER_CS.md` / `RECEIVER_EN.md` k desce přijímače;
   - `CHANGE_REQUESTS` a `LAYOUT_EDITING` platí pro oba výrobky, slovník doplnit o nové pojmy.
5. Absolutní cesty ve skriptech a dokumentech nahradit relativními. Výskyty najde `git grep "Prototyping Remote"`.
6. Ve výchozích hodnotách Fusion se nic nemění. Komponenty `Remote_board` a `Test_piece_...` zůstanou, jak jsou.

Hotovo, když: skripty ve Fusion jdou spustit z nové cesty, `git log` ukazuje celou historii a v repozitáři nezůstala stará cesta.

## Etapa 2: společný kód `fusion/common`

Fusion načítá skript jen z jeho vlastní složky. Každý skript si proto na začátku přidá do `sys.path` složku `../common`.

Přesune se do `fusion/common`:

- data a sítě modulů: `modules/` (`modules.json`, `slot.json`, `*.stl`);
- geometrie a výpočty, které nejsou vázané na ovladač: obrysy cest (`cavity_path`, `flip_path`, `item_radii`), lůžko vypínače, lůžko baterie 14500 a boxu AAA, pásek, zaoblení a zkosení, kanály a zvýšené bloky;
- stavba těles ve Fusion, která se opakuje: kreslení cest, vytažení, zaoblení, vzhled ukázky osazení, import sítí a STEP, okno nastavení (sestavené z `DIALOG_*` daného výrobku), závěrečné okno s verzí.

Ve `fusion/CyberBrickRemote` zůstane jen to, co patří ovladači: `layout.py` s PARAMS, PREVIEW, mřížkou pozic a umístěním baterií a skript, který z toho postaví desku.

Skripty v `scripts/` zůstávají společné a dostanou parametr výrobku, kde je to potřeba (`check_stl.py`, `check_thin_top.py`, `cable_reach.py`, `preview_layout.py`).

Pravidla:

- **Ovladač se nesmí změnit.** Před přesunem uložit referenci: náhled `previews/layout_remote.png`, výstup `check_thin_top.py` a síť desky a zkušebních dílů z náhledového výpočtu. Po přesunu porovnat. Ve Fusion pak jedno spuštění s výchozími hodnotami a STL porovnat s `Deska_ovladace.stl` z verze z6 (dřívější název, dnes `Remote_board`) (`check_stl.py`, odchylka 0).
- `VERSION` ovladače se změní jen v textu (např. „2026-12 a, společný kód“). Geometrie zůstává z6.
- `CyberBrickStepExport` a `align_step.py` začnou pracovat se společnými daty modulů.

Hotovo, když: ovladač vyjde stejně (porovnání výše) a druhý skript může načíst společné části bez kopírování.

**Stav 30. 11. 2026:** hotovo a ověřeno ve Fusion. Deska i čtyři zkušební díly vygenerované verzí 2026-12 a jsou shodné s exporty verze z6 (`scripts/compare_stl.py`: odchylka povrchu 0,0000 mm, stejný objem).

- Ve `fusion/common` je `cb_geometry.py` (geometrie), `cb_fusion.py` (stavba ve Fusion, ukázka osazení, okno nastavení) a `modules/`.
- Ovladač si `layout.py` načítá pod vlastním jménem `layout_remote`, protože Fusion spouští všechny skripty v jednom Pythonu a druhý `layout.py` by se jinak zaměnil.
- Bez Fusion porovnáno: `scripts/trace_fusion.py` zaznamenal volání Fusion API pro čtyři sestavy. Záznam je stejný jako před přesunem, liší se jen text verze. `check_thin_top.py`, `cable_reach.py` i obrázek `layout_remote.png` (po pixelech) vychází stejně.
- Skripty v `scripts/` čtou data z `fusion/common/modules`. Kontroly a náhledy berou jako první argument výrobek (`scripts/product.py`).

## Etapa 3: rozvoj dálkového ovladače

Bez změny tvaru ověřeného tiskem. Body k rozhodnutí jsou označené.

1. **Ovládání pro zvukový modul.** Konfigurace kamionu `Truck_with_Engine_Sound_Data.json` používá tyto ovládací prvky:
   - L3 (levá páčka nahoru a dolů): plyn;
   - L1 (levý třípolohový přepínač na rameni): zapalování;
   - R1 (pravá páčka na rameni): klakson;
   - L2: automatický start programu na přijímači;
   - K1 dlouze: ruční start programu.

   Na prototypovém ovladači odpovídá třípolohovému přepínači kolébka XA010, páčce joystick. Přidat do PREVIEW ukázkové osazení „Zvuk“: dvouosý joystick (L2, L3), kolébka (L1), jednoosý joystick nebo tlačítko (R1), tlačítko (K1) a vysílač. K tomu tabulku, který modul se zapojí do kterého konektoru vysílače. **K rozhodnutí:** jestli rozložení odpovídá skutečnému ovladači CyberBrick (levá a pravá strana), nebo stačí libovolné.
2. **`cable_reach.py` pro obě baterie.** Teď počítá jen s první baterií.
3. **Ukázka osazení ze STEP (ShowModules 2).** Postup existuje, ale zatím ho nikdo nespustil. Po etapě 2 spustit a ověřit odchylku pod 0,2 mm.
4. **Nový typ lůžka „Pozice přijímače“** (vznikne pro platformu, viz etapa 4) může nabídnout i ovladač, třeba pro přijímač na stole při ladění. **K rozhodnutí:** jestli ho na ovladači chceš.

## Etapa 4: deska přijímače (platforma pro testování zvukového modulu)

**Rozhodnuto 1. 12. 2026:** výrobek se jmenuje **přijímač**, protějšek ovladače: deska s přijímačem a výstupními díly (zvukový modul, serva, motory, světla). Fusion skript `fusion/CyberBrickReceiver`, komponenta `Receiver_board`, argument skriptů `receiver`.

Nový skript `fusion/CyberBrickReceiver` s vlastním `layout.py` (PARAMS, PREVIEW, DIALOG_*), komponenta `Receiver_board`, zkušební díly `Test_piece_...` stejně jako u ovladače.

**Inspirace:** [CyberBrick TestStation](https://makerworld.com/en/models/1540216-cyberbrick-teststation) na MakerWorld (autor hargo). Deska 100 x 100 mm pro všechny výstupní díly sady: nahoře čtyři serva nastojato s ukazateli na páčkách a vedle nich baterie, uprostřed dva LED huby s RGB LED v drážkách, dole dva motory 030 v držácích zasunutých do drážek, mezi nimi přijímač a vpravo vypínač. Přijímač a LED huby jsou v pouzdrech bez šroubů, kabely vede vodítko. Prohlédnuto 30. 11. 2026, soubory jsme nestahovali.

**Účel:** zvukový modul běží na stole s přijímačem, reproduktorem a napájením, bez modelu. Platforma slouží k ladění firmwaru a zvukových sad, k měření odběru a k dlouhé zkoušce napájení (bod „Long power test with the motor running“ v `roadmap.md` projektu `CyberBrickSound`).

**Součásti a lůžka** (položky označené „k rozhodnutí“ ještě nejsou potvrzené):

| Součást | Lůžko | Poznámka |
|---|---|---|
| Přijímač XA003 + XA004 | nová „pozice přijímače“: 29 x 30 mm, 4 díry pro M2,5 s roztečí 23 x 24 mm, dutina pod deskou pro vývody, zvýšené bloky podle CableGap | konektory S1 až S4, M1, M2 a napájecí vstup XH musí zůstat přístupné, vstup napájení z vypínače |
| Štít zvukového modulu rev A | stejná pozice přijímače | J1 a USB-C k okraji desky, aby šel připojit kabel k počítači; J2 k ozvučnici; LED vidět shora |
| Ozvučnice 30 ml nebo 15 ml | kolébka nebo kruhové lůžko pro válec 46,7 mm, pevně (pásek se suchým zipem jako u baterie, nebo objímka) | otvor reproduktoru volný; **rozhodnuto 1. 12. 2026:** ozvučnice jen stojící v prstenci, ležící varianta zrušená |
| Baterie a vypínač | lůžka z ovladače (14500 s vypínačem XA007, nebo box AAA) | **k rozhodnutí:** typ a počet |
| Motory, serva a světla | lůžka nebo držáky (rozhodnuto 30. 11. 2026: platforma je chce) | motor na M1 / M2, servo na S1 až S3 (S4 bere zvukový modul), světla (LED huby s RGB LED); zkouška napájení s motorem v chodu. Rozhodnuto 30. 11. 2026: počty jsou parametry jako u ovladače, výchozí podle TestStation |

**Rozložení a kabely:**

- Kabel z J1 do S4 je krátký, pozice přijímače a zvukového modulu leží vedle sebe a konektory k sobě. Kabel z J2 do ozvučnice má nejvýš 20 cm (IC007).
- Kabely leží na desce mezi držáky a vedou nejkratší cestou (rozhodnuto 1. 12. 2026, pojetí desky viz Postup bod 1).
- USB-C desky Zero vede k okraji platformy, aby šel zapojit kabel bez sundání modulu. Boot/Reset musí jít stisknout.
- Ozvučnice nesmí být zakrytá a nesmí přenášet chvění do desek. Rozhodnuto 1. 12. 2026: ozvučnice se od desky oddělí, materiál zatím není určený (možnosti v otevřených otázkách).

**Parametry** (návrh, pojmenování jako u ovladače):

| Parametr | Výchozí | Význam |
|---|---|---|
| Receivers | 1 | počet přijímačů, jeden na každý vysílač: 1 nebo 2 (od 2. 12. 2026), každý ve vlastní řadě |
| SoundModules | 1 | počet zvukových modulů 0 až 2, nejvýš jeden na přijímač, každý vedle svého přijímače; 0 = bez zvukového modulu a ozvučnice (rozhodnuto 1. 12. 2026, od 2. 12. 2026 nejvýš 2) |
| SpeakerBox | 30 | ozvučnice: 30 ml, 15 ml, 0 = jen reproduktor bez ozvučnice; jen se zvukovým modulem |
| Battery, Battery2 | 1, 0 | až dvě baterie v řadě napájení (od 2. 12. 2026), každá 0 žádná (napájení z USB), 1 = 14500 s vlastním vypínačem, 2 = box AAA; dvě 14500 mají dva vypínače |
| Servos | 3 | počet serv 1 až 6: přijímač bez zvukového modulu bere 4 serva, se zvukovým modulem 3 (S4 bere zvukový modul), na desce nejvýš 6 (od 2. 12. 2026); pro každý přijímač jedna řada serv, serva se rozdělí rovnoměrně; okno nastavení vrátí víc serv na to, co přijímače vezmou |
| Motors | 2 | počet motorů 030 v držácích (M1, M2) |
| LedHubs | 2 | počet LED hubů s RGB LED |
| BoardThickness, RimHeight, RimWidth | 3, 7, 2,4 mm | tenká základní deska s okrajem nahoře; držáky z ní vystupují; okraj je od 3. 12. 2026 vysoký 7 mm (dřív 6), aby byl v rovině s blokem baterií a vypínačů (`TrayHeight` 10 mm) jako plochá deska ovladače |
| Clearance, ScrewHoleDiameter, pásek a ostatní z Výroby | jako ovladač | stejné hodnoty ověřené tiskem |
| TestPiece | 1 | zkušební díly: pozice přijímače, blok serva a držák motoru (kotouče motoru jsou vždy, jeden na každý motor) |

**Podklady:**

- **Stav 30. 11. 2026:** přijímač je v datech modulů jako `RX` (`prepare_modules.py`): deska XA004 29 x 30 mm, díry 2,7 mm na ±11,5 / ±12,0 mm, stejné jako u štítu zvukového modulu, takže oba sednou na stejné lůžko. Podle CAD jsou kolíkové lišty a konektory nad deskou (až 10,8 mm, hroty kolíků) a jádro XA003 visí pod ní (10,7 mm). Potvrzeno 30. 11. 2026: jádro XA003 je opravdu pod deskou XA004. Lůžko přijímače proto potřebuje pod deskou dutinu asi 11 mm (zvýšené bloky podle CableGap).
- **Stav 30. 11. 2026:** serva, motory a světla jsou v datech modulů (CAD stahuje `download_cad.ps1`):
  - `SRV` servo 9g PG001/PG002: tělo 22,9 x 12,0 mm, úchyty 32,5 mm tloušťky 2,3 mm. Rámec má Z = 0 na spodku úchytů a hřídel nahoře (o 5,3 mm mimo střed těla). Pod úchyty je 16,3 mm těla, nad nimi 14,5 mm. Kabel vychází na +X, 11 mm pod úchyty.
  - `MOT` motor 030 LA024: plechovka 15,5 mm s ploškami na 12 mm, délka 18,6 mm. Hřídel má 1,5 x 8,4 mm, vzadu je 25 mm vývodů a konektoru SH1.0. Motor leží na plošce.
  - **Kotouč na motoru (schváleno 1. 12. 2026, místo kola s převodovkou):** tištěný kotouč nasazený přímo na hřídel motoru 030, aby byl vidět směr a rychlost otáčení. Průměr 24 mm, tloušťka 1,2 mm, náboj 4,5 x 6 mm s dírou 1,4 mm na hřídel 1,5 mm (nalisování, doladit zkušebním tiskem). Tři spirálové průřezy ukazují směr (při otáčení se zdají běžet dovnitř nebo ven), jeden zářez na obvodu je značka pro počítání otáček (zpomalené video, stroboskop, optický otáčkoměr). Rozhodnuto 1. 12. 2026: motor stojí vždy nastojato, varianta naležato je zrušená (parametr `MotorStanding` odpadl). 1 = motor stojí hřídelí nahoru ve vyvýšeném bloku (`MotorBlockHeight` 20,5 mm), kotouč je vodorovně nahoře a vývody vedou dnem bloku do kanálu; 0 = motor leží na plošce (spona přes plechovku), kotouč stojí svisle před ním a zasahuje do štěrbiny v desce hluboké asi 7 mm. Parametry `Disc*` v `layout.py`, náhled `python scripts/preview_motor_disc.py` (`previews/motor_disc.png`).
  - `LH` LED hub XA006: proužek 28 x 6 mm s jednou dírou 2,7 mm, součástky do 4,8 mm.
  - `LED` RGBW LED KB003: destička 6 x 6 x 1 mm, celkem 2,9 mm.

- přijímač: oficiální CAD (`resources/cad/cad_remote_control_receiver-xa003-xa004`), zpracovat `prepare_modules.py` do `fusion/common/modules`;
- štít zvukového modulu a ozvučnice: převezme je skript `scripts/import_sound.py` z projektu `CyberBrickSound` do `resources/sound/` (viz etapa 5).

**Postup:**

1. Náhled rozložení (`scripts/preview_layout.py` pro platformu) a schválení. **Stav 1. 12. 2026:** první návrh je hotový (`fusion/CyberBrickReceiver/layout.py`, `python scripts/preview_layout.py receiver`, obrázek `previews/layout_receiver.png`). Řady odpředu: napájení, přijímač se zvukovým modulem a ozvučnicí, motory a LED huby, serva. Výchozí sestava má 134 x 166 mm (motory nastojato, stav po desce s okrajem). Čeká na schválení.
   **Rozhodnuto 1. 12. 2026:** serva stojí ve vyvýšených blocích (`ServoBlockHeight` 18 mm, tělo pod úchyty má 16,3 mm), zbytek desky zůstává 10 mm. Ozvučnice jen stojící v prstenci (ležící varianta a `SpeakerLying` zrušeny 1. 12. 2026), bez pásku. Počet LED u hubu je volitelný 1 až 4 (`LedsPerHub`, LED jednoho hubu v mřížce 2 x 2).
   **Rozhodnuto 1. 12. 2026 (pojetí desky, varianta C):** deska přijímače je tenká základní deska (`BoardThickness` 3 mm) s okrajem nahoře po obvodu (`RimHeight` 6 mm, `RimWidth` 2,4 mm). Vše, co drží díly, z desky vystupuje nahoru, nic se do ní nezahlubuje, takže kabely leží na desce mezi držáky. Délky kabelů neznáme, proto mají vést nejkratší cestou: rozložení je co nejkompaktnější (`ModuleGap` 5 mm, `RowGap` 6 mm), přijímač je v prostřední řadě. Držáky (`holders()` v `layout.py`): přijímač a štít na čtyřech sloupcích 11,2 mm nad deskou (jádro XA003 pod deskou), vypínač ve vaničce jako na ovladači (viz níže), baterie ve vaničce jako na ovladači (viz níže), ozvučnice stojící v prstenci (`SpeakerRingHeight` 11 mm nad deskou, o 5 mm vyšší než dřív; ležící varianta zrušená 1. 12. 2026), servo v bloku (`ServoBlockHeight` 17 mm nad deskou) s kapsou, úchyty leží nahoře bez šroubů, zářez pro kabel otevřený shora až k desce (servo se s kabelem vloží shora; rozhodnuto 1. 12. 2026), motor nastojato ve věži (`MotorBlockHeight` 31 mm: pod plechovkou zadní víčko a konektor 10,7 mm, plechovka na římse, okno pro kabel dopředu), LED hub na dvou podložkách se šroubem, LED v nízkém rámečku s mezerou pro kabel. Pásek přes baterii a ozvučnici prochází dvěma otvory v desce vedle stěn a drážkou zespodu. Náhled řezu variant `python scripts/preview_receiver_concepts.py` (`previews/board_concepts.png`). **Upřesněno 1. 12. 2026:** otvory pro pásek jako na ovladači (zaoblené vnější rohy, horní hrana zkosená `BatteryChamfer` 1 mm, hrana do drážky zaoblená `StrapRound` 0,8 mm). Vanička baterie je úplně stejná jako na ovladači (rozhodnuto 1. 12. 2026): blok na desce vysoký jako deska ovladače (`TrayHeight` 10 mm od spodku), v něm lůžko ovladače beze změny (pro 14500 podle průřezu článku, pro box 3x AAA rovné, dno `FloorThickness` 1,2 mm nad drážkou), otvory pro pásek, drážka zespodu, zkosení a zaoblení; Fusion skript volá stejnou funkci `cb_fusion.battery_beds` jako ovladač. Výšku prstence ozvučnice určuje `SpeakerRingHeight` (dřív `BatteryWall`). Stejně tak vypínač: blok stejně vysoký (`TrayHeight`), v něm lůžko vypínače z ovladače (zahloubení `PcbRecess` 1,6 mm, zaoblená dutina z `slot.json`, díra pro šroub, rohy `BedRound`), skript volá `cb_fusion.switch_beds` jako ovladač. Zaoblení vypouklých hran nad deskou (dřív `HolderRound` 0,4 mm) je zrušené 2. 12. 2026, hrany držáků zůstávají ostré. Vaničky baterie a vypínače jsou od 2. 12. 2026 tvarované jako zkušební díl baterie ovladače: vnější rohy zaoblené poloměrem stěny (`HolderWall`); horní vnější hrana obou vaniček i prstence ozvučnice je zkosená `EdgeChamfer` 1 mm, hrany lůžek a otvoru prstence uvnitř zkosené nejsou. Od 3. 12. 2026 stojí všechny baterie a vypínače řady napájení v jednom společném bloku, jako lůžka v desce ovladače (`power_blocks()` v `layout.py`): blok vyplní přední část desky vlevo, vpravo i vepředu až k okraji (spojený s ním), vzadu končí za vaničkami, bez zkosení; mezery mezi bateriemi a vypínači jsou plné. Blok je vysoký jako deska ovladače (`TrayHeight` 10 mm) a v rovině s okrajem desky (`RimHeight` 7 mm), aby byl co nejvíc shodný s ovladačem; lůžka jsou stejná jako na ovladači. Zkosený zůstává jen prstenec ozvučnice. Stejně jako vanička baterie mají zaoblené vnější svislé hrany i bloky serv, věže motorů a rámečky LED (poloměr stěny `HolderWall` 2,4 mm), bez zkosení; stěna rámečku LED je proto silná jako ostatní držáky (dřív 1,2 mm). Ozvučnice pásek nemá (stojící se jím chytit nedá), drží ji jen prstenec; pásek má jen baterie. Sloupky přijímače a štítu jsou jako na ovladači dva zvýšené bloky, vlevo a vpravo: vždy dva sloupky se šrouby spojené lištou pod okrajem desky do jednoho tvaru, vepředu a vzadu otevřené; jádro XA003 visí mezi bloky (odstup 0,9 mm ověřený na CAD). Podložky LED hubu jsou jeden tvar pod celým hubem. LED leží na podstavci ve výšce konektorů namontovaného hubu (destička 5,5 mm nad deskou), držák je otočený o 90°, mezera pro kabel míří dopředu. Přijímač je otočený o 180°: napájecí konektor na zadní hraně XA004 míří k řadě s baterií a vypínačem, napájecí kabel vede po desce nejkratší cestou (jako vysílače u vypínače na ovladači). Ukázka osazení ukazuje i štít zvukového modulu (síť z KiCadu `resources/sound/shield.stl`, jen lokálně, vyrobí ji `scripts/import_sound.py`; od 1. 12. 2026 i s deskou ESP32-S3-Zero ze STEP modelu od Waveshare, posazenou na lištách 2,5 mm nad paticemi, spodek desky Zero 12,6 mm nad spodkem štítu) a LED hub otočený o 90°; motor stojí ve věži hřídelí nahoru (síť `MOT_standing.stl` bez volných vývodů, vyrobí ji `scripts/prepare_modules.py`); na servech je páka (`ServoHorn`: žádná, rovná, křížová, jednostranná; sítě z CAD od Bambu); ozvučnice stojí v prstenci s našroubovaným víčkem, otvorem pro kabel ke zvukovému modulu (sítě z CyberBrickSound v `resources/sound`).
2. Zkušební díl pozice přijímače, tisk a zkouška se štítem i přijímačem. **Stav 1. 12. 2026:** Fusion skript `fusion/CyberBrickReceiver/CyberBrickReceiver.py` (verze 2026-12 a) staví obrys desky s pozicemi přijímače a zkušební díly. Pozice: deska přijímače nebo štítu leží na čtyřech rohových sloupcích `CableGap` nad horní plochou (kabel vede pod ní), jádro XA003 zasahuje do dutiny hluboké 6,7 mm, šrouby M2,5 do sloupků; sloupky mají od jádra odstup 0,9 mm. Kotouče: ke každému motoru právě jeden (komponenta `Motor_discs`, díra `DiscHole`), pro výrobní toleranci díry volitelně tři zkušební kotouče `DiscHoleTest` s dírou `DiscHole` − / 0 / + `DiscHoleStep` (0,1 mm), označené 1 / 2 / 3 výstupky (postup v návodu); tisk naplocho nábojem nahoru. Ověřeno bez Fusion (`scripts/trace_fusion.py receiver`), čeká na spuštění ve Fusion a zkušební tisk. Lůžka baterie, ozvučnice, serv, motorů a LED přijdou v další verzi. **Stav 1. 12. 2026, verze 2026-12 b:** skript staví celou desku podle pojetí C (tenká deska s okrajem a držáky) a zkušební díly pozice přijímače, bloku serva, držáku motoru a kotouče motorů; ověřeno bez Fusion (`trace_fusion.py receiver`, čtyři sestavy), čeká na spuštění ve Fusion a zkušební tisk.
3. Celá platforma ve Fusion, kontrola `check_stl.py` a `check_thin_top.py`, tisk.

Hotovo, když: na vytištěné platformě je přijímač, zvukový modul, ozvučnice a napájení, kabely vedou po desce nejkratší cestou, USB-C a Boot/Reset jdou použít a modul hraje podle ovladače.

## Etapa 5: propojení s projektem CyberBrickSound

- V `CyberBrickSound` se platforma uvede v `docs/roadmap.md` (test fixture) a v `hardware/README.md` jako odkaz na tento projekt, ne jako kopie.
- Podklady převezme **kopírovací skript `scripts/import_sound.py`** (rozhodnuto 30. 11. 2026, místo git submodule). Skript načte projekt `CyberBrickSound` ze sousední složky (`..\CyberBrickSound`, jinou cestu jde zadat parametrem) a zapíše do `resources/sound/`:
  - z `hardware/shield/shield.kicad_pcb`: obrys desky, díry a polohy a směry konektorů J1, J2, USB-C desky Zero a tlačítek Boot/Reset, uloží je jako `shield.json`;
  - export STEP štítu přes `kicad-cli` (jako `tools/make_shield_3d_kicad.py`), z něj STL pro ukázku osazení a výšky součástek nad deskou i pod ní;
  - z `hardware/speaker_box/`: rozměry ozvučnice ze `speaker_box.scad` (průměr, výšky 15 a 30 ml, víčko, poloha otvoru pro kabel) do `speaker_box.json` a STL ozvučnice a víčka;
  - `SOURCE.md`: odkud podklady jsou, hash commitu `CyberBrickSound`, datum převzetí a licence CERN-OHL-S-2.0.
- Převzatá data (`shield.json`, `speaker_box.json`, `SOURCE.md`) jsou v gitu tohoto projektu, takže projekt jde použít i bez sousední složky. Sítě STL štítu a ozvučnice jsou jen lokálně, jako všechny 3D modely (rozhodnuto 30. 11. 2026), a vyrobí je tentýž skript. Po změně štítu (rev B a další) nebo ozvučnice stačí skript spustit znovu a změny jsou vidět v `git diff`.
- **Stav 30. 11. 2026:** `scripts/import_sound.py` je hotový. Převzal štít rev A (commit `9607f06` projektu `CyberBrickSound`): deska 29 x 30 x 1,6 mm, díry 2,7 mm s roztečí 23 x 24 mm, J1 a USB-C desky Zero na horní straně, J2 na dolní, součástky štítu sahají 10,1 mm nad spodek desky a 1,5 mm pod něj. Zero leží v paticích 10,1 až 11,1 mm nad spodkem štítu. Tloušťka Zero, velikost USB-C a pás tlačítek Boot a Reset jsou typické hodnoty, ne údaje z podkladů. Ozvučnice: průměr 44,4 mm (závit 46,8 mm), výška 39,2 mm (15 ml) a 53,8 mm (30 ml), s víčkem o 10,3 mm víc.
- Soubory v `resources/sound/` se ručně neupravují. Hodnoty, které v `CyberBrickSound` nejsou (například vůle), patří do PARAMS platformy, ne do převzatých souborů.
- **Rozhodnuto 30. 11. 2026:** hardware tohoto projektu přebírá licenci hardwaru `CyberBrickSound`, CERN-OHL-S-2.0 (`LICENSE_HARDWARE`, oddíl Licence v README). **Rozhodnuto 1. 12. 2026:** pomocné skripty jsou pod GNU GPL v3 nebo novější (`LICENSE`) a dokumentace pod CC BY-SA 4.0 (`LICENSE_DOCS`), stejně jako v `CyberBrickSound`. **Rozhodnuto 8. 12. 2026:** zjednodušeno na dvě licence: všechen kód včetně Fusion skriptů (`fusion/`) pod GNU GPL v3 nebo novější, dokumentace, obrázky a tištěné díly (STL, 3MF) pod CC BY-SA 4.0. Důvod: „hardware“ tohoto projektu je kód, který geometrii generuje, a vytištěný funkční díl autorské právo skoro nechrání, takže samostatná licence hardwaru nic nepřidávala. `LICENSE_HARDWARE` (CERN-OHL-S-2.0) zůstává jen pro podklady převzaté z `CyberBrickSound` (`resources/sound/`).

## Otevřené otázky

1. Součásti platformy: baterie, vypínač, jedna nebo dvě ozvučnice; počet a typy motorů, serv a světel (že na platformě budou, je rozhodnuto).
2. Čím ozvučnici oddělit od desky. Rozhodnuto 1. 12. 2026: oddělí se, ozvučnice stojí (ležící varianta zrušená); materiál zatím není určený. Možnosti: například pryž (průchodky nebo nožky), tištěný kroužek nebo podložka z TPU 95A (jde vyrobit parametricky s deskou), pěnová páska (EVA, neopren), plsť, podložky ze Sorbothanu.
3. Ukázkové osazení ovladače „Zvuk“: rozložení podle skutečného ovladače CyberBrick, nebo libovolné.
4. Pozice přijímače i na ovladači.
5. Licence: vyřešeno 1. 12. 2026, zjednodušeno 8. 12. 2026 (kód GPL v3 nebo novější, ostatní CC BY-SA 4.0; podklady z `CyberBrickSound` CERN-OHL-S-2.0).
