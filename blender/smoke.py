"""Headless check: one EEVEE frame of a lit cube (npm run blender -- smoke)."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import common  # noqa: E402

cfg = common.read_config()
scene = common.reset_scene()
common.setup_render(scene, {"preview": True}, 16)
print("blender", bpy.app.version_string, "engine", scene.render.engine, "view", scene.view_settings.view_transform)

world = bpy.data.worlds.new("world")
world.color = (0.02, 0.03, 0.06)
scene.world = world

common.rounded_box("cube", (0.3, 0.3, 0.3), 0.03, mat=common.material("orange", common.linear("#FFB547"), rough=0.35))
light = bpy.data.lights.new("key", "AREA")
light.energy = 120
light.size = 0.6
lamp = common.link(bpy.data.objects.new("key", light))
lamp.location = (0.6, -0.6, 1.0)
common.look_at(lamp, (0, 0, 0.15))

cam = common.link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
cam.location = (0.9, -1.1, 0.8)
common.look_at(cam, (0, 0, 0.15))
scene.camera = cam

scene.render.filepath = cfg["out"]
bpy.ops.render.render(write_still=True)
print("smoke ok", cfg["out"])
