"""Temassız kart, sarj (24.00–26.90 s): the same field from a charging pad into a phone (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("sarj")
