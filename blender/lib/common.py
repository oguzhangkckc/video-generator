"""Shared bpy helpers for the footage shots: config, render settings, materials, simple meshes, screen boxes."""
import json
import math
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

WIDTH, HEIGHT = 1080, 1920


def read_config():
    """scripts/blender.mjs passes one JSON argument after `--`."""
    return json.loads(sys.argv[sys.argv.index("--") + 1])


def linear(hex_color, alpha=1.0):
    """#RRGGBB (sRGB) → linear RGBA, the space Blender's colour sockets take."""
    def chan(v):
        c = int(v, 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = hex_color.lstrip("#")
    return (chan(h[0:2]), chan(h[2:4]), chan(h[4:6]), alpha)


def shown(hex_color, alpha=1.0):
    """Linear emission that Khronos PBR Neutral displays as exactly #RRGGBB. The view darkens and saturates dark tones
    (offset x - 6.25x² below x = 0.08), so a flat navy that must match the 2D ground is lifted by that offset first.
    Only for unlit surfaces at strength 1 whose channels stay under 0.76 (below the view's highlight compression)."""
    r, g, b, a = linear(hex_color, alpha)
    m = min(r, g, b)
    offset = math.sqrt(m / 6.25) - m if m < 0.04 else 0.04
    return (r + offset, g + offset, b + offset, a)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def report_frame_times():
    """Print `frame_time <frame> <seconds>` per written frame: Blender 5.x logs no per-frame render time."""
    started = {}

    def pre(scene, *_):
        started["t"] = time.perf_counter()

    def written(scene, *_):
        print(f"frame_time {scene.frame_current} {time.perf_counter() - started['t']:.3f}", flush=True)

    bpy.app.handlers.render_pre.append(pre)
    bpy.app.handlers.render_write.append(written)


def setup_render(scene, cfg, samples):
    """EEVEE, 1080×1920 at 30 fps, PNG frames. PBR Neutral keeps base colours (the navy ground) unchanged."""
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.resolution_percentage = 50 if cfg.get("preview") else 100
    scene.render.fps = cfg.get("fps", 30)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.eevee.taa_render_samples = 16 if cfg.get("preview") else samples
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = True
    if hasattr(scene.render, "use_motion_blur"):
        scene.render.use_motion_blur = not cfg.get("preview")
        scene.render.motion_blur_shutter = 0.35
    for view in ("Khronos PBR Neutral", "AgX", "Standard"):
        try:
            scene.view_settings.view_transform = view
            break
        except TypeError:
            continue
    scene.view_settings.look = "None"


def material(name, color=(0.5, 0.5, 0.5, 1), rough=0.5, metal=0.0, emission=None, strength=0.0, coat=0.0, alpha=None):
    """Principled material. alpha: a Value node the caller keyframes (dithered transparency, EEVEE's default)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = strength
    if alpha is not None:
        value = nodes.new("ShaderNodeValue")
        value.name = "alpha"
        value.outputs[0].default_value = alpha
        mat.node_tree.links.new(value.outputs[0], bsdf.inputs["Alpha"])
    return mat


def emission_material(name, color, strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.name = "emit"
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(em.outputs[0], out.inputs[0])
    return mat


def key(owner, path, frame, value):
    setattr(owner, path, value)
    owner.keyframe_insert(path, frame=frame)


def key_socket(mat, node_name, frame, value, socket=0):
    """Keyframe a Value node's output, or an input socket (by index or name) of any other node."""
    node = mat.node_tree.nodes[node_name]
    sock = node.outputs[0] if node.type == "VALUE" else node.inputs[socket]
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def rounded_box(name, size, bevel, segments=6, mat=None):
    """A box (x, y, z sizes) with its bottom at z=0, edges rounded by a bevel modifier."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], (v.co.z + 0.5) * size[2]))
    bm.to_mesh(mesh)
    bm.free()
    obj = link(bpy.data.objects.new(name, mesh))
    mod = obj.modifiers.new("bevel", "BEVEL")
    mod.width = bevel
    mod.segments = segments
    mod.limit_method = "ANGLE"
    for poly in mesh.polygons:
        poly.use_smooth = True
    if mat:
        mesh.materials.append(mat)
    return obj


def plane(name, size_x, size_y, mat=None):
    mesh = bpy.data.meshes.new(name)
    hx, hy = size_x / 2, size_y / 2
    mesh.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)])
    mesh.uv_layers.new()
    obj = link(bpy.data.objects.new(name, mesh))
    if mat:
        mesh.materials.append(mat)
    return obj


def curve(name, points, radius, mat=None, closed=False, resolution=4):
    """A tube along `points` (world metres); bevel_factor_end can grow it."""
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = resolution
    data.use_fill_caps = True
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (co[0], co[1], co[2], 1)
    spline.use_cyclic_u = closed
    obj = link(bpy.data.objects.new(name, data))
    if mat:
        data.materials.append(mat)
    return obj


def rounded_rect(half_w, half_h, r, z=0.0, steps=8):
    """Closed outline of a rounded rectangle centred at the origin, as (x, y, z) points."""
    pts = []
    corners = [(half_w - r, half_h - r, 0), (-half_w + r, half_h - r, 90), (-half_w + r, -half_h + r, 180), (half_w - r, -half_h + r, 270)]
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts


def look_at(cam, target):
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def screen_box(scene, cam, points):
    """Pixel box (x right, y down, full 1080×1920) of world points seen by the camera; None when all are behind it."""
    xs, ys = [], []
    for p in points:
        co = world_to_camera_view(scene, cam, Vector(p))
        if co.z <= 0:
            continue
        xs.append(co.x * WIDTH)
        ys.append((1 - co.y) * HEIGHT)
    if not xs:
        return None
    return {"x1": round(min(xs), 1), "y1": round(min(ys), 1), "x2": round(max(xs), 1), "y2": round(max(ys), 1)}


def object_points(obj, depsgraph):
    """World-space vertices of the evaluated object (modifiers and curve bevels applied)."""
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in mesh.vertices]
    ev.to_mesh_clear()
    return pts
