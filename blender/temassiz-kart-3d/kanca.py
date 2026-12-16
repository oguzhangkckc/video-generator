"""Temassız kart, kanca (0–6.10 s): the card taps the terminal and the camera dives into the reader (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kanca")
