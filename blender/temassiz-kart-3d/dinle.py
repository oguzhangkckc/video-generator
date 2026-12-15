"""Temassız kart, dinle (67.53–71.13 s): the camera turns from the card to the reader, the one listening (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("dinle")
