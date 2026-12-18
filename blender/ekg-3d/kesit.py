"""EKG 3D, kesit (33.24–34.74 s): cut into kapi, the whole section with the gate lit (scene.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

scene.shoot("kesit")
