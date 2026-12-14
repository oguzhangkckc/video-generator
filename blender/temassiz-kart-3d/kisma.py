"""Temassız kart, kisma (35.25–37.40 s): the X-ray from low at the side, the field going dark twice (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kisma")
