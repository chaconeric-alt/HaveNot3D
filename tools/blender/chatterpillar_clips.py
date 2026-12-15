"""chatterpillar_clips.py - the Chatterpillar Gamma's clips (adopt_chatterpillar.py rigs it and calls write). In the
model's axes it faces -Y, +X its left, Z up; its root sits at the foot of the reared S, on the origin.

Its body is posed by where each bone should point, not by turning joints one by one: for each clip and moment a
shape of the whole body is worked out (where along it each bone lies, which way it runs and which way its back faces),
and each bone's turn on its parent is read from that. So the folded half of the body (a hairpin in the model) is laid
out straight behind in every clip, and the reared neck can be laid flat along the floor ahead.

idle: reared as the model is, the neck swaying, the blades and antennae twitching, the tail lying straight back in a
  lazy curve, the legs shifting.
walk: slithering (Eric, 12 Dec: "slithering like a snake, with its segmented body wiggling as it scrambles"): the
  neck laid flat ahead, the head a little raised, a sideways wave running from the head to the tail tip, wider
  toward the tail; the legs rippling in a wave down each side, the two sides opposed; the blades folded back.
run: the same, quicker, the wave wider, the head lower.
attack: from reared, the neck draws back and the blades go up and back (to 0.3 s, the def's windup), then both blades
  slash down and forward with a lunge of the neck (0.3 to 0.45 s), and it settles reared again (0.85 s).
attack2: one blade then the other, a quick pair of cuts (0.25 s, 0.45 s).
pounce: the neck stretched flat forward, the blades reaching out ahead.
startle: rearing taller, blades spread, antennae up; and back.
hurt: the neck jerks back.   die: thrashing, then down on its side, the legs curling in, the tail coiled on the floor
  (each bone rolled about its own length, so the coil lies flat: rolled about the model's axis, it stood up on end)."""
import math
from mathutils import Matrix, Vector, Euler

FWD = ['neck1', 'neck2', 'neck3', 'neck4', 'neck5', 'head']          # from the root forward to the mouth
BWD = ['body1', 'body2', 'body3', 'body4', 'body5', 'loop1', 'loop2', 'tail1', 'tail2', 'tail3', 'tail4', 'tail5']
ARMS = ['arm_r', 'fore_r', 'blade_r', 'arm_l', 'fore_l', 'blade_l']
ANTS = ['ant_r', 'ant_l']
Z3 = (0.0, 0.0, 0.0)

REST = {}        # bone -> (head, tail, direction, back): filled from the armature by write()
MID = {}         # bone -> how far along the body from the mouth its middle lies (from the rig's lengths)
LEGS = []        # [{'name', 'side', 's', 'parent'}]
SHOTS = []


def sn(p):
    return math.sin(p * 2 * math.pi)


def cs(p):
    return math.cos(p * 2 * math.pi)


# ---------------------------------------------------------------- frames
def frame(d, up):
    """A turn's frame: columns (side, along, up), up made square to along."""
    d = d.normalized()
    up = (up - d * up.dot(d)).normalized()
    return Matrix((d.cross(up), d, up)).transposed()


def rest_frame(n):
    return frame(REST[n][2], REST[n][3])


def turn_of(n, d, up):
    """The turn that carries bone n from how it lies at rest to running along d with its back to up."""
    return frame(d, up) @ rest_frame(n).transposed()


def keys_from(turns):
    """Each bone's turn on its parent (degrees about the model's axes, as adopt.clip takes them) from the whole
    turns of the chain (bone -> Matrix; the root's is none)."""
    out = {}
    for chain in (FWD, BWD):
        prev = Matrix.Identity(3)
        for n in chain:
            t = turns[n]
            r = prev.transposed() @ t
            out[n] = tuple(math.degrees(a) for a in r.to_euler('XYZ'))
            prev = t
    return out


def body(flat, amp=0.0, lam=0.9, phase=0.0, head_up=0.0, curl=0.0, side_roll=0.0, sway=0.0, rise=0.0):
    """The whole body's shape, as each chain bone's turn. flat: 0 reared as the model is, 1 the neck laid along the
    floor ahead (between, the neck partly lowered). amp: the sideways wave's size at the tail (less toward the head),
    lam its length, phase where in its cycle it is. head_up: degrees the head is raised (flat). curl: degrees a coil
    adds along the tail. side_roll: degrees the body rolls onto its side (dying). sway: degrees the reared neck swings
    sideways. rise: degrees the reared neck straightens up (startle)."""
    turns = {}
    up = Vector((0, 0, 1))
    roll = Matrix.Rotation(math.radians(side_roll), 3, 'Y')

    def rolled(d):
        # (rolled onto its side about its own length, each bone, so a body coiled on the floor stays on the floor: rolled
        # about the model's Y, as it was, the coil stood up on end; Eric's playtesters, 14 Dec, saw it dead in the air)
        return Matrix.Rotation(math.radians(side_roll), 3, d) @ up if side_roll else up

    for n in BWD:                                        # back from the root: straight along +Y, the wave on it
        s = MID[n]
        a = amp * min(1.0, 0.25 + 0.75 * (s - MID['body1']) / max(0.01, MID['tail5'] - MID['body1']))
        k = 2 * math.pi / lam
        slope = a * k * math.cos(k * s - 2 * math.pi * phase)
        ang = math.atan(slope) + math.radians(curl) * (s - MID['body1']) / 0.3
        d = Vector((math.sin(ang), math.cos(ang), 0.0))
        turns[n] = turn_of(n, d, rolled(d))
    for i, n in enumerate(FWD):                          # forward from the root: the neck
        s = MID[n]
        k = 2 * math.pi / lam
        a = amp * 0.25
        ang = math.atan(a * k * math.cos(k * s - 2 * math.pi * phase))
        flat_d = Vector((math.sin(-ang), -math.cos(ang), 0.0))
        lay = turn_of(n, flat_d, rolled(flat_d))                                 # laid flat ahead
        if n == 'head' or n == 'neck5':
            lay = Matrix.Rotation(math.radians(-head_up * (1.0 if n == 'head' else 0.5)), 3, 'X') @ lay
        reared = Matrix.Rotation(math.radians(sway * (i + 1) / 6), 3, 'Z') @ \
            Matrix.Rotation(math.radians(-rise * (i + 1) / 6), 3, 'X')
        turns[n] = roll @ reared if flat <= 0 else _slerp(roll @ reared, lay, flat)
    return turns


def _slerp(a, b, t):
    return a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()


# ---------------------------------------------------------------- legs, arms, antennae
def leg_keys(t, L, cycles, swing, lift, wave=0.55, still=False):
    """Every leg at time t: swung fore and aft and lifted on the way forward, a wave down each side (wave: cycles
    of phase from the front legs to the back), the sides opposed."""
    out = {}
    for lg in LEGS:
        side = 1 if lg['side'] == 'l' else -1
        p = cycles * t / L - wave * (lg['s'] - 0.5) + (0.5 if side < 0 else 0.0)
        fb = 0.0 if still else swing * sn(p)
        up = 0.0 if still else lift * max(0.0, -cs(p))
        out[lg['name']] = (0.0, -side * up, side * fb)
    return out


def arm_pose(name, t=0.0):
    """The arms: (arm, fore, blade) each (rx, ry, rz), for the right arm; the left mirrors it (ry, rz negated)."""
    return {'rest': (Z3, Z3, Z3),
            'fold': ((-25, 0, -55), (-70, 0, 0), (-40, 0, 0)),          # tucked back along the flanks
            'up': ((0, 0, 0), (-45, 0, 0), (-35, 0, 0)),                # raised and drawn back
            'cut': ((20, 0, 15), (75, 0, 0), (45, 0, 0)),               # slashed down and forward
            'spread': ((0, -30, 0), (-20, 0, 0), (-30, 0, 0)),          # flung wide
            'reach': ((55, 0, 10), (40, 0, 0), (20, 0, 0)),             # stretched out ahead
            'limp': ((-10, 25, -20), (40, 0, 0), (60, 0, 0))}[name]


def arms_keys(right, left=None):
    left = left if left is not None else right
    out = {}
    for side, pose in (('r', right), ('l', left)):
        s = 1 if side == 'r' else -1
        for nm, r in zip(('arm_', 'fore_', 'blade_'), pose):
            out[nm + side] = (r[0], r[1] * s, r[2] * s)
    return out


def ant_keys(t, flick=1.0, up=0.0):
    return {'ant_r': (-up + 8 * flick * sn(t * 1.3), 0, 6 * flick * sn(t * 0.9 + 0.2)),
            'ant_l': (-up + 8 * flick * sn(t * 1.1 + 0.4), 0, -6 * flick * sn(t * 0.8))}


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def blend_arms(p, q, t):
    return tuple(mix(x, y, t) for x, y in zip(arm_pose(p), arm_pose(q)))


# ---------------------------------------------------------------- putting a clip together
def clip(L, n, pose):
    """keys for adopt.clip: pose(t) -> {bone: (rx, ry, rz)} for every bone, sampled n+1 times over L seconds."""
    keys = {}
    for i in range(n + 1):
        t = L * i / n
        for b, r in pose(t).items():
            keys.setdefault(b, []).append((t, r))
    return keys


def full(turns, legs, arms, ants):
    k = keys_from(turns)
    k['root'] = Z3
    k.update(legs)
    k.update(arms)
    k.update(ants)
    return k


def idle():
    L = 3.0
    def pose(t):
        turns = body(0.0, amp=0.03, lam=1.4, phase=t / L, sway=5 * sn(t / L), rise=3 * sn(2 * t / L))
        twitch = 0.5 + 0.5 * sn(2 * t / L)
        arms = arms_keys(blend_arms('rest', 'up', 0.15 * twitch), blend_arms('rest', 'up', 0.15 * (1 - twitch)))
        return full(turns, leg_keys(t, L, 2, 6, 4), arms, ant_keys(t))
    return L, clip(L, 30, pose)


def walk(L=0.9, amp=0.075, lam=0.95, cycles=3, swing=28, lift=14, head_up=14):
    def pose(t):
        turns = body(1.0, amp=amp, lam=lam, phase=t / L, head_up=head_up)
        return full(turns, leg_keys(t, L, cycles, swing, lift), arms_keys(arm_pose('fold')), ant_keys(t * 3, 0.6))
    return L, clip(L, 24, pose)


def run():
    return walk(L=0.6, amp=0.1, lam=0.9, cycles=3, swing=34, lift=18, head_up=6)


def attack():
    L = 0.85
    def pose(t):
        if t < 0.3:                                  # drawn back, blades up
            u = t / 0.3
            rise, arms, lunge = 8 * u, blend_arms('rest', 'up', u), 0.0
        elif t < 0.45:                               # the slash and the lunge
            u = (t - 0.3) / 0.15
            rise, arms, lunge = 8 - 20 * u, blend_arms('up', 'cut', u), u
        else:                                        # settling
            u = (t - 0.45) / 0.4
            rise, arms, lunge = -12 * (1 - u), blend_arms('cut', 'rest', u), 1 - u
        turns = body(0.25 * lunge, amp=0.03, lam=1.4, rise=rise)
        return full(turns, leg_keys(t, L, 1, 4, 2), arms_keys(arms), ant_keys(t, 0.3))
    return L, clip(L, 34, pose)


def attack2():
    L = 0.8
    def pose(t):
        def cut(t0):
            u = (t - t0) / 0.12
            if u < 0:
                return blend_arms('rest', 'up', min(1, (t + 0.05) / max(0.05, t0)))
            if u < 1:
                return blend_arms('up', 'cut', u)
            return blend_arms('cut', 'rest', min(1, (u - 1) * 0.35))
        turns = body(0.15, amp=0.03, lam=1.4, sway=10 * sn(t / L), rise=-6 * sn(t / L))
        return full(turns, leg_keys(t, L, 1, 4, 2), arms_keys(cut(0.25), cut(0.45)), ant_keys(t, 0.3))
    return L, clip(L, 32, pose)


def pounce():
    L = 0.5
    def pose(t):
        turns = body(1.0, amp=0.02, lam=1.2, phase=t / L, head_up=22)
        return full(turns, leg_keys(t, L, 1, 10, 0, still=True), arms_keys(arm_pose('reach')), ant_keys(t, 0.2, 10))
    return L, clip(L, 10, pose)


def startle():
    L = 1.0
    def pose(t):
        u = math.sin(math.pi * min(1.0, t / L))
        turns = body(0.0, amp=0.03, lam=1.4, rise=14 * u)
        return full(turns, leg_keys(t, L, 2, 5, 3), arms_keys(blend_arms('rest', 'spread', u)), ant_keys(t, 0.3, 25 * u))
    return L, clip(L, 20, pose)


def hurt():
    L = 0.35
    def pose(t):
        u = math.sin(math.pi * min(1.0, t / L))
        turns = body(0.0, amp=0.03, lam=1.4, rise=-18 * u, sway=8 * u)
        return full(turns, leg_keys(t, L, 1, 3, 2), arms_keys(blend_arms('rest', 'spread', 0.5 * u)), ant_keys(t, 0.2))
    return L, clip(L, 10, pose)


def die():
    L = 1.6
    def pose(t):
        thrash = max(0.0, 1 - t / 0.8)
        down = min(1.0, t / 0.9)
        turns = body(down, amp=0.12 * thrash + 0.02, lam=0.7, phase=3 * t, head_up=-10 * down, curl=60 * down,
                     side_roll=70 * down, sway=20 * thrash * sn(3 * t))
        legs = {k: mix(v, (0, -40 if 'l' == next(lg['side'] for lg in LEGS if lg['name'] == k) else 40, 0), down)
                for k, v in leg_keys(t, L, 6, 30 * thrash, 20 * thrash).items()}
        return full(turns, legs, arms_keys(blend_arms('rest', 'limp', down)), ant_keys(t, thrash, -20 * down))
    return L, clip(L, 32, pose)


def write(a, legs):
    import bpy
    LEGS[:] = legs
    for b in a.ob.data.bones:
        h, tl = b.head_local.copy(), b.tail_local.copy()
        d = (tl - h).normalized()
        if b.name in FWD:
            back = Vector((0.0, d.z, -d.y))              # the back of the neck: square to it, out of the S
        else:
            back = Vector((0, 0, 1))
        REST[b.name] = (h, tl, d, back)
    along = 0.0                                          # how far each bone's middle lies from the mouth
    for n in reversed(FWD):
        ln = (REST[n][1] - REST[n][0]).length
        MID[n] = along + ln / 2
        along += ln
    MID['root'] = along
    along += (REST['root'][1] - REST['root'][0]).length
    for n in BWD:
        ln = (REST[n][1] - REST[n][0]).length
        MID[n] = along + ln / 2
        along += ln
    for name, make in (('idle-loop', idle), ('walk-loop', walk), ('run-loop', run), ('attack', attack),
                       ('attack2', attack2), ('pounce', pounce), ('startle', startle), ('hurt', hurt), ('die', die)):
        L, keys = make()
        a.clip(name, L, keys)


SIDE = (2.4, 0.55, 0.45)
ABOVE = (0.4, 0.6, 3.0)
FRONT = (1.3, -1.3, 0.8)
SHOTS[:] = [('idle-loop', 0.0, FRONT, (0, 0.3, 0.25)), ('idle-loop', 0.0, SIDE, (0, 0.5, 0.2)),
            ('walk-loop', 0.0, ABOVE, (0, 0.4, 0.0)), ('walk-loop', 0.3, ABOVE, (0, 0.4, 0.0)),
            ('walk-loop', 0.0, SIDE, (0, 0.4, 0.1)), ('walk-loop', 0.15, FRONT, (0, 0.2, 0.1)),
            ('run-loop', 0.2, ABOVE, (0, 0.4, 0.0)), ('attack', 0.3, SIDE, (0, 0.3, 0.25)),
            ('attack', 0.45, SIDE, (0, 0.3, 0.25)), ('attack', 0.45, FRONT, (0, 0.2, 0.25)),
            ('attack2', 0.3, FRONT, (0, 0.2, 0.25)), ('pounce', 0.2, SIDE, (0, 0.3, 0.15)),
            ('startle', 0.5, FRONT, (0, 0.2, 0.3)), ('hurt', 0.17, SIDE, (0, 0.3, 0.25)),
            ('die', 0.4, ABOVE, (0, 0.4, 0.0)), ('die', 1.5, FRONT, (0, 0.4, 0.1))]
