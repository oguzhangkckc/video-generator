"""Temassız kart, hisset (61.73–65.00 s): from the card down to the reader's coil, which feels every press (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("hisset")
