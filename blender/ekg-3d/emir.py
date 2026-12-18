"""EKG 3D, emir (37.86–43.39 s): the order runs down the septum into the ventricle walls (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("emir")
