"""Rename the Czech names of the Fusion components, bodies, sketches and features to English
(2026-12-02) in the Fusion scripts and in the scripts that read the exported STL files.
Names with an underscore are unique and replaced everywhere in these files; single words only
as a whole string literal ("Deska"). Run once from the project folder."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["fusion/common/cb_fusion.py", "fusion/CyberBrickRemote/CyberBrickRemote.py",
         "fusion/CyberBrickRemote/layout.py", "fusion/CyberBrickReceiver/CyberBrickReceiver.py",
         "fusion/CyberBrickReceiver/layout.py", "scripts/product.py", "scripts/check_stl.py"]

UNDERSCORE = {   # longest first where one contains another
    "Zkusebni_kotouc_": "Test_disc_", "Zkusebni_kotouce": "Test_discs", "Zkusebni_dil_": "Test_piece_",
    "Zkusebni_dil*": "Test_piece*", "Ukazka_osazeni_barva": "Sample_fitting_colour",
    "Ukazka_osazeni": "Sample_fitting", "Deska_ovladace": "Remote_board", "Deska_prijimace": "Receiver_board",
    "Pozice_prijimace": "Receiver_slot", "Blok_serva": "Servo_block", "Drzak_motoru": "Motor_holder",
    "Baterie_14500": "Battery_14500", "Kotouce_motoru": "Motor_discs", "Kotouc_": "Disc_",
    "Vanicka_baterie": "Battery_tray", "Vanicka_vypinace": "Switch_tray", "Prstenec_ozvucnice": "Speaker_ring",
    "Zkoseni_vanicky_": "Tray_chamfer_", "_k_desce": "_to_board", "Bloky_k_desce": "Blocks_to_board",
    "Bloky_pozic_puvodni": "Slot_blocks_old", "Bloky_pozic_spodek": "Slot_blocks_lower",
    "Bloky_pozic_vrsek": "Slot_blocks_upper", "Diry_pozic": "Slot_holes", "Diry_vypinacu": "Switch_holes",
    "Drazka_pasku": "Strap_groove", "Otvory_pasku": "Strap_slots", "Dutiny_pozic": "Slot_cavities",
    "Dutiny_v_blocich": "Block_cavities", "Dutiny_vypinacu": "Switch_cavities", "Luzka_vypinacu": "Switch_beds",
    "Luzko_baterie": "Battery_bed", "Kanaly_kabelu_": "Cable_channels_",
    "Rohy_kanalu_u_luzek": "Channel_corners_at_beds", "Zaobleni_bloku": "Block_rounding",
    "Zaobleni_kanalu": "Channel_rounding", "Zaobleni_pasku": "Strap_rounding",
    "Zkoseni_luzka_baterie": "Battery_bed_chamfer", "Zkoseni_obvodu": "Edge_chamfer", "Obrys_desky": "Board_outline",
    'f"Drzaky_{': 'f"Holders_{', 'f"Kapsy_{': 'f"Pockets_{', 'f"Diry_{': 'f"Holes_{', "_dira_{": "_hole_{",
}
WORDS = {"Deska": "Board", "Pozice": "Slot", "Okraj": "Rim", "Vypinac": "Switch", "_dira": "_hole",
         "_naboj": "_hub", "_prorezy": "_slots", "_znacky": "_marks"}
TEXT = {   # names quoted in the messages and docstrings
    "the body Deska, Kotouc_... or Zkusebni_dil_...": "the body Board, Disc_... or Test_piece_...",
    "the body Deska or Zkusebni_dil_...": "the body Board or Test_piece_...",
    "Kotouce_motoru (motor discs)": "Motor_discs", "Zkusebni_kotouce (test discs)": "Test_discs",
}

for f in FILES:
    p = ROOT / f
    t = p.read_bytes().decode()
    old = t
    for a, b in TEXT.items():
        t = t.replace(a, b)
    for a in sorted(UNDERSCORE, key=len, reverse=True):
        t = t.replace(a, UNDERSCORE[a])
    for a, b in WORDS.items():
        t = re.sub(rf'"{re.escape(a)}"', f'"{b}"', t)
    if t != old:
        p.write_bytes(t.encode())
        print("renamed in", f)
