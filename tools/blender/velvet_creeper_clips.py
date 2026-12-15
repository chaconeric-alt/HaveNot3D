"""velvet_creeper_clips.py - the Velvet Creeper's clips, written as poses (adopt_velvet_creeper.py rigs it and calls
write). Model axes: it faces -Y, +X is its left, Z up; a key's rotation is about those axes (mz.Rig.clip).
    idle-loop    it breathes: a slow wave of fat and thin up the body, the jaw working, the strands swaying
    walk-loop    it drags itself: each arm in turn reaches out ahead, stretching, plants its claws and pulls, the
                 body surging after it; the strands from its chin paw at the floor between; the limb behind drags
    attack       the whip: it rears back with both arms up and lashes them down, the arms leading and the claws
                 lagging like a whip; the blow lands at 0.4 s
    bite         it gathers, jaw wide, and lunges head first, the jaw snapping shut at 0.32 s, and worries
    hurt         a flinch: it squashes and recoils
    die          it recoils, slumps and spreads into a puddle; it ends as one
    puddle-loop  at rest on the floor: the puddle, breathing (its dormant clip)
    startle      out of the puddle: it heaves itself up, overshoots tall with its arms raised and the jaw open, settles
    hang-loop    at rest on the ceiling (the model is upside down there, its feet on the ceiling): a bag of goo on
                 strings, its body drawn out into a rope, the arms and the limb behind thinned into strings to the
                 ceiling, the head hanging at the bottom looking down, the strands dangling; it sways
    fall         let go: it balls up as it drops
    land         it splats flat, and forms up as from the puddle
Every clip keys every bone's turn, place and scale, so nothing one clip does (the puddle's flattening) is left behind
in the next. Scale is the bone's own (across, across, along) and passes to the bones below it: flattening the root
flattens the whole creature."""
import math, os
from mathutils import Quaternion, Vector

Z3 = (0.0, 0.0, 0.0)
ONE = (1.0, 1.0, 1.0)
SPINE = ['body', 'chest', 'head']
LIMBS = ['arm_r', 'arm_l', 'tail']
ARMS = ['arm_r', 'arm_l']
STRANDS = ['drool_r', 'drool_l']
OUT = {}                     # a limb's way out from the body, across the floor (unit x, y)
FWD = {}                     # +1 or -1: the way round (about Z) that swings that limb forward
NAMES = []


def sn(p, off=0.0):
    return math.sin((p + off) * 2 * math.pi)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def R(rot=Z3, tr=Z3, sc=ONE):
    return (tuple(rot), tuple(tr), tuple(sc))


def out(limb, up, rnd=0.0):
    """A limb pointing out along OUT[limb]: its tip lifted by up degrees, swung round the body by rnd."""
    d = OUT[limb]
    q = Quaternion((0, 0, 1), math.radians(rnd)) @ Quaternion(Vector((d[1], -d[0], 0)), math.radians(up))
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


def even(s):
    return (s, s, 1.0)


def mix(P, Q, t):
    """Between two poses: t 0 is P, 1 is Q."""
    t = max(0.0, min(1.0, t))
    out_ = {}
    for b in set(P) | set(Q):
        p, q = P.get(b, R()), Q.get(b, R())
        out_[b] = tuple(tuple(p[k][i] + (q[k][i] - p[k][i]) * t for i in range(3)) for k in range(3))
    return out_


def track(samples):
    """[(time, pose)] -> keys for every bone (a bone a pose leaves out is at rest)."""
    keys = {b: [] for b in NAMES}
    for t, P in samples:
        for b in NAMES:
            r, tr, sc = P.get(b, R())
            keys[b].append((t, r, tr, sc))
    return keys


def loop(L, n, fn):
    return track([(L * i / n, fn(i / n)) for i in range(n + 1)])


# ------------------------------------------------------------------ poses
def idle(p, amp=1.0):
    P = {}
    for i, b in enumerate(SPINE):
        ph = p - i * 0.12
        fat = 1.0 + 0.04 * amp * sn(ph)
        P[b] = R((2.5 * amp * sn(ph, 0.1) - (2.0 if b == 'head' else 0.0), 2.0 * amp * sn(ph, 0.35), 1.5 * amp * sn(p, i * 0.2)),
                 Z3, (fat, fat, 1.0 - 0.03 * amp * sn(ph)))
    P['jaw'] = R((7 + 6 * sn(p, 0.15), 0, 0))
    for k, s in enumerate(STRANDS):
        P[s + '_1'] = R((4 * sn(p, -0.2 + 0.3 * k), 3 * sn(p, 0.1 + 0.4 * k), 0))
        P[s + '_2'] = R((6 * sn(p, -0.4 + 0.3 * k), 0, 0), Z3, (1, 1, 1.0 + 0.04 * sn(p, k * 0.5)))
    for k, l in enumerate(LIMBS):
        P[l + '_1'] = R(out(l, 3 * amp * sn(p, k * 0.33), 2 * sn(p, k * 0.21)))
        P[l + '_2'] = R(out(l, 3 * sn(p, k * 0.33 - 0.15)), Z3, (1, 1, 1.0 + 0.03 * sn(p, k * 0.3)))
        P[l + '_4'] = R(out(l, 8 * sn(2 * p, k * 0.27)))
    return P


def _stroke(q, F, B, lift, reach=0.38):
    """One limb's stroke: reaching (lifted, swung forward) then planted and pulling back. -> round, up, stretch 0..1."""
    if q < reach:
        t = q / reach
        return -B + (F + B) * ease(t), lift * math.sin(math.pi * t), ease(t)
    t = (q - reach) / (1.0 - reach)
    return F - (F + B) * t, -4.0 * math.sin(math.pi * t), 1.0 - t


def walk(p):
    P = {}
    for i, b in enumerate(SPINE):
        ph = 2 * p - i * 0.12
        lean = (4.0 + 5.0 * sn(ph, 0.1)) * (0.6 if b == 'head' else 1.0)
        if b == 'head':
            lean = -6.0 - 4.0 * sn(ph, 0.1)                # it keeps its eyes ahead
        fat = 1.0 + 0.07 * sn(ph)
        P[b] = R((lean, 6.0 * sn(p, 0.25 - i * 0.1), 4.0 * sn(p, 0.1 + i * 0.12)),
                 (0, -0.022 * sn(ph, 0.2), 0.008 * sn(ph)) if b == 'body' else Z3,
                 (fat, fat, 1.0 - 0.06 * sn(ph)))
    P['jaw'] = R((12 + 6 * sn(2 * p, 0.3), 0, 0))
    for k, l in enumerate(ARMS):
        rnd, up, st = _stroke((p + 0.5 * k) % 1.0, 30.0, 22.0, 42.0)
        P[l + '_1'] = R(out(l, up, FWD[l] * rnd))
        P[l + '_2'] = R(out(l, up * 0.45), Z3, (0.92, 0.92, 0.88 + 0.32 * st))
        P[l + '_3'] = R(out(l, up * 0.3), Z3, (0.95, 0.95, 0.92 + 0.18 * st))
        P[l + '_4'] = R(out(l, 0.6 * up - 8.0 * (1.0 - st)))
    for k, s in enumerate(STRANDS):
        rnd, up, st = _stroke((p + 0.25 + 0.5 * k) % 1.0, 18.0, 12.0, 0.0, 0.45)
        P[s + '_1'] = R((-rnd, 4 * sn(p, k * 0.5), 0))
        P[s + '_2'] = R((-0.6 * rnd, 0, 0), Z3, (1, 1, 0.95 + 0.12 * st))
    P['tail_1'] = R(out('tail', 4.0 * max(0.0, sn(2 * p, 0.1)), 14.0 * sn(p, 0.3)))
    P['tail_2'] = R(out('tail', 3.0, 8.0 * sn(p, 0.15)), Z3, (1, 1, 1.0 + 0.08 * sn(2 * p, 0.3)))
    P['tail_3'] = R(out('tail', 0.0, 6.0 * sn(p, 0.0)))
    return P


def rear():
    """The whip's wind-up: reared back, both arms up and curled, the jaw open."""
    P = {'body': R((-10, 0, 0), Z3, (0.95, 0.95, 1.08)), 'chest': R((-14, 0, 0)), 'head': R((-10, 0, 0)), 'jaw': R((26, 0, 0)),
         'tail_1': R(out('tail', -6)), 'tail_2': R(out('tail', -4))}
    for l in ARMS:
        P[l + '_1'] = R(out(l, 30, -12 * FWD[l]))
        P[l + '_2'] = R(out(l, 14), Z3, (0.95, 0.95, 0.95))
        P[l + '_3'] = R(out(l, 10))
        P[l + '_4'] = R(out(l, 12))
    for s in STRANDS:
        P[s + '_1'] = R((-24, 0, 0))
        P[s + '_2'] = R((-12, 0, 0))
    return P


SWING = {'arm_r': 40.0, 'arm_l': 80.0}        # how far round each arm comes to strike straight ahead


def lash(lag):
    """The whip coming down: the shoulders lead, both arms flung out ahead and stretched; lag 1 has the forearms and
    claws still curled up behind them."""
    P = {'body': R((14, 0, 0), (0, -0.04, 0), (1.04, 1.04, 0.96)), 'chest': R((16, 0, 0)), 'head': R((4, 0, 0)), 'jaw': R((30, 0, 0)),
         'tail_1': R(out('tail', -8)), 'tail_2': R(out('tail', -6), Z3, (1, 1, 1.1))}
    for l in ARMS:
        P[l + '_1'] = R(out(l, 24, SWING[l] * FWD[l]))
        P[l + '_2'] = R(out(l, 0 + 26 * lag), Z3, (0.9, 0.9, 1.4 - 0.3 * lag))
        P[l + '_3'] = R(out(l, -12 + 42 * lag), Z3, (0.92, 0.92, 1.3 - 0.2 * lag))
        P[l + '_4'] = R(out(l, -20 + 40 * lag))
    for s in STRANDS:
        P[s + '_1'] = R((-10 + 20 * lag, 0, 0))
        P[s + '_2'] = R((6, 0, 0))
    return P


def puddle(p=0.0):
    """Spread flat on the floor: the root squashed (which squashes all of it), lumps where the body and head were."""
    wide = 1.38 + 0.02 * sn(p)
    P = {'root': R(Z3, Z3, (wide, wide, 0.14 + 0.02 * sn(p, 0.3))),
         'body': R((8 + 2 * sn(p, 0.1), 4 * sn(p, 0.4), 0)), 'chest': R((10, 6 + 2 * sn(p, 0.2), 0)),
         'head': R((34 + 3 * sn(p, 0.5), 0, 8)), 'jaw': R((30 + 4 * sn(p, 0.25), 0, 0))}
    for k, l in enumerate(LIMBS):
        P[l + '_1'] = R(out(l, -8, 4 * sn(p, k * 0.3)))
        P[l + '_2'] = R(out(l, -6), Z3, (1.05, 1.05, 1.05))
        P[l + '_4'] = R(out(l, 6 * sn(p, 0.2 + k * 0.37)))
    for s in STRANDS:
        P[s + '_1'] = R((26, 0, 0))
        P[s + '_2'] = R((10, 0, 0))
    return P


def risen():
    """Out of the puddle, overshooting: drawn up tall, arms raised, the jaw open in a hiss."""
    P = {'root': R(Z3, Z3, (0.86, 0.86, 1.16)), 'body': R((-6, 0, 0)), 'chest': R((-8, 0, 0)), 'head': R((-14, 0, 0)), 'jaw': R((40, 0, 0))}
    for l in ARMS:
        P[l + '_1'] = R(out(l, 12))
        P[l + '_2'] = R(out(l, 8), Z3, (0.92, 0.92, 1.12))
        P[l + '_4'] = R(out(l, 18))
    for s in STRANDS:
        P[s + '_1'] = R((-14, 0, 0))
    return P


def form_up(t0, L=1.2):
    """From the puddle to standing, starting t0 into a clip: [(time, pose)]."""
    half = mix(puddle(), risen(), 0.35)
    half['root'] = R(Z3, Z3, (1.24, 1.24, 0.42))
    settle = mix(risen(), idle(0.0), 0.75)
    settle['root'] = R(Z3, Z3, (1.06, 1.06, 0.93))
    k = L / 1.2
    return [(t0, puddle()), (t0 + 0.3 * k, half), (t0 + 0.62 * k, risen()), (t0 + 0.86 * k, settle), (t0 + 1.2 * k, idle(0.0))]


def hang(p):
    """On the ceiling, upside down: a bag on strings. The cloak's foot drawn in to one place on the ceiling (the root
    thinned), the body drawn out into a rope below it (the body's scale undoes the root's thinning and stretches; the
    chest's undoes the body's, so the bag at the bottom keeps its girth), the limbs turned in and thinned into strings
    that reach back up to the ceiling, the cloak between them gathered into the bag's neck."""
    b = 1.0 + 0.04 * sn(2 * p)
    P = {'root': R((3 * sn(p), 3 * sn(p, 0.25), 0), Z3, (0.45, 0.45, 1.0)),
         'body': R((2 * sn(p, -0.1), 2 * sn(p, 0.15), 0), Z3, (1.3, 1.3, 1.05)),
         'chest': R((3 * sn(p, -0.2), 3 * sn(p, 0.05), 0), Z3, (2.2 * b, 2.2 * b, 0.75 / b)),
         'head': R((-70 + 4 * sn(p, -0.3), 0, 3 * sn(p, -0.25))), 'jaw': R((22 + 5 * sn(p, -0.3), 0, 0))}
    for k, s in enumerate(STRANDS):
        P[s + '_1'] = R((-110 + 6 * sn(p, -0.35 - 0.2 * k), 5 * sn(p, -0.4 - 0.2 * k), 0))
        P[s + '_2'] = R((8 * sn(p, -0.45 - 0.2 * k), 0, 0), Z3, (0.8, 0.8, 0.8))
    for k, l in enumerate(LIMBS):
        P[l + '_1'] = R(out(l, -26, 3 * sn(p, k * 0.3)), Z3, (0.55, 0.55, 0.9))
        P[l + '_2'] = R(out(l, 22 + 2 * sn(p, k * 0.3 - 0.2)), Z3, (0.85, 0.85, 1.0))
        P[l + '_3'] = R(out(l, -30))
        P[l + '_4'] = R(out(l, -10))
    return P


def ball():
    """Falling: balled up, every limb curled in."""
    P = {'root': R(Z3, Z3, (0.75, 0.75, 0.75)), 'body': R((10, 0, 0)), 'chest': R((8, 0, 0)), 'head': R((22, 0, 0)), 'jaw': R((30, 0, 0))}
    for l in LIMBS:
        P[l + '_1'] = R(out(l, 30))
        P[l + '_2'] = R(out(l, 30))
        P[l + '_3'] = R(out(l, 28))
        P[l + '_4'] = R(out(l, 24))
    for s in STRANDS:
        P[s + '_1'] = R((-40, 0, 0))
        P[s + '_2'] = R((-30, 0, 0))
    return P


def write(a, limbs):
    """Every clip, onto the adopted model a."""
    NAMES[:] = [b.name for b in a.ob.data.bones]
    for nm, pts in limbs.items():
        dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
        n = math.hypot(dx, dy)
        OUT[nm] = (dx / n, dy / n)
        FWD[nm] = 1.0 if (270.0 - math.degrees(math.atan2(dy, dx)) + 180.0) % 360.0 - 180.0 > 0 else -1.0
    a.clip('idle-loop', 3.2, loop(3.2, 16, idle))
    a.clip('walk-loop', 1.05, loop(1.05, 24, walk))
    base = idle(0.0)
    a.clip('attack', 0.9, track([(0, base), (0.28, rear()), (0.36, lash(1.0)), (0.44, lash(0.0)), (0.6, mix(lash(0.0), base, 0.55)),
                                  (0.9, base)]))
    gather = mix(base, rear(), 0.3)
    gather.update({'body': R((-6, 0, 0), Z3, (1.08, 1.08, 0.9)), 'chest': R((-10, 0, 0)), 'head': R((-18, 0, 0)), 'jaw': R((42, 0, 0))})
    lunge = dict(base)
    lunge.update({'body': R((18, 0, 0), (0, -0.03, 0), (0.95, 0.95, 1.1)), 'chest': R((20, 0, 0), (0, -0.03, 0)),
                  'head': R((14, 0, 0), (0, -0.05, 0.02)), 'jaw': R((-4, 0, 0)), 'drool_r_1': R((22, 0, 0)), 'drool_l_1': R((22, 0, 0))})
    worry = dict(lunge)
    worry['head'] = R((12, 8, 6), (0, -0.04, 0.02))
    worry['jaw'] = R((6, 0, 0))
    a.clip('bite', 0.8, track([(0, base), (0.18, gather), (0.32, lunge), (0.42, worry), (0.52, lunge), (0.8, base)]))
    flinch = dict(base)
    flinch.update({'body': R((-8, 0, 0), Z3, (1.15, 1.15, 0.82)), 'chest': R((-10, 0, 0)), 'head': R((-12, 0, 0)), 'jaw': R((25, 0, 0))})
    for l in ARMS:
        flinch[l + '_1'] = R(out(l, 15))
    a.clip('hurt', 0.35, track([(0, base), (0.08, flinch), (0.35, base)]))
    slump = mix(base, puddle(), 0.5)
    slump['root'] = R(Z3, Z3, (1.1, 1.1, 0.62))
    spread = dict(puddle())
    spread['root'] = R(Z3, Z3, (1.44, 1.44, 0.12))
    a.clip('die', 1.5, track([(0, base), (0.12, flinch), (0.45, slump), (0.9, mix(slump, puddle(), 0.7)), (1.2, spread), (1.5, puddle())]))
    a.clip('puddle-loop', 2.4, loop(2.4, 12, puddle))
    a.clip('startle', 1.2, track(form_up(0.0)))
    a.clip('hang-loop', 3.0, loop(3.0, 12, hang))
    a.clip('fall', 0.4, track([(0, hang(0.0)), (0.25, ball()), (0.4, ball())]))
    splat = dict(puddle())
    splat['root'] = R(Z3, Z3, (1.5, 1.5, 0.11))
    a.clip('land', 1.3, track([(0, ball()), (0.08, splat)] + form_up(0.3, 1.0)))


SHOTS = [('idle-loop', 0.8), ('walk-loop', 0.0), ('walk-loop', 0.26), ('walk-loop', 0.52), ('walk-loop', 0.78),
         ('attack', 0.28), ('attack', 0.36), ('attack', 0.44), ('bite', 0.18), ('bite', 0.32), ('hurt', 0.08),
         ('die', 0.45), ('die', 1.5), ('startle', 0.3), ('startle', 0.62), ('hang-loop', 0.0), ('fall', 0.4), ('land', 0.08)]


def preview(a, where='/tmp/vc'):
    """A picture of each pose in SHOTS, and all of them on one sheet."""
    from PIL import Image, ImageDraw
    os.makedirs(where, exist_ok=True)
    tiles = []
    for nm, t in SHOTS:
        p = os.path.join(where, 'p_%s_%03d.png' % (nm.replace('-loop', ''), int(t * 100)))
        a.preview(p, nm, t, (1.4, -1.6, 0.9), (0, 0, 0.3), (420, 380))
        tiles.append((p, '%s %.2f' % (nm, t)))
    cols = 6
    sheet = Image.new('RGB', (420 * cols, 380 * ((len(tiles) + cols - 1) // cols)), (40, 40, 40))
    for i, (p, label) in enumerate(tiles):
        im = Image.open(p).convert('RGB')
        ImageDraw.Draw(im).text((8, 8), label, fill=(0, 0, 0))
        sheet.paste(im, ((i % cols) * 420, (i // cols) * 380))
    sheet.save(os.path.join(where, 'sheet.png'))
