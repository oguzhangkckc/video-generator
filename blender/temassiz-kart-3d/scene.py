"""Temassız kart in 3D, 0–40.0 s: the set every footage shot of the video shares, on one timeline in the voice's time.

- kanca (0–6.10 s): a light card held in a hand comes to a payment terminal on a stone counter and taps it (amount, then
  a check); the camera dives into the reader, the terminal turning to a ghost shell, and from three quarters shows the
  card over the copper coil, the coil's field closing in loops round the wire.
- alan (6.10–15.40 s): the reader's coil on its board under the shell (A); its field growing out of the coil (B1) and
  turning back and forth (B2).
- ortam (15.40–16.47 s): back in the café for a moment, the terminal real again, the card coming down to it.
- halka (16.47–24.00 s): the X-ray again, the camera going round the card over the field (C); from low at its side, the
  lines passing through the card and a current running in its antenna (D).
- sarj (24.00–26.90 s): a phone lying on a charging pad, cut on the same coil position: the same field, a current in the
  phone's coil, its battery filling.
- cip (26.90–29.25 s): the card's chip close up, waking with the current.
- soru (29.25–32.85 s): the camera draws back from the chip, without a cut, to the card over the coil; the reader asks
  "is there a card?" by switching its field off twice.
- fener (32.85–35.25 s): the café, a torch on the counter flashing short and long (the text's own Morse analogy).
- kisma (35.25–37.40 s): the X-ray from low at the side, the field going dark twice ("kısıp açıyor").
- okuma (37.40–40.00 s): the card's antenna and chip; at each dark gap the current stops, and the chip flashes once as
  it comes back.

Every time comes from the voice (blender/kit/timing.py); the card's antenna and chip and the coil's radii from the flow
scene of the same video (videos/temassiz-kart/spec.json); when the field is off from the strip over the 3D
(videos/temassiz-kart-3d/spec.json, layer "sinyal"); the look from the style kit (blender/kit). A shot script is one
line: `scene.shoot("<shot>")`.
"""
import json
import math
import os
import sys
from types import SimpleNamespace

import bmesh
import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import core as c  # noqa: E402
from kit import style as s  # noqa: E402
from kit.timing import Voice  # noqa: E402

P = s.PALETTE
U = 0.054 / 380  # metres per flow unit: the flow card is 380 units wide, a payment card 54 mm.
Z_TOP = 0.030
Y_TAP = 0.055
Z_COIL = Z_TOP - 0.002
Z_BOARD = Z_COIL - 0.0012  # top of the reader's circuit board, under the coil
CARD_T = 0.00076
Z_TOUCH = Z_TOP + 0.0007 + CARD_T / 2
# Over the reader after the check: high enough that the coil reads as a separate layer under it.
Z_HOVER = Z_TOP + 0.009
# The card at reading height, 6 mm over the coil: every field line drawn passes through it (the lowest tops out 8.2 mm
# up), so the lines can be seen to cross the card.
Z_READ = Z_COIL + 0.006
R_FIELD = 0.0062
SEEDS = (0.34, 0.38, 0.43, 0.50)
# Frames between reversals of the field and of the current: millions of times a second in fact, slowed down for the eye
# (the note "ÇOK YAVAŞLATILDI" says so).
TURN = 15
# The phone and its pad stand on the same counter, off to the terminal's right and back: the terminal's camera stays
# in front and looks to -x, so the pad is never in its frame, and the pad's camera looks away from the terminal.
PAD_C = Vector((0.60, 0.60, 0.0))
PAD_TOP = 0.009
GHOST = "#AEB8C6"
BOARD = "#22473B"
# The torch of "Fenerle Mors": on the counter in front of the terminal and to its right, out of every other shot (behind
# the pad, kisma's camera saw it); from its own camera the terminal and the lamp stand out of focus behind it.
TORCH = Vector((0.45, -0.15, 0.0))
KEYS = {
    "kanca": (0, 1.8, 3.9, 5.0, 5.9),
    "alan": (8.6, 10.6, 12.0, 14.0),
    "ortam": (15.9,),
    "halka": (16.7, 18.3, 19.0, 23.0),
    "sarj": (24.4, 25.6),
    "cip": (28.3,),
    "soru": (30.3, 31.85, 32.5),
    "fener": (34.0, 34.35),
    "kisma": (35.6, 36.6),
    "okuma": (38.15, 39.3),
}
# The field while the reader has switched it off: a trace of the lines is left, so the viewer sees what went dark.
DIM = 0.06


def timeline(cfg):
    """The frames the set moves on, from the words said with them."""
    v = Voice(cfg["root"], "temassiz-kart", cfg["fps"])
    f = v.frame
    t = SimpleNamespace()
    # The tap lands just before the sentence about the reader, as the beep that answers it.
    t.contact = f(v.start("Kart okuyucuya", -0.26))
    t.approved = t.contact + 7
    t.dive = t.contact + 34
    t.hover = t.dive + 26
    t.alan = f(v.start("Kasadaki", -0.65))
    t.grow = (f(v.word("Bobin, mıknatıs", "Bobin")), f(v.word("Bobin, mıknatıs", "alan")))
    t.flip = f(v.start("alanın yönü", -0.10))
    t.card = f(v.start("Kartının", -0.17))
    # The warm shot between the field and the card's rings: with the sentence about the card, until just before "kenarı".
    t.ortam = f(v.start("Kartının", -0.06))
    t.halka = f(v.word("Kartının", "kenarı", -0.10))
    t.sweep = f(v.word("Kartının", "kenarı"))
    t.side = f(v.start("Değişen", -0.15))
    t.pierce = f(v.word("Değişen", "geçince"))
    t.current = f(v.word("telde", "telde"))
    t.sarj = f(v.start("Telefonunun", -0.17))
    t.charge = (f(v.word("Telefonunun", "şarjı")), f(v.word("böyle", "çalışıyor", 0.6)))
    t.cip = f(v.start("Çip bu", -0.16))
    t.wake = (f(v.word("Çip bu", "Çip", 0.25)), f(v.word("Çip bu", "uyanıyor")))
    t.soru = f(v.start("Okuyucu önce", -0.02))
    t.fener = f(v.start("Fenerle", -0.04))
    t.kisma = f(v.start("alanını", -0.11))
    t.okuma = f(v.start("Kart bu kısa", -0.27))
    t.end = f(v.start("Cevap sırası", -0.02)) - 1
    # The café: the real world again, cut in and out of the X-ray.
    t.real = ((t.ortam, t.halka), (t.fener, t.kisma))
    # Short and long, Morse-like, from "Mors" on, over by the cut.
    mors = v.word("Fenerle", "Mors")
    t.morse = [(f(mors + a), f(mors + b)) for a, b in ((0.0, 0.18), (0.36, 0.86), (1.04, 1.22), (1.40, 1.80))]
    t.gaps = strip_gaps(cfg["root"], cfg["fps"])
    t.shots = {
        "kanca": (0, t.alan - 1),
        "alan": (t.alan, t.ortam - 1),
        "ortam": (t.ortam, t.halka - 1),
        "halka": (t.halka, t.sarj - 1),
        "sarj": (t.sarj, t.cip - 1),
        "cip": (t.cip, t.soru - 1),
        "soru": (t.soru, t.fener - 1),
        "fener": (t.fener, t.kisma - 1),
        "kisma": (t.kisma, t.okuma - 1),
        "okuma": (t.okuma, t.end),
    }
    return t


def strip_gaps(root, fps):
    """[from, to] frames (fractional) when the strip over the 3D draws a gap: the reader has switched its field off. Read
    from the strip itself (videos/temassiz-kart-3d/spec.json, layer "sinyal", out/temassiz-kart-3d/spec3d.mjs), so the
    3D field goes dark exactly while the pen draws the gap. Its clock is linear in seconds."""
    with open(os.path.join(root, "videos/temassiz-kart-3d/spec.json"), encoding="utf8") as fh:
        spec = json.load(fh)
    strip = next((layer for layer in spec["layers"] if layer.get("id") == "sinyal"), None)
    if not strip:
        return []
    segments = spec["curves"][strip["clock"]]["segments"]
    for seg in segments:
        if not all(isinstance(seg[k], (int, float)) for k in ("from", "to")) or seg.get("easing", "linear") != "linear":
            raise SystemExit("strip_gaps: the strip's clock must be linear segments with times in seconds")

    def when(x):
        for seg in segments:
            a, b = seg["values"]
            if min(a, b) <= x <= max(a, b) and a != b:
                return (seg["from"] + (x - a) / (b - a) * (seg["to"] - seg["from"])) * fps
        raise SystemExit(f"strip_gaps: the clock never reaches {x}")

    runs, start, prev = [], None, None
    for x, value in strip["waveform"]["points"]:
        if value == 0 and start is None:
            start = x
        elif value != 0 and start is not None:
            runs.append((when(start), when(prev)))
            start = None
        prev = x
    return runs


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


def crossings(line, height):
    """Radii where a (rho, z) line crosses the plane z = height."""
    return [r1 + (height - z1) / (z2 - z1) * (r2 - r1) for (r1, z1), (r2, z2) in zip(line, line[1:]) if (z1 - height) * (z2 - height) < 0]


def length(points):
    return sum(math.dist(points[i], points[i - 1]) for i in range(1, len(points)))


def spiral_points(centre, r_in, r_out, turns, steps_per_turn=96):
    """A flat coil from its inner to its outer turn, both ends toward -y."""
    steps = turns * steps_per_turn
    pts = []
    for i in range(steps + 1):
        a = math.pi + 2 * math.pi * turns * i / steps
        r = r_in + (r_out - r_in) * i / steps
        pts.append((centre.x + r * math.sin(a), centre.y + r * math.cos(a), centre.z))
    return pts


def spiral(name, centre, r_in, r_out, turns, radius, mat):
    return c.curve(name, spiral_points(centre, r_in, r_out, turns), radius, mat, resolution=3)


def dot(name, radius, mat):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


def torch(at, yaw):
    """An unbranded torch lying on the counter at `at`, its head toward `yaw` degrees (0 = +x): an anodised body with
    grip rings and a rubber switch, a wider head with a reflector rim, a lens that lights (node "emit") and a spot light
    along its axis. Head and tail cap both rest on the counter, so the axis rises a little toward the head. Returns the
    body (local z along the axis, 0 at the tail), the lens material and the spot light datablock."""
    r_head, r_tail, length = 0.019, 0.0135, 0.128
    rise = math.atan2(r_head - r_tail, length)
    profile = [(0.0, 0.0), (0.0125, 0.0), (0.0135, 0.002), (0.0135, 0.009), (0.0128, 0.011), (0.0128, 0.084), (0.0145, 0.090), (0.0185, 0.110), (0.0190, 0.126), (0.0180, 0.128), (0.0, 0.128)]
    body = c.lathe("torch", profile, segments=48, mat=s.metal("torchBody", "#2B3038", rough=0.38))
    body.location = (at.x, at.y, r_tail)
    body.rotation_euler = (0.0, math.pi / 2 - rise, math.radians(yaw))
    rubber = s.principled("torchRubber", c.linear("#15171B"), rough=0.7)
    for z in (0.034, 0.046, 0.058, 0.070):
        c.curve("torchGrip", [(0.0131 * math.cos(a), 0.0131 * math.sin(a), z) for a in (i * 2 * math.pi / 40 for i in range(41))], 0.0005, rubber).parent = body
    # Local -x is up once the body lies down.
    switch = c.rounded_box("torchSwitch", (0.0032, 0.0085, 0.013), 0.0012, segments=3, mat=rubber)
    switch.location = (-0.0129, 0.0, 0.020)
    switch.parent = body
    c.curve("torchRim", [(0.0177 * math.cos(a), 0.0177 * math.sin(a), 0.1284) for a in (i * 2 * math.pi / 64 for i in range(65))], 0.0006, s.metal("torchReflector", "#C9CED6", rough=0.15)).parent = body
    lens_mat = s.emission("torchLens", c.linear("#FFF1DC"), 0.05)
    lens = c.lathe("torchLens", [(0.0, 0.0), (0.0168, 0.0), (0.0168, 0.0004), (0.0, 0.0004)], segments=48, mat=lens_mat)
    lens.location = (0.0, 0.0, 0.1281)
    lens.parent = body
    beam = bpy.data.lights.new("torchBeam", "SPOT")
    beam.spot_size, beam.spot_blend, beam.energy = math.radians(40), 0.35, 0.0
    beam.color, beam.shadow_soft_size = (1.0, 0.93, 0.82), 0.010
    lamp = c.link(bpy.data.objects.new("torchBeam", beam))
    lamp.parent = body
    lamp.location = (0.0, 0.0, 0.132)
    # A spot shines along its -z; the body's axis is its +z.
    lamp.rotation_euler = (math.pi, 0.0, 0.0)
    bpy.context.view_layer.update()
    return body, lens_mat, beam


def field(prefix, centre, color):
    """The coil as a dipole: eight nested closed lines in one plane through the axis, four a side, each rising out of
    the middle of the hole, bending out to its side, coming down outside the coil (23–52 mm out, the coil is 18) and back
    under it. They are the lines of a small loop (R_FIELD) at the coil's centre, its dipole approximation (source
    `loop-field`, "sadeleştirilmiş"): the coil's own lines that fit the frame pass the hole by the wire and read as rings
    round it. The plane is parented to a pivot that the shot turns to face its camera (style.face_camera): the field is
    the same in every plane through the axis. Returns the pivot, the materials (one per line), the lines' local points
    and each line's (rho, z)."""
    pivot = c.link(bpy.data.objects.new(f"{prefix}Pivot", None))
    pivot.location = centre
    mats, local, traced = [], [], []
    for li, seed in enumerate(SEEDS):
        line = field_line(R_FIELD, seed * R_FIELD, R_FIELD / 250)
        line = line[:: max(1, len(line) // 160)]
        traced.append(line)
        mat = s.line_material(f"{prefix}{li}", color, 9.0, dashes=max(2, round(length(line) / 0.006)))
        mats.append(mat)
        for k, side in enumerate((1.0, -1.0)):
            pts = [(side * rho, 0.0, z) for rho, z in line]
            c.tube(f"{prefix}{li}{k}", pts, 0.00016, mat, sides=6).parent = pivot
            local.append([Vector(p) for p in pts])
    return pivot, mats, local, traced


def build(scene, cfg, t, frames):
    """Everything on the set, animated over the whole timeline; returns what the shots name, aim or measure."""
    col = cfg["colors"]
    cyan, orange = c.linear(col["secondary"]), c.linear(col["you"])
    spec = json.load(open(os.path.join(cfg["root"], "videos/temassiz-kart/spec.json"), encoding="utf8"))
    pos = next(layer for layer in spec["layers"] if layer.get("id") == "pos")
    regions = {r["id"]: r["points"] for r in pos["regions"]}
    paths = {p["id"]: p["points"] for p in pos["paths"]}
    ring_r = {k: max(abs(x) for x, _ in paths[k]) * U for k in ("rc1", "rc2", "rc3")}
    w = SimpleNamespace()

    def cut(key, xray, real, windows=None):
        """Key a value to its real-world look in the café shots (t.real) and back to the X-ray after each, as hard cuts:
        both keys of a cut fall between the motion blur's samples of the frames either side of it (shutter 0.35,
        centred)."""
        for a, b in windows or t.real:
            for f, v in ((a - 0.5, xray), (a - 0.3, real), (b - 0.5, real), (b - 0.3, xray)):
                key(f, v)

    def gap_keys(key, on, off, after=None):
        """Key a value down while the reader's field is off (the strip's gaps) and back; `after`: a flash on return."""
        for a, b in t.gaps:
            for f, v in ((a - 0.5, on), (a + 0.5, off), (b - 0.5, off), (b + 0.5, after if after is not None else on)):
                key(f, v)
            if after is not None:
                key(b + 7, on)

    def flow_local(points, z=0.0):
        """Flow (x right, y down, origin = card centre) → card-local metres (x right, y toward the device's top)."""
        return [(x * U, -y * U, z) for x, y in points]

    tap = Vector((0, Y_TAP - 0.012, Z_TOP + 0.012))
    reader = Vector((0, 0.005, Z_TOP + 0.004))
    screen_centre = Vector((0, -0.030, Z_TOP))
    coil_centre = Vector((0, Y_TAP, Z_COIL))
    between = Vector((0, Y_TAP, Z_COIL + 0.007))
    overview = Vector((0, 0.020, Z_COIL))
    card_at = Vector((0, Y_TAP, Z_READ))

    world = s.world(scene, os.path.join(cfg["assets"], "warm_bar", "warm_bar_2k.exr"), cfg.get("hdriRotation", 80), flat=c.shown(col["bgBottom"]))
    for f, flat, strength in ((0, 0.0, s.WORLD["strength"]), (t.dive + 5, 0.0, s.WORLD["strength"]), (t.dive + 32, 1.0, 1.0)):
        s.key_world(world, f, flat, strength)
    cut(lambda f, v: s.key_world(world, f, *v), (1.0, 1.0), (0.0, s.WORLD["strength"]), windows=t.real[:1])
    # The torch's low camera sees the stone at a graze, where it mirrors the room: at full strength it read pale grey.
    cut(lambda f, v: s.key_world(world, f, *v), (1.0, 1.0), (0.0, 0.08), windows=t.real[1:])

    counter = c.plane("counter", 2.4, 1.6, s.stone("counter", P["counter"]))
    counter.location = (0, 0.45, 0)

    # The terminal: satin plastic that turns to dark glass in the X-ray with its outline lit, so the coil inside is
    # seen to be the reader's (the card is pulled away from it before the coil is named).
    shells = []

    def shell(name, color, gloss, edge=0.6):
        mat = s.ghost(s.plastic(name, color, gloss=gloss, alpha=1.0), GHOST, strength=edge)
        shells.append(mat)
        return mat

    body = c.rounded_box("terminal", (0.090, 0.224, Z_TOP), 0.006, mat=shell("shell", P["device"], gloss=0.12))
    body.location = (0, 0.007, 0)
    pad_plate = c.extrude("readerPad", [(x, 0.0585 + y) for x, y, _ in c.rounded_rect(0.038, 0.052, 0.007)], Z_TOP - 0.0002, 0.0003, shell("readerPad", P["devicePad"], gloss=0.15, edge=0.3))
    c.curve("tapRing", [(0.020 * math.cos(a), Y_TAP + 0.020 * math.sin(a), Z_TOP + 0.0002) for a in (i * 2 * math.pi / 96 for i in range(97))], 0.0004, shell("tapRing", "#3B414B", gloss=0.2, edge=0.3))
    key_mat = shell("keys", P["deviceKey"], gloss=0.2, edge=0.3)
    for row in range(4):
        for k in range(3):
            key = c.rounded_box(f"key{row}{k}", (0.019, 0.0095, 0.003), 0.0016, segments=4, mat=key_mat)
            key.location = (-0.025 + k * 0.025, -0.063 - row * 0.0125, Z_TOP - 0.0006)
    for mat in shells:
        c.key_socket(mat, "alpha", t.dive + 3, 1.0)
        c.key_socket(mat, "alpha", t.dive + 20, 0.10)
        cut(lambda f, v: c.key_socket(mat, "alpha", f, v), 0.10, 1.0)
        # Brighter once the camera is in close on the coil, so the device's outline stays in the frame round it. From
        # low at the side the shell's top is seen edge on, and all of it would count as an edge.
        for f, v in (
            (t.dive + 3, 0.0), (t.dive + 20, 1.0), (t.alan, 1.0), (t.alan + 15, 2.2), (t.side, 2.2), (t.side + 20, 0.6),
            (t.soru + 10, 0.6), (t.soru + 40, 1.6), (t.fener - 0.5, 1.6), (t.fener - 0.3, 0.0),
            (t.kisma - 0.5, 0.0), (t.kisma - 0.3, 0.6), (t.okuma - 0.5, 0.6), (t.okuma - 0.3, 1.0),
        ):
            c.key_socket(mat, "ghost", f, v)
        cut(lambda f, v: c.key_socket(mat, "ghost", f, v), 2.2, 0.0, windows=t.real[:1])
    # The pad plate lies within 0.3 mm of the shell's top: both see-through, they drew a seam level with the frame
    # across the board under them, so the plate leaves the X-ray.
    c.key_socket(pad_plate.active_material, "alpha", t.dive + 20, 0.0)
    c.key_socket(pad_plate.active_material, "ghost", t.dive + 20, 0.0)
    for f, gone in ((t.dive + 19, False), (t.dive + 20, True), *((f, g) for a, b in t.real for f, g in ((a - 0.4, False), (b - 0.4, True)))):
        pad_plate.hide_render = gone
        pad_plate.keyframe_insert("hide_render", frame=f)

    green = c.linear(P["ok"])
    screen_mat = s.screen("screen")
    w.screen = c.plane("screen", 0.070, 0.040, screen_mat)
    w.screen.location = (0, -0.030, Z_TOP + 0.0003)
    # The approval stays on the screen in the hook's X-ray, dimmed: the screen, the pad and the coil belong to one device.
    for f, color, strength in ((0, c.linear(P["screen"]), 1.0), (t.contact + 3, c.linear(P["screen"]), 1.0), (t.approved, green, 2.2), (t.dive, green, 2.2), (t.dive + 12, c.linear(P["screen"]), 1.0)):
        c.key_socket(screen_mat, "emit", f, color, "Color")
        c.key_socket(screen_mat, "emit", f, strength, "Strength")

    # A generic payment prompt (no payment brand, no contactless mark), replaced by a check once the card is read.
    inter = c.font()
    ui_mat = s.emission("screenText", c.linear(P["screenText"]), 1.4)
    s.fade(ui_mat, ((t.contact + 2, 1.0), (t.contact + 5, 0.0)))
    # In the café again, the read is still to come: the terminal asks for the card.
    cut(lambda f, v: s.fade(ui_mat, ((f, v),)), 0.0, 1.0)
    amount = c.text("amount", "85,00 TL", 0.0102, inter, ui_mat, offset=0.00018)
    amount.location = (0, -0.0255, Z_TOP + 0.0005)
    prompt = c.text("prompt", "Kartı yaklaştırın", 0.0046, inter, ui_mat)
    prompt.location = (0, -0.0405, Z_TOP + 0.0005)
    check_mat = s.emission("check", c.linear("#FFFFFF"), 5.0, visible=0.0)
    c.curve("check", [(-0.012, -0.030, Z_TOP + 0.0008), (-0.003, -0.039, Z_TOP + 0.0008), (0.014, -0.020, Z_TOP + 0.0008)], 0.0016, check_mat)
    # From the cut to "alan" on, the read is shown slowed down, before the approval: the check and the status lights
    # are off (lit, they told of an approval during steps that come before it, and the frame's edge cut the check to a
    # lone bright bar).
    s.fade(check_mat, ((t.contact + 5, 0.0), (t.contact + 8, 1.0), (t.alan - 1, 1.0), (t.alan, 0.0)))
    for f, strength in ((t.dive, 5.0), (t.dive + 12, 2.0)):
        c.key_socket(check_mat, "emit", f, strength, "Strength")

    off = c.linear("#2A2F38")
    for i in range(4):
        mat = s.emission(f"led{i}", off, 0.3)
        led = c.rounded_box(f"led{i}", (0.006, 0.0022, 0.0012), 0.0008, segments=3, mat=mat)
        led.location = (-0.0165 + i * 0.011, 0.1085, Z_TOP - 0.0002)
        on = t.contact + 3 * i
        # Out in the dive: seen through the clearing card, lit ones read as on it.
        for f, color, strength in ((0, off, 0.3), (on, off, 0.3), (on + 2, green, 9.0), (t.dive, green, 9.0), (t.dive + 18, off, 0.3)):
            c.key_socket(mat, "emit", f, color, "Color")
            c.key_socket(mat, "emit", f, strength, "Strength")

    # The reader's circuit board under the coil: the coil's two ends go to a small reader chip, and a few traces from
    # the chip to the screen. Unbranded, no text.
    copper = s.metal("copper", "#C27A4A", rough=0.28)
    copper_bsdf = copper.node_tree.nodes.get("Principled BSDF")
    copper_bsdf.inputs["Emission Color"].default_value = cyan
    trace = s.metal("trace", "#B07A4E", rough=0.4)
    w.board = c.extrude("readerBoard", [(x, 0.036 + y) for x, y, _ in c.rounded_rect(0.037, 0.074, 0.004)], Z_BOARD - 0.0010, 0.0010, s.principled("board", c.linear(BOARD), rough=0.45, coat=0.25))
    r_in, r_out = ring_r["rc1"], ring_r["rc3"]
    chip_at = Vector((0.014, Y_TAP - r_out - 0.017, Z_BOARD))
    reader_chip = c.rounded_box("readerChip", (0.009, 0.009, 0.0012), 0.0004, segments=2, mat=s.principled("epoxy", c.linear("#17191D"), rough=0.35))
    reader_chip.location = chip_at
    z_trace = Z_BOARD + 0.0001
    c.curve("coilLeadOut", [(0, Y_TAP - r_out, Z_COIL), (0.006, Y_TAP - r_out - 0.006, z_trace), (chip_at.x - 0.0045, chip_at.y + 0.002, z_trace)], 0.0003, copper)
    c.curve("coilLeadIn", [(0, Y_TAP - r_in, Z_COIL), (0, Y_TAP - r_in, z_trace), (0.003, Y_TAP - r_out - 0.009, z_trace), (chip_at.x - 0.0045, chip_at.y - 0.002, z_trace)], 0.0003, copper)
    for i in range(4):
        x = chip_at.x - 0.003 + i * 0.002
        c.curve(f"screenTrace{i}", [(x, chip_at.y - 0.0045, z_trace), (x, -0.004, z_trace)], 0.00022, trace)
    spiral("coil", coil_centre, r_in, r_out, 3, 0.00032, copper)
    # The current in the coil shows as the copper lighting up once it is seen through the shell. Dimmer while the card
    # lies over it seen from above ("Kartının içinde"): as bright as the card's antenna, it read as on the card.
    for f, strength in ((0, 0.0), (t.dive + 15, 0.0), (t.dive + 33, 0.8), (t.card, 0.8), (t.card + 20, 0.3), (t.side, 0.3), (t.side + 30, 0.8)):
        c.key(copper_bsdf.inputs["Emission Strength"], "default_value", f, strength)
    gap_keys(lambda f, v: c.key(copper_bsdf.inputs["Emission Strength"], "default_value", f, v), 0.8, 0.08)
    w.coil_ring = [Vector((r_out * math.sin(a), Y_TAP + r_out * math.cos(a), Z_COIL)) for a in (i * 2 * math.pi / 72 for i in range(72))]

    # The field: in the X-ray of the hook; gone while the coil is named (A); grown again out of the coil from "Bobin" to
    # "alan" (B1); one way until its direction is said to change, then back and forth (B2 on), each turn flashing
    # while that is said.
    w.field_pivot, w.field_mats, w.field_local, traced = field("field", coil_centre, cyan)
    for mat in w.field_mats:
        # Faint and even in the chip's close-up: out of focus in front of it, full lines and their moving marks smear
        # into bright blobs.
        s.fade(mat, ((t.dive + 8, 0.0), (t.dive + 16, 1.0), (t.alan + 2, 1.0), (t.alan + 18, 0.0), (t.grow[0] - 1, 0.0), (t.grow[0], 1.0), (t.cip - 1, 1.0), (t.cip, 0.3), (t.soru, 0.3), (t.soru + 24, 1.0)))
        cut(lambda f, v: s.fade(mat, ((f, v),)), 1.0, 0.0)
        gap_keys(lambda f, v: s.fade(mat, ((f, v),)), 1.0, DIM)
        # From "telde" the current takes the movement over: the field glows evenly and only the antenna's marks run
        # (marks running on both read as two currents, the field's as beads).
        for f, v in ((t.current, 1.0), (t.current + 8, 0.0)):
            c.key_socket(mat, "marks", f, v)
        for f, v in ((t.alan + 18, 1.0), (t.alan + 19, 0.0), (t.grow[0], 0.0), (t.grow[1], 1.0)):
            c.key_socket(mat, "grow", f, v)
        c.key_socket(mat, "boost", t.flip, 1.0)
        for f in range(t.flip + TURN, t.card, TURN):
            for df, v in ((-1, 1.0), (0, 2.0), (6, 1.0)):
                c.key_socket(mat, "boost", f + df, v)
        phase = s.flow(mat, t.dive + 6, t.flip, 0.7)
        s.flow(mat, t.flip, t.end, 1.4, turn=TURN, phase=phase)

    # Where the lines pass through the card at reading height, a point lights up on it ("geçince"): rising ones inside
    # the antenna, returning ones further out. Only those on the card; out in the chip's close-up, where they are blobs.
    pierce_mat = s.emission("pierce", cyan, 8.0, visible=0.0)
    s.fade(pierce_mat, ((t.pierce - 3, 0.0), (t.pierce + 1, 1.0), (t.cip - 1, 1.0), (t.cip, 0.0)))
    for f, strength in ((t.pierce, 22.0), (t.pierce + 14, 8.0)):
        c.key_socket(pierce_mat, "emit", f, strength, "Strength")
    c.linear_keys(pierce_mat.node_tree)
    for li, line in enumerate(traced):
        for ci, rho in enumerate(crossings(line, Z_READ - Z_COIL)):
            if rho > 0.040:
                continue
            for k, side in enumerate((1.0, -1.0)):
                p = dot(f"pierce{li}{ci}{k}", 0.0007, pierce_mat)
                p.location = (side * rho, 0.0, Z_READ - Z_COIL)
                p.parent = w.field_pivot

    # The card is plastic: lit, never self-lit. Pearl white with a faint printed line pattern; no brand, no logo.
    card_mat = s.plastic("card", P["card"], gloss=0.6, lines=(P["cardLines"], 38.0), alpha=1.0)
    w.card = card = c.extrude("card", flow_local(regions["card"]), -CARD_T / 2, CARD_T, card_mat)
    chip_pts = flow_local(regions["chip"])
    xs, ys = [p[0] for p in chip_pts], [p[1] for p in chip_pts]
    cx, cy, hw, hh = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    chip_mat = s.metal("chip", P["chip"], rough=0.22, alpha=1.0)
    chip_bsdf = chip_mat.node_tree.nodes.get("Principled BSDF")
    w.chip =c.extrude("chip", chip_pts, CARD_T / 2 - 0.00005, 0.00012, chip_mat)
    w.chip.parent = card
    seam_mat = s.principled("seam", (0.05, 0.045, 0.035, 1), rough=0.6, alpha=1.0)
    zs = CARD_T / 2 + 0.0001
    for a, b in (((cx - hw * 0.8, cy), (cx + hw * 0.8, cy)), ((cx - hw * 0.33, cy - hh * 0.8), (cx - hw * 0.33, cy + hh * 0.8)), ((cx + hw * 0.33, cy - hh * 0.8), (cx + hw * 0.33, cy + hh * 0.8))):
        c.curve("chipSeam", [(a[0], a[1], zs), (b[0], b[1], zs)], 0.00008, seam_mat).parent = card
    w.chip_world = Vector((cx, Y_TAP + cy, Z_READ + CARD_T / 2))

    # The antenna (the viewer's orange, an accent): lit in the X-ray; a light runs round its turns with "kenarı
    # boyunca"; from "telde" a current runs in it back and forth with the field.
    w.antenna_local, antenna_mats = [], []
    for pid in ("cc1", "cc2", "cc3", "leadL", "leadR"):
        pts = flow_local(paths[pid])
        closed = pid.startswith("cc")
        loop = pts + pts[:1] if closed else pts
        mat = s.line_material(f"antenna_{pid}", orange, 3.0, dashes=max(1, round(length(loop) / 0.010)), base=0.35, marks=0.0)
        antenna_mats.append(mat)
        c.tube(f"antenna_{pid}", pts, 0.00018, mat, sides=6, closed=closed).parent = card
        w.antenna_local.append([Vector(p) for p in loop])
    for mat in antenna_mats:
        # Back with the X-ray at halka: the cut out of the café shows the rings inside the card.
        s.fade(mat, ((t.dive + 16, 0.0), (t.dive + 30, 0.75), (t.alan + 6, 0.75), (t.alan + 30, 0.0), (t.halka - 0.5, 0.0), (t.halka - 0.3, 0.8)))
        cut(lambda f, v: s.fade(mat, ((f, v),)), 0.8, 0.0, windows=t.real[1:])
        for f, v in ((t.sweep - 1, -0.1), (t.sweep + 30, 1.1), (t.sweep + 31, -1.0)):
            c.key_socket(mat, "sweep", f, v)
        for f, v in ((t.current, 0.0), (t.current + 8, 1.0)):
            c.key_socket(mat, "marks", f, v)
        s.flow(mat, t.flip, t.end, 1.4, turn=TURN)
        # No field, no current: the antenna goes dark with every gap.
        gap_keys(lambda f, v: c.key_socket(mat, "boost", f, v), 1.0, 0.12)
    edge_mat = s.emission("cardEdge", c.linear("#FFFFFF"), 0.5, visible=0.0)
    s.fade(edge_mat, ((t.dive + 18, 0.0), (t.dive + 34, 1.0), (t.alan + 6, 1.0), (t.alan + 30, 0.0), (t.halka - 0.5, 0.0), (t.halka - 0.3, 0.6)))
    cut(lambda f, v: s.fade(edge_mat, ((f, v),)), 0.6, 0.0, windows=t.real[1:])
    c.curve("cardEdge", flow_local(regions["card"]), 0.00012, edge_mat, closed=True).parent = card

    # Held in a hand: it comes in tilted (starting high enough that its corner clears the status lights), taps the
    # reader and rests on it until the check, then is pulled back a little. In the X-ray it hovers level over the coil;
    # while the coil is named it lifts off it and fades; it comes back down through the field to reading height.
    lifted = ((0.004, Y_TAP + 0.006, Z_TOUCH + 0.011), (7, 2, -3))
    for f, loc, rot in (
        (0, (0.022, Y_TAP + 0.020, Z_TOP + 0.055), (28, 8, -14)),
        (68, (0.010, Y_TAP + 0.010, Z_TOP + 0.024), (14, 4, -7)),
        (t.contact - 8, (0.002, Y_TAP + 0.002, Z_TOP + 0.006), (3, 1, -1.5)),
        (t.contact, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
        (t.contact + 10, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
        (t.contact + 26, *lifted),
        (t.dive + 4, *lifted),
        (t.hover, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
        (t.alan + 4, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
        (t.alan + 34, (0, Y_TAP + 0.040, Z_HOVER + 0.030), (-8, 0, 0)),
        (t.card, (0, Y_TAP + 0.008, Z_READ + 0.034), (0, 0, 0)),
        (t.card + 34, (0, Y_TAP, Z_READ), (0, 0, 0)),
        (t.end, (0, Y_TAP, Z_READ), (0, 0, 0)),
    ):
        card.location = loc
        card.rotation_euler = Euler([math.radians(v) for v in rot])
        card.keyframe_insert("location", frame=f)
        card.keyframe_insert("rotation_euler", frame=f)
    # A hand is never still: slow noise on every channel while the card is held in the air, none while it rests. In the
    # café shot it starts and stops with the cuts.
    for fc in c.fcurves(card):
        rotation = fc.data_path == "rotation_euler"
        for i, (start, end) in enumerate(((0, t.contact - 2), (t.contact + 12, t.dive + 8), (t.ortam - 0.4, t.halka - 0.4))):
            n = fc.modifiers.new("NOISE")
            n.scale = 34.0
            n.strength = 0.045 if rotation else 0.0014
            n.phase = 7.0 * fc.array_index + 31.0 * i + (13.0 if rotation else 0.0)
            n.use_restricted_range = True
            n.frame_start, n.frame_end = start, end
            n.blend_in, n.blend_out = ((0, 6), (8, 8), (0, 0))[i]
    # A faint pane in the X-ray, so the coil and the field are seen through it, a layer apart.
    # Fainter in the chip's close-up, where the label and the caption sit on it.
    # The real card again in the café shot, opaque and printed, then the pane over the coil from halka on.
    for f, a in (
        (t.dive + 6, 1.0), (t.dive + 24, 0.25), (t.alan + 6, 0.25), (t.alan + 30, 0.0), (t.ortam - 0.5, 0.0), (t.ortam - 0.3, 1.0),
        (t.halka - 0.5, 1.0), (t.halka - 0.3, 0.25), (t.cip - 1, 0.25), (t.cip, 0.2), (t.soru, 0.2), (t.soru + 20, 0.25),
    ):
        c.key_socket(card_mat, "alpha", f, a)
    cut(lambda f, v: c.key_socket(card_mat, "alpha", f, v), 0.25, 1.0, windows=t.real[1:])
    # Dithered, the see-through pane drew light bands with edges level with the frame, stepping with the depth of what
    # lay under it (not lights, shadows, raytracing or fast GI); blended draws none. The opaque card of the hook and of
    # the café shot stays dithered: blended writes no depth, and its out-of-focus edges would blur by the far
    # background's. Read with the subframe, for the motion blur's samples either side of a cut.
    def card_method(scene, *_):
        now = scene.frame_current + scene.frame_subframe
        real = now < t.dive + 6 or any(a - 0.4 <= now < b - 0.4 for a, b in t.real)
        card_mat.surface_render_method = "DITHERED" if real else "BLENDED"

    card_mat.use_transparency_overlap = False
    bpy.app.handlers.frame_change_pre.append(card_method)
    # The pane is plain and matte: close up the printed lines read as corrugation.
    lines_b = c.socket(card_mat.node_tree.nodes["lines"], "B", "RGBA")

    def key_lines(f, col):
        lines_b.default_value = col
        lines_b.keyframe_insert("default_value", frame=f)

    for f, col in ((t.dive + 6, c.linear(P["cardLines"])), (t.dive + 24, c.linear(P["card"]))):
        key_lines(f, col)
    cut(key_lines, c.linear(P["card"]), c.linear(P["cardLines"]))
    for f, rough, coat in ((t.dive + 6, 0.348, 0.33), (t.dive + 24, 0.75, 0.0)):
        c.key_socket(card_mat, "Principled BSDF", f, rough, "Roughness")
        c.key_socket(card_mat, "Principled BSDF", f, coat, "Coat Weight")
    cut(lambda f, v: c.key_socket(card_mat, "Principled BSDF", f, v, "Roughness"), 0.75, 0.348)
    cut(lambda f, v: c.key_socket(card_mat, "Principled BSDF", f, v, "Coat Weight"), 0.0, 0.33)
    for mat in (chip_mat, seam_mat):
        for f, a in ((t.alan + 6, 1.0), (t.alan + 30, 0.0), (t.ortam - 0.5, 0.0), (t.ortam - 0.3, 1.0)):
            c.key_socket(mat, "alpha", f, a)
    # The chip wakes with the current: its contacts glow warm gold, then breathe (brighter washed it to cream).
    chip_bsdf.inputs["Emission Color"].default_value = c.linear("#FFC47A")
    wake = [(0, 0.0), (t.wake[0], 0.0), (t.wake[1], 1.4)]
    f, high = t.wake[1], False
    while f + 12 < t.soru:
        f += 12
        wake.append((f, 1.4 if high else 0.7))
        high = not high
    # Awake, it listens: dark with the field in every gap, and a flash as the field comes back (it has read the gap).
    wake.append((t.soru + 6, 1.0))
    for f, v in wake:
        c.key(chip_bsdf.inputs["Emission Strength"], "default_value", f, v)
    gap_keys(lambda f, v: c.key(chip_bsdf.inputs["Emission Strength"], "default_value", f, v), 1.0, 0.2, after=2.8)

    if frames[0] <= t.dive + 20:
        outline = flow_local(regions["card"])
        footprint = (max(p[0] for p in outline) - min(p[0] for p in outline), max(p[1] for p in outline) - min(p[1] for p in outline))
        # Leaning toward the camera, as from the rim light behind the card: on the cover it lies on the reader in front.
        s.contact_shadow("cardShadow", card, footprint, Z_TOP + 0.00025, frames, reach=0.13, clip=(0.0, 0.007, 0.044, 0.111), fade_out=(t.dive + 3, t.dive + 20), lean=(-0.2, -0.55))

    # Half light in the X-ray, so the copper and the card pane still read as things.
    for light in s.three_point(tap, ground=[counter]).values():
        full = light.energy
        for f, e in ((0, full), (t.dive + 6, full), (t.dive + 26, full * 0.5)):
            c.key(light, "energy", f, e)
        cut(lambda f, v: c.key(light, "energy", f, v), full * 0.5, full)

    def swing(f0, f1, a, b, around, aim, lens, steps=4):
        """Keys along the orbit from a = (dist, az, el) to b. Keyed at its ends only, a wide turn cut the chord and the
        interpolated aim drifted off the subject (at 14.0 s the coil sat on the frame's edge)."""
        return [(f0 + (f1 - f0) * i / steps, s.orbit(*(x + (y - x) * i / steps for x, y in zip(a, b)), around), aim, lens) for i in range(steps + 1)]

    # Focus tells the story: the card coming in, the screen at the tap (the check sharp), then the coil, then the card.
    w.cam, focus = s.camera(scene, "cam")
    for f, loc, target, lens in (
        (0, s.orbit(0.400, 20, 20, tap), tap, "hero"),
        (80, s.orbit(0.360, 15, 24, tap), tap, "hero"),
        (t.contact - 6, s.orbit(0.340, 14, 27, reader), reader, "hero"),
        (t.dive, s.orbit(0.310, 10, 36, reader), reader, "hero"),
        (t.dive + 15, s.orbit(0.400, 20, 40, between), between, (60, 5.6)),
        (t.hover, s.orbit(0.450, 26, 37, between), between, (70, 7.0)),
        # A: back and to the right, the screen, the pad and the coil in one frame.
        # High enough that the counter, not the cup, is behind the terminal.
        (t.alan + 30, s.orbit(0.460, 42, 40, overview), overview, (60, 8.0)),
        (t.grow[0] - 6, s.orbit(0.450, 46, 39, overview), overview, (60, 8.0)),
        # B: in on the coil, low enough that the field's loops stand up, far enough that the grown field fits the width.
        # Moving all the time (held, it was one frame for six seconds): down and in while the field grows, then round
        # the coil to its right while its direction turns. Not to its left: near az -19, el 21 the shell's top glass
        # mirrors the rim light and turned into a white sheet under the field.
        (t.grow[0] + 14, s.orbit(0.420, 44, 36, coil_centre), coil_centre, (70, 8.0)),
        *swing(t.grow[1], t.card, (0.400, 40, 28), (0.400, 96, 22), coil_centre, coil_centre, (70, 8.0)),
        # C: from above, going round the card over the field toward its side and down (held still, the card was one
        # frame for four seconds; a small turn read as the same frame). Aimed 8 mm short of it, so the card sits above
        # the caption (its near corner put the unspoken grey words on light plastic); far enough back that the card's
        # diagonal fits the width as the camera turns.
        *swing(t.halka, t.side, (0.420, -35, 68), (0.360, 45, 40), card_at, card_at + Vector((0, -0.008, 0)), (70, 8.0)),
        # D: low at the side, the card a thin sheet the lines cross. Far enough back that the card's ends and the outer
        # lines stay in the frame, and high enough that the board and the shell fill the frame behind them.
        (t.side + 32, s.orbit(0.440, 72, 18, card_at + Vector((0, 0, 0.004))), card_at + Vector((0, 0, 0.004)), (70, 8.0)),
        (t.sarj - 1, s.orbit(0.430, 77, 16, card_at + Vector((0, 0, 0.004))), card_at + Vector((0, 0, 0.004)), (70, 8.0)),
    ):
        s.key_camera(w.cam, f, loc, target, lens)
    chip_focus = c.link(bpy.data.objects.new("chipFocus", None))
    chip_focus.parent = card
    chip_focus.location = (cx, cy, CARD_T / 2)
    follow = focus.constraints.new("COPY_LOCATION")
    follow.target = chip_focus
    for f, on_card in ((0, 1.0), (t.contact, 1.0), (t.contact + 8, 0.0)):
        c.key(follow, "influence", f, on_card)
    for f, where in ((0, screen_centre), (t.dive, screen_centre), (t.dive + 15, coil_centre), (t.card, coil_centre), (t.card + 30, card_at)):
        c.key(focus, "location", f, where)

    # ortam: the hook's café from further back, the card coming down to the reader; the lamp and the cup stay where the
    # hook put them. Focus on the card.
    w.cam_o, focus_o = s.camera(scene, "camO")
    look = Vector((0, 0.030, Z_TOP + 0.014))
    for f, loc in ((t.ortam, s.orbit(0.620, 24, 21, look)), (t.halka - 1, s.orbit(0.560, 19, 23, look))):
        s.key_camera(w.cam_o, f, loc, look, "hero")
    focus_o.constraints.new("COPY_LOCATION").target = chip_focus

    # The gold chip would mirror the dark set as black: a light only the chip sees, aimed by the shot for its camera.
    w.kick = s.kicker("chipKick", [w.chip])
    for f, e in ((0, 0.2), (t.contact + 2, 0.2), (t.contact + 8, 0.03), (t.dive + 12, 0.03), (t.hover, 0.3), (t.cip, 0.3), (t.cip + 1, 0.6)):
        c.key(w.kick.data, "energy", f, e)

    # Props in screen space, for the camera's whole move: a dark stoneware cup where the café's background was, and a
    # warm lamp behind it against the cool foreground, left of the title boxes.
    porcelain = s.ceramic("stoneware", P["stoneware"], gloss=0.1)
    cup_at = c.ray_point(scene, w.cam, 20, 700, frame=60, z=0.0)
    saucer = c.lathe("saucer", [(0.0, 0.0), (0.048, 0.0), (0.070, 0.008), (0.074, 0.011), (0.070, 0.011), (0.050, 0.004), (0.0, 0.004)], mat=porcelain)
    cup = c.lathe("cup", [(0.0, 0.004), (0.028, 0.004), (0.036, 0.012), (0.042, 0.060), (0.043, 0.075), (0.040, 0.075), (0.039, 0.062), (0.033, 0.014), (0.0, 0.012)], mat=porcelain)
    handle = c.curve("cupHandle", [(0.040 + 0.016 * math.sin(math.pi * j / 16), 0.0, 0.040 + 0.017 * math.cos(math.pi * j / 16)) for j in range(17)], 0.0042, porcelain)
    for o in (saucer, cup, handle):
        o.location = cup_at
        o.rotation_euler = (0, 0, math.radians(200))
    # Seen from the café shot's camera the lamp stands right behind the cup, its shade sitting in it: for that shot only
    # the cup goes behind the terminal's right.
    cup_away = c.ray_point(scene, w.cam_o, 820, 640, frame=(t.ortam + t.halka) // 2, z=0.0)
    for o in (saucer, cup, handle):
        cut(lambda f, v: c.key(o, "location", f, v), cup_at.copy(), cup_away)
    shade = s.table_lamp("lamp", c.ray_point(scene, w.cam, 130, 700, frame=0, z=0.0), glow=3.5, lit=[counter, cup, saucer, handle])
    # Dimmed with the room in the X-ray: a bright disc behind the titles and labels would outshine the field.
    for f, g in ((t.dive + 5, 3.5), (t.dive + 32, 0.7)):
        c.key_socket(shade.active_material, "emit", f, g, "Strength")
    cut(lambda f, v: c.key_socket(shade.active_material, "emit", f, v, "Strength"), 0.7, 3.5)

    # fener: an unbranded torch lying on the counter, flashing short and long (t.morse); its beam a pool of light on
    # the stone in front of it. It lies where no other shot's camera sees it (TORCH); its own camera looks at it with
    # the lamp behind, off to one side, its head turned partly toward the camera so the lens is seen to light.
    lamp_base = Vector((shade.location.x, shade.location.y, 0.0))
    away = (Vector((TORCH.x, TORCH.y, 0.0)) - lamp_base).normalized()
    look_az = math.degrees(math.atan2(away.x, -away.y))
    w.torch, lens_mat, beam = torch(TORCH, look_az - 90 + 64)
    torch_mid = w.torch.matrix_world @ Vector((0, 0, 0.070))
    for a, b in t.morse:
        for f, k in ((a - 0.5, 0.0), (a + 0.5, 1.0), (b - 0.5, 1.0), (b + 0.5, 0.0)):
            c.key_socket(lens_mat, "emit", f, 0.05 + 24.0 * k, "Strength")
            c.key(beam, "energy", f, 1.6 * k)
    # Low key and fill, as in the café shot: at 0.55 they lit the stone pale grey, a studio rather than the warm room;
    # the warm light is the beam's pool and the lamp behind. The rim keeps the torch's outline.
    for name, light in s.three_point(torch_mid, ground=[counter]).items():
        full = light.energy * {"key": 0.25, "fill": 0.10}.get(name, 0.55)
        for f, e in ((0, 0.0), (t.fener - 1, 0.0), (t.fener, full), (t.kisma - 1, full), (t.kisma, 0.0)):
            c.key(light, "energy", f, e)
    w.cam_h, focus_h = s.camera(scene, "camH")
    # Not lower: grazing, the stone mirrored the room pale grey.
    for f, dist, az, el in ((t.fener, 0.350, look_az + 16, 20), (t.kisma - 1, 0.320, look_az + 22, 23)):
        s.key_camera(w.cam_h, f, s.orbit(dist, az, el, torch_mid), torch_mid, "hero")
        c.key(w.cam_h.data, "shift_y", f, -0.06)
    focus_h.location = w.torch.matrix_world @ Vector((0, 0, 0.120))

    # Wireless charging: an unbranded phone lying on a round fabric pad (no logo, no magnet ring), seen in the same
    # X-ray: the pad's coil sends the same field, the phone's coil under its back picks it up, a current runs in it and
    # a plain battery icon on the screen fills.
    pad_mat = s.ghost(s.plastic("padFabric", "#3A3F47", gloss=0.0, alpha=0.18), GHOST, strength=0.6)
    pad_mat.node_tree.nodes["ghost"].outputs[0].default_value = 1.0
    w.pad = c.lathe("pad", [(0.0, 0.0), (0.044, 0.0), (0.046, 0.002), (0.046, 0.007), (0.044, PAD_TOP), (0.0, PAD_TOP)], segments=64, mat=pad_mat)
    w.pad.location = PAD_C
    pad_copper = s.metal("padCopper", "#C27A4A", rough=0.28)
    pad_bsdf = pad_copper.node_tree.nodes.get("Principled BSDF")
    pad_bsdf.inputs["Emission Color"].default_value = cyan
    pad_bsdf.inputs["Emission Strength"].default_value = 0.8
    pad_coil_c = PAD_C + Vector((0, 0, 0.0055))
    spiral("padCoil", pad_coil_c, 0.008, 0.020, 5, 0.00032, pad_copper)
    w.pad_coil_ring = [pad_coil_c + Vector((0.020 * math.sin(a), 0.020 * math.cos(a), 0)) for a in (i * 2 * math.pi / 72 for i in range(72))]
    w.pad_pivot, pad_field_mats, w.pad_local, _ = field("padField", pad_coil_c, cyan)
    for mat in pad_field_mats:
        # Only while filmed: the low kisma camera saw its far rings in the top corner.
        s.fade(mat, ((0, 0.0), (t.sarj - 0.5, 0.0), (t.sarj - 0.3, 1.0), (t.cip - 0.5, 1.0), (t.cip - 0.3, 0.0)))
        # An even glow, as the card's field once its current runs: the moving marks are the phone coil's current.
        mat.node_tree.nodes["marks"].outputs[0].default_value = 0.0

    phone_mat = s.ghost(s.metal("phoneFrame", "#7D848E", rough=0.35, alpha=0.16), GHOST, strength=0.7)
    phone_mat.node_tree.nodes["ghost"].outputs[0].default_value = 1.0
    # Lying with its long side away from the side camera, so the battery icon stands upright in the frame. Its parts say
    # phone without a brand: a lit display with rounded corners, a punch-hole camera and an earpiece slit, buttons on
    # the side toward the camera and, under it, a camera bump. The bump shows only while the camera is low at the side:
    # seen from above through the body, its lenses sat by the front camera and the phone read as lying face down.
    w.phone = c.rounded_box("phone", (0.072, 0.150, 0.008), 0.004, mat=phone_mat)
    w.phone.location = PAD_C + Vector((0, 0, PAD_TOP))
    w.phone.rotation_euler = (0, 0, math.radians(90))
    turn = Euler((0, 0, math.radians(90))).to_matrix()

    def on_phone(x, y, z):
        """Phone-local (x across, y toward its top, z up from its back) → world."""
        return PAD_C + turn @ Vector((x, y, 0)) + Vector((0, 0, PAD_TOP + z))

    # Lit, not a dark pane (dark, the battery icon read as hanging in the air); clear enough that the coils show.
    glass = c.plane("phoneScreen", 0.064, 0.140, s.emission("phoneScreen", c.linear("#1C2C44"), 1.0, visible=0.55))
    glass.location = on_phone(0, 0, 0.0081)
    glass.rotation_euler = (0, 0, math.radians(90))
    trim = s.emission("phoneTrim", c.linear(GHOST), 0.8)
    rim = [on_phone(x, y, 0.0082) for x, y, _ in c.rounded_rect(0.032, 0.070, 0.005)]
    c.curve("phoneDisplay", rim + rim[:1], 0.00022, trim)
    c.curve("phoneEarpiece", [on_phone(-0.006, 0.0725, 0.0082), on_phone(0.006, 0.0725, 0.0082)], 0.00035, trim)
    hole = c.lathe("phoneFrontCamera", [(0.0, 0.0), (0.0016, 0.0), (0.0016, 0.0002), (0.0, 0.0002)], segments=24, mat=s.principled("lensGlass", c.linear("#05070A"), rough=0.15))
    hole.location = on_phone(0, 0.064, 0.0081)
    c.curve("phoneCamera", [on_phone(0.0019 * math.cos(a), 0.064 + 0.0019 * math.sin(a), 0.0084) for a in (i * 2 * math.pi / 32 for i in range(33))], 0.00025, trim)
    for i, (y, size) in enumerate(((0.030, 0.022), (0.002, 0.012))):
        button = c.rounded_box(f"phoneButton{i}", (0.0014, size, 0.0030), 0.0006, segments=3, mat=phone_mat)
        button.location = on_phone(-0.0362, y, 0.0025)
        button.rotation_euler = (0, 0, math.radians(90))
    bump = c.rounded_box("phoneCameraBump", (0.022, 0.022, 0.0016), 0.005, mat=phone_mat)
    bump_at = (0.024, 0.058)
    bump.location = on_phone(*bump_at, -0.0016)
    bump.rotation_euler = (0, 0, math.radians(90))
    bump_trim = s.emission("phoneBumpTrim", c.linear(GHOST), 0.8)
    rising = (t.sarj + 14, t.sarj + 22)
    s.fade(bump_trim, ((rising[0], 1.0), (rising[1], 0.0)))
    for f, gone in ((rising[1] - 1, False), (rising[1], True)):
        bump.hide_render = gone
        bump.keyframe_insert("hide_render", frame=f)
    for i, dy in enumerate((0.0055, -0.0055)):
        lens_ring = [on_phone(bump_at[0] + 0.0038 * math.cos(a), bump_at[1] + dy + 0.0038 * math.sin(a), -0.0017) for a in (k * 2 * math.pi / 32 for k in range(33))]
        c.curve(f"phoneLens{i}", lens_ring, 0.0003, bump_trim)
    # Thin and flat, the bump's own edge does not light up through the body: drawn, so the lenses sit in it.
    bump_rim = [on_phone(bump_at[0] + x, bump_at[1] + y, -0.0017) for x, y, _ in c.rounded_rect(0.011, 0.011, 0.005)]
    c.curve("phoneCameraBumpRim", bump_rim + bump_rim[:1], 0.00025, bump_trim)
    phone_coil_c = PAD_C + Vector((0, 0, PAD_TOP + 0.0012))
    current = s.line_material("phoneCoil", orange, 3.0, dashes=24, base=0.35, marks=1.0, visible=1.0)
    # The phone's coil is drawn as its current: a lit wire, the copper under it would not show.
    c.tube("phoneCoil", spiral_points(phone_coil_c, 0.006, 0.016, 6), 0.0003, current, sides=6, closed=False)
    s.flow(current, t.flip, t.end, 1.4, turn=TURN)
    w.phone_coil_ring = [phone_coil_c + Vector((0.016 * math.sin(a), 0.016 * math.cos(a), 0)) for a in (i * 2 * math.pi / 72 for i in range(72))]
    # On the display toward its top, clear of the coils under it; dimmer than a status light, it is part of the screen.
    icon = on_phone(0, 0.040, 0.0085)
    icon_mat = s.emission("battery", c.linear("#E8EEF5"), 1.0)
    # Its top (the cap) toward the phone's top.
    outline_pts = [Vector(p) for p in c.rounded_rect(0.0065, 0.012, 0.0018)]
    outline_pts.append(outline_pts[0])
    c.curve("batteryOutline", [icon + turn @ p for p in outline_pts], 0.00045, icon_mat)
    c.curve("batteryCap", [icon + turn @ Vector(p) for p in ((-0.0025, 0.0133, 0), (0.0025, 0.0133, 0))], 0.0008, icon_mat)
    fill_mesh = bpy.data.meshes.new("batteryFill")
    fill_mesh.from_pydata([(-0.0047, 0, 0), (0.0047, 0, 0), (0.0047, 0.0212, 0), (-0.0047, 0.0212, 0)], [], [(0, 1, 2, 3)])
    fill = c.link(bpy.data.objects.new("batteryFill", fill_mesh))
    fill_mesh.materials.append(s.emission("batteryFill", green, 1.4))
    fill.location = icon + turn @ Vector((0, -0.0106, -0.0001))
    fill.rotation_euler = (0, 0, math.radians(90))
    for f, k in ((t.charge[0], 0.25), (t.charge[1], 0.9)):
        fill.scale = (1.0, k, 1.0)
        fill.keyframe_insert("scale", index=1, frame=f)

    # The pad has its own light rig, on only while it is filmed.
    for light in s.three_point(PAD_C + Vector((0, 0, 0.012)), ground=[counter]).values():
        full = light.energy * 0.5
        for f, e in ((0, 0.0), (t.sarj - 1, 0.0), (t.sarj, full), (t.cip - 1, full), (t.cip, 0.0)):
            c.key(light, "energy", f, e)

    # sarj: cut from D on the same coil position (the pad's coil where the reader's was, the phone where the card was),
    # then up, so the battery icon shows.
    phone_c = PAD_C + Vector((0, 0, PAD_TOP + 0.004))
    offset = pad_coil_c - coil_centre
    w.cam_e, focus_e = s.camera(scene, "camE")
    d_end = card_at + offset + Vector((0, 0, 0.004))
    for f, loc, target, lens in (
        (t.sarj, s.orbit(0.430, 77, 16, d_end), d_end, (70, 8.0)),
        # High enough that the phone fills the frame's height, not a sliver under empty counter.
        (t.sarj + 30, s.orbit(0.320, 62, 44, phone_c), phone_c, (70, 8.0)),
        (t.cip - 1, s.orbit(0.310, 58, 45, phone_c), phone_c, (70, 8.0)),
    ):
        s.key_camera(w.cam_e, f, loc, target, lens)
    focus_e.location = phone_c

    # cip: the chip close up as it wakes. soru: the same camera draws back without a cut to the card over the coil and
    # the whole field, which goes dark as the reader asks. From soru on a strip covers the frame from 1050 px down: the
    # lens shifts so the subject sits above it.
    w.cam_f, focus_f = s.camera(scene, "camF")
    asks = Vector((0, Y_TAP, Z_COIL + 0.004))
    for f, loc, target, lens in (
        # f/9: at 18 cm a wider aperture smears the field lines under the card into blobs.
        (t.cip, s.orbit(0.210, 24, 50, w.chip_world), w.chip_world, (100, 9.0)),
        (t.soru - 1, s.orbit(0.180, 18, 52, w.chip_world), w.chip_world, (100, 9.0)),
        # Out until the whole field fits: at 36 cm its outer loops touched the frame's sides.
        (t.soru + 48, s.orbit(0.420, 30, 38, asks), asks, (70, 8.0)),
        (t.fener - 1, s.orbit(0.430, 40, 33, asks), asks, (70, 8.0)),
    ):
        s.key_camera(w.cam_f, f, loc, target, lens)
    for f, v in ((t.soru - 1, 0.0), (t.soru + 48, -0.07)):
        c.key(w.cam_f.data, "shift_y", f, v)
    for f, where in ((t.soru - 1, w.chip_world), (t.soru + 40, card_at)):
        c.key(focus_f, "location", f, where)

    # kisma: back in the X-ray from low at the coil's other side, sliding round it while the field goes dark twice.
    w.cam_k, focus_k = s.camera(scene, "camK")
    lit = Vector((0, Y_TAP, Z_COIL + 0.009))
    for f, az, el in ((t.kisma, -64, 20), (t.okuma - 1, -44, 23)):
        s.key_camera(w.cam_k, f, s.orbit(0.420, az, el, lit), lit, (70, 8.0))
        c.key(w.cam_k.data, "shift_y", f, -0.07)
    focus_k.location = card_at

    # okuma: in on the card's antenna and chip, which read the gaps: the current stops, the chip flashes as it returns.
    # The whole card above the strip: closer, its lower antenna and the coil went under the strip's panel.
    w.cam_l, focus_l = s.camera(scene, "camL")
    reads = w.chip_world.lerp(card_at, 0.7)
    for f, dist, az, el in ((t.okuma, 0.440, 30, 34), (t.end, 0.390, 18, 38)):
        s.key_camera(w.cam_l, f, s.orbit(dist, az, el, reads), reads, (85, 8.0))
        c.key(w.cam_l.data, "shift_y", f, -0.16)
    focus_l.location = w.chip_world

    w.body = body
    return w


def shoot(shot):
    """Build the set and render one shot: its frames, its camera, its boxes for qa and the label leaders."""
    cfg = c.read_config()
    t = timeline(cfg)
    frames = tuple(cfg["frames"]) if cfg["frames"] else t.shots[shot]
    scene = c.reset_scene()
    c.setup_render(scene, cfg, samples=64)
    scene.frame_start, scene.frame_end = frames
    s.glow(scene)
    w = build(scene, cfg, t, frames)
    cam = {"kanca": w.cam, "alan": w.cam, "ortam": w.cam_o, "halka": w.cam, "sarj": w.cam_e, "cip": w.cam_f, "soru": w.cam_f, "fener": w.cam_h, "kisma": w.cam_k, "okuma": w.cam_l}[shot]
    scene.camera = cam
    s.face_camera(w.field_pivot, cam, frames)
    s.face_camera(w.pad_pivot, cam, frames)
    s.aim(w.kick, cam, w.chip, 0.12, frames)

    def lines(pivot, local):
        return lambda dg: c.Lines([[pivot.matrix_world @ p for p in line] for line in local])

    def antenna(dg):
        return c.Lines([[w.card.matrix_world @ p for p in line] for line in w.antenna_local])

    objects = {
        "kanca": {
            "card": lambda dg: c.object_points(w.card, dg),
            "terminal": lambda dg: c.object_points(w.body, dg),
            "screen": lambda dg: c.object_points(w.screen, dg),
            "coil": lambda dg: w.coil_ring,
            "field": lines(w.field_pivot, w.field_local),
        },
        "alan": {
            "coil": lambda dg: w.coil_ring,
            "readerBoard": lambda dg: c.object_points(w.board, dg),
            "terminal": lambda dg: c.object_points(w.body, dg),
            "screen": lambda dg: c.object_points(w.screen, dg),
            "field": lines(w.field_pivot, w.field_local),
        },
        "ortam": {
            "card": lambda dg: c.object_points(w.card, dg),
            "terminal": lambda dg: c.object_points(w.body, dg),
            "screen": lambda dg: c.object_points(w.screen, dg),
        },
        "halka": {
            "coil": lambda dg: w.coil_ring,
            "readerBoard": lambda dg: c.object_points(w.board, dg),
            "terminal": lambda dg: c.object_points(w.body, dg),
            "field": lines(w.field_pivot, w.field_local),
            "card": lambda dg: c.object_points(w.card, dg),
            "antenna": antenna,
            "chip": lambda dg: c.object_points(w.chip, dg),
        },
        "sarj": {
            "phone": lambda dg: c.object_points(w.phone, dg),
            "pad": lambda dg: c.object_points(w.pad, dg),
            "padCoil": lambda dg: w.pad_coil_ring,
            "phoneCoil": lambda dg: w.phone_coil_ring,
            "field": lines(w.pad_pivot, w.pad_local),
        },
        "cip": {"chip": lambda dg: c.object_points(w.chip, dg), "antenna": antenna, "card": lambda dg: c.object_points(w.card, dg)},
        "fener": {"flashlight": lambda dg: c.object_points(w.torch, dg)},
    }.get(shot) or {
        "card": lambda dg: c.object_points(w.card, dg),
        "coil": lambda dg: w.coil_ring,
        "field": lines(w.field_pivot, w.field_local),
        "antenna": antenna,
        "chip": lambda dg: c.object_points(w.chip, dg),
        "terminal": lambda dg: c.object_points(w.body, dg),
        "readerBoard": lambda dg: c.object_points(w.board, dg),
    }

    def subject(f):
        if shot == "kanca":
            return ("medium" if f < t.dive + 10 else "close", ["card", "screen"] if f < t.dive else ["card", "coil"])
        if shot == "alan":
            return ("medium", ["coil", "screen"]) if f < t.grow[0] else ("close", ["coil", "field"])
        if shot == "ortam":
            return ("wide", ["card", "terminal"])
        if shot == "halka":
            return ("close", ["card", "coil"] if f < t.side else ["card", "field"])
        if shot == "soru":
            return ("close", ["chip"]) if f < t.soru + 48 else ("medium", ["card", "field"])
        if shot == "fener":
            return ("medium", ["flashlight"])
        if shot == "kisma":
            return ("medium", ["coil", "field"])
        if shot == "okuma":
            return ("medium", ["card", "antenna"])
        return ("medium", ["phone", "pad"]) if shot == "sarj" else ("close", ["chip"])

    def hidden(f):
        """Not on screen then, so no leader may end on it: inside the still opaque shell, faded out, not grown yet."""
        out = set()
        if f < t.dive + 12:
            out |= {"coil", "field"}
        if t.alan + 18 <= f < t.grow[0] + 6:
            out.add("field")
        return out & set(objects)

    c.write_boxes(scene, cam, frames, objects, subject, cfg["out"], hidden=hidden)
    s.post(cfg)
    c.render(scene, cfg, shot, keys=[round(k * cfg["fps"]) for k in KEYS[shot]])
