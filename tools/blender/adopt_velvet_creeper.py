"""adopt_velvet_creeper.py - Port Liberty's Velvet Creeper from Tripo (Eric, 14 Dec: "the gooey Velvet Creeper. It
should sort of drag itself forward with its rubbery 'Arms' until it's in range, whipping its limbs and biting. The body
should undulate. When it is killed or at rest, it can collapse into a bubbly puddle or hang from the ceiling like a
stringy bag of goo that will drop to the floor and form up."), rigged and given its clips (velvet_creeper_clips.py).
    python3 adopt_velvet_creeper.py            writes actors/velvet_creeper_tripo.glb
    python3 adopt_velvet_creeper.py paint      and a picture of which bone moves what, /tmp/vc/paint.png
    python3 adopt_velvet_creeper.py preview    and pictures of the poses in /tmp/vc
The source (actors/source/velvet_creeper_tripo.glb): 4,865 triangles in 1,600 loose pieces, one 4,096 px colour map
(written at 2,048 here); 1.0 across and 0.6 tall, facing -Y (+X its left, Z up), origin on the floor under it. A hunched
head with a mouth of teeth, strands of drool from the chin to the floor, and three thick rubbery limbs from the
shoulders to the floor: its right arm forward and out (-X, -Y), its left arm out to the side (+X), and one behind
(-X, +Y), with a spiked cloak of membrane hung between them (read from slices of the mesh, /tmp/vc). It came with no
skeleton. Here, a soft one:
    root > body > chest > head > jaw                        up the middle; the jaw is the lower lip and its teeth
    head > drool_r_1 > drool_r_2, drool_l_1 > drool_l_2     the strands from the chin to the floor, right and left
    chest > arm_r_1..4, arm_l_1..4, tail_1..4               each limb in four, shoulder to the tip on the floor
Every vertex is shared between the three bones nearest it, by how near (so the cloak between two limbs stretches between
them, as goo would); the lower lip follows the jaw. The engine's jelly shader makes the surface wobble, wet and bubbly."""
import sys, os, math
import adopt
import velvet_creeper_clips as clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'velvet_creeper_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'velvet_creeper_tripo.glb')

X0 = -0.03                                               # the middle of the body, across
SPINE = [('root', None, (X0, 0.0, 0.0), (X0, 0.0, 0.10)),
         ('body', 'root', (X0, 0.0, 0.10), (X0, -0.01, 0.30)),
         ('chest', 'body', (X0, -0.01, 0.30), (X0, -0.03, 0.46)),
         ('head', 'chest', (X0, -0.03, 0.46), (X0, -0.05, 0.62)),
         ('jaw', 'head', (-0.025, -0.05, 0.505), (-0.025, -0.135, 0.49)),
         ('drool_r_1', 'head', (-0.04, -0.10, 0.47), (-0.07, -0.14, 0.25)),
         ('drool_r_2', 'drool_r_1', (-0.07, -0.14, 0.25), (-0.12, -0.24, 0.02)),
         ('drool_l_1', 'head', (-0.01, -0.10, 0.47), (0.01, -0.13, 0.25)),
         ('drool_l_2', 'drool_l_1', (0.01, -0.13, 0.25), (0.06, -0.22, 0.02))]
# Each limb's line, shoulder to tip, read off the slices (the middle of its cross-section at each height).
LIMBS = {'arm_r': [(-0.12, -0.08, 0.46), (-0.24, -0.21, 0.33), (-0.31, -0.29, 0.18), (-0.36, -0.36, 0.06), (-0.46, -0.47, 0.0)],
         'arm_l': [(0.07, 0.0, 0.46), (0.19, 0.01, 0.34), (0.26, 0.0, 0.19), (0.32, 0.0, 0.07), (0.49, -0.03, 0.0)],
         'tail': [(-0.10, 0.07, 0.46), (-0.20, 0.19, 0.33), (-0.27, 0.26, 0.19), (-0.31, 0.32, 0.07), (-0.42, 0.47, 0.0)]}


def bones():
    out = list(SPINE)
    for nm, pts in LIMBS.items():
        for i in range(4):
            out.append(('%s_%d' % (nm, i + 1), 'chest' if i == 0 else '%s_%d' % (nm, i), pts[i], pts[i + 1]))
    return out


def _seg(p, a, b):
    ab = [b[k] - a[k] for k in range(3)]
    ap = [p[k] - a[k] for k in range(3)]
    t = max(0.0, min(1.0, sum(ab[k] * ap[k] for k in range(3)) / max(1e-9, sum(x * x for x in ab))))
    return math.sqrt(sum((ap[k] - t * ab[k]) ** 2 for k in range(3)))


def _jaw(p):
    """How much of the lower lip a vertex is: in front of the face, under the line of the mouth, over the chin."""
    x, y, z = p
    if z < 0.465 or z > 0.52 or abs(x + 0.025) > 0.065 or y > -0.06:
        return 0.0
    under = max(0.0, min(1.0, (0.514 - z) / 0.008)) * max(0.0, min(1.0, (z - 0.465) / 0.015))
    front = max(0.0, min(1.0, (-0.065 - y) / 0.015))
    return under * front


BONES = bones()
SEGS = [(nm, h, t) for nm, _, h, t in BONES if nm != 'jaw']


def assign(p, old):
    p = tuple(p)
    w = sorted(((1.0 / (_seg(p, h, t) + 0.015) ** 4, nm) for nm, h, t in SEGS), reverse=True)[:3]
    tot = sum(x for x, _ in w)
    out = {nm: x / tot for x, nm in w}
    j = _jaw(p)
    if j > 0.0:
        out = {nm: v * (1.0 - j) for nm, v in out.items()}
        out['jaw'] = out.get('jaw', 0.0) + j
    return out


def build():
    a = adopt.Adopted(SRC)
    a.rerig(BONES, assign)
    return a


if __name__ == '__main__':
    a = build()
    print('vertices per bone:', dict(sorted(a.counts.items())))
    if 'paint' in sys.argv:
        adopt.paint(a, '/tmp/vc/paint.png', views=((0, -1.6, 0.5), (1.6, 0, 0.5), (-1.2, 1.2, 0.9), (0.01, 0, 2.0)),
                    look_at=(0, 0, 0.28), res=(480, 440))
        sys.exit(0)
    clips.write(a, LIMBS)
    if 'preview' in sys.argv:
        clips.preview(a)
    a.export(OUT)
    adopt.plain_jpegs(OUT, 88, lambda im: im.resize((2048, 2048)))
    print('adopted velvet creeper: clips', a.names)
