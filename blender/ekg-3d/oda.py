"""EKG 3D, oda (0–6.9 s): the monitor beeping beside the manikin's chest, the hook (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("oda")
