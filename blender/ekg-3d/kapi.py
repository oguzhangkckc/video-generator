"""EKG 3D, kapi (28.6–37.86 s): close inside the chambers, the AV node holding the wave (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kapi")
