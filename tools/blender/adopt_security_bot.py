"""adopt_security_bot.py - the security bot from Tripo (Eric, 14 Dec: "a security bot that can replace the Light
Arachnos. It prances and scuttles on its four robotic feet and fires from the red lights on its front. The Mall Watch
one would be a smaller version."), rigged and given its clips (security_bot_clips.py). Both the Light Arachno Sentry
(ch_arachno) and the Robotorium's Mall Watch Arachno (rt_mallwatch, smaller in its def) wear it.
    python3 adopt_security_bot.py            writes actors/security_bot_tripo.glb
    python3 adopt_security_bot.py paint      and a picture of which bone moves what, /tmp/sb/paint.png
    python3 adopt_security_bot.py preview    and pictures of the poses in /tmp/sb
The source (actors/source/security_bot_tripo.glb, from Eric's FBX with its transform applied): 9,538 triangles, one
2,048 px colour map; 0.57 across and 1.0 tall, facing -Y (+X its left, Z up), on the floor at z = 0. A tall cream and
red hull like a bell, a red front panel with two round red lights low on it (the guns), armour pods round its
shoulders, a probe hanging under its middle, and four hooked legs, one at each corner: a thigh out from under the hull
to a knee with a round joint, and a curved claw down from it to the floor. It is a machine, so every vertex follows one
bone whole:
    root > body > probe                    the hull and all on it; the probe under it
    body > hip_<fl|fr|bl|br> > claw_<..>   each leg: the thigh, and the claw from the knee (f front, b back; l its left)
A vertex near a leg's line (low, off the middle) is that leg's, its thigh or claw by which is nearer; under the middle,
the probe; the rest, the hull."""
import sys, os, math
import bpy
import adopt
import security_bot_clips as clips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'actors', 'source', 'security_bot_tripo.glb')
OUT = os.path.join(ROOT, 'actors', 'security_bot_tripo.glb')

# Each leg's corner (x, y signs) and where its claw meets the floor, read off the model's slices.
CORNERS = {'fl': (1, -1, (0.17, -0.24)), 'fr': (-1, -1, (-0.15, -0.24)), 'bl': (1, 1, (0.22, 0.22)), 'br': (-1, 1, (-0.17, 0.19))}
HIP_Z, KNEE = 0.33, (0.25, 0.23, 0.36)


def leg_points(q):
    sx, sy, tip = CORNERS[q]
    return (0.06 * sx, 0.06 * sy, HIP_Z), (KNEE[0] * sx, KNEE[1] * sy, KNEE[2]), (tip[0], tip[1], 0.0)


def bones():
    out = [('root', None, (0, 0, 0), (0, 0, 0.15)),
           ('body', 'root', (0, 0, 0.30), (0, 0, 0.95)),
           ('probe', 'body', (0, -0.06, 0.30), (0, -0.06, 0.06))]
    for q in CORNERS:
        hip, knee, tip = leg_points(q)
        out.append(('hip_' + q, 'body', hip, knee))
        out.append(('claw_' + q, 'hip_' + q, knee, tip))
    return out


def _seg(p, a, b):
    ab = [b[k] - a[k] for k in range(3)]
    ap = [p[k] - a[k] for k in range(3)]
    t = max(0.0, min(1.0, sum(ab[k] * ap[k] for k in range(3)) / max(1e-9, sum(x * x for x in ab))))
    return math.sqrt(sum((ap[k] - t * ab[k]) ** 2 for k in range(3)))


def assign(p, old):
    x, y, z = p
    if abs(x) < 0.06 and -0.14 < y < 0.02 and z < 0.29:
        return 'probe'
    if z > 0.44 or math.hypot(x, y) < 0.11:
        return 'body'
    best, near = 'body', 0.075
    for q in CORNERS:
        hip, knee, tip = leg_points(q)
        for nm, a, b in (('hip_' + q, hip, knee), ('claw_' + q, knee, tip)):
            dd = _seg(p, a, b)
            if dd < near:
                best, near = nm, dd
    return best


def build():
    a = adopt.Adopted(SRC)
    a.rerig(bones(), assign)
    for img in bpy.data.images:                           # Tripo's name for its map is a long id; give it a plain one
        if img.name.startswith('tripo_image'):
            img.name = 'Security_Bot_basecolor'
    return a


if __name__ == '__main__':
    a = build()
    print('vertices per bone:', dict(sorted(a.counts.items())))
    if 'paint' in sys.argv:
        adopt.paint(a, '/tmp/sb/paint.png', views=((0, -1.6, 0.6), (1.6, 0, 0.6), (-1.2, 1.2, 0.9), (0.3, -0.6, -0.5)),
                    look_at=(0, 0, 0.4), res=(480, 480))
        sys.exit(0)
    clips.write(a)
    if 'preview' in sys.argv:
        clips.preview(a)
    a.export(OUT)
    adopt.plain_jpegs(OUT, 90)
    print('adopted security bot: clips', a.names)
