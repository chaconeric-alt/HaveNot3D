"""The simple Eggbot (Eric's Tripo game asset, 16 Dec: "a MUCH simpler Eggbot ... make it move a bit more as I imagine
Eggbots actually moving"): an egg on two tread pods, one yellow eye, three aerials on a box on its back; 10,000
triangles and one 2K map, where the old model had 22,000 and three maps.
    python3 adopt_eggbot_treads.py [preview]      writes actors/eggbot_treads.glb
Its axes: the eye faces -Y, +X is its left, +Z up; 1 unit tall with the aerials (the def scales it).
eggbot_treads_parts.py takes the mesh apart; this rigs it:
    root            the hull: the egg's bottom, inside the utility belt, and the belt with its tools
    root > turret   the egg above the belt, with the eye, the box on its back and the aerials: the engine turns it to
                    what it is after (the def's "aim"), "like a tank turret", whichever way the hull is going; its
                    clips turn it only while it is not aiming
    root > pod_l, pod_r          the tread pods (they rock on their suspension in the clips)
    pod > wheel_l1..3, r1..3     the hubs, front, rear and top: the engine spins them as the treads run (the def's
                                 "treads", ActorTreads), and rolls the belt meshes, belt_l and belt_r, at the same speed
    turret > mast_c1..3, mast_l1..2, mast_r1..2  the aerials, bent along their length: they lag and whip
"""
import sys, math, os
import bpy, bmesh
from mathutils import Matrix, Vector
import adopt
import eggbot_treads_parts as P

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'eggbot_simple', 'eggbot_simple.fbx')

MASTS = {'mast_c': ((0.0, 0.18), [0.36, 0.58, 0.79, 1.0]), 'mast_l': ((0.068, 0.178), [0.36, 0.59, 0.82]),
         'mast_r': ((-0.068, 0.178), [0.36, 0.59, 0.82])}
BLEND = 0.05                       # metres either side of an aerial's joint that the two bones share


def material(name, colour, metal, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = colour
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m


def mast_weights(chain, z):
    """An aerial's vertex at height z: shared between the bones either side of a joint near it."""
    name, (_, joints) = chain
    n = len(joints) - 1
    k = min(n - 1, max(0, sum(1 for j in joints[1:-1] if z >= j)))      # the bone whose stretch it is in
    w = {'%s%d' % (name, k + 1): 1.0}
    if k + 1 < n and z > joints[k + 1] - BLEND:
        t = min(1.0, (z - (joints[k + 1] - BLEND)) / (2 * BLEND))
        w = {'%s%d' % (name, k + 1): 1.0 - t * 0.5, '%s%d' % (name, k + 2): t * 0.5}
    elif k > 0 and z < joints[k] + BLEND:
        t = min(1.0, ((joints[k] + BLEND) - z) / (2 * BLEND))
        w = {'%s%d' % (name, k + 1): 1.0 - t * 0.5, '%s%d' % (name, k): t * 0.5}
    return w


def take_apart(a):
    """The mesh baked to world space, sorted, the egg cut; the belts made. Returns ({vertex index:
    {bone: weight}} for the Tripo mesh, [extra objects and their bones], the link length, the gauge)."""
    mesh = a.meshes[0]
    mesh.data.transform(mesh.matrix_world)
    mesh.matrix_world = Matrix.Identity(4)
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    parts = P.loose_parts(bm)
    egg = parts[0]
    bone_of, pods = {}, {}
    for part in parts:
        b = P.sort_part(part, egg)
        if b.startswith('pod_') and len(part) > 300:
            pods[b[-1]] = part
        for v in part:
            bone_of[v] = b
    dark = material('tread_belt', (0.05, 0.05, 0.055, 1), 0.2, 0.85)
    belts, link, mid = [], P.LINK, 0.267
    for side in ('l', 'r'):
        ob, link, mid = P.belt(pods[side], side, dark)
        belts.append((ob, 'pod_' + side))
    top, low = P.cut_egg(bm, egg)
    bm.verts.index_update()
    weights = {}
    for v in bm.verts:
        b = 'turret' if v in top else ('root' if v in low else bone_of.get(v, 'root'))
        if b.startswith('mast_'):
            weights[v.index] = mast_weights((b, MASTS[b]), v.co.z)
        else:
            weights[v.index] = {b: 1.0}
    bm.to_mesh(mesh.data)
    bm.free()
    return weights, belts, link, 2 * mid


def bones():
    out = [('root', None, (0, 0, 0), (0, 0, 0.2)), ('turret', 'root', (0, P.AXIS_Y, P.CUT), (0, P.AXIS_Y, P.CUT + 0.25))]
    for side, x in (('l', 0.267), ('r', -0.267)):
        out.append(('pod_' + side, 'root', (x, 0.04, 0.1), (x, 0.04, 0.3)))
        for i, (y, z) in enumerate(P.WHEELS):
            out.append(('wheel_%s%d' % (side, i + 1), 'pod_' + side, (1.2 * x, y, z), (1.2 * x + (0.05 if x > 0 else -0.05), y, z)))
    for name, ((x, y), joints) in MASTS.items():
        for k in range(len(joints) - 1):
            out.append(('%s%d' % (name, k + 1), 'turret' if k == 0 else '%s%d' % (name, k), (x, y, joints[k]), (x, y, joints[k + 1])))
    return out


def rig(a, weights, extras):
    """The armature, and every mesh weighted to it."""
    for o in list(bpy.data.objects):
        if o.type in ('ARMATURE', 'EMPTY'):
            bpy.data.objects.remove(o)
    arm = bpy.data.armatures.new('rig')
    ob = bpy.data.objects.new('rig', arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    for (name, parent, head, tail) in bones():
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = Vector(head), Vector(tail)
        if parent:
            eb.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh = a.meshes[0]
    mesh.vertex_groups.clear()
    groups = {}
    for i, w in weights.items():
        for b, wt in w.items():
            if b not in groups:
                groups[b] = mesh.vertex_groups.new(name=b)
            groups[b].add([i], wt, 'REPLACE')
    for o, b in extras:
        o.vertex_groups.new(name=b).add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    for o in [mesh] + [e[0] for e in extras]:
        o.parent = ob
        o.modifiers.new('Armature', 'ARMATURE').object = ob
    for pb in ob.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    a.ob = ob
    a.meshes = [mesh] + [e[0] for e in extras]
    a.world_axes = False
    a.names = []


sn = lambda p, off=0.0: math.sin((p + off) * 2 * math.pi)
Z3 = (0, 0, 0)


def cyc(L, n, fn):
    out = []
    for i in range(n + 1):
        v = fn(i / n)
        out.append((L * i / n,) + (v if isinstance(v[0], tuple) else (v,)))
    return out


def masts(L, lean, whip, rate=1, n=12, side=2.0):
    """The aerials: lean (+ toward the eye, - streaming back) and whip, each joint more than the last."""
    d = {}
    for name, (_, joints) in MASTS.items():
        for k in range(len(joints) - 1):
            f = 1.0 + 0.6 * k
            ph = {'mast_c': 0.0, 'mast_l': 0.17, 'mast_r': 0.33}[name] - 0.1 * k
            d['%s%d' % (name, k + 1)] = cyc(L, n, lambda p, f=f, ph=ph: (lean * f + whip * f * sn(p * rate, ph), side * f * sn(p * rate, ph + 0.25), 0))
    return d


def clips(a):
    # ---- idle: it sits on its treads and looks about, the turret swinging to one side, then the other
    L = 4.0
    idle = masts(L, 0, 2.5, 1, 16)
    idle['root'] = cyc(L, 16, lambda p: ((0, 0.6 * sn(p * 2), 0), (0, 0, 0.002 * sn(p * 2))))
    idle['turret'] = [(0, Z3), (0.6, (0, 0, 34)), (1.6, (0, 0, 34)), (2.2, (0, 0, -30)), (3.3, (0, 0, -30)), (4.0, Z3)]
    a.clip('idle-loop', L, idle)
    # ---- walk: rolling. The hull hums on its suspension, the pods rock against each other, the aerials stream back
    L = 0.6
    walk = masts(L, -5, 3, 2, 12)
    walk['root'] = cyc(L, 12, lambda p: ((0.8 * sn(p * 4), 0.6 * sn(p * 2), 0), (0, 0, 0.004 * abs(sn(p * 2)))))
    walk['pod_l'] = cyc(L, 12, lambda p: (1.8 * sn(p * 2), 0, 0))
    walk['pod_r'] = cyc(L, 12, lambda p: (1.8 * sn(p * 2, 0.5), 0, 0))
    walk['turret'] = cyc(L, 12, lambda p: (0, 0, 2 * sn(p)))
    a.clip('walk-loop', L, walk)
    # ---- attack: it rocks back on its treads, then the egg snaps forward and the eye fires (at 0.4 s); the turret
    # kicks back on its ring (its slide is kept while the engine aims it)
    atk = masts(0.7, 0, 0, 1, 2)
    atk['root'] = [(0, Z3, Z3), (0.28, (-6, 0, 0), (0, 0.01, 0)), (0.4, (5, 0, 0), (0, -0.012, 0)), (0.55, (-2, 0, 0), Z3), (0.7, Z3, Z3)]
    atk['turret'] = [(0, Z3, Z3), (0.38, Z3, Z3), (0.42, Z3, (0, 0.014, 0)), (0.7, Z3, Z3)]
    for name, (_, joints) in MASTS.items():
        for k in range(len(joints) - 1):
            atk['%s%d' % (name, k + 1)] = [(0, Z3), (0.28, (-6 - 3 * k, 0, 0)), (0.42, (10 + 5 * k, 0, 0)), (0.55, (-4, 0, 0)), (0.7, Z3)]
    a.clip('attack', 0.7, atk)
    hurt = {'root': [(0, Z3), (0.08, (-5, 7, 0)), (0.28, Z3)], 'turret': [(0, Z3), (0.08, (0, 0, -14)), (0.28, Z3)]}
    for name, (_, joints) in MASTS.items():
        for k in range(len(joints) - 1):
            hurt['%s%d' % (name, k + 1)] = [(0, Z3), (0.08, (-8 - 4 * k, 9, 0)), (0.2, (4, -3, 0)), (0.28, Z3)]
    a.clip('hurt', 0.28, hurt)
    # ---- die: the right pod gives, it goes over on that side; the turret pops off its ring and rolls; aerials go limp
    die = {'root': [(0, Z3, Z3), (0.3, (6, -18, 0), (0, 0, 0.01)), (0.65, (4, -78, 0), (-0.1, 0, 0.12)), (0.8, (4, -70, 0), (-0.1, 0, 0.12)),
                    (1.0, (4, -82, 0), (-0.1, 0, 0.12)), (1.4, (4, -80, 0), (-0.1, 0, 0.12))],
           'pod_r': [(0, Z3), (0.3, (0, 14, 0)), (1.4, (0, 20, 0))],
           'turret': [(0, Z3, Z3), (0.25, Z3, (0, 0, 0.08)), (0.6, (60, 0, 90), (0, 0.05, 0.1)), (1.0, (100, 0, 160), (0.02, 0.2, 0.02)), (1.4, (110, 0, 170), (0.02, 0.22, 0.0))]}
    for name, (_, joints) in MASTS.items():
        for k in range(len(joints) - 1):
            die['%s%d' % (name, k + 1)] = [(0, Z3), (0.6, (-8 - 4 * k, 5, 0)), (1.4, (-14 - 6 * k, 8, 0))]
    a.clip('die', 1.4, die)
    # ---- startle: it jumps on its treads, the turret whips round to look
    st = {'root': [(0, Z3, Z3), (0.12, (-4, 0, 0), (0, 0, 0.04)), (0.3, Z3, Z3), (0.5, Z3, Z3)],
          'turret': [(0, Z3), (0.12, (0, 0, 45)), (0.28, (0, 0, -20)), (0.5, Z3)]}
    for name, (_, joints) in MASTS.items():
        for k in range(len(joints) - 1):
            st['%s%d' % (name, k + 1)] = [(0, Z3), (0.12, (-12 - 5 * k, 6, 0)), (0.5, Z3)]
    a.clip('startle', 0.5, st)
    # ---- watch: off duty in front of a screen. Leaning in, aerials pricked toward it; now and then it bounces with glee
    L = 5.0
    glee = lambda p: (1.0 if 0.55 < p < 0.8 else 0.0)
    watch = masts(L, 6, 2, 3, 20)
    for k in watch:
        watch[k] = [(t, (r[0] + glee(t / L) * 6 * sn(t / L * 16), r[1], r[2])) for (t, r) in watch[k]]
    watch['root'] = cyc(L, 20, lambda p: ((4 + glee(p) * 3 * sn(p * 16), 0, 0), (0, 0, glee(p) * 0.012 * abs(sn(p * 16)))))
    watch['turret'] = cyc(L, 20, lambda p: (0, 0, 6 * sn(p, 0.2)))
    a.clip('watch-loop', L, watch)


def main():
    a = adopt.Adopted(SRC)
    weights, extras, link, gauge = take_apart(a)
    rig(a, weights, extras)
    clips(a)
    print('EGGBOT link %.5f gauge %.4f' % (link, gauge))
    if len(sys.argv) > 1 and sys.argv[-1] == 'preview':
        os.makedirs('/tmp/eggt', exist_ok=True)
        for nm, t in (('idle-loop', 0.0), ('idle-loop', 1.0), ('walk-loop', 0.15), ('attack', 0.42), ('die', 1.4), ('watch-loop', 3.2)):
            a.preview('/tmp/eggt/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)), nm, t, (-1.7, -1.9, 0.9), (0, 0, 0.4))
    out = os.path.join(ROOT, 'actors', 'eggbot_treads.glb')
    a.export(out)
    adopt.plain_jpegs(out)
    print('adopted eggbot (treads): clips', a.names)


if __name__ == '__main__':
    main()
