# Podklady zvukoveho modulu

Prevzato skriptem `scripts/import_sound.py` dne 2026-11-30 z projektu `cyberbrick_sound` (https://github.com/sourekv/cyberbrick_sound).

- commit `9607f06aea74` (2026-11-30): Pages: newer versions of the actions, on Node.js 24
- zmeny ve slozce hardware oproti commitu: zadne
- zdroje: `hardware/shield/shield.kicad_pcb`, `hardware/speaker_box/speaker_box.scad` a STL ozvucnice

Licence: hardware projektu cyberbrick_sound je pod **CERN-OHL-S-2.0** (strongly reciprocal), plne zneni
v `LICENSE_HARDWARE` tohoto projektu. Prevzate rozmery a site zustavaji pod touto licenci.

Soubory se rucne neupravuji: po zmene stitu nebo ozvucnice spustit skript znovu. Hodnoty, ktere v podkladech
nejsou (vule, poloha tlacitek Boot / Reset na Zero), patri do PARAMS platformy.

V gitu jsou `shield.json`, `speaker_box.json` a tento soubor. Site (`*.stl`) jsou jen lokalne, vyrobi je
tento skript (STL stitu potrebuje KiCad 10 s kicad-cli).
