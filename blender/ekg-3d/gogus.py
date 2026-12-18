"""EKG 3D, gogus (6.9–18.12 s): an electrode, the chest turning to glass, the heart and the battery (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("gogus")
