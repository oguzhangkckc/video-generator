"""Temassız kart in 3D, 0–79.9 s: the set every footage shot of the video shares, on one timeline in the voice's time.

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
- cevap (40.00–44.10 s): the café, the real card over the approved terminal: plain plastic, no light of its own.
- kullan (44.10–46.70 s): the X-ray from low, rising: every line comes out of the reader's coil and passes the card.
- dugme (46.70–49.50 s): into the chip: the die, and on it a push button between the antenna's two ends.
- basinca (49.50–54.20 s): the button goes down at "basınca"; the antenna lights up, and the camera draws back to the
  reader's field and coil going dim with it.
- zayif (54.20–56.05 s): the whole terminal from in front: the field dims for a moment.
- utu (56.05–58.90 s): a warm living room: an iron's plug goes into a power strip and the table lamp flickers.
- mors (58.90–61.75 s): the button pressed and released long and short, the antenna and the field with it.
- hisset (61.75–65.00 s): down a field line to the reader's coil, whose light trembles and sends pulses to its chip.
- sakli (65.00–67.55 s): card and reader from the side, the field breathing with the answer.
- dinle (67.55–71.15 s): from the card down to the reader: its coil, its field and its chip, which is listening.
- son (71.15–79.90 s): the café again, the hook's angle; the terminal beeps, its four lights turn green, and the last
  frame is the hook's first.

Every time comes from the voice (blender/kit/timing.py); the card's antenna and chip and the coil's radii from the flow
scene of the same video (videos/temassiz-kart/spec.json); when the field is off or loaded from the strip over the 3D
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
# The living room of "ütü": under the counter, so no camera over it can see it (the stone hides it from above).
HOME = Vector((0.0, 0.40, -2.0))
# The die and its push button on the chip (card-local metres), far larger than in fact ("SADELEŞTİRİLDİ"): close up the
# button has to be seen going down and coming back up.
DIE = (0.0044, 0.0036, 0.00012)
CAP_R, CAP_H = 0.00055, 0.00028
TRAVEL = 0.00032
KEYS = {
    "kanca": (0, 1.8, 3.9, 5.0, 5.9),
    "alan": (8.6, 10.6, 12.0, 14.0),
    "ortam": (15.9,),
    "halka": (16.7, 18.3, 19.0, 23.0),
    "sarj": (24.4, 25.6),
    "cip": (28.3,),
    "soru": (30.3, 31.4, 32.3),
    "fener": (34.0, 34.35),
    "kisma": (35.6, 36.6),
    "okuma": (38.15, 39.3),
    "cevap": (42.5,),
    "kullan": (45.5,),
    "dugme": (48.3,),
    "basinca": (50.6, 51.6, 53.0),
    "zayif": (54.5, 55.2),
    "utu": (56.6, 56.9, 58.0),
    "mors": (60.8, 61.4),
    "hisset": (63.63,),
    "sakli": (66.0,),
    "dinle": (68.0, 70.15),
    "son": (72.6, 75.7, 77.5, 79.8),
}
# The field while the reader has switched it off: a trace of the lines is left, so the viewer sees what went dark.
DIM = 0.06
# While the card loads it (a dip): clearly dimmer, never gone; the coil's light drops with it, the antenna's rises.
# At 0.28 the bloom kept the lines as bright as unloaded.
LOADED = 0.12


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
    # The cuts of the answer, as out/temassiz-kart-3d/spec3d.mjs has them.
    t.cevap = f(v.start("Cevap sırası", -0.02))
    t.kullan = f(v.start("Bunun yerine", -0.10))
    t.dugme = f(v.start("Çipte minicik", -0.23))
    t.basinca = f(v.start("Kart düğmeye", -0.14))
    t.zayif = f(v.start("Alan bir an", -0.20))
    t.utu = f(v.start("ütüyü prize", -0.04))
    t.mors = f(v.start("Kart da bu", -0.16))
    t.hisset = f(v.start("okuyucu her", -0.16))
    t.sakli = f(v.start("Kartın cevabı", -0.22))
    t.dinle = f(v.start("Okuyucu aslında", -0.21))
    t.son = f(v.start("Yani kartın", -0.20))
    t.final = round(79.9 * cfg["fps"]) - 1
    # The iron's plug goes in at "taktığında"; the terminal has its answer at "cevap".
    t.plug = f(v.word("ütüyü prize", "taktığında"))
    t.answer = f(v.word("bir hafifleyerek", "cevap"))
    # "kartı değil": the focus leaves the card for the reader.
    t.turn = f(v.word("Okuyucu aslında", "kartı"))
    # The strip over the 3D is gone by then (its "out" in spec.json): the end's camera may come down to the hook's frame.
    t.strip_out = f(v.start("Bunun adı", 0.3))
    # The café: the real world again, cut in and out of the X-ray. After the hook its terminal shows the approval.
    t.real = ((t.ortam, t.halka), (t.fener, t.kisma), (t.cevap, t.kullan), (t.son, t.final + 1))
    t.home = (t.utu, t.mors)
    # The die is shown, the chip's gold face gone, from the dive into the chip to the café of the end.
    t.die = (t.dugme, t.son)
    # Short and long, Morse-like, from "Mors" on, over by the cut.
    mors = v.word("Fenerle", "Mors")
    t.morse = [(f(mors + a), f(mors + b)) for a, b in ((0.0, 0.18), (0.36, 0.86), (1.04, 1.22), (1.40, 1.80))]
    runs = strip_runs(cfg["root"], cfg["fps"])
    t.gaps = [(a, b) for a, b, level in runs if level == 0]
    t.dips = [(a, b) for a, b, level in runs if level > 0]
    order = ["kanca", "alan", "ortam", "halka", "sarj", "cip", "soru", "fener", "kisma", "okuma", "cevap", "kullan", "dugme", "basinca", "zayif", "utu", "mors", "hisset", "sakli", "dinle", "son"]
    starts = [0] + [getattr(t, name) for name in order[1:]] + [t.final + 1]
    t.shots = {name: (starts[i], starts[i + 1] - 1) for i, name in enumerate(order)}
    return t


def strip_runs(root, fps):
    """[from, to, level] frames (fractional) when the strip over the 3D draws a drop: level 0 a gap (the reader has
    switched its field off), above 0 a dip (the card loads the field). Read from the strip itself
    (videos/temassiz-kart-3d/spec.json, layer "sinyal", out/temassiz-kart-3d/spec3d.mjs), so the 3D field goes dark or
    dim exactly while the pen draws it. Its clock is linear in seconds."""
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

    runs, start, level, prev = [], None, None, None
    for x, value in strip["waveform"]["points"]:
        low = abs(value) < 0.99
        if start is not None and (not low or abs(value) != level):
            runs.append((when(start), when(prev), level))
            start = None
        if low and start is None:
            start, level = x, abs(value)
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

    def gap_keys(key, on, off, after=None, runs=None):
        """Key a value down while the reader's field is off (the strip's gaps; `runs`: other drops) and back; `after`: a
        flash on return."""
        for a, b in t.gaps if runs is None else runs:
            for f, v in ((a - 0.5, on), (a + 0.5, off), (b - 0.5, off), (b + 0.5, after if after is not None else on)):
                key(f, v)
            if after is not None:
                key(b + 7, on)

    def dip_keys(key, on, loaded):
        """Key a value to its loaded look while the card loads the field (the strip's dips) and back. Not in the café
        shots: there the X-ray is cut away, and a dip's keys brought the field back over the real terminal."""
        gap_keys(key, on, loaded, runs=[(a, b) for a, b in t.dips if not any(x - 0.5 <= a < y for x, y in t.real)])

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
    cut(lambda f, v: s.key_world(world, f, *v), (1.0, 1.0), (0.0, s.WORLD["strength"]), windows=t.real[:1] + t.real[2:])
    # The torch's low camera sees the stone at a graze, where it mirrors the room: at full strength it read pale grey.
    # The living room is lit by its own lamps.
    cut(lambda f, v: s.key_world(world, f, *v), (1.0, 1.0), (0.0, 0.08), windows=(t.real[1], t.home))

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
            (t.cevap - 0.5, 1.0), (t.cevap - 0.3, 0.0), (t.kullan - 0.5, 0.0), (t.kullan - 0.3, 0.6),
            (t.basinca + 30, 0.6), (t.basinca + 60, 1.0), (t.zayif, 1.0), (t.mors - 0.5, 1.0), (t.mors - 0.3, 0.6),
            (t.son - 0.5, 0.6), (t.son - 0.3, 0.0),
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

    # In the café after the hook the payment is done: the terminal keeps showing its approval.
    def key_screen(f, v):
        c.key_socket(screen_mat, "emit", f, v[0], "Color")
        c.key_socket(screen_mat, "emit", f, v[1], "Strength")

    cut(key_screen, (c.linear(P["screen"]), 1.0), (green, 2.2))

    # A generic payment prompt (no payment brand, no contactless mark), replaced by a check once the card is read.
    inter = c.font()
    ui_mat = s.emission("screenText", c.linear(P["screenText"]), 1.4)
    s.fade(ui_mat, ((t.contact + 2, 1.0), (t.contact + 5, 0.0)))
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
    cut(lambda f, v: s.fade(check_mat, ((f, v),)), 0.0, 1.0)
    for f, strength in ((t.dive, 5.0), (t.dive + 12, 2.0)):
        c.key_socket(check_mat, "emit", f, strength, "Strength")
    cut(lambda f, v: c.key_socket(check_mat, "emit", f, v, "Strength"), 2.0, 5.0)
    # The answer read: the check flares once with the beep.
    for f, strength in ((t.answer, 5.0), (t.answer + 3, 9.0), (t.answer + 14, 5.0)):
        c.key_socket(check_mat, "emit", f, strength, "Strength")

    off = c.linear("#2A2F38")
    w.leds = leds = []
    for i in range(4):
        mat = s.emission(f"led{i}", off, 0.3)
        led = c.rounded_box(f"led{i}", (0.006, 0.0022, 0.0012), 0.0008, segments=3, mat=mat)
        led.location = (-0.0165 + i * 0.011, 0.1085, Z_TOP - 0.0002)
        on = t.contact + 3 * i
        again = t.answer + 3 * i
        # Out in the dive: seen through the clearing card, lit ones read as on it. On again, one by one, with the answer at
        # the end, and on to the last frame.
        for f, color, strength in ((0, off, 0.3), (on, off, 0.3), (on + 2, green, 9.0), (t.dive, green, 9.0), (t.dive + 18, off, 0.3), (again, off, 0.3), (again + 2, green, 9.0)):
            c.key_socket(mat, "emit", f, color, "Color")
            c.key_socket(mat, "emit", f, strength, "Strength")
        leds.append(led)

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
    dip_keys(lambda f, v: c.key(copper_bsdf.inputs["Emission Strength"], "default_value", f, v), 0.8, 0.18)
    w.coil_ring = [Vector((r_out * math.sin(a), Y_TAP + r_out * math.cos(a), Z_COIL)) for a in (i * 2 * math.pi / 72 for i in range(72))]

    # The reader feels each dip in its own coil: a pulse runs down both leads from the coil to its chip, and a ring on
    # the chip lights as it arrives (the reader is the one listening). Only from the cut where that is said ("okuyucu
    # her … hissediyor"): shown from the press on, nothing named it, and it read as a stray ring.
    lead_out = [(0, Y_TAP - r_out, Z_COIL), (0.006, Y_TAP - r_out - 0.006, z_trace + 0.0002), (chip_at.x - 0.0045, chip_at.y + 0.002, z_trace + 0.0002)]
    lead_in = [(0, Y_TAP - r_in, Z_COIL), (0, Y_TAP - r_in, z_trace + 0.0002), (0.003, Y_TAP - r_out - 0.009, z_trace + 0.0002), (chip_at.x - 0.0045, chip_at.y - 0.002, z_trace + 0.0002)]
    signal = s.line_material("readerSignal", cyan, 14.0, base=0.0, visible=0.0, marks=0.0)
    w.reader_leads = []
    for name, pts in (("signalOut", lead_out), ("signalIn", lead_in)):
        c.tube(name, pts, 0.00042, signal, sides=6, closed=False)
        w.reader_leads.append([Vector(p) for p in pts])
    s.fade(signal, ((t.hisset - 0.5, 0.0), (t.hisset - 0.3, 1.0)))
    ring_mat = s.emission("readerListens", cyan, 6.0, visible=0.0)
    ring = [(chip_at.x + 0.0058 * math.cos(a), chip_at.y + 0.0058 * math.sin(a), Z_BOARD + 0.0014) for a in (i * 2 * math.pi / 48 for i in range(49))]
    c.curve("readerListens", ring, 0.00028, ring_mat)
    s.fade(ring_mat, ((t.hisset - 0.5, 0.0), (t.hisset - 0.3, 0.18)))
    for a, _ in t.dips:
        for f, v in ((a - 1, -0.1), (a, -0.1), (a + 10, 1.1), (a + 12, 1.1), (a + 13, -0.1)):
            c.key_socket(signal, "sweep", f, v)
        for f, v in ((a - 1, 0.0), (a, 1.0), (a + 10, 1.0), (a + 11, 0.0)):
            c.key_socket(signal, "boost", f, v)
        if a + 8 > t.hisset:
            for f, v in ((a + 8, 0.18), (a + 10, 1.0), (a + 18, 0.18)):
                s.fade(ring_mat, ((f, v),))
    c.linear_keys(signal.node_tree)
    w.reader_chip = reader_chip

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
        dip_keys(lambda f, v: s.fade(mat, ((f, v),)), 1.0, LOADED)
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
        s.flow(mat, t.flip, t.final, 1.4, turn=TURN, phase=phase)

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
    # Into the chip: the die on the card's face under where the gold contacts were (far larger than in fact), its two
    # pads wired to the antenna's ends; between them a push button that closes a short path across the antenna when
    # pressed (in fact a transistor: "SADELEŞTİRİLDİ"). Shown only from the dive into the chip to the café of the end,
    # with the gold face gone; seen through the pane, so it stands on the card's face.
    die_z = CARD_T / 2 + 0.00001
    die_top = die_z + DIE[2]
    pad_x, contact_x = 0.0017, 0.00045
    die_parts, w.bond_local = [], []
    for k, side in enumerate((-1.0, 1.0)):
        end = Vector(flow_local(paths["leadL" if side < 0 else "leadR"])[-1])
        pad = Vector((side * pad_x, cy, die_top + 0.00003))
        arc = [end.lerp(pad, u) + Vector((0, 0, 0.0006 * math.sin(math.pi * u))) for u in (i / 10 for i in range(11))]
        mat = s.line_material(f"bond{k}", orange, 3.0, dashes=1, base=0.35, marks=0.0)
        antenna_mats.append(mat)
        die_parts.append(c.tube(f"bond{k}", arc, 0.00008, mat, sides=6, closed=False))
        w.bond_local.append(arc)
    quiet = max([t.turn + 1] + [math.ceil(b + 0.5) + 1 for a, b in t.dips if a < t.turn])
    for mat in antenna_mats:
        # Back with the X-ray at halka: the cut out of the café shows the rings inside the card.
        s.fade(mat, ((t.dive + 16, 0.0), (t.dive + 30, 0.75), (t.alan + 6, 0.75), (t.alan + 30, 0.0), (t.halka - 0.5, 0.0), (t.halka - 0.3, 0.8)))
        cut(lambda f, v: s.fade(mat, ((f, v),)), 0.8, 0.0, windows=t.real[1:])
        for f, v in ((t.sweep - 1, -0.1), (t.sweep + 30, 1.1), (t.sweep + 31, -1.0)):
            c.key_socket(mat, "sweep", f, v)
        for f, v in ((t.current, 0.0), (t.current + 8, 1.0)):
            c.key_socket(mat, "marks", f, v)
        s.flow(mat, t.flip, t.final, 1.4, turn=TURN)
        # No field, no current: the antenna goes dark with every gap. Pressed, the button draws more: it lights up.
        # From "kartı değil" it dims for good: the reader is the one listening, the card's orange drew the eye.
        gap_keys(lambda f, v: c.key_socket(mat, "boost", f, v), 1.0, 0.12)
        gap_keys(lambda f, v: c.key_socket(mat, "boost", f, v), 1.0, 2.2, runs=[(a, b) for a, b in t.dips if a < t.turn])
        for f, v in ((quiet, 1.0), (quiet + 20, 0.35)):
            c.key_socket(mat, "boost", f, v)
    edge_mat = s.emission("cardEdge", c.linear("#FFFFFF"), 0.5, visible=0.0)
    s.fade(edge_mat, ((t.dive + 18, 0.0), (t.dive + 34, 1.0), (t.alan + 6, 1.0), (t.alan + 30, 0.0), (t.halka - 0.5, 0.0), (t.halka - 0.3, 0.6)))
    cut(lambda f, v: s.fade(edge_mat, ((f, v),)), 0.6, 0.0, windows=t.real[1:])
    c.curve("cardEdge", flow_local(regions["card"]), 0.00012, edge_mat, closed=True).parent = card

    silicon = s.principled("die", c.linear("#1C222D"), rough=0.22, metal=0.55)
    w.die = c.rounded_box("die", DIE, 0.00008, segments=2, mat=silicon)
    w.die.location = (0, cy, die_z)
    die_parts.append(w.die)
    gold = s.metal("diePads", "#D7B25E", rough=0.25)
    cell = s.principled("dieCells", c.linear("#2E3747"), rough=0.3, metal=0.6)
    # A few blocks of circuitry away from the button, so the die reads as a chip's inside.
    for i, (x, y) in enumerate(((-0.0013, 0.0011), (0.0, 0.0012), (0.0013, 0.0011), (-0.0013, -0.0011), (0.0, -0.0012), (0.0013, -0.0011))):
        block = c.rounded_box(f"dieCell{i}", (0.0009, 0.0006, 0.00002), 0.00005, segments=1, mat=cell)
        block.location = (x, cy + y, die_top)
        die_parts.append(block)
    for k, side in enumerate((-1.0, 1.0)):
        for name, x, size in (("diePad", pad_x, 0.0005), ("dieContact", contact_x, 0.00034)):
            part = c.rounded_box(f"{name}{k}", (size, size, 0.00003), 0.00004, segments=1, mat=gold)
            part.location = (side * x, cy, die_top)
            die_parts.append(part)
    # The path the button closes: faint while open, bright while pressed.
    switch_mat = s.line_material("switchPath", orange, 4.0, base=1.0, visible=1.0, marks=0.0)
    for k, side in enumerate((-1.0, 1.0)):
        die_parts.append(c.tube(f"switchPath{k}", [(side * pad_x, cy, die_top + 0.00004), (side * contact_x, cy, die_top + 0.00004)], 0.00004, switch_mat, sides=6, closed=False))
    c.key_socket(switch_mat, "boost", 0, 0.12)
    dip_keys(lambda f, v: c.key_socket(switch_mat, "boost", f, v), 0.12, 3.0)
    # The button: a cap on a gold bar that spans both contacts, held up by TRAVEL until pressed.
    rest = die_top + 0.00003 + TRAVEL
    w.plunger = plunger = c.link(bpy.data.objects.new("buttonPlunger", None))
    plunger.parent = card
    plunger.location = (0, cy, rest)
    bar = c.rounded_box("buttonBar", (0.0013, 0.0003, 0.00006), 0.00002, segments=1, mat=gold)
    cap_mat = s.plastic("buttonCap", "#ECE6DA", gloss=0.4)
    w.cap = cap = c.lathe("buttonCap", [(0.0, 0.0), (CAP_R, 0.0), (CAP_R, CAP_H * 0.75), (CAP_R * 0.86, CAP_H), (0.0, CAP_H)], segments=40, mat=cap_mat)
    cap.location = (0, 0, 0.00006)
    rim_mat = s.emission("buttonRim", orange, 6.0, visible=0.0)
    rim = c.curve("buttonRim", [(CAP_R * 1.03 * math.cos(a), CAP_R * 1.03 * math.sin(a), 0.00006 + CAP_H * 0.35) for a in (i * 2 * math.pi / 40 for i in range(41))], 0.00003, rim_mat)
    for part in (bar, cap, rim):
        part.parent = plunger
        die_parts.append(part)
    dip_keys(lambda f, v: c.key(plunger, "location", f, Vector((0, cy, v))), rest, rest - TRAVEL)
    dip_keys(lambda f, v: s.fade(rim_mat, ((f, v),)), 0.0, 1.0)
    c.linear_keys(plunger)
    for part in die_parts:
        if part.parent is None:
            part.parent = card
        for f, gone in ((0, True), (t.die[0] - 0.4, True), (t.die[0] - 0.3, False), (t.die[1] - 0.4, False), (t.die[1] - 0.3, True)):
            part.hide_render = gone
            part.keyframe_insert("hide_render", frame=f)
    w.button_at = Vector((0, Y_TAP + cy, Z_READ + rest))
    w.die_at = Vector((0, Y_TAP + cy, Z_READ + die_top))

    # Held in a hand: it comes in tilted (starting high enough that its corner clears the status lights), taps the
    # reader and rests on it until the check, then is pulled back a little. In the X-ray it hovers level over the coil;
    # while the coil is named it lifts off it and fades, and comes back to reading height unseen: in the café after the
    # approval it is held over the reader, not brought to it again. At the end it is taken up to where the hook's
    # first frame has it, for the loop.
    lifted = ((0.004, Y_TAP + 0.006, Z_TOUCH + 0.011), (7, 2, -3))
    cover = ((0.022, Y_TAP + 0.020, Z_TOP + 0.055), (28, 8, -14))
    for f, loc, rot in (
        (0, *cover),
        (68, (0.010, Y_TAP + 0.010, Z_TOP + 0.024), (14, 4, -7)),
        (t.contact - 8, (0.002, Y_TAP + 0.002, Z_TOP + 0.006), (3, 1, -1.5)),
        (t.contact, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
        (t.contact + 10, (0, Y_TAP, Z_TOUCH), (0, 0, 0)),
        (t.contact + 26, *lifted),
        (t.dive + 4, *lifted),
        (t.hover, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
        (t.alan + 4, (0, Y_TAP, Z_HOVER), (0, 0, 0)),
        (t.alan + 34, (0, Y_TAP + 0.040, Z_HOVER + 0.030), (-8, 0, 0)),
        (t.ortam - 3, (0, Y_TAP, Z_READ), (0, 0, 0)),
        (t.final - 66, (0, Y_TAP, Z_READ), (0, 0, 0)),
        (t.final, *cover),
    ):
        card.location = loc
        card.rotation_euler = Euler([math.radians(v) for v in rot])
        card.keyframe_insert("location", frame=f)
        card.keyframe_insert("rotation_euler", frame=f)
    # A hand is never still: slow noise on every channel while the card is held in the air, none while it rests. In the
    # café shot it starts and stops with the cuts.
    for fc in c.fcurves(card):
        rotation = fc.data_path == "rotation_euler"
        held = ((0, t.contact - 2), (t.contact + 12, t.dive + 8), (t.ortam - 0.4, t.halka - 0.4), (t.cevap - 0.4, t.kullan - 0.4), (t.son - 0.4, t.final + 1))
        for i, (start, end) in enumerate(held):
            n = fc.modifiers.new("NOISE")
            n.scale = 34.0
            n.strength = 0.045 if rotation else 0.0014
            n.phase = 7.0 * fc.array_index + 31.0 * i + (13.0 if rotation else 0.0)
            n.use_restricted_range = True
            n.frame_start, n.frame_end = start, end
            n.blend_in, n.blend_out = ((0, 6), (8, 8), (0, 0), (0, 0), (0, 0))[i]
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
        for f, a in ((t.alan + 6, 1.0), (t.alan + 30, 0.0), (t.ortam - 0.5, 0.0), (t.ortam - 0.3, 1.0), (t.die[0] - 0.5, 1.0), (t.die[0] - 0.3, 0.0), (t.die[1] - 0.5, 0.0), (t.die[1] - 0.3, 1.0)):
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
    # The real card in the café of the answer has no light of its own; then the die takes the chip's place.
    for f, v in ((t.cevap - 0.5, 1.0), (t.cevap - 0.3, 0.0)):
        c.key(chip_bsdf.inputs["Emission Strength"], "default_value", f, v)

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

    def travel(f0, f1, a, b, around, aim, lens, steps=6):
        """Like swing, while the point it turns round, the aim and the lens move too ([from, to] each). Eased at both
        ends, and the distance moves in proportion: a pull back from centimetres to decimetres neither crawls at the
        start nor jumps at the end."""
        keys = []
        for i in range(steps + 1):
            u = i / steps
            e = u * u * (3 - 2 * u)
            orbit = (a[0] * (b[0] / a[0]) ** e, a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e)
            mm_f = tuple(x + (y - x) * e for x, y in zip(lens[0], lens[1]))
            keys.append((f0 + (f1 - f0) * u, s.orbit(*orbit, around[0].lerp(around[1], e)), aim[0].lerp(aim[1], e), mm_f))
        return keys

    # Focus tells the story: the card coming in, the screen at the tap (the check sharp), then the coil, then the card.
    w.cam, focus = s.camera(scene, "cam")
    for f, loc, target, lens in (
        (0, s.orbit(0.400, 20, 20, tap), tap, "hero"),
        (80, s.orbit(0.360, 15, 24, tap), tap, "hero"),
        (t.contact - 6, s.orbit(0.340, 14, 27, reader), reader, "hero"),
        # Stopped down by the dive: at f/2.2 the tilted screen with its check was sharp in a 5 mm band only, and the
        # frame at 5.0 s read as soft all over.
        (t.dive, s.orbit(0.310, 10, 36, reader), reader, (50, 6.0)),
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
    c.key(w.cam.data.dof, "aperture_fstop", t.contact + 10, 2.2)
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
    # kullan looks along the card's face: the chip mirrored the light straight back, a white plate.
    cut(lambda f, v: c.key(w.kick.data, "energy", f, v), 0.6, 0.12, windows=((t.kullan, t.dugme),))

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
        cut(lambda f, v: c.key(o, "location", f, v), cup_at.copy(), cup_away, windows=t.real[:2])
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
    # The lens lit, not a lamp of its own: at 24 its bloom spread over the head and the body read as cream.
    for a, b in t.morse:
        for f, k in ((a - 0.5, 0.0), (a + 0.5, 1.0), (b - 0.5, 1.0), (b + 0.5, 0.0)):
            c.key_socket(lens_mat, "emit", f, 0.05 + 5.0 * k, "Strength")
            c.key(beam, "energy", f, 1.6 * k)
    # Low key and fill, as in the café shot: at 0.55 they lit the stone pale grey, a studio rather than the warm room;
    # the warm light is the beam's pool and the lamp behind. The rim keeps the torch's outline.
    for name, light in s.three_point(torch_mid, ground=[counter]).items():
        full = light.energy * {"key": 0.25, "fill": 0.10}.get(name, 0.55)
        for f, e in ((0, 0.0), (t.fener - 1, 0.0), (t.fener, full), (t.kisma - 1, full), (t.kisma, 0.0)):
            c.key(light, "energy", f, e)
    w.cam_h, focus_h = s.camera(scene, "camH")
    # Not lower: grazing, the stone mirrored the room pale grey.
    # Shifted so the whole torch, its lens too, sits above the strip.
    for f, dist, az, el in ((t.fener, 0.350, look_az + 16, 20), (t.kisma - 1, 0.320, look_az + 22, 23)):
        s.key_camera(w.cam_h, f, s.orbit(dist, az, el, torch_mid), torch_mid, "hero")
        c.key(w.cam_h.data, "shift_y", f, -0.15)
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
    # the side toward the camera. No camera bump under it: seen through the body, its lenses sat by the display and the
    # phone could be lying either way up.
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
    phone_coil_c = PAD_C + Vector((0, 0, PAD_TOP + 0.0012))
    current = s.line_material("phoneCoil", orange, 3.0, dashes=24, base=0.35, marks=1.0, visible=1.0)
    # The phone's coil is drawn as its current: a lit wire, the copper under it would not show.
    c.tube("phoneCoil", spiral_points(phone_coil_c, 0.006, 0.016, 6), 0.0003, current, sides=6, closed=False)
    s.flow(current, t.flip, t.final, 1.4, turn=TURN)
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
    # Drawn back round to the reader's end, behind its status lights: the one asking. From three quarters high in front
    # the transparent card over the fanning field was the same picture in 9 of 27 frames.
    for f, loc, target, lens in (
        # f/9: at 18 cm a wider aperture smears the field lines under the card into blobs.
        (t.cip, s.orbit(0.210, 24, 50, w.chip_world), w.chip_world, (100, 9.0)),
        *travel(t.soru - 1, t.soru + 48, (0.180, 18, 52), (0.420, 150, 30), (w.chip_world, asks), (w.chip_world, asks), ((100, 9.0), (70, 8.0))),
        (t.fener - 1, s.orbit(0.430, 166, 27, asks), asks, (70, 8.0)),
    ):
        s.key_camera(w.cam_f, f, loc, target, lens)
    for f, v in ((t.soru - 1, 0.0), (t.soru + 48, -0.12)):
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

    # okuma: the card's antenna and chip, which read the gaps: the current stops, the chip flashes as it returns. High
    # over the chip's end of the card, behind it (not the three quarters in front, which soru and halka had); the whole
    # card above the strip, and above the label over the strip (on the light card it was hard to read).
    w.cam_l, focus_l = s.camera(scene, "camL")
    reads = w.chip_world.lerp(card_at, 0.7)
    for f, dist, az, el in ((t.okuma, 0.500, -140, 52), (t.cevap - 1, 0.460, -152, 56)):
        s.key_camera(w.cam_l, f, s.orbit(dist, az, el, reads), reads, (85, 8.0))
        c.key(w.cam_l.data, "shift_y", f, -0.20)
    focus_l.location = w.chip_world

    # The answer, cevap … son: every X-ray shot from its own side and height, so no two read as the same picture.
    card_lift = card_at + Vector((0, 0, 0.003))
    whole = Vector((0, 0.030, Z_COIL))
    # Between the coil's near edge and the reader's chip, where the leads run.
    listen_at = Vector((0.009, 0.030, Z_BOARD + 0.002))
    w.cams = {}

    def camera_for(name, keys, focus_keys=(), macro=None, shift=-0.12):
        """A shot's camera from its keys; focus_keys (frame, point) or none (focus constrained by the caller); macro:
        frames [from, to) where the camera is millimetres away (near clip, no depth of field: at f/32 it was a tenth of a
        millimetre deep). shift: the lens shift up, so the subject sits above the strip (or (frame, shift) keys)."""
        cam, focus = s.camera(scene, name)
        for f, loc, target, lens in keys:
            s.key_camera(cam, f, loc, target, lens)
        for f, v in shift if isinstance(shift, (list, tuple)) else ((keys[0][0], shift),):
            c.key(cam.data, "shift_y", f, v)
        for f, where in focus_keys:
            c.key(focus, "location", f, where)
        if macro:
            cam.data.clip_start = 0.0005
            for f, on in ((macro[0], False), (macro[1] - 1, False), (macro[1], True)):
                c.key(cam.data.dof, "use_dof", f, on)
        w.cams[name] = cam
        return cam, focus

    # cevap: the café, round the real card held over the approved terminal; stopped down so the whole card is sharp.
    cam_j, focus_j = camera_for("camJ", [
        (t.cevap, s.orbit(0.340, -26, 26, card_lift), card_lift, (50, 5.6)),
        (t.kullan - 1, s.orbit(0.310, -12, 24, card_lift), card_lift, (50, 5.6)),
    ])
    focus_j.constraints.new("COPY_LOCATION").target = chip_focus
    # kullan: low in front at the right, rising: every line comes up out of the coil and through the card.
    camera_for("camK2", travel(t.kullan, t.dugme - 1, (0.400, 24, 9), (0.360, 14, 24), (card_lift, card_lift), (card_lift, card_lift), ((70, 8.0), (70, 8.0))), [(t.kullan, card_at)])
    # dugme: from over the chip down into it, to the button from low.
    camera_for("camD", travel(t.dugme, t.basinca - 1, (0.090, 12, 62), (0.026, 26, 34), (w.die_at, w.button_at), (w.die_at, w.button_at), ((100, 8.0), (100, 8.0))), macro=(0, t.final + 1))
    # basinca: close on the button as it goes down, then drawn back fast to the card over the reader: the antenna lit,
    # the field and the coil dimmed while it is held.
    camera_for("camB", [
        (t.basinca, s.orbit(0.026, 30, 32, w.button_at), w.button_at, (100, 8.0)),
        *travel(t.basinca + 36, t.basinca + 64, (0.023, 36, 28), (0.360, 100, 32), (w.button_at, card_lift), (w.button_at, card_lift), ((100, 8.0), (70, 8.0))),
        (t.zayif - 1, s.orbit(0.380, 112, 30, card_lift), card_lift, (70, 8.0)),
    ], [(t.basinca + 50, w.button_at), (t.basinca + 64, card_at)], macro=(0, t.basinca + 50))
    # zayif: the whole terminal from in front and high: the field dims for a moment.
    camera_for("camZ", [
        (t.zayif, s.orbit(0.420, -8, 40, whole), whole, (60, 8.0)),
        (t.utu - 1, s.orbit(0.440, 6, 36, whole), whole, (60, 8.0)),
    ], [(t.zayif, card_at)], shift=-0.04)
    # mors: low beside the button, sliding, while it is pressed long and short; out a little as the phrase ends.
    camera_for("camM", [
        (t.mors, s.orbit(0.032, 104, 22, w.button_at), w.button_at, (100, 8.0)),
        (t.mors + 58, s.orbit(0.030, 80, 20, w.button_at), w.button_at, (100, 8.0)),
        *travel(t.mors + 59, t.hisset - 1, (0.030, 79, 20), (0.075, 62, 26), (w.button_at, w.die_at), (w.button_at, w.die_at), ((100, 8.0), (100, 8.0)))[1:],
    ], macro=(0, t.final + 1), shift=-0.08)
    # hisset: from the card round to the reader's front, high, in on its chip and the leads from the coil (seen through
    # the card), where each press arrives. Low at the side it was the card over the field again; from behind, okuma.
    hears = coil_centre.lerp(chip_at, 0.5)
    camera_for("camH2", [
        *travel(t.hisset, t.hisset + 45, (0.420, -128, 40), (0.260, -34, 50), (card_lift, hears), (card_lift, hears), ((70, 8.0), (70, 8.0))),
        (t.sakli - 1, s.orbit(0.250, -26, 52, hears), hears, (70, 8.0)),
    ], [(t.hisset, card_at), (t.hisset + 40, hears)], shift=-0.14)
    # sakli: from the left side, low and wide: card and reader in one frame, the field breathing.
    camera_for("camS", [
        (t.sakli, s.orbit(0.460, -94, 11, card_lift), card_lift, (70, 8.0)),
        (t.dinle - 1, s.orbit(0.520, -100, 15, card_lift), card_lift, (70, 8.0)),
    ], [(t.sakli, card_at)])
    # dinle: on the card, then at "kartı değil" down and in front of it to the reader: low over its board, its chip and
    # the leads from the coil sharp, the card a soft pane behind and above, the pulses running to the chip. Opened up
    # at the end so the card goes soft.
    camera_for("camL2", [
        (t.dinle, s.orbit(0.460, 40, 42, card_lift), card_lift, (70, 9.0)),
        (t.turn - 4, s.orbit(0.450, 36, 40, card_lift), card_lift, (70, 9.0)),
        *travel(t.turn - 4, t.turn + 40, (0.450, 36, 40), (0.200, 14, 10), (card_lift, listen_at), (card_lift, listen_at), ((70, 9.0), (70, 4.0)))[1:],
        (t.son - 1, s.orbit(0.190, 8, 9, listen_at), listen_at, (70, 4.0)),
    ], [(t.turn, card_at), (t.turn + 14, listen_at)])
    # son: the café from the hook's side, closing in to the hook's first frame; above the strip until it goes.
    cam_p, focus_p = camera_for("camP", [
        (t.son, s.orbit(0.500, 28, 24, tap), tap, (50, 4.5)),
        (t.answer + 20, s.orbit(0.450, 24, 22, tap), tap, (50, 4.5)),
        (t.final, s.orbit(0.400, 20, 20, tap), tap, "hero"),
    ], shift=((t.son, -0.10), (t.strip_out, -0.10), (t.strip_out + 40, 0.0)))
    focus_p.constraints.new("COPY_LOCATION").target = chip_focus
    # From son's angle too the lamp stood right behind the cup, its shade rising out of it: the cup is where the café's
    # wide shot (ortam) had it.
    for o in (saucer, cup, handle):
        cut(lambda f, v: c.key(o, "location", f, v), cup_at.copy(), cup_away, windows=t.real[3:])

    living_room(scene, t, w, counter)
    w.body = body
    return w


def living_room(scene, t, w, counter):
    """utu: a warm corner of a living room under the café's counter (HOME): a wooden sideboard against a plaster wall,
    a table lamp with a fabric shade, a power strip with the lamp's plug in it, and an iron on a folded shirt whose plug
    goes in at "taktığında"; the lamp dims for a moment, twice. No brand anywhere. Its own lights, on only while it is
    filmed (t.home), and its own camera, sliding from the plug to the lamp."""
    wood = s.principled("sideboard", c.linear("#6A4630"), rough=0.42, coat=0.25)
    floor = c.plane("homeFloor", 2.0, 1.6, s.stone("homeFloor", "#4E3626", scale=5.0))
    floor.location = HOME
    wall_mat = s.principled("homeWall", c.linear("#C7B293"), rough=0.9)
    # Up to just under the café's counter: lower, the top of the frame showed the café above.
    back = c.plane("homeWall", 2.0, 1.9, wall_mat)
    back.location = HOME + Vector((0, 0.62, 0.95))
    back.rotation_euler = (math.radians(90), 0, 0)
    side = c.plane("homeSideWall", 1.6, 1.9, wall_mat)
    side.location = HOME + Vector((-0.80, 0.0, 0.95))
    side.rotation_euler = (math.radians(90), 0, math.radians(90))
    board = c.rounded_box("sideboard", (0.95, 0.40, 0.62), 0.006, mat=wood)
    board.location = HOME + Vector((0, 0.40, 0))
    top = HOME.z + 0.62
    frame = c.rounded_box("homePicture", (0.30, 0.02, 0.22), 0.004, mat=s.principled("pictureFrame", c.linear("#3A2A20"), rough=0.5))
    frame.location = HOME + Vector((0.12, 0.605, 0.62 + 0.30))
    canvas = c.plane("homeCanvas", 0.26, 0.18, s.principled("canvas", c.linear("#B0673E"), rough=0.8))
    canvas.location = frame.location + Vector((0, -0.0105, 0.11))
    canvas.rotation_euler = (math.radians(90), 0, 0)

    # The lamp: a ceramic base, a drum shade that glows, a bulb lighting the room; dimmed twice as the iron goes in.
    # Small and near the strip: the plug and the lamp both fit between the titles and the strip over the 3D.
    lamp_at = Vector((HOME.x - 0.13, HOME.y + 0.47, top))
    c.lathe("homeLampBase", [(0.0, 0.0), (0.040, 0.0), (0.050, 0.04), (0.047, 0.11), (0.024, 0.16), (0.010, 0.175), (0.0, 0.175)], segments=48, mat=s.ceramic("homeLampBase", "#D8CDBE", gloss=0.7)).location = lamp_at
    c.curve("homeLampStem", [tuple(lamp_at + Vector((0, 0, 0.175))), tuple(lamp_at + Vector((0, 0, 0.235)))], 0.0035, s.metal("lampBrass", "#B08D57", rough=0.3))
    shade_mat = s.emission("homeShade", c.linear("#FFD3A0"), 3.2)
    w.home_shade = c.lathe("homeShade", [(0.100, 0.0), (0.080, 0.13), (0.078, 0.13), (0.098, 0.0)], segments=64, mat=shade_mat)
    w.home_shade.location = lamp_at + Vector((0, 0, 0.215))
    bulb = bpy.data.lights.new("homeBulb", "POINT")
    bulb.energy, bulb.color, bulb.shadow_soft_size = 0.0, (1.0, 0.80, 0.58), 0.03
    c.link(bpy.data.objects.new("homeBulb", bulb)).location = lamp_at + Vector((0, 0, 0.28))
    # Deep: the shade is white well below its full strength, so a shallow dip did not show. The room's warm key is the
    # lamp's light too and dims with it.
    flicker = ((0, 1.0), (t.plug + 2, 1.0), (t.plug + 3, 0.06), (t.plug + 5, 0.12), (t.plug + 7, 0.9), (t.plug + 9, 0.3), (t.plug + 11, 1.0))
    for f, k in flicker:
        c.key_socket(shade_mat, "emit", f, 3.2 * k, "Strength")
    for f, k in ((0, 0.0), (t.home[0] - 1, 0.0), (t.home[0], 1.0), *flicker[1:], (t.home[1] - 1, 1.0), (t.home[1], 0.0)):
        c.key(bulb, "energy", f, 9.0 * k)
    for name, offset, energy, size, color in (("homeKey", (-0.40, -0.55, 0.55), 5.0, 0.5, (1.0, 0.86, 0.70)), ("homeFill", (0.55, -0.60, 0.25), 1.2, 0.8, (1.0, 0.92, 0.82))):
        light = bpy.data.lights.new(name, "AREA")
        light.size, light.color = size, color
        o = c.link(bpy.data.objects.new(name, light))
        o.location = HOME + Vector((0.05, 0.30, 0.62)) + Vector(offset)
        c.look_at(o, HOME + Vector((0.05, 0.35, 0.68)))
        dims = [(f, 0.35 + 0.65 * k) for f, k in flicker[1:]] if name == "homeKey" else []
        for f, k in ((0, 0.0), (t.home[0] - 1, 0.0), (t.home[0], 1.0), *dims, (t.home[1] - 1, 1.0), (t.home[1], 0.0)):
            c.key(light, "energy", f, energy * k)

    # The power strip lying on the sideboard, its four sockets facing up (round recesses, two holes each).
    white = s.plastic("powerStrip", "#ECE8E0", gloss=0.35)
    recess = s.plastic("socketRecess", "#D6D1C7", gloss=0.2)
    hole = s.principled("socketHole", c.linear("#111214"), rough=0.6)
    yaw = math.radians(8)
    turn = Euler((0, 0, yaw)).to_matrix()
    strip_at = Vector((HOME.x + 0.03, HOME.y + 0.27, top))
    w.power_strip = c.rounded_box("powerStrip", (0.30, 0.066, 0.038), 0.008, mat=white)
    w.power_strip.location = strip_at
    w.power_strip.rotation_euler = (0, 0, yaw)
    sockets = [strip_at + turn @ Vector((x, 0, 0.038)) for x in (-0.105, -0.035, 0.035, 0.105)]
    for i, at in enumerate(sockets):
        disc = c.lathe(f"socket{i}", [(0.0, 0.0), (0.019, 0.0), (0.019, 0.0006), (0.0, 0.0006)], segments=40, mat=recess)
        disc.location = at
        for k, dx in enumerate((-0.0095, 0.0095)):
            c.lathe(f"socketHole{i}{k}", [(0.0, 0.0), (0.0026, 0.0), (0.0026, 0.0008), (0.0, 0.0008)], segments=16, mat=hole).location = at + turn @ Vector((dx, 0, 0.0001))
    switch = c.rounded_box("stripSwitch", (0.022, 0.030, 0.008), 0.003, mat=s.plastic("stripSwitch", "#5A5F66", gloss=0.3))
    switch.location = strip_at + turn @ Vector((0.168, 0, 0.026))
    switch.rotation_euler = (0, 0, yaw)

    def plug(name, at):
        """A round two-pin plug, its cord leaving from the top; returns the plug (origin at the pins' tips' level)."""
        mat = s.plastic(f"{name}Body", "#F1EEE7", gloss=0.4)
        body = c.lathe(name, [(0.0, 0.0), (0.0185, 0.0), (0.0190, 0.004), (0.0172, 0.030), (0.0080, 0.034), (0.0, 0.034)], segments=40, mat=mat)
        body.location = at
        pin_mat = s.metal(f"{name}Pins", "#C9CCD1", rough=0.25)
        for k, dx in enumerate((-0.0095, 0.0095)):
            pin = c.lathe(f"{name}Pin{k}", [(0.0, -0.019), (0.0024, -0.019), (0.0024, 0.0), (0.0, 0.0)], segments=16, mat=pin_mat)
            pin.location = turn @ Vector((dx, 0, 0))
            pin.parent = body
        return body

    cord_mat = s.principled("cord", c.linear("#EDEAE4"), rough=0.5)
    lamp_plug = plug("lampPlug", sockets[0] + Vector((0, 0, 0.0006)))
    c.curve("lampCord", [tuple(lamp_plug.location + Vector((0, 0, 0.034))), tuple(lamp_plug.location + Vector((-0.02, 0.05, 0.03))), tuple(lamp_at + Vector((0.03, 0.05, 0.004))), tuple(lamp_at + Vector((0.0, 0.06, 0.004)))], 0.0028, cord_mat)
    # The iron's plug: held 4.5 cm over its socket, then pushed in at "taktığında".
    seated = sockets[2] + Vector((0, 0, 0.0006))
    w.plug = iron_plug = plug("ironPlug", seated + Vector((0, 0, 0.045)))
    for f, dz in ((0, 0.045), (t.plug - 14, 0.045), (t.plug - 3, 0.020), (t.plug, 0.0)):
        c.key(iron_plug, "location", f, seated + Vector((0, 0, dz)))

    # The iron on a folded shirt, its soleplate pointed toward the lamp; a small light on it comes on once plugged in.
    shirt = c.rounded_box("shirt", (0.30, 0.22, 0.03), 0.012, mat=s.principled("shirt", c.linear("#E2DBCF"), rough=0.95))
    shirt.location = Vector((HOME.x + 0.18, HOME.y + 0.44, top))
    iron_at = shirt.location + Vector((0, 0, 0.03))
    sole = [(-0.11, -0.055), (0.03, -0.060), (0.10, -0.030), (0.135, 0.0), (0.10, 0.030), (0.03, 0.060), (-0.11, 0.055), (-0.118, 0.0)]
    w.iron = c.extrude("iron", sole, 0.0, 0.012, s.metal("ironSole", "#BFC4CA", rough=0.2))
    shell = c.extrude("ironShell", [(x * 0.92 - 0.004, y * 0.86) for x, y in sole], 0.012, 0.042, s.plastic("ironShell", "#9DC1D3", gloss=0.6))
    handle = c.curve("ironHandle", [(-0.10, 0.0, 0.050), (-0.10, 0.0, 0.090), (-0.04, 0.0, 0.105), (0.05, 0.0, 0.092), (0.08, 0.0, 0.056)], 0.011, s.plastic("ironHandle", "#E9EDF0", gloss=0.5))
    led_mat = s.emission("ironLight", c.linear("#FF9A3C"), 6.0, visible=0.0)
    led = c.rounded_box("ironLight", (0.010, 0.006, 0.002), 0.001, segments=2, mat=led_mat)
    led.location = (-0.06, 0.0, 0.054)
    s.fade(led_mat, ((t.plug, 0.0), (t.plug + 2, 1.0)))
    for part in (shell, handle, led):
        part.parent = w.iron
    w.iron.location = iron_at
    w.iron.rotation_euler = (0, 0, math.radians(150))
    # Bound with the plug up, where it is before t.plug.
    scene.frame_set(0)
    heel = w.iron.matrix_world @ Vector((-0.118, 0.0, 0.03))
    cord = c.curve("ironCord", [tuple(heel), tuple(heel + Vector((-0.06, -0.06, -0.025))), tuple(seated + Vector((0.03, -0.05, 0.03))), tuple(seated + Vector((0, 0, 0.079))), tuple(seated + Vector((0, 0, 0.079)))], 0.0028, cord_mat)
    # The cord's last two points ride on the plug.
    hook = cord.modifiers.new("plug", "HOOK")
    hook.object = iron_plug
    hook.vertex_indices_set([3, 4])
    hook.matrix_inverse = iron_plug.matrix_world.inverted()
    w.home_lamp_at = lamp_at + Vector((0, 0, 0.28))

    # From in front, slightly above: the plug and the strip low in the frame, the lamp up behind; sliding from the plug
    # toward the lamp. Focus on the plug until it is in, then on the lamp as it flickers.
    plug_at = seated + Vector((0, 0, 0.02))
    mid = plug_at.lerp(w.home_lamp_at, 0.5)
    cam, focus = s.camera(scene, "camU")
    for f, loc, target in ((t.utu, s.orbit(1.000, 14, 14, mid), mid), (t.mors - 1, s.orbit(0.980, -2, 16, mid), mid)):
        s.key_camera(cam, f, loc, target, (30, 5.6))
        c.key(cam.data, "shift_y", f, -0.14)
    for f, where in ((t.utu, plug_at), (t.plug + 1, plug_at), (t.plug + 5, w.home_lamp_at)):
        c.key(focus, "location", f, where)
    w.cams["camU"] = cam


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
    cam, objects, subject, hidden = framing(shot, t, w, frames)
    scene.camera = cam
    c.write_boxes(scene, cam, frames, objects, subject, cfg["out"], hidden=hidden)
    s.post(cfg)
    c.render(scene, cfg, shot, keys=[round(k * cfg["fps"]) for k in KEYS[shot]])


def framing(shot, t, w, frames):
    """The shot's camera (the field and the chip's light turned to it over frames) and, for write_boxes, its named
    objects, its subject by frame and what is hidden when."""
    cam = {
        "kanca": w.cam, "alan": w.cam, "ortam": w.cam_o, "halka": w.cam, "sarj": w.cam_e, "cip": w.cam_f, "soru": w.cam_f, "fener": w.cam_h, "kisma": w.cam_k, "okuma": w.cam_l,
        "cevap": w.cams["camJ"], "kullan": w.cams["camK2"], "dugme": w.cams["camD"], "basinca": w.cams["camB"], "zayif": w.cams["camZ"], "utu": w.cams["camU"],
        "mors": w.cams["camM"], "hisset": w.cams["camH2"], "sakli": w.cams["camS"], "dinle": w.cams["camL2"], "son": w.cams["camP"],
    }[shot]
    s.face_camera(w.field_pivot, cam, frames)
    s.face_camera(w.pad_pivot, cam, frames)
    s.aim(w.kick, cam, w.chip, 0.12, frames)

    def lines(pivot, local):
        return lambda dg: c.Lines([[pivot.matrix_world @ p for p in line] for line in local])

    def antenna(dg):
        return c.Lines([[w.card.matrix_world @ p for p in line] for line in w.antenna_local])

    def pts(obj):
        return lambda dg: c.object_points(obj, dg)

    xray = {
        "card": pts(w.card),
        "coil": lambda dg: w.coil_ring,
        "field": lines(w.field_pivot, w.field_local),
        "antenna": antenna,
        "chip": pts(w.chip),
        "terminal": pts(w.body),
        "readerBoard": pts(w.board),
    }
    die = {"die": pts(w.die), "button": pts(w.cap)}
    reader = {"readerChip": pts(w.reader_chip), "readerLeads": lambda dg: c.Lines(w.reader_leads)}
    cafe = {"card": pts(w.card), "terminal": pts(w.body), "screen": pts(w.screen)}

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
        # The outermost line, both sides: the reader's question reaches that far.
        "soru": {**xray, "fieldOuter": lines(w.field_pivot, w.field_local[:2])},
        "cevap": cafe,
        "dugme": {**die, "antenna": antenna, "card": pts(w.card)},
        "basinca": {**die, **xray},
        "utu": {"lamp": pts(w.home_shade), "iron": pts(w.iron), "plug": pts(w.plug), "powerStrip": pts(w.power_strip)},
        "mors": {**die, "antenna": antenna, "card": pts(w.card), "field": lines(w.field_pivot, w.field_local)},
        "hisset": {**xray, **reader},
        "dinle": {**xray, **reader},
        "son": {**cafe, "leds": lambda dg: [p for led in w.leds for p in c.object_points(led, dg)]},
    }.get(shot) or xray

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
        # The button with the die it sits on: alone it is a sixth of the frame, the die round it is what is filmed.
        if shot == "basinca":
            return ("close", ["button", "die"]) if f < t.basinca + 50 else ("medium", ["card", "antenna"])
        if shot == "mors":
            return ("close", ["button", "die"])
        if shot == "dinle":
            return ("medium", ["card", "field"]) if f < t.turn else ("close", ["coil", "readerChip"])
        if shot == "hisset":
            return ("medium", ["card", "coil"]) if f < t.hisset + 30 else ("medium", ["coil", "readerChip"])
        fixed = {
            "sarj": ("medium", ["phone", "pad"]),
            "cevap": ("medium", ["card"]),
            "kullan": ("medium", ["card", "field"]),
            "dugme": ("close", ["die"]),
            "zayif": ("medium", ["field", "card"]),
            "utu": ("medium", ["lamp", "plug"]),
            "sakli": ("medium", ["card", "field"]),
            # The terminal runs off the frame's left; the card and the approval on its screen are what is shown.
            "son": ("medium", ["card", "screen"]),
        }
        return fixed.get(shot, ("close", ["chip"]))

    def hidden(f):
        """Not on screen then, so no leader may end on it: inside the still opaque shell, faded out, not grown yet."""
        out = set()
        if f < t.dive + 12:
            out |= {"coil", "field"}
        if t.alan + 18 <= f < t.grow[0] + 6:
            out.add("field")
        return out & set(objects)

    return cam, objects, subject, hidden
