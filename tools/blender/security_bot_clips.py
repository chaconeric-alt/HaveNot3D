"""security_bot_clips.py - the security bot's clips, written as poses (adopt_security_bot.py rigs it and calls write).
Model axes: it faces -Y, +X is its left, Z up; a key's rotation is about those axes (mz.Rig.clip). Every clip keys
every bone, so nothing one clip does is left behind in the next.
    idle-loop     it stands and scans: the hull turns a little one way and the other, the weight shifts on its feet
    walk-loop     it prances: its legs in diagonal pairs (front left with back right, then the others), each lifted
                  high and set down ahead, the hull bouncing on every step and rolling onto the pair that stands
    attack        it braces, feet wide, leans its lights at you and fires: four kicks at 0.5, 0.6, 0.7 and 0.8 s
    blast         the heavy shot: it crouches, sights, and the one big kick comes at 0.9 s
    hurt          a jolt
    die           its legs give way, the hull drops and tips over onto its side
    dormant-loop  powered down (in its cradle): sunk low, legs splayed, the probe drawn up
    startle       powering up: it rises out of the crouch, taps its feet and settles"""
import math, os
from mathutils import Quaternion, Vector

Z3 = (0.0, 0.0, 0.0)
ONE = (1.0, 1.0, 1.0)
LEGS = ['fl', 'fr', 'bl', 'br']
PAIR = {'fl': 0.0, 'br': 0.0, 'fr': 0.5, 'bl': 0.5}       # the diagonal pairs, half a stride apart
OUT = {'fl': (1, -1), 'fr': (-1, -1), 'bl': (1, 1), 'br': (-1, 1)}
NAMES = []


def sn(p, off=0.0):
    return math.sin((p + off) * 2 * math.pi)


def R(rot=Z3, tr=Z3, sc=ONE):
    return (tuple(rot), tuple(tr), tuple(sc))


def out(leg, up, rnd=0.0):
    """A leg out at its corner: lifted by up degrees (its far end up and out), swung round the hull by rnd."""
    sx, sy = OUT[leg]
    d = (sx / math.sqrt(2), sy / math.sqrt(2))
    q = Quaternion((0, 0, 1), math.radians(rnd)) @ Quaternion(Vector((d[1], -d[0], 0)), math.radians(up))
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


def fwd(leg):
    """Which way round (about Z) swings this leg's foot forward (-Y): a turn about Z moves the foot across its leg, and
    for a leg on its left (+X) a turn the other way round brings it forward."""
    return -float(OUT[leg][0])


def mix(P, Q, t):
    t = max(0.0, min(1.0, t))
    res = {}
    for b in set(P) | set(Q):
        p, q = P.get(b, R()), Q.get(b, R())
        res[b] = tuple(tuple(p[k][i] + (q[k][i] - p[k][i]) * t for i in range(3)) for k in range(3))
    return res


def track(samples):
    keys = {b: [] for b in NAMES}
    for t, P in samples:
        for b in NAMES:
            r, tr, sc = P.get(b, R())
            keys[b].append((t, r, tr, sc))
    return keys


def loop(L, n, fn):
    return track([(L * i / n, fn(i / n)) for i in range(n + 1)])


# ------------------------------------------------------------------ poses
def idle(p):
    P = {'body': R((1.0 * sn(p, 0.2), 1.2 * sn(p, 0.45), 9 * sn(p)), (0, 0, 0.004 * sn(2 * p))),
         'probe': R((5 * sn(p, -0.15), 0, 0))}
    for k, leg in enumerate(LEGS):
        P['hip_' + leg] = R(out(leg, 2.5 * sn(p, k * 0.25)))
        P['claw_' + leg] = R(out(leg, -1.5 * sn(p, k * 0.25)))
    return P


def walk(p):
    bob = 0.026 * abs(sn(2 * p))
    P = {'body': R((-3 + 2 * sn(2 * p, 0.25), 4 * sn(p, 0.25), 2 * sn(p)), (0, 0, bob)),
         'probe': R((-8 * sn(2 * p, 0.1), 3 * sn(p), 0))}
    for leg in LEGS:
        q = (p + PAIR[leg]) % 1.0
        if q < 0.45:                                     # in the air: lifted high, set down ahead
            t = q / 0.45
            rnd = -12 + 24 * (0.5 - 0.5 * math.cos(math.pi * t))
            up = 38 * math.sin(math.pi * t)
            claw = -28 * math.sin(math.pi * t)
        else:                                            # on the floor: pushing back
            t = (q - 0.45) / 0.55
            rnd, up, claw = 12 - 24 * t, -2 * math.sin(math.pi * t), 0.0
        P['hip_' + leg] = R(out(leg, up, fwd(leg) * rnd))
        P['claw_' + leg] = R(out(leg, claw))
    return P


def brace(lean=8.0, sink=0.0):
    """Feet wide, the hull leaning its lights forward (lean degrees), sunk a little (sink)."""
    P = {'body': R((lean, 0, 0), (0, 0, -sink)), 'probe': R((-10, 0, 0))}
    for leg in LEGS:
        P['hip_' + leg] = R(out(leg, 6 + 180 * sink, fwd(leg) * (6 if leg[0] == 'f' else -6)))
        P['claw_' + leg] = R(out(leg, -6 - 160 * sink))
    return P


def kicked(P, k=1.0):
    """P with the hull kicked back by a shot."""
    Q = dict(P)
    r, tr, sc = P['body']
    Q['body'] = R((r[0] - 5 * k, r[1], r[2]), (tr[0], tr[1] + 0.012 * k, tr[2] + 0.004 * k), sc)
    return Q


def folded(p=0.0):
    P = {'body': R((4 + 0.6 * sn(p), 0, 0), (0, 0, -0.12)), 'probe': R((-55, 0, 0))}
    for leg in LEGS:
        P['hip_' + leg] = R(out(leg, 26))
        P['claw_' + leg] = R(out(leg, -34))
    return P


def write(a):
    NAMES[:] = [b.name for b in a.ob.data.bones]
    a.clip('idle-loop', 2.4, loop(2.4, 16, idle))
    a.clip('walk-loop', 0.6, loop(0.6, 16, walk))
    base = idle(0.0)
    b = brace()
    shots = [(0, base), (0.3, b)]
    for k, t in enumerate((0.5, 0.6, 0.7, 0.8)):
        shots += [(t, kicked(b)), (t + 0.05, b)]
    a.clip('attack', 1.05, track(shots + [(1.05, base)]))
    low = brace(12.0, 0.05)
    a.clip('blast', 1.4, track([(0, base), (0.55, low), (0.88, low), (0.9, kicked(low, 4.0)), (1.05, kicked(low, 1.5)), (1.4, base)]))
    jolt = dict(base)
    jolt['body'] = R((-6, 5, 4), (0.01, 0.015, 0))
    a.clip('hurt', 0.3, track([(0, base), (0.07, jolt), (0.3, base)]))
    give = {'body': R((10, 8, 0), (0, 0, -0.08)), 'probe': R((25, 0, 0))}
    for leg in LEGS:
        give['hip_' + leg] = R(out(leg, 30 if leg[1] == 'l' else 14))
        give['claw_' + leg] = R(out(leg, -40))
    down = dict(give)
    down['body'] = R((14, 62, 0), (0.08, 0, -0.16))
    down['probe'] = R((40, 0, 0))
    a.clip('die', 1.4, track([(0, base), (0.1, jolt), (0.5, give), (1.0, down), (1.15, mix(down, give, 0.12)), (1.4, down)]))
    a.clip('dormant-loop', 3.0, loop(3.0, 6, folded))
    tap = dict(base)
    tap['hip_fl'] = R(out('fl', 22))
    tap['hip_br'] = R(out('br', 18))
    tap2 = dict(base)
    tap2['hip_fr'] = R(out('fr', 22))
    tap2['hip_bl'] = R(out('bl', 18))
    a.clip('startle', 1.2, track([(0, folded()), (0.5, mix(folded(), base, 0.85)), (0.7, tap), (0.85, base), (1.0, tap2), (1.2, base)]))


SHOTS = [('idle-loop', 0.6), ('walk-loop', 0.0), ('walk-loop', 0.15), ('walk-loop', 0.3), ('walk-loop', 0.45), ('attack', 0.3),
         ('attack', 0.5), ('blast', 0.9), ('hurt', 0.07), ('die', 1.4), ('dormant-loop', 0.0), ('startle', 0.7)]


def preview(a, where='/tmp/sb'):
    from PIL import Image, ImageDraw
    os.makedirs(where, exist_ok=True)
    tiles = []
    for nm, t in SHOTS:
        p = os.path.join(where, 'p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)))
        a.preview(p, nm, t, (1.5, -1.8, 1.0), (0, 0, 0.4), (400, 380))
        tiles.append((p, '%s %.2f' % (nm, t)))
    cols = 6
    sheet = Image.new('RGB', (400 * cols, 380 * ((len(tiles) + cols - 1) // cols)), (40, 40, 40))
    for i, (p, label) in enumerate(tiles):
        im = Image.open(p).convert('RGB')
        ImageDraw.Draw(im).text((8, 8), label, fill=(0, 0, 0))
        sheet.paste(im, ((i % cols) * 400, (i // cols) * 380))
    sheet.save(os.path.join(where, 'sheet.png'))
