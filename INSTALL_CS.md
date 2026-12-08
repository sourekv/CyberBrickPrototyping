# Instalace do vlastního počítače

Česky | [English](INSTALL_EN.md) | Přehled projektu: [README.md](README.md#česky)

Návod pro každého, kdo si chce desku ovladače nebo přijímače CyberBrick vygenerovat ve svém Autodesk Fusion. Platí pro Windows i macOS.

## Co je potřeba

- **Autodesk Fusion** (dřív Fusion 360), stačí bezplatná licence pro osobní použití. Skripty běží v Pythonu, který má Fusion v sobě; nic dalšího se instalovat nemusí.
- Jen pro ukázku osazení (oranžové modely modulů na desce): Python 3 a volitelně KiCad (viz Ukázka osazení). Pro cestu B navíc Git.

## Cesta A: stáhnout balíček (doporučeno)

1. Otevřít stránku [posledního vydání](https://github.com/sourekv/CyberBrickPrototyping/releases/latest) a stáhnout soubor `CyberBrickPrototyping-<datum>.zip`.
2. Rozbalit ho do trvalého místa, třeba do `Dokumenty`. Vznikne složka `CyberBrickPrototyping-<datum>`; doporučuji ji přejmenovat na `CyberBrickPrototyping` (bez data), aby šla příští verze rozbalit na stejné místo a Fusion ji našel.
3. Složky uvnitř nechat pohromadě: skript výrobku si načítá sousední `fusion/common` a přijímač i `resources/sound`.
4. Ve Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (nebo klávesa Shift+S), u seznamu skriptů ikona **+** (Create/Link) a vybrat složku:
   - `fusion/CyberBrickRemote` pro desku ovladače,
   - `fusion/CyberBrickReceiver` pro desku přijímače.
5. Skript v seznamu vybrat a spustit (Run). Otevře se okno s nastavením (anglicky), hodnoty upravit a stisknout **Generate**. Vznikne nový design s deskou a zkušebními díly.
6. **Ukázka osazení:** sítě součástek pro ukázku (oranžové modely modulů na desce) v balíčku nejsou, jsou to cizí modely. Bez nich v okně zvolit **Sample fitting: no, board only**; kdo ukázku chce, vyrobí si sítě jednou podle oddílu Ukázka osazení níže. Kdo dostal od autora balíček s koncovkou `-full.zip`, má sítě už v něm a nic dalšího nepotřebuje.
7. Tisk: pravý klik na těleso `Board` (nebo `Test_piece_...`) > **Save As Mesh**, uložit jako STL nebo 3MF a otevřít v sliceru (Bambu Studio).

Podrobnosti o nastavení a tisku jsou v [návodu](MANUAL_CS.md).

### Nová verze

Stáhnout nový zip a jeho obsah rozbalit přes starou složku `CyberBrickPrototyping` (nahradit soubory; vyrobené sítě ukázky zůstanou). Fusion má složku připojenou podle cesty, takže skripty se aktualizují samy. Když se složka jmenuje jinak, ve Scripts and Add-Ins starý skript odebrat a nový připojit znovu (krok 4).

## Ukázka osazení (volitelné, jednou)

Sítě součástek si každý vyrobí sám z původních zdrojů (CAD od Bambu, model desky ESP32-S3-Zero od Waveshare, zvukový modul z projektu CyberBrickSound). Jde to v rozbaleném balíčku i v naklonovaném repozitáři, na Windows i macOS; git není potřeba.

1. Nainstalovat [Python 3](https://www.python.org).
2. Otevřít terminál (Windows: PowerShell, macOS: Terminál), přejít do složky projektu a nainstalovat balíčky Pythonu:
   ```
   cd Documents/CyberBrickPrototyping
   pip install -r scripts/requirements.txt
   ```
3. Vyrobit sítě (pár minut, stáhne asi 150 MB):
   ```
   python scripts/prepare_previews.py
   ```
   Na macOS se místo `python` a `pip` píše `python3` a `pip3`.
4. Síť štítu zvukového modulu (ukázka přijímače) potřebuje navíc [KiCad](https://www.kicad.org) 8 nebo novější, nainstalovaný na obvyklé místo; bez něj ukázka přijímače nemá štít, zbytek funguje. Po instalaci KiCadu skript spustit znovu.
5. Ve Fusion pak v okně skriptu nechat výchozí **Sample fitting: simplified meshes**.

## Cesta B: naklonovat repozitář

Pro ty, kdo chtějí pomocné skripty nebo sledovat vývoj.

1. Nainstalovat [Git](https://git-scm.com) a naklonovat repozitář:
   ```
   git clone https://github.com/sourekv/CyberBrickPrototyping.git
   ```
2. Ukázku osazení vyrobit podle předchozího oddílu (ve složce naklonovaného projektu).
3. Ve Fusion připojit skripty stejně jako v cestě A, krok 4 (složky `fusion/...` v naklonovaném projektu).
4. Aktualizace: ve složce projektu `git pull`; sítě se vyrábějí znovu jen při změně modulů.

## Když něco nejde

- **Skript se v seznamu neobjeví:** byla vybrána špatná složka. Připojuje se složka se souborem `CyberBrickRemote.py` (nebo `CyberBrickReceiver.py`), ne celý projekt.
- **Chyba při spuštění, že chybí `cb_fusion` nebo `modules.json`:** složka výrobku byla přesunuta bez sousední `fusion/common`. Nechat celý balíček pohromadě.
- **Závěrečné okno hlásí chybějící sítě (Preview ... could not be inserted):** ukázka osazení je zapnutá, ale sítě nejsou. Zvolit Sample fitting: no, board only, nebo je vyrobit (oddíl Ukázka osazení).
- **`pip` nebo `python` neznámý příkaz:** Python není nainstalovaný nebo není v cestě; na macOS použít `python3` a `pip3`, na Windows při instalaci Pythonu zaškrtnout Add python.exe to PATH.
