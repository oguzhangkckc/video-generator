"""Temassız kart, basinca (49.50–54.20 s): the button pressed, then back to the card over the reader, the field dimmed
(scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("basinca")
