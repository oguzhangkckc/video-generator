"""GPS 3D, kure (28.20–33.20 s): one satellite's range sphere grows until it touches "you" (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kure")
