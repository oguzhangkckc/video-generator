"""Plumbing of the footage shots: config, render settings, keyframes, simple meshes, screen boxes for qa.
The look (palette, materials, lights, camera, glow) is in style.py."""
import json
import math
import os
import sys
import time

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

WIDTH, HEIGHT = 1080, 1920
BLENDER_FONTS = os.path.join(os.path.dirname(bpy.app.binary_path), "..", "Resources", f"{bpy.app.version[0]}.{bpy.app.version[1]}", "datafiles", "fonts")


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


def key(owner, path, frame, value):
    setattr(owner, path, value)
    owner.keyframe_insert(path, frame=frame)


def key_socket(mat, node_name, frame, value, socket=0):
    """Keyframe a Value node's output, or an input socket (by index or name) of any other node."""
    node = mat.node_tree.nodes[node_name]
    sock = node.outputs[0] if node.type == "VALUE" else node.inputs[socket]
    sock.default_value = value
    sock.keyframe_insert("default_value", frame=frame)


def fcurves(id_data):
    """F-curves animating a datablock: Blender 5 keeps them in layered channelbags, earlier versions on the action."""
    anim = id_data.animation_data
    action = anim.action if anim else None
    if not action:
        return []
    if getattr(action, "fcurves", None):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


def linear_keys(id_data):
    """Constant-speed animation (a flow phase): every keyframe of the datablock interpolates linearly."""
    for fc in fcurves(id_data):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def socket(node, name, kind, outputs=False):
    """ShaderNodeMix repeats socket names per data type; pick the one of `kind` (RGBA, VALUE…)."""
    return next(s for s in (node.outputs if outputs else node.inputs) if s.name == name and s.type == kind)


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


def extrude(name, outline, z0, thickness, mat):
    """A flat slab from a closed 2D outline (x, y), bottom at z0, with UVs over its bounding box (for patterns)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bottom = [bm.verts.new((p[0], p[1], z0)) for p in outline]
    face = bm.faces.new(bottom)
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    top = [v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, thickness))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    uv = bm.loops.layers.uv.new("UVMap")
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    for f in bm.faces:
        for loop in f.loops:
            loop[uv].uv = ((loop.vert.co.x - min(xs)) / span, (loop.vert.co.y - min(ys)) / span)
    bm.to_mesh(mesh)
    bm.free()
    obj = link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


def lathe(name, profile, segments=64, mat=None):
    """A surface of revolution around z from a (radius, z) profile, smooth shaded (a cup, a saucer)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile])
    for i in range(segments):
        a, b = rings[i], rings[(i + 1) % segments]
        for j in range(len(profile) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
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


def tube(name, points, radius, mat=None, sides=8, closed=True):
    """A mesh tube through `points` (a loop unless closed=False) whose UV u runs 0 → 1 along its length, so a shader
    can move marks along it (style.line_material)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    segments = n if closed else n - 1
    lengths = [0.0]
    for i in range(1, segments + 1):
        lengths.append(lengths[-1] + (pts[i % n] - pts[i - 1]).length)
    total = lengths[-1]
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    rings = []
    for i in range(segments + 1):
        p = pts[i % n]
        ahead, behind = (pts[(i + 1) % n], pts[i - 1]) if closed else (pts[min(i + 1, n - 1)], pts[max(i - 1, 0)])
        tangent = (ahead - behind).normalized()
        side = tangent.cross(Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))).normalized()
        up = side.cross(tangent).normalized()
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            ring.append(bm.verts.new(p + radius * (math.cos(a) * side + math.sin(a) * up)))
        rings.append(ring)
    for i in range(segments):
        for k in range(sides):
            quad = (rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k])
            f = bm.faces.new(quad)
            for loop, row in zip(f.loops, (i, i, i + 1, i + 1)):
                loop[uv].uv = (lengths[row] / total, 0.0)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = link(bpy.data.objects.new(name, mesh))
    if mat:
        mesh.materials.append(mat)
    return obj


def font(file_name="Inter.woff2"):
    """A font that ships with Blender (Inter is the project's own typeface, OFL, with ₺ and the Turkish letters)."""
    return bpy.data.fonts.load(os.path.normpath(os.path.join(BLENDER_FONTS, file_name)), check_existing=True)


def text(name, body, size, typeface, mat, align="CENTER", offset=0.0):
    """A flat text object (in its local x/y, facing +z); `offset` thickens the glyph outline (a bolder weight)."""
    data = bpy.data.curves.new(name, "FONT")
    data.body = body
    data.font = typeface
    data.size = size
    data.align_x = align
    data.align_y = "CENTER"
    data.offset = offset
    data.materials.append(mat)
    return link(bpy.data.objects.new(name, data))


def rounded_rect(half_w, half_h, r, z=0.0, steps=8):
    """Closed outline of a rounded rectangle centred at the origin, as (x, y, z) points."""
    pts = []
    corners = [(half_w - r, half_h - r, 0), (-half_w + r, half_h - r, 90), (-half_w + r, -half_h + r, 180), (half_w - r, -half_h + r, 270)]
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts


def import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def screen_points(scene, cam, points):
    """Pixels (x right, y down, full 1080×1920) of the world points in front of the camera."""
    out = []
    for p in points:
        co = world_to_camera_view(scene, cam, Vector(p))
        if co.z > 0:
            out.append((co.x * WIDTH, (1 - co.y) * HEIGHT))
    return out


def pixel_box(pix):
    xs, ys = [p[0] for p in pix], [p[1] for p in pix]
    return {"x1": round(min(xs), 1), "y1": round(min(ys), 1), "x2": round(max(xs), 1), "y2": round(max(ys), 1)}


def screen_box(scene, cam, points):
    """Pixel box of world points seen by the camera; None when all are behind it."""
    pix = screen_points(scene, cam, points)
    return pixel_box(pix) if pix else None


def outline(pix):
    """The closed convex outline of pixels (monotone chain): where a label's leader may end on what an object covers."""
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pix))
    if len(pts) < 3:
        return [list(p) for p in pts]

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    ring = half(pts) + half(reversed(pts))
    return [list(p) for p in ring + ring[:1]]


def object_points(obj, depsgraph):
    """World-space vertices of the evaluated object (modifiers and curve bevels applied)."""
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in mesh.vertices]
    ev.to_mesh_clear()
    return pts


def ray_point(scene, cam, sx, sy, frame=0, depth=None, z=None):
    """World point on the camera ray through pixel (sx, sy) at `frame`: `depth` metres along it, or where it meets
    the plane at height `z` (a prop standing on the counter). Places props in screen space, clear of the overlays."""
    scene.frame_set(frame)
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    local = tl + (tr - tl) * (sx / WIDTH) + (bl - tl) * (sy / HEIGHT)
    if z is None:
        return cam.matrix_world @ (local * (depth / -local.z))
    origin = cam.matrix_world.translation
    direction = (cam.matrix_world @ local - origin).normalized()
    return origin + direction * ((z - origin.z) / direction.z)


class Lines(list):
    """World polylines of a line-like object (field lines, an antenna) for write_boxes: its `drawn` is the lines
    themselves, so a leader ends on a line, not on the convex hull round them (the empty space between the lines)."""


# Points kept per polyline in boxes.json: a leader ends on the nearest segment, and the field's lines would make the
# file tens of megabytes at full resolution.
LINE_POINTS = 48


def write_boxes(scene, cam, frames, objects, shot, out_dir, hidden=None):
    """Per-frame screen boxes of the shot's named objects for qa and for label leaders (src/kit/scenes/footage reads
    them): with each box what the object draws on screen (`drawn`): its convex outline, or for Lines the polylines.
    objects: {id: callable(depsgraph) → world points or Lines}; shot(frame) → (kind, [subject ids]); hidden(frame) → ids
    not seen then (inside a shell that is still opaque, faded out), which no leader may point to."""
    rows = []
    for f in range(frames[0], frames[1] + 1):
        scene.frame_set(f)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        kind, subject = shot(f)
        boxes, drawn = {}, {}
        for oid, points in objects.items():
            got = points(depsgraph)
            if isinstance(got, Lines):
                lines = []
                for line in got:
                    step = max(1, math.ceil(len(line) / LINE_POINTS))
                    pix = screen_points(scene, cam, list(line[::step]) + [line[-1]])
                    if len(pix) >= 2:
                        lines.append([[round(x, 1), round(y, 1)] for x, y in pix])
                if lines:
                    boxes[oid] = pixel_box([p for line in lines for p in line])
                    drawn[oid] = lines
                continue
            pix = screen_points(scene, cam, got)
            if not pix:
                continue
            boxes[oid] = pixel_box(pix)
            drawn[oid] = outline(pix)
        rows.append({"frame": f, "shot": kind, "subject": subject, "boxes": boxes, "drawn": drawn, "hidden": sorted(hidden(f)) if hidden else []})
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "boxes.json")
    with open(path, "w", encoding="utf8") as fh:
        json.dump({"fps": scene.render.fps, "frames": rows}, fh)
    print("boxes", path)


def render(scene, cfg, name, keys=()):
    """Save the .blend next to the frames (to inspect a shot) and render the animation, or with cfg["keys"] (a fix
    round, blender/kit/README.md) only the shot's key frames, into keys/ so the last full render stays whole."""
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cfg["out"], f"{name}.blend"))
    if not cfg.get("keys"):
        report_frame_times()
        scene.render.filepath = os.path.join(cfg["out"], "frames", "f_")
        bpy.ops.render.render(animation=True)
        return
    if not keys:
        raise SystemExit(f"{name}: no key frames (pass keys= to core.render)")
    for f in keys:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(cfg["out"], "keys", f"f_{f:04d}.png")
        started = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        print(f"frame_time {f} {time.perf_counter() - started:.3f}", flush=True)
