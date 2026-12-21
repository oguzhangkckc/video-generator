"""GPS 3D, saat (9.20–15.30 s): the atomic clock inside a satellite, then the fronts every satellite sends (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("saat")
