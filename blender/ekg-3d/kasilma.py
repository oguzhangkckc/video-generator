"""EKG 3D, kasilma (43.39–51.38 s): the ventricles squeeze, blood leaves through the arteries (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kasilma")
