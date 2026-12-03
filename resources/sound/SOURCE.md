# Sound module data

Taken by `scripts/import_sound.py` on 2026-12-01 from the `CyberBrickSound` project (https://github.com/sourekv/CyberBrickSound).

- commit `83326bcb8d8e` (2026-12-01): Rename the project to CyberBrickSound: GitHub and GitHub Pages links, titles
- changes in the hardware folder against the commit: none
- sources: `hardware/shield/shield.kicad_pcb`, `hardware/speaker_box/speaker_box.scad` and the speaker box STL

Licence: the hardware of the CyberBrickSound project is under **CERN-OHL-S-2.0** (strongly reciprocal), full
text in `LICENSE_HARDWARE` of this project. The dimensions and meshes taken stay under this licence.

The files are not edited by hand: after a change of the shield or the speaker box run the script again. Values
that are not in the data (clearances, position of the Boot / Reset buttons on the Zero) belong to the PARAMS
of the platform.

In git are `shield.json`, `speaker_box.json` and this file. The meshes (`*.stl`) are local only, made by
this script (the shield STL needs KiCad 10 with kicad-cli).
