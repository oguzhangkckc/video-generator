"""GPS 3D, uydu (5.40–9.20 s): from one satellite back to the Earth and the constellation (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("uydu")
