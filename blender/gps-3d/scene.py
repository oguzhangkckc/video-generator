"""GPS in 3D, 0–60.8 s: two sets, twelve shots, one clock of moments (out/gps-3d/blender/events.json, from spec3d.mjs).

Set A, a night city in miniature at the origin: ground, water and avenues from the 2D cityMap layout "coastal-strait"
(abstract, no real map data), blocks with lit windows, a phone floating above and behind its blue dot, a dim ring on
the true corner, the sky's stars. The phone's screen shows the same map (one raster of the layout for both).
Set B, space at BO: the Earth (Natural Earth 1:110m land, navy and cyan), 30 satellites on 6 planes at 55°, their
orbits, four measuring satellites S1–S4 placed for the geometry: S1 at the zenith of "you" (20,200 km in the text),
S2 1.28 × as far (25,800 km); their spheres, the circle of two and the two points of three computed analytically.

Not to scale (the notes say so): the Earth's radius is 1, the orbit 2.3, a satellite 0.2 across.
A shot script is one line: `scene.shoot("<shot>")`.
"""
import json
import math
import os
import random
import re
import sys
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import core as c  # noqa: E402
from kit import style as s  # noqa: E402

SLUG = "gps-3d"
# STYLE: digits and units in JetBrains Mono (OFL, blender/fonts/OFL.txt); Blender ships no copy of it.
MONO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "JetBrainsMono-Medium.ttf")
SET_A = {"kanca", "kiyas", "kayma"}
SET_B = {"uydu", "saat", "kure", "cember", "dorduncu"}
# isik, simsek, bulusma, final hold both sets: a dive or a cut between them inside the shot.

COL = {
    "navy": "#0A1630",
    "space": "#02050D",
    "sky": "#071024",
    "cyan": "#3FD8E6",
    "marker": "#4DA3FF",
    "you": "#FFB547",
    "street": "#FFD08A",
    "white": "#F2F5FA",
}

# Set A: metres per layout unit (1 unit ≈ 1 m of the abstract city, so a 300 m slide is 300 units).
S = 0.0004
HALF = 2700
CITY = 2 * HALF * S
WATER = [
    ("M 250 -2600 C 520 -1500, 60 -760, 360 -220 S 660 900, 390 1500 S 560 2150, 650 2700", 300),
    ("M 330 -300 C 90 -420, -320 -470, -820 -760", 110),
]
AVENUES = [
    "M -2300 300 C -1400 160, -600 -60, 260 -40",
    "M -400 -2300 C -300 -1200, -160 -400, -40 0 S 120 1200, -200 2300",
    "M -2200 -1500 C -1300 -900, -700 -700, 240 -900",
    "M 640 -1800 C 900 -900, 1400 -200, 2300 200",
    "M 600 700 C 1200 900, 1700 1300, 2300 1500",
    "M -2000 1600 C -1200 1200, -600 900, 360 700",
]
BRIDGES = [(60, -880, 640, -930), (160, 560, 740, 610)]
AVENUE_W = 26
# The true corner, where two avenues cross; the phone floats above and behind its dot (so a top view shows the dot).
CORNER = (-52.0, -24.0)
PHONE_LIFT = Vector((0.0, 0.035, 0.09))
# Where the signal card settles on the phone (isik) and stays (kiyas), within the screen's width (tur 1).
CARD_ON_PHONE = Vector((-0.018, 0.0, 0.012))
SLIDE = 300.0

# Set B.
BO = Vector((0.0, 400.0, 0.0))
ORBIT = 2.3
YOU_LATLON = (39.0, 32.0)
YOU_DIR = Vector((-0.25, -0.6, 0.76)).normalized()
OMEGA = math.radians(2.5)
# Tur 2: the spheres lose about a quarter of their radius on "düzeltiyor" (tur 1's 0.25, 12–16 %, was not seen).
CLOCK_SHRINK = 0.25
# Tur 3 (G3): the ghost phone's screen opacity; the map still reads, the quartz cell under it shows.
SCREEN_GHOST = 0.2
# The four measuring satellites' colours: their spheres, their fronts, their whispers in saat.
SAT_COLS = ("#3FD8E6", "#8FB8FF", "#7FF0C8", "#FFD08A")


# ------------------------------------------------------------------------------------------------------------ timing


def timeline(cfg):
    fps = cfg["fps"]
    path = os.path.join(cfg["root"], "out", SLUG, "blender", "events.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"no {path}: node blender/{SLUG}/spec3d.mjs writes it (out/ is not in git)")
    with open(path, encoding="utf8") as fh:
        ev = json.load(fh)
    frames = {k: (round(a * fps), round(b * fps) - 1) for k, (a, b) in ev["shots"].items()}
    return SimpleNamespace(fps=fps, ev=ev, shots=ev["shots"], frames=frames, f=lambda sec: round(sec * fps))


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def pulses(t, ticks, decay=0.16):
    return sum(math.exp(-(t - k) / decay) for k in ticks if k <= t and t - k < 6 * decay)


def every(frames, fn):
    for f in range(frames[0], frames[1] + 1):
        fn(f, f / bpy.context.scene.render.fps)


# ----------------------------------------------------------------------------------------------------------- shading


def make_transparent(mat):
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    return mat


def shell_material(name, color, strength, fill=0.05, edge=(0.45, 1.0)):
    """A wave front or a range sphere: clear inside, its rim lit (Layer Weight facing), a faint fill. Node "fade" keys
    it (0 gone … 1)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    rim = nodes.new("ShaderNodeMapRange")
    rim.interpolation_type = "SMOOTHSTEP"
    rim.inputs["From Min"].default_value, rim.inputs["From Max"].default_value = edge
    links.new(lw.outputs["Facing"], rim.inputs["Value"])
    add = nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = fill
    links.new(rim.outputs["Result"], add.inputs[0])
    fade = nodes.new("ShaderNodeValue")
    fade.name = "fade"
    fade.outputs[0].default_value = 1.0
    amount = nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.use_clamp = True
    links.new(add.outputs[0], amount.inputs[0])
    links.new(fade.outputs[0], amount.inputs[1])
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c.linear(color)
    em.inputs["Strength"].default_value = strength
    tr = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    links.new(amount.outputs[0], mix.inputs[0])
    links.new(tr.outputs[0], mix.inputs[1])
    links.new(em.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])
    return make_transparent(mat)


# ------------------------------------------------------------------------------------------------------------ meshes


def uv_sphere(name, radius, mat=None, segs=48, rings=24):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = c.link(bpy.data.objects.new(name, mesh))
    if mat:
        mesh.materials.append(mat)
    return obj


def disk(name, radius, mat, segs=32):
    pts = [(radius * math.cos(2 * math.pi * i / segs), radius * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    return c.extrude(name, pts, 0.0, 0.0004, mat)


def circle_points(center, normal, radius, n=96):
    normal = Vector(normal).normalized()
    a = normal.orthogonal().normalized()
    b = normal.cross(a).normalized()
    return [Vector(center) + radius * (math.cos(2 * math.pi * i / n) * a + math.sin(2 * math.pi * i / n) * b) for i in range(n)]


def stars(name, center, radius, count, size, mat, seed, min_el=-90.0):
    rnd = random.Random(seed)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    placed = 0
    while placed < count:
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        if math.degrees(math.asin(v.z)) < min_el:
            continue
        r = size * (0.5 + rnd.random() ** 3 * 1.6)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(Vector(center) + v * radius))
        placed += 1
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


HIDE_KEYS = {}


def hidden_at(obj, f, hide):
    obj.hide_render = hide
    obj.keyframe_insert("hide_render", frame=f)
    obj.hide_viewport = hide
    obj.keyframe_insert("hide_viewport", frame=f)
    HIDE_KEYS.setdefault(obj.name, set()).add(f)


def show_between(obj, frames, a, b):
    """Rendered only for frames a…b of the shot's range."""
    if a > frames[0]:
        hidden_at(obj, frames[0], True)
    hidden_at(obj, max(a, frames[0]), False)
    if b < frames[1]:
        hidden_at(obj, b + 1, True)


# ----------------------------------------------------------------------------------------------------------- set A


def svg_path(d, steps=24):
    """Absolute M / C / S of the layout's paths → a polyline (layout units, y down)."""
    toks = re.findall(r"[MCS]|-?\d+(?:\.\d+)?", d)
    pts, cmd, i, cur, ctrl = [], None, 0, None, None
    while i < len(toks):
        if toks[i] in "MCS":
            cmd = toks[i]
            i += 1
        nums = [float(x) for x in toks[i:i + (2 if cmd == "M" else 6 if cmd == "C" else 4)]]
        if cmd == "M":
            cur, ctrl = (nums[0], nums[1]), None
            pts.append(cur)
            i += 2
            continue
        if cmd == "C":
            c1, c2, p = (nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])
            i += 6
        else:
            c1 = (2 * cur[0] - ctrl[0], 2 * cur[1] - ctrl[1]) if ctrl else cur
            c2, p = (nums[0], nums[1]), (nums[2], nums[3])
            i += 4
        for k in range(1, steps + 1):
            u = k / steps
            a, b, cc, d = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
            pts.append((a * cur[0] + b * c1[0] + cc * c2[0] + d * p[0], a * cur[1] + b * c1[1] + cc * c2[1] + d * p[1]))
        cur, ctrl = p, c2
    return pts


def world_xy(p, z=0.0):
    return Vector((p[0] * S, -p[1] * S, z))


def map_raster(n=2048):
    """The layout as one image over ±HALF: R avenues and bridges, G water, B blocks. Also the block list for the 3D city."""
    scale = n / (2 * HALF)
    img = np.zeros((n, n, 3), dtype=np.float32)
    segments = []

    def stroke(poly, width, ch):
        for (x0, y0), (x1, y1) in zip(poly[:-1], poly[1:]):
            segments.append((x0, y0, x1, y1, width, ch))
            r = width / 2
            c0 = int(max(0, (min(x0, x1) - r + HALF) * scale))
            c1 = int(min(n - 1, (max(x0, x1) + r + HALF) * scale)) + 1
            # Image rows run from the bottom: row = (HALF - y) * scale for the layout's y down.
            r0 = int(max(0, (HALF - max(y0, y1) - r) * scale))
            r1 = int(min(n - 1, (HALF - min(y0, y1) + r) * scale)) + 1
            if c1 <= c0 or r1 <= r0:
                continue
            xs = (np.arange(c0, c1) + 0.5) / scale - HALF
            ys = HALF - (np.arange(r0, r1) + 0.5) / scale
            X, Y = np.meshgrid(xs, ys)
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy or 1.0
            u = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1)
            d = np.hypot(X - (x0 + u * dx), Y - (y0 + u * dy))
            hit = d < r
            img[r0:r1, c0:c1, ch] = np.maximum(img[r0:r1, c0:c1, ch], hit.astype(np.float32))

    for d, width in WATER:
        stroke(svg_path(d), width, 1)
    for d in AVENUES:
        stroke(svg_path(d), AVENUE_W, 0)
    for x0, y0, x1, y1 in BRIDGES:
        stroke([(x0, y0), (x1, y1)], AVENUE_W, 0)

    seg = np.array([s_[:4] for s_ in segments])
    widths = np.array([s_[4] for s_ in segments])
    rnd = random.Random(11)
    blocks = []
    cell = 90.0
    for gx in np.arange(-HALF + cell / 2, HALF, cell):
        for gy in np.arange(-HALF + cell / 2, HALF, cell):
            dx, dy = seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1]
            L2 = np.maximum(dx * dx + dy * dy, 1.0)
            u = np.clip(((gx - seg[:, 0]) * dx + (gy - seg[:, 1]) * dy) / L2, 0, 1)
            d = np.hypot(gx - (seg[:, 0] + u * dx), gy - (seg[:, 1] + u * dy))
            if np.any(d < widths / 2 + 48):
                continue
            centre = math.hypot(gx - CORNER[0], gy - CORNER[1])
            h = (6 + rnd.random() ** 2 * 60 + 70 * math.exp(-centre / 900)) * (0.6 + 0.4 * rnd.random())
            w = cell * (0.62 + 0.14 * rnd.random())
            blocks.append((gx, gy, w, w * (0.75 + 0.25 * rnd.random()), h))
            c0, c1 = int((gx - w / 2 + HALF) * scale), int((gx + w / 2 + HALF) * scale)
            r0, r1 = int((HALF - gy - w / 2) * scale), int((HALF - gy + w / 2) * scale)
            img[max(0, r0):r1, max(0, c0):c1, 2] = 1.0
    return img, blocks


def raster_image(name, rgb):
    n = rgb.shape[0]
    image = bpy.data.images.new(name, n, n, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([rgb, np.ones((n, n, 1), dtype=np.float32)], axis=2)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def map_sampler(nodes, links, image, vector):
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Linear"
    tex.extension = "CLIP"
    links.new(vector, tex.inputs["Vector"])
    sep = nodes.new("ShaderNodeSeparateColor")
    links.new(tex.outputs["Color"], sep.inputs["Color"])
    return sep.outputs["Red"], sep.outputs["Green"], sep.outputs["Blue"]


def math_node(nodes, links, op, a, b=None, c3=None, clamp=False):
    n = nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c3)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            links.new(v, n.inputs[i])
    return n.outputs[0]


def mix_color(nodes, links, fac, a, b):
    m = nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    links.new(fac, c.socket(m, "Factor", "VALUE"))
    for name, v in (("A", a), ("B", b)):
        if isinstance(v, tuple):
            c.socket(m, name, "RGBA").default_value = v
        else:
            links.new(v, c.socket(m, name, "RGBA"))
    return c.socket(m, "Result", "RGBA", outputs=True)


def ground_material(image):
    """The city floor: dark land, glossy black water, warm street lights along the avenues, dimmer side streets."""
    mat = bpy.data.materials.new("ground")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / CITY, 1 / CITY, 1)
    mapping.inputs["Location"].default_value = (0.5, 0.5, 0)
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    av, water, block = map_sampler(nodes, links, image, mapping.outputs["Vector"])
    base = mix_color(nodes, links, water, c.linear("#0C1426"), c.linear("#020409"))
    links.new(base, bsdf.inputs["Base Color"])
    rough = math_node(nodes, links, "MULTIPLY_ADD", water, -0.7, 0.85)
    links.new(rough, bsdf.inputs["Roughness"])
    open_land = math_node(nodes, links, "MULTIPLY", math_node(nodes, links, "SUBTRACT", 1.0, water, clamp=True), math_node(nodes, links, "SUBTRACT", 1.0, block, clamp=True))
    side = math_node(nodes, links, "MULTIPLY", math_node(nodes, links, "SUBTRACT", open_land, av, clamp=True), 0.06)
    light = math_node(nodes, links, "ADD", math_node(nodes, links, "MULTIPLY", av, 1.4), side)
    bsdf.inputs["Emission Color"].default_value = c.linear(COL["street"])
    links.new(light, bsdf.inputs["Emission Strength"])
    return mat


def facade_material():
    """Blocks: dark facades, a few windows lit warm (a brick grid of windows, a noise picks the lit ones)."""
    mat = s.principled("facade", c.linear("#151C2A"), rough=0.7)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 420.0
    brick.inputs["Mortar Size"].default_value = 0.35
    links.new(coord.outputs["Object"], brick.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 260.0
    links.new(coord.outputs["Object"], noise.inputs["Vector"])
    lit = math_node(nodes, links, "GREATER_THAN", noise.outputs["Fac"], 0.56)
    window = math_node(nodes, links, "MULTIPLY", math_node(nodes, links, "SUBTRACT", 1.0, brick.outputs["Fac"], clamp=True), lit)
    bsdf.inputs["Emission Color"].default_value = c.linear("#FFC98A")
    links.new(math_node(nodes, links, "MULTIPLY", window, 2.2), bsdf.inputs["Emission Strength"])
    return mat


def screen_material(image, zoom=2.6):
    """The phone's map: the same raster, drawn as a map app draws it (navy, pale streets, dark water). Mapping node
    "window" holds the part shown; shot keys move it with the dot. Value "boost" flashes the backlight."""
    mat = bpy.data.materials.new("screen")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    uv = nodes.new("ShaderNodeTexCoord")
    window = nodes.new("ShaderNodeMapping")
    window.name = "window"
    links.new(uv.outputs["UV"], window.inputs["Vector"])
    av, water, block = map_sampler(nodes, links, image, window.outputs["Vector"])
    col = mix_color(nodes, links, block, c.linear("#13233F"), c.linear("#1D3256"))
    col = mix_color(nodes, links, water, col, c.linear("#0A1428"))
    col = mix_color(nodes, links, av, col, c.linear("#9FB7DA"))
    em = nodes.new("ShaderNodeEmission")
    em.name = "emit"
    links.new(col, em.inputs["Color"])
    boost = nodes.new("ShaderNodeValue")
    boost.name = "boost"
    boost.outputs[0].default_value = 1.0
    links.new(math_node(nodes, links, "MULTIPLY", boost.outputs[0], 1.15), em.inputs["Strength"])
    # Value "alpha" (1 opaque): the ghost phone lets its quartz cell, under the screen, show through.
    alpha = nodes.new("ShaderNodeValue")
    alpha.name = "alpha"
    alpha.outputs[0].default_value = 1.0
    see = nodes.new("ShaderNodeMixShader")
    links.new(alpha.outputs[0], see.inputs["Fac"])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], see.inputs[1])
    links.new(em.outputs[0], see.inputs[2])
    links.new(see.outputs[0], out.inputs[0])
    mat["zoom"] = zoom
    return mat


def screen_window(mat, size, at):
    """Mapping for the screen's window centred on layout point `at` (UV 0…1 across the screen)."""
    zoom, turn = mat["zoom"], mat.get("turn", 0.0)
    ku, kv = size[0] * zoom / CITY, size[1] * zoom / CITY
    cu, cv = (at[0] + HALF) / (2 * HALF), (HALF - at[1]) / (2 * HALF)
    node = mat.node_tree.nodes["window"]
    node.inputs["Scale"].default_value = (ku, kv, 1)
    # Turned with the phone's heading, so the streets on the screen run parallel to the same streets below it.
    node.inputs["Rotation"].default_value = (0, 0, turn)
    half = Matrix.Rotation(turn, 2) @ Vector((ku / 2, kv / 2))
    node.inputs["Location"].default_value = (cu - half.x, cv - half.y, 0)
    return node


def key_window(mat, size, f, at):
    node = screen_window(mat, size, at)
    node.inputs["Location"].keyframe_insert("default_value", frame=f)


def build_city(scene, cfg, w):
    rgb, blocks = map_raster()
    image = raster_image("citymap", rgb)
    w.ground = c.plane("ground", CITY, CITY, ground_material(image))
    mesh = bpy.data.meshes.new("blocks")
    bm = bmesh.new()
    for gx, gy, bw, bd, h in blocks:
        p = world_xy((gx, gy))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(p + Vector((0, 0, h * S / 2))) @ Matrix.Diagonal((bw * S, bd * S, h * S, 1)))
    bm.to_mesh(mesh)
    bm.free()
    w.blocks = c.link(bpy.data.objects.new("blocks", mesh))
    mesh.materials.append(facade_material())

    w.sky_stars = stars("skyStars", (0, 0, 0), 6.0, 700, 0.010, s.emission("star", c.linear("#CFE3FF"), 3.0), 3, min_el=12)

    w.dot_mat = s.emission("dot", c.linear(COL["marker"]), 4.0)
    w.dot = disk("dot", 0.0042, w.dot_mat)
    w.ring_mat = s.line_material("dotRing", c.linear(COL["marker"]), 3.0, base=1.0, visible=1.0)
    w.ring = c.tube("dotRing", circle_points((0, 0, 0), (0, 0, 1), 0.007, 48), 0.0006, w.ring_mat, sides=6)
    w.ring.parent = w.dot
    w.corner_mat = s.emission("corner", c.linear(COL["white"]), 1.2, visible=0.0)
    w.corner = c.tube("corner", circle_points(world_xy(CORNER, 0.0008), (0, 0, 1), 0.0055, 48), 0.0005, w.corner_mat, sides=6)

    # The phone: a dark slab, its map screen and the map's own dot; inside, its quartz clock (a cell that beats).
    w.phone = c.link(bpy.data.objects.new("phone", None))
    w.phone.rotation_euler = (math.radians(52), 0, math.radians(-12))
    w.phone_size = (0.066, 0.142)
    w.body_mat = s.ghost(s.plastic("phoneBody", "#20252C", gloss=0.6, alpha=1.0), COL["cyan"], strength=1.6)
    w.body = c.rounded_box("phoneBody", (0.072, 0.152, 0.008), 0.006, mat=w.body_mat)
    w.body.location.z = -0.004
    w.body.parent = w.phone
    w.screen_mat = screen_material(image)
    w.screen_mat["turn"] = w.phone.rotation_euler.z
    w.screen = c.plane("screen", *w.phone_size, w.screen_mat)
    uv = w.screen.data.uv_layers.active.data
    for loop, co in zip(w.screen.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv[loop].uv = co
    w.screen.location.z = 0.0042
    w.screen.parent = w.phone
    w.sdot_mat = s.emission("screenDot", c.linear(COL["marker"]), 5.0)
    w.sdot = disk("screenDot", 0.0026, w.sdot_mat)
    w.sdot.location.z = 0.0044
    w.sdot.parent = w.phone
    w.quartz_mat = s.emission("quartz", c.linear(COL["you"]), 2.0)
    w.quartz = c.lathe("quartz", [(0.0, -0.0025), (0.006, -0.0025), (0.006, 0.0025), (0.0, 0.0025)], 24, w.quartz_mat)
    w.quartz.location = (0.0, -0.035, -0.0005)
    w.quartz.parent = w.phone

    # The satellite's time card when it reaches the phone (cyan, the same beat as the atomic clock), and the arc between
    # the two clocks (their difference).
    w.card_mat = s.emission("card", c.linear(COL["cyan"]), 2.5)
    w.card = c.rounded_box("card", (0.022, 0.014, 0.002), 0.003, mat=w.card_mat)
    w.card.hide_render = True
    w.arc_mat = s.line_material("arc", c.linear(COL["white"]), 2.5, base=1.0, visible=1.0)

    # Lightning and the sound ring (simsek), the arriving front (isik).
    w.bolt_mat = s.emission("bolt", c.linear("#E8F0FF"), 30.0, visible=0.0)
    w.flash = bpy.data.lights.new("flash", "POINT")
    w.flash.energy = 0.0
    w.flash.color = (0.8, 0.88, 1.0)
    w.flash_obj = c.link(bpy.data.objects.new("flash", w.flash))
    w.sound_mat = s.line_material("sound", c.linear(COL["white"]), 2.2, base=1.0, visible=0.0)
    w.dome_mat = shell_material("dome", COL["cyan"], 3.0, fill=0.03)

    w.moon = bpy.data.lights.new("moon", "SUN")
    w.moon.energy = 0.35
    w.moon.color = (0.72, 0.8, 1.0)
    moon = c.link(bpy.data.objects.new("moon", w.moon))
    moon.rotation_euler = (math.radians(50), 0, math.radians(-30))
    w.phone_lights = []


def along_avenue(y):
    """The point at layout y on the avenue through CORNER, kept as far off its centre line as CORNER is: the hook's
    step stays on the street, on the screen as on the ground."""
    p = np.array(svg_path(AVENUES[1]))
    return CORNER[0] + float(np.interp(y, p[:, 1], p[:, 0]) - np.interp(CORNER[1], p[:, 1], p[:, 0])), y


def dot_at(t, ev):
    """Where the phone believes it is (layout units): the hook's step, the 300 m slide, the correction home."""
    if t < ev["shots"]["kayma"][0]:
        return along_avenue(CORNER[1] + 120.0 * smooth(ramp(min(t, 2.0), 0.4, 2.0)))
    if t < ev["shots"]["bulusma"][0]:
        slid = SLIDE * smooth(ramp(t, *ev["slide"]))
        return (CORNER[0] + slid * 0.13, CORNER[1] + slid)
    home = smooth(ramp(t, ev["land"] - 0.5, ev["land"]))
    return (CORNER[0] + SLIDE * 0.13 * (1 - home), CORNER[1] + SLIDE * (1 - home))


def place_phone(w, f, at):
    p = world_xy(at, 0.0006)
    w.dot.location = p
    w.dot.keyframe_insert("location", frame=f)
    w.phone.location = p + PHONE_LIFT
    w.phone.keyframe_insert("location", frame=f)
    key_window(w.screen_mat, w.phone_size, f, at)


def phone_world(w, local):
    bpy.context.view_layer.update()
    return w.phone.matrix_world @ Vector(local)


# ----------------------------------------------------------------------------------------------------------- set B


def land_raster(path, width=2048, height=1024):
    """Natural Earth's land polygons → an equirectangular mask (R land, G coast), even-odd per ring."""
    with open(path, encoding="utf8") as fh:
        data = json.load(fh)
    rings = []
    for feat in data["features"]:
        g = feat["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            rings.extend(np.asarray(r, dtype=np.float64) for r in poly)
    lat = -90 + (np.arange(height) + 0.5) * 180 / height
    land = np.zeros((height, width), dtype=bool)
    for r in rings:
        x0, y0, x1, y1 = r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]
        for i in np.nonzero((lat >= r[:, 1].min()) & (lat <= r[:, 1].max()))[0]:
            L = lat[i]
            m = (y0 <= L) != (y1 <= L)
            if not m.any():
                continue
            xs = np.sort(((x0[m] + (L - y0[m]) * (x1[m] - x0[m]) / (y1[m] - y0[m])) + 180) / 360 * width)
            row = np.zeros(width, dtype=bool)
            for a, b in zip(xs[0::2], xs[1::2]):
                row[int(math.ceil(a - 0.5)):int(math.floor(b - 0.5)) + 1] = True
            land[i] ^= row
    coast = (land ^ np.roll(land, 1, 0)) | (land ^ np.roll(land, 1, 1))
    coast = coast | np.roll(coast, 1, 0) | np.roll(coast, 1, 1)
    rgb = np.zeros((height, width, 4), dtype=np.float32)
    rgb[..., 0] = land
    rgb[..., 1] = coast
    rgb[..., 3] = 1.0
    image = bpy.data.images.new("land", width, height, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(rgb.ravel())
    image.pack()
    return image


def earth_material(image):
    """Navy oceans, cyan land, a lighter coast; lit by the sun (it is a real body, not a light). Longitude and latitude
    from the object's own coordinates, so no UV seam."""
    mat = s.principled("earth", c.linear("#0B1D3F"), rough=0.75)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs[0])
    lon = math_node(nodes, links, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
    u = math_node(nodes, links, "MULTIPLY_ADD", lon, 1 / (2 * math.pi), 0.5)
    lat = math_node(nodes, links, "ARCSINE", math_node(nodes, links, "MINIMUM", math_node(nodes, links, "MAXIMUM", sep.outputs["Z"], -1.0), 1.0))
    v = math_node(nodes, links, "MULTIPLY_ADD", lat, 1 / math.pi, 0.5)
    comb = nodes.new("ShaderNodeCombineXYZ")
    links.new(u, comb.inputs["X"])
    links.new(v, comb.inputs["Y"])
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Linear"
    links.new(comb.outputs[0], tex.inputs["Vector"])
    sp = nodes.new("ShaderNodeSeparateColor")
    links.new(tex.outputs["Color"], sp.inputs["Color"])
    col = mix_color(nodes, links, sp.outputs["Red"], c.linear("#0B1D3F"), c.linear("#2A8C9C"))
    col = mix_color(nodes, links, math_node(nodes, links, "MULTIPLY", sp.outputs["Green"], 0.6), col, c.linear("#7FE6F0"))
    links.new(col, bsdf.inputs["Base Color"])
    return mat


def latlon_dir(lat, lon):
    a, b = math.radians(lat), math.radians(lon)
    return Vector((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)))


def turn_toward(d, toward, angle):
    axis = d.cross(Vector(toward).normalized())
    return (Quaternion(axis.normalized(), math.radians(angle)) @ d).normalized()


def panel_material():
    """Solar panels: dark blue cells in a lighter grid, glossy (a panel, not a blue slab)."""
    mat = s.principled("satPanel", c.linear("#14244A"), rough=0.25, coat=0.5)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coord = nodes.new("ShaderNodeTexCoord")
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 110.0
    brick.inputs["Mortar Size"].default_value = 0.04
    brick.inputs["Color1"].default_value = c.linear("#14244A")
    brick.inputs["Color2"].default_value = c.linear("#1A2E5C")
    brick.inputs["Mortar"].default_value = c.linear("#4A5D8A")
    links.new(coord.outputs["Object"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def build_satellite_template():
    """One satellite (gold body, two panels, an antenna plate facing -z = the Earth), instanced 34 times; inside the
    body its atomic clock, a cyan cell that beats. The body ghosts (X-ray) to show it."""
    coll = bpy.data.collections.new("satellite")

    def own(obj):
        bpy.context.scene.collection.objects.unlink(obj)
        coll.objects.link(obj)
        return obj

    mats = SimpleNamespace(
        body=s.ghost(s.metal("satBody", "#C9A04A", rough=0.42, alpha=1.0), COL["cyan"], strength=2.0),
        panel=panel_material(),
        dish=s.metal("satDish", "#D9DDE3", rough=0.3),
        cell=s.emission("cell", c.linear(COL["cyan"]), 3.0),
    )
    body = own(c.rounded_box("satBodyObj", (0.04, 0.04, 0.055), 0.004, mat=mats.body))
    body.location.z = -0.0275
    for side in (-1, 1):
        arm = own(c.rounded_box(f"satArm{side}", (0.03, 0.004, 0.004), 0.001, mat=mats.dish))
        arm.location = (side * 0.035, 0, -0.002)
        panel = own(c.rounded_box(f"satPanel{side}", (0.09, 0.034, 0.002), 0.001, mat=mats.panel))
        panel.location = (side * 0.095, 0, -0.001)
    own(c.lathe("satDishObj", [(0.0, -0.0285), (0.017, -0.0285), (0.012, -0.034), (0.0, -0.034)], 32, mats.dish))
    own(c.lathe("satCell", [(0.0, -0.007), (0.008, -0.007), (0.008, 0.007), (0.0, 0.007)], 24, mats.cell))
    return coll, mats


def sat_pos(p, k, t):
    inc, raan = math.radians(55), math.radians(60 * p)
    u = math.radians(72 * k + 12 * p) + OMEGA * t
    v = Vector((ORBIT * math.cos(u), ORBIT * math.sin(u) * math.cos(inc), ORBIT * math.sin(u) * math.sin(inc)))
    return BO + Matrix.Rotation(raan, 3, "Z") @ v


def face_earth(obj, pos, prev=None):
    q = (BO - pos).to_track_quat("-Z", "Y")
    obj.rotation_euler = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()


def instance(coll, name, pos):
    e = c.link(bpy.data.objects.new(name, None))
    e.instance_type = "COLLECTION"
    e.instance_collection = coll
    e.location = pos
    face_earth(e, pos)
    return e


def build_space(scene, cfg, w):
    image = land_raster(os.path.join(cfg["assets"], "natural_earth_110m_land", "ne_110m_land.geojson"))
    w.earth = uv_sphere("earth", 1.0, earth_material(image), segs=128, rings=64)
    w.earth.location = BO
    # North stays up (a turn about z, then a tilt toward the camera): a globe on its side is not read as the Earth.
    lat, lon = YOU_LATLON
    az = math.degrees(math.atan2(YOU_DIR.y, YOU_DIR.x))
    tilt = math.degrees(math.asin(YOU_DIR.z)) - lat
    spin = Quaternion((0, 0, 1), math.radians(az - lon))
    axis = Vector((-math.sin(math.radians(az)), math.cos(math.radians(az)), 0))
    w.earth.rotation_mode = "QUATERNION"
    w.earth.rotation_quaternion = Quaternion(axis, -math.radians(tilt)) @ spin
    w.atmo_mat = shell_material("atmosphere", "#6CC0FF", 1.4, fill=0.0, edge=(0.55, 1.0))
    w.atmo = uv_sphere("atmosphere", 1.035, w.atmo_mat, segs=96, rings=48)
    w.atmo.location = BO
    you_world = w.earth.rotation_quaternion @ latlon_dir(lat, lon)
    if (you_world - YOU_DIR).length > 1e-3:
        raise ValueError(f"the Earth's turn puts {YOU_LATLON} at {tuple(you_world)}, not {tuple(YOU_DIR)}")
    w.you = BO + YOU_DIR * 1.002
    w.you_mat = s.emission("you", c.linear(COL["you"]), 4.0)
    w.you_obj = uv_sphere("you", 0.018, w.you_mat, 16, 8)
    w.you_obj.location = w.you

    w.space_stars = stars("spaceStars", BO, 60.0, 1400, 0.07, s.emission("starB", c.linear("#CFE3FF"), 2.5), 5)
    w.sun = bpy.data.lights.new("sun", "SUN")
    w.sun.energy = 3.2
    w.sun.angle = math.radians(1.0)
    sun = c.link(bpy.data.objects.new("sun", w.sun))
    sun.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-35))

    w.sat_coll, w.sat_mats = build_satellite_template()
    w.sats = []
    for p in range(6):
        for k in range(5):
            w.sats.append((p, k, instance(w.sat_coll, f"sat{p}{k}", sat_pos(p, k, 0.0))))
    w.orbit_mat = s.emission("orbit", c.linear(COL["cyan"]), 0.5)
    w.orbits = []
    for p in range(6):
        pts_ = [sat_pos(p, 0, x) for x in np.linspace(0, 2 * math.pi / OMEGA, 128, endpoint=False)]
        w.orbits.append(c.tube(f"orbit{p}", pts_, 0.0035, w.orbit_mat, sides=5))

    # The four measuring satellites, fixed for the geometry: S1 overhead, S2 at 1.28 × S1's distance (decision 2).
    d1 = YOU_DIR
    cos2 = (ORBIT ** 2 + 1 - ((ORBIT - 1) * 25800 / 20200) ** 2) / (2 * ORBIT)
    d2 = turn_toward(d1, (-1, 0, 0), math.degrees(math.acos(cos2)))
    d3 = turn_toward(d1, (1, 0, 0.7), 44)
    d4 = turn_toward(d1, (0.5, -0.2, -1), 46)
    w.S = [BO + ORBIT * d for d in (d1, d2, d3, d4)]
    w.r = [(p - w.you).length for p in w.S]
    w.meas = [instance(w.sat_coll, f"S{i + 1}", p) for i, p in enumerate(w.S)]
    w.sphere_mats = [shell_material(f"sphere{i + 1}", col, 1.6, fill=0.035) for i, col in enumerate(SAT_COLS)]
    w.spheres = [uv_sphere(f"sphere{i + 1}", 1.0, m, 64, 32) for i, m in enumerate(w.sphere_mats)]
    for sph, p in zip(w.spheres, w.S):
        sph.location = p
        sph.scale = (0.001,) * 3
    # Tur 1: the circle in the colour of "you" (where you can be), thicker than any sphere's edge.
    w.circle_mat = s.line_material("circle", c.linear(COL["you"]), 5.0, base=1.0, visible=1.0)
    w.points_mat = s.emission("points", c.linear(COL["white"]), 6.0, visible=0.0)
    w.twin_mat = s.emission("twin", c.linear(COL["white"]), 6.0, visible=0.0)
    w.shell_mat = shell_material("shell", COL["cyan"], 2.2, fill=0.03)
    w.card_b_mat = s.emission("cardB", c.linear(COL["cyan"]), 3.0, visible=0.0)
    w.card_b = c.rounded_box("cardB", (0.05, 0.032, 0.004), 0.006, mat=w.card_b_mat)
    w.card_b.location = BO
    w.shells = []


def two_circle(w, i, j):
    c1, c2, r1, r2 = w.S[i], w.S[j], w.r[i], w.r[j]
    d = (c2 - c1).length
    n = (c2 - c1) / d
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    return c1 + n * a, n, math.sqrt(max(r1 * r1 - a * a, 0.0))


def mirror_point(w):
    m = (w.S[1] - w.S[0]).cross(w.S[2] - w.S[0]).normalized()
    return w.you - 2 * (w.you - w.S[0]).dot(m) * m


def shell(w, name, centre, born, speed, until, frames, mat=None):
    """A front leaving `centre` at `born`, its radius growing at `speed` until `until`, then gone."""
    fps = bpy.context.scene.render.fps
    sph = uv_sphere(name, 1.0, mat or w.shell_mat, 48, 24)
    sph.location = centre
    for f in range(frames[0], frames[1] + 1):
        sph.scale = (max(0.001, speed * (f / fps - born)),) * 3
        sph.keyframe_insert("scale", frame=f)
    show_between(sph, frames, round(born * fps), round(until * fps))
    w.shells.append(sph)
    return sph


# ----------------------------------------------------------------------------------------------------------- cameras


def view(dist, az, el, target, lens, sy=960):
    target = Vector(target)
    return aimed(s.orbit(dist, az, el, target), target, lens, sy)


def aimed(loc, target, lens, sy=960):
    """A camera key at `loc` aimed so that `target` lands at screen y `sy`."""
    mm = lens[0]
    theta = math.atan((960 - sy) / 960 * (s.SENSOR / 2) / mm)
    d = Vector(target) - Vector(loc)
    right = d.normalized().cross(Vector((0, 0, 1)))
    if right.length < 1e-6:
        right = Vector((1, 0, 0))
    right.normalize()
    up = right.cross(d.normalized()).normalized()
    return SimpleNamespace(loc=Vector(loc), aim=Vector(target) - up * d.length * math.tan(theta), lens=lens, focus=Vector(target))


def key_cam(cam, focus, f, k):
    cam.location = k.loc
    q = (k.aim - k.loc).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    c.key(cam.data, "lens", f, k.lens[0])
    c.key(cam.data.dof, "aperture_fstop", f, k.lens[1])
    focus.location = k.focus
    focus.keyframe_insert("location", frame=f)


def lerp_view(a, b, x):
    return SimpleNamespace(
        loc=a.loc.lerp(b.loc, x),
        aim=a.aim.lerp(b.aim, x),
        lens=(a.lens[0] + (b.lens[0] - a.lens[0]) * x, a.lens[1] + (b.lens[1] - a.lens[1]) * x),
        focus=a.focus.lerp(b.focus, x),
    )


def dolly(cam, focus, t, a, b, ka, kb, steps=8, log=False):
    """Keys from ka at second a to kb at b, eased; with log, the distance to the aim changes geometrically (a long
    pull-back reads as steady)."""
    for i in range(steps + 1):
        x = smooth(i / steps)
        k = lerp_view(ka, kb, x)
        if log:
            da, db = (ka.loc - ka.aim).length, (kb.loc - kb.aim).length
            k.loc = k.aim + (k.loc - k.aim).normalized() * (da * (db / da) ** x)
        key_cam(cam, focus, t.f(a + (b - a) * i / steps), k)


CUT_FRAMES = set()


def cut(cam, focus, t, sec, before, after):
    key_cam(cam, focus, t.f(sec) - 1, before)
    key_cam(cam, focus, t.f(sec), after)
    CUT_FRAMES.add(t.f(sec) - 1)


def hard_cuts(ids):
    """The key before each cut holds until the cut (CONSTANT): eased, the motion blur of the cut's first frame (the
    shutter opens at the frame, shoot) would pass through every view between the two."""
    for idd in ids:
        for fc in c.fcurves(idd):
            for kp in fc.keyframe_points:
                if round(kp.co.x) in CUT_FRAMES:
                    kp.interpolation = "CONSTANT"


# --------------------------------------------------------------------------------------------------------- animation


def ticks(a, b, period, phase=0.0, jitter=0.0, seed=1):
    rnd = random.Random(seed)
    out, x = [], a + phase
    while x < b:
        out.append(x)
        x += period + (rnd.uniform(-jitter, jitter) if jitter else 0.0)
    return out


def beat(mat, frames, base, peak, tk, node="emit", decay=0.16):
    every(frames, lambda f, sec: c.key_socket(mat, node, f, base + peak * pulses(sec, tk, decay), socket="Strength"))


def atomic_ticks(a, b):
    return ticks(a, b, 0.8)


def dot_ring(w, frames):
    def key(f, sec):
        x = ((sec - 0.2) % 1.6) / 1.6
        w.ring.scale = (1 + 1.6 * x,) * 3
        w.ring.keyframe_insert("scale", frame=f)
        c.key_socket(w.ring_mat, "fade", f, max(0.0, 1 - x))
    every(frames, key)


def follow_dot(w, t, frames):
    every(frames, lambda f, sec: place_phone(w, f, dot_at(sec, t.ev)))
    dot_ring(w, frames)


def screen_spot(w, at, home):
    """Phone-local point of the screen that shows layout point `at` while the screen's map is centred on `home`."""
    mat = w.screen_mat
    zoom, turn = mat["zoom"], mat.get("turn", 0.0)
    ku, kv = w.phone_size[0] * zoom / CITY, w.phone_size[1] * zoom / CITY
    uv = Matrix.Rotation(-turn, 2) @ Vector(((at[0] - home[0]) / (2 * HALF), -(at[1] - home[1]) / (2 * HALF)))
    return Vector((uv.x / ku * w.phone_size[0], uv.y / kv * w.phone_size[1], w.sdot.location.z))


def slide_dot(w, t, frames, home=CORNER):
    """Tur 1 (kayma, bulusma): the phone stays on `home`; the dot it believes in moves (dot_at), on the ground with its
    ring and on the screen's still map. Twice its size: from the map view it is lost on the lit avenue."""
    w.dot.scale = (2.0, 2.0, 1.0)

    def key(f, sec):
        at = dot_at(sec, t.ev)
        place_phone(w, f, home)
        w.dot.location = world_xy(at, 0.0006)
        w.dot.keyframe_insert("location", frame=f)
        w.sdot.location = screen_spot(w, at, home)
        w.sdot.keyframe_insert("location", frame=f)
    every(frames, key)
    dot_ring(w, frames)


def screen_frame(k, depth):
    """Camera key k's rotation, and a function (px, py) → the world point at that pixel of the 1080 × 1920 frame,
    `depth` metres in front of it; with the scale of one pixel there."""
    rot = (k.aim - k.loc).to_track_quat("-Z", "Y")
    m = rot.to_matrix()
    half = depth * (s.SENSOR / 2) / k.lens[0]
    px_size = half / 960

    def at(px, py):
        return k.loc - m.col[2] * depth + m.col[0] * ((px - 540) * px_size) + m.col[1] * ((960 - py) * px_size)
    return rot, at, px_size


def flat_text(name, body, size, mat, typeface, parent, y):
    txt = c.text(name, body, size, typeface, mat)
    txt.parent = parent
    txt.location = (0, y, 1.5)
    return txt


def time_card(name, title, time, col, rot, centre, px):
    """A still clock reading facing the camera, built in pixels (an empty scaled to one pixel at its depth); returns
    its panel and its materials (each keyed by "fade")."""
    root = c.link(bpy.data.objects.new(name, None))
    root.location = centre
    root.rotation_mode = "QUATERNION"
    root.rotation_quaternion = rot
    root.scale = (px,) * 3
    mats = [s.emission(f"{name}{part}", c.linear(hexa), k) for part, hexa, k in (("Panel", "#0B1830", 1.0), ("Edge", col, 2.2), ("Ink", col, 1.8), ("Digits", COL["white"], 1.6))]
    outline = [(x, y) for x, y, _ in c.rounded_rect(200, 75, 22)]
    panel = c.extrude(f"{name}Panel", outline, 0.0, 1.0, mats[0])
    panel.parent = root
    edge = c.tube(f"{name}Edge", c.rounded_rect(200, 75, 22, z=1.2), 2.6, mats[1], sides=6)
    edge.parent = root
    flat_text(f"{name}Title", title, 34, mats[2], c.font(), root, 36)
    flat_text(f"{name}Time", time, 60, mats[3], c.font(MONO), root, -24)
    return panel, mats


def arrival_ring(name, col, at, normal, sec, frames, f, grow=(0.04, 0.22), life=0.6):
    """A ring opening round `at` at second `sec` and fading: something has arrived there (f: second → frame)."""
    mat = s.line_material(name, c.linear(col), 5.0, base=1.0, visible=0.0)
    ring = c.tube(name, circle_points((0, 0, 0), normal, 1.0, 128), 0.05, mat, sides=6)
    ring.location = at

    def key(f, t):
        x = ramp(t, sec, sec + life)
        ring.scale = (grow[0] + (grow[1] - grow[0]) * (1 - (1 - x) ** 2),) * 3
        ring.keyframe_insert("scale", frame=f)
    every(frames, key)
    for t, v in ((sec - 0.04, 0.0), (sec, 1.0), (sec + life, 0.0)):
        c.key_socket(mat, "fade", f(t), v)
    return ring


def phone_key_lights(w, target):
    w.phone_lights = list(s.three_point(target, scale=0.55, ground=(w.ground, w.blocks)).values())
    for L in w.phone_lights:
        L["on"] = L.energy


def ghost_phone(w, f0, f1):
    c.key_socket(w.body_mat, "alpha", f0, 1.0)
    c.key_socket(w.body_mat, "ghost", f0, 0.0)
    c.key_socket(w.body_mat, "alpha", f1, 0.18)
    c.key_socket(w.body_mat, "ghost", f1, 1.0)
    c.key_socket(w.screen_mat, "alpha", f0, 1.0)
    c.key_socket(w.screen_mat, "alpha", f1, SCREEN_GHOST)


def dock_card(w, f):
    """The time card beside the phone, on its left, level with the quartz cell, shown from frame f."""
    bpy.context.scene.frame_set(f)
    hidden_at(w.card, f, False)
    p = phone_world(w, (-0.055, -0.02, 0.006))
    w.card.location = p
    w.card.rotation_euler = w.phone.rotation_euler
    w.card.keyframe_insert("location", frame=f)
    w.card.keyframe_insert("rotation_euler", frame=f)
    return p


def arc_between(w, a, b, lift=0.02):
    mid = (a + b) / 2 + Vector((0, 0, lift))
    pts_ = [(1 - u) ** 2 * a + 2 * u * (1 - u) * mid + u * u * b for u in np.linspace(0, 1, 32)]
    return c.tube("arc", pts_, 0.0007, w.arc_mat, sides=6, closed=False)


def set_phase(w, f, space):
    """Which set the camera is in from frame f: its light and its sky. The keys hold until the next (CONSTANT): eased,
    the space sun (a SUN lights both sets) would rise over the city through the whole shot before the cut."""
    w.bg.inputs["Color"].default_value = c.linear(COL["space"] if space else COL["sky"])
    w.bg.inputs["Color"].keyframe_insert("default_value", frame=f)
    lights = []
    if hasattr(w, "sun"):
        c.key(w.sun, "energy", f, 3.2 if space else 0.0)
        lights.append(w.sun)
    if hasattr(w, "moon"):
        c.key(w.moon, "energy", f, 0.0 if space else 0.35)
        lights.append(w.moon)
    for L in w.phone_lights:
        c.key(L, "energy", f, 0.0 if space else L["on"])
        lights.append(L)
    for idd in [w.bg.id_data, *lights]:
        for fc in c.fcurves(idd):
            for kp in fc.keyframe_points:
                if round(kp.co.x) == f:
                    kp.interpolation = "CONSTANT"


def pts(obj, local=None):
    return lambda dg: [obj.matrix_world @ Vector(p) for p in local] if local is not None else c.object_points(obj, dg)


def cell_points(inst):
    """The atomic clock cell inside satellite instance `inst`, as drawn: a leader to it ends on the cell, not on a box
    round it."""
    cell = bpy.data.objects["satCell"]
    return lambda dg: [inst.matrix_world @ cell.matrix_world @ v.co for v in cell.data.vertices]


def cube_pts(centre, half):
    return [Vector(centre) + Vector((x, y, z)) * half for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]


def ground_rect(centre, half_w, half_h):
    p = world_xy(centre)
    return lambda dg: [p + Vector((x * half_w, y * half_h, 0)) for x in (-1, 1) for y in (-1, 1)]


def visible_sets(phases):
    """hidden(f) for a shot of phases [(first frame, ids drawn)]: an id of another phase is hidden."""
    every_id = {i for p in phases for i in p[1]}

    def hidden(f):
        cur = [p for p in phases if p[0] <= f][-1]
        return sorted(every_id - set(cur[1]))
    return hidden


def sat_points(w):
    return lambda dg: [p for _, _, e in w.sats for p in cube_pts(e.matrix_world.translation, 0.09)]


def move_constellation(w, frames):
    def key(f, sec):
        for p, k, e in w.sats:
            pos = sat_pos(p, k, sec)
            e.location = pos
            face_earth(e, pos, e.rotation_euler)
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("rotation_euler", frame=f)
    every(frames, key)


def hide_all(objs, f):
    for o in objs:
        hidden_at(o, f, True)


def swap(hide, show, frames, f):
    """From frame f: `hide` leaves, `show` (hidden before f) comes."""
    for o in hide:
        # A lone "hidden" key holds for the whole shot; what leaves at f must be keyed shown from the start, unless
        # something already keyed it there (hide_all, show_between).
        if not any(k <= frames[0] for k in HIDE_KEYS.get(o.name, ())):
            hidden_at(o, frames[0], False)
        hidden_at(o, f, True)
    for o in show:
        hidden_at(o, frames[0], True)
        hidden_at(o, f, False)


def sat_ghost(w, f0, f1, alpha=0.22):
    c.key_socket(w.sat_mats.body, "alpha", f0, 1.0)
    c.key_socket(w.sat_mats.body, "ghost", f0, 0.0)
    c.key_socket(w.sat_mats.body, "alpha", f1, alpha)
    c.key_socket(w.sat_mats.body, "ghost", f1, 1.0)


def city_objs(w):
    return [w.ground, w.blocks, w.sky_stars, w.phone, w.body, w.screen, w.sdot, w.dot, w.ring, w.quartz, w.corner]


def space_objs(w):
    return [w.earth, w.atmo, w.space_stars, w.you_obj, w.card_b, *w.meas, *w.orbits, *(e for _, _, e in w.sats), *w.spheres]


# kanca --------------------------------------------------------------------------------------------------------------


def light_path(sec):
    """The satellite seen from the street: a steady point crossing the stars slowly (it does not turn to us)."""
    x = ramp(sec, 1.5, 5.6)
    az, el = math.radians(192 - 14 * x), math.radians(46 + 6 * x)
    return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * 5.6


def shot_kanca(t, w, frames, cam, focus):
    a, b = t.shots["kanca"]
    rise = t.ev["cuts"]["kanca"]
    follow_dot(w, t, frames)
    home = world_xy(dot_at(0.0, t.ev))
    phone_key_lights(w, home + PHONE_LIFT)
    set_phase(w, frames[0], False)
    w.light_mat = s.emission("satLight", c.linear("#FFF3D6"), 12.0)
    w.light = uv_sphere("satLight", 0.018, w.light_mat, 12, 6)
    every(frames, lambda f, sec: (setattr(w.light, "location", light_path(sec)), w.light.keyframe_insert("location", frame=f)))
    beat(w.sdot_mat, frames, 4.0, 6.0, [t.ev["ping"]], decay=0.25)
    # The camera holds still over the step, so the phone and both dots are seen to move together; it does not follow
    # the light either, which crosses the stars (a light kept still on screen read as a star or a planet).
    still = world_xy(dot_at(1.2, t.ev)) + Vector((0, 0.015, 0.04))
    k0 = view(0.34, -18, 30, still, (50, 2.8), sy=880)
    k1 = view(0.33, -14, 30, still, (50, 2.8), sy=880)
    dolly(cam, focus, t, a, rise - 0.04, k0, k1, steps=4)
    street = world_xy(dot_at(3.0, t.ev)) + Vector((0.02, -0.12, 0.018))
    # Aimed where the light ends: uydu opens with the satellite on that spot (the 5,40 match).
    s0 = aimed(street, light_path(b), (35, 5.6), sy=700)
    s1 = aimed(street + Vector((0, 0, 0.01)), light_path(b), (35, 5.6), sy=700)
    cut(cam, focus, t, rise, k1, s0)
    dolly(cam, focus, t, rise, b, s0, s1, steps=6)
    objects = {
        "phone": pts(w.body),
        "screen": pts(w.screen),
        "dot": pts(w.dot),
        "city": lambda dg: [world_xy(CORNER) + Vector((x, y, 0)) for x in (-0.25, 0.25) for y in (-0.1, 0.4)],
        "light": pts(w.light),
        "sky": lambda dg: [light_path(sec) for sec in (1.5, 3.5, 5.6)] + [Vector((x, y, 5.0)) for x in (-1.5, 1.5) for y in (-1.5, 1.5)],
    }
    subject = lambda f: ("medium", ["phone", "dot"]) if f < t.f(rise) else ("wide", ["sky"])
    return objects, subject, None


# uydu ---------------------------------------------------------------------------------------------------------------


def shot_uydu(t, w, frames, cam, focus):
    a, b = t.shots["uydu"]
    set_phase(w, frames[0], True)
    move_constellation(w, frames)
    hide_all([*w.spheres, w.card_b, w.you_obj], frames[0])
    s1 = w.S[0]
    out = (s1 - BO).normalized()
    k0 = aimed(s1 + out * 0.3 + Vector((0.2, -0.36, 0.04)), s1, (50, 4.0), sy=700)
    k1 = view(8.2, -8, 18, BO + Vector((0, 0, 0.35)), (35, 8.0), sy=900)
    dolly(cam, focus, t, a, b, k0, k1, steps=10, log=True)
    objects = {"satellite": lambda dg: cube_pts(s1, 0.1), "earth": pts(w.earth), "constellation": sat_points(w)}
    subject = lambda f: ("close", ["satellite"]) if f < t.f(a + 1.4) else ("wide", ["earth", "constellation"])
    return objects, subject, None


# saat ---------------------------------------------------------------------------------------------------------------


def spread(w, first, sec, n, gap):
    """The n satellites nearest to point `first` at second `sec` that keep `gap` from it and from each other."""
    taken, out = [first], []
    for p, k, e in sorted(w.sats, key=lambda x: (sat_pos(x[0], x[1], sec) - first).length):
        q = sat_pos(p, k, sec)
        if len(out) < n and all((q - x).length >= gap for x in taken):
            taken.append(q)
            out.append((p, k, e))
    return out


def shot_saat(t, w, frames, cam, focus):
    a, b = t.shots["saat"]
    split = t.ev["cuts"]["saat"]
    set_phase(w, frames[0], True)
    move_constellation(w, frames)
    hide_all([*w.spheres, w.card_b, w.you_obj], frames[0])
    s1 = w.S[0]
    out = (s1 - BO).normalized()
    sat_ghost(w, t.f(a + 0.35), t.f(a + 0.85))
    beat(w.sat_mats.cell, frames, 2.0, 7.0, atomic_ticks(a + 0.4, b + 1))
    k0 = aimed(s1 + out * 0.12 + Vector((0.16, -0.2, 0.0)), s1, (85, 4.0), sy=860)
    k1 = aimed(s1 + out * 0.1 + Vector((0.2, -0.16, 0.03)), s1, (85, 4.0), sy=860)
    dolly(cam, focus, t, a, split - 0.04, k0, k1, steps=4)
    wide0 = view(5.4, -4, 32, BO + out * 1.6, (35, 8.0), sy=880)
    wide1 = view(5.0, 6, 34, BO + out * 1.6, (35, 8.0), sy=880)
    cut(cam, focus, t, split, k1, wide0)
    dolly(cam, focus, t, split, b, wide0, wide1, steps=6)
    # Tur 1: four satellites, each whispering in its own colour (a halo on it, its fronts); the fronts stay small and
    # fade as they open, so they never reach the Earth.
    senders = [(s1, w.meas[0])] + [(None, e, p, k) for p, k, e in spread(w, s1, split, 3, gap=1.25)]
    for i, (sender, col) in enumerate(zip(senders, SAT_COLS)):
        mat = shell_material(f"whisper{i}", col, 2.6, fill=0.02)
        halo = uv_sphere(f"halo{i}", 0.13, shell_material(f"halo{i}", col, 2.4, fill=0.08), 32, 16)
        halo.parent = sender[1]
        for j, born in enumerate(np.arange(split + 0.1 + 0.3 * i, b, 1.25)):
            born = float(born)
            centre = sender[0] if sender[0] is not None else sat_pos(sender[2], sender[3], born)
            shell(w, f"shell{i}_{j}", centre, born, 0.5, min(b, born + 1.1), frames, mat)
            for sec, v in ((born, 1.0), (born + 0.55, 1.0), (born + 1.1, 0.0)):
                c.key_socket(mat, "fade", t.f(sec), v)
        show_between(halo, frames, t.f(split), frames[1])
    objects = {
        "satellite": lambda dg: cube_pts(s1, 0.1),
        "clock": cell_points(w.meas[0]),
        "shells": lambda dg: [p for sh in w.shells if not sh.hide_render for p in c.object_points(sh, dg)[::40]] or cube_pts(s1, 0.2),
    }
    subject = lambda f: ("close", ["satellite"]) if f < t.f(split) else ("medium", ["shells"])
    return objects, subject, lambda f: ["shells"] if f < t.f(split) else []


# isik ---------------------------------------------------------------------------------------------------------------


def front_arrival(ev):
    """The front reaches the phone in isik on "ulaşıyor"."""
    return ev["reach"]


def shot_isik(t, w, frames, cam, focus):
    a, b = t.shots["isik"]
    switch = a + 2.0
    arrive = front_arrival(t.ev)
    target = world_xy(dot_at(a, t.ev)) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], True)
    move_constellation(w, (frames[0], t.f(switch)))
    hide_all([*w.spheres, w.you_obj], frames[0])
    s1 = w.S[0]
    born = a + 0.1
    speed = w.r[0] / (switch - born)
    shell(w, "front", s1, born, speed, switch, frames)
    down = (w.you - s1).normalized()
    every((frames[0], t.f(switch)), lambda f, sec: (setattr(w.card_b, "location", s1 + down * speed * max(0.0, sec - born)), w.card_b.keyframe_insert("location", frame=f)))
    c.key_socket(w.card_b_mat, "fade", t.f(born), 0.0)
    c.key_socket(w.card_b_mat, "fade", t.f(born + 0.3), 1.0)
    out = (s1 - BO).normalized()
    side = out.cross(Vector((0, 0, 1))).normalized()
    k0 = aimed(s1 + out * 0.55 + side * 0.35, w.you, (35, 8.0), sy=1100)
    k1 = aimed(w.you + out * 0.32 + side * 0.08, w.you, (35, 8.0), sy=1000)
    dolly(cam, focus, t, a, switch - 0.04, k0, k1, steps=8, log=True)

    # Set A from the switch: from high above the phone, down with the front.
    follow_dot(w, t, frames)
    set_phase(w, t.f(switch), False)
    dome = uv_sphere("dome", 1.2, w.dome_mat, 64, 32)
    every((t.f(switch), frames[1]), lambda f, sec: (setattr(dome, "location", target + Vector((0, 0, 1.2 + 0.75 * (1 - ramp(sec, switch, arrive))))), dome.keyframe_insert("location", frame=f)))
    show_between(dome, frames, t.f(switch), t.f(arrive + 0.25))
    c.key_socket(w.dome_mat, "fade", t.f(arrive), 1.0)
    c.key_socket(w.dome_mat, "fade", t.f(arrive + 0.25), 0.0)
    every((t.f(switch), frames[1]), lambda f, sec: (setattr(w.card, "location", target + Vector((CARD_ON_PHONE.x * ramp(sec, arrive, arrive + 0.6), 0, 0.75 * (1 - ramp(sec, switch, arrive)) + CARD_ON_PHONE.z))), w.card.keyframe_insert("location", frame=f)))
    c.key_socket(w.screen_mat, "boost", t.f(arrive) - 1, 1.0)
    c.key_socket(w.screen_mat, "boost", t.f(arrive), 3.0)
    c.key_socket(w.screen_mat, "boost", t.f(arrive + 0.5), 1.0)
    swap(space_objs(w) + [w.shells[0]], [o for o in city_objs(w) if o is not w.corner] + [w.card], frames, t.f(switch))
    hidden_at(w.corner, frames[0], True)
    ka = view(0.95, -6, 76, target, (35, 5.6), sy=980)
    kb = view(0.36, -14, 62, target, (35, 4.0), sy=1000)
    cut(cam, focus, t, switch, k1, ka)
    dolly(cam, focus, t, switch, b, ka, kb, steps=8, log=True)
    phases = [(frames[0], ["shell"]), (t.f(switch), ["shell", "city", "phone"])]
    objects = {
        "shell": lambda dg: (c.object_points(dome, dg)[::20] if not dome.hide_render else []) + [p for sh in w.shells if not sh.hide_render for p in c.object_points(sh, dg)[::20]],
        "city": lambda dg: [target + Vector((x, y, -PHONE_LIFT.z)) for x in (-0.3, 0.3) for y in (-0.3, 0.3)],
        "phone": pts(w.body),
    }
    subject = lambda f: ("wide", ["shell"]) if f < t.f(switch) else ("medium", ["city", "phone"]) if f < t.f(arrive) else ("medium", ["phone"])
    return objects, subject, visible_sets(phases)


# kiyas --------------------------------------------------------------------------------------------------------------


def shot_kiyas(t, w, frames, cam, focus):
    a, b = t.shots["kiyas"]
    follow_dot(w, t, frames)
    target = world_xy(dot_at(a, t.ev)) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], False)
    hidden_at(w.corner, frames[0], True)
    # Tur 1: the signal card stays on the phone, where isik set it down.
    hidden_at(w.card, frames[0], False)
    w.card.location = target + CARD_ON_PHONE
    w.card.keyframe_insert("location", frame=frames[0])
    ghost_phone(w, t.f(a + 0.15), t.f(a + 0.6))
    beat(w.card_mat, frames, 2.0, 6.0, atomic_ticks(a, b + 1))
    beat(w.quartz_mat, frames, 1.5, 5.0, ticks(a + 0.3, b + 1, 0.86, jitter=0.07, seed=4))
    # Above the phone, still, two readings: the time in the whisper and the phone's own as it arrives, ≈ 70 ms apart.
    # They hold their digits (a counter running on would read as a stopwatch).
    # A slow push of 4 %: held dead still the frame reads as frozen (qa: 0.3 s at -60 dB); the cards are placed for the
    # first key and keep their place in the scene.
    k = view(0.9, -18, 30, target, (50, 5.6), sy=940)
    dolly(cam, focus, t, a, b, k, view(0.864, -18, 30, target, (50, 5.6), sy=940), steps=4)
    rot, at, px = screen_frame(k, (k.focus - k.loc).length)
    sat_in, phone_in, gap_in = t.ev["clocks"]
    sat_card, sat_mats = time_card("satClock", "UYDU SAATİ", "12:00:00,000", COL["cyan"], rot, at(290, 530), px)
    phone_card, phone_mats = time_card("phoneClock", "TELEFON SAATİ", "12:00:00,070", COL["you"], rot, at(790, 530), px)
    gap_mat = s.line_material("gap", c.linear(COL["white"]), 2.0, base=1.0, visible=1.0)
    gap_ink = s.emission("gapInk", c.linear(COL["white"]), 1.8)
    c.tube("gapL", [at(290, 612), at(290, 655), at(455, 655)], 2.2 * px, gap_mat, sides=6, closed=False)
    c.tube("gapR", [at(625, 655), at(790, 655), at(790, 612)], 2.2 * px, gap_mat, sides=6, closed=False)
    label = c.link(bpy.data.objects.new("gapText", None))
    label.location, label.rotation_mode, label.rotation_quaternion, label.scale = at(540, 655), "QUATERNION", rot, (px,) * 3
    flat_text("gapValue", "≈ 70 ms", 44, gap_ink, c.font(MONO), label, 0)
    for mats, sec in ((sat_mats, sat_in), (phone_mats, phone_in), ([gap_mat, gap_ink], gap_in)):
        for m in mats:
            for at_s, v in ((a, 0.0), (sec, 0.0), (sec + 0.25, 1.0)):
                c.key_socket(m, "fade", t.f(at_s), v)
    objects = {
        "phone": pts(w.body),
        "card": pts(w.card),
        "quartz": pts(w.quartz),
        "satClock": pts(sat_card),
        "phoneClock": pts(phone_card),
    }
    hidden = lambda f: (["satClock"] if f < t.f(sat_in) else []) + (["phoneClock"] if f < t.f(phone_in) else [])
    return objects, lambda f: ("close", ["phone", "card", "satClock", "phoneClock"]), hidden


# simsek -------------------------------------------------------------------------------------------------------------


def bolt_points(top, bottom, seed=9):
    rnd = random.Random(seed)
    out, n = [], 16
    for i in range(n + 1):
        u = i / n
        p = top.lerp(bottom, u)
        if 0 < i < n:
            p += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * 0.03 * math.sin(math.pi * u)
        out.append(p)
    return out


def shot_simsek(t, w, frames, cam, focus):
    ev = t.ev
    a, b = t.shots["simsek"]
    split = ev["cuts"]["simsek"]
    follow_dot(w, t, frames)
    target = world_xy(dot_at(a, ev)) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], False)
    home = world_xy(dot_at(a, ev), 0.0008)
    strike = home + Vector((-0.85, 0.53, 0)) * (ev["strikeMeters"] * S)
    bolt = c.tube("bolt", bolt_points(strike + Vector((0.04, 0.05, 0.75)), strike), 0.0016, w.bolt_mat, sides=6, closed=False)
    fl, th = ev["flash"], ev["thunder"]
    for sec, v in ((fl - 0.04, 0.0), (fl, 1.0), (fl + 0.08, 0.25), (fl + 0.13, 1.0), (fl + 0.35, 0.12), (th + 0.5, 0.08), (th + 0.6, 0.0)):
        c.key_socket(w.bolt_mat, "fade", t.f(sec), v)
    w.flash_obj.location = strike + Vector((0, 0, 0.3))
    for sec, v in ((fl - 0.04, 0.0), (fl, 60.0), (fl + 0.08, 8.0), (fl + 0.13, 45.0), (fl + 0.4, 0.0)):
        c.key(w.flash, "energy", t.f(sec), v)
    # The sound's ring at 343 m/s (scaled with the city): it reaches the dot as the rumble is heard.
    reach = (home - strike).length
    ring = c.tube("sound", circle_points((0, 0, 0), (0, 0, 1), 1.0, 96), 0.004, w.sound_mat, sides=6)
    ring.location = strike

    def ring_key(f, sec):
        r = max(0.001, reach * (sec - fl) / (th - fl))
        ring.scale = (r, r, 0.25)
        ring.keyframe_insert("scale", frame=f)
    every((frames[0], t.f(split)), ring_key)
    for sec, v in ((fl, 0.0), (fl + 0.05, 1.0), (th, 1.0), (th + 0.3, 0.0)):
        c.key_socket(w.sound_mat, "fade", t.f(sec), v)
    beat(w.sdot_mat, frames, 4.0, 5.0, [th], decay=0.3)
    look = home.lerp(strike, 0.45) + Vector((0, 0, 0.08))
    ka = view(0.62, -36, 18, look, (35, 5.6), sy=1000)
    kb = view(0.58, -30, 19, look, (35, 5.6), sy=1000)
    dolly(cam, focus, t, a, split - 0.04, ka, kb, steps=4)

    # The schematic: S1 overhead and S2 further off; both fronts leave together, the nearer one arrives first. Tur 1:
    # each front in its satellite's colour, only its edge lit, and a ring of that colour opens at you as it arrives.
    fr = ev["fronts"]
    speed = w.r[0] / (fr["near"]["arrive"] - fr["start"])
    mid = (w.S[0] + w.S[1] + w.you) / 3
    kc = view(4.6, -4, 8, mid, (35, 8.0), sy=900)
    facing = (kc.loc - w.you).normalized()
    arrivals = []
    for i, key in ((0, "near"), (1, "far")):
        mat = shell_material(f"front{key}", SAT_COLS[i], 2.8, fill=0.0, edge=(0.6, 1.0))
        shell(w, f"front{key}", w.S[i], fr["start"], speed, fr[key]["arrive"] + 0.25, frames, mat)
        arrivals.append(arrival_ring(f"arrive{key}", SAT_COLS[i], w.you, facing, fr[key]["arrive"], frames, t.f))
    beat(w.you_mat, frames, 4.0, 10.0, [fr["near"]["arrive"], fr["far"]["arrive"]], decay=0.22)
    set_phase(w, t.f(split), True)
    keep = (w.earth, w.atmo, w.space_stars, w.you_obj, w.meas[0], w.meas[1], *arrivals)
    swap(city_objs(w) + [bolt, ring], list(keep), frames, t.f(split))
    hide_all([o for o in space_objs(w) if o not in keep] + [w.corner], frames[0])
    kd = view(4.4, 2, 9, mid, (35, 8.0), sy=900)
    cut(cam, focus, t, split, kb, kc)
    dolly(cam, focus, t, split, b, kc, kd, steps=6)
    phases = [(frames[0], ["lightning", "ring", "phone"]), (t.f(split), ["near", "far", "scene"])]
    objects = {
        "lightning": pts(bolt),
        "ring": lambda dg: [ring.matrix_world @ p for p in circle_points((0, 0, 0), (0, 0, 1), 1.0, 24)],
        "phone": pts(w.body),
        "near": lambda dg: cube_pts(w.S[0], 0.1),
        "far": lambda dg: cube_pts(w.S[1], 0.1),
        "scene": lambda dg: cube_pts(w.S[0], 0.1) + cube_pts(w.S[1], 0.1) + [w.you],
    }
    subject = lambda f: ("wide", ["lightning", "phone"]) if f < t.f(split) else ("wide", ["scene"])
    return objects, subject, visible_sets(phases)


# spheres ------------------------------------------------------------------------------------------------------------


def key_sphere(w, i, f, r):
    w.spheres[i].scale = (max(r, 0.001),) * 3
    w.spheres[i].keyframe_insert("scale", frame=f)


def grow_sphere(w, frames, i, span):
    a, b = span
    every(frames, lambda f, sec: key_sphere(w, i, f, w.r[i] * (1 - (1 - ramp(sec, a, b)) ** 2)))


def space_only(w, frames, show=()):
    """The schematic of the measurement: the Earth, "you", only the satellites that measure."""
    hide_all([*w.orbits, *(e for _, _, e in w.sats), w.card_b, *(m for m in w.meas if m not in show)], frames[0])


def shot_kure(t, w, frames, cam, focus):
    a, b = t.shots["kure"]
    set_phase(w, frames[0], True)
    space_only(w, frames, show=(w.meas[0],))
    hide_all(w.spheres[1:], frames[0])
    grow_sphere(w, frames, 0, t.ev["sphere1"])
    mid = BO.lerp(w.S[0], 0.55)
    k0 = view(8.6, -16, 14, mid, (35, 8.0), sy=880)
    k1 = view(8.4, -4, 16, mid, (35, 8.0), sy=880)
    dolly(cam, focus, t, a, b, k0, k1, steps=8)
    objects = {"sphere1": pts(w.spheres[0]), "earth": pts(w.earth), "you": lambda dg: cube_pts(w.you, 0.02)}
    return objects, lambda f: ("wide", ["sphere1", "earth"]), None


def shot_cember(t, w, frames, cam, focus):
    a, b = t.shots["cember"]
    ev = t.ev
    set_phase(w, frames[0], True)
    space_only(w, frames, show=(w.meas[0], w.meas[1], w.meas[2]))
    hidden_at(w.meas[2], frames[0], True)
    hidden_at(w.meas[2], t.f(ev["sphere3"][0] - 0.3), False)
    hide_all([w.spheres[3]], frames[0])
    key_sphere(w, 0, frames[0], w.r[0])
    grow_sphere(w, frames, 1, ev["sphere2"])
    grow_sphere(w, frames, 2, ev["sphere3"])
    centre, n, radius = two_circle(w, 0, 1)
    circle = c.tube("circle", circle_points(centre, n, radius, 192), 0.013, w.circle_mat, sides=8)
    c.key_socket(w.circle_mat, "grow", t.f(ev["sphere2"][1]), 0.0)
    c.key_socket(w.circle_mat, "grow", t.f(ev["sphere2"][1] + 0.5), 1.0)
    show_between(circle, frames, t.f(ev["sphere2"][1]), frames[1])
    # Tur 1: points large enough to read; the one out in space fades soon after (only the one on the Earth can be you).
    twin = mirror_point(w)
    points = []
    for i, (at, mat) in enumerate(((w.you, w.points_mat), (twin, w.twin_mat))):
        p = uv_sphere(f"point{i}", 0.055, mat, 32, 16)
        p.location = at
        points.append(p)
        for sec, v in ((ev["sphere3"][1] - 0.04, 0.0), (ev["sphere3"][1], 1.0)):
            c.key_socket(mat, "fade", t.f(sec), v)
        beat(mat, frames, 6.0, 14.0, [ev["sphere3"][1]], decay=0.3)
    for sec, v in ((ev["twinOut"][0], 1.0), (ev["twinOut"][1], 0.0)):
        c.key_socket(w.twin_mat, "fade", t.f(sec), v)
    gone = t.f(ev["twinOut"][1]) + 1
    for i in (0, 1):
        c.key_socket(w.sphere_mats[i], "fade", t.f(ev["sphere3"][0]), 1.0)
        c.key_socket(w.sphere_mats[i], "fade", t.f(ev["sphere3"][1]), 0.45)
    look = n if n.dot(Vector((0, -1, 0))) > 0 else -n
    side = look.cross(Vector((0, 0, 1))).normalized()
    eye = centre + (look * math.cos(math.radians(28)) + side * math.sin(math.radians(28))).normalized() * 7.6
    k0 = aimed(eye, centre.lerp(w.you, 0.3), (35, 8.0), sy=900)
    k1 = aimed(eye + side * 0.4, centre.lerp(w.you, 0.3), (35, 8.0), sy=900)
    dolly(cam, focus, t, a, b, k0, k1, steps=6)
    objects = {
        "sphere1": pts(w.spheres[0]),
        "sphere2": pts(w.spheres[1]),
        "sphere3": pts(w.spheres[2]),
        "circle": lambda dg: c.Lines([circle_points(centre, n, radius, 96)]),
        "points": lambda dg: cube_pts(w.you, 0.055) + cube_pts(twin, 0.055),
        "point0": pts(points[0]),
        "point1": pts(points[1]),
    }
    subject = lambda f: ("wide", ["sphere1", "sphere2"]) if f < t.f(ev["sphere2"][1]) else ("wide", ["circle", "points"])
    born = t.f(ev["sphere3"][1])
    hidden = lambda f: (["circle"] if f < t.f(ev["sphere2"][1]) else []) + (["points", "point0", "point1"] if f < born else ["point1"] if f >= gone else [])
    return objects, subject, hidden


# kayma --------------------------------------------------------------------------------------------------------------


def map_view(push=0.0):
    """kayma and bulusma over the map (tur 1): from the south at 45°, so the phone, held above the true corner, leaves
    the corner's ring in view below it, with the 300 m the dot slides toward the camera."""
    mid = world_xy((CORNER[0] + SLIDE * 0.065, CORNER[1] + SLIDE * (0.5 - 0.3 * push)))
    # 0.53 m back: nearer, the phone reached the labels' row and the label over it lost contrast (2.7:1).
    return aimed(mid + Vector((0.0, -0.53, 0.53)) * (1 - 0.25 * push), mid, (35, 8.0), sy=960)


def shot_kayma(t, w, frames, cam, focus):
    ev = t.ev
    a, b = t.shots["kayma"]
    split = ev["cuts"]["kayma"]
    slide_dot(w, t, frames)
    target = world_xy(CORNER) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], False)
    dock_card(w, frames[0])
    show_between(w.card, frames, frames[0], t.f(split) - 1)
    ghost_phone(w, frames[0], frames[0] + 1)
    beat(w.card_mat, frames, 2.0, 6.0, atomic_ticks(a, b + 1))
    # The phone's quartz: ticks that wander (it is not an atomic clock), and a slight shiver.
    beat(w.quartz_mat, frames, 1.5, 5.0, ticks(a + 0.2, b + 1, 0.78, jitter=0.16, seed=8))
    every((frames[0], t.f(split)), lambda f, sec: (setattr(w.quartz, "rotation_euler", (0, 0, 0.18 * math.sin(sec * 41) * math.sin(sec * 7))), w.quartz.keyframe_insert("rotation_euler", frame=f)))
    for sec, v in ((split, 0.0), (split + 0.4, 0.8)):
        c.key_socket(w.corner_mat, "fade", t.f(sec), v)
    # Tur 1: neither camera follows the dot, so only the dot is seen to move (the phone, the street and the true corner
    # stay); each only creeps in by a few percent (held dead still, qa reads a freeze). The phone smaller than in tur 0:
    # its lit screen filled the row of the labels (qa: 2.8:1 behind them).
    k0 = view(0.7, -16, 26, target + Vector((-0.015, 0, 0)), (50, 5.6), sy=960)
    k1 = view(0.67, -16, 26, target + Vector((-0.015, 0, 0)), (50, 5.6), sy=960)
    dolly(cam, focus, t, a, split - 0.04, k0, k1, steps=4)
    top0, top1 = map_view(), map_view(0.15)
    cut(cam, focus, t, split, k1, top0)
    dolly(cam, focus, t, split, b, top0, top1, steps=4)
    objects = {
        "phone": pts(w.body),
        "quartz": pts(w.quartz),
        "atomic": pts(w.card),
        "map": ground_rect((CORNER[0], CORNER[1] + SLIDE / 2), 0.17, 0.2),
        "dot": pts(w.dot),
        "corner": pts(w.corner),
    }
    subject = lambda f: ("close", ["phone", "atomic"]) if f < t.f(split) else ("wide", ["map"])
    return objects, subject, lambda f: ["atomic"] if f >= t.f(split) else ["map", "corner"]


# dorduncu / bulusma -------------------------------------------------------------------------------------------------


def bias_at(w, sec, ev):
    """The phone's clock error as one distance added to every sphere (as a clock error does); all of it goes on
    "düzeltiyor"."""
    bias = CLOCK_SHRINK / (1 - CLOCK_SHRINK) * sum(w.r) / len(w.r)
    return bias * (1 - smooth(ramp(sec, *ev["shrink"])))


def radius_at(w, i, sec, ev):
    r = w.r[i] + bias_at(w, sec, ev)
    if i == 3 and sec < ev["sphere4"][1]:
        r *= 1 - (1 - ramp(sec, *ev["sphere4"])) ** 2
    return r


def four_spheres(t, w, frames):
    every(frames, lambda f, sec: [key_sphere(w, i, f, radius_at(w, i, sec, t.ev)) for i in range(4)])


def four_view(w):
    return ((w.S[0] + w.S[1] + w.S[2] + w.S[3]) / 4).lerp(w.you, 0.35)


# The direction dorduncu ends and bulusma starts looking from (view az -4°, el 13°).
FOUR_AZ_EL = (-4, 13)


def edge_rings(t, w, frames):
    """Tur 1: where each sphere cuts the plane through you that faces the camera, drawn in its colour: the edges the
    viewer reads. While the phone's clock is off they pass round you and miss each other; corrected, all meet on you."""
    n = s.orbit(1.0, *FOUR_AZ_EL, Vector((0, 0, 0))).normalized()
    rings = []
    for i, centre in enumerate(w.S):
        h = (centre - w.you).dot(n)
        true = math.sqrt(max(w.r[i] ** 2 - h * h, 1e-6))
        mat = s.emission(f"edge{i + 1}", c.linear(SAT_COLS[i]), 4.0)
        ring = c.tube(f"edge{i + 1}", circle_points((0, 0, 0), n, 1.0, 256), 0.01 / true, mat, sides=6)
        ring.location = centre - n * h
        rings.append((ring, mat, h))

    def key(f, sec):
        for i, (ring, _, h) in enumerate(rings):
            rho = math.sqrt(max(radius_at(w, i, sec, t.ev) ** 2 - h * h, 0.0))
            ring.scale = (max(rho, 0.001),) * 3
            ring.keyframe_insert("scale", frame=f)
    every(frames, key)
    return [(ring, mat) for ring, mat, _ in rings]


FIX_CARD_AT = (790, 520)
# Nearer than the spheres, inside the sharp range of f/8 at 35 mm focused ≈ 8.6 m away.
FIX_CARD_DEPTH = 3.5


def fix_card(t, cam, lens):
    """Tur 2: kiyas's phone clock card, carried by the camera at one place on screen through dorduncu and bulusma:
    "+1 µs" (a millionth of a second off, as said in kayma), turning to "0" as the spheres shrink on "düzeltiyor".
    Returns its panel, the second it appears and the second it has gone."""
    ev = t.ev
    px = FIX_CARD_DEPTH * (s.SENSOR / 2) / lens / 960
    centre = Vector(((FIX_CARD_AT[0] - 540) * px, (960 - FIX_CARD_AT[1]) * px, -FIX_CARD_DEPTH))
    panel, mats = time_card("phoneClock", "SAAT HATASI", "+1 µs", COL["you"], Quaternion(), centre, px)
    panel.parent.parent = cam
    zero = s.emission("phoneClockZero", c.linear(COL["white"]), 1.6)
    flat_text("phoneClockZero", "0", 60, zero, c.font(MONO), panel.parent, -24)
    shown = ev["sphere4"][1]
    a, b = ev["shrink"]
    mid = (a + b) / 2
    gone = (ev["meet"][0] + 0.4, ev["meet"][0] + 0.7)
    fades = [(m, [(shown, 0.0), (shown + 0.25, 1.0), (gone[0], 1.0), (gone[1], 0.0)]) for m in mats[:3]]
    fades.append((mats[3], [(shown, 0.0), (shown + 0.25, 1.0), (a, 1.0), (mid, 0.0)]))
    fades.append((zero, [(mid - 0.05, 0.0), (mid + 0.2, 1.0), (gone[0], 1.0), (gone[1], 0.0)]))
    for m, keys in fades:
        for sec, v in keys:
            c.key_socket(m, "fade", t.f(sec), v)
    return panel, shown, gone[1]


def shot_dorduncu(t, w, frames, cam, focus):
    ev = t.ev
    a, b = t.shots["dorduncu"]
    set_phase(w, frames[0], True)
    space_only(w, frames, show=tuple(w.meas))
    four_spheres(t, w, frames)
    edge_rings(t, w, frames)
    # Tur 1: no "you" until the spheres meet on it; then it is born there.
    meet = ev["shrink"][1]
    hidden_at(w.you_obj, frames[0], True)
    hidden_at(w.you_obj, t.f(meet), False)
    beat(w.you_mat, frames, 4.0, 18.0, [meet], decay=0.35)
    centre = four_view(w)
    k0 = view(9.0, -10, 12, centre, (35, 8.0), sy=880)
    k1 = view(8.6, *FOUR_AZ_EL, centre, (35, 8.0), sy=880)
    # Tur 2: the camera has arrived before "düzeltiyor" and holds: only the spheres move while they shrink.
    dolly(cam, focus, t, a, ev["shrink"][0], k0, k1, steps=6)
    card, shown, _ = fix_card(t, cam, k1.lens[0])
    objects = {
        "spheres": lambda dg: [p for sph in w.spheres for p in c.object_points(sph, dg)[::8]],
        "sphere4": pts(w.spheres[3]),
        "phoneClock": pts(card),
    }
    return objects, lambda f: ("wide", ["spheres"]), lambda f: ["phoneClock"] if f < t.f(shown) else []


def shot_bulusma(t, w, frames, cam, focus):
    ev = t.ev
    a, b = t.shots["bulusma"]
    meet = ev["meet"][1]
    dive = (meet + 0.3, meet + 1.15)
    switch = dive[1]
    target = world_xy(CORNER) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], True)
    space_only(w, frames, show=tuple(w.meas))
    four_spheres(t, w, frames)
    rings = edge_rings(t, w, frames)
    # Tur 1: a smooth point (no facets in the dive) that keeps about the same size on screen as the camera closes in,
    # and one ring opening round it on "buluşuyor".
    point = uv_sphere("point", 1.0, w.you_mat, 64, 32)
    point.location = w.you
    hidden_at(w.you_obj, frames[0], True)
    beat(w.you_mat, frames, 3.0, 18.0, [meet], decay=0.35)
    for m in [*w.sphere_mats, *(mat for _, mat in rings)]:
        c.key_socket(m, "fade", t.f(meet + 0.1), 1.0)
        c.key_socket(m, "fade", t.f(dive[1]), 0.0)
    centre = four_view(w)
    k0 = view(8.6, *FOUR_AZ_EL, centre, (35, 8.0), sy=880)
    k1 = view(8.2, 2, 14, centre, (35, 8.0), sy=880)
    dolly(cam, focus, t, a, dive[0], k0, k1, steps=6)
    kd = aimed(w.you + YOU_DIR * 0.12 + Vector((0, -0.02, 0)), w.you, (35, 8.0), sy=960)
    dolly(cam, focus, t, dive[0], switch - 0.04, k1, kd, steps=6, log=True)
    flash = arrival_ring("meetRing", COL["you"], w.you, (k1.loc - w.you).normalized(), meet, frames, t.f, grow=(0.03, 0.3), life=0.7)
    scene = bpy.context.scene
    for f in range(frames[0], t.f(switch) + 1):
        scene.frame_set(f)
        # At most ≈ 28 px in radius: 0.015 × the camera's distance at 35 mm (vertical fit, 1920 px).
        point.scale = (min(0.028, 0.015 * (cam.matrix_world.translation - w.you).length),) * 3
        point.keyframe_insert("scale", frame=f)

    # Set A: from above, the dot glides off its 300 m back onto the true corner (land); the phone stays there (tur 1).
    slide_dot(w, t, frames)
    set_phase(w, t.f(switch), False)
    for sec, v in ((switch, 0.8), (ev["land"] - 0.02, 0.8), (ev["land"], 1.0)):
        c.key_socket(w.corner_mat, "fade", t.f(sec), v)
    beat(w.corner_mat, frames, 1.2, 8.0, [ev["land"]], decay=0.35)
    swap([*space_objs(w), point, flash, *(ring for ring, _ in rings)], city_objs(w), frames, t.f(switch))
    ka, kb = map_view(), map_view(1.0)
    cut(cam, focus, t, switch, kd, ka)
    dolly(cam, focus, t, switch, b, ka, kb, steps=6, log=True)
    card, _, gone = fix_card(t, cam, k0.lens[0])
    phases = [(frames[0], ["spheres", "point", "phoneClock"]), (t.f(gone), ["spheres", "point"]), (t.f(switch), ["map", "dot"])]
    objects = {
        "spheres": lambda dg: [p for sph in w.spheres for p in c.object_points(sph, dg)[::8]],
        "point": pts(point),
        "phoneClock": pts(card),
        "map": ground_rect((CORNER[0], CORNER[1] + SLIDE / 2), 0.17, 0.2),
        "dot": pts(w.dot),
    }
    subject = lambda f: ("wide", ["spheres"]) if f < t.f(dive[0]) else ("close", ["point"]) if f < t.f(switch) else ("wide", ["map"])
    return objects, subject, visible_sets(phases)


# final --------------------------------------------------------------------------------------------------------------


def shot_final(t, w, frames, cam, focus):
    a, b = t.shots["final"]
    split = t.ev["cuts"]["final"]
    every(frames, lambda f, sec: place_phone(w, f, CORNER))
    dot_ring(w, frames)
    target = world_xy(CORNER) + PHONE_LIFT
    phone_key_lights(w, target)
    set_phase(w, frames[0], False)
    hidden_at(w.corner, frames[0], True)
    dock_card(w, frames[0])
    ghost_phone(w, frames[0], frames[0] + 1)
    same = atomic_ticks(a, b + 1)
    beat(w.card_mat, frames, 2.0, 6.0, same)
    beat(w.quartz_mat, frames, 1.5, 5.0, same)
    k0 = view(0.36, -20, 22, target + Vector((-0.015, 0, 0)), (85, 4.0), sy=880)
    k1 = view(0.40, -10, 24, target + Vector((-0.015, 0, 0)), (85, 4.0), sy=880)
    dolly(cam, focus, t, a, split - 0.04, k0, k1, steps=4)

    # Every satellite's clock at once, round the Earth: one giant clock. Tur 1: each clock a light of its own that
    # flares on the same tick as all the others (the discovery has to be seen, not only said).
    set_phase(w, t.f(split), True)
    move_constellation(w, frames)
    sat_ghost(w, t.f(split), t.f(split) + 1, alpha=0.3)
    beat(w.sat_mats.cell, frames, 2.5, 9.0, same)
    pulse = s.emission("clockPulse", c.linear(COL["cyan"]), 1.0)
    beat(pulse, frames, 0.8, 22.0, same, decay=0.22)
    glows = []
    for p, k, e in w.sats:
        g = uv_sphere(f"clock{p}{k}", 0.07, pulse, 24, 12)
        g.parent = e
        glows.append(g)
    keep = (w.earth, w.atmo, w.space_stars, *w.orbits, *(e for _, _, e in w.sats), *glows)
    swap(city_objs(w) + [w.card], list(keep), frames, t.f(split))
    hide_all([o for o in space_objs(w) if o not in keep], frames[0])
    kc = view(9.6, -6, 20, BO, (35, 8.0), sy=900)
    kd = view(9.0, 8, 24, BO, (35, 8.0), sy=900)
    cut(cam, focus, t, split, k1, kc)
    dolly(cam, focus, t, split, b, kc, kd, steps=8)
    phases = [(frames[0], ["phone", "card"]), (t.f(split), ["clocks", "earth", "constellation"])]
    objects = {
        "phone": pts(w.body),
        "card": pts(w.card),
        "clocks": sat_points(w),
        "earth": pts(w.earth),
        "constellation": sat_points(w),
    }
    subject = lambda f: ("close", ["phone", "card"]) if f < t.f(split) else ("wide", ["earth", "constellation"])
    return objects, subject, visible_sets(phases)


SHOTS = {
    "kanca": shot_kanca,
    "uydu": shot_uydu,
    "saat": shot_saat,
    "isik": shot_isik,
    "kiyas": shot_kiyas,
    "simsek": shot_simsek,
    "kure": shot_kure,
    "cember": shot_cember,
    "kayma": shot_kayma,
    "dorduncu": shot_dorduncu,
    "bulusma": shot_bulusma,
    "final": shot_final,
}


def key_seconds(t, shot):
    """Frames a fix round renders (--keys): the shot's start, its cut, its events, its end."""
    ev, (a, b) = t.ev, t.shots[shot]
    extra = {
        "kanca": [ev["ping"], 1.2],
        "isik": [a + 1.0, a + 2.0, front_arrival(ev)],
        "saat": [ev["cuts"]["saat"] + 1.0],
        "kiyas": [ev["clocks"][1] + 0.4, ev["clocks"][2] + 0.4],
        "simsek": [ev["flash"], ev["thunder"], ev["fronts"]["near"]["arrive"] + 0.1, ev["fronts"]["far"]["arrive"] + 0.1],
        "kure": [ev["sphere1"][1]],
        "cember": [ev["sphere2"][1] + 0.6, ev["sphere3"][1] + 0.3, ev["twinOut"][1] + 0.1],
        "kayma": [ev["slide"][0], ev["slide"][1] + 0.3],
        "dorduncu": [a + 0.13, ev["sphere4"][1] + 0.3, ev["shrink"][0] + 0.4, ev["shrink"][1] + 0.1],
        "bulusma": [ev["meet"][0] + 0.2, ev["meet"][1] + 0.2, ev["meet"][1] + 0.7, ev["land"]],
        "final": [ev["cuts"]["final"] + 1.2],
    }.get(shot, [])
    cuts = [ev["cuts"][shot]] if shot in ev["cuts"] else []
    return sorted({round(x, 2) for x in [a + 0.2, *cuts, *extra, b - 0.2] if a <= x < b})


def shoot(shot):
    """Build the shot's sets and render it: its frames, its camera, its boxes for qa and the label leaders."""
    cfg = c.read_config()
    t = timeline(cfg)
    if shot not in t.frames:
        raise SystemExit(f"{shot}: not a shot of events.json ({', '.join(t.frames)})")
    span = t.frames[shot]
    # Animation is keyed over the whole shot even when --frames renders a part: "hidden before the swap" keys sit at
    # the shot's first frame, and keyed at the first rendered frame they would hide a set that should be showing.
    frames = tuple(cfg["frames"]) if cfg["frames"] else span
    scene = c.reset_scene()
    c.setup_render(scene, cfg, samples=32)
    scene.frame_start, scene.frame_end = frames
    s.glow(scene)
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    scene.world = world
    w = SimpleNamespace(bg=world.node_tree.nodes["Background"], phone_lights=[])
    if shot not in SET_B:
        build_city(scene, cfg, w)
    if shot not in SET_A:
        build_space(scene, cfg, w)
    cam, focus = s.camera(scene, "cam")
    cam.data.clip_start = 0.002
    cam.data.clip_end = 150.0
    objects, subject, hidden = SHOTS[shot](t, w, span, cam, focus)
    hard_cuts([cam, cam.data, focus])
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "START"
    scene.camera = cam
    c.write_boxes(scene, cam, frames, objects, subject, cfg["out"], hidden=hidden)
    s.post(cfg)
    c.render(scene, cfg, shot, keys=[t.f(k) for k in key_seconds(t, shot)])


# ---------------------------------------------------------------------------------------------------------- previews


def objects_preview():
    """Tur 0's object check: the Earth, a satellite, the phone and the city, each alone, no text, for a viewer who is
    asked only "what is this?" (out/gps-3d/blender/nesne/*.png)."""
    cfg = c.read_config()
    out = cfg["out"]
    os.makedirs(out, exist_ok=True)

    def still(scene, cam, name):
        scene.camera = cam
        scene.frame_set(1)
        scene.render.filepath = os.path.join(out, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    def flat(scene, colour):
        wd = bpy.data.worlds.new(colour)
        wd.use_nodes = True
        wd.node_tree.nodes["Background"].inputs["Color"].default_value = c.linear(colour)
        scene.world = wd

    scene = c.reset_scene()
    c.setup_render(scene, {**cfg, "preview": True}, samples=32)
    s.glow(scene)
    w = SimpleNamespace(phone_lights=[])
    build_space(scene, cfg, w)
    flat(scene, COL["space"])
    for o in (*w.orbits, *(e for _, _, e in w.sats), *w.meas, *w.spheres, w.card_b, w.you_obj):
        o.hide_render = True
    cam, focus = s.camera(scene, "cam")
    cam.data.clip_end = 150.0
    key_cam(cam, focus, 1, view(3.6, -10, 18, BO, (50, 8.0)))
    still(scene, cam, "dunya")
    w.meas[0].hide_render = False
    w.earth.hide_render = w.atmo.hide_render = w.space_stars.hide_render = True
    s1 = w.S[0]
    key_cam(cam, focus, 1, aimed(s1 + (s1 - BO).normalized() * 0.15 + Vector((0.35, -0.5, 0.08)), s1, (50, 5.6)))
    flat(scene, "#3A3F46")
    still(scene, cam, "uydu")

    scene = c.reset_scene()
    c.setup_render(scene, {**cfg, "preview": True}, samples=32)
    s.glow(scene)
    w = SimpleNamespace(phone_lights=[])
    build_city(scene, cfg, w)
    place_phone(w, 1, CORNER)
    target = world_xy(CORNER) + PHONE_LIFT
    phone_key_lights(w, target)
    cam, focus = s.camera(scene, "cam")
    cam.data.clip_start = 0.002
    for o in (w.ground, w.blocks, w.sky_stars, w.dot, w.ring, w.corner, w.card):
        o.hide_render = True
    flat(scene, "#3A3F46")
    key_cam(cam, focus, 1, view(0.3, -14, 34, target, (50, 5.6)))
    still(scene, cam, "telefon")
    for o in (w.ground, w.blocks, w.sky_stars):
        o.hide_render = False
    for o in (w.body, w.screen, w.sdot, w.quartz):
        o.hide_render = True
    flat(scene, COL["sky"])
    key_cam(cam, focus, 1, view(1.1, -20, 30, world_xy(CORNER), (35, 8.0)))
    still(scene, cam, "sehir")
