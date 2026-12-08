"""Downloads the CAD models (STEP in ZIP) of the CyberBrick parts from the Bambu wiki and unpacks each
into its own subfolder in resources/cad. Runs on Windows, macOS and Linux; downloads only what is missing.

Usage:  python scripts/download_cad.py
"""
import sys
import urllib.request
import zipfile
from pathlib import Path

BASE = "https://wiki.bambulab.com/cyberbrick/manual/"
ROOT = Path(__file__).resolve().parent.parent / "resources" / "cad"
FILES = [
    "cad_multi-function_controller_core-xa003.zip",
    "cad_remote_control_transmitter-xa003-xa005.zip",
    "cad_remote_control_receiver-xa003-xa004.zip",
    "cad_power_switch_board_with_2pin_xh2.54_connector-xa007.zip",
    "cad_momentary_button_with_2pin_sh1.0_connector-xa008.zip",
    "cad_single-axis_channel_joystick_with_3pin_sh1.0_connector-xa009.zip",
    "cad_three-position_rocker_switch_module_with_3pin_sh1.0_connector-xa010.zip",
    "cad_dual-axis_channel_joystick_with_3pin_sh1.0_connector-xa011.zip",
    "cad_14500_7.4v_800mah_li-ion_battery-pc003.zip",
    "cad_3x1.5v_aaa_battery_case_with_xh2.54_connector-xa012.zip",
    "cad_m2.5x6_bhcs_machine_screw-_aa050.zip",
    # test platform: servos, motors and lights
    "cad_9g_servo_motor_with_clutch_protection-pg002-pg001.zip",
    "cad_030_micro_dc_motor_with_sh1.0-la024.zip",
    "cad_ws2812_led_hub_with_3pin_sh1.0_connector-xa006.zip",
    "cad_ws2812_rgbw_led_with_0.8mm_idc-kb003.zip",
]


def download(url, target):
    """Download url to target (through a .part file, so a broken download is not taken as finished)."""
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(part, "wb") as f:
        while chunk := r.read(1 << 16):
            f.write(chunk)
    part.replace(target)


def main():
    for name in FILES:
        z = ROOT / "zip" / name
        if not z.exists():
            print(f"Downloading {name}")
            download(BASE + name, z)
        with zipfile.ZipFile(z) as zf:
            zf.extractall(ROOT / z.stem)
    for f in sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix != ".zip"):
        print(f"  {f.relative_to(ROOT).as_posix()}  {f.stat().st_size / 2**20:.2f} MB")


if __name__ == "__main__":
    sys.exit(main())
