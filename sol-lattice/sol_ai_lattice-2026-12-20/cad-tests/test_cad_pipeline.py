import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import cadquery as cq
import numpy as np
from PIL import Image
from stl import mesh


GENERATOR = (
    Path(__file__).resolve().parents[1]
    / "event-horizon" / "code" / "cad_solids_2026-12-20" / "generate_cad.py"
)
PARTS = {
    "B1_NODE_GUSSET_BRACKET", "B2_TRACK_STRIP_SEGMENT",
    "B2A_TRACK_STRIP_CLIP_BALLS", "B3_HUB_BRACKET", "B4_CRYSTAL_MOUNT",
    "C1_SPINE_CABLE_BAY_RUN", "C2_CRYSTAL_FEED_CABLE_ARC",
    "C3_PINION_DRIVE_CABLE", "P_X_PINION", "P_Y_PINION", "P_BRASS_PINION",
}
MODELS = PARTS | {"ASSEMBLY_ALL_PARTS"}
DRAWINGS = {
    "DRAWING_ASSEMBLY", "DRAWING_B1_NODE_GUSSET_BRACKET",
    "DRAWING_B2_TRACK_STRIP", "DRAWING_B3_HUB_BRACKET",
    "DRAWING_B4_CRYSTAL_MOUNT", "DRAWING_CABLES_C1_C2_C3",
    "DRAWING_P_BRASS_PINION", "DRAWING_P_X_PINION", "DRAWING_P_Y_PINION",
}


class CadPipelineIntegrationTests(unittest.TestCase):
    def test_generate_and_open_outputs(self):
        with tempfile.TemporaryDirectory(prefix="cad integration ") as temp:
            output = Path(temp) / "generated models"
            subprocess.run(
                [sys.executable, str(GENERATOR), str(output)],
                check=True,
                timeout=1200,
            )

            build = json.loads((output / "build_results.json").read_text())
            self.assertEqual({part["name"] for part in build["parts"]}, PARTS)
            self.assertEqual(len(build["parts"]), len(PARTS))
            verification = json.loads((output / "verification.json").read_text())
            self.assertGreaterEqual(verification["total"], 75)
            self.assertEqual(verification["total"], len(verification["tests"]))
            self.assertEqual(verification["passed"], verification["total"])
            self.assertTrue(all(test["pass"] is True for test in verification["tests"]))

            for folder, suffix in (("step", ".step"), ("stl", ".stl")):
                self.assertEqual(
                    {path.stem for path in (output / folder).glob("*" + suffix)},
                    MODELS,
                )
            for name in sorted(MODELS):
                with self.subTest(model=name):
                    shape = cq.importers.importStep(
                        str(output / "step" / (name + ".step"))
                    ).val()
                    self.assertTrue(shape.Solids())
                    triangles = mesh.Mesh.from_file(
                        str(output / "stl" / (name + ".stl"))
                    ).vectors
                    self.assertGreater(len(triangles), 0)
                    self.assertTrue(np.isfinite(triangles).all())

            for suffix in (".svg", ".pdf"):
                self.assertEqual(
                    {path.stem for path in (output / "drawings").glob("*" + suffix)},
                    DRAWINGS,
                )
            for name in sorted(DRAWINGS):
                with self.subTest(drawing=name):
                    root = ET.parse(output / "drawings" / (name + ".svg")).getroot()
                    self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                    pdf = (output / "drawings" / (name + ".pdf")).read_bytes()
                    self.assertTrue(pdf.startswith(b"%PDF-"))
                    self.assertTrue(pdf.rstrip().endswith(b"%%EOF"))

            renders = output / "renders"
            self.assertEqual(
                {path.stem for path in renders.glob("*.png")},
                {"RENDER_" + name for name in MODELS},
            )
            for path in sorted(renders.glob("*.png")):
                with self.subTest(render=path.name), Image.open(path) as image:
                    image.load()
                    self.assertEqual(image.format, "PNG")
                    self.assertGreater(image.width, 0)
                    self.assertGreater(image.height, 0)


if __name__ == "__main__":
    unittest.main()
