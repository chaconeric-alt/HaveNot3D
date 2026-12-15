"""half_soldier.py - the half-made soldier in the Carbon House's conversion chair (Eric's playtesters, 14 Dec: "The note
indicates a 'half made soldier' in the chair but there isn't one"). The Alpha Soldier's own android from Tripo
(actors/source/alpha_tripo.glb, rigged as adopt_alpha.py rigs it), its legs not fitted yet, sat in the Clinic's
conversion chair (md_neural_chair, kits_clinic_props3.py): its back on the pad, its forearms along the rests, the top of
its skull lifted back on a hinge and the implant gleaming in the machinery under it, and its empty leg sockets trailing
wires over the front of the seat. When the implant is taken, the level hides it and the Crawler (the same android with
no legs) comes off the chair.

A model of the War Bunker kit, where the Fallen Alpha Soldier is (kits/warbunker/models/ext/aw_half_soldier.glb and
its entry in kits/warbunker/kit.json), its origin the chair's: put in the chair's place, facing its way. Its own colour
map (1K), and the kit's materials by name for the parts made here (aw_dark, aw_steel, aw_glow_c, the cables), so the
Carbon House burns them as it burns the rest of the War Bunker's.
    python3 half_soldier.py [preview]"""
import sys, os, math, json
import bpy, bmesh
from mathutils import Vector, Matrix
import adopt, adopt_alpha, adopt_prop, mz
import warbunker_parts

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'kits', 'warbunker', 'models', 'ext', 'aw_half_soldier.glb')
SCALE = 1.9                                     # the Alpha Soldier's def
RECLINE = math.radians(-22.0)                   # the chair's back (kits_clinic_props3.RECLINE)
BACK0 = Vector((0, 0.27, 0.56))                 # the foot of the chair's back, and its pad's face from there
PAD = -0.065
SEAT = 0.67                                     # the top of the seat pad
LEGS = [s + b for s in ('Left', 'Right') for b in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
CAP = 0.952                                     # the skull above this (source units, standing) lifts off


def _mesh(a):
    return a.meshes[0]


def cut_cap(ob):
    """Split the top of the skull from the head (it stays in the mesh, in a vertex group of its own) and close both
    the skull and the cap, so neither shows its inside."""
    head = ob.vertex_groups['Head'].index
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    dl = bm.verts.layers.deform.active
    top = [f for f in bm.faces if all(v.co.z > CAP and v[dl].get(head, 0.0) > 0.5 for v in f.verts)]
    edges = list({e for f in top for e in f.edges if any(g not in top for g in e.link_faces)})
    bmesh.ops.split_edges(bm, edges=edges)
    cap_verts = {v for f in top for v in f.verts}
    g = ob.vertex_groups.new(name='Cap')
    bm.verts.ensure_lookup_table()
    holes = [e for e in bm.edges if e.is_boundary]
    made = bmesh.ops.holes_fill(bm, edges=holes, sides=0)['faces']
    dark = _slot(ob, 'aw_dark')
    for f in made:
        f.material_index = dark
    bm.verts.index_update()
    ids = [v.index for v in cap_verts]
    bm.to_mesh(ob.data)
    bm.free()
    g.add(ids, 1.0, 'REPLACE')


def close_sockets(ob):
    """The legs are gone: close where they were (dark, as the skull is inside)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    made = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']
    dark = _slot(ob, 'aw_dark')
    for f in made:
        f.material_index = dark
    bm.to_mesh(ob.data)
    bm.free()


def _slot(ob, name):
    """The index of material `name` on the object, adding it (as the War Bunker defines it) if it is not there."""
    names = [m.name for m in ob.data.materials]
    if name not in names:
        ob.data.materials.append(mz.material(name))
        names.append(name)
    return names.index(name)


def seat(ob):
    """Scale it to its size, lean it back with the chair, and sit it: its bottom on the seat, its back on the pad."""
    rot = Matrix.Rotation(RECLINE, 4, 'X') @ Matrix.Scale(SCALE, 4)
    ob.data.transform(rot)
    n = Vector((0, math.cos(RECLINE), math.sin(RECLINE)))            # the back's +y, out through the pad's back
    torso = [ob.vertex_groups[g].index for g in ('Spine', 'Spine1', 'Spine2')]
    vs = ob.data.vertices
    back = max(v.co.dot(n) for v in vs if any(gr.group in torso and gr.weight > 0.5 for gr in v.groups))
    low = min(v.co.z for v in vs)
    tz = SEAT - low
    ty = (BACK0.dot(n) + PAD - back - n.z * tz) / n.y
    ob.data.transform(Matrix.Translation((0, ty, tz)))
    return Vector((0, ty, tz))


def lift_cap(ob):
    """The cap swings up and back on a hinge at the back of the skull, along the chair's x axis."""
    g = ob.vertex_groups['Cap'].index
    vs = [v for v in ob.data.vertices if any(gr.group == g for gr in v.groups)]
    hinge = max(vs, key=lambda v: v.co.y - 0.3 * v.co.z).co.copy()
    turn = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-105), 4, 'X') @ Matrix.Translation(-hinge)
    for v in vs:
        v.co = turn @ v.co
    return hinge


def parts(ob, hole):
    """What is made here: the implant in the open skull (a gleaming cyan stack on a steel collar), and the leg sockets'
    wires spilling over the seat's front edge."""
    mz.ATLAS = warbunker_parts.ATLAS
    m = mz.Mesh('half_parts')
    m.push(Matrix.Translation(hole) @ Matrix.Rotation(RECLINE, 4, 'X'))
    m.cyl(0.035, 0.03, at=(0, 0, 0.0), mat='aw_steel', seg=10)
    m.cyl(0.024, 0.05, at=(0, 0, 0.03), mat='aw_glow_c', seg=10)
    m.ring(0.03, 0.006, at=(0, 0, 0.045), mat='aw_steel', seg=10, tseg=3)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        m.tube([(0.03 * math.cos(a), 0.03 * math.sin(a), 0.01), (0.06 * math.cos(a), 0.06 * math.sin(a), -0.02)], 0.006,
               mat=('aw_cable_r', 'aw_cable_y', 'aw_cable')[k], seg=4)
    m.pop()
    for s in (-1, 1):
        for k, mat in enumerate(('aw_cable_r', 'aw_cable', 'aw_cable_y', 'aw_cable')):
            x = s * (0.13 + 0.025 * (k - 1.5))
            m.tube([(x, 0.08, 0.69), (x * 1.05, -0.1 - 0.02 * k, 0.7), (x * 1.1, -0.34, 0.66 - 0.01 * k),
                    (x * (1.0 + 0.1 * k), -0.5 - 0.03 * k, 0.42 - 0.06 * k)], 0.011 + 0.002 * (k % 2), mat=mat, seg=5)
        m.cyl(0.05, 0.05, at=(s * 0.13, 0.06, 0.7), rot=(80, 0, 0), mat='aw_steel', seg=10)
    po = m.to_object()
    mz.ATLAS = {}
    return po


def build(args):
    mz.define_materials(warbunker_parts.MATS)
    a = adopt.Adopted(os.path.join(ROOT, 'actors', 'source', 'alpha_tripo.glb'))
    adopt_alpha.join_seams(a)
    a.decimate(0.31)
    bones = adopt_alpha.STANDING
    a.rerig([b[:4] for b in bones], adopt_alpha.weigher(bones, adopt_alpha.standing_may))
    adopt_alpha.take_off(a, LEGS)
    adopt_alpha.pose_as_rest(a, {'LeftArm': (0, 62, 0), 'RightArm': (0, -62, 0)})
    adopt_alpha.pose_as_rest(a, {'LeftForeArm': (-66, 0, 0), 'RightForeArm': (-66, 0, 0)})
    adopt_alpha.pose_as_rest(a, {'Head': (6, 7, 0)})
    ob = _mesh(a)
    cut_cap(ob)
    close_sockets(ob)
    bpy.context.view_layer.objects.active = ob
    for md in list(ob.modifiers):
        ob.modifiers.remove(md)
    bpy.data.objects.remove(a.ob)
    seat(ob)
    g = ob.vertex_groups['Cap'].index
    hole = sum((v.co for v in ob.data.vertices if any(gr.group == g for gr in v.groups)), Vector()) / \
        max(1, sum(1 for v in ob.data.vertices if any(gr.group == g for gr in v.groups)))
    lift_cap(ob)
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    po = parts(ob, hole - Vector((0, 0, 0.01)))
    for o in bpy.data.objects:
        o.select_set(o in (ob, po))
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    ob.name = ob.data.name = 'aw_half_soldier'
    for im in bpy.data.images:
        if im.size[0] > 1024:
            im.scale(1024, 1024)
        low = im.name.lower()
        im.name = 'Half_Soldier_' + ('normal' if 'normal' in low else 'rm' if '_rm' in low or 'rough' in low else 'basecolor')
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    lo = Vector([min(v.co[i] for v in ob.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in ob.data.vertices) for i in range(3)])
    print('half soldier: %d triangles, from %s to %s, hole at %s, materials %s' % (
        tris, tuple(round(c, 2) for c in lo), tuple(round(c, 2) for c in hi), tuple(round(c, 3) for c in hole),
        [m.name for m in ob.data.materials]))
    if 'preview' in args:
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'kits', 'clinic', 'models', 'md_neural_chair.glb'))
        for nm, frm in (('front', (1.3, -2.2, 1.6)), ('side', (2.4, 0.2, 1.4)), ('top', (0.6, -0.9, 2.6))):
            mz.preview('/tmp/half/%s.png' % nm, frm, (0, 0.1, 1.05), (520, 560), 16)
        for o in list(bpy.data.objects):
            if o != ob and o.type == 'MESH':
                bpy.data.objects.remove(o)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for o in bpy.data.objects:
        o.select_set(o == ob)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=85,
                              use_selection=True, export_apply=True, export_yup=True, export_animations=False,
                              export_skins=False)
    adopt_prop.recode(OUT)
    p = os.path.join(ROOT, 'kits', 'warbunker', 'kit.json')
    k = json.load(open(p))
    k.setdefault('models', {})['aw_half_soldier'] = {'model': 'models/ext/aw_half_soldier.glb', 'type': 'prop',
                                                    'name': 'Half-Made Soldier', 'source': 'alpha_tripo.glb'}
    json.dump(k, open(p, 'w'), indent=1)
    print('wrote', OUT)


if __name__ == '__main__':
    os.makedirs('/tmp/half', exist_ok=True)
    build(sys.argv[1:])
