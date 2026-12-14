"""Temassız kart, okuma (37.40–40.00 s): the card's antenna and chip reading the gaps (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("okuma")
