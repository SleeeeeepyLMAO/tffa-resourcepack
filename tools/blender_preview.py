# TFFA: builds the resource-pack animal/food models in Blender from spec.json and renders previews.
import bpy, json, base64, os, math, tempfile
from mathutils import Vector, Matrix

DIR = os.path.dirname(__file__) if '__file__' in globals() else r"C:\Users\rewor\claude-minecraft\tffa_blender"
SPEC = json.load(open(os.path.join(DIR, 'spec.json')))
S = 1 / 16.0   # model unit -> metre (1 block = 1 m)

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name.startswith('TFFA'): bpy.data.collections.remove(c)

def material(name, png_b64):
    if name in bpy.data.materials: return bpy.data.materials[name]
    path = os.path.join(tempfile.gettempdir(), f'tffa_{name}.png')
    open(path, 'wb').write(base64.b64decode(png_b64))
    img = bpy.data.images.load(path); img.pack()
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Closest'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = 0.9
    return mat

# face -> corner order (Minecraft UV orientation), verts in model units
def face_quads(f, t):
    x1, y1, z1 = f; x2, y2, z2 = t
    return {
        'north': [(x2, y2, z1), (x1, y2, z1), (x1, y1, z1), (x2, y1, z1)],
        'south': [(x1, y2, z2), (x2, y2, z2), (x2, y1, z2), (x1, y1, z2)],
        'east':  [(x2, y2, z2), (x2, y2, z1), (x2, y1, z1), (x2, y1, z2)],
        'west':  [(x1, y2, z1), (x1, y2, z2), (x1, y1, z2), (x1, y1, z1)],
        'up':    [(x1, y2, z1), (x2, y2, z1), (x2, y2, z2), (x1, y2, z2)],
        'down':  [(x1, y1, z2), (x2, y1, z2), (x2, y1, z1), (x1, y1, z1)],
    }

def mc_to_bl(p):   # MC (x, y up, z south) -> Blender (x, -z, y)
    return Vector((p[0] * S, -p[2] * S, p[1] * S))

def build(entry, pose, offset):
    mat = material(entry['id'], entry['png'])
    verts, faces, uvs = [], [], []
    for b in entry['poses'][pose]:
        quads = face_quads(b['from'], b['to'])
        rot = None
        if b['rot']:
            ax = {'x': 'X', 'y': 'Y', 'z': 'Z'}[b['rot']['axis']]
            rot = (Matrix.Rotation(math.radians(b['rot']['angle']), 4, ax), Vector(b['rot']['origin']))
        for fn, q in quads.items():
            u1, v1, u2, v2 = b['faces'][fn]
            idx = []
            for p in q:
                pv = Vector(p)
                if rot: pv = (rot[0] @ (pv - rot[1])) + rot[1]
                verts.append(mc_to_bl(pv)); idx.append(len(verts) - 1)
            faces.append(idx)
            uvs.append([(u1 / 16, 1 - v1 / 16), (u2 / 16, 1 - v1 / 16), (u2 / 16, 1 - v2 / 16), (u1 / 16, 1 - v2 / 16)])
    me = bpy.data.meshes.new(f"{entry['id']}_{pose}")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = me.uv_layers.new()
    for poly, uv in zip(me.polygons, uvs):
        for li, co in zip(poly.loop_indices, uv): uvl.data[li].uv = co
    me.materials.append(mat)
    ob = bpy.data.objects.new(f"{entry['id']}_{pose}", me)
    ob.location = Vector(offset) - Vector((8 * S, -8 * S, 0))
    bpy.context.scene.collection.objects.link(ob)
    return ob

def setup_scene(res=(1600, 900)):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); sc.world = w
    w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.74, 0.86, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    g = bpy.context.active_object; gm = bpy.data.materials.new('ground'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.55, 0.22, 1); g.data.materials.append(gm)

def camera(target, dist, ortho=None):
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    loc = Vector(target) + Vector((-dist * 0.7, dist * 0.95, dist * 0.55))
    cam.location = loc
    d = Vector(target) - loc; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    return cam

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

def run(outdir, poses=('stand', 'walk', 'sit')):
    clear(); setup_scene()
    animals = [e for e in SPEC if e['kind'] == 'animal']
    foods = [e for e in SPEC if e['kind'] == 'food']
    for pi, pose in enumerate(poses):
        x = 0.0
        for e in animals:
            build(e, pose, (x, pi * 3.2, 0)); x += 2.6
    x = 0.0
    for e in foods:
        ob = build(e, 'stand', (x, -3.0, 0)); x += 1.2
    camera((9.0, 2.5, 0.5), 15.5, ortho=21)
    render(os.path.join(outdir, 'tffa_forest_overview.png'))
    return True

def run_closeups(outdir, pose='stand', res=420):
    clear(); setup_scene((res, res))
    for e in SPEC:
        for o in [o for o in bpy.data.objects if o.name.startswith('Cam') or (o.type == 'MESH' and o.name != 'Plane')]:
            bpy.data.objects.remove(o, do_unlink=True)
        p = pose if pose in e['poses'] else 'stand'
        ob = build(e, p, (0, 0, 0))
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (lo + hi) / 2; ext = max(hi - lo)
        camera(c, ext * 2.2, ortho=ext * 1.45)
        render(os.path.join(outdir, f"close_{pose}_{e['id']}.png"))
    return True

def load_spec(path):
    global SPEC
    SPEC = json.load(open(path))
    return len(SPEC)

def camera_dir(target, dist, ortho, dvec):
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    loc = Vector(target) + Vector(dvec).normalized() * dist
    cam.location = loc
    d = Vector(target) - loc; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    return cam

def run_review(outdir, ids, pose='stand', res=256):
    """renders <id>_<pose>_front.png and _side.png for each id."""
    clear(); setup_scene((res, res))
    byid = {e['id']: e for e in SPEC}
    done = []
    for i in ids:
        e = byid.get(i)
        if not e: continue
        for o in [o for o in bpy.data.objects if o.name.startswith('Cam') or (o.type == 'MESH' and o.name != 'Plane')]:
            bpy.data.objects.remove(o, do_unlink=True)
        for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
        ob = build(e, pose if pose in e['poses'] else 'stand', (0, 0, 0))
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
        hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        c = (lo + hi) / 2; ext = max(hi - lo)
        for view, dv in (('front', (-0.7, 0.95, 0.55)), ('side', (-1.0, 0.0, 0.18))):
            for o in [o for o in bpy.data.objects if o.name.startswith('Cam')]: bpy.data.objects.remove(o, do_unlink=True)
            camera_dir(c, ext * 3 + 3, ext * 1.25 + 0.2, dv)
            render(os.path.join(outdir, f"{i}_{pose}_{view}.png"))
        done.append(i)
    return done
