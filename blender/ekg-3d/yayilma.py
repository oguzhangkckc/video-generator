"""EKG 3D, yayilma (24.26–28.6 s): the heart opens into its section, the wave crosses the atria (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("yayilma")
