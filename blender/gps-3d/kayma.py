"""GPS 3D, kayma (37.50–44.05 s): the phone's quartz clock wanders; from above, the dot slides 300 m (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kayma")
