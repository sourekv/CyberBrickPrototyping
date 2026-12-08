# Installing on your own computer

[Česky](INSTALL_CS.md) | English | Project overview: [README.md](README.md#english)

A guide for anyone who wants to generate the CyberBrick remote or receiver board in their own Autodesk Fusion. It works on Windows and macOS.

## What you need

- **Autodesk Fusion** (formerly Fusion 360); the free personal-use licence is enough. The scripts run in the Python built into Fusion; nothing else has to be installed.
- Only for the sample fitting (the orange module models on the board): Python 3 and optionally KiCad (see Sample fitting). For way B also Git.

## Way A: download the package (recommended)

1. Open the [latest release](https://github.com/sourekv/CyberBrickPrototyping/releases/latest) page and download `CyberBrickPrototyping-<date>.zip`.
2. Unpack it to a permanent place, for example `Documents`. It makes the folder `CyberBrickPrototyping-<date>`; rename it to `CyberBrickPrototyping` (without the date), so the next version can be unpacked to the same place and Fusion finds it.
3. Keep the folders inside together: a product script loads the neighbouring `fusion/common`, and the receiver also `resources/sound`.
4. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (or Shift+S), the **+** icon (Create/Link) next to the script list, and choose the folder:
   - `fusion/CyberBrickRemote` for the remote board,
   - `fusion/CyberBrickReceiver` for the receiver board.
5. Select the script in the list and run it (Run). A settings window opens; change the values and press **Generate**. A new design is made with the board and the test pieces.
6. **Sample fitting:** the part meshes for the sample fitting (the orange module models on the board) are not in the package; they are third-party models. Without them choose **Sample fitting: no, board only** in the window; if you want the sample fitting, make the meshes once as in the section Sample fitting below. If you got a package ending in `-full.zip` from the author, the meshes are already in it and nothing else is needed.
7. Printing: right click the body `Board` (or `Test_piece_...`) > **Save As Mesh**, save as STL or 3MF and open it in the slicer (Bambu Studio).

The settings and printing are described in detail in the [manual](MANUAL_EN.md).

### A new version

Download the new zip and unpack its contents over the old `CyberBrickPrototyping` folder (replace the files; the meshes you made stay). Fusion links the folder by its path, so the scripts update by themselves. If the folder has another name, remove the old script in Scripts and Add-Ins and link the new one again (step 4).

## Sample fitting (optional, once)

Everyone makes the part meshes from the original sources (the Bambu CAD, the Waveshare ESP32-S3-Zero model, the sound module from the CyberBrickSound project). It works in the unpacked package or in a cloned repository, on Windows and macOS; git is not needed.

1. Install [Python 3](https://www.python.org).
2. Open a terminal (Windows: PowerShell, macOS: Terminal), go to the project folder and install the Python packages:
   ```
   cd Documents/CyberBrickPrototyping
   pip install -r scripts/requirements.txt
   ```
3. Make the meshes (a few minutes, it downloads about 150 MB):
   ```
   python scripts/prepare_previews.py
   ```
   On macOS type `python3` and `pip3` instead of `python` and `pip`.
4. The mesh of the sound module shield (receiver sample fitting) also needs [KiCad](https://www.kicad.org) 8 or newer, installed in the usual place; without it the receiver's sample fitting has no shield, the rest works. After installing KiCad run the script again.
5. In Fusion keep the default **Sample fitting: simplified meshes** in the script window.

## Way B: clone the repository

For those who want the helper scripts or to follow the development.

1. Install [Git](https://git-scm.com) and clone the repository:
   ```
   git clone https://github.com/sourekv/CyberBrickPrototyping.git
   ```
2. Make the sample fitting as in the previous section (in the cloned project folder).
3. In Fusion link the scripts as in way A, step 4 (the `fusion/...` folders in the cloned project).
4. Updating: `git pull` in the project folder; the meshes only need to be made again when the modules change.

## When something does not work

- **The script does not show in the list:** the wrong folder was chosen. Link the folder with `CyberBrickRemote.py` (or `CyberBrickReceiver.py`) in it, not the whole project.
- **An error on start that `cb_fusion` or `modules.json` is missing:** the product folder was moved without the neighbouring `fusion/common`. Keep the whole package together.
- **The final window reports missing meshes (Preview ... could not be inserted):** the sample fitting is on but the meshes are not there. Choose Sample fitting: no, board only, or make them (section Sample fitting).
- **`pip` or `python` is an unknown command:** Python is not installed or not on the path; on macOS use `python3` and `pip3`, on Windows tick Add python.exe to PATH when installing Python.
