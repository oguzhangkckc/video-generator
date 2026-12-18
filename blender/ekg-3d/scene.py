"""EKG in 3D, 0–67.2 s: two sets, nine shots, one beat clock (out/ekg-3d/blender/beat.json, Remotion's own curve).

Set A, a dark room: a faceless training manikin's chest on a table, three electrodes and their leads, an unbranded
monitor, a pen battery; the chest turns to glass (X-ray) and shows the heart in it.
- oda (0–6.90): the monitor's trace and beep; the camera follows a lead down to an electrode on the chest.
- gogus (6.90–18.12): the glass chest, the heart beating; a slowed beat runs over its surface (8.93–12.46); rings
  from the heart reach the electrodes and a pulse runs down the leads (the strip is born at 14.0); electrode and battery.
- final (58.60–67.20): the chest turns opaque, the camera goes back along a lead to the monitor; the last frame is the
  first.

Set B, the heart alone on the project's navy: one model in two halves, the front one hinged on its left like a book
cover, the back one's face the section (chambers, walls, conduction paths). Three setups:
1. outside (saat, kasilma): the closed heart, the SA node on its surface, the wave over it, the ventricles squeezing;
2. section (yayilma, ozet, the end of emir): the front half open, the wave in the chambers;
3. inside the right atrium (kapi, the start of emir): the AV node, the gate, big in front.

Shapes come from the 2D body layer of videos/ekg/spec.json (heart outline, septa, AV line, conduction paths), at
U metres per flow unit; times from the voice (blender/kit/timing.py) and the beat clock; the look from blender/kit.
A shot script is one line: `scene.shoot("<shot>")`.
"""
import json
import math
import os
import sys
from types import SimpleNamespace

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import core as c  # noqa: E402
from kit import style as s  # noqa: E402
from kit.timing import Voice  # noqa: E402

SLUG = "ekg-3d"
U = 0.13 / 660  # metres per 2D flow unit: the heart outline is 660 units tall, a heart ~13 cm
HEART_2D = [(-150, -300), (-250, -250), (-300, -130), (-295, 0), (-265, 120), (-170, 240), (-30, 320), (110, 360), (230, 300), (310, 170), (330, 20), (300, -120), (230, -240), (120, -290), (20, -270), (-70, -295)]
AV_LINE = ((-360, 25), (380, -155))
IAS = ((20, -270), (-20, -60))
IVS = ((-10, 12), (108, 345))
SA_2D = (-178, -262)
AV_2D = (-40, -70)
PATHS_2D = {
    "internodal": [(-178, -262), (-150, -190), (-100, -120), (-55, -85)],
    "bachmann": [(-178, -262), (-80, -245), (60, -240), (200, -205)],
    "avNode": [(-55, -85), (-40, -70), (-28, -50), (-18, -30)],
    "his": [(-18, -30), (-12, -10), (-10, 12)],
    "rbb": [(-10, 12), (-30, 100), (-25, 190), (-70, 250), (-160, 225)],
    "lbb": [(-10, 12), (20, 90), (55, 190), (95, 290), (150, 320)],
    "lbbAnt": [(20, 90), (120, 70), (230, 110)],
    "pk1": [(-160, 225), (-235, 150), (-265, 50)],
    "pk2": [(-25, 190), (-120, 200), (-200, 130)],
    "pk3": [(150, 320), (240, 270), (300, 160), (315, 40)],
    "pk4": [(230, 110), (290, 30), (290, -60)],
    "pk5": [(55, 190), (170, 210), (250, 200)],
}
ATRIA_PATHS = ("internodal", "bachmann")
VENT_PATHS = ("his", "rbb", "lbb", "lbbAnt", "pk1", "pk2", "pk3", "pk4", "pk5")
HALF_DEPTH = 0.030  # front to back half of a ~6 cm deep heart
CUT = -0.0012  # conduction paths sit this far in front of the back half's cut face

P = s.PALETTE
COLORS = {
    "muscle": "#8C3A35",
    "cut": "#B9675C",
    "cavity": "#4C1B1E",
    "artery": "#A9443D",
    "vein": "#3E5B8C",
    "coronary": "#7A2622",
    "leaflet": "#E6C8BC",
    "manikin": "#CFC7BC",
    "table": "#2B2724",
    "pad": "#F1EFEA",
    "padRing": "#9EA6B0",
    "monitor": "#1E2228",
    "trace": "#2BE07A",
    "flow": "#DCE6F5",
    "battery": "#2D3238",
    "batteryBand": "#8E959E",
    "ghost": "#AEB8C6",
    "avNode": "#FFF1DC",
}
LEADS = {"ra": "#C9564B", "la": "#D9B44A", "ll": "#4FA66A"}
SHOTS = {
    "oda": (0.0, 6.9),
    "gogus": (6.9, 18.12),
    "saat": (18.12, 24.26),
    "yayilma": (24.26, 28.6),
    "kapi": (28.6, 37.86),
    "emir": (37.86, 43.39),
    "kasilma": (43.39, 51.38),
    "ozet": (51.38, 58.6),
    "final": (58.6, 67.2),
}
SET_A = ("oda", "gogus", "final")
# Key frames of each shot (seconds) for a fix round (--keys) and the lock-frame round.
KEYS = {
    "oda": [0.0, 3.4, 6.6],
    "gogus": [7.8, 10.0, 13.4, 15.5, 17.5],
    "saat": [18.2, 19.6, 21.3, 23.6],
    "yayilma": [24.4, 25.0, 26.4, 28.2],
    "kapi": [29.5, 32.0, 34.2, 36.5],
    "emir": [38.5, 41.2, 42.6],
    "kasilma": [43.6, 45.0, 47.0, 50.0],
    "ozet": [52.6, 54.4, 56.2, 57.9],
    "final": [59.5, 62.5, 66.0, 67.17],
}


def h3(p, y=0.0):
    """A 2D flow point (x right, y down) in the heart's frame: x right, z up, y into the screen (the front is -y)."""
    return Vector((p[0] * U, y, -p[1] * U))


def smooth01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(x, a, b):
    return smooth01((x - a) / (b - a)) if b != a else float(x >= a)


def bump(x, a, peak, b):
    return ramp(x, a, peak) * (1 - ramp(x, peak, b))


def closed_catmull(points, per):
    p = [Vector((x, y)) for x, y in points]
    n = len(p)
    out = []
    for i in range(n):
        a, b, c0, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for k in range(per):
            u = k / per
            q = 0.5 * (2 * b + (c0 - a) * u + (2 * a - 5 * b + 4 * c0 - d) * u * u + (3 * b - a - 3 * c0 + d) * u**3)
            out.append((q.x, q.y))
    return out


def catmull(points, per=6):
    """A smooth path through `points` (Catmull-Rom), `per` points per span."""
    p = [Vector(x) for x in points]
    p = [p[0] + (p[0] - p[1])] + p + [p[-1] + (p[-1] - p[-2])]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c0, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(per):
            u = k / per
            out.append(0.5 * (2 * b + (c0 - a) * u + (2 * a - 5 * b + 4 * c0 - d) * u * u + (3 * b - a - 3 * c0 + d) * u**3))
    out.append(p[-2])
    return [Vector(v) for v in out]


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def inset(poly, d):
    """The outline moved `d` inward (2D units; poly counter-clockwise or not, the inside is toward the centroid)."""
    cx, cy = centroid(poly)
    n = len(poly)
    out = []
    for i in range(n):
        a, b, nx = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        t = ((b - a).normalized() + (nx - b).normalized()).normalized()
        normal = Vector((-t.y, t.x))
        if normal.dot(Vector((cx, cy)) - b) < 0:
            normal = -normal
        out.append(tuple(b + normal * d))
    return out


def clip(poly, line, keep, gap):
    """Sutherland–Hodgman: the part of `poly` on the side of `line` holding point `keep`, at least `gap` from it."""
    a, b = Vector(line[0]), Vector(line[1])
    length = (b - a).length

    def dist(p):
        q = Vector(p)
        return ((b - a).x * (q - a).y - (b - a).y * (q - a).x) / length

    sign = 1 if dist(keep) > 0 else -1

    def inside(p):
        return sign * dist(p) >= gap

    out = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]
        if inside(q):
            if not inside(p):
                out.append(cross_at(p, q, sign, dist, gap))
            out.append(q)
        elif inside(p):
            out.append(cross_at(p, q, sign, dist, gap))
    return out


def cross_at(p, q, sign, dist, gap):
    dp, dq = sign * dist(p) - gap, sign * dist(q) - gap
    u = dp / (dp - dq)
    return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)


OUTLINE = closed_catmull(HEART_2D, 8)
CHAMBERS = {
    # (outer wall, kept side of the AV line and of the septum, septum, septum half-thickness), 2D units
    "ra": (22, (-200, -150), IAS, 10),
    "la": (22, (200, -200), IAS, 10),
    "rv": (28, (-200, 150), IVS, 22),
    "lv": (48, (220, 150), IVS, 22),
}


def chamber(name):
    wall, keep, septum, half = CHAMBERS[name]
    poly = inset(OUTLINE, wall)
    poly = clip(poly, AV_LINE, keep, 12)
    return clip(poly, septum, keep, half)


# ---------------------------------------------------------------------------------------------------------- materials


def heart_material(name, color, rough=0.42, coat=0.25, glow=1.0):
    """The heart's plastic with the beat's light on it: node values the shot keys per frame — "reachA" / "fadeA" (the
    atria's wave from the SA node, colour A), "reachB" / "fadeB" (the ventricles', colour B, from the top of the
    septum), each lit where the reach has passed, split at the AV plane. Positions in the heart's frame (Object)."""
    mat = s.principled(name, c.linear(color), rough=rough, coat=coat)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    body = out.inputs["Surface"].links[0].from_socket
    pos = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def value(n, v=0.0):
        node = nodes.new("ShaderNodeValue")
        node.name = n
        node.outputs[0].default_value = v
        return node.outputs[0]

    def op(kind, a, b=None):
        n = nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                links.new(v, n.inputs[i])
        return n.outputs[0]

    def vdist(point):
        n = nodes.new("ShaderNodeVectorMath")
        n.operation = "DISTANCE"
        links.new(pos, n.inputs[0])
        n.inputs[1].default_value = point
        return n.outputs["Value"]

    def soft(v, lo, hi):
        n = nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
        links.new(v, n.inputs["Value"])
        return n.outputs["Result"]

    # Signed distance to the AV plane (the 2D AV line through the depth), metres: + on the atria's side.
    (ax, ay), (bx, by) = AV_LINE
    a, b = h3((ax, ay)), h3((bx, by))
    nrm = Vector((-(b - a).z, 0, (b - a).x)).normalized()
    if nrm.dot(h3((0, -300)) - a) < 0:
        nrm = -nrm
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    sub = nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    links.new(pos, sub.inputs[0])
    sub.inputs[1].default_value = a
    links.new(sub.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = nrm
    side = dot.outputs["Value"]
    atria = soft(side, -0.002, 0.002)
    vent = op("SUBTRACT", 1.0, atria)

    edge = 0.004
    lit_a = soft(op("SUBTRACT", op("MULTIPLY", value("reachA"), 560 * U), vdist(h3(SA_2D))), -edge, edge)
    lit_b = soft(op("SUBTRACT", op("MULTIPLY", value("reachB"), 420 * U), vdist(h3((10, 60)))), -edge, edge)
    amount_a = op("MULTIPLY", op("MULTIPLY", lit_a, atria), value("fadeA"))
    amount_b = op("MULTIPLY", op("MULTIPLY", lit_b, vent), value("fadeB"))
    em_a = nodes.new("ShaderNodeEmission")
    em_a.inputs["Color"].default_value = c.linear(CFG_COLORS["secondary"])
    links.new(op("MULTIPLY", amount_a, 1.5 * glow), em_a.inputs["Strength"])
    em_b = nodes.new("ShaderNodeEmission")
    em_b.inputs["Color"].default_value = c.linear(CFG_COLORS["you"])
    links.new(op("MULTIPLY", amount_b, 1.5 * glow), em_b.inputs["Strength"])
    add1 = nodes.new("ShaderNodeAddShader")
    links.new(body, add1.inputs[0])
    links.new(em_a.outputs[0], add1.inputs[1])
    add2 = nodes.new("ShaderNodeAddShader")
    links.new(add1.outputs[0], add2.inputs[0])
    links.new(em_b.outputs[0], add2.inputs[1])
    links.new(add2.outputs[0], out.inputs["Surface"])
    return mat


CFG_COLORS = {"secondary": "#3FD8E6", "you": "#FFB547", "space": "#0B1220"}


# ------------------------------------------------------------------------------------------------------------- heart


def shell(name, rings, mats):
    """A closed solid through rings (same count each): the first ring's cap flat (material 1, the cut face), the last
    closed on a point. Smooth sides, a sharp rim round the cut."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(verts, verts[1:]):
        for i in range(n):
            f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            f.smooth = True
    mid = sum((v.co for v in verts[0]), Vector()) / n
    centre = bm.verts.new(mid)
    for i in range(n):
        f = bm.faces.new((verts[0][(i + 1) % n], verts[0][i], centre))
        f.material_index = 1
    last = verts[-1]
    tip = bm.verts.new(sum((v.co for v in last), Vector()) / n + Vector((0, 0.0015 if last[0].co.y > 0 else -0.0015, 0)))
    for i in range(n):
        f = bm.faces.new((last[i], last[(i + 1) % n], tip))
        f.smooth = True
    for e in bm.edges:
        if any(f.material_index == 1 for f in e.link_faces) and any(f.material_index == 0 for f in e.link_faces):
            e.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new(name, mesh))
    for m in mats:
        mesh.materials.append(m)
    return obj


def heart_rings(sign, k=14):
    """Rings of one half: the outline at y 0, shrinking toward its centre along an ellipse to the front (sign -1) or
    back (+1); the middle ring is the outline itself, so the cut face is the 2D heart exactly."""
    cx, cy = centroid(OUTLINE)
    rings = []
    for i in range(k + 1):
        phi = math.radians(89) * (i / k) ** 0.8
        scale = math.cos(phi) ** 0.55
        y = sign * HALF_DEPTH * math.sin(phi)
        rings.append([h3((cx + (x - cx) * scale, cy + (yy - cy) * scale), y) for x, yy in OUTLINE])
    return rings


def bowl(name, poly, depth, sign, mat):
    """A cavity cutter: the chamber outline, deepening like a bowl from just in front of the cut face."""
    cx, cy = centroid(poly)
    steps = [(-0.004, 1.0), (0.0, 1.0), (0.3, 0.92), (0.6, 0.74), (0.85, 0.47), (1.0, 0.16)]
    rings = []
    for t, k in steps:
        y = sign * (t * depth if t > 0 else t)
        rings.append([h3((cx + (x - cx) * k, cy + (yy - cy) * k), y) for x, yy in poly])
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(poly)
    for a, b in zip(verts, verts[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for ring in (verts[0], verts[-1]):
        centre = bm.verts.new(sum((v.co for v in ring), Vector()) / n)
        for i in range(n):
            bm.faces.new((ring[i], ring[(i + 1) % n], centre))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    obj = c.link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


def carve(obj, cutters):
    """The half with the chambers cut out of its face (exact boolean, the cutters' material on the new faces),
    baked into the mesh so a shape key can squeeze it."""
    coll = bpy.data.collections.new(f"{obj.name}Cutters")
    for k in cutters:
        for col in list(k.users_collection):
            col.objects.unlink(k)
        coll.objects.link(k)
    mod = obj.modifiers.new("chambers", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.operand_type = "COLLECTION"
    mod.collection = coll
    mod.solver = "EXACT"
    mod.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.remove(mod)
    old = obj.data
    obj.data = baked
    bpy.data.meshes.remove(old)
    for k in cutters:
        bpy.data.objects.remove(k)
    for p in baked.polygons:
        p.use_smooth = p.material_index != 1


def squeeze_keys(obj):
    """Shape keys "atria" and "vent": the walls on each side of the AV plane drawn toward their chamber's middle
    (a contraction seen from outside and from inside a chamber)."""
    (ax, ay), (bx, by) = AV_LINE
    a, b = h3((ax, ay)), h3((bx, by))
    nrm = Vector((-(b - a).z, 0, (b - a).x)).normalized()
    if nrm.dot(h3((0, -300)) - a) < 0:
        nrm = -nrm
    obj.shape_key_add(name="basis")
    for name, centre, amount, sign in (("atria", h3((0, -170)), 0.10, 1), ("vent", h3((40, 150)), 0.12, -1)):
        key = obj.shape_key_add(name=name, from_mix=False)
        for v, kv in zip(obj.data.vertices, key.data):
            side = (v.co - a).dot(nrm) * sign
            w = smooth01((side + 0.004) / 0.012)
            d = v.co - centre
            kv.co = v.co - Vector((d.x * amount, d.y * amount * 0.6, d.z * amount)) * w


def ray_front(obj, p2, from_back=False):
    """Where a 2D point meets the half's outer surface along the depth (its own frame)."""
    origin = h3(p2, 0.2 if from_back else -0.2)
    direction = Vector((0, -1 if from_back else 1, 0))
    hit, loc, normal, _ = obj.ray_cast(origin, direction)
    return (loc, normal) if hit else (h3(p2), Vector((0, 1 if from_back else -1, 0)))


def vessel(name, points, radius, mat):
    """A vessel tube through `points`, its open ends closed by round caps: [tube, cap, cap]."""
    path = catmull(points, 8)
    obj = c.tube(name, path, radius, mat, sides=20, closed=False)
    return [obj] + [blob(f"{name}Cap", end, (radius, radius, radius), mat) for end in (path[0], path[-1])]


def blob(name, at, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
    o = bpy.context.active_object
    o.name = name
    o.location = at
    o.scale = size
    o.rotation_euler = rot
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    return o


def build_heart(root, w):
    """The heart in its own frame under `root` (an empty the set places): two carved halves, the hinge, vessels,
    auricles, coronaries, the conduction paths on the section, the SA and AV nodes. Fills `w` and returns it."""
    mats = {k: heart_material(f"heart{k.title()}", COLORS[k], **opts) for k, opts in (("muscle", {}), ("cut", {"rough": 0.55, "coat": 0.0}), ("cavity", {"rough": 0.5, "coat": 0.1, "glow": 0.3}))}
    w.heart_mats = list(mats.values())
    artery = s.principled("artery", c.linear(COLORS["artery"]), rough=0.4, coat=0.25)
    vein = s.principled("vein", c.linear(COLORS["vein"]), rough=0.4, coat=0.25)
    coronary = s.principled("coronary", c.linear(COLORS["coronary"]), rough=0.4, coat=0.2)

    back = shell("heartBack", heart_rings(+1), [mats["muscle"], mats["cut"]])
    front = shell("heartFront", heart_rings(-1), [mats["muscle"], mats["cut"]])
    for half, sign in ((back, +1), (front, -1)):
        cutters = [bowl(f"{half.name}_{k}", chamber(k), HALF_DEPTH * (0.62 if k in ("ra", "la") else 0.7), sign, mats["cavity"]) for k in CHAMBERS]
        cutters.append(bowl(f"{half.name}_valve", VALVE_2D, HALF_DEPTH * 0.45, sign, mats["cavity"]))
        carve(half, cutters)
        squeeze_keys(half)
    back.parent = root
    hinge = c.link(bpy.data.objects.new("hinge", None))
    hinge.parent = root
    hinge.location = h3((min(x for x, _ in OUTLINE) + 4, 40), 0.0)
    front.parent = hinge
    front.matrix_parent_inverse = Matrix.Translation(-hinge.location)
    w.back, w.front, w.hinge = back, front, hinge

    def on_front(*objs):
        for o in objs:
            o.parent = hinge
            o.matrix_parent_inverse = Matrix.Translation(-hinge.location)

    def on_back(*objs):
        for o in objs:
            o.parent = root

    # Great vessels: aorta (behind, arching to the left and back), pulmonary trunk (in front, forking), SVC, IVC.
    aorta = vessel("aorta", [h3((30, -250), 0.006), h3((40, -360), 0.004), h3((70, -455), 0.010), h3((150, -480), 0.024), h3((215, -420), 0.036), h3((225, -300), 0.040)], 0.0105, artery)
    on_back(*aorta)
    for i, (x, lean) in enumerate(((55, -0.15), (105, 0.0), (150, 0.18))):
        top = h3((x, -470 - 8 * (i == 1)), 0.008 + 0.006 * i)
        stub = vessel(f"branch{i}", [top + Vector((lean * 0.002, 0, -0.004)), top + Vector((lean * 0.006, 0, 0.012)), top + Vector((lean * 0.010, 0, 0.022))], 0.0038 - 0.0004 * i, artery)
        on_back(*stub)
    trunk = vessel("pulmonary", [h3((95, -205), -0.016), h3((110, -300), -0.013), h3((105, -370), -0.006)], 0.0098, vein)
    on_front(*trunk)
    for name, end in (("pulmonaryR", h3((-30, -385), 0.020)), ("pulmonaryL", h3((240, -365), 0.014))):
        branch = vessel(name, [h3((105, -370), -0.006), (h3((105, -370), -0.006) + end) / 2 + Vector((0, 0, 0.006)), end], 0.0072, vein)
        on_front(*branch)
    svc = vessel("svc", [h3((-150, -280), 0.006), h3((-155, -390), 0.008), h3((-160, -500), 0.008)], 0.0080, vein)
    on_back(*svc)
    ivc = vessel("ivc", [h3((-190, 170), 0.012), h3((-200, 260), 0.014)], 0.0075, vein)
    on_back(*ivc)
    w.aorta_path, w.trunk_path = catmull([h3(p, y) for p, y in (((30, -250), 0.006), ((40, -360), 0.004), ((70, -455), 0.010), ((150, -480), 0.024))], 8), catmull([h3((95, -205), -0.016), h3((110, -300), -0.013), h3((105, -370), -0.006)], 8)

    # Auricles: flat lobes on the front at the top, over the vessels' roots.
    right_aur = blob("auricleR", h3((-95, -250), -0.016), (0.022, 0.009, 0.014), mats["muscle"], (0.0, math.radians(-20), math.radians(10)))
    left_aur = blob("auricleL", h3((215, -215), -0.012), (0.018, 0.008, 0.012), mats["muscle"], (0.0, math.radians(25), math.radians(-15)))
    for o in (right_aur, left_aur):
        on_front(o)

    # Coronaries in the grooves of the front surface: the right one along the AV groove, the LAD along the septum.
    def groove(points2d, name):
        pts = []
        for p in points2d:
            loc, normal = ray_front(front, p)
            pts.append(loc + normal * 0.0010)
        on_front(*vessel(name, pts, 0.0024, coronary))

    groove([(-300, 10), (-220, -10), (-140, -32), (-60, -52)], "rca")
    groove([(-10, 12), (30, 140), (80, 280), (108, 345)], "lad")
    groove([(40, -80), (140, -100), (260, -130)], "lcx")

    # The section's paths and nodes, on the back half's face.
    w.paths = {}
    for pid, pts in PATHS_2D.items():
        color = CFG_COLORS["secondary"] if pid in ATRIA_PATHS else (COLORS["avNode"] if pid == "avNode" else CFG_COLORS["you"])
        line = s.line_material(f"path_{pid}", c.linear(color), 5.0, base=1.0, visible=1.0)
        # Faint: in the close-ups the unlit roads read as already lit at 0.35.
        track = s.emission(f"track_{pid}", c.linear(color), 0.1)
        path = catmull([h3(p, CUT) for p in pts], 6)
        lit = c.tube(f"path_{pid}", path, 0.0011, line, sides=10, closed=False)
        dim = c.tube(f"track_{pid}", [p + Vector((0, 0.0002, 0)) for p in path], 0.0007, track, sides=8, closed=False)
        on_back(lit)
        on_back(dim)
        w.paths[pid] = SimpleNamespace(lit=lit, mat=line, track=track, points=path)
    w.sa_section = node_glow("saSection", h3(SA_2D, CUT), 0.0030, CFG_COLORS["secondary"])
    on_back(w.sa_section.obj)
    # In the right atrium's floor by the septum, where the gate is: seen from inside the chamber.
    w.av = node_glow("avNode", h3((-32, -62), 0.003), 0.0032, COLORS["avNode"])
    on_back(w.av.obj)
    loc, normal = ray_front(front, SA_2D)
    w.sa_surface = node_glow("saSurface", loc + normal * 0.0015, 0.0034, CFG_COLORS["secondary"])
    on_front(w.sa_surface.obj)

    for o in [w.sa_section.obj, w.av.obj, w.sa_surface.obj] + [p.lit for p in w.paths.values()]:
        o.visible_shadow = False
    w.vessels = aorta + trunk + svc
    w.heart_points = sparse_points(back, 6) + sparse_points(front, 6)
    return w


VALVE_2D = [(-205, -10), (-185, -40), (-110, -55), (-85, -30), (-100, 10), (-180, 25)]


def node_glow(name, at, radius, color):
    mat = s.emission(name, c.linear(color), 6.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=radius, location=at)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    return SimpleNamespace(obj=o, mat=mat)


def sparse_points(obj, every):
    return [v.co.copy() for i, v in enumerate(obj.data.vertices) if i % every == 0]


# --------------------------------------------------------------------------------------------------------- beat state

PERIOD = 60000 / 72


def beat_state(ms, keys):
    """What the heart shows at beat clock `ms` (ms after the SA node fires, in its period): the 2D body's timeline."""
    ph = ms % PERIOD
    k = keys
    return {
        "sa": 0.3 + 0.7 * max(0.0, 1 - ph / 140),
        "reachA": ramp(ph, k["saFire"], k["atriaDone"]) * 1.0,
        # Dimmed once the wave has crossed, so the AV node is the brightest thing while it holds the beat.
        "fadeA": (1 - 0.6 * ramp(ph, k["atriaDone"], k["atriaDone"] + 40)) * (1 - ramp(ph, k["hisDone"], k["hisDone"] + 120)),
        "av": ramp(ph, k["avArrive"] - 10, k["avArrive"]) * (1 - ramp(ph, k["avLeave"], k["avLeave"] + 20)),
        "reachB": ramp(ph, k["hisDone"], k["ventDone"]),
        "fadeB": 1 - ramp(ph, k["tStart"], k["tEnd"]),
        "internodal": min(1.0, max(0.0, (ph - k["saFire"]) / (k["avArrive"] - k["saFire"]))),
        "bachmann": min(1.0, max(0.0, (ph - k["saFire"]) / (k["atriaDone"] - k["saFire"]))),
        "avNode": min(1.0, max(0.0, (ph - k["avArrive"]) / (k["avLeave"] - k["avArrive"]))),
        "bundle": min(1.0, max(0.0, (ph - k["avLeave"]) / (k["hisDone"] - k["avLeave"]))),
        "purkinje": min(1.0, max(0.0, (ph - k["hisDone"]) / (k["ventDone"] - k["hisDone"]))),
        "atria": bump(ph, 125, 148, 260),
        "vent": bump(ph, k["ventDone"], 345, 520),
        "ph": ph,
    }


def key_heart(w, f, st, waves=True, paths=True, squeeze=True):
    for mat in w.heart_mats:
        for n in ("reachA", "fadeA", "reachB", "fadeB"):
            v = st[n] if waves else 0.0
            c.key_socket(mat, n, f, v)
    c.key_socket(w.sa_surface.mat, "emit", f, 6.0 * st["sa"], socket="Strength")
    c.key_socket(w.sa_section.mat, "emit", f, 6.0 * st["sa"], socket="Strength")
    c.key_socket(w.av.mat, "emit", f, 1.2 + 7.0 * st["av"], socket="Strength")
    groups = {"internodal": "internodal", "bachmann": "bachmann", "avNode": "avNode", "his": "bundle", "rbb": "bundle", "lbb": "bundle", "lbbAnt": "bundle"}
    for pid, p in w.paths.items():
        grow = st[groups.get(pid, "purkinje")] if paths else 0.0
        fade = 1.0
        if pid in ATRIA_PATHS or pid == "avNode":
            fade = 1 - ramp(st["ph"], 300, 420) if grow >= 1 else 1.0
        elif grow >= 1:
            fade = 1 - ramp(st["ph"], 420, 560)
        c.key_socket(p.mat, "grow", f, grow + (0.002 if grow > 0 else -0.01))
        c.key_socket(p.mat, "fade", f, fade)
    for half in (w.back, w.front):
        keys = half.data.shape_keys.key_blocks
        for n in ("atria", "vent"):
            keys[n].value = st[n] if squeeze else 0.0
            keys[n].keyframe_insert("value", frame=f)


# ------------------------------------------------------------------------------------------------- materials (light)


def mask_material(name, color, strength, build):
    """Emission seen only where `build(nodes, links, u)` (u: the tube's UV along it) gives 1; transparent elsewhere
    (strength 0 alone would draw black)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(nodes.new("ShaderNodeTexCoord").outputs["UV"], sep.inputs[0])
    shown, power = build(nodes, links, sep.outputs["X"])
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c.linear(color)
    mul = nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = strength
    links.new(power, mul.inputs[0])
    links.new(mul.outputs[0], em.inputs["Strength"])
    mix = nodes.new("ShaderNodeMixShader")
    links.new(shown, mix.inputs[0])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    links.new(em.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return mat


def _math(nodes, links, kind, a, b=None):
    n = nodes.new("ShaderNodeMath")
    n.operation = kind
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            links.new(v, n.inputs[i])
    return n.outputs[0]


def _value(nodes, name, v):
    n = nodes.new("ShaderNodeValue")
    n.name = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def sweep_material(name, color, strength):
    """A monitor's trace: drawn up to the cursor at u = "sweep", fading with age, a gap just ahead of the cursor."""
    def build(nodes, links, u):
        age = _math(nodes, links, "FRACT", _math(nodes, links, "ADD", _math(nodes, links, "SUBTRACT", _value(nodes, "sweep", 0.0), u), 1.0))
        shown = _math(nodes, links, "LESS_THAN", age, 0.9)
        fresh = _math(nodes, links, "POWER", _math(nodes, links, "SUBTRACT", 1.0, age), 3.0)
        return shown, _math(nodes, links, "ADD", 0.55, _math(nodes, links, "MULTIPLY", fresh, 1.6))
    return mask_material(name, color, strength, build)


def pulse_material(name, color, strength):
    """A band of light at u = "sweep" running along a lead; nothing outside it."""
    def build(nodes, links, u):
        d = _math(nodes, links, "ABSOLUTE", _math(nodes, links, "SUBTRACT", u, _value(nodes, "sweep", -1.0)))
        band = nodes.new("ShaderNodeMapRange")
        band.interpolation_type = "SMOOTHSTEP"
        band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.0, 0.07
        band.inputs["To Min"].default_value, band.inputs["To Max"].default_value = 1.0, 0.0
        links.new(d, band.inputs["Value"])
        return band.outputs["Result"], band.outputs["Result"]
    return mask_material(name, color, strength, build)


def rim_material(name, color, strength):
    """A pale ring: a sphere lit only at its rim (where it turns from the camera), node "fade" 0 … 1."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    facing = nodes.new("ShaderNodeLayerWeight").outputs["Facing"]
    rim = _math(nodes, links, "POWER", facing, 4.0)
    amount = _math(nodes, links, "MULTIPLY", rim, _value(nodes, "fade", 0.0))
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c.linear(color)
    em.inputs["Strength"].default_value = strength
    mix = nodes.new("ShaderNodeMixShader")
    links.new(amount, mix.inputs[0])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    links.new(em.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return mat


def arrow(name, length, radius, mat):
    """A flow arrow along +z, its tip at z = length."""
    shaft = 0.62 * length
    o = c.lathe(name, [(0.0, 0.0), (radius, 0.0), (radius, shaft), (radius * 2.4, shaft), (0.0, length)], 24, mat)
    o.visible_shadow = False
    return o


def move_along(obj, path, frames, f0, f1, root=None):
    """Key `obj` along `path` (points in the heart's frame) from frame f0 to f1, its +z on the path's direction."""
    total = [0.0]
    for a, b in zip(path, path[1:]):
        total.append(total[-1] + (b - a).length)
    for f in range(max(frames[0], int(f0) - 1), min(frames[1], int(f1) + 1) + 1):
        u = min(1.0, max(0.0, (f - f0) / (f1 - f0))) * total[-1]
        i = max(0, min(len(path) - 2, next((k for k, d in enumerate(total) if d > u), len(path) - 1) - 1))
        seg = (u - total[i]) / max(1e-9, total[i + 1] - total[i])
        at = path[i].lerp(path[i + 1], min(1.0, max(0.0, seg)))
        obj.location = at
        obj.rotation_euler = (path[i + 1] - path[i]).to_track_quat("Z", "Y").to_euler()
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------------------------------------------------ set A

TORSO_BASE = 0.025
TORSO = [(0.000, 0.148, 0.098), (0.080, 0.152, 0.102), (0.160, 0.164, 0.110), (0.240, 0.174, 0.112), (0.300, 0.186, 0.106), (0.345, 0.196, 0.096), (0.378, 0.192, 0.082), (0.398, 0.165, 0.066), (0.410, 0.105, 0.056), (0.420, 0.060, 0.050), (0.470, 0.052, 0.048), (0.495, 0.050, 0.046)]
HEART_AT = Vector((0.015, 0.0, TORSO_BASE + 0.205))
LEAD_AT = {"ra": (-0.105, 0.335), "la": (0.110, 0.335), "ll": (0.100, 0.105)}
MONITOR_AT = Vector((0.36, -0.17, 0.0))
MONITOR_YAW = math.radians(24)
BATTERY_AT = Vector((0.215, -0.085, 0.0))
SWEEP_BEATS = 3


def loft(name, rings, mat, dome=0.0):
    """A closed smooth solid through rings of points (bottom to top, the same count each), capped at both ends."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(verts, verts[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for ring, lift, flip in ((verts[0], 0.0, True), (verts[-1], dome, False)):
        mid = sum((v.co for v in ring), Vector()) / n
        centre = bm.verts.new(mid + Vector((0, 0, lift)))
        for i in range(n):
            tri = (ring[i], ring[(i + 1) % n], centre)
            bm.faces.new(tuple(reversed(tri)) if flip else tri)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = c.link(bpy.data.objects.new(name, mesh))
    mesh.materials.append(mat)
    return obj


def superellipse(a, b, z, n=2.6, count=56, chest=0.0):
    pts = []
    for i in range(count):
        t = 2 * math.pi * i / count
        ct, st = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(ct) ** (2 / n), ct)
        y = b * math.copysign(abs(st) ** (2 / n), st)
        if y < 0 and chest:
            y -= chest * math.exp(-(((abs(x) - 0.075) / 0.045) ** 2))
        pts.append((x, y, z))
    return pts


def ecg_mv(ph):
    """The 2D strip's waveform (src/kit/scenes/trace/waveform.ts) at `ph` ms into a beat, in mV."""
    def hump(x, a, b, amp):
        return 0.0 if x <= a or x >= b else amp * math.sin(math.pi * (x - a) / (b - a)) ** 2
    q0, q1 = 175.0, 250.0
    d = q1 - q0
    pts = [(q0, 0.0), (q0 + 0.15 * d, -0.1), (q0 + 0.4 * d, 1.2), (q0 + 0.68 * d, -0.3), (q1, 0.0)]
    spike = 0.0
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= ph <= xb:
            spike = ya + (ph - xa) / (xb - xa) * (yb - ya)
    return hump(ph, 0, 90, 0.15) + spike + hump(ph, 350, 500, 0.3)


def build_room(scene, cfg, w):
    """Set A: the table, the manikin's chest with the heart in it, electrodes and leads, the monitor, the battery."""
    hdri = os.path.join(cfg["assets"], "warm_bar", "warm_bar_2k.exr")
    # Half-way to a dark wall: the bar's bricks and bottles drew the eye away from the chest.
    s.world(scene, hdri, 150, flat=c.shown("#1C1A1D"))["flat"].default_value = 0.6
    stone = s.stone("table", COLORS["table"], scale=6.0)
    table = c.rounded_box("table", (1.8, 1.2, 0.04), 0.004, mat=stone)
    table.location.z = -0.04
    dark = s.plastic("base", P["device"], gloss=0.3)
    base = c.rounded_box("pedestal", (0.27, 0.19, TORSO_BASE), 0.004, mat=dark)

    skin = s.principled("manikin", c.linear(COLORS["manikin"]), rough=0.55, coat=0.15, alpha=1.0)
    s.ghost(skin, COLORS["ghost"], facing=(0.75, 1.0), strength=1.2)
    rings = [superellipse(a, b, TORSO_BASE + z, chest=0.016 if 0.15 < z < 0.34 else 0.0) for z, a, b in TORSO]
    torso = loft("torso", rings, skin, dome=0.01)
    sub = torso.modifiers.new("smooth", "SUBSURF")
    sub.levels = sub.render_levels = 2
    # A training manikin, not a vase: the shoulders end in short rounded arm stumps. The head stays faceless but for a
    # nose: a blind viewer of the plain egg took the electrodes for being on the manikin's back.
    for side in (-1, 1):
        blob(f"shoulder{side}", (side * 0.190, 0.004, TORSO_BASE + 0.335), (0.050, 0.064, 0.068), skin, (0, math.radians(side * 12), 0))
    blob("head", (0.0, 0.006, TORSO_BASE + 0.585), (0.074, 0.088, 0.106), skin)
    blob("nose", (0.0, -0.078, TORSO_BASE + 0.572), (0.013, 0.020, 0.024), skin, (math.radians(-12), 0, 0))
    w.torso, w.skin = torso, skin
    w.torso_points = [Vector(p) for ring in rings[::2] for p in ring[::4]]

    root = c.link(bpy.data.objects.new("heartRoot", None))
    root.location = HEART_AT
    w.root = root
    build_heart(root, w)

    # Electrodes: foam pads with a snap, on the chest where a ray from the front meets it.
    dg = bpy.context.evaluated_depsgraph_get()
    pad = s.principled("pad", c.linear(COLORS["pad"]), rough=0.8)
    ring_mat = s.principled("padRing", c.linear(COLORS["padRing"]), rough=0.6)
    snap = s.metal("snap", "#C9CDD2", rough=0.25)
    jack = MONITOR_AT + Matrix.Rotation(MONITOR_YAW, 3, "Z") @ Vector((-0.125, 0.0, 0.09))
    w.pads, w.leads, w.pulses = {}, {}, {}
    for k, (x, z) in LEAD_AT.items():
        hit, loc, normal, _ = torso.ray_cast(Vector((x, -0.5, TORSO_BASE + z)), Vector((0, 1, 0)), depsgraph=dg)
        rot = normal.to_track_quat("Z", "Y").to_euler()
        disc = c.lathe(f"pad_{k}", [(0.0, 0.0), (0.021, 0.0), (0.021, 0.0012), (0.0195, 0.0017), (0.0, 0.0017)], 48, pad)
        rim = c.lathe(f"padRing_{k}", [(0.0105, 0.0017), (0.0125, 0.0017), (0.0125, 0.0019), (0.0105, 0.0019)], 48, ring_mat)
        stud = c.lathe(f"stud_{k}", [(0.0, 0.0), (0.0045, 0.0), (0.0045, 0.0025), (0.0031, 0.0031), (0.0031, 0.0046), (0.0037, 0.0052), (0.0, 0.0057)], 32, snap)
        for o, lift in ((disc, 0.0002), (rim, 0.0002), (stud, 0.0017)):
            o.location = loc + normal * lift
            o.rotation_euler = rot
        top = loc + normal * 0.0075
        down = Vector((0, -0.006, -1)).normalized()
        path = catmull([top, top + normal * 0.018, top + normal * 0.03 + down * 0.05, Vector((x * 0.7 + 0.06, -0.165, 0.03)), Vector((jack.x - 0.10, jack.y - 0.03, 0.006)), Vector((jack.x - 0.03, jack.y, 0.02)), jack], 8)
        lead = s.plastic(f"lead_{k}", LEADS[k], gloss=0.5)
        w.leads[k] = SimpleNamespace(obj=c.curve(f"lead_{k}", [tuple(p) for p in path], 0.0017, lead, resolution=3), path=path)
        mat = pulse_material(f"pulse_{k}", CFG_COLORS["secondary"], 7.0)
        c.tube(f"pulse_{k}", path, 0.0021, mat, sides=10, closed=False).visible_shadow = False
        w.pulses[k] = mat
        w.pads[k] = SimpleNamespace(obj=disc, at=loc.copy(), normal=normal.copy())

    # The monitor: an unbranded bedside screen, a sweeping trace and the rate.
    mon = c.link(bpy.data.objects.new("monitorRoot", None))
    mon.location, mon.rotation_euler = MONITOR_AT, (0, 0, MONITOR_YAW)
    body_mat = s.plastic("monitor", COLORS["monitor"], gloss=0.4)
    parts = [
        (c.rounded_box("monitorFoot", (0.13, 0.10, 0.012), 0.004, mat=body_mat), (0, 0.01, 0)),
        (c.rounded_box("monitorNeck", (0.035, 0.025, 0.06), 0.004, mat=body_mat), (0, 0.02, 0.012)),
        (c.rounded_box("monitorBody", (0.25, 0.075, 0.175), 0.012, mat=body_mat), (0, 0, 0.065)),
    ]
    for o, at in parts:
        o.parent = mon
        o.location = at
    w.monitor = parts[-1][0]
    glass = c.link(bpy.data.objects.new("screenRoot", None))
    glass.parent = mon
    glass.location = (0, -0.0381, 0.065 + 0.0905)
    glass.rotation_euler = (math.radians(90), 0, 0)
    screen = c.plane("screen", 0.212, 0.128, s.screen("screen", "#07120C", 1.0))
    screen.parent = glass
    w.screen = screen
    trace_pts = []
    span = SWEEP_BEATS * PERIOD
    for i in range(0, 721):
        ms = span * i / 720
        trace_pts.append(Vector((-0.095 + 0.175 * i / 720, -0.022 + 0.030 * ecg_mv(ms % PERIOD), 0.0008)))
    w.trace_mat = sweep_material("trace", COLORS["trace"], 3.2)
    trace = c.tube("trace", trace_pts, 0.0007, w.trace_mat, sides=6, closed=False)
    trace.parent = glass
    rate_mat = s.emission("rate", c.linear(COLORS["trace"]), 2.4)
    rate = c.text("rate", "72", 0.030, c.font(), rate_mat, align="RIGHT")
    rate.parent = glass
    rate.location = (0.098, 0.040, 0.0006)
    w.jack = jack

    # The pen battery (AA, 50.5 × 14.5 mm), unbranded: a dark wrap, a grey band, the metal tip.
    wrap = s.plastic("battery", COLORS["battery"], gloss=0.6)
    band = s.plastic("batteryBand", COLORS["batteryBand"], gloss=0.6)
    tip = s.metal("batteryTip", "#C9CDD2", rough=0.2)
    cell = c.lathe("battery", [(0.0, 0.0), (0.00725, 0.0), (0.00725, 0.0490), (0.0062, 0.0502), (0.0, 0.0502)], 48, wrap)
    ring = c.lathe("batteryBand", [(0.00733, 0.036), (0.00733, 0.046)], 48, band)
    nub = c.lathe("batteryTip", [(0.0, 0.0), (0.0028, 0.0), (0.0028, 0.0016), (0.0, 0.0016)], 24, tip)
    for o, z in ((cell, 0.0), (ring, 0.0), (nub, 0.0502)):
        o.location = BATTERY_AT + Vector((0, 0, z))
    w.battery = cell

    # Rings from the heart to the skin at each beat.
    w.rings = []
    for i in range(3):
        mat = rim_material(f"ring{i}", "#BFEFF5", 2.2)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=HEART_AT)
        o = bpy.context.active_object
        o.name = f"ring{i}"
        o.visible_shadow = False
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = True
        o.scale = (0.01,) * 3
        w.rings.append(SimpleNamespace(obj=o, mat=mat))

    target = Vector((0.08, -0.08, 0.16))
    rig = {k: {**v, "offset": tuple(x * 2.4 for x in v["offset"]), "energy": v["energy"] * 6.0, "size": v["size"] * 2.0} for k, v in s.LIGHTS.items()}
    w.lights = s.three_point(target, rig=rig, ground=[table])
    s.table_lamp("lamp", (-0.46, 0.55, 0.0), height=0.42, shade=0.10, glow=4.0, energy=40.0, lit=[table])
    return w


def build_studio(scene, cfg, w):
    """Set B: the heart alone at the origin on the project's navy."""
    navy = c.shown(CFG_COLORS["bgBottom"])
    hdri = os.path.join(cfg["assets"], "warm_bar", "warm_bar_2k.exr")
    nodes = s.world(scene, hdri, 150, flat=navy)
    nodes["flat"].default_value = 1.0
    nodes["strength"].default_value = 1.0
    root = c.link(bpy.data.objects.new("heartRoot", None))
    w.root = root
    build_heart(root, w)
    w.lights = s.three_point((0.0, 0.0, 0.0))
    return w


# ---------------------------------------------------------------------------------------------------------- timeline


def timeline(cfg):
    fps = cfg["fps"]
    with open(os.path.join(cfg["root"], "out", SLUG, "blender", "beat.json"), encoding="utf8") as fh:
        beat = json.load(fh)
    voice = Voice(cfg["root"], SLUG, fps)
    frames = {k: (round(a * fps), round(b * fps) - 1) for k, (a, b) in SHOTS.items()}
    return SimpleNamespace(fps=fps, beat=beat["beat"], keys=beat["keys"], fire=round(beat["fire"] * fps), frames=frames, voice=voice, f=lambda sec: round(sec * fps))


def beat_at(t, f):
    return t.beat[min(len(t.beat) - 1, max(0, f))]


# ----------------------------------------------------------------------------------------------------------- cameras


def view(dist, az, el, target, lens, sy=960):
    """A camera key `dist` metres from `target` (s.orbit), aimed so that `target` lands at screen y `sy` (the subject
    band of the Reels layout is y 280–820 while the strip is up)."""
    target = Vector(target)
    loc = s.orbit(dist, az, el, target)
    return aimed(loc, target, lens, sy)


def aimed(loc, target, lens, sy=960):
    mm = lens[0]
    theta = math.atan((960 - sy) / 960 * (s.SENSOR / 2) / mm)
    d = Vector(target) - Vector(loc)
    right = d.normalized().cross(Vector((0, 0, 1))).normalized()
    up = right.cross(d.normalized()).normalized()
    return SimpleNamespace(loc=Vector(loc), aim=Vector(target) - up * d.length * math.tan(theta), lens=lens, focus=Vector(target))


def shifted(key, by):
    return SimpleNamespace(loc=key.loc + by, aim=key.aim + by, lens=key.lens, focus=key.focus + by)


def key_cam(cam, focus, f, k):
    cam.location = k.loc
    c.look_at(cam, k.aim)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    c.key(cam.data, "lens", f, k.lens[0])
    c.key(cam.data.dof, "aperture_fstop", f, k.lens[1])
    focus.location = k.focus
    focus.keyframe_insert("location", frame=f)


def room_keys(w):
    """Set A's camera keys by shot (seconds → key), in world metres."""
    bpy.context.view_layer.update()
    screen = w.screen.matrix_world.translation.copy()
    la = w.pads["la"].at
    path = w.leads["la"].path
    n = len(path)
    start = view(0.46, -14, 7, screen, (50, 2.8), sy=760)
    # Low in frame, the shoulder line under the title: the cream chest behind it hid the hook's last title.
    electrode = view(0.40, -4, 4, la + Vector((0.035, 0.0, 0.0)), (55, 4.0), sy=960)
    heart = view(0.62, -3, 8, HEART_AT, (55, 5.6), sy=560)
    end = room_keys_static()
    return {
        "oda": [(0.0, start), (2.2, view(0.42, -11, 9, screen, (50, 2.8), sy=760)), (3.4, view(0.42, -8, 10, path[int(0.8 * n)], (50, 3.5), sy=760)), (4.9, view(0.40, -6, 11, path[int(0.4 * n)], (50, 4.0), sy=740)), (6.9, electrode)],
        "gogus": [(6.9, electrode), (8.0, heart), (12.46, view(0.58, 2, 8, HEART_AT, (55, 5.6), sy=560)), (14.0, view(1.25, 4, 10, (0.02, -0.06, TORSO_BASE + 0.22), (50, 8.0), sy=550)), (15.4, view(1.30, 10, 10, (0.12, -0.06, TORSO_BASE + 0.10), (50, 8.0), sy=520)), (18.12, end)],
        "final": [(58.6, heart), (60.8, view(0.32, -4, 12, la, (55, 4.0), sy=700)), (63.6, view(0.40, -6, 11, path[int(0.5 * n)], (50, 4.0), sy=740)), (66.4, start), (67.2, start)],
        "_end": end,
    }


def studio_keys(gogus_end):
    """Set B's camera keys by shot, in the heart's frame (its root at the origin)."""
    first = shifted(gogus_end, -HEART_AT)
    av = h3((-32, -62), 0.003)
    return {
        "saat": [(18.12, first), (19.6, view(0.74, -22, 10, h3((0, -60)), (50, 5.6), sy=640)), (22.4, view(0.80, -30, 12, h3((-60, -120)), (50, 5.6), sy=560)), (24.26, view(0.80, -34, 12, h3((-60, -120)), (50, 5.6), sy=560))],
        "yayilma": [(24.26, view(1.30, -28, 10, h3((20, -20)), (85, 8.0), sy=560)), (25.6, view(1.25, -4, 2, h3((20, -20)), (85, 8.0), sy=560)), (26.8, view(1.10, -2, 2, h3((-60, -100)), (85, 8.0), sy=560)), (28.6, view(0.30, 0, 2, h3((-120, -150), 0.004), (60, 11.0), sy=600))],
        # At the room's doorway, in front of the cut face: from inside the cavity its walls were one flat glow.
        "kapi": [(28.6, view(0.30, 0, 2, h3((-120, -150), 0.004), (60, 11.0), sy=600)), (29.8, view(0.09, -35, 25, av, (35, 8.0), sy=560)), (33.5, view(0.07, -30, 20, av, (35, 8.0), sy=560)), (35.2, view(0.10, -20, 15, h3((-120, 40), 0.004), (35, 8.0), sy=600)), (37.86, view(0.11, -15, 12, h3((-100, 60), 0.004), (35, 8.0), sy=600))],
        "emir": [(37.86, view(0.11, -15, 12, h3((-100, 60), 0.004), (35, 8.0), sy=600)), (39.5, view(0.09, -10, 10, av, (35, 8.0), sy=600)), (40.67, view(0.18, 0, 4, av, (50, 8.0), sy=600)), (43.39, view(0.50, -4, 3, h3((30, 150)), (70, 8.0), sy=560))],
        "kasilma": [(43.39, view(1.05, 58, 6, h3((60, 60)), (70, 8.0), sy=560)), (51.38, view(1.00, 46, 8, h3((60, 60)), (70, 8.0), sy=560))],
        "ozet": [(51.38, view(1.25, -3, 2, h3((20, -20)), (85, 8.0), sy=560)), (58.6, view(1.21, -2, 2, h3((20, -20)), (85, 8.0), sy=560))],
    }


# ---------------------------------------------------------------------------------------------------------- animate


def summary_state(sec, k):
    """ozet: each part lights as its name is said (the strip's labels): atria, the gate, the ventricles, then fading."""
    def env(a, b):
        return ramp(sec, a, a + 0.3) * (1 - ramp(sec, b - 0.3, b))
    top, gate, low, prep = env(51.8, 53.5), env(53.7, 55.2), env(55.4, 56.9), ramp(sec, 57.1, 57.3) * (1 - ramp(sec, 57.3, 58.5))
    return {
        "sa": 0.3, "reachA": 1.0, "fadeA": top, "av": gate, "reachB": 1.0, "fadeB": max(low, prep),
        "internodal": top, "bachmann": top, "avNode": gate, "bundle": low, "purkinje": low, "atria": 0.0, "vent": 0.0, "ph": 200.0,
    }


def animate(shot, t, w, frames):
    f0, f1 = frames[0] - 1, frames[1] + 1
    for f in range(f0, f1 + 1):
        ms = beat_at(t, f)
        st = beat_state(ms, t.keys)
        sec = f / t.fps
        if shot in SET_A:
            key_heart(w, f, st, waves=8.93 <= sec <= 12.9, paths=False, squeeze=True)
            c.key_socket(w.trace_mat, "sweep", f, (ms % (SWEEP_BEATS * PERIOD)) / (SWEEP_BEATS * PERIOD))
        elif shot == "saat":
            on = f >= t.fire
            key_heart(w, f, st, waves=on, paths=on, squeeze=on)
        elif shot == "ozet":
            key_heart(w, f, summary_state(sec, t.keys))
        else:
            key_heart(w, f, st)
    if shot in SET_A:
        c.linear_keys(w.trace_mat.node_tree)
        xray = {"oda": [(0.0, 1.0, 0.0), (6.6, 1.0, 0.0), (6.9, 0.8, 0.3)], "gogus": [(6.9, 0.8, 0.3), (7.6, 0.12, 1.0)], "final": [(58.6, 0.12, 1.0), (59.2, 0.12, 1.0), (60.6, 1.0, 0.0)]}[shot]
        for sec, alpha, ghost in xray:
            c.key_socket(w.skin, "alpha", t.f(sec), alpha)
            c.key_socket(w.skin, "ghost", t.f(sec), ghost)
    if shot == "gogus":
        beats_ring(t, w, frames)
    hinge = {"yayilma": [(24.3, 0.0), (25.3, -160.0)], "kapi": [(0, -160.0)], "emir": [(0, -160.0)], "ozet": [(0, -160.0)]}.get(shot, [(0, 0.0)])
    for sec, deg in hinge:
        w.hinge.rotation_euler = (0, 0, math.radians(deg))
        w.hinge.keyframe_insert("rotation_euler", index=2, frame=t.f(sec))
    if shot == "kapi":
        flow = s.emission("flow", c.linear(COLORS["flow"]), 3.0, visible=0.0)
        path = catmull([h3((-195, -170), 0.010), h3((-150, -40), 0.010), h3((-140, 20), 0.008), h3((-130, 130), 0.011)], 8)
        for i in range(3):
            a = arrow(f"flow{i}", 0.010, 0.0009, flow)
            a.parent = w.root
            start = 35.0 + 0.55 * i
            move_along(a, path, frames, t.f(start), t.f(start + 1.5))
        s.fade(flow, [(t.f(34.9), 0.0), (t.f(35.1), 1.0), (t.f(37.6), 1.0), (t.f(37.85), 0.0)])
    if shot == "kasilma":
        flow = s.emission("flow", c.linear(COLORS["flow"]), 3.0, visible=0.0)
        tips = [(h3((105, -478), 0.008) + Vector((0, 0, 0.022)), Vector((0, 0, 1))), (h3((240, -365), 0.014), Vector((0.8, 0.2, 0.3)).normalized()), (h3((-30, -385), 0.020), Vector((-0.8, 0.3, 0.3)).normalized())]
        for i, (tip, d) in enumerate(tips):
            for j in range(2):
                a = arrow(f"out{i}{j}", 0.012, 0.0011, flow)
                a.parent = w.root
                start = 43.85 + 0.45 * j
                move_along(a, [tip, tip + d * 0.04], frames, t.f(start), t.f(start + 0.9))
        s.fade(flow, [(t.f(43.8), 0.0), (t.f(43.95), 1.0), (t.f(45.0), 1.0), (t.f(45.3), 0.0)])


def beats_ring(t, w, frames):
    """gogus: from 12.46 s, at each R peak a ring leaves the heart, reaches the skin, and a pulse runs down the leads."""
    fps = t.fps
    peaks = [f for f in range(t.f(12.46), t.f(15.3)) if f > 0 and (beat_at(t, f) - t.keys["hisDone"] - 30) // PERIOD > (beat_at(t, f - 1) - t.keys["hisDone"] - 30) // PERIOD]
    for r in w.rings:
        c.key_socket(r.mat, "fade", frames[0], 0.0)
    for k in w.pulses.values():
        c.key_socket(k, "sweep", frames[0], -1.0)
    for i, f in enumerate(peaks):
        r = w.rings[i % len(w.rings)]
        for df, size, fade in ((-1, 0.01, 0.0), (0, 0.03, 0.9), (round(0.45 * fps), 0.20, 0.6), (round(0.6 * fps), 0.25, 0.0)):
            r.obj.scale = (size,) * 3
            r.obj.keyframe_insert("scale", frame=f + df)
            c.key_socket(r.mat, "fade", f + df, fade)
        for k in w.pulses.values():
            a, b = f + round(0.35 * fps), f + round(0.95 * fps)
            c.key_socket(k, "sweep", a - 1, -1.0)
            c.key_socket(k, "sweep", a, 0.0)
            c.key_socket(k, "sweep", b, 1.1)
            c.key_socket(k, "sweep", b + 1, -1.0)
    for k in w.pulses.values():
        c.linear_keys(k.node_tree)


# ---------------------------------------------------------------------------------------------------------- framing


def framing(shot, t, w, frames, cam, focus):
    """Keys the shot's camera and returns, for write_boxes, its named objects, its subject by frame and what is hidden."""
    if shot in SET_A:
        keys = room_keys(w)[shot]
    else:
        keys = studio_keys(GOGUS_END)[shot]
    for sec, k in keys:
        key_cam(cam, focus, t.f(sec) if sec < SHOTS[shot][1] else frames[1] + 1, k)
    cam.data.clip_start = 0.002 if shot not in SET_A else 0.01

    def pts(obj, local=None):
        return lambda dg: [obj.matrix_world @ p for p in local] if local is not None else c.object_points(obj, dg)

    def heart(dg):
        n = len(w.heart_points) // 2
        return [w.back.matrix_world @ p for p in w.heart_points[:n]] + [w.front.matrix_world @ p for p in w.heart_points[n:]]

    def section(poly):
        return lambda dg: [w.root.matrix_world @ h3(p, 0.0) for p in poly]

    atria = clip(OUTLINE, AV_LINE, (0, -300), 0)
    vent = clip(OUTLINE, AV_LINE, (0, 300), 0)
    # Lazy per shot: set B has no monitor, set A no section nodes.
    objects = {
        "oda": lambda: {"monitor": pts(w.monitor), "screen": pts(w.screen), "torso": lambda dg: w.torso_points, "electrode": pts(w.pads["la"].obj), "cable": lambda dg: c.Lines([list(w.leads["la"].path)])},
        "gogus": lambda: {"torso": lambda dg: w.torso_points, "heart": heart, "electrode": lambda dg: [p for k in w.pads.values() for p in c.object_points(k.obj, dg)], "cable": lambda dg: c.Lines([list(l.path) for l in w.leads.values()]), "battery": pts(w.battery)},
        "saat": lambda: {"heart": heart, "sa": pts(w.sa_surface.obj)},
        "yayilma": lambda: {"heart": heart, "section": section(OUTLINE), "sa": pts(w.sa_section.obj), "av": pts(w.av.obj)},
        "kapi": lambda: {"av": pts(w.av.obj), "valve": lambda dg: [w.root.matrix_world @ h3(p, 0.004) for p in VALVE_2D]},
        "emir": lambda: {"av": pts(w.av.obj), "his": lambda dg: [w.root.matrix_world @ p for p in w.paths["his"].points], "section": section(OUTLINE)},
        "kasilma": lambda: {"heart": heart, "ventricles": section(vent)},
        "ozet": lambda: {"section": section(OUTLINE), "atria": section(atria), "av": pts(w.av.obj), "ventricles": section(vent)},
        "final": lambda: {"monitor": pts(w.monitor), "screen": pts(w.screen), "torso": lambda dg: w.torso_points},
    }[shot]()

    def sec(f):
        return f / t.fps

    def subject(f):
        x = sec(f)
        return {
            "oda": ("medium", ["monitor"]) if x < 3.0 else ("close", ["electrode"]),
            "gogus": ("close", ["electrode"]) if x < 7.5 else ("close", ["heart"]) if x < 12.6 else ("wide", ["torso", "heart"]) if x < 15.2 else ("medium", ["heart", "battery"]),
            "saat": ("medium", ["heart"]) if x < 20.0 else ("medium", ["heart", "sa"]),
            "yayilma": ("medium", ["section"]),
            "kapi": ("close", ["av"]),
            "emir": ("close", ["av"]) if x < 40.67 else ("medium", ["his", "section"]),
            "kasilma": ("medium", ["heart"]),
            "ozet": ("medium", ["section"]),
            "final": ("close", ["heart"]) if x < 60.0 else ("close", ["torso"]) if x < 63.5 else ("medium", ["monitor"]),
        }[shot]

    def hidden(f):
        x = sec(f)
        if shot == "oda" or (shot == "gogus" and x < 7.3) or (shot == "final" and x > 59.8):
            return ["heart"] if "heart" in objects else []
        return []

    return objects, subject, hidden


GOGUS_END = None


def shoot(shot):
    """Build the shot's set and render it: its frames, its camera, its boxes for qa and the label leaders."""
    global GOGUS_END
    cfg = c.read_config()
    CFG_COLORS.update(cfg["colors"])
    t = timeline(cfg)
    frames = tuple(cfg["frames"]) if cfg["frames"] else t.frames[shot]
    scene = c.reset_scene()
    c.setup_render(scene, cfg, samples=32)
    scene.frame_start, scene.frame_end = frames
    s.glow(scene)
    w = SimpleNamespace()
    if shot in SET_A:
        build_room(scene, cfg, w)
    else:
        # The cut from the glass chest keeps the heart where it was on screen: set A's last camera, relative to the heart.
        GOGUS_END = room_keys_static()
        build_studio(scene, cfg, w)
    cam, focus = s.camera(scene, "cam")
    objects, subject, hidden = framing(shot, t, w, frames, cam, focus)
    animate(shot, t, w, frames)
    scene.camera = cam
    c.write_boxes(scene, cam, frames, objects, subject, cfg["out"], hidden=hidden)
    s.post(cfg)
    c.render(scene, cfg, shot, keys=[round(k * cfg["fps"]) for k in KEYS[shot]])


def room_keys_static():
    """gogus's last camera key without building set A (its target is a fixed point of the set). The table sits above
    the strip's panel here, so the battery beside the chest stays in sight."""
    return view(1.27, 11, 10, (0.12, -0.06, TORSO_BASE + 0.10), (50, 8.0), sy=520)


# ---------------------------------------------------------------------------------------------------------- previews


def objects_preview():
    """Tur 0's object check: the closed heart, the open section, the monitor and an electrode, each alone on grey,
    no text, for a viewer who is asked only "what is this?" (out/ekg-3d/blender/nesne/*.png)."""
    cfg = c.read_config()
    CFG_COLORS.update(cfg["colors"])
    out = os.path.join(cfg["out"])
    os.makedirs(out, exist_ok=True)

    def still(scene, cam, name):
        scene.camera = cam
        scene.render.filepath = os.path.join(out, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    def grey(scene):
        wd = bpy.data.worlds.new("grey")
        wd.use_nodes = True
        wd.node_tree.nodes["Background"].inputs["Color"].default_value = c.linear("#3A3F46")
        wd.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
        scene.world = wd

    scene = c.reset_scene()
    c.setup_render(scene, {**cfg, "preview": True}, samples=32)
    w = SimpleNamespace()
    build_studio(scene, cfg, w)
    grey(scene)
    st = beat_state(0.0, {"saFire": 0, "avArrive": 50, "atriaDone": 90, "avLeave": 150, "hisDone": 175, "ventDone": 250, "tStart": 350, "tEnd": 500})
    key_heart(w, 1, st, waves=False, paths=False, squeeze=False)
    scene.frame_set(1)
    cam, focus = s.camera(scene, "cam")
    k = view(0.42, -25, 10, h3((20, -60)), (50, 8.0))
    key_cam(cam, focus, 1, k)
    still(scene, cam, "kalp")
    w.hinge.rotation_euler = (0, 0, math.radians(-160))
    w.hinge.keyframe_insert("rotation_euler", index=2, frame=1)
    k = view(0.95, -3, 2, h3((20, -60)), (85, 8.0))
    key_cam(cam, focus, 1, k)
    scene.frame_set(1)
    still(scene, cam, "kesit")

    scene = c.reset_scene()
    c.setup_render(scene, {**cfg, "preview": True}, samples=32)
    w = SimpleNamespace()
    build_room(scene, cfg, w)
    c.key_socket(w.trace_mat, "sweep", 1, 0.62)
    cam, focus = s.camera(scene, "cam")
    bpy.context.view_layer.update()
    key_cam(cam, focus, 1, view(0.42, -12, 8, w.screen.matrix_world.translation.copy(), (50, 4.0)))
    scene.frame_set(1)
    still(scene, cam, "monitor")
    key_cam(cam, focus, 1, view(0.20, -6, 10, w.pads["la"].at, (55, 5.6)))
    scene.frame_set(1)
    still(scene, cam, "elektrot")
    key_cam(cam, focus, 1, view(1.3, 8, 10, (0.06, -0.06, TORSO_BASE + 0.20), (50, 8.0)))
    scene.frame_set(1)
    still(scene, cam, "oda")

