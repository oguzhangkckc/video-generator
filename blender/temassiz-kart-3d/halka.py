"""Temassız kart, halka (16.47–24.00 s): the card's rings over the reader's field, the field passing through them and a
current in the card's antenna (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("halka")
