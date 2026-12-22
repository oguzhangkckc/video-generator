"""GPS 3D, kiyas (19.45–23.15 s): the phone's own clock beside the satellite's time card, their difference (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kiyas")
