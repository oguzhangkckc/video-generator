"""Temassız kart, kanca (0–7.2 s): a light card held in a hand comes to a payment terminal on a stone counter, taps it
(amount, then a check), pulls back; the camera dives into the reader and, from three quarters, shows the card hovering
over the copper coil with the coil's field closing in loops around the wire; then it rises over the coil and lands
top-down on it, matching the flow scene `pos` of the same video at 6.67 s.

The card antenna, chip and coil radii come from the flow scene's own geometry (videos/temassiz-kart/spec.json), so the
last frame and the 2D scene share one shape; the camera of the hand-off is solved so the coil lands where qa measured
`pos` rc3 (out/temassiz-kart-3d/qa-samples.json, 2026-12-12). The look comes from the style kit (blender/kit).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import core as c  # noqa: E402
from kit import style as s  # noqa: E402

cfg = c.read_config()
COL = cfg["colors"]
P = s.PALETTE
FRAMES = (0, 216)
CONTACT = 102
APPROVED = CONTACT + 7
DIVE = 135
HOVER = 161
RISE = 182
HANDOFF = 200
# Fix rounds render only these (blender/kit/README.md): cover, card coming, contact, approval, field from 3/4.
KEYS = (0, 54, 102, 135, 174)

# Screen geometry of `pos` rc3 (outer coil ring, r = 128 units) measured by qa probe: centre px and radius px.
TARGET = {HANDOFF: {"c": (548.6, 763.8), "r": 317.58}, FRAMES[1]: {"c": (545.9, 762.1), "r": 325.04}}

U = 0.054 / 380  # metres per flow unit: the flow card is 380 units wide, a payment card 54 mm.
Z_TOP = 0.030
Y_TAP = 0.055
Z_COIL = Z_TOP - 0.002
CARD_T = 0.00076
Z_CARD_REST = Z_TOP + 0.0015 + CARD_T / 2
Z_TOUCH = Z_TOP + 0.0007 + CARD_T / 2
# Over the reader after the check: high enough that the coil reads as a separate layer under it, not as a second antenna,
# low enough that the field lines rising through the coil pass through it.
Z_HOVER = Z_TOP + 0.009

scene = c.reset_scene()
c.setup_render(scene, cfg, samples=64)
scene.frame_start, scene.frame_end = cfg["frames"] or FRAMES
s.glow(scene)

spec = json.load(open(os.path.join(cfg["root"], "videos/temassiz-kart/spec.json"), encoding="utf8"))
pos = next(layer for layer in spec["layers"] if layer.get("id") == "pos")
regions = {r["id"]: r["points"] for r in pos["regions"]}
paths = {p["id"]: p["points"] for p in pos["paths"]}
ring_r = {k: max(abs(x) for x, _ in paths[k]) * U for k in ("rc1", "rc2", "rc3")}


def flow_local(points, z=0.0):
    """Flow (x right, y down, origin = card centre) → card-local metres (x right, y toward the device's top)."""
    return [(x * U, -y * U, z) for x, y in points]


tap = Vector((0, Y_TAP - 0.012, Z_TOP + 0.012))
reader = Vector((0, 0.005, Z_TOP + 0.004))
screen_centre = Vector((0, -0.030, Z_TOP))
coil_centre = Vector((0, Y_TAP, Z_COIL))
between = Vector((0, Y_TAP, Z_COIL + 0.007))

world = s.world(scene, os.path.join(cfg["assets"], "warm_bar", "warm_bar_2k.exr"), cfg.get("hdriRotation", 80), flat=c.shown(COL["bgBottom"]))
for f, flat, strength in ((0, 0.0, s.WORLD["strength"]), (DIVE + 5, 0.0, s.WORLD["strength"]), (DIVE + 32, 1.0, 1.0)):
    s.key_world(world, f, flat, strength)

counter = c.plane("counter", 2.4, 1.6, s.stone("counter", P["counter"]))
counter.location = (0, 0.45, 0)

xray = []


def shell(name, color, gloss):
    mat = s.plastic(name, color, gloss=gloss, alpha=1.0)
    xray.append(mat)
    return mat


# Satin, not lacquered: a glossy top mirrored the card as a dark block under it.
body = c.rounded_box("terminal", (0.090, 0.224, Z_TOP), 0.006, mat=shell("shell", P["device"], gloss=0.12))
body.location = (0, 0.007, 0)
c.extrude("readerPad", [(x, 0.0585 + y) for x, y, _ in c.rounded_rect(0.038, 0.052, 0.007)], Z_TOP - 0.0002, 0.0003, shell("readerPad", P["devicePad"], gloss=0.15))
c.curve("tapRing", [(0.020 * math.cos(a), Y_TAP + 0.020 * math.sin(a), Z_TOP + 0.0002) for a in (i * 2 * math.pi / 96 for i in range(97))], 0.0004, shell("tapRing", "#3B414B", gloss=0.2))
key_mat = shell("keys", P["deviceKey"], gloss=0.2)
for row in range(4):
    for col in range(3):
        k = c.rounded_box(f"key{row}{col}", (0.019, 0.0095, 0.003), 0.0016, segments=4, mat=key_mat)
        k.location = (-0.025 + col * 0.025, -0.063 - row * 0.0125, Z_TOP - 0.0006)

GREEN = c.linear(P["ok"])
screen_mat = s.screen("screen")
screen = c.plane("screen", 0.070, 0.040, screen_mat)
screen.location = (0, -0.030, Z_TOP + 0.0003)
for f, color, strength in ((0, c.linear(P["screen"]), 1.0), (CONTACT + 3, c.linear(P["screen"]), 1.0), (APPROVED, GREEN, 2.2)):
    c.key_socket(screen_mat, "emit", f, color, "Color")
    c.key_socket(screen_mat, "emit", f, strength, "Strength")

# A generic payment prompt (no payment brand, no contactless mark), replaced by a check once the card is read.
inter = c.font()
ui_mat = s.emission("screenText", c.linear(P["screenText"]), 1.4)
s.fade(ui_mat, ((CONTACT + 2, 1.0), (CONTACT + 5, 0.0)))
amount = c.text("amount", "85,00 TL", 0.0102, inter, ui_mat, offset=0.00018)
amount.location = (0, -0.0255, Z_TOP + 0.0005)
prompt = c.text("prompt", "Kartı yaklaştırın", 0.0046, inter, ui_mat)
prompt.location = (0, -0.0405, Z_TOP + 0.0005)
check_mat = s.emission("check", c.linear("#FFFFFF"), 5.0, visible=0.0)
c.curve("check", [(-0.012, -0.030, Z_TOP + 0.0008), (-0.003, -0.039, Z_TOP + 0.0008), (0.014, -0.020, Z_TOP + 0.0008)], 0.0016, check_mat)
s.fade(check_mat, ((CONTACT + 5, 0.0), (CONTACT + 8, 1.0)))

leds = []
OFF = c.linear("#2A2F38")
for i in range(4):
    mat = s.emission(f"led{i}", OFF, 0.3)
    led = c.rounded_box(f"led{i}", (0.006, 0.0022, 0.0012), 0.0008, segments=3, mat=mat)
    led.location = (-0.0165 + i * 0.011, 0.1085, Z_TOP - 0.0002)
    on = CONTACT + 3 * i
    for f, color, strength in ((0, OFF, 0.3), (on, OFF, 0.3), (on + 2, GREEN, 9.0)):
        c.key_socket(mat, "emit", f, color, "Color")
        c.key_socket(mat, "emit", f, strength, "Strength")
    leds.append(mat)

# Deep inside the reader, so the field loops show their halves below the coil; the flow scene's own ground tone.
floor_mat = s.emission("floor", c.shown(COL["surface"]), 1.0)
c.plane("floor", 0.086, 0.218, floor_mat).location = (0, 0.007, 0.002)
# The card footprint of the flow scene, under the coil like the 2D card: only while the camera rises to top-down, as
# from three quarters it would put the card below the coil.
skin_mat = s.emission("cardSkin", c.shown(COL["skin"]), 1.0, visible=0.0)
c.extrude("cardSkin", [(p[0], Y_TAP + p[1]) for p in flow_local(regions["card"])], Z_COIL - 0.0010, 0.0001, skin_mat)
s.fade(skin_mat, ((RISE + 4, 0.0), (HANDOFF - 2, 1.0)))

copper = s.metal("copper", "#C27A4A", rough=0.28)
copper_bsdf = copper.node_tree.nodes.get("Principled BSDF")
copper_bsdf.inputs["Emission Color"].default_value = c.linear(COL["secondary"])
turns, steps = 3, 288
r_in, r_out = ring_r["rc1"], ring_r["rc3"]
spiral = []
for i in range(steps + 1):
    a = math.pi + 2 * math.pi * turns * i / steps
    r = r_in + (r_out - r_in) * i / steps
    spiral.append((r * math.sin(a), Y_TAP + r * math.cos(a), Z_COIL))
spiral.append((0.003, Y_TAP - r_out - 0.006, Z_COIL))
c.curve("coil", spiral, 0.00032, copper, resolution=3)
# The current is shown as the coil lighting up in the diagram stage; the hand-off settles on the flow scene's own tones
# (rings ≈ #3C87A0, antenna ≈ #73624F measured at 6.67 s) so the cross-fade swaps style without a flash.
for f, strength in ((0, 0.0), (DIVE + 15, 0.0), (DIVE + 33, 0.8), (RISE, 0.8), (HANDOFF, 0.4), (FRAMES[1], 0.4)):
    c.key(copper_bsdf.inputs["Emission Strength"], "default_value", f, strength)


def ellip(m):
    """Complete elliptic integrals K(m), E(m) (m = k²) by the arithmetic-geometric mean."""
    a, b, total, p = 1.0, math.sqrt(1.0 - m), m / 2, 1.0
    while abs(a - b) > 1e-13:
        cn = (a - b) / 2
        a, b = (a + b) / 2, math.sqrt(a * b)
        p *= 2
        total += p / 2 * cn * cn
    k = math.pi / (2 * a)
    return k, k * (1 - total)


def loop_field(radius, rho, z):
    """Direction of the field of a circular current loop at (rho, z) (Simpson, Lane, Immer, Youngquist 2001, NTRS 20010038494, eq. 24–25)."""
    a2 = radius**2 + rho**2 + z**2 - 2 * radius * rho
    b2 = radius**2 + rho**2 + z**2 + 2 * radius * rho
    k, e = ellip(1 - a2 / b2)
    bz = ((radius**2 - rho**2 - z**2) * e + a2 * k) / (2 * a2 * math.sqrt(b2))
    brho = 0.0 if rho < 1e-9 else z * ((radius**2 + rho**2 + z**2) * e - a2 * k) / (2 * a2 * math.sqrt(b2) * rho)
    n = math.hypot(brho, bz)
    return brho / n, bz / n


def field_line(radius, rho0, step):
    """A closed field line in the (rho, z) half-plane through (rho0, 0) inside the loop, in the field's direction: up
    through the coil, over the wire, down outside it, back under. Traced over the top (RK4), mirrored below."""
    top = [(rho0, 0.0)]
    r, z = rho0, 0.0
    while True:
        k1 = loop_field(radius, r, z)
        k2 = loop_field(radius, r + step / 2 * k1[0], z + step / 2 * k1[1])
        k3 = loop_field(radius, r + step / 2 * k2[0], z + step / 2 * k2[1])
        k4 = loop_field(radius, r + step * k3[0], z + step * k3[1])
        nr = r + step / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        nz = z + step / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        if nz < 0 and len(top) > 3:
            top.append((r + z / (z - nz) * (nr - r), 0.0))
            break
        r, z = nr, nz
        top.append((r, z))
    return top + [(rr, -zz) for rr, zz in reversed(top[1:-1])]


FIELD_FADE = ((DIVE + 8, 0.0), (DIVE + 16, 1.0), (RISE, 1.0), (RISE + 12, 0.0))
# The coil as a dipole: eight nested lines in the one plane through the axis that faces the three-quarter camera
# (azimuth VIEW_AZ), four a side, each rising out of the middle of the hole, bending out to its side, coming down
# outside the coil (23–52 mm out, the coil is 18) and back under it. They are the lines of a small loop (R_FIELD) at the
# coil's centre, its dipole approximation: the coil's own lines that fit the frame pass the hole by the wire and read as
# rings round it, and spread round the axis they read as orbits round the card.
VIEW_AZ = 30
FACE = math.radians(90 - VIEW_AZ)
R_FIELD = 0.0062
field_pts = []
for li, seed in enumerate((0.34, 0.38, 0.43, 0.50)):
    line = field_line(R_FIELD, seed * R_FIELD, R_FIELD / 250)
    line = line[:: max(1, len(line) // 160)]
    length = sum(math.dist(line[i], line[i - 1]) for i in range(len(line)))
    mat = s.flow_material(f"field{li}", c.linear(COL["secondary"]), 9.0, dashes=max(2, round(length / 0.006)))
    s.fade(mat, FIELD_FADE)
    s.flow(mat, DIVE + 6, HANDOFF, marks_per_second=0.7)
    for k, side in enumerate((0.0, math.pi)):
        phi = FACE + side
        pts = [(rho * math.sin(phi), Y_TAP + rho * math.cos(phi), Z_COIL + z) for rho, z in line]
        c.tube(f"field{li}{k}", pts, 0.00016, mat, sides=6)
        field_pts.extend(Vector(p) for p in pts)

# The card is plastic: lit, never self-lit. Pearl white, the brightest thing on the dark terminal, with a faint printed
# line pattern; no brand, no logo.
card_mat = s.plastic("card", P["card"], gloss=0.6, lines=(P["cardLines"], 38.0), alpha=1.0)
card = c.extrude("card", flow_local(regions["card"]), -CARD_T / 2, CARD_T, card_mat)
chip_pts = flow_local(regions["chip"])
xs, ys = [p[0] for p in chip_pts], [p[1] for p in chip_pts]
cx, cy, hw, hh = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
chip = c.extrude("chip", chip_pts, CARD_T / 2 - 0.00005, 0.00012, s.metal("chip", P["chip"], rough=0.22))
chip.parent = card
seam_mat = s.principled("seam", (0.05, 0.045, 0.035, 1), rough=0.6)
zs = CARD_T / 2 + 0.0001
for a, b in (((cx - hw * 0.8, cy), (cx + hw * 0.8, cy)), ((cx - hw * 0.33, cy - hh * 0.8), (cx - hw * 0.33, cy + hh * 0.8)), ((cx + hw * 0.33, cy - hh * 0.8), (cx + hw * 0.33, cy + hh * 0.8))):
    c.curve("chipSeam", [(a[0], a[1], zs), (b[0], b[1], zs)], 0.00008, seam_mat).parent = card

# Inside the card the antenna (the viewer's orange, an accent) lights up only in the X-ray, and mostly after the third
# title (until 5.5 s) has left the band its top run crosses.
antenna_mat = s.emission("antenna", c.linear(COL["you"]), 1.0, visible=0.0)
s.fade(antenna_mat, ((DIVE + 16, 0.0), (DIVE + 30, 0.75), (HANDOFF - 8, 0.75), (HANDOFF, 0.12)))
for pid in ("cc1", "cc2", "cc3", "leadL", "leadR"):
    c.curve(f"antenna_{pid}", flow_local(paths[pid]), 0.00016, antenna_mat, closed=pid.startswith("cc")).parent = card
edge_mat = s.emission("cardEdge", c.linear("#FFFFFF"), 0.5, visible=0.0)
s.fade(edge_mat, ((DIVE + 18, 0.0), (DIVE + 34, 1.0)))
c.curve("cardEdge", flow_local(regions["card"]), 0.00012, edge_mat, closed=True).parent = card

# Held in a hand: it comes in tilted, taps the reader and rests on it until the check, then is pulled back a little.
# In the X-ray it hovers level over the coil, and settles where the flow scene shows it as the camera rises.
LIFTED = ((0.004, Y_TAP + 0.006, Z_TOUCH + 0.011), (7, 2, -3))
for f, loc, rot in (
    (0, (0.022, Y_TAP + 0.020, Z_TOP + 0.050), (28, 8, -14)),
    (60, (0.010, Y_TAP + 0.010, Z_TOP + 0.024), (14, 4, -7)),
    (CONTACT - 8, (0.002, Y_TAP + 0.002, Z_TOP + 0.006), (3, 1, -1.5)),
    (CONTACT, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
    (CONTACT + 10, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
    (CONTACT + 26, *LIFTED),
    (DIVE + 4, *LIFTED),
    (HOVER, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
    (RISE, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
    (HANDOFF, (0, Y_TAP, Z_CARD_REST), (0, 0, 0)),
):
    card.location = loc
    card.rotation_euler = Euler([math.radians(v) for v in rot])
    card.keyframe_insert("location", frame=f)
    card.keyframe_insert("rotation_euler", frame=f)

# A hand is never still: slow noise on every channel while the card is held in the air, none while it rests.
for fc in c.fcurves(card):
    rotation = fc.data_path == "rotation_euler"
    for i, (start, end) in enumerate(((0, CONTACT - 2), (CONTACT + 12, DIVE + 8))):
        n = fc.modifiers.new("NOISE")
        n.scale = 34.0
        n.strength = 0.045 if rotation else 0.0014
        n.phase = 7.0 * fc.array_index + 31.0 * i + (13.0 if rotation else 0.0)
        n.use_restricted_range = True
        n.frame_start, n.frame_end = start, end
        n.blend_in, n.blend_out = (0, 6) if i == 0 else (8, 8)

for mat in xray:
    c.key_socket(mat, "alpha", DIVE + 3, 1.0)
    c.key_socket(mat, "alpha", DIVE + 20, 0.0)
for mat in (screen_mat, check_mat, *leds):
    s.fade(mat, ((DIVE, 1.0), (DIVE + 10, 0.0)))
# A faint pane is left of the card in the X-ray, so the coil is seen through it, a layer below.
for f, a in ((DIVE + 6, 1.0), (DIVE + 24, 0.25), (RISE, 0.25), (HANDOFF - 4, 0.0)):
    c.key_socket(card_mat, "alpha", f, a)

card_outline = flow_local(regions["card"])
footprint = (max(p[0] for p in card_outline) - min(p[0] for p in card_outline), max(p[1] for p in card_outline) - min(p[1] for p in card_outline))
# Leaning toward the camera, as from the rim light behind the card: on the cover it lies on the reader in front of the card.
s.contact_shadow("cardShadow", card, footprint, Z_TOP + 0.00025, FRAMES, reach=0.13, clip=(0.0, 0.007, 0.044, 0.111), fade_out=(DIVE + 3, DIVE + 20), lean=(-0.2, -0.55))

# Half light in the X-ray, so the copper coil and the card pane still read as things; dark at the 2D hand-off.
for light in s.three_point(tap, ground=[counter]).values():
    for f, e in ((0, light.energy), (DIVE + 6, light.energy), (DIVE + 26, light.energy * 0.5), (RISE, light.energy * 0.5), (HANDOFF, light.energy * 0.15)):
        c.key(light, "energy", f, e)

cam, focus = s.camera(scene)


def solved(frame, lens):
    """Top-down camera over the coil so its outer turn (r = rc3) lands on TARGET's centre and radius."""
    t = TARGET[frame]
    k = t["r"] / ring_r["rc3"]
    d = (c.HEIGHT * lens / s.SENSOR) / k
    return Vector((coil_centre.x - (t["c"][0] - c.WIDTH / 2) / k, coil_centre.y - (c.HEIGHT / 2 - t["c"][1]) / k, Z_COIL + d))


# After the tap the camera tilts toward the screen so the green approval stays above the caption band (y 1442–1514).
# From three quarters (the diagram lens, deep focus between card and coil) the loops show their shape; only then does
# the camera rise to top-down for the hand-off.
for f, loc, target, lens in (
    (0, s.orbit(0.400, 20, 20, tap), tap, "hero"),
    (70, s.orbit(0.360, 15, 24, tap), tap, "hero"),
    (CONTACT - 6, s.orbit(0.340, 14, 27, reader), reader, "hero"),
    (DIVE, s.orbit(0.310, 10, 36, reader), reader, "hero"),
    (DIVE + 15, s.orbit(0.400, VIEW_AZ - 10, 40, between), between, (60, 5.6)),
    (HOVER, s.orbit(0.450, VIEW_AZ - 4, 37, between), between, (70, 7.0)),
    (RISE, s.orbit(0.440, VIEW_AZ + 4, 35, between), between, (70, 7.0)),
    # Half way up, still aimed at the coil: from the three-quarter distance straight to top-down the coil left the frame.
    (RISE + 9, s.orbit(0.300, VIEW_AZ + 2, 68, coil_centre), coil_centre, (70, 7.5)),
    (HANDOFF, solved(HANDOFF, 70), None, "diagram"),
    (FRAMES[1], solved(FRAMES[1], 70), None, "diagram"),
):
    s.key_camera(cam, f, loc, target, lens)

# Focus tells the story: the card coming in, then at the tap the screen, so the check is sharp. On the card it is on the
# chip, its one detail: the depth of field at f/2.2 is a few millimetres and the chip is 22 mm from the card's middle.
chip_focus = c.link(bpy.data.objects.new("chipFocus", None))
chip_focus.parent = card
chip_focus.location = (cx, cy, CARD_T / 2)
follow = focus.constraints.new("COPY_LOCATION")
follow.target = chip_focus
for f, on_card in ((0, 1.0), (CONTACT, 1.0), (CONTACT + 8, 0.0)):
    c.key(follow, "influence", f, on_card)
# From three quarters the focus is on the coil: the card above it is a touch soft, a layer nearer.
for f, where in ((0, screen_centre), (DIVE, screen_centre), (DIVE + 15, coil_centre), (HANDOFF, coil_centre)):
    c.key(focus, "location", f, where)

# The gold chip would mirror the dark set as black: a light only the chip sees, where the camera looks into it.
kick = s.kicker("chipKick", [chip])
s.aim(kick, cam, chip, 0.12, FRAMES)
# Dimmed while the focus is on the screen: a blurred chip under it spreads into an orange glow.
for f, e in ((0, 0.2), (CONTACT + 2, 0.2), (CONTACT + 8, 0.03), (DIVE + 12, 0.03), (HOVER, 0.3), (RISE + 6, 0.3), (HANDOFF, 0.0)):
    c.key(kick.data, "energy", f, e)

# Props are placed in screen space: the camera's move carries the background up ~700 px and left ~300 px by the dive.
PLACED_AT = 60

# A dark stoneware cup on its saucer where the café's background was: neutral, and dark enough behind white text.
porcelain = s.ceramic("stoneware", P["stoneware"], gloss=0.1)
cup_at = c.ray_point(scene, cam, 20, 700, frame=PLACED_AT, z=0.0)
saucer = c.lathe("saucer", [(0.0, 0.0), (0.048, 0.0), (0.070, 0.008), (0.074, 0.011), (0.070, 0.011), (0.050, 0.004), (0.0, 0.004)], mat=porcelain)
cup = c.lathe("cup", [(0.0, 0.004), (0.028, 0.004), (0.036, 0.012), (0.042, 0.060), (0.043, 0.075), (0.040, 0.075), (0.039, 0.062), (0.033, 0.014), (0.0, 0.012)], mat=porcelain)
handle = c.curve("cupHandle", [(0.040 + 0.016 * math.sin(math.pi * j / 16), 0.0, 0.040 + 0.017 * math.cos(math.pi * j / 16)) for j in range(17)], 0.0042, porcelain)
for o in (saucer, cup, handle):
    o.location = cup_at
    o.rotation_euler = (0, 0, math.radians(200))

# A warm lamp behind the cup, against the cool foreground. It stands left of the title boxes on the cover and leaves the
# frame on the left before the third title, so it never sits behind a title (qa "Yazı zemini").
s.table_lamp("lamp", c.ray_point(scene, cam, 130, 700, frame=0, z=0.0), glow=3.5, lit=[counter, cup, saucer, handle])

coil_ring = [Vector((r_out * math.sin(a), Y_TAP + r_out * math.cos(a), Z_COIL)) for a in (i * 2 * math.pi / 72 for i in range(72))]
c.write_boxes(
    scene,
    cam,
    FRAMES,
    {
        "card": lambda dg: c.object_points(card, dg),
        "terminal": lambda dg: c.object_points(body, dg),
        "screen": lambda dg: c.object_points(screen, dg),
        "coil": lambda dg: coil_ring,
        "field": lambda dg: field_pts,
    },
    # The screen starts fading out with the X-ray at DIVE, so from there the subject is the card over the coil.
    lambda f: ("medium" if f < DIVE + 10 else "close", ["card", "screen"] if f < DIVE else ["card", "coil"]),
    cfg["out"],
    # Half way through the X-ray the coil shows through the shell, and the shell and its screen no longer read.
    hidden=lambda f: ({"coil"} if f < DIVE + 12 else {"terminal", "screen"}) | (set() if DIVE + 12 <= f < RISE + 8 else {"field"}),
)
s.post(cfg, vignette_off=[DIVE + 25, HANDOFF - 2])
c.render(scene, cfg, "kanca", keys=KEYS)
