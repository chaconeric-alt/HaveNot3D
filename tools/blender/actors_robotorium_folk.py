"""actors_robotorium_folk.py - the people of Landing Zone 2 and Concourse B, as rigged actors (the design doc's tab
"4-5 Landing Zone 2 and Concourse B: area spec", section 14): Alastair the lift attendant, Button the coat-check robot,
Chez Volt's sommelier and an electric sheep. None of them is built to fight; each has a little business of its own
to do while it waits (dusting, turning a ticket over, swirling a glass, nodding off) and a gesture the levels can ask
for by name (`bow`, `drive`, `offer`, `bleat`). All face -Y; real metres; the Robotorium kit's materials.
"""
import math
import mz
from mz import Mesh, Rig
from actors import cyc, sn
from actors2 import Build, K
from actors_robotorium_b import mats

Z3 = (0, 0, 0)
GLOVE = 'rt_paper'


def arm(b, side, sh, el, ha, mat, r=0.045, joint='brass', glove=GLOVE):
    """A two-bone arm, shoulder to elbow (arm_l/arm_r) and elbow to hand (fore_l/fore_r), with a mitt on the end."""
    s = 'l' if side > 0 else 'r'
    b.bone('arm_' + s, sh, el, 'body')
    b.bone('fore_' + s, el, ha, 'arm_' + s)
    m = b.on('arm_' + s)
    m.ball(r * 1.5, at=sh, mat=joint, seg=8)
    m.tube([sh, el], r, mat=mat, seg=7)
    m = b.on('fore_' + s)
    m.ball(r * 1.25, at=el, mat=joint, seg=7)
    m.tube([el, ha], r * 0.9, mat=mat, seg=7)
    m.ball(r * 1.6, at=ha, mat=glove, seg=8, scale=(0.9, 1.1, 0.8))
    return m


def lounging(L=3.0):
    """What a monoid-shaped person does off duty (the defs' `lounge` asks for these by name): leaning on a wall, a
    break (no smoking: a long look at its hands), sitting on the floor (the def drops it half a metre)."""
    lean = {'body': cyc(L, 8, lambda p: (-8, 0, 2 * sn(p))), 'arm_l': cyc(L, 4, lambda p: (-30, 0, -40)),
            'arm_r': cyc(L, 4, lambda p: (-30, 0, 40)), 'fore_l': cyc(L, 4, lambda p: (-60, 0, -30)),
            'fore_r': cyc(L, 4, lambda p: (-60, 0, 30))}
    brk = {'body': cyc(L, 8, lambda p: (-4, 0, 0)), 'arm_r': cyc(L, 8, lambda p: (-50, 0, 15)),
           'fore_r': cyc(L, 8, lambda p: (-50 + 10 * sn(p), 0, 20)), 'head': cyc(L, 8, lambda p: (12, 0, 6 * sn(p)))}
    sit = {'leg_l_a': cyc(L, 4, lambda p: (-85, 0, 0)), 'leg_r_a': cyc(L, 4, lambda p: (-85, 0, 0)),
           'leg_l_b': cyc(L, 4, lambda p: (80, 0, 0)), 'leg_r_b': cyc(L, 4, lambda p: (80, 0, 0)),
           'body': cyc(L, 8, lambda p: (-6 + 2 * sn(p), 0, 0))}
    return {'lean-loop': (L, lean), 'smoke-loop': (L, brk), 'sit-loop': (L, sit)}


# ---------------------------------------------------------------- Alastair
def alastair():
    """Alastair, Lift 2's attendant: an old brass robot, polished where he can reach and dented where he cannot, in a
    red pillbox hat with a gold band and white gloves, a feather duster in his right hand. Two round amber lenses and
    a grille for a mouth. 1.95 m to the top of the hat."""
    mats()
    b = Build('rt_alastair')
    b.bone('body', (0, 0, 0.95), (0, 0, 1.55))
    b.bone('head', (0, 0, 1.58), (0, 0, 1.95), 'body')
    m = b.on('body')
    m.lathe([(0.2, 0.9), (0.27, 1.08), (0.3, 1.3), (0.27, 1.48), (0.14, 1.58)], mat='brass', seg=14)
    m.cyl(0.305, 0.04, at=(0, 0, 1.3), mat='copper', seg=14)                          # his belt line
    for k in range(3):
        m.ball(0.025, at=(0, -0.27 - 0.02 * (k == 1), 1.42 - k * 0.12), mat='gold', seg=6)
    m.box((0.14, 0.01, 0.04), at=(0.13, -0.26, 1.47), rot=(0, 0, 25), mat='rt_card')   # his name plate
    m.ball(0.06, at=(-0.21, -0.17, 1.12), mat='copper', seg=7, scale=(1, 0.4, 1))     # a dent or two
    m.ball(0.05, at=(0.24, 0.1, 1.38), mat='copper', seg=7, scale=(1, 0.4, 1))
    m.cyl(0.07, 0.1, at=(0, 0, 1.6), mat='trim', seg=8)                               # the neck
    m = b.on('head')
    m.ball(0.17, at=(0, 0, 1.74), mat='brass', seg=12, scale=(1, 0.95, 0.95))
    for s in (-1, 1):
        m.cyl(0.05, 0.03, at=(s * 0.07, -0.15, 1.77), rot=(90, 0, 0), mat='chrome', seg=10)
        m.cyl(0.036, 0.035, at=(s * 0.07, -0.155, 1.77), rot=(90, 0, 0), mat='glow_amber', seg=10)
        m.cyl(0.03, 0.03, at=(s * 0.17, 0, 1.74), rot=(0, 90, 0), mat='copper', seg=8)        # ear bolts
    for k in range(3):
        m.box((0.1, 0.01, 0.012), at=(0, -0.16, 1.66 - k * 0.022), mat='trim')
    m.cyl(0.11, 0.09, at=(0.03, 0.0, 1.92), rot=(0, 8, 0), mat='rt_red', seg=12)      # the pillbox hat
    m.cyl(0.113, 0.025, at=(0.03, 0.0, 1.895), rot=(0, 8, 0), mat='gold', seg=12)
    m.tube([(0.15, -0.02, 1.9), (0.14, -0.1, 1.66), (0, -0.15, 1.6), (-0.13, -0.1, 1.66), (-0.12, -0.02, 1.88)],
           0.006, mat='trim', seg=4)                                                   # its chin strap
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.13, 0.02, 0.92), (s * 0.15, -0.06, 0.48), (s * 0.15, 0.02, 0.0),
              r=(0.075, 0.06), mats=('brass', 'brass'), joint='copper', kind='under', phase=0 if s > 0 else 0.5, pad=0.1)
    arm(b, 1, (0.29, 0, 1.44), (0.34, 0.02, 1.15), (0.3, -0.06, 0.92), 'brass', joint='copper')
    m = arm(b, -1, (-0.29, 0, 1.44), (-0.34, 0.02, 1.15), (-0.3, -0.06, 0.92), 'brass', joint='copper')
    m.cyl(0.012, 0.32, at=(-0.3, -0.18, 0.92), rot=(-75, 0, 0), mat='rt_lacquer', seg=6)      # the duster
    m.ball(0.08, at=(-0.3, -0.33, 0.96), mat='rt_silk', seg=8, scale=(1, 1.4, 1))
    return _alastair_finish(b)


def _alastair_finish(b):
    dust = {'arm_r': cyc(2.4, 8, lambda p: (-60, 0, -10)),
            'fore_r': cyc(2.4, 12, lambda p: (-30 + 6 * sn(p * 3), 0, 28 * sn(p * 3))),
            'head': cyc(2.4, 8, lambda p: (6, 0, 10 * sn(p * 3, 0.1)))}
    walk_x = {'arm_l': cyc(0.9, 8, lambda p: (16 * sn(p), 0, 0)), 'arm_r': cyc(0.9, 8, lambda p: (-16 * sn(p), 0, 0))}
    swat = {'arm_r': K((0, Z3), (0.2, (-110, 0, -20)), (0.32, (-30, 0, 10)), (0.6, Z3)),
            'body': K((0, Z3), (0.2, (-4, 0, -10)), (0.32, (6, 0, 8)), (0.6, Z3))}
    bow = {'body': K((0, Z3), (0.5, (35, 0, 0)), (1.1, (35, 0, 0)), (1.6, Z3)),
           'head': K((0, Z3), (0.5, (10, 0, 0)), (1.6, Z3)),
           'arm_l': K((0, Z3), (0.5, (-45, 0, -30)), (1.1, (-45, 0, -30)), (1.6, Z3)),
           'fore_l': K((0, Z3), (0.5, (-70, 0, -20)), (1.1, (-70, 0, -20)), (1.6, Z3))}
    drive = {'arm_l': cyc(2.0, 8, lambda p: (-50 + 18 * sn(p), 0, 8)), 'fore_l': cyc(2.0, 8, lambda p: (-20 + 10 * sn(p), 0, 0)),
             'body': cyc(2.0, 8, lambda p: (3 * sn(p), 0, 0)), 'head': cyc(2.0, 8, lambda p: (0, 0, 6 * sn(p, 0.25)))}
    die_x = {'arm_l': K((0, Z3), (1.2, (-40, 0, 40))), 'arm_r': K((0, Z3), (1.2, (-30, 0, -50))),
             'head': K((0, Z3), (1.2, (25, 0, 10)))}
    return b.finish(idle=2.4, walk=0.9, bob=0.02, swing=20, lift=18, attack=swat, attack_len=0.6, die='drop', drop=0.5,
                    die_len=1.2, lean=2, idle_extra=dust, walk_extra=walk_x, die_extra=die_x,
                    more={'bow': (1.6, bow), 'drive-loop': (2.0, drive)})


# ---------------------------------------------------------------- Button
def button():
    """Button, who checked coats at Chez Volt: a small round robot in a navy jacket with one big brass button, a white
    collar and a red bow tie, a cream dome of a head with two large cyan eyes, holding out a paper coat-check ticket
    in both hands. 1.15 m tall."""
    mats()
    b = Build('rt_button')
    b.bone('body', (0, 0, 0.45), (0, 0, 0.8))
    b.bone('head', (0, 0, 0.82), (0, 0, 1.15), 'body')
    m = b.on('body')
    m.ball(0.26, at=(0, 0, 0.62), mat='rt_navy', seg=12, scale=(1, 0.85, 1.05))
    m.cyl(0.055, 0.02, at=(0, -0.22, 0.6), rot=(90, 0, 0), mat='brass', seg=12)       # the button
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m.ball(0.007, at=(0.02 * math.cos(a), -0.233, 0.6 + 0.02 * math.sin(a)), mat='rt_lacquer', seg=4)
    m.cyl(0.16, 0.05, at=(0, -0.01, 0.84), mat='rt_paper', seg=12)                   # the collar
    m.box((0.12, 0.04, 0.05), at=(0, -0.15, 0.82), mat='rt_red', bevel=0.01)         # the bow tie
    m = b.on('head')
    m.ball(0.2, at=(0, 0, 0.98), mat='rt_cream', seg=12, scale=(1, 0.95, 0.85))
    for s in (-1, 1):
        m.cyl(0.055, 0.03, at=(s * 0.075, -0.16, 0.99), rot=(90, 0, 0), mat='rt_navy', seg=10)
        m.cyl(0.042, 0.035, at=(s * 0.075, -0.165, 0.99), rot=(90, 0, 0), mat='glow_cyan', seg=10)
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.1, 0.0, 0.42), (s * 0.11, -0.03, 0.22), (s * 0.11, 0.0, 0.0),
              r=(0.045, 0.04), mats=('rt_navy', 'trim'), joint='trim', kind='under', phase=0 if s > 0 else 0.5, pad=0.07, seg=6)
        arm(b, s, (s * 0.24, -0.02, 0.7), (s * 0.24, -0.16, 0.56), (s * 0.08, -0.26, 0.6), 'rt_navy', r=0.03, joint='trim')
    b.bone('ticket', (0, -0.27, 0.6), (0, -0.27, 0.7), 'body')
    m = b.on('ticket')
    m.box((0.06, 0.004, 0.11), at=(0, -0.28, 0.63), mat='rt_card')
    m.cyl(0.008, 0.005, at=(0, -0.283, 0.675), rot=(90, 0, 0), mat='rt_lacquer', seg=6)   # its hole
    idle = {'ticket': cyc(3.0, 12, lambda p: (0, 0, 180 * max(0.0, sn(p)) ** 2)),           # turned over, and back
            'head': cyc(3.0, 8, lambda p: (8 + 4 * sn(p), 0, 6 * sn(p, 0.3)))}
    offer = {'arm_l': K((0, Z3), (0.4, (-40, 0, 0)), (1.4, (-40, 0, 0)), (1.8, Z3)),
             'arm_r': K((0, Z3), (0.4, (-40, 0, 0)), (1.4, (-40, 0, 0)), (1.8, Z3)),
             'ticket': K((0, Z3, Z3), (0.4, Z3, (0, -0.16, 0.1)), (1.4, Z3, (0, -0.16, 0.1)), (1.8, Z3, Z3)),
             'head': K((0, Z3), (0.4, (12, 0, 8)), (1.8, Z3))}
    return b.finish(idle=3.0, walk=0.6, bob=0.02, swing=26, lift=24, die='drop', drop=0.3, die_len=1.0, lean=4,
                    attack=offer, attack_len=1.8, idle_extra=idle, more=dict(lounging(), offer=(1.8, offer)))


# ---------------------------------------------------------------- the sommelier
def sommelier():
    """Chez Volt's sommelier: a tall thin robot in a black tailcoat, its tails hanging behind, a white shirt front and
    a bow tie, a long chrome head with a gold monocle and a painted moustache, and round its neck on a chain the silver
    tasting cup. 2.05 m. It swirls nothing in a glass it does not have."""
    mats()
    b = Build('rt_sommelier')
    b.bone('body', (0, 0, 1.0), (0, 0, 1.62))
    b.bone('head', (0, 0, 1.66), (0, 0, 2.05), 'body')
    b.bone('tails', (0, 0.12, 1.0), (0, 0.16, 0.5), 'body')
    m = b.on('body')
    m.box((0.36, 0.22, 0.58), at=(0, 0.01, 1.32), mat='rt_lacquer', bevel=0.06)        # the coat
    m.box((0.16, 0.02, 0.36), at=(0, -0.1, 1.38), mat='rt_paper')                       # the shirt front
    m.box((0.1, 0.03, 0.035), at=(0, -0.115, 1.56), mat='rt_lacquer')                  # the bow tie
    m.box((0.32, 0.2, 0.12), at=(0, 0.01, 1.02), mat='rt_lacquer', bevel=0.03)
    m.cyl(0.035, 0.1, at=(0, 0, 1.64), mat='chrome', seg=8)
    m.tube([(-0.05, -0.06, 1.62), (-0.04, -0.13, 1.42), (0, -0.14, 1.36), (0.04, -0.13, 1.42), (0.05, -0.06, 1.62)],
           0.005, mat='trim', seg=4)                                                    # the chain
    m.cyl(0.045, 0.018, at=(0, -0.15, 1.33), rot=(80, 0, 0), mat='chrome', seg=12)     # the tasting cup
    m = b.on('tails')
    for s in (-1, 1):
        m.box((0.12, 0.02, 0.5), at=(s * 0.07, 0.12, 0.78), rot=(-8, 0, s * 4), mat='rt_lacquer')
    m = b.on('head')
    m.ball(0.12, at=(0, 0, 1.82), mat='chrome', seg=12, scale=(0.85, 0.9, 1.35))
    m.ring(0.03, 0.006, at=(0.045, -0.1, 1.86), rot=(90, 0, 0), mat='gold', seg=10, tseg=4)     # the monocle
    m.cyl(0.026, 0.004, at=(0.045, -0.103, 1.86), rot=(90, 0, 0), mat='glow_amber', seg=10)
    m.ball(0.012, at=(-0.045, -0.1, 1.86), mat='rt_lacquer', seg=6)
    m.box((0.09, 0.01, 0.012), at=(0, -0.105, 1.77), rot=(0, 0, 0), mat='rt_lacquer')       # the moustache
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.08, 0.0, 0.97), (s * 0.09, -0.04, 0.5), (s * 0.09, 0.0, 0.0),
              r=(0.04, 0.035), mats=('rt_lacquer', 'rt_lacquer'), joint='trim', kind='under', phase=0 if s > 0 else 0.5,
              pad=0.06, seg=6)
    arm(b, 1, (0.2, 0, 1.55), (0.24, 0.02, 1.25), (0.2, -0.03, 1.0), 'rt_lacquer', r=0.03, joint='trim', glove='rt_paper')
    arm(b, -1, (-0.2, 0, 1.55), (-0.26, 0.0, 1.3), (-0.14, -0.2, 1.3), 'rt_lacquer', r=0.03, joint='trim', glove='rt_paper')
    swirl = {'fore_r': cyc(2.0, 12, lambda p: (-8 * math.cos(p * 6.283 * 2), 0, 10 * sn(p * 2))),
             'head': cyc(2.0, 8, lambda p: (-6, 0, 5 * sn(p, 0.2))), 'tails': cyc(2.0, 8, lambda p: (2 * sn(p), 0, 0))}
    walk_x = {'tails': cyc(0.8, 8, lambda p: (8 + 6 * sn(p * 2), 0, 4 * sn(p))),
              'arm_l': cyc(0.8, 8, lambda p: (10 * sn(p), 0, 0))}
    offer = {'arm_r': K((0, Z3), (0.5, (-55, 0, 10)), (1.5, (-55, 0, 10)), (2.0, Z3)),
             'fore_r': K((0, Z3), (0.5, (-10, 0, 0)), (2.0, Z3)),
             'body': K((0, Z3), (0.5, (14, 0, 0)), (1.5, (14, 0, 0)), (2.0, Z3))}
    return b.finish(idle=2.0, walk=0.8, bob=0.02, swing=20, lift=18, die='drop', drop=0.5, die_len=1.2, lean=1,
                    attack=offer, attack_len=2.0, idle_extra=swirl, walk_extra=walk_x, more=dict(lounging(), offer=(2.0, offer)))


# ---------------------------------------------------------------- an electric sheep
def electric_sheep():
    """An electric sheep from the Dispensary: a tiny robot a little under knee high, a fleece of white coiled wire on
    a black box of a head with a green LED face that blinks, on four peg legs. It trots, and bleats when bumped."""
    mats()
    m = Mesh('rt_sheep')
    m.bone = 'body'
    m.ball(0.2, at=(0, 0.04, 0.3), mat='rt_silk', seg=8, scale=(1.0, 1.35, 0.85))
    m.box((0.05, 0.04, 0.05), at=(0, 0.3, 0.34), mat='rt_silk')                    # the tail
    m.bone = 'head'
    m.box((0.12, 0.12, 0.11), at=(0, -0.24, 0.38), mat='hull_dark', bevel=0.02)
    m.bone = 'led'
    for s in (-1, 1):
        m.box((0.025, 0.006, 0.02), at=(s * 0.03, -0.302, 0.39), mat='glow_green')
    legs = {}
    for i, (sx, sy) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        n = 'leg%d' % (i + 1)
        m.bone = n
        m.cyl(0.018, 0.2, at=(sx * 0.08, sy * 0.12, 0.1), mat='hull_dark', seg=4)
        legs[n] = 0 if i in (0, 3) else 0.5
    ob = m.to_object()
    r = Rig('rt_sheep_rig')
    r.bone('body', (0, 0.2, 0.3), (0, -0.15, 0.3))
    r.bone('head', (0, -0.16, 0.34), (0, -0.3, 0.38), 'body')
    r.bone('led', (0, -0.3, 0.37), (0, -0.3, 0.41), 'head')
    for i, (sx, sy) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        r.bone('leg%d' % (i + 1), (sx * 0.08, sy * 0.12, 0.2), (sx * 0.08, sy * 0.12, 0.0), 'body')
    r.build(ob)
    _sheep_clips(r, legs)
    return ob, r


def _sheep_clips(r, legs):
    blink = lambda L: cyc(L, 20, lambda p: ((0, 0, 0), (0, 0, 0), (1, 1, 0.1 if 0.45 < p < 0.5 else 1)))
    r.clip('idle-loop', 3.0, {'head': cyc(3.0, 8, lambda p: (8 + 10 * max(0.0, sn(p)), 0, 0)), 'led': blink(3.0),
                              'body': cyc(3.0, 8, lambda p: (0, 0, 0))})
    trot = {n: cyc(0.36, 8, lambda p, ph=ph: (30 * sn(p, ph), 0, 0)) for n, ph in legs.items()}
    trot['body'] = cyc(0.36, 8, lambda p: ((0, 0, 0), (0, 0, 0.02 * abs(sn(p)))))
    trot['head'] = cyc(0.36, 8, lambda p: (4 * sn(p * 2), 0, 0))
    r.clip('walk-loop', 0.36, trot)
    bleat = {'head': K((0, Z3), (0.15, (-30, 0, 0)), (0.6, (-28, 0, 4)), (0.8, Z3)),
             'led': K((0, Z3, Z3, (1, 1, 1)), (0.15, Z3, Z3, (1.4, 1, 1.6)), (0.6, Z3, Z3, (1.4, 1, 1.6)), (0.8, Z3, Z3, (1, 1, 1)))}
    r.clip('bleat', 0.8, bleat)
    r.clip('attack', 0.8, bleat)
    r.clip('hurt', 0.3, {'body': K((0, Z3, Z3), (0.1, (0, 15, 0), (0, 0, 0.06)), (0.3, Z3, Z3))})
    die = {'body': K((0, Z3, Z3), (0.4, (0, 60, 0), (0, 0, 0.03)), (0.7, (0, 95, 0), (0, 0, -0.1)), (0.9, (0, 90, 0), (0, 0, -0.1))),
           'led': K((0, Z3, Z3, (1, 1, 1)), (0.7, Z3, Z3, (1, 1, 0.1)), (0.9, Z3, Z3, (1, 1, 0.1)))}
    for n in legs:
        die[n] = K((0, Z3), (0.9, (0, 0, 0)))
    r.clip('die', 0.9, die)


ACTORS_ROBOTORIUM_FOLK = {'rt_alastair': alastair, 'rt_button': button, 'rt_sommelier': sommelier, 'rt_sheep': electric_sheep}
