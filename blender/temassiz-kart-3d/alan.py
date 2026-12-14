"""Temassız kart, alan (6.10–24.00 s): the reader's coil, its field, the card in the field and the current in its
antenna (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("alan")
