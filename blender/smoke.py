"""Headless check: one EEVEE frame of a lit plastic cube through the style kit (npm run blender -- smoke)."""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import core as c  # noqa: E402
from kit import style as s  # noqa: E402

cfg = c.read_config()
scene = c.reset_scene()
c.setup_render(scene, {"preview": True}, 16)
s.glow(scene)
print("blender", bpy.app.version_string, "engine", scene.render.engine, "view", scene.view_settings.view_transform)

world = bpy.data.worlds.new("world")
world.color = (0.02, 0.03, 0.06)
scene.world = world

c.rounded_box("cube", (0.3, 0.3, 0.3), 0.03, mat=s.plastic("orange", "#FFB547", gloss=0.5))
s.three_point((0, 0, 0.15), scale=25)
cam, _ = s.camera(scene)
s.key_camera(cam, 1, s.orbit(1.6, 35, 25, (0, 0, 0.15)), (0, 0, 0.15), "diagram")

scene.render.filepath = cfg["out"]
bpy.ops.render.render(write_still=True)
print("smoke ok", cfg["out"])
