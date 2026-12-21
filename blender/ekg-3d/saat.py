"""EKG 3D, saat (18.12–24.26 s): the whole heart from outside, the SA node firing (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("saat")
