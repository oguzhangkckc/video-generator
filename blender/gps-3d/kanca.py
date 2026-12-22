"""GPS 3D, kanca (0–5.40 s): the phone over its blue dot, then the sky and one slow light (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kanca")
