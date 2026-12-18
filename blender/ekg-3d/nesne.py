"""EKG 3D, tur 0's object check: the closed heart, the open section, the monitor, an electrode and the room, alone and
without text (scene.py objects_preview). npm run blender -- ekg-3d nesne --frames 1-1"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.objects_preview()
