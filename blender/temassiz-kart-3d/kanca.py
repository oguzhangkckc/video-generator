"""Temassız kart, kanca (0–6.5 s): a warm café counter, a card taps a payment terminal (green light), then the camera
dives into the reader and lands top-down on its copper coil, matching the flow scene `pos` of the same video at 6.0 s.

The card antenna, chip and coil radii come from the flow scene's own geometry (videos/temassiz-kart/spec.json), so the
last frame and the 2D scene share one shape; the camera of frame 180 is solved so the coil lands where qa measured
`pos` rc3 (out/temassiz-kart-3d/qa-samples.json, 2026-12-12).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
import common as c  # noqa: E402

cfg = c.read_config()
COL = cfg["colors"]
FPS = 30
FRAMES = (0, 194)
CONTACT = 102
DIVE = (135, 180)
HANDOFF = 180

# Screen geometry of `pos` rc3 (outer coil ring, r = 128 units) measured by qa probe: centre px and radius px.
TARGET = {180: {"c": (550.0, 765.4), "r": 313.45}, 194: {"c": (549.5, 764.4), "r": 315.3}}

U = 0.054 / 380  # metres per flow unit: the flow card is 380 units wide, a payment card 54 mm.
Z_TOP = 0.030
Y_TAP = 0.055
Z_COIL = Z_TOP - 0.002
CARD_T = 0.00076
Z_CARD_REST = Z_TOP + 0.0015 + CARD_T / 2
SENSOR = 36.0

scene = c.reset_scene()
c.setup_render(scene, cfg, samples=64)
scene.frame_start, scene.frame_end = cfg["frames"] or FRAMES

spec = json.load(open(os.path.join(cfg["root"], "videos/temassiz-kart/spec.json"), encoding="utf8"))
pos = next(layer for layer in spec["layers"] if layer.get("id") == "pos")
regions = {r["id"]: r["points"] for r in pos["regions"]}
paths = {p["id"]: p["points"] for p in pos["paths"]}
ring_r = {k: max(abs(x) for x, _ in paths[k]) * U for k in ("rc1", "rc2", "rc3")}


def flow_local(points, z=0.0):
    """Flow (x right, y down, origin = card centre) → card-local metres (x right, y toward the device's top)."""
    return [(x * U, -y * U, z) for x, y in points]


def asset(*parts):
    return os.path.join(cfg["assets"], *parts)


def socket(node, name, kind, outputs=False):
    """ShaderNodeMix repeats socket names per data type; pick the one of `kind` (RGBA, VALUE…)."""
    return next(s for s in (node.outputs if outputs else node.inputs) if s.name == name and s.type == kind)


def fade_emission(name, color, strength, visible=1.0):
    """Emission that can fade out through a Mix with Transparent (node "fade": 1 shown, 0 gone)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    em = nodes.new("ShaderNodeEmission")
    em.name = "emit"
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    tr = nodes.new("ShaderNodeBsdfTransparent")
    mix = nodes.new("ShaderNodeMixShader")
    mix.name = "fade"
    mix.inputs[0].default_value = visible
    links.new(tr.outputs[0], mix.inputs[1])
    links.new(em.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])
    return mat


def fade(mat, frames_values):
    for f, v in frames_values:
        c.key_socket(mat, "fade", f, v)


def extrude(name, outline, z0, thickness, mat):
    """A flat slab from a closed 2D outline (x, y), bottom at z0."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bottom = [bm.verts.new((p[0], p[1], z0)) for p in outline]
    face = bm.faces.new(bottom)
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    top = [v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, thickness))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


def import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


world = bpy.data.worlds.new("world")
world.use_nodes = True
scene.world = world
wn, wl = world.node_tree.nodes, world.node_tree.links
wn.clear()
coord = wn.new("ShaderNodeTexCoord")
mapping = wn.new("ShaderNodeMapping")
mapping.inputs["Rotation"].default_value = (0, 0, math.radians(cfg.get("hdriRotation", 80)))
env = wn.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(asset("warm_bar", "warm_bar_2k.exr"))
mix = wn.new("ShaderNodeMix")
mix.data_type = "RGBA"
socket(mix, "B", "RGBA").default_value = c.shown(COL["bgBottom"])
bg = wn.new("ShaderNodeBackground")
out = wn.new("ShaderNodeOutputWorld")
wl.new(coord.outputs["Generated"], mapping.inputs["Vector"])
wl.new(mapping.outputs["Vector"], env.inputs["Vector"])
wl.new(env.outputs["Color"], socket(mix, "A", "RGBA"))
wl.new(socket(mix, "Result", "RGBA", outputs=True), bg.inputs["Color"])
wl.new(bg.outputs["Background"], out.inputs["Surface"])
factor = socket(mix, "Factor", "VALUE")
for f, fac, strength in ((0, 0.0, 0.18), (DIVE[0] + 5, 0.0, 0.18), (DIVE[0] + 32, 1.0, 1.0)):
    factor.default_value = fac
    factor.keyframe_insert("default_value", frame=f)
    bg.inputs["Strength"].default_value = strength
    bg.inputs["Strength"].keyframe_insert("default_value", frame=f)

wood = bpy.data.materials.new("counter")
wood.use_nodes = True
n, l = wood.node_tree.nodes, wood.node_tree.links
bsdf = n.get("Principled BSDF")
uv = n.new("ShaderNodeTexCoord")
tile = n.new("ShaderNodeMapping")
tile.inputs["Scale"].default_value = (3.0, 2.0, 1.0)
l.new(uv.outputs["UV"], tile.inputs["Vector"])
for file, sock, colorspace in (("diff_2k.jpg", "Base Color", "sRGB"), ("rough_2k.jpg", "Roughness", "Non-Color"), ("nor_gl_2k.jpg", None, "Non-Color")):
    tex = n.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(asset("lacquered_cherry_wood", file))
    tex.image.colorspace_settings.name = colorspace
    l.new(tile.outputs["Vector"], tex.inputs["Vector"])
    if sock:
        l.new(tex.outputs["Color"], bsdf.inputs[sock])
    else:
        nm = n.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 0.6
        l.new(tex.outputs["Color"], nm.inputs["Color"])
        l.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
if "Coat Weight" in bsdf.inputs:
    bsdf.inputs["Coat Weight"].default_value = 0.35
counter = c.plane("counter", 2.4, 1.6, wood)
counter.location = (0, 0.45, 0)

plate = import_gltf(asset("carved_wooden_plate", "carved_wooden_plate_1k.gltf"))
for o in plate:
    if o.parent is None:
        o.location = (-0.25, 0.50, 0.0)
bpy.context.view_layer.update()
plate_top = max((o.matrix_world @ Vector(b)).z for o in plate if o.type == "MESH" for b in o.bound_box)
for o in import_gltf(asset("croissant", "croissant_1k.gltf")):
    if o.parent is None:
        o.location = (-0.25, 0.50, plate_top - 0.004)
        o.rotation_euler = (0, 0, math.radians(35))

shell_mats = []


def shell(name, color, rough=0.45, coat=0.0, metal=0.0):
    mat = c.material(name, c.linear(color), rough=rough, coat=coat, metal=metal, alpha=1.0)
    shell_mats.append(mat)
    return mat


body = c.rounded_box("terminal", (0.090, 0.224, Z_TOP), 0.006, mat=shell("shell", "#1B1E24", rough=0.38, coat=0.4))
body.location = (0, 0.007, 0)
c.curve("tapRing", [(0.020 * math.cos(a), Y_TAP + 0.020 * math.sin(a), Z_TOP + 0.0002) for a in (i * 2 * math.pi / 96 for i in range(97))], 0.0004, shell("tapRing", "#3A3F4A", rough=0.3))

IDLE, GREEN = c.linear("#16294F"), c.linear("#2BE07A")
screen_mat = fade_emission("screen", IDLE, 1.2)
screen = c.plane("screen", 0.070, 0.040, screen_mat)
screen.location = (0, -0.030, Z_TOP + 0.0003)
check_mat = fade_emission("check", c.linear("#FFFFFF"), 6.0, visible=0.0)
c.curve("check", [(-0.012, -0.030, Z_TOP + 0.0008), (-0.003, -0.039, Z_TOP + 0.0008), (0.014, -0.020, Z_TOP + 0.0008)], 0.0016, check_mat)
for f, color, strength in ((0, IDLE, 1.2), (CONTACT + 3, IDLE, 1.2), (CONTACT + 7, GREEN, 3.0)):
    c.key_socket(screen_mat, "emit", f, color, "Color")
    c.key_socket(screen_mat, "emit", f, strength, "Strength")
fade(check_mat, ((CONTACT + 5, 0.0), (CONTACT + 8, 1.0)))

key_mat = shell("keys", "#3C424E", rough=0.45)
for row in range(4):
    for col in range(3):
        k = c.rounded_box(f"key{row}{col}", (0.019, 0.0095, 0.003), 0.0016, segments=4, mat=key_mat)
        k.location = (-0.025 + col * 0.025, -0.063 - row * 0.0125, Z_TOP - 0.0006)

leds = []
OFF = c.linear("#2A2F38")
for i in range(4):
    mat = fade_emission(f"led{i}", OFF, 0.3)
    led = c.rounded_box(f"led{i}", (0.006, 0.0022, 0.0012), 0.0008, segments=3, mat=mat)
    led.location = (-0.0165 + i * 0.011, 0.1085, Z_TOP - 0.0002)
    on = CONTACT + 3 * i
    for f, color, strength in ((0, OFF, 0.3), (on, OFF, 0.3), (on + 2, GREEN, 9.0)):
        c.key_socket(mat, "emit", f, color, "Color")
        c.key_socket(mat, "emit", f, strength, "Strength")
    leds.append(mat)

# The reader's inside wears the flow scene's own ground and card-footprint tones, so the handoff matches.
floor_mat = fade_emission("floor", c.shown(COL["surface"]), 1.0)
c.plane("floor", 0.086, 0.218, floor_mat).location = (0, 0.007, Z_COIL - 0.0012)
skin_mat = fade_emission("cardSkin", c.shown(COL["skin"]), 1.0)
extrude("cardSkin", [(p[0], Y_TAP + p[1]) for p in flow_local(regions["card"])], Z_COIL - 0.0010, 0.0001, skin_mat)

copper = c.material("copper", c.linear("#C27A4A"), rough=0.28, metal=1.0, emission=c.linear(COL["secondary"]), strength=0.0)
turns, steps = 3, 288
r_in, r_out = ring_r["rc1"], ring_r["rc3"]
spiral = []
for i in range(steps + 1):
    a = math.pi + 2 * math.pi * turns * i / steps
    r = r_in + (r_out - r_in) * i / steps
    spiral.append((r * math.sin(a), Y_TAP + r * math.cos(a), Z_COIL))
spiral.append((0.003, Y_TAP - r_out - 0.006, Z_COIL))
c.curve("coil", spiral, 0.00032, copper, resolution=3)
coil_bsdf = copper.node_tree.nodes.get("Principled BSDF")
# The handoff settles on the flow scene's own tones (rings ≈ #3C87A0, antenna ≈ #73624F measured at 6.67 s) so the
# cross-fade swaps style without a flash.
for f, s in ((0, 0.0), (DIVE[0] + 15, 0.0), (DIVE[0] + 33, 1.6), (HANDOFF, 0.4), (FRAMES[1], 0.4)):
    coil_bsdf.inputs["Emission Strength"].default_value = s
    coil_bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

# Field lines of a current loop: up through the coil, over the wire, down outside it (the half above the reader).
# Seen from straight above they collapse into radial spokes the flow scene does not have: they show while the camera
# is oblique and are gone (transparent, not black) before the top-down handoff.
field_mat = fade_emission("field", c.linear(COL["secondary"]), 7.0, visible=0.0)
fade(field_mat, ((DIVE[0] + 10, 0.0), (DIVE[0] + 18, 1.0), (DIVE[0] + 27, 1.0), (DIVE[0] + 37, 0.0)))
for li, (r_i, r_o, h) in enumerate(((0.012, 0.024, 0.007), (0.009, 0.030, 0.012), (0.006, 0.038, 0.017), (0.003, 0.046, 0.022))):
    for k in range(8):
        phi = 2 * math.pi * (k + 0.5 * (li % 2)) / 8
        pts = []
        for i in range(61):
            t = math.pi * (1 - i / 60)
            rho, z = (r_i + r_o) / 2 + (r_o - r_i) / 2 * math.cos(t), h * math.sin(t)
            pts.append((rho * math.sin(phi), Y_TAP + rho * math.cos(phi), Z_COIL + z))
        line = c.curve(f"field{li}{k}", pts, 0.00022, field_mat, resolution=2)
        start = DIVE[0] + 10 + 2 * li + (k % 3)
        c.key(line.data, "bevel_factor_end", start, 0.0)
        c.key(line.data, "bevel_factor_end", start + 16, 1.0)

# The card is the viewer's colour (STYLE: orange = you).
card_mat = c.material("card", c.linear("#E9A24A"), rough=0.6, coat=0.08, alpha=1.0)
card = extrude("card", flow_local(regions["card"]), -CARD_T / 2, CARD_T, card_mat)
chip_pts = flow_local(regions["chip"])
xs, ys = [p[0] for p in chip_pts], [p[1] for p in chip_pts]
cx, cy, hw, hh = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
chip = extrude("chip", chip_pts, CARD_T / 2 - 0.00005, 0.00012, c.material("chip", c.linear("#D9B35A"), rough=0.62, metal=0.7))
chip.parent = card
seam_mat = c.material("seam", (0.05, 0.04, 0.02, 1), rough=0.6)
zs = CARD_T / 2 + 0.0001
for a, b in (((cx - hw * 0.8, cy), (cx + hw * 0.8, cy)), ((cx - hw * 0.33, cy - hh * 0.8), (cx - hw * 0.33, cy + hh * 0.8)), ((cx + hw * 0.33, cy - hh * 0.8), (cx + hw * 0.33, cy + hh * 0.8))):
    c.curve("chipSeam", [(a[0], a[1], zs), (b[0], b[1], zs)], 0.00008, seam_mat).parent = card

antenna_mat = fade_emission("antenna", c.linear(COL["you"]), 1.0, visible=0.0)
fade(antenna_mat, ((DIVE[0] + 10, 0.0), (DIVE[0] + 28, 0.75), (HANDOFF - 8, 0.75), (HANDOFF, 0.12)))
for pid in ("cc1", "cc2", "cc3", "leadL", "leadR"):
    c.curve(f"antenna_{pid}", flow_local(paths[pid]), 0.00016, antenna_mat, closed=pid.startswith("cc")).parent = card
edge_mat = fade_emission("cardEdge", c.linear("#FFFFFF"), 0.5, visible=0.0)
fade(edge_mat, ((DIVE[0] + 18, 0.0), (DIVE[0] + 34, 1.0)))
c.curve("cardEdge", flow_local(regions["card"]), 0.00012, edge_mat, closed=True).parent = card

for f, loc, rot in (
    (0, (0.022, Y_TAP + 0.020, Z_TOP + 0.050), (28, 8, -14)),
    (60, (0.010, Y_TAP + 0.010, Z_TOP + 0.024), (14, 4, -7)),
    (CONTACT - 8, (0.002, Y_TAP + 0.002, Z_TOP + 0.007), (2.5, 0.8, -1)),
    (CONTACT, (0, Y_TAP, Z_CARD_REST), (0, 0, 0)),
    (CONTACT + 6, (0, Y_TAP, Z_CARD_REST + 0.0012), (0, 0, 0)),
    (CONTACT + 12, (0, Y_TAP, Z_CARD_REST), (0, 0, 0)),
):
    card.location = loc
    card.rotation_euler = Euler([math.radians(a) for a in rot])
    card.keyframe_insert("location", frame=f)
    card.keyframe_insert("rotation_euler", frame=f)

for mat in shell_mats:
    c.key_socket(mat, "alpha", DIVE[0] + 3, 1.0)
    c.key_socket(mat, "alpha", DIVE[0] + 20, 0.0)
for mat in (screen_mat, check_mat, *leds):
    fade(mat, ((DIVE[0], 1.0), (DIVE[0] + 10, 0.0)))
c.key_socket(card_mat, "alpha", DIVE[0] + 6, 1.0)
c.key_socket(card_mat, "alpha", DIVE[0] + 24, 0.0)


def area(name, loc, target, energy, size, color):
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size, light.color = energy, size, color
    o = c.link(bpy.data.objects.new(name, light))
    o.location = loc
    c.look_at(o, target)
    for f, e in ((0, energy), (DIVE[0] + 6, energy), (DIVE[0] + 26, energy * 0.15)):
        c.key(light, "energy", f, e)
    return o


area("key", (-0.30, -0.12, 0.42), (0, Y_TAP - 0.02, Z_TOP), cfg.get("keyLight", 3.5), 0.35, (1.0, 0.82, 0.62))
area("rim", (0.18, 0.40, 0.20), (0, Y_TAP, Z_TOP), 1.5, 0.25, (1.0, 0.72, 0.45))
area("fill", (0.35, -0.30, 0.20), (0, 0, Z_TOP), 1.2, 0.5, (0.75, 0.85, 1.0))

cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = SENSOR
cam = c.link(bpy.data.objects.new("cam", cam_data))
scene.camera = cam
focus = c.link(bpy.data.objects.new("focus", None))
cam_data.dof.use_dof = True
cam_data.dof.focus_object = focus

coil_centre = Vector((0, Y_TAP, Z_COIL))


def orbit(dist, az, el, target):
    a, e = math.radians(az), math.radians(el)
    return Vector(target) + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def solved(frame, lens):
    """Top-down camera over the coil so its outer turn (r = rc3) lands on TARGET's centre and radius."""
    t = TARGET[frame]
    k = t["r"] / ring_r["rc3"]
    d = (c.HEIGHT * lens / SENSOR) / k
    return Vector((coil_centre.x - (t["c"][0] - c.WIDTH / 2) / k, coil_centre.y - (c.HEIGHT / 2 - t["c"][1]) / k, Z_COIL + d))


tap = Vector((0, Y_TAP - 0.012, Z_TOP + 0.012))
# After the tap the camera tilts toward the screen so the green approval stays above the caption band (y 1442–1514).
reader = Vector((0, 0.005, Z_TOP + 0.004))
for f, loc, target, lens, fstop in (
    (0, orbit(0.400, 20, 20, tap), tap, 50, 2.2),
    (70, orbit(0.360, 15, 24, tap), tap, 50, 2.2),
    (CONTACT - 6, orbit(0.340, 14, 27, reader), reader, 50, 2.2),
    (DIVE[0], orbit(0.310, 10, 36, reader), reader, 50, 2.4),
    (DIVE[0] + 15, orbit(0.200, 22, 46, coil_centre), coil_centre, 50, 4.0),
    (DIVE[0] + 28, orbit(0.150, 28, 52, coil_centre), coil_centre, 55, 7.0),
    (HANDOFF, solved(HANDOFF, 70), None, 70, 8.0),
    (FRAMES[1], solved(FRAMES[1], 70), None, 70, 8.0),
):
    cam.location = loc
    if target is None:
        cam.rotation_euler = (0, 0, 0)
    else:
        c.look_at(cam, target)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    c.key(cam_data, "lens", f, lens)
    c.key(cam_data.dof, "aperture_fstop", f, fstop)

def behind(sx, sy, depth):
    """World point `depth` metres along the frame-0 camera ray through pixel (sx, sy): background bokeh is placed in
    screen space so it stays clear of the title band (y 140–310) and of the card."""
    scene.frame_set(0)
    tr, br, bl, tl = cam_data.view_frame(scene=scene)
    p = tl + (tr - tl) * (sx / c.WIDTH) + (bl - tl) * (sy / c.HEIGHT)
    return cam.matrix_world @ (p * (depth / -p.z))


bulb = fade_emission("bulb", c.linear(COL["streetLight"]), 40.0)
for i, (sx, sy, depth) in enumerate(((110, 500, 1.5), (300, 400, 2.4), (40, 700, 1.1), (990, 560, 1.7), (830, 420, 2.8))):
    mesh = bpy.data.meshes.new(f"bulb{i}")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.012)
    bm.to_mesh(mesh)
    bm.free()
    o = c.link(bpy.data.objects.new(f"bulb{i}", mesh))
    o.location = behind(sx, sy, depth)
    mesh.materials.append(bulb)

follow = focus.constraints.new("COPY_LOCATION")
follow.target = card
focus.location = coil_centre
for f, inf in ((0, 1.0), (DIVE[0], 1.0), (DIVE[0] + 15, 0.0)):
    c.key(follow, "influence", f, inf)

# qa cannot see inside a clip: these per-frame boxes are what it could read.
coil_ring = [Vector((r_out * math.sin(a), Y_TAP + r_out * math.cos(a), Z_COIL)) for a in (i * 2 * math.pi / 72 for i in range(72))]
boxes = []
for f in range(FRAMES[0], FRAMES[1] + 1):
    scene.frame_set(f)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    boxes.append({
        "frame": f,
        "t": round(f / FPS, 4),
        "elements": {
            "coil": c.screen_box(scene, cam, coil_ring),
            "card": c.screen_box(scene, cam, c.object_points(card, depsgraph)),
            "terminal": c.screen_box(scene, cam, c.object_points(body, depsgraph)),
            "screen": c.screen_box(scene, cam, c.object_points(screen, depsgraph)),
        },
    })
os.makedirs(cfg["out"], exist_ok=True)
with open(os.path.join(cfg["out"], "boxes.json"), "w", encoding="utf8") as fh:
    json.dump({"size": [c.WIDTH, c.HEIGHT], "fps": FPS, "target": TARGET, "frames": boxes}, fh)
print("boxes", os.path.join(cfg["out"], "boxes.json"))
with open(os.path.join(cfg["out"], "post.json"), "w", encoding="utf8") as fh:
    json.dump({"vignetteOff": [DIVE[0], DIVE[0] + 40]}, fh)

c.report_frame_times()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(cfg["out"], "kanca.blend"))
scene.render.filepath = os.path.join(cfg["out"], "frames", "f_")
bpy.ops.render.render(animation=True)
