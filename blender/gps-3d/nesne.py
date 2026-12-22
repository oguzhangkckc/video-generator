"""GPS 3D, tur 0's object check: the Earth, a satellite, the phone and the city, alone and without text
(scene.py objects_preview). npm run blender -- gps-3d nesne --frames 1-1"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.objects_preview()
