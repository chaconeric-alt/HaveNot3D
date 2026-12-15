"""fizz_mite_clips.py - the Fizz Mite's clips, written as poses (adopt_fizz_mite.py rigs it and calls write). Model axes:
it faces -Y, +X is its left, Z up; a key's rotation is about those axes (mz.Rig.clip).
    idle-loop    the sac breathes in and out, fizzing; the palps work; a leg shifts now and then
    walk-loop    a scuttle: two tripods of legs in turn (its left front and back with its right middle, then the
                 others), each leg lifted and swung ahead while the other three push back; the body bobs and the
                 sac wobbles behind, a beat late
    attack       it rears up on its back legs, front legs and palps spread, and drops on its prey with the palps
                 snapping shut; the bite lands at 0.18 s
    hurt         a flinch: the sac squashes, the legs jerk up
    die          it drops, its legs curl in under it, the sac sags
Every clip keys every bone's turn, place and scale, so nothing one clip does is left behind in the next."""
import math, os
from mathutils import Quaternion, Vector

Z3 = (0.0, 0.0, 0.0)
ONE = (1.0, 1.0, 1.0)
LEGS = ['l1', 'l2', 'l3', 'r1', 'r2', 'r3']
TRIPOD = {'l1': 0.0, 'r2': 0.0, 'l3': 0.0, 'r1': 0.5, 'l2': 0.5, 'r3': 0.5}   # the two tripods, half a stride apart
OUT = {}                     # a leg's way out from the body, across the floor (unit x, y)
FWD = {}                     # +1 or -1: the way round (about Z) that swings that leg forward
NAMES = []


def sn(p, off=0.0):
    return math.sin((p + off) * 2 * math.pi)


def R(rot=Z3, tr=Z3, sc=ONE):
    return (tuple(rot), tuple(tr), tuple(sc))


def out(leg, up, rnd=0.0):
    """A leg pointing out along OUT[leg]: lifted by up degrees (its tip up and out), swung round the body by rnd."""
    d = OUT[leg]
    q = Quaternion((0, 0, 1), math.radians(rnd)) @ Quaternion(Vector((d[1], -d[0], 0)), math.radians(up))
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


def bone(leg, i):
    return 'leg_%s_%d' % (leg, i)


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
    fizz = 1.0 + 0.05 * sn(p) + 0.015 * sn(3 * p, 0.2)
    P = {'thorax': R((1.5 * sn(p, 0.3), 0, 1.5 * sn(p, 0.1))), 'head': R((3 * sn(p, 0.6), 0, 4 * sn(p, 0.15))),
         'sac': R((2 * sn(p, 0.2), 0, 0), Z3, (fizz, fizz, 1.0 + 0.04 * sn(p, 0.05))),
         'palp_l': R((10 * sn(2 * p), 0, -8 * sn(2 * p, 0.25))), 'palp_r': R((10 * sn(2 * p, 0.5), 0, 8 * sn(2 * p, 0.75)))}
    for k, leg in enumerate(LEGS):
        P[bone(leg, 1)] = R(out(leg, 3 * sn(p, k * 0.17)))
        P[bone(leg, 4)] = R(out(leg, 5 * sn(p, k * 0.23 + 0.1)))
    return P


def walk(p):
    bob = 0.012 * abs(sn(2 * p))
    P = {'root': R(Z3, (0, 0, bob)), 'thorax': R((2 * sn(2 * p), 0, 3 * sn(p))),
         'head': R((-2 * sn(2 * p), 0, -3 * sn(p, 0.1))),
         'sac': R((6 * sn(2 * p, -0.2), 0, -4 * sn(p, -0.15)), Z3, (1.0 + 0.04 * sn(2 * p, -0.3), 1.0 + 0.04 * sn(2 * p, -0.3), 1.0 - 0.05 * sn(2 * p, -0.3))),
         'palp_l': R((12 * sn(2 * p), 0, 0)), 'palp_r': R((12 * sn(2 * p, 0.5), 0, 0))}
    for leg in LEGS:
        q = (p + TRIPOD[leg]) % 1.0
        if q < 0.5:                                      # in the air: lifted, swung ahead
            t = q / 0.5
            rnd = -14 + 28 * (0.5 - 0.5 * math.cos(math.pi * t))
            up = 20 * math.sin(math.pi * t)
        else:                                            # on the floor: pushing back
            t = (q - 0.5) / 0.5
            rnd = 14 - 28 * t
            up = 0.0
        P[bone(leg, 1)] = R(out(leg, up, FWD[leg] * rnd))
        P[bone(leg, 2)] = R(out(leg, 0.5 * up))
        P[bone(leg, 3)] = R(out(leg, -0.4 * up))
    return P


def rear():
    """Reared up: the front up, the front legs and palps spread to grab."""
    P = {'root': R(Z3, (0, 0.02, 0.03)), 'thorax': R((-22, 0, 0)), 'head': R((-8, 0, 0)),
         'sac': R((10, 0, 0), Z3, (1.06, 1.06, 0.94)),
         'palp_l': R((-30, 0, -28)), 'palp_r': R((-30, 0, 28))}
    for leg in ('l1', 'r1'):
        P[bone(leg, 1)] = R(out(leg, 48, 10 * FWD[leg]))
        P[bone(leg, 2)] = R(out(leg, 20))
    for leg in ('l2', 'r2'):
        P[bone(leg, 1)] = R(out(leg, 14))
    for leg in ('l3', 'r3'):
        P[bone(leg, 1)] = R(out(leg, -8))
    return P


def bite():
    """Down on its prey: lunged forward, the front legs driven down, the palps snapped shut."""
    P = {'root': R(Z3, (0, -0.07, -0.01)), 'thorax': R((16, 0, 0)), 'head': R((10, 0, 0)),
         'sac': R((-8, 0, 0), Z3, (0.95, 0.95, 1.08)),
         'palp_l': R((20, 0, 10)), 'palp_r': R((20, 0, -10))}
    for leg in ('l1', 'r1'):
        P[bone(leg, 1)] = R(out(leg, -14, 18 * FWD[leg]))
        P[bone(leg, 2)] = R(out(leg, -10))
    for leg in ('l3', 'r3'):
        P[bone(leg, 1)] = R(out(leg, 8, -6 * FWD[leg]))
    return P


def curled():
    """Dead: the body down on the floor, every leg curled in under it, the sac sagging."""
    P = {'root': R(Z3, (0, 0, -0.1)), 'thorax': R((6, 0, 4)), 'head': R((18, 0, 6)),
         'sac': R((-10, 4, 0), (0, 0, -0.04), (1.12, 1.12, 0.68)),
         'palp_l': R((40, 0, 10)), 'palp_r': R((40, 0, -10))}
    for k, leg in enumerate(LEGS):
        P[bone(leg, 1)] = R(out(leg, 30 + 4 * k % 3))
        P[bone(leg, 2)] = R(out(leg, -55))
        P[bone(leg, 3)] = R(out(leg, -60))
        P[bone(leg, 4)] = R(out(leg, -45))
    return P


def write(a, legs):
    NAMES[:] = [b.name for b in a.ob.data.bones]
    for nm, pts in legs.items():
        dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
        n = math.hypot(dx, dy)
        OUT[nm] = (dx / n, dy / n)
        FWD[nm] = 1.0 if (270.0 - math.degrees(math.atan2(dy, dx)) + 180.0) % 360.0 - 180.0 > 0 else -1.0
    a.clip('idle-loop', 1.6, loop(1.6, 16, idle))
    a.clip('walk-loop', 0.4, loop(0.4, 12, walk))
    base = idle(0.0)
    a.clip('attack', 0.45, track([(0, base), (0.1, rear()), (0.18, bite()), (0.26, mix(bite(), base, 0.3)), (0.45, base)]))
    flinch = dict(base)
    flinch.update({'thorax': R((-8, 0, 6)), 'sac': R(Z3, Z3, (1.15, 1.15, 0.85))})
    for leg in LEGS:
        flinch[bone(leg, 1)] = R(out(leg, 12))
    a.clip('hurt', 0.25, track([(0, base), (0.08, flinch), (0.25, base)]))
    a.clip('die', 0.8, track([(0, base), (0.1, flinch), (0.45, mix(flinch, curled(), 0.7)), (0.65, curled()), (0.8, curled())]))


SHOTS = [('idle-loop', 0.4), ('walk-loop', 0.0), ('walk-loop', 0.1), ('walk-loop', 0.2), ('walk-loop', 0.3),
         ('attack', 0.1), ('attack', 0.18), ('hurt', 0.08), ('die', 0.8)]


def preview(a, where='/tmp/fm'):
    from PIL import Image, ImageDraw
    os.makedirs(where, exist_ok=True)
    tiles = []
    for nm, t in SHOTS:
        p = os.path.join(where, 'p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)))
        a.preview(p, nm, t, (1.3, -1.5, 0.8), (0, -0.05, 0.3), (420, 380))
        tiles.append((p, '%s %.2f' % (nm, t)))
    cols = 5
    sheet = Image.new('RGB', (420 * cols, 380 * ((len(tiles) + cols - 1) // cols)), (40, 40, 40))
    for i, (p, label) in enumerate(tiles):
        im = Image.open(p).convert('RGB')
        ImageDraw.Draw(im).text((8, 8), label, fill=(0, 0, 0))
        sheet.paste(im, ((i % cols) * 420, (i // cols) * 380))
    sheet.save(os.path.join(where, 'sheet.png'))
