"""Temassız kart, soru (29.25–32.85 s): back from the chip to the card over the coil; the reader asks by switching its
field off (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("soru")
