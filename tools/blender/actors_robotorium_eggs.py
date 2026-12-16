"""actors_robotorium_eggs.py - the hardliners' war machine in Concourse B's Atrium (the design doc's tab "4-5 Landing
Zone 2 and Concourse B: area spec", section 14): the unfinished Eggernaut and the Brain Cradle that will run it.

The Eggernaut is a 7 m egg of a tower, white and red shell plates with whole bands of them still missing, so its
ribs and the dark machinery inside show through; two long ray-cannon arms, a searchlight on a housing at its brow
(where its def's `spots` say the light is: 3.4 m up and 2.4 m out in front), and on its crown a glass dome where the
Brain Cradle rides (its def's `rides`, 5.4 m up). It is not finished: it stands on jacks in a ring of scaffolding, and
since the whole actor turns to face what it fights, the scaffold is a ring, the same from every side. The Cradle is
its own actor: a glowing pink core held in a chrome claw, its middle 0.8 m above where it rides.
"""
import math
import random
from mz import Mesh, Rig
from actors import cyc, sn
from actors2 import K
from actors_robotorium_b import mats, WHITE, PINK

Z3 = (0, 0, 0)
RED = 'rt_red'
TOP, DOME, DOME_R = 7.0, 6.2, 0.75


def egg_r(z):
    """The shell's radius at height z: an egg 1.0 m to 6.6 m, widest low down (1.65 m at about 3 m)."""
    t = (z - 1.0) / 5.6
    if t <= 0 or t >= 1:
        return 0.0
    return 1.65 * math.sqrt(max(0.0, 1 - ((t - 0.36) / (0.64 if t > 0.36 else 0.36)) ** 2)) * (1 - 0.12 * t)


def eggernaut():
    mats()
    m = Mesh('rt_eggernaut')
    m.bone = 'base'
    _plinth(m)
    _scaffold(m)
    m.bone = 'body'
    _shell(m)
    m.bone = 'light'
    m.box((0.7, 1.2, 0.55), at=(0, -1.85, 3.4), mat='hull_dark', bevel=0.06)           # the searchlight's housing
    m.box((0.3, 0.9, 0.3), at=(0, -1.6, 3.05), rot=(-30, 0, 0), mat=RED)               # its bracket
    m.cyl(0.3, 0.3, at=(0, -2.45, 3.4), rot=(90, 0, 0), mat='trim', seg=14)
    m.cyl(0.25, 0.04, at=(0, -2.6, 3.4), rot=(90, 0, 0), mat='rt_vit_lamp', seg=14)
    for s in (-1, 1):
        m.box((0.05, 0.3, 0.55), at=(s * 0.33, -2.5, 3.4), mat='trim')                 # its shutters
    for s in (-1, 1):
        n = 'arm_%s' % ('l' if s > 0 else 'r')
        m.bone = n
        sh = (s * 1.5, -0.2, 4.3)
        m.ball(0.45, at=sh, mat=RED, seg=12)
        m.cyl(0.3, 0.7, at=(s * 1.8, -0.4, 4.1), rot=(0, 90, 0), mat='hull_dark', seg=10)
        m.cyl(0.24, 2.6, at=(s * 2.0, -1.7, 4.0), rot=(90, 0, 0), mat=WHITE, seg=12)    # the barrel
        for k in range(4):
            m.ring(0.28, 0.05, at=(s * 2.0, -0.9 - 0.45 * k, 4.0), rot=(90, 0, 0), mat='copper', seg=12, tseg=4)
        m.cyl(0.32, 0.3, at=(s * 2.0, -3.1, 4.0), rot=(90, 0, 0), r2=0.2, mat=RED, seg=12)
        m.cyl(0.17, 0.06, at=(s * 2.0, -3.27, 4.0), rot=(90, 0, 0), mat='glow_red', seg=12)
    ob = m.to_object()
    r = Rig('rt_eggernaut_rig')
    r.bone('base', (0, 0, 0), (0, 0, 1.0))
    r.bone('body', (0, 0, 1.0), (0, 0, TOP), 'base')
    r.bone('light', (0, -1.6, 3.4), (0, -2.6, 3.4), 'body')
    r.bone('arm_l', (1.5, -0.2, 4.3), (2.0, -3.2, 4.0), 'body')
    r.bone('arm_r', (-1.5, -0.2, 4.3), (-2.0, -3.2, 4.0), 'body')
    r.build(ob)
    _eggernaut_clips(r)
    return ob, r


def _plinth(m):
    """It stands on an octagon of steel jacks, cables from them up into it."""
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        x, y = 1.3 * math.cos(a), 1.3 * math.sin(a)
        m.box((0.4, 0.4, 0.9), at=(x, y, 0.45), rot=(0, 0, 45 * k), mat='hazard', bevel=0.03)
        m.cyl(0.12, 0.4, at=(x, y, 1.05), mat='chrome', seg=8)
    m.cyl(1.5, 0.25, at=(0, 0, 0.12), mat='rt_concrete_d', seg=8)
    m.cyl(0.9, 1.2, at=(0, 0, 0.6), mat='hull_dark', seg=10)


def _scaffold(m):
    """A ring of scaffolding round its lower half, poles and two decks of planks, the same from every side."""
    R_, n = 2.45, 12
    for k in range(n):
        a = 2 * math.pi * k / n
        m.cyl(0.04, 4.6, at=(R_ * math.cos(a), R_ * math.sin(a), 2.3), mat='rt_steel', seg=5)
    for z in (1.8, 3.5):
        m.ring(R_, 0.035, at=(0, 0, z + 0.9), mat='rt_steel', seg=n, tseg=4)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            m.box((1.4, 0.45, 0.05), at=((R_ - 0.25) * math.cos(a), (R_ - 0.25) * math.sin(a), z),
                  rot=(0, 0, math.degrees(a) + 90), mat='rt_kraft')
    for k in range(0, n, 2):                                                          # cross bracing
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        m.tube([(R_ * math.cos(a0), R_ * math.sin(a0), 0.1), (R_ * math.cos(a1), R_ * math.sin(a1), 2.0)], 0.025, mat='rt_steel', seg=4)


def _shell(m):
    """Ribs and rings of red steel, a dark core, and the shell's plates where they have been hung so far."""
    rng = random.Random('eggernaut')
    m.lathe([(0.9, 1.0), (1.3, 2.0), (1.4, 3.4), (1.2, 5.0), (0.7, 6.0), (0.5, 6.3)], mat='hull_dark', seg=12)
    zs = [1.0 + 5.6 * i / 9 for i in range(10)]
    for j in range(16):                                                               # the ribs
        a = 2 * math.pi * j / 16
        m.tube([(egg_r(z) * 0.97 * math.cos(a), egg_r(z) * 0.97 * math.sin(a), z) for z in zs[1:-1]], 0.04, mat='rt_girder', seg=4)
    for z in zs[2:-1:2]:
        m.ring(egg_r(z) * 0.97, 0.04, at=(0, 0, z), mat='rt_girder', seg=16, tseg=4)
    for i in range(len(zs) - 2):
        z0, z1 = zs[i], zs[i + 1]
        missing = 0.45 if 3 <= i <= 5 else 0.15                                       # a band round its middle mostly bare
        for j in range(16):
            if rng.random() < missing:
                continue
            a0, a1 = 2 * math.pi * (j + 0.04) / 16, 2 * math.pi * (j + 0.96) / 16
            r0, r1 = egg_r(z0) + 0.02, egg_r(z1) + 0.02
            pts = [(r0 * math.cos(a0), r0 * math.sin(a0), z0 + 0.03), (r0 * math.cos(a1), r0 * math.sin(a1), z0 + 0.03),
                   (r1 * math.cos(a1), r1 * math.sin(a1), z1 - 0.03), (r1 * math.cos(a0), r1 * math.sin(a0), z1 - 0.03)]
            m.panel(pts, 0.06, mat=RED if i in (2, 6) and j % 2 == 0 else WHITE)
    m.lathe([(0.55, 6.25), (0.82, 5.6), (0.6, 5.5)], mat=RED, seg=16)                 # the crown's collar
    m.ball(DOME_R, at=(0, 0, DOME), mat='glass', seg=16, scale=(1, 1, 1.0))           # the dome the Cradle rides in
    m.ring(DOME_R + 0.02, 0.05, at=(0, 0, DOME - 0.3), mat='chrome', seg=16, tseg=4)


def _eggernaut_clips(r):
    look = lambda L, a: {'body': cyc(L, 12, lambda p: (0, 0, a * sn(p))), 'light': cyc(L, 12, lambda p: (6 * sn(p * 2), 0, 1.5 * a * sn(p, 0.15)))}
    r.clip('idle-loop', 9.0, look(9.0, 14))                                           # looking round
    r.clip('walk-loop', 4.0, look(4.0, 8))
    r.clip('watch-loop', 9.0, look(9.0, 6))                                          # (what an Eggbot does off duty)
    ray = {'arm_l': K((0, Z3, Z3), (0.5, (-8, 0, 0), (0, 0.15, 0)), (0.7, (4, 0, 0), (0, 0.35, 0)), (1.2, Z3, Z3)),
           'arm_r': K((0, Z3, Z3), (0.5, (-8, 0, 0), (0, 0.15, 0)), (0.7, (4, 0, 0), (0, 0.35, 0)), (1.2, Z3, Z3)),
           'body': K((0, Z3), (0.7, (-2, 0, 0)), (1.2, Z3))}
    r.clip('attack', 1.2, ray)
    sweep = {'light': cyc(3.0, 12, lambda p: (-4, 0, 40 * sn(p)))}
    r.clip('sweep', 3.0, sweep)
    r.clip('hurt', 0.4, {'body': K((0, Z3), (0.12, (2, 0, 3)), (0.4, Z3))})
    r.clip('die', 2.4, {'body': K((0, Z3, Z3), (0.8, (4, 0, 2), (0, 0, -0.2)), (1.6, (14, 3, 6), (0, -0.2, -0.8)),
                                  (2.4, (13, 3, 6), (0, -0.2, -0.85))),
                        'arm_l': K((0, Z3), (1.6, (30, 0, 10))), 'arm_r': K((0, Z3), (1.6, (28, 0, -12))),
                        'light': K((0, Z3), (1.6, (25, 0, 0)))})


# ---------------------------------------------------------------- the Brain Cradle
def cradle():
    """The Brain Cradle: the Eggernaut's mind, waiting to be plugged in. A lumpy core glowing pink, held in a chrome
    claw on a dark socket with cables down out of it; the Eggernaut's glass dome is round it. Its middle is 0.8 m above
    its origin. It pulses; hit, it flickers; killed, it swells and bursts (its def's `explode`)."""
    mats()
    m = Mesh('rt_cradle')
    m.bone = 'socket'
    m.cyl(0.42, 0.18, at=(0, 0, 0.35), mat='hull_dark', seg=12)
    m.cyl(0.3, 0.12, at=(0, 0, 0.5), mat='chrome', seg=12)
    for k in range(3):
        a = 2 * math.pi * k / 3
        m.tube([(0.3 * math.cos(a), 0.3 * math.sin(a), 0.3), (0.38 * math.cos(a), 0.38 * math.sin(a), 0.05),
                (0.3 * math.cos(a), 0.3 * math.sin(a), -0.2)], 0.03, mat='rubber', seg=5)
    for k in range(4):                                                                # the claw
        a = 2 * math.pi * (k + 0.5) / 4
        m.tube([(0.26 * math.cos(a), 0.26 * math.sin(a), 0.55), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.8),
                (0.3 * math.cos(a), 0.3 * math.sin(a), 1.08)], 0.028, mat='chrome', seg=5)
    m.bone = 'core'
    m.ball(0.3, at=(0, 0, 0.8), mat=PINK, seg=12, scale=(1, 1.1, 0.95))
    for k in range(6):
        a = 2 * math.pi * k / 6
        m.ball(0.12, at=(0.2 * math.cos(a), 0.22 * math.sin(a), 0.86 + 0.06 * (k % 2)), mat=PINK, seg=6)
    ob = m.to_object()
    r = Rig('rt_cradle_rig')
    r.bone('socket', (0, 0, 0), (0, 0, 0.5))
    r.bone('core', (0, 0, 0.55), (0, 0, 1.05), 'socket')
    r.build(ob)
    pulse = lambda L, a: {'core': cyc(L, 8, lambda p: ((0, 0, 0), (0, 0, 0), (1 + a * sn(p), 1 + a * sn(p), 1 + a * sn(p))))}
    r.clip('idle-loop', 1.6, pulse(1.6, 0.05))
    r.clip('walk-loop', 1.0, pulse(1.0, 0.07))
    r.clip('dormant-loop', 3.0, pulse(3.0, 0.02))
    r.clip('attack', 0.6, pulse(0.6, 0.1))
    r.clip('hurt', 0.3, {'core': K((0, Z3, Z3, (1, 1, 1)), (0.05, (0, 0, 10), Z3, (0.85, 0.85, 0.85)), (0.15, Z3, Z3, (1.1, 1.1, 1.1)),
                                   (0.3, Z3, Z3, (1, 1, 1)))})
    r.clip('die', 0.8, {'core': K((0, Z3, Z3, (1, 1, 1)), (0.5, Z3, Z3, (1.4, 1.4, 1.4)), (0.6, Z3, Z3, (0.2, 0.2, 0.2)),
                                  (0.8, Z3, Z3, (0.05, 0.05, 0.05)))})
    return ob, r


ACTORS_ROBOTORIUM_EGGS = {'rt_eggernaut': eggernaut, 'rt_cradle': cradle}
