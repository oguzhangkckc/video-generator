"""Temassız kart, kullan (44.10–46.70 s): the reader's field coming up through the card, in the X-ray (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kullan")
