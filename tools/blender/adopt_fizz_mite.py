"""adopt_fizz_mite.py - Port Liberty's Fizz Mite from Tripo (Eric, 14 Dec: "this is the Tripo Fizz Mite! Although the
teeny roach models are adorable... Let's use this one."), rigged and given its clips (fizz_mite_clips.py).
    python3 adopt_fizz_mite.py            writes actors/fizz_mite_tripo.glb
    python3 adopt_fizz_mite.py paint      and a picture of which bone moves what, /tmp/fm/paint.png
    python3 adopt_fizz_mite.py preview    and pictures of the poses in /tmp/fm
The source (actors/source/fizz_mite_tripo.glb, from Eric's Fizz_Mite.fbx with its transform applied): 10,659
triangles, thinned here to about 6,000; one 4,096 px colour map, written at 2,048. 1.0 across and 0.73 tall, facing -Y
(+X its left, Z up), on the floor at z = 0. A mite: a big pale sac of an abdomen behind, a dark spiked head in front
with two palps, and six hooked legs (three pairs) arching high from the body and down to the floor. No skeleton came
with it. Here:
    root > thorax > sac                          the body, and the sac behind it
    thorax > head > palp_l, palp_r               the head and its two palps (it bites with them)
    thorax > leg_<l|r><1|2|3>_1..4               each leg in four, from the body to the claw: 1 front, 3 back
Which is sac and which is mite is told by the colour of the map under each vertex: the sac is pale, the rest dark (a
pale fleck on a leg is not the sac: it must be in the sac's ball too). A pale vertex follows the sac (shared with the thorax where they meet); the middle of the front, over the palps, the head; the
strands under the body, the thorax; any other dark one the two bones nearest it, sharply (chitin bends at its joints)."""
import sys, os, math
import bpy
from PIL import Image
import adopt
import fizz_mite_clips as clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'fizz_mite_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'fizz_mite_tripo.glb')
THIN = 0.56                                               # of the triangles kept: about 6,000

BODY = [('root', None, (0.0, -0.05, 0.0), (0.0, -0.05, 0.15)),
        ('thorax', 'root', (0.0, -0.05, 0.30), (0.0, -0.20, 0.34)),
        ('sac', 'thorax', (0.0, -0.02, 0.36), (0.0, 0.32, 0.50)),
        ('head', 'thorax', (0.0, -0.20, 0.34), (0.0, -0.37, 0.30)),
        ('palp_l', 'head', (0.035, -0.33, 0.30), (0.05, -0.42, 0.15)),
        ('palp_r', 'head', (-0.035, -0.33, 0.30), (-0.05, -0.42, 0.15))]
# Each leg's line, body to claw, read off the model from above, the front and the side (its dark vertices only, the sac
# set aside by colour). Its left (+X) legs; the right ones are their mirror but for the front claw, which stands nearer.
LEGS = {'l1': [(0.08, -0.28, 0.32), (0.17, -0.35, 0.33), (0.21, -0.40, 0.20), (0.22, -0.44, 0.08), (0.22, -0.47, 0.0)],
        'l2': [(0.10, -0.16, 0.36), (0.28, -0.22, 0.55), (0.46, -0.30, 0.34), (0.42, -0.29, 0.12), (0.30, -0.23, 0.0)],
        'l3': [(0.08, 0.00, 0.36), (0.24, 0.10, 0.52), (0.45, 0.25, 0.33), (0.42, 0.22, 0.12), (0.37, 0.18, 0.0)]}
LEGS['r1'] = [(-0.08, -0.28, 0.32), (-0.17, -0.32, 0.33), (-0.20, -0.34, 0.20), (-0.19, -0.34, 0.08), (-0.17, -0.34, 0.0)]
LEGS['r2'] = [(-x, y, z) for x, y, z in LEGS['l2']]
LEGS['r3'] = [(-x, y, z) for x, y, z in LEGS['l3']]


def bones():
    out = list(BODY)
    for nm, pts in LEGS.items():
        for i in range(4):
            out.append(('leg_%s_%d' % (nm, i + 1), 'thorax' if i == 0 else 'leg_%s_%d' % (nm, i), pts[i], pts[i + 1]))
    return out


def _seg(p, a, b):
    ab = [b[k] - a[k] for k in range(3)]
    ap = [p[k] - a[k] for k in range(3)]
    t = max(0.0, min(1.0, sum(ab[k] * ap[k] for k in range(3)) / max(1e-9, sum(x * x for x in ab))))
    return math.sqrt(sum((ap[k] - t * ab[k]) ** 2 for k in range(3)))


BONES = bones()
DARK = [(nm, h, t) for nm, _, h, t in BONES if nm != 'sac']
PALE = {}                                                 # a vertex's place (rounded) -> it is pale
SAC = (0.0, 0.15, 0.39)                                   # the middle of the sac (it is 0.32 round): pale and in it, sac


def _shade(a):
    """Which vertices are on the pale sac: the colour map under each, by its UV."""
    m = a.meshes[0]
    img = m.data.materials[0].node_tree.nodes['Image Texture'].image
    w, h = img.size
    px = list(img.pixels)
    uv = m.data.uv_layers.active.data
    for poly in m.data.polygons:
        for li in poly.loop_indices:
            v = m.data.vertices[m.data.loops[li].vertex_index]
            u, vv = uv[li].uv
            i = (min(h - 1, max(0, int(vv * h))) * w + min(w - 1, max(0, int(u * w)))) * 4
            key = tuple(round(c, 4) for c in (m.matrix_world @ v.co))
            PALE[key] = PALE.get(key, False) or (px[i] + px[i + 1] + px[i + 2]) / 3 > 0.55


def _palp(p):
    return p[1] < -0.31 and p[2] < 0.31 and abs(p[0]) < 0.09


def assign(p, old):
    p = tuple(p)
    if PALE.get(tuple(round(c, 4) for c in p), False) and math.dist(p, SAC) < 0.36:
        front = max(0.0, min(1.0, (p[1] + 0.02) / 0.1))   # the sac, shading into the thorax at its front
        return {'sac': front, 'thorax': 1.0 - front} if front < 1.0 else 'sac'
    if abs(p[0]) < 0.14 and -0.3 < p[1] < 0.1 and p[2] < 0.26:
        return 'thorax'                                   # the strands that hang under the body
    if abs(p[0]) < 0.11 and p[1] < -0.13 and p[2] > 0.24 and not _palp(p):
        return 'head'                                     # the head and its crown of spikes, where the legs come out
    w = sorted(((1.0 / (_seg(p, h, t) + 0.01) ** 6, nm) for nm, h, t in DARK), reverse=True)[:2]
    tot = sum(x for x, _ in w)
    return {nm: x / tot for x, nm in w}


def build():
    a = adopt.Adopted(SRC)
    a.decimate(THIN)
    _shade(a)
    a.rerig(BONES, assign)
    return a


if __name__ == '__main__':
    a = build()
    print('vertices per bone:', dict(sorted(a.counts.items())))
    if 'paint' in sys.argv:
        adopt.paint(a, '/tmp/fm/paint.png', views=((0, -1.6, 0.5), (1.6, 0, 0.5), (-1.2, 1.2, 0.9), (0.01, 0, 2.0)),
                    look_at=(0, -0.05, 0.3), res=(480, 440))
        sys.exit(0)
    clips.write(a, LEGS)
    if 'preview' in sys.argv:
        clips.preview(a)
    a.export(OUT)
    adopt.plain_jpegs(OUT, 88, lambda im: im.resize((2048, 2048)))
    print('adopted fizz mite: clips', a.names)
