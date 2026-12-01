# Podklady zvukoveho modulu

Prevzato skriptem `scripts/import_sound.py` dne 2026-12-01 z projektu `CyberBrickSound` (https://github.com/sourekv/CyberBrickSound).

- commit `83326bcb8d8e` (2026-12-01): Rename the project to CyberBrickSound: GitHub and GitHub Pages links, titles
- zmeny ve slozce hardware oproti commitu: zadne
- zdroje: `hardware/shield/shield.kicad_pcb`, `hardware/speaker_box/speaker_box.scad` a STL ozvucnice

Licence: hardware projektu CyberBrickSound je pod **CERN-OHL-S-2.0** (strongly reciprocal), plne zneni
v `LICENSE_HARDWARE` tohoto projektu. Prevzate rozmery a site zustavaji pod touto licenci.

Soubory se rucne neupravuji: po zmene stitu nebo ozvucnice spustit skript znovu. Hodnoty, ktere v podkladech
nejsou (vule, poloha tlacitek Boot / Reset na Zero), patri do PARAMS platformy.

V gitu jsou `shield.json`, `speaker_box.json` a tento soubor. Site (`*.stl`) jsou jen lokalne, vyrobi je
tento skript (STL stitu potrebuje KiCad 10 s kicad-cli).
