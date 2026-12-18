"""EKG 3D, ozet (51.38–58.6 s): one slow beat on the section, each part lit with its stretch of the strip (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("ozet")
