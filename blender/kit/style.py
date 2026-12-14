"""The 3D visual language of the footage shots (STYLE.md "3D görsel dil"). A new shot starts from these values:

- The foreground is cool or neutral and the background holds a warm practical light (a lamp, out of focus) for a cool /
  warm contrast; the project's orange (`you`) is only an accent (titles, the card antenna).
- Real objects are lit, never self-lit: plastic, metal, ceramic, stone. Only what really emits light emits (a status
  light, a screen, a bulb, a diagram line), and only that glows: the bloom reads the emission pass alone.
- Three-point light: a clear key, a rim that separates the subject from the background, a soft fill.
- One camera body (36 mm sensor, vertical) with three lens / depth-of-field presets.
"""
import json
import math
import os

import bpy
from mathutils import Vector

from . import core as c

PALETTE = {
    "backdrop": "#141920",
    "counter": "#5B626C",
    "ceramic": "#ECECE8",
    "stoneware": "#3E454F",
    "device": "#1F2329",
    "deviceKey": "#353B45",
    # A lighter reader top on the dark body: a contact shadow on the body itself is dark on dark and does not show.
    "devicePad": "#4E555F",
    "card": "#E4E1DA",
    "cardLines": "#D0CCC3",
    "chip": "#D2AC52",
    "screen": "#0E1828",
    "screenText": "#F2F5FA",
    "ok": "#2BE07A",
    "bokeh": "#D7E3F5",
    "lamp": "#FFD9AE",
}

# Offsets from the subject in metres for a camera in front of it (on -y, looking toward +y); energy in W.
LIGHTS = {
    "key": {"offset": (-0.30, -0.16, 0.42), "energy": 4.5, "size": 0.35, "color": (1.0, 0.97, 0.93)},
    "rim": {"offset": (0.14, 0.40, 0.16), "energy": 3.2, "size": 0.10, "color": (0.84, 0.91, 1.0)},
    "fill": {"offset": (0.42, -0.36, 0.20), "energy": 1.6, "size": 0.60, "color": (0.90, 0.94, 1.0)},
}

# The HDRI only gives reflections and a soft background: low, desaturated and cooled.
WORLD = {"strength": 0.22, "saturation": 0.12, "tint": "#C8D4E6"}

# lens mm, f-stop: hero = the object in its place (shallow), detail = moving in, diagram = flat, all in focus.
SENSOR = 36.0
LENSES = {"hero": (50, 2.2), "detail": (55, 4.0), "diagram": (70, 8.0)}

# Bloom on the emission pass only, so a lit object never gets a halo.
GLOW = {"strength": 0.9, "size": 0.55, "threshold": 0.0}

# ffmpeg vignette (scripts/blender.mjs): frame-shaped, so the bottom third keeps ~94 % at the caption band.
VIGNETTE = {"angle": "PI/5", "aspect": "9/16"}


def plastic(name, color, gloss=0.5, lines=None, alpha=None):
    """Plastic: roughness and clear coat from `gloss` (0 satin … 1 polished). lines=(hex, count): a fine printed
    pattern of wavy lines over the UVs (no logo, no brand), a few percent of contrast; node "lines", its RGBA B the
    line colour (key it to `color` to fade the pattern)."""
    mat = principled(name, c.linear(color), rough=0.6 - 0.42 * gloss, coat=0.55 * gloss, alpha=alpha)
    if lines:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        bsdf = nodes.get("Principled BSDF")
        uv = nodes.new("ShaderNodeTexCoord")
        wave = nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "DIAGONAL"
        wave.wave_profile = "SIN"
        wave.inputs["Scale"].default_value = lines[1]
        wave.inputs["Distortion"].default_value = 3.0
        wave.inputs["Detail"].default_value = 1.0
        wave.inputs["Detail Scale"].default_value = 0.6
        sharp = nodes.new("ShaderNodeValToRGB")
        sharp.color_ramp.elements[0].position = 0.82
        sharp.color_ramp.elements[1].position = 0.97
        mix = nodes.new("ShaderNodeMix")
        mix.name = "lines"
        mix.data_type = "RGBA"
        c.socket(mix, "A", "RGBA").default_value = c.linear(color)
        c.socket(mix, "B", "RGBA").default_value = c.linear(lines[0])
        links.new(uv.outputs["UV"], wave.inputs["Vector"])
        links.new(wave.outputs["Fac"], sharp.inputs["Fac"])
        links.new(sharp.outputs["Color"], c.socket(mix, "Factor", "VALUE"))
        links.new(c.socket(mix, "Result", "RGBA", outputs=True), bsdf.inputs["Base Color"])
    return mat


def metal(name, color, rough=0.35, alpha=None):
    return principled(name, c.linear(color), rough=rough, metal=1.0, alpha=alpha)


def ceramic(name, color=PALETTE["ceramic"], gloss=0.8):
    """Glazed (gloss 1) to unglazed stoneware (0). A glossy rim catches bright highlights: keep it out of the title."""
    return principled(name, c.linear(color), rough=0.55 - 0.35 * gloss, coat=0.6 * gloss)


def stone(name, color, scale=18.0):
    """A neutral counter: honed stone, a soft noise of ±6 % in colour and roughness, no strong reflection."""
    mat = principled(name, c.linear(color), rough=0.55)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    ramp = nodes.new("ShaderNodeValToRGB")
    r, g, b, _ = c.linear(color)
    ramp.color_ramp.elements[0].color = (r * 0.88, g * 0.88, b * 0.88, 1)
    ramp.color_ramp.elements[1].color = (r * 1.12, g * 1.12, b * 1.12, 1)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.48
    rough.inputs["To Max"].default_value = 0.62
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, alpha=None):
    """Principled material. alpha: a Value node named "alpha" the shot keyframes (dithered transparency, the X-ray)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if alpha is not None:
        value = nodes.new("ShaderNodeValue")
        value.name = "alpha"
        value.outputs[0].default_value = alpha
        mat.node_tree.links.new(value.outputs[0], bsdf.inputs["Alpha"])
    return mat


def emission(name, color, strength, visible=1.0):
    """What really gives light (a status light, a bulb, a diagram line). Node "emit" holds colour and strength,
    node "fade" (1 shown, 0 gone) mixes it with Transparent: strength 0 would render black, not invisible."""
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


def screen(name, color=PALETTE["screen"], strength=1.0):
    """A display: an unlit emissive panel (it glows a little, like a real backlight), fadable like `emission`."""
    return emission(name, c.linear(color), strength)


def fade(mat, frames_values):
    for f, v in frames_values:
        c.key_socket(mat, "fade", f, v)


def line_material(name, color, strength, dashes=0, duty=0.35, base=0.25, visible=0.0, marks=1.0):
    """Light along a core.tube (UV u 0 → 1 along it): a field line, an antenna, a current. Value nodes the shot keys:
    "fade" (0 gone … 1 shown), "grow" (drawn up to u = grow), "phase" (`dashes` marks per loop move toward growing u
    as it grows: `flow`), "marks" (0 an even glow at `base` × strength … 1 the marks, `duty` of each lit), "sweep" (a
    bright band at u = sweep, none outside 0…1) and "boost" (× strength: a flash)."""
    mat = emission(name, color, strength, 1.0)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes["fade"].name = "mix"

    def value(n, v):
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

    def smooth(v, lo, hi, out_lo, out_hi):
        n = nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = out_lo, out_hi
        links.new(v, n.inputs["Value"])
        return n.outputs["Result"]

    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(nodes.new("ShaderNodeTexCoord").outputs["UV"], sep.inputs[0])
    u = sep.outputs["X"]
    shown = op("MULTIPLY", value("fade", visible), op("LESS_THAN", u, value("grow", 1.0)))
    links.new(shown, nodes["mix"].inputs[0])
    lit = smooth(op("FRACT", op("SUBTRACT", op("MULTIPLY", u, float(max(dashes, 1))), value("phase", 0.0))), 1 - duty, 1.0, base, 1.0)
    pattern = op("ADD", base, op("MULTIPLY", op("SUBTRACT", lit, base), value("marks", marks if dashes else 0.0)))
    band = smooth(op("ABSOLUTE", op("SUBTRACT", u, value("sweep", -1.0))), 0.0, 0.05, 2.0, 0.0)
    total = op("MULTIPLY", op("MULTIPLY", op("ADD", pattern, band), value("boost", 1.0)), strength)
    links.new(total, nodes["emit"].inputs["Strength"])
    return mat


def flow(mat, start, end, marks_per_second, turn=None, phase=0.0):
    """Move a line_material's marks at a constant speed from frame `start` to `end`, one way or, with `turn` (frames),
    reversing after every `turn` frames (an alternating field or current). Returns the phase reached at `end`, to go on
    from it."""
    step = marks_per_second / bpy.context.scene.render.fps
    c.key_socket(mat, "phase", start, phase)
    f, sign = start, 1
    while f < end:
        nxt = min(end, f + turn) if turn else end
        phase += sign * (nxt - f) * step
        c.key_socket(mat, "phase", nxt, phase)
        f, sign = nxt, (-sign if turn else sign)
    c.linear_keys(mat.node_tree)
    return phase


def ghost(mat, color, facing=(0.88, 1.0), strength=1.0):
    """The X-ray of a plastic part: its "alpha" key takes the body to dark glass, and its edge, where the surface turns
    away from the camera, lights up by node "ghost" (Value, 0 off … 1), so its outline still reads. The edge light is
    added to the material (Add Shader): it shows however clear the body has become."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    out = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    body = out.inputs["Surface"].links[0].from_socket
    weight = nodes.new("ShaderNodeLayerWeight")
    edge = nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value, edge.inputs["From Max"].default_value = facing
    links.new(weight.outputs["Facing"], edge.inputs["Value"])
    amount = nodes.new("ShaderNodeValue")
    amount.name = "ghost"
    amount.outputs[0].default_value = 0.0
    times = nodes.new("ShaderNodeMath")
    times.operation = "MULTIPLY"
    links.new(edge.outputs["Result"], times.inputs[0])
    links.new(amount.outputs[0], times.inputs[1])
    scaled = nodes.new("ShaderNodeMath")
    scaled.operation = "MULTIPLY"
    scaled.inputs[1].default_value = strength
    links.new(times.outputs[0], scaled.inputs[0])
    em = nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c.linear(color)
    links.new(scaled.outputs[0], em.inputs["Strength"])
    add = nodes.new("ShaderNodeAddShader")
    links.new(body, add.inputs[0])
    links.new(em.outputs[0], add.inputs[1])
    links.new(add.outputs[0], out.inputs["Surface"])
    return mat


def keyed_location(obj, frame):
    """Where a keyframed object is at `frame`, from its f-curves (no frame change, no depsgraph)."""
    loc = obj.location.copy()
    for fc in c.fcurves(obj):
        if fc.data_path == "location":
            loc[fc.array_index] = fc.evaluate(frame)
    return loc


def face_camera(pivot, cam, frames):
    """Turn `pivot` about its z every frame so its local xz plane stands across `cam`'s view: lines drawn in one plane
    through an axis of symmetry (a coil's field, the same in every such plane) never show edge-on. The pivot stays put
    and the camera moves only by its own keys (keyed_location); the pivot has no parent."""
    at = pivot.location.copy()
    last = None
    for f in range(frames[0], frames[1] + 1):
        d = keyed_location(cam, f) - at
        a = math.atan2(d.x, -d.y)
        if last is not None:
            a = last + (a - last + math.pi) % (2 * math.pi) - math.pi
        pivot.rotation_euler = (0.0, 0.0, a)
        pivot.keyframe_insert("rotation_euler", index=2, frame=f)
        last = a
    c.linear_keys(pivot)


def world(scene, hdri, rotation_deg, flat=None):
    """The studio: an HDRI, desaturated and cooled (WORLD), for reflections and a soft background. flat: a colour the
    world can turn into (socket "flat" of the returned nodes, 0 HDRI … 1 flat), for a hand-off to a 2D ground."""
    w = bpy.data.worlds.new("world")
    w.use_nodes = True
    scene.world = w
    nodes, links = w.node_tree.nodes, w.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (0, 0, math.radians(rotation_deg))
    env = nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdri)
    grey = nodes.new("ShaderNodeHueSaturation")
    grey.inputs["Saturation"].default_value = WORLD["saturation"]
    tint = nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    c.socket(tint, "Factor", "VALUE").default_value = 1.0
    c.socket(tint, "B", "RGBA").default_value = c.linear(WORLD["tint"])
    to_flat = nodes.new("ShaderNodeMix")
    to_flat.data_type = "RGBA"
    c.socket(to_flat, "Factor", "VALUE").default_value = 0.0
    c.socket(to_flat, "B", "RGBA").default_value = flat or (0, 0, 0, 1)
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = WORLD["strength"]
    out = nodes.new("ShaderNodeOutputWorld")
    links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    links.new(env.outputs["Color"], grey.inputs["Color"])
    links.new(grey.outputs["Color"], c.socket(tint, "A", "RGBA"))
    links.new(c.socket(tint, "Result", "RGBA", outputs=True), c.socket(to_flat, "A", "RGBA"))
    links.new(c.socket(to_flat, "Result", "RGBA", outputs=True), bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])
    return {"strength": bg.inputs["Strength"], "flat": c.socket(to_flat, "Factor", "VALUE")}


def key_world(world_nodes, frame, flat, strength):
    for sock, value in ((world_nodes["flat"], flat), (world_nodes["strength"], strength)):
        sock.default_value = value
        sock.keyframe_insert("default_value", frame=frame)


def three_point(target, scale=1.0, rig=None, ground=()):
    """Key, rim and fill area lights aimed at `target` (LIGHTS); returns {name: light datablock} to animate.

    The rim skips the `ground` objects (light linking, a flag on a set): standing low behind the subject it rakes across
    the surface behind it, and once the camera tilts down that lit surface sits behind the titles."""
    out = {}
    for name, spec in (rig or LIGHTS).items():
        light = bpy.data.lights.new(name, "AREA")
        light.energy, light.size, light.color = spec["energy"] * scale, spec["size"], spec["color"]
        o = c.link(bpy.data.objects.new(name, light))
        o.location = Vector(target) + Vector(spec["offset"])
        c.look_at(o, target)
        if name == "rim" and ground:
            skip = bpy.data.collections.new("rim_skips")
            for g in ground:
                skip.objects.link(g)
            for entry in skip.collection_objects:
                entry.light_linking.link_state = "EXCLUDE"
            o.light_linking.receiver_collection = skip
        out[name] = light
    return out


def table_lamp(name, base, height=0.11, shade=0.032, glow=4.0, energy=3.0, lit=(), color=PALETTE["lamp"]):
    """A warm lamp standing on the set behind the subject (the cool / warm contrast): a dark base and stem, a glowing
    shade the depth of field turns into a soft disc, and a bulb lighting only `lit` (light linking: the counter round it,
    a cup). Place `base` on the surface in screen space (core.ray_point with z) so it shows above the surface and stays
    clear of the title boxes for the whole camera move; the camera's move carries the background with it."""
    dark = principled(f"{name}Body", c.linear(PALETTE["stoneware"]), rough=0.4)
    base = Vector(base)
    foot = c.lathe(f"{name}Foot", [(0.0, 0.0), (0.030, 0.0), (0.030, 0.006), (0.0, 0.008)], segments=32, mat=dark)
    foot.location = base
    c.curve(f"{name}Stem", [tuple(base + Vector((0, 0, 0.006))), tuple(base + Vector((0, 0, height - 0.05)))], 0.003, dark)
    profile = [(shade * 0.62, 0.0), (shade, -0.055), (shade * 0.96, -0.055), (shade * 0.58, 0.0)]
    top = c.lathe(f"{name}Shade", profile, segments=48, mat=emission(f"{name}Shade", c.linear(color), glow))
    top.location = base + Vector((0, 0, height))
    bulb = bpy.data.lights.new(f"{name}Bulb", "POINT")
    bulb.energy, bulb.color, bulb.shadow_soft_size = energy, c.linear(color)[:3], 0.02
    o = c.link(bpy.data.objects.new(f"{name}Bulb", bulb))
    o.location = base + Vector((0, 0, height - 0.03))
    if lit:
        receivers = bpy.data.collections.new(f"{name}_lit")
        for t in lit:
            receivers.objects.link(t)
        o.light_linking.receiver_collection = receivers
    return top


def kicker(name, targets, energy=1.0, size=0.04, color=(1.0, 0.92, 0.74)):
    """A highlight light for a small metal part (a chip) that only `targets` receive (light linking); `aim` keeps it on
    the camera's mirror direction: a metal shows what it reflects, and in a dark set that is black."""
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size, light.color = energy, size, color
    o = c.link(bpy.data.objects.new(name, light))
    receivers = bpy.data.collections.new(f"{name}_receivers")
    for t in targets:
        receivers.objects.link(t)
    o.light_linking.receiver_collection = receivers
    return o


def aim(light_obj, cam, part, distance, frames):
    """Bake a kicker onto the camera's mirror direction of `part` (its local z the surface normal), frame by frame."""
    scene = bpy.context.scene
    for f in range(frames[0], frames[1] + 1):
        scene.frame_set(f)
        at = part.matrix_world.translation.copy()
        normal = part.matrix_world.to_3x3() @ Vector((0.0, 0.0, 1.0))
        light_obj.location = mirror_point(cam.matrix_world.translation, at, distance, normal)
        c.look_at(light_obj, at)
        light_obj.keyframe_insert("location", frame=f)
        light_obj.keyframe_insert("rotation_euler", frame=f)
    c.linear_keys(light_obj)


def mirror_point(eye, point, distance, normal=(0.0, 0.0, 1.0)):
    """Where a light must stand, `distance` from `point`, for a surface with `normal` there to reflect it to `eye`."""
    n = Vector(normal).normalized()
    v = (Vector(eye) - Vector(point)).normalized()
    return Vector(point) + (2 * n.dot(v) * n - v) * distance


def contact_shadow(name, caster, footprint, surface_z, frames, reach=0.09, darkest=0.9, clip=None, fade_out=None, lean=(0.0, 0.0)):
    """A soft dark footprint under `caster` on a flat surface at `surface_z`, baked per frame from where the caster is:
    dark and tight when it touches, faint and wide toward `reach` metres up, so a held object reads as in the air.
    footprint: (x, y) of the caster's outline; clip: (cx, cy, half_w, half_h) of the surface, outside which nothing
    shows (it would hang in the air past an edge); fade_out: (from, to) frames (an X-ray taking the surface away);
    lean: (x, y) metres the shadow moves per metre of height, as from a light behind the caster: straight below it, a
    low camera sees the shadow mostly behind the caster, and the gap between them is what shows it in the air."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    # Dithered transparency on a plane a fraction of a millimetre above the surface draws a seam line and grain.
    mat.surface_render_method = "BLENDED"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()

    def vec(op, a, b=None):
        n = nodes.new("ShaderNodeVectorMath")
        n.operation = op
        links.new(a, n.inputs[0])
        if b is not None:
            n.inputs[1].default_value = b
        return n.outputs[0] if op != "LENGTH" else n.outputs["Value"]

    def math_node(op, a, b):
        n = nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                links.new(v, n.inputs[i])
        return n.outputs[0]

    soft = 0.3
    uv = nodes.new("ShaderNodeTexCoord").outputs["UV"]
    edge = vec("ABSOLUTE", vec("SUBTRACT", uv, (0.5, 0.5, 0.0)))
    outside = vec("MAXIMUM", vec("SUBTRACT", vec("MULTIPLY", edge, (2.0, 2.0, 0.0)), (1 - soft, 1 - soft, 0.0)), (0.0, 0.0, 0.0))
    distance = vec("LENGTH", vec("MULTIPLY", outside, (1 / soft, 1 / soft, 0.0)))
    falloff = nodes.new("ShaderNodeMapRange")
    falloff.interpolation_type = "SMOOTHSTEP"
    falloff.inputs["To Min"].default_value, falloff.inputs["To Max"].default_value = 1.0, 0.0
    links.new(distance, falloff.inputs["Value"])
    alpha = nodes.new("ShaderNodeValue")
    alpha.name = "alpha"
    shade = math_node("MULTIPLY", falloff.outputs["Result"], alpha.outputs[0])
    if clip:
        cx, cy, hw, hh = clip
        where = nodes.new("ShaderNodeSeparateXYZ")
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], where.inputs[0])
        inside_x = math_node("LESS_THAN", math_node("ABSOLUTE", math_node("SUBTRACT", where.outputs["X"], cx), 0.0), hw)
        inside_y = math_node("LESS_THAN", math_node("ABSOLUTE", math_node("SUBTRACT", where.outputs["Y"], cy), 0.0), hh)
        shade = math_node("MULTIPLY", shade, math_node("MULTIPLY", inside_x, inside_y))
    dark = nodes.new("ShaderNodeEmission")
    dark.inputs["Color"].default_value = (0, 0, 0, 1)
    mix = nodes.new("ShaderNodeMixShader")
    links.new(shade, mix.inputs[0])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    links.new(dark.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])

    obj = c.plane(name, footprint[0] / (1 - soft), footprint[1] / (1 - soft), mat)
    obj.visible_shadow = False
    scene = bpy.context.scene
    for f in range(frames[0], frames[1] + 1):
        scene.frame_set(f)
        m = caster.matrix_world
        k = min(1.0, max(0.0, m.translation.z - surface_z) / reach)
        gone = 0.0
        if fade_out:
            gone = min(1.0, max(0.0, (f - fade_out[0]) / (fade_out[1] - fade_out[0])))
        height = max(0.0, m.translation.z - surface_z)
        obj.location = (m.translation.x + lean[0] * height, m.translation.y + lean[1] * height, surface_z)
        obj.rotation_euler = (0.0, 0.0, m.to_euler().z)
        obj.scale = (0.85 + 0.35 * k,) * 2 + (1.0,)
        alpha.outputs[0].default_value = darkest * (1 - k) ** 0.8 * (1 - gone)
        for path in ("location", "rotation_euler", "scale"):
            obj.keyframe_insert(path, frame=f)
        alpha.outputs[0].keyframe_insert("default_value", frame=f)
    c.linear_keys(obj)
    c.linear_keys(mat.node_tree)
    return obj


def camera(scene, name="cam"):
    """The camera body (SENSOR, vertical fit) with depth of field on a focus empty the shot moves or constrains."""
    data = bpy.data.cameras.new(name)
    data.sensor_fit = "VERTICAL"
    data.sensor_height = SENSOR
    cam = c.link(bpy.data.objects.new(name, data))
    scene.camera = cam
    focus = c.link(bpy.data.objects.new(f"{name}Focus", None))
    data.dof.use_dof = True
    data.dof.focus_object = focus
    return cam, focus


def orbit(dist, az, el, target):
    """A camera position `dist` metres from `target`, `az` degrees round from the front (-y), `el` degrees up."""
    a, e = math.radians(az), math.radians(el)
    return Vector(target) + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def key_camera(cam, frame, location, target, lens):
    """target None: looking straight down. lens: a LENSES name or (mm, f-stop)."""
    mm, fstop = LENSES[lens] if isinstance(lens, str) else lens
    cam.location = location
    if target is None:
        cam.rotation_euler = (0, 0, 0)
    else:
        c.look_at(cam, target)
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)
    c.key(cam.data, "lens", frame, mm)
    c.key(cam.data.dof, "aperture_fstop", frame, fstop)


def glow(scene, strength=GLOW["strength"], size=GLOW["size"]):
    """Bloom from the emission pass added onto the image (compositor): lit surfaces never get a halo."""
    scene.view_layers[0].use_pass_emit = True
    ng = bpy.data.node_groups.new("glow", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = ng.nodes.new("CompositorNodeRLayers")
    layers.scene = scene
    bloom = ng.nodes.new("CompositorNodeGlare")
    bloom.inputs["Type"].default_value = "Bloom"
    bloom.inputs["Threshold"].default_value = GLOW["threshold"]
    bloom.inputs["Strength"].default_value = strength
    bloom.inputs["Size"].default_value = size
    add = ng.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    c.socket(add, "Factor", "VALUE").default_value = 1.0
    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(layers.outputs["Image"], c.socket(add, "A", "RGBA"))
    ng.links.new(layers.outputs["Emission"], bloom.inputs["Image"])
    ng.links.new(bloom.outputs["Glare"], c.socket(add, "B", "RGBA"))
    ng.links.new(c.socket(add, "Result", "RGBA", outputs=True), out.inputs[0])
    scene.compositing_node_group = ng
    scene.render.use_compositing = True


def post(cfg, vignette_off=None):
    """The encode's grade (scripts/blender.mjs): the vignette, opened over `vignette_off` [from, to] frames when the
    shot hands off to a flat 2D ground."""
    os.makedirs(cfg["out"], exist_ok=True)
    with open(os.path.join(cfg["out"], "post.json"), "w", encoding="utf8") as fh:
        json.dump({"vignette": VIGNETTE, **({"vignetteOff": vignette_off} if vignette_off else {})}, fh)
