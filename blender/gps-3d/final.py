"""GPS 3D, final (51.30–60.80 s): the phone's clock in step, then every satellite's clock at once round the Earth (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("final")
