# Installing on your own computer

[Česky](INSTALL_CS.md) | English | Project overview: [README.md](README.md#english)

A guide for anyone who wants to generate the CyberBrick remote or receiver board in their own Autodesk Fusion. It works on Windows and macOS.

## What you need

- **Autodesk Fusion** (formerly Fusion 360); the free personal-use licence is enough. The scripts run in the Python built into Fusion; nothing else has to be installed.
- For way B also Git, Python 3 and optionally KiCad (see below).

## Way A: download the package (recommended)

1. Open the [latest release](https://github.com/sourekv/CyberBrickPrototyping/releases/latest) page and download `CyberBrickPrototyping-<date>.zip`.
2. Unpack it to a permanent place, for example `Documents`. It makes the folder `CyberBrickPrototyping-<date>`; rename it to `CyberBrickPrototyping` (without the date), so the next version can be unpacked to the same place and Fusion finds it.
3. Keep the folders inside together: a product script loads the neighbouring `fusion/common`, and the receiver also `resources/sound`.
4. In Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (or Shift+S), the **+** icon (Create/Link) next to the script list, and choose the folder:
   - `fusion/CyberBrickRemote` for the remote board,
   - `fusion/CyberBrickReceiver` for the receiver board.
5. Select the script in the list and run it (Run). A settings window opens; change the values and press **Generate**. A new design is made with the board and the test pieces.
6. **Sample fitting:** the part meshes for the sample fitting (the orange module models on the board) are not in the package; they are third-party models. So choose **Sample fitting: no, board only** in the window. If you want the sample fitting, use way B.
7. Printing: right click the body `Board` (or `Test_piece_...`) > **Save As Mesh**, save as STL or 3MF and open it in the slicer (Bambu Studio).

The settings and printing are described in detail in the [manual](MANUAL_EN.md).

### A new version

Download the new zip and unpack its contents over the old `CyberBrickPrototyping` folder (replace the files). Fusion links the folder by its path, so the scripts update by themselves. If the folder has another name, remove the old script in Scripts and Add-Ins and link the new one again (step 4).

## Way B: clone the repository (with the sample fitting)

For those who want the sample fitting, the helper scripts, or to follow the development.

1. Install [Git](https://git-scm.com) and [Python 3](https://www.python.org), and the Python packages:
   ```powershell
   pip install numpy trimesh shapely scipy matplotlib
   ```
2. Clone the repository:
   ```powershell
   git clone https://github.com/sourekv/CyberBrickPrototyping.git
   ```
3. In the project folder, make the meshes for the sample fitting (it downloads the Bambu module CAD, clones the `CyberBrickSound` project next to it and downloads the ESP32-S3-Zero board model):
   ```powershell
   .\scripts\prepare_previews.ps1
   ```
   The mesh of the sound module shield also needs [KiCad](https://www.kicad.org) 8 or newer; without it the receiver's sample fitting has no shield, the rest works. On macOS run the steps of the script by hand (they are listed in its header).
4. In Fusion link the scripts as in way A, step 4 (the `fusion/...` folders in the cloned project).
5. Updating: `git pull` in the project folder; the meshes only need to be made again when the modules change.

## When something does not work

- **The script does not show in the list:** the wrong folder was chosen. Link the folder with `CyberBrickRemote.py` (or `CyberBrickReceiver.py`) in it, not the whole project.
- **An error on start that `cb_fusion` or `modules.json` is missing:** the product folder was moved without the neighbouring `fusion/common`. Keep the whole package together.
- **The final window reports missing meshes (Preview ... could not be inserted):** the sample fitting is on but the meshes are not there. Choose Sample fitting: no, board only, or make them (way B).
