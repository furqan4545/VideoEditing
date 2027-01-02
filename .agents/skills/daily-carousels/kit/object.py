"""A big real object for the single picture (slot 5): a free 3D model, lit like a product photo, cut out. Needs Blender (it is on this Mac).

  blender -b -P object.py -- magnifier OUT.png [spin]               our own magnifying glass, handle down; spin turns it (ready made: assets/objects/magnifier.png, handle up right)
  blender -b -P object.py -- MODEL.glb OUT.png [turn] [tilt] [roll]   any model, in degrees: turn 30, tilt 20, roll 0

Free models: film3d's scripts/assets.py (Objaverse, Poly Haven) into ~/Movies/film3d-assets. Look at the licence and name a CC BY maker in the caption.
"""
import bpy, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]; what, out = args[0], os.path.abspath(args[1]); turn, tilt, roll = (float(x) for x in (args[2:] + ["30", "20", "0"][len(args) - 2:])[:3])
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene


def mat(name, color, rough=.3, metal=0.0, **more):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k, v in more.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m


def turned(points, name, m, steps=128):
    """A shape from a lathe: (radius, place along the axis) points, turned round the Y axis."""
    v, f = [], []; n = len(points)
    for i in range(steps):
        a = 2 * math.pi * i / steps
        v += [(r * math.cos(a), y, r * math.sin(a)) for r, y in points]
    for i in range(steps):
        j = (i + 1) % steps
        f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o


def magnifier():
    brass = mat("brass", (.83, .56, .22), .16, 1.0); wood = mat("lacquer", (.055, .018, .010), .20, 0, Coat_Weight=1.0, Coat_Roughness=.05); glass = mat("glass", (1, 1, 1), 0, 0, Transmission_Weight=1.0, IOR=1.18)
    for R, r, z in ((1.0, .088, 0), (.925, .030, .055), (.925, .030, -.055)):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=200, minor_segments=40, location=(0, 0, z)); o = bpy.context.object; o.data.materials.append(brass); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=.93); o = bpy.context.object; o.scale.z = .085; o.data.materials.append(glass); bpy.ops.object.shade_smooth()
    turned([(0, -1.04), (.085, -1.05), (.10, -1.10), (.10, -1.20), (.155, -1.23), (.155, -1.28), (.118, -1.31), (.118, -1.50), (.160, -1.53), (.160, -1.60), (.130, -1.62)], "ferrule", brass)
    turned([(.125, -1.60), (.135, -1.72), (.172, -2.00), (.190, -2.35), (.182, -2.75), (.160, -3.05), (.150, -3.14)], "handle", wood)
    turned([(.150, -3.12), (.172, -3.14), (.172, -3.22), (.150, -3.25), (.120, -3.33), (.06, -3.38), (0, -3.39)], "cap", brass)


if what == "magnifier": magnifier()
else: bpy.ops.import_scene.gltf(filepath=os.path.abspath(what))
objs = [o for o in S.objects if o.type == "MESH"]; root = bpy.data.objects.new("root", None); S.collection.objects.link(root); bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]; lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max)); mid = (lo + hi) / 2; size = max(hi - lo)
for o in S.objects:
    if o.parent is None and o is not root: o.parent = root
spin = math.radians(float(args[2]) if len(args) > 2 else 0)
if what == "magnifier": root.rotation_euler = (math.radians(7), math.radians(-5), spin)   # lying flat, seen from above, a touch tilted so the metal catches light
else: root.scale = (2 / size,) * 3; root.location = -mid * 2 / size
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.type = "ORTHO"
if what == "magnifier": cam.location = (1.15 * math.sin(spin), -1.15 * math.cos(spin), 10); cam.data.ortho_scale = 4.9
else:
    a, b = math.radians(turn), math.radians(tilt); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); cam.location = d * 10; q = (-d).to_track_quat("-Z", "Y"); cam.rotation_euler = q.to_euler(); cam.rotation_euler.rotate_axis("Z", math.radians(roll)); cam.data.ortho_scale = 2.5
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; n = W.node_tree.nodes; env = n.new("ShaderNodeTexEnvironment"); hdr = os.path.expanduser("~/Movies/3d-explainer-assets/hdri/brown_photostudio_02.hdr")
if os.path.exists(hdr): env.image = bpy.data.images.load(hdr); W.node_tree.links.new(env.outputs[0], n["Background"].inputs[0])
n["Background"].inputs[1].default_value = .9
for loc, e, s in (((-4, 4, 7), 520, 2.4), ((5, 1, 5), 160, 4.0)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = e; l.data.size = s; l.location = loc; l.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(l)
S.render.engine = "CYCLES"; S.cycles.samples = 200; S.cycles.use_denoising = True; S.render.film_transparent = True; S.cycles.film_transparent_glass = True; S.cycles.film_transparent_roughness = .1
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"
except Exception as x: print("on the processor:", x)
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.render.resolution_x = S.render.resolution_y = 1800; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = out; bpy.ops.render.render(write_still=True); print("SAVED", out)
