"""
CyberBrick remote - helper script for Fusion, run once.

Imports the STEP of each module (paths in the shared data ../common/modules/modules.json, key "step")
into a temporary design and saves it as STL to resources/step_stl/<code>.stl. From these
scripts/align_step.py works out how to shift and turn the STEP into the board frame (step_to_board),
so that the sample fitting from STEP (ShowModules 2) sits exactly like the one from the meshes.
The temporary designs are closed without saving.
"""
import json
import os
import traceback

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MODS = os.path.join(HERE, "..", "common", "modules", "modules.json")
OUT = os.path.join(ROOT, "resources", "step_stl")


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        with open(MODS, encoding="utf-8") as fh:
            mods = json.load(fh)
        os.makedirs(OUT, exist_ok=True)
        done, failed = [], []
        for code, m in mods.items():
            step = m.get("step")
            if not step:
                continue
            path = os.path.join(ROOT, step)
            doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            try:
                design = adsk.fusion.Design.cast(app.activeProduct)
                design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
                root = design.rootComponent
                im = app.importManager
                im.importToTarget(im.createSTEPImportOptions(path), root)
                em = design.exportManager
                opts = em.createSTLExportOptions(root, os.path.join(OUT, f"{code}.stl"))
                opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
                em.execute(opts)
                done.append(code)
            except Exception:
                failed.append(f"{code}: {traceback.format_exc().splitlines()[-1]}")
            finally:
                doc.close(False)
            adsk.doEvents()
        msg = f"STEP saved as STL to {OUT}:\n{', '.join(done)}"
        if failed:
            msg += "\n\nFailed:\n" + "\n".join(failed)
        msg += "\n\nNext step: python scripts/align_step.py"
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("Error:\n{}".format(traceback.format_exc()))
