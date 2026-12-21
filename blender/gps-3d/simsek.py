"""GPS 3D, simsek (23.15–28.20 s): lightning 343 m off and its sound 1 s later, then two satellites' fronts (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("simsek")
