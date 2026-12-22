"""GPS 3D, dorduncu (44.05–47.45 s): a fourth sphere; all four shrink by the same clock error (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("dorduncu")
