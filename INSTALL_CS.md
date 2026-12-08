# Instalace do vlastního počítače

Česky | [English](INSTALL_EN.md) | Přehled projektu: [README.md](README.md#česky)

Návod pro každého, kdo si chce desku ovladače nebo přijímače CyberBrick vygenerovat ve svém Autodesk Fusion. Platí pro Windows i macOS.

## Co je potřeba

- **Autodesk Fusion** (dřív Fusion 360), stačí bezplatná licence pro osobní použití. Skripty běží v Pythonu, který má Fusion v sobě; nic dalšího se instalovat nemusí.
- Pro cestu B navíc Git, Python 3 a volitelně KiCad (viz níže).

## Cesta A: stáhnout balíček (doporučeno)

1. Otevřít stránku [posledního vydání](https://github.com/sourekv/CyberBrickPrototyping/releases/latest) a stáhnout soubor `CyberBrickPrototyping-<datum>.zip`.
2. Rozbalit ho do trvalého místa, třeba do `Dokumenty`. Vznikne složka `CyberBrickPrototyping-<datum>`; doporučuji ji přejmenovat na `CyberBrickPrototyping` (bez data), aby šla příští verze rozbalit na stejné místo a Fusion ji našel.
3. Složky uvnitř nechat pohromadě: skript výrobku si načítá sousední `fusion/common` a přijímač i `resources/sound`.
4. Ve Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (nebo klávesa Shift+S), u seznamu skriptů ikona **+** (Create/Link) a vybrat složku:
   - `fusion/CyberBrickRemote` pro desku ovladače,
   - `fusion/CyberBrickReceiver` pro desku přijímače.
5. Skript v seznamu vybrat a spustit (Run). Otevře se okno s nastavením (anglicky), hodnoty upravit a stisknout **Generate**. Vznikne nový design s deskou a zkušebními díly.
6. **Ukázka osazení:** sítě součástek pro ukázku (oranžové modely modulů na desce) v balíčku nejsou, jsou to cizí modely. V okně proto zvolit **Sample fitting: no, board only**. Kdo ukázku chce, použije cestu B.
7. Tisk: pravý klik na těleso `Board` (nebo `Test_piece_...`) > **Save As Mesh**, uložit jako STL nebo 3MF a otevřít v sliceru (Bambu Studio).

Podrobnosti o nastavení a tisku jsou v [návodu](MANUAL_CS.md).

### Nová verze

Stáhnout nový zip a jeho obsah rozbalit přes starou složku `CyberBrickPrototyping` (nahradit soubory). Fusion má složku připojenou podle cesty, takže skripty se aktualizují samy. Když se složka jmenuje jinak, ve Scripts and Add-Ins starý skript odebrat a nový připojit znovu (krok 4).

## Cesta B: naklonovat repozitář (s ukázkou osazení)

Pro ty, kdo chtějí ukázku osazení, pomocné skripty nebo sledovat vývoj.

1. Nainstalovat [Git](https://git-scm.com) a [Python 3](https://www.python.org) a v Pythonu balíčky:
   ```powershell
   pip install numpy trimesh shapely scipy matplotlib
   ```
2. Naklonovat repozitář:
   ```powershell
   git clone https://github.com/sourekv/CyberBrickPrototyping.git
   ```
3. Ve složce projektu vyrobit sítě pro ukázku osazení (stáhne CAD modulů od Bambu, naklonuje vedle projekt `CyberBrickSound` a stáhne model desky ESP32-S3-Zero):
   ```powershell
   .\scripts\prepare_previews.ps1
   ```
   Síť štítu zvukového modulu potřebuje navíc [KiCad](https://www.kicad.org) 8 nebo novější; bez něj ukázka přijímače nemá štít, zbytek funguje. Na macOS spustit kroky skriptu ručně (jsou popsané v jeho hlavičce).
4. Ve Fusion připojit skripty stejně jako v cestě A, krok 4 (složky `fusion/...` v naklonovaném projektu).
5. Aktualizace: ve složce projektu `git pull`; sítě se vyrábějí znovu jen při změně modulů.

## Když něco nejde

- **Skript se v seznamu neobjeví:** byla vybrána špatná složka. Připojuje se složka se souborem `CyberBrickRemote.py` (nebo `CyberBrickReceiver.py`), ne celý projekt.
- **Chyba při spuštění, že chybí `cb_fusion` nebo `modules.json`:** složka výrobku byla přesunuta bez sousední `fusion/common`. Nechat celý balíček pohromadě.
- **Závěrečné okno hlásí chybějící sítě (Preview ... could not be inserted):** ukázka osazení je zapnutá, ale sítě nejsou. Zvolit Sample fitting: no, board only, nebo je vyrobit (cesta B).
