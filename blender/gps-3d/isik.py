"""GPS 3D, isik (15.30–19.45 s): one front from orbit down to the phone, a dive from space into the city (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("isik")
