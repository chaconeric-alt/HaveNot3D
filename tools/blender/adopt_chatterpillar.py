"""adopt_chatterpillar.py - the Chatterpillar Gamma from Tripo (Eric, 12 Dec: "another cybernetic threat that infests
installations ... It should run, slithering like a snake, with its segmented body wiggling as it scrambles along floors,
walls, or ceilings. When it reaches a target, it rears up as shown and begins to attack with its bladed arms!"),
rigged, put on one texture and given its clips (chatterpillar_clips.py).
    python3 adopt_chatterpillar.py            writes actors/chatterpillar_tripo.glb
    python3 adopt_chatterpillar.py paint      and a picture of which bone moves what, /tmp/chp/paint.png
    python3 adopt_chatterpillar.py preview    and pictures of the poses in /tmp/chp
    python3 adopt_chatterpillar.py film       and frames of the walk, the run and an attack, /tmp/chp/film_*.png
The source (actors/source/chatterpillar_tripo.glb): 9,772 triangles in 152 parts, each with a colour map of its own
(32 to 1,024 px); a plated centipede facing -Y (+X its left, Z up), its front third reared in an S, a mantis's two
bladed arms raised, antennae, a pair of legs to each plate of its front half; its back half folded back alongside the
front in a hairpin, so it lies 1.0 long though its body is 1.9. It came with no skeleton. Here:
  - the model's origin on the floor under the reared chest (CHEST), the middle of the actor's body;
  - one texture: the 152 maps packed into one 2,048 px map (each a power of two, so they pack without gaps; the
    left flank's 1,024 px map made 512 to fit), each part's UVs moved onto its own square, one material for all;
  - a skeleton along the body's centre line (traced from the model: CENTRE), head to tail tip: the head, five neck
    bones down the S, a short root at the foot of the S, and back from it five
    body bones, two round the hairpin and five down the folded half; a bone for each of the 15 legs from its hip; the
    two arms each in three (upper arm, forearm, blade); the two antennae;
  - each vertex of the body follows the bone of the stretch of centre line it lies along (the stretch of its own half
    of the hairpin), shared with the next across each joint; a small piece (a spike, a claw, a plate's bolt) follows
    one bone whole; legs, arms and antennae follow their own bones."""
import sys, os, io, json, math, struct
import bpy, bmesh
from mathutils import Vector
import adopt
import chatterpillar_clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'chatterpillar_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'chatterpillar_tripo.glb')
ATLAS = 2048
PAD = 2                                                  # pixels of each square's edge repeated round it

# The centre line, mouth to tail tip (traced from the model's body vertices, branch by branch, /tmp/chp/spine.py).
CENTRE = [(0.03, -0.46, 0.46), (0.0299, -0.4357, 0.4726), (0.0327, -0.4146, 0.4914), (0.0363, -0.3911, 0.5089),
          (0.038, -0.3662, 0.5112), (0.0379, -0.3436, 0.495), (0.0399, -0.319, 0.481), (0.0417, -0.2924, 0.4761),
          (0.0392, -0.2673, 0.47), (0.035, -0.2434, 0.4613), (0.0315, -0.2251, 0.4441), (0.0275, -0.2162, 0.4151),
          (0.0229, -0.2175, 0.382), (0.021, -0.2302, 0.3497), (0.0202, -0.2412, 0.3164), (0.0199, -0.2372, 0.2831),
          (0.0212, -0.2209, 0.254), (0.0175, -0.1974, 0.2311), (0.0094, -0.1726, 0.2097), (0.0048, -0.1555, 0.1804),
          (-0.0019, -0.1431, 0.1468), (-0.0102, -0.1207, 0.1268), (-0.0153, -0.0886, 0.1306), (-0.03, -0.06, 0.15),
          (-0.0344, -0.0336, 0.1284), (-0.0336, -0.0003, 0.1251), (-0.0371, 0.0339, 0.1229), (-0.0424, 0.0651, 0.1111),
          (-0.0462, 0.0956, 0.1064), (-0.0506, 0.1257, 0.1125), (-0.0525, 0.1559, 0.1124), (-0.0527, 0.1861, 0.1047),
          (-0.0529, 0.2154, 0.106), (-0.0539, 0.2435, 0.112), (-0.0553, 0.2727, 0.109), (-0.051, 0.304, 0.1089),
          (-0.05, 0.3361, 0.1149), (-0.0587, 0.3688, 0.119), (-0.0556, 0.4011, 0.1266), (-0.035, 0.43, 0.14),
          (-0.025, 0.47, 0.14), (0.0, 0.49, 0.14), (0.03, 0.48, 0.135), (0.0425, 0.46, 0.1325), (0.055, 0.44, 0.13),
          (0.0524, 0.4143, 0.1156), (0.0514, 0.3868, 0.1039), (0.0506, 0.358, 0.0967), (0.0567, 0.3294, 0.0961),
          (0.0613, 0.3009, 0.0977), (0.0579, 0.272, 0.0976), (0.0541, 0.2428, 0.0981), (0.05, 0.2141, 0.0991),
          (0.0462, 0.1859, 0.1042), (0.0433, 0.1578, 0.1117), (0.0385, 0.1296, 0.1168), (0.0328, 0.1015, 0.1215),
          (0.0283, 0.0729, 0.1263), (0.0256, 0.0429, 0.1294), (0.0254, 0.0108, 0.1324), (0.0313, -0.0186, 0.1289),
          (0.045, -0.04, 0.11)]
BASE_S = 0.64                                            # the foot of the S, along the centre line from the mouth
SECTIONS = {'N': (0.0, 0.70), 'L': (0.64, 1.227), 'P': (1.227, 1.38), 'R': (1.38, 1.9)}   # neck, flank, hairpin, folded half
NEXT = {'N': 'NL', 'L': 'NLP', 'P': 'LPR', 'R': 'PR'}   # the sections a piece may reach into from its own
LEGS = [4, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24]
ARM_PARTS = {'r': [0, 8, 74, 75, 47, 48, 81, 82, 83], 'l': [7, 25, 30, 36, 33, 84, 85, 68, 58, 59, 60, 71, 76, 77]}
ANTENNAE = {'ant_r': 31, 'ant_l': 32}
# Each arm's joints, read off the model from the front (x, z); y is taken from the arm's own vertices round them.
ARM_JOINTS = {'r': [(-0.04, 0.44), (-0.138, 0.412), (-0.163, 0.55), (-0.278, 0.315)],
              'l': [(0.09, 0.425), (0.162, 0.355), (0.222, 0.492), (0.178, 0.228)]}
BLEND = 0.025                                            # how far either side of a joint two bones share a vertex
SMALL = 40                                               # a piece of fewer triangles follows one bone whole


def arc():
    s = [0.0]
    for a, b in zip(CENTRE, CENTRE[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


S = arc()
LENGTH = S[-1]


def at_s(s):
    """The point of the centre line s along it from the mouth."""
    s = min(max(s, 0.0), LENGTH)
    for i in range(1, len(S)):
        if S[i] >= s:
            t = (s - S[i - 1]) / max(1e-6, S[i] - S[i - 1])
            return Vector(CENTRE[i - 1]).lerp(Vector(CENTRE[i]), t)
    return Vector(CENTRE[-1])


BASE = at_s(BASE_S)
CHEST = Vector((0.02, -0.24, 0.0))                       # on the floor under the reared chest: the model's new origin,
SHIFT = -CHEST                                           # the middle of the actor's body, where shots at it are taken


def spans():
    """The spine's bones as (name, parent, s_from, s_to): from the root forward to the mouth, and back to the tip."""
    out = [('root', None, BASE_S, 0.70)]
    nk = [BASE_S + (0.165 - BASE_S) * k / 5 for k in range(6)]
    prev = 'root'
    for k in range(5):
        out.append(('neck%d' % (k + 1), prev, nk[k], nk[k + 1]))
        prev = 'neck%d' % (k + 1)
    out.append(('head', prev, 0.165, 0.0))
    marks = ([0.70 + (1.227 - 0.70) * k / 5 for k in range(5)] + [1.227, 1.3035] + [1.38 + (LENGTH - 1.38) * k / 5 for k in range(6)])
    names = ['body1', 'body2', 'body3', 'body4', 'body5', 'loop1', 'loop2', 'tail1', 'tail2', 'tail3', 'tail4', 'tail5']
    prev = 'root'
    for k, n in enumerate(names):
        out.append((n, prev, marks[k], marks[k + 1]))
        prev = n
    return out


SPINE = spans()


def section(s):
    for k, (a, b) in SECTIONS.items():
        if a <= s <= b:
            return k
    return 'R'


def nearest_s(p, allowed=None):
    """How far along the centre line the point of it nearest p is (searching only the allowed sections)."""
    best, bs = 1e9, 0.0
    for i in range(len(CENTRE) - 1):
        a, b = Vector(CENTRE[i]), Vector(CENTRE[i + 1])
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
        s = S[i] + t * (S[i + 1] - S[i])
        if allowed and section(s) not in allowed:
            continue
        d = (a + ab * t - p).length
        if d < best:
            best, bs = d, s
    return bs


def bone_at(s):
    """The spine bone over s, and the one it shares s with near a joint ({bone: weight})."""
    for n, _p, a, b in SPINE:
        lo, hi = min(a, b), max(a, b)
        if lo <= s <= hi:
            w = {n: 1.0}
            for m, _q, c, e in SPINE:          # a joint near s: the bone on its other side takes a share
                if m == n:
                    continue
                for j in (c, e):
                    if j in (a, b) and abs(s - j) < BLEND and not (min(c, e) <= s <= max(c, e)):
                        sh = 0.5 * (1 - abs(s - j) / BLEND)
                        w = {n: 1 - sh, m: sh}
            return w
    return {'tail5': 1.0}


# ---------------------------------------------------------------- reading the parts
def part_of(ob):
    return int(ob.name.split('_')[-1].split('.')[0])


def survey(meshes):
    """For every part: its vertices (world), triangles, centroid."""
    info = {}
    for m in meshes:
        ps = [m.matrix_world @ v.co for v in m.data.vertices]
        info[part_of(m)] = {'ps': ps, 'tris': sum(len(p.vertices) - 2 for p in m.data.polygons),
                            'c': sum(ps, Vector()) / max(1, len(ps))}
    return info


def leg_bones(info):
    """A bone for each leg: from its hip (its end nearest the body's centre line) to its tip (its far end)."""
    out = []
    for k in LEGS:
        ps = info[k]['ps']
        sec = 'L'                                      # every leg is the front half's: those of its left side
        dist = [(p - at_s(nearest_s(p, 'NL'))).length for p in ps]     # run in under the folded half
        dmin = min(dist)
        hip = sum((p for p, d in zip(ps, dist) if d < dmin + 0.012), Vector())
        hip /= max(1, sum(1 for d in dist if d < dmin + 0.012))
        tip = max(ps, key=lambda p: (p - hip).length)
        s = nearest_s(hip, 'NL')
        parent = 'root' if section(s) == 'N' else max(bone_at(s).items(), key=lambda kv: kv[1])[0]   # (the front legs
        # stand on the floor under the S: on the root, they stay put when the neck is laid flat or reared)
        side = 'l' if (tip - hip).x > 0 else 'r'
        out.append({'name': 'leg%d' % k, 'part': k, 'hip': hip, 'tip': tip, 'parent': parent, 's': s, 'side': side})
    out.sort(key=lambda b: b['s'])
    return out


def arm_bones(info):
    out = {}
    for side, parts in ARM_PARTS.items():
        ps = [p for k in parts for p in info[k]['ps']]
        js = []
        for x, z in ARM_JOINTS[side]:
            near = [p for p in ps if abs(p.x - x) < 0.03 and abs(p.z - z) < 0.03]
            y = sum(p.y for p in near) / len(near) if near else -0.31
            js.append(Vector((x, y, z)))
        out[side] = js
    return out


def antenna_bones(info):
    out = {}
    head = at_s(0.08)
    for n, k in ANTENNAE.items():
        ps = info[k]['ps']
        base = min(ps, key=lambda p: (p - head).length)
        tip = max(ps, key=lambda p: (p - base).length)
        out[n] = (base, tip)
    return out


# ---------------------------------------------------------------- the skeleton and who follows what
def skeleton(legs, arms, ants):
    sh = SHIFT
    bones = []
    for n, p, a, b in SPINE:
        bones.append((n, p, tuple(at_s(a) + sh), tuple(at_s(b) + sh)))
    for lg in legs:
        bones.append((lg['name'], lg['parent'], tuple(lg['hip'] + sh), tuple(lg['tip'] + sh)))
    for side, js in arms.items():
        nm = ['arm_%s' % side, 'fore_%s' % side, 'blade_%s' % side]
        par = ['neck5', nm[0], nm[1]]
        for i in range(3):
            bones.append((nm[i], par[i], tuple(js[i] + sh), tuple(js[i + 1] + sh)))
    for n, (b, t) in ants.items():
        bones.append((n, 'head', tuple(b + sh), tuple(t + sh)))
    return bones


def assigner(info, legs, arms):
    """assign(p, followed): which bone a vertex follows. followed holds 'part_<k>', the piece it belongs to."""
    leg_of = {lg['part']: lg['name'] for lg in legs}
    arm_of = {k: side for side, ks in ARM_PARTS.items() for k in ks}
    ant_of = {k: n for n, k in ANTENNAE.items()}
    whole = {}                                           # small pieces: one bone, from where the piece is
    sec_of = {}
    for k, inf in info.items():
        sec_of[k] = section(nearest_s(inf['c']))
        if inf['tris'] < SMALL and k not in leg_of and k not in arm_of and k not in ant_of:
            w = bone_at(nearest_s(inf['c'], NEXT[sec_of[k]]))
            whole[k] = max(w.items(), key=lambda kv: kv[1])[0]

    def seg_dist(p, a, b):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
        return (a + ab * t - p).length

    def assign(p, followed):
        p0 = p - SHIFT                                    # back in the source's terms
        k = next((int(g[5:]) for g in followed if g.startswith('part_')), None)
        if k in leg_of:
            return leg_of[k]
        if k in ant_of:
            return ant_of[k]
        if k in arm_of:
            js = arms[arm_of[k]]
            names = ['arm_', 'fore_', 'blade_']
            i = min(range(3), key=lambda i: seg_dist(p0, js[i], js[i + 1]))
            return names[i] + arm_of[k]
        if k in whole:
            return whole[k]
        return bone_at(nearest_s(p0, NEXT[sec_of.get(k, 'L')]))
    return assign


# ---------------------------------------------------------------- one texture
def glb_images(path):
    """The source's maps, by image index: PIL images."""
    from PIL import Image
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    doc = json.loads(b[20:20 + n])
    at = 20 + n + 8
    out = []
    for im in doc['images']:
        v = doc['bufferViews'][im['bufferView']]
        o = at + v.get('byteOffset', 0)
        out.append((im.get('name', ''), Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB')))
    return out


def pack(sizes):
    """Squares of power-of-two sides into one ATLAS square, biggest first: (x, y) of each, top-left."""
    free = [(0, 0, ATLAS)]
    spots = {}
    for i in sorted(range(len(sizes)), key=lambda i: -sizes[i]):
        s = sizes[i]
        fit = [f for f in free if f[2] >= s]
        if not fit:
            raise ValueError('the maps do not fit the atlas')
        f = min(fit, key=lambda f: (f[2], f[1], f[0]))
        free.remove(f)
        x, y, w = f
        while w > s:                                      # split it in four, keep the top-left
            w //= 2
            free += [(x + w, y, w), (x, y + w, w), (x + w, y + w, w)]
        spots[i] = (x, y)
    return spots


def atlas(mesh_obj):
    """Every part's map packed into one, its faces' UVs moved onto it, one material for all."""
    import numpy as np
    from PIL import Image
    pics = glb_images(SRC)
    by_name = {nm.rsplit('.', 1)[0]: im for nm, im in pics}
    me = mesh_obj.data
    slot_img = []
    for mat in me.materials:
        img = next((n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
        key = img.name.rsplit('.', 1)[0] if img else ''
        slot_img.append(key)
    keys = sorted(set(slot_img))
    pil = {k: by_name[k] for k in keys}
    pil = {k: (im.resize((512, 512), Image.LANCZOS) if im.size[0] > 512 and 'part_5_' in k else im) for k, im in pil.items()}
    sizes = [pil[k].size[0] for k in keys]
    spots = pack(sizes)
    sheet = np.zeros((ATLAS, ATLAS, 3), np.uint8)
    rect = {}
    for i, k in enumerate(keys):
        x, y = spots[i]
        s = sizes[i]
        inner = pil[k].resize((s - 2 * PAD, s - 2 * PAD), Image.LANCZOS)
        a = np.pad(np.asarray(inner), ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')
        sheet[y:y + s, x:x + s] = a
        rect[k] = (x + PAD, y + PAD, s - 2 * PAD)
    path = '/tmp/chp/atlas.jpg'
    os.makedirs('/tmp/chp', exist_ok=True)
    Image.fromarray(sheet).save(path, quality=92)
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        x, y, s = rect[slot_img[poly.material_index]]
        for li in poly.loop_indices:
            u, v = uv[li].uv
            u, v = u - math.floor(u) if not 0 <= u <= 1 else u, v - math.floor(v) if not 0 <= v <= 1 else v
            uv[li].uv = ((x + u * s) / ATLAS, (ATLAS - (y + s) + v * s) / ATLAS)
        poly.material_index = 0
    img = bpy.data.images.load(path)
    img.name = 'Chatterpillar_basecolor'
    img.pack()
    mat = bpy.data.materials.new('Chatterpillar')
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = img
    mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Roughness'].default_value = 0.9
    mat.use_backface_culling = False
    me.materials.clear()
    me.materials.append(mat)


def join(a):
    for o in bpy.data.objects:
        o.select_set(False)
    for m in a.meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = a.meshes[0]
    bpy.ops.object.join()
    a.meshes = [bpy.context.view_layer.objects.active]
    a.meshes[0].name = 'Chatterpillar'
    a.meshes[0].data.name = 'Chatterpillar'
    for g in list(a.meshes[0].vertex_groups):
        if g.name.startswith('part_'):
            a.meshes[0].vertex_groups.remove(g)


def build(args, out=OUT, more=None, change=None):
    """out: the .glb to write; more(a): clips of its own for a kind made from it; change: its map recoloured on the way
    out (adopt.plain_jpegs). The Gamma Chatterpillar is made so (adopt_gamma.py)."""
    a = adopt.Adopted(SRC)
    for o in list(bpy.data.objects):
        if o.type == 'EMPTY':
            for c in o.children:
                mw = c.matrix_world.copy()
                c.parent = None
                c.matrix_world = mw
            bpy.data.objects.remove(o)
    info = survey(a.meshes)
    legs = leg_bones(info)
    arms = arm_bones(info)
    ants = antenna_bones(info)
    for m in a.meshes:                                    # each piece known by a group of its own
        m.vertex_groups.new(name='part_%d' % part_of(m)).add(list(range(len(m.data.vertices))), 1.0, 'REPLACE')
        m.location += SHIFT
    bpy.context.view_layer.update()
    a.rerig(skeleton(legs, arms, ants), assigner(info, legs, arms))
    join(a)
    atlas(a.meshes[0])
    json.dump({'legs': [{'name': lg['name'], 'side': lg['side'], 's': round(lg['s'], 3), 'parent': lg['parent']} for lg in legs],
               'shift': list(SHIFT)}, open('/tmp/chp/rig.json', 'w'))
    if 'paint' in args:
        adopt.paint(a, '/tmp/chp/paint.png', views=((1.6, -1.2, 0.8), (2.0, 0, 0.4), (0, 0, 2.2), (-1.2, 1.4, 0.8)),
                    look_at=(0, 0.25, 0.2), res=(440, 380))
    chatterpillar_clips.write(a, legs)
    if more:
        more(a)
    if 'preview' in args:
        for nm, t, frm, at in chatterpillar_clips.SHOTS:
            a.preview('/tmp/chp/p_%s_%03d.png' % (nm.replace('-loop', ''), int(round(t * 100))), nm, t,
                      look_from=frm, look_at=at, res=(420, 340))
    if 'film' in args:                                    # frames of a few clips, for a moving picture
        for nm, frm, at, n in (('walk-loop', (2.6, -0.6, 1.3), (0, 0.35, 0.05), 12), ('attack', (1.3, -1.5, 0.7), (0, 0.15, 0.3), 12),
                               ('run-loop', (0.4, 0.35, 3.2), (0, 0.4, 0.0), 8)):
            L = bpy.data.actions[nm].frame_range[1] / 30.0
            for i in range(n):
                a.preview('/tmp/chp/film_%s_%02d.png' % (nm.replace('-loop', ''), i), nm, L * i / n, look_from=frm, look_at=at,
                          res=(480, 360))
    a.export(out)
    adopt.plain_jpegs(out, change=change)                 # Godot will not read the maps as Blender writes them


if __name__ == '__main__':
    build(sys.argv[1:])
