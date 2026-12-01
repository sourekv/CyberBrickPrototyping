"""
CyberBrick remote - pomocny skript pro Fusion, spustit jednou.

Importuje STEP kazdeho modulu (cesty ve spolecnych datech ../common/modules/moduly.json, klic "step") do
docasneho designu a ulozi ho jako STL do resources/step_stl/<kod>.stl. Z nich pak
scripts/align_step.py spocita, jak STEP posunout a natocit do ramce desky (step_to_board), aby
ukazka osazeni ze STEP (ShowModules 2) sedela presne jako ukazka z meshu.
Docasne designy se zavrou bez ulozeni.
"""
import json
import os
import traceback

import adsk.core
import adsk.fusion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MODS = os.path.join(HERE, "..", "common", "modules", "moduly.json")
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
        msg = f"STEP ulozeny jako STL do {OUT}:\n{', '.join(done)}"
        if failed:
            msg += "\n\nNepovedlo se:\n" + "\n".join(failed)
        msg += "\n\nDalsi krok: python scripts/align_step.py"
        ui.messageBox(msg)
    except Exception:
        ui.messageBox("Chyba:\n{}".format(traceback.format_exc()))
