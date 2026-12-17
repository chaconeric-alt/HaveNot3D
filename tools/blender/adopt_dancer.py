"""The Dancer: a tall thin spinning machine, a dagger balanced on its point, with a toothed ring for a waist and one red
eye near the top. Eric's simpler Tripo game asset (16 Dec: "a simplified Dancer which, hopefully can perform the same
excellent moves the current one does"; actors/source/dancer_simple/, 8,900 triangles and one 2K map, where the first
model, actors/source/dancer_tripo.glb, was thinned to 24,000 with three maps).
    python3 adopt_dancer.py [preview]      writes actors/dancer_tripo.glb
Axes: the eye faces -Y, +Z up; 1 unit tall, standing on its needle at the origin (the def scales it).
It came with no skeleton. This gives it:
    tilt            at the point of the needle: the whole thing leans and wobbles about it, like a top
    tilt > body     everything but the ring and the head; spins about the upright
    tilt > blade    the toothed ring and its spokes; spins much faster
    tilt > head     the eye and the spike over it; does NOT spin, so the eye can look at what it shoots
The mesh is in 166 loose parts; each follows one bone wholly, by where it is: the parts in the ring's plane that reach
wider than its hub are the blade, those wholly above the shoulders the head, the rest the body. The engine's equalizer
shader lights the red strips."""
import sys, math, os
import adopt
import bmesh
import eggbot_treads_parts as P

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
a = adopt.Adopted(os.path.join(ROOT, 'actors', 'source', 'dancer_simple', 'dancer_simple.fbx'))
RING = (0.53, 0.61)                                   # the ring's plane
HEAD = 0.80                                           # what lies wholly above this is the head


def by_part(mesh):
    """Each vertex's bone, by the loose part it belongs to (keyed by where it is, rounded)."""
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bm.transform(mesh.matrix_world)
    out = {}
    for part in P.loose_parts(bm):
        zs = [v.co.z for v in part]
        wide = max(math.hypot(v.co.x, v.co.y) for v in part)
        if RING[0] <= min(zs) and max(zs) <= RING[1] and wide > 0.1:
            b = 'blade'
        elif min(zs) >= HEAD:
            b = 'head'
        else:
            b = 'body'
        for v in part:
            out[tuple(round(c, 5) for c in v.co)] = b
    bm.free()
    return out


BONE = by_part(a.meshes[0])


def assign(p, old):
    return BONE.get(tuple(round(c, 5) for c in p), 'body')


a.rerig([('tilt', None, (0, 0, 0), (0, 0, 0.25)), ('body', 'tilt', (0, 0, 0.25), (0, 0, 0.75)),
         ('blade', 'tilt', (0, 0, 0.53), (0, 0, 0.6)), ('head', 'tilt', (0, 0, HEAD), (0, 0, 0.98))], assign)
print('vertices per bone:', a.counts)

Z3 = (0, 0, 0)
sn = lambda p: math.sin(p * 2 * math.pi)
cs = lambda p: math.cos(p * 2 * math.pi)


def spin(L, turns, start=0.0):
    """Keys that take a bone round `turns` whole times in L seconds, a quarter turn at a time."""
    n = max(1, int(round(abs(turns) * 4)))
    return [(L * i / n, (0, 0, start + 360.0 * turns * i / n)) for i in range(n + 1)]


# ---- idle: dancing. Four beats in two seconds: lean left, hop, lean right, hop; the head keeps its own time.
L = 2.0
dance = []
for i in range(17):
    p = i / 16
    beat = p * 4
    lean = 11 * sn(p)                                 # side to side once a bar
    hop = 0.035 * abs(sn(beat / 2))                   # up on every beat
    nod = 5 * sn(beat / 2 + 0.25)
    dance.append((L * p, (nod, lean, 0), (0, 0, hop)))
a.clip('idle-loop', L, {'tilt': dance, 'body': spin(L, 1), 'blade': spin(L, 3),
                        'head': [(L * i / 8, (0, 0, 22 * sn(i / 8 * 2))) for i in range(9)]})

# ---- walk: zooming in. Leant into it, and the lean goes round and round: a top that is about to go over and never does.
L = 1.0
a.clip('walk-loop', L, {'tilt': [(L * i / 12, (15 + 7 * cs(i / 12 * 2), 9 * sn(i / 12 * 2), 0), (0, 0, 0.01 * abs(sn(i / 12 * 2)))) for i in range(13)],
                        'body': spin(L, 2), 'blade': spin(L, 5)})

# ---- attack: it throws itself forward on its point, ring first, and comes back up. The blow lands at 0.16 s.
L = 0.5
a.clip('attack', L, {'tilt': [(0, (10, 0, 0)), (0.08, (-8, 4, 0), (0, 0, 0.02)), (0.16, (34, 0, 0)), (0.3, (20, -6, 0)), (0.5, (10, 0, 0))],
                     'body': spin(L, 2), 'blade': spin(L, 4)})

a.clip('hurt', 0.3, {'tilt': [(0, Z3), (0.07, (-22, 12, 0)), (0.18, (9, -6, 0)), (0.3, Z3)], 'body': spin(0.3, 0.5), 'blade': spin(0.3, 1)})

# ---- die: the wobble gets away from it. Round it goes, wider each time, and over; the ring rattles to a stop on the floor.
L = 1.8
die_t = []
for i in range(13):
    p = i / 12
    wide = 6 + 56 * p * p                              # 62 degrees is where the ring meets the floor
    die_t.append((1.3 * p, (wide * cs(p * 2.5), wide * sn(p * 2.5), 0)))
end = die_t[-1][1]
die_t += [(1.42, (end[0] * 0.93, end[1] * 0.93, 0)), (1.55, end), (1.8, end)]
a.clip('die', L, {'tilt': die_t, 'body': spin(1.3, 1.5) + [(1.8, (0, 0, 180))], 'blade': spin(1.2, 3) + [(1.5, (0, 0, 60)), (1.8, (0, 0, 70))],
                  'head': [(0, Z3), (0.6, (0, 0, 40)), (1.8, (0, 0, -30))]})

if len(sys.argv) > 1 and sys.argv[-1] == 'preview':
    os.makedirs('/tmp/dnc', exist_ok=True)
    for nm, t in (('idle-loop', 0.25), ('idle-loop', 1.25), ('walk-loop', 0.3), ('attack', 0.16), ('die', 0.8), ('die', 1.8)):
        a.preview('/tmp/dnc/p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)), nm, t, (1.2, -2.2, 0.8), (0, 0, 0.45))
a.export(os.path.join(ROOT, 'actors', 'dancer_tripo.glb'))
print('adopted dancer: clips', a.names)
if len(sys.argv) > 1 and sys.argv[-1] == 'check':
    import bpy
    ad = a.ob.animation_data
    for tr in ad.nla_tracks:
        tr.mute = True
    ad.action = bpy.data.actions['attack']
    try:
        ad.action_slot = ad.action.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(int(round(0.16 * 30)))
    bpy.context.view_layer.update()
    print('CHECK head at attack peak', tuple(round(x, 3) for x in (a.ob.matrix_world @ a.ob.pose.bones['head'].head)))
