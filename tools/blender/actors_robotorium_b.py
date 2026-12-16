"""actors_robotorium_b.py - Compliance's machines and the Dance Studio's turret, for Landing Zone 2 and Concourse B (the
design doc's tab "4-5 Landing Zone 2 and Concourse B: area spec", section 14; Eric, 16 Dec: "Let's build the new
model"): the re-education drone, the Compliance Enforcer and the mirror-ball turret.

Compliance dresses in white plating with rose-gold trim and pink light, and every face it has is a screen giving a
thumbs-up. All face -Y; sizes are real metres. Their materials are the Robotorium kit's, read from its materials.json
so the pictures made here look as the game will (their defs say "kit": "robotorium"). The people of B (Alastair,
Button, the sommelier, the electric sheep) are actors_robotorium_folk.py.
"""
import json
import math
import os
import mz
from mz import Mesh, Rig
from actors import cyc, sn, lifted
from actors2 import Build, K

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', '..', 'kits', 'robotorium', 'materials.json')
WHITE, ROSE, PINK, GLASS = 'rt_sc_everything_body', 'rt_sc_couture_metal', 'rt_glow_pk', 'rt_lacquer'
Z3 = (0, 0, 0)


def mats():
    """The kit's own materials, colour schemes and all, so a preview shows the game's colours."""
    mz.define_materials(json.load(open(KIT)))
    mz.ATLAS = {}


def thumbs_up(m, x, y, z, s=1.0):
    """Compliance's thumbs-up, in pink light on a dark screen whose face is at y (facing -Y): a fist and a thumb."""
    m.box((0.08 * s, 0.006, 0.065 * s), at=(x, y - 0.003, z - 0.02 * s), mat=PINK)
    m.box((0.028 * s, 0.006, 0.09 * s), at=(x - 0.02 * s, y - 0.003, z + 0.05 * s), rot=(0, 14, 0), mat=PINK)
    for k in range(3):                                                             # its fingers
        m.box((0.07 * s, 0.006, 0.005 * s), at=(x + 0.004 * s, y - 0.0065, z - 0.004 * s - k * 0.017 * s), mat=GLASS)
    m.box((0.02 * s, 0.006, 0.07 * s), at=(x + 0.05 * s, y - 0.003, z - 0.025 * s), mat=PINK)      # the cuff


def cracks(m, x, y, z, w, h):
    """A screen's cracks, hidden just behind its face until the bone they are on pushes them out (a dying machine)."""
    for (a, b) in (((-0.4, 0.3), (0.1, -0.1)), ((0.1, -0.1), (0.45, 0.35)), ((0.1, -0.1), (-0.05, -0.45)),
                   ((-0.4, 0.3), (-0.45, -0.2))):
        ax, az = x + a[0] * w, z + a[1] * h
        bx, bz = x + b[0] * w, z + b[1] * h
        L = math.hypot(bx - ax, bz - az)
        m.box((L, 0.006, 0.008), at=((ax + bx) / 2, y + 0.02, (az + bz) / 2),
              rot=(0, -math.degrees(math.atan2(bz - az, bx - ax)), 0), mat='rubber')


# ---------------------------------------------------------------- the mirror-ball turret
def mirror_turret():
    """The Dance Studio's turret, hung where the disco ball should be: a mirror ball the width of a man's shoulders,
    its tiles broken by short gun barrels all round, and three heavy barrels with pink muzzles to the front. It turns
    slowly to the music while nobody is out of step. Hangs from the ceiling (z = 0 downward) on the ceiling turret's
    bones: base, yaw (the ball), gun (the front barrels)."""
    mats()
    m = Mesh('rt_mirror_turret')
    Zc, Rb = -0.78, 0.42
    m.bone = 'base'
    m.cyl(0.26, 0.05, at=(0, 0, -0.025), mat='hull_dark', seg=14)                  # the ceiling plate
    m.cyl(0.035, 0.3, at=(0, 0, -0.2), mat='chrome', seg=8)                        # the drop rod
    m.cyl(0.09, 0.08, at=(0, 0, -0.36), mat='hull_dark', seg=10)                   # the motor
    m.bone = 'yaw'
    m.ball(Rb - 0.015, at=(0, 0, Zc), mat='hull_dark', seg=12)
    bands = (-60, -36, -12, 12, 36, 60)
    for th in bands:
        n = max(6, int(round(14 * math.cos(math.radians(th)))))
        w = 2 * math.pi * Rb * math.cos(math.radians(th)) / n * 0.86
        for j in range(n):
            ph = 360.0 * j / n + (0 if th in (-60, 12, 60) else 180.0 / n)
            p = _on_ball(Rb, th, ph)
            m.box((w, 0.012, 0.15), at=(p[0], p[1], Zc + p[2]), rot=(th, 0, ph - 90), mat='mirror')
    for th in (0, 48, -48):                                                        # barrels in the seams between bands
        for j in range(8 if th == 0 else 5):
            ph = 360.0 * (j + 0.5) / (8 if th == 0 else 5) + (20 if th else 0)
            if th == 0 and abs(((ph + 90) + 180) % 360 - 180) < 30:
                continue                                                           # (the front is the gun's)
            p = _on_ball(Rb + 0.07, th, ph)
            m.cyl(0.022, 0.16, at=(p[0], p[1], Zc + p[2]), rot=(th - 90, 0, ph - 90), mat='trim', seg=6)
    for z in (Zc - Rb - 0.03, ):
        m.cyl(0.06, 0.08, at=(0, 0, z), mat='hull_dark', seg=8)                    # the sight blister underneath
        m.ball(0.04, at=(0, 0, z - 0.04), mat='rt_eye_red', seg=8)
    m.bone = 'gun'
    m.cyl(0.13, 0.1, at=(0, -Rb + 0.02, Zc), rot=(90, 0, 0), mat='hull_dark', seg=12)          # the gun's collar
    for k in range(3):
        a = math.radians(90 + 120 * k)
        x, z = 0.06 * math.cos(a), Zc + 0.06 * math.sin(a)
        m.cyl(0.03, 0.36, at=(x, -Rb - 0.2, z), rot=(90, 0, 0), mat='chrome', seg=8)
        m.cyl(0.036, 0.04, at=(x, -Rb - 0.38, z), rot=(90, 0, 0), mat=PINK, seg=8)
    ob = m.to_object()
    r = Rig('rt_mirror_turret_rig')
    r.bone('base', (0, 0, 0), (0, 0, -0.32))
    r.bone('yaw', (0, 0, -0.32), (0, 0, Zc), 'base')
    r.bone('gun', (0, -0.2, Zc), (0, -0.8, Zc), 'yaw')
    r.build(ob)
    _turret_clips(r)
    return ob, r


def _on_ball(R_, th, ph):
    t, p = math.radians(th), math.radians(ph)
    return (R_ * math.cos(t) * math.cos(p), R_ * math.cos(t) * math.sin(p), R_ * math.sin(t))


def _turret_clips(r):
    spin = lambda L, turns: {'yaw': cyc(L, 16, lambda p: (0, 0, 360 * turns * p))}
    r.clip('idle-loop', 8.0, spin(8.0, 1))                                          # turning to the music
    r.clip('walk-loop', 4.0, spin(4.0, 1))
    r.clip('attack', 0.45, {'gun': K((0, Z3, Z3), (0.05, (-3, 0, 0), (0, 0.1, 0)), (0.15, Z3, Z3), (0.2, (-3, 0, 0), (0, 0.1, 0)),
                                     (0.3, Z3, Z3), (0.35, (-3, 0, 0), (0, 0.1, 0)), (0.45, Z3, Z3)),
                            'yaw': K((0, Z3), (0.45, Z3))})
    r.clip('hurt', 0.25, {'yaw': K((0, Z3), (0.08, (12, 0, 25)), (0.25, Z3))})
    r.clip('die', 1.2, {'base': K((0, Z3), (0.4, (14, 0, 0)), (0.7, (-8, 0, 0)), (1.2, (4, 0, 0))),
                        'yaw': K((0, Z3, Z3), (0.5, (30, 0, 90), (0, 0, -0.1)), (1.2, (42, 0, 130), (0, 0, -0.18))),
                        'gun': K((0, Z3), (0.6, (-40, 0, 0)), (1.2, (-55, 0, 0)))})


# ---------------------------------------------------------------- the re-education drone
def reedu_drone():
    """Compliance's re-education drone: three flat monitors stacked on a rose-gold frame, carried by two ducted fans,
    with two thin arms hanging under them, a speaker cone for the sonic blast under the lowest screen and a little
    gavel in the right hand. The screens are its tells: two eyes, a thumbs-up, a smile. Rigged as the Mall Watch
    drone is (its body at 1.6 m where its def aims, fans that spin, dormant low on its rack), so it flies the same."""
    mats()
    b = Build('rt_reedu')
    Z = 1.6
    b.bone('body', (0, 0.25, Z), (0, -0.3, Z))
    m = b.on('body')
    for k, (z, tilt) in enumerate(((Z - 0.3, 0), (Z, 3), (Z + 0.3, -5))):
        m.box((0.54, 0.16, 0.28), at=(0, 0.01, z), rot=(0, tilt, 0), mat=WHITE, bevel=0.025)
        m.box((0.46, 0.01, 0.21), at=(0, -0.074, z), rot=(0, tilt, 0), mat=GLASS)
    for s in (-1, 1):                                                              # the top screen's eyes
        m.box((0.07, 0.006, 0.05), at=(s * 0.1, -0.082, Z + 0.31), mat=PINK)
    thumbs_up(m, 0.0, -0.079, Z, 1.2)
    for k in range(5):                                                             # the bottom screen's smile
        a = math.radians(200 + 35 * k)
        m.box((0.05, 0.006, 0.022), at=(0.13 * math.cos(a), -0.082, Z - 0.27 + 0.07 * math.sin(a)),
              rot=(0, -math.degrees(a) - 90, 0), mat=PINK)
    for s in (-1, 1):                                                              # the frame's rails
        m.tube([(s * 0.3, 0.02, Z - 0.5), (s * 0.3, 0.02, Z + 0.47)], 0.018, mat=ROSE, seg=6)
    m.box((0.64, 0.05, 0.03), at=(0, 0.02, Z - 0.48), mat=ROSE)
    m.box((0.64, 0.05, 0.03), at=(0, 0.02, Z + 0.46), mat=ROSE)
    m.cyl(0.1, 0.12, at=(0, -0.06, Z - 0.5), rot=(90, 0, 0), r2=0.05, mat=ROSE, seg=12)        # the speaker cone
    m.cyl(0.07, 0.01, at=(0, -0.125, Z - 0.5), rot=(90, 0, 0), mat=PINK, seg=12)
    _reedu_fans(b, Z)
    _reedu_arms(b, Z)
    b.bone('cracks', (0, -0.05, Z - 0.35), (0, -0.05, Z + 0.35), 'body')
    m = b.on('cracks')
    for z in (Z - 0.3, Z, Z + 0.3):
        cracks(m, 0.0, -0.09, z, 0.44, 0.2)
    return _reedu_finish(b)


def _reedu_fans(b, Z):
    for i, s in enumerate((-1, 1)):
        cx = s * 0.52
        m = b.on('body')
        m.tube([(s * 0.3, 0.02, Z + 0.15), (cx - s * 0.15, 0.02, Z + 0.15)], 0.02, mat=ROSE, seg=6)
        m.ring(0.16, 0.035, at=(cx, 0.02, Z + 0.15), mat=WHITE, seg=14, tseg=5)
        m.ring(0.168, 0.012, at=(cx, 0.02, Z + 0.19), mat=ROSE, seg=14, tseg=4)
        n = 'fan_%s' % ('l' if s > 0 else 'r')
        b.bone(n, (cx, 0.02, Z + 0.1), (cx, 0.02, Z + 0.2), 'body')
        m = b.on(n)
        m.cyl(0.03, 0.05, at=(cx, 0.02, Z + 0.15), mat='hull_dark', seg=8)
        for k in range(3):
            m.box((0.27, 0.045, 0.008), at=(cx, 0.02, Z + 0.15), rot=(12, 0, k * 60), mat='chrome')


def _reedu_arms(b, Z):
    for s in (-1, 1):
        n = 'arm_%s' % ('l' if s > 0 else 'r')
        sh, el, ha = (s * 0.3, -0.02, Z - 0.36), (s * 0.4, -0.2, Z - 0.56), (s * 0.3, -0.4, Z - 0.48)
        b.bone(n, sh, ha, 'body')
        m = b.on(n)
        m.ball(0.035, at=sh, mat=ROSE, seg=8)
        m.tube([sh, el, ha], 0.016, mat='chrome', seg=6)
        m.ball(0.028, at=el, mat=ROSE, seg=6)
        if s < 0:                                                                  # the gavel
            m.cyl(0.012, 0.16, at=(ha[0], ha[1] - 0.04, ha[2] - 0.02), rot=(60, 0, 0), mat='brass', seg=6)
            m.cyl(0.04, 0.12, at=(ha[0], ha[1] - 0.1, ha[2] + 0.02), rot=(0, 90, 0), mat=WHITE, seg=10)
        else:
            for k in (-1, 1):
                m.box((0.012, 0.05, 0.012), at=(ha[0] + k * 0.015, ha[1] - 0.03, ha[2]), mat='chrome')


def _reedu_finish(b):
    spin = lambda L, n: {'fan_l': cyc(L, 12, lambda p: (0, 0, -360 * n * p)), 'fan_r': cyc(L, 12, lambda p: (0, 0, 360 * n * p))}
    sway = lambda L, a: {'arm_l': cyc(L, 8, lambda p: (a * sn(p), 0, 3 * sn(p, 0.3))), 'arm_r': cyc(L, 8, lambda p: (a * sn(p, 0.5), 0, -3 * sn(p, 0.2)))}
    idle = dict(spin(1.0, 5), **sway(1.0, 5))
    walk = dict(spin(0.5, 4), **sway(0.5, -12))
    blast = {'body': K((0, Z3, Z3), (0.3, (-6, 0, 0), (0, 0.05, 0.03)), (0.4, (10, 0, 0), (0, 0.22, 0)), (0.7, Z3, Z3)),
             'arm_l': K((0, Z3), (0.4, (40, 0, 20)), (0.7, Z3)), 'arm_r': K((0, Z3), (0.4, (40, 0, -20)), (0.7, Z3))}
    blast.update(spin(0.7, 4))
    hammer = {'arm_r': K((0, Z3), (0.25, (-70, 0, -10)), (0.38, (35, 0, 0)), (0.6, Z3)),
              'body': K((0, Z3, Z3), (0.25, (-4, 0, 0), (0, 0.04, 0)), (0.38, (8, 0, 0), (0, -0.12, 0)), (0.6, Z3, Z3))}
    hammer.update(spin(0.6, 3))
    dormant = {'body': K((0, Z3, (0, 0, -0.6)), (2.0, Z3, (0, 0, -0.6))), 'arm_l': K((0, (20, 0, 0)), (2.0, (20, 0, 0))),
               'arm_r': K((0, (20, 0, 0)), (2.0, (20, 0, 0)))}
    startle = {'body': K((0, Z3, (0, 0, -0.6)), (0.4, (8, 0, 0), (0, 0, -0.3)), (1.0, (-5, 0, 0), (0, 0, 0.06)), (1.3, Z3, Z3))}
    startle.update(spin(1.3, 6))
    die_x = {'cracks': K((0, Z3, Z3), (0.15, Z3, (0, -0.03, 0)), (1.0, Z3, (0, -0.03, 0))),
             'arm_l': K((0, Z3), (1.0, (-60, 0, 30))), 'arm_r': K((0, Z3), (1.0, (-50, 0, -40)))}
    die_x.update({'fan_l': K((0, Z3), (0.5, (0, 0, -200)), (1.0, (0, 0, -240))), 'fan_r': K((0, Z3), (0.5, (0, 0, 200)), (1.0, (0, 0, 240)))})
    return b.finish(idle=1.0, walk=0.5, bob=0.04, attack=blast, attack_len=0.7, die='drop', drop=1.5, die_len=1.0,
                    idle_extra=idle, walk_extra=walk, die_extra=die_x, lean=-8,
                    more={'hammer': (0.6, hammer), 'dormant-loop': (2.0, dormant), 'startle': (1.3, startle)})


# ---------------------------------------------------------------- the Compliance Enforcer
def enforcer():
    """A Compliance Enforcer: 2.4 m of white plate with rose-gold trim, heavy in the shoulders, its head a flat monitor
    giving a thumbs-up. A curved riot shield on its left arm covers its front; a short baton in its right, tipped with
    pink light, and nothing at all on its back but a vent: that is where to hit it. At rest it stands at parade rest,
    the baton hand behind its back."""
    mats()
    b = Build('rt_enforcer')
    b.bone('body', (0, 0.04, 1.2), (0, 0.04, 1.98))
    b.bone('head', (0, 0, 2.0), (0, -0.02, 2.4), 'body')
    m = b.on('body')
    m.box((0.78, 0.48, 0.62), at=(0, 0.04, 1.62), mat=WHITE, bevel=0.09)                 # the chest
    m.box((1.0, 0.5, 0.2), at=(0, 0.04, 1.9), mat=WHITE, bevel=0.07)                    # the yoke
    m.box((1.02, 0.52, 0.04), at=(0, 0.04, 1.8), mat=ROSE)                              # its trim
    m.box((0.5, 0.36, 0.3), at=(0, 0.05, 1.2), mat='trim', bevel=0.05)                  # the waist
    m.box((0.58, 0.42, 0.08), at=(0, 0.05, 1.36), mat=ROSE, bevel=0.02)                 # the belt
    m.box((0.36, 0.02, 0.2), at=(0, -0.21, 1.62), mat=ROSE, bevel=0.01)                 # the chest plate's seal
    m.box((0.2, 0.01, 0.05), at=(0, -0.225, 1.67), mat=PINK)
    m.box((0.4, 0.04, 0.3), at=(0, 0.3, 1.62), mat='hull_dark', bevel=0.02)             # the vent on its back
    for k in range(4):
        m.box((0.34, 0.02, 0.025), at=(0, 0.33, 1.52 + k * 0.065), mat='trim')
    m.cyl(0.08, 0.12, at=(0, 0.02, 2.02), mat='trim', seg=8)                            # the neck
    m = b.on('head')
    m.box((0.56, 0.12, 0.38), at=(0, 0, 2.22), mat=WHITE, bevel=0.03)                   # the monitor
    m.box((0.6, 0.13, 0.03), at=(0, 0, 2.425), mat=ROSE)
    m.box((0.48, 0.01, 0.3), at=(0, -0.062, 2.22), mat=GLASS)
    thumbs_up(m, 0.0, -0.067, 2.21, 1.6)
    m.cyl(0.012, 0.12, at=(0.2, 0.02, 2.47), mat='chrome', seg=6)                       # an aerial
    m.ball(0.02, at=(0.2, 0.02, 2.53), mat=PINK, seg=6)
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.2, 0.05, 1.1), (s * 0.24, -0.1, 0.58), (s * 0.24, 0.04, 0.0),
              r=(0.12, 0.09), mats=(WHITE, 'trim'), joint=ROSE, kind='under', phase=0 if s > 0 else 0.5, pad=0.17)
    _enforcer_arms(b)
    return _enforcer_finish(b)


def _enforcer_arms(b):
    b.bone('arm_l', (0.56, 0.04, 1.88), (0.5, -0.4, 1.35), 'body')                     # the shield arm (its left: +X)
    m = b.on('arm_l')
    m.ball(0.17, at=(0.56, 0.04, 1.88), mat=ROSE, seg=10)
    m.tube([(0.56, 0.04, 1.86), (0.62, -0.12, 1.5), (0.46, -0.38, 1.36)], 0.09, mat=WHITE, seg=8)
    for k in range(4):                                                                 # the shield, curved round it
        a = math.radians(-24 + 16 * k)
        x, y = 0.28 + 0.75 * math.sin(a), -0.06 - 0.75 * math.cos(a)
        m.box((0.2, 0.05, 1.12), at=(x, y, 1.32), rot=(0, 0, math.degrees(a)), mat=WHITE)
        m.box((0.205, 0.055, 0.05), at=(x, y, 1.87), rot=(0, 0, math.degrees(a)), mat=ROSE)
        m.box((0.205, 0.055, 0.05), at=(x, y, 0.77), rot=(0, 0, math.degrees(a)), mat=ROSE)
    m.box((0.34, 0.02, 0.07), at=(0.3, -0.84, 1.66), mat='glass')                      # its slot
    m.box((0.3, 0.02, 0.045), at=(0.3, -0.84, 1.4), mat=PINK)                          # COMPLIANCE, in light
    b.bone('arm_r', (-0.56, 0.04, 1.88), (-0.6, -0.1, 1.2), 'body')                    # the baton arm
    m = b.on('arm_r')
    m.ball(0.17, at=(-0.56, 0.04, 1.88), mat=ROSE, seg=10)
    m.tube([(-0.56, 0.04, 1.86), (-0.64, 0.02, 1.5), (-0.6, -0.1, 1.24)], 0.085, mat=WHITE, seg=8)
    m.ball(0.1, at=(-0.6, -0.12, 1.2), mat='trim', seg=8)                              # the fist
    m.cyl(0.03, 0.62, at=(-0.6, -0.2, 0.98), rot=(-20, 0, 0), mat='hull_dark', seg=8)  # the baton
    m.cyl(0.04, 0.1, at=(-0.6, -0.3, 0.7), rot=(-20, 0, 0), mat=PINK, seg=8)


def _enforcer_finish(b):
    rest = lambda L: {'arm_r': cyc(L, 4, lambda p: (40, 0, -10)), 'arm_l': cyc(L, 4, lambda p: (-4, 0, 0)),
                      'head': cyc(L, 8, lambda p: (0, 0, 12 * sn(p)))}
    bash = {'arm_l': K((0, Z3, Z3), (0.25, Z3, (0, 0.16, 0)), (0.38, Z3, (0, -0.55, 0.05)), (0.8, Z3, Z3)),
            'body': K((0, Z3, Z3), (0.25, (6, 0, 8), (0, 0.08, 0)), (0.38, (-10, 0, -6), (0, -0.3, 0)), (0.8, Z3, Z3))}
    baton = {'arm_r': K((0, Z3), (0.25, (-120, 0, -20)), (0.4, (-10, 0, 10)), (0.7, Z3)),
             'body': K((0, Z3), (0.25, (-4, 0, -14)), (0.4, (8, 0, 12)), (0.7, Z3))}
    escort = {'arm_r': K((0, Z3), (0.3, (-75, 0, 15)), (1.0, (-70, 0, 15))),            # the player held out in front
              'body': K((0, Z3), (0.3, (-6, 0, 0)), (1.0, (-5, 0, 0)))}
    walk_x = {'arm_r': cyc(0.9, 8, lambda p: (12 * sn(p), 0, 0)), 'arm_l': cyc(0.9, 4, lambda p: (-4, 0, 0))}
    die_x = {'arm_l': K((0, Z3), (1.2, (-20, 0, 40))), 'arm_r': K((0, Z3), (1.2, (-60, 0, -30))),
             'head': K((0, Z3), (0.8, (20, 0, 0)), (1.2, (30, 10, 0)))}
    return b.finish(idle=2.6, walk=0.9, bob=0.03, swing=22, lift=20, attack=bash, attack_len=0.8, die='drop', drop=0.6,
                    die_len=1.2, lean=3, idle_extra=rest(2.6), walk_extra=walk_x, die_extra=die_x,
                    more={'baton': (0.7, baton), 'grapple': (1.0, escort), 'dormant-loop': (2.6, rest(2.6))})


ACTORS_ROBOTORIUM_B = {'rt_mirror_turret': mirror_turret, 'rt_reedu': reedu_drone, 'rt_enforcer': enforcer}
