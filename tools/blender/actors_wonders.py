"""actors_wonders.py - the two houses' servants, still at a war whose owners are gone (the level Good Fences). Each house has
a footman (tailcoat, a sun or a crescent for a head, a sceptre that fires) and admirers (blank porcelain people made to
clap); the Sun house has its heliotropes (a sunflower that turns to follow you, and shoots) and the Moon house its moths;
and each has one great thing it was saving: the Sun's Regards (a strongman round as his master's opinion of himself) and
the Moon's Regards (a tall gliding bishop with three small moons going round it). All face -Y, in real metres, in the
Wonders kit's materials.
"""
import math
import mz
from mz import T, R
from actors import cyc, sn
from actors2 import Build, K
import kits_wonders as W

Z3 = (0, 0, 0)


def mats():
    mz.define_materials(W.MATS)


def arm(b, s, sh, el, ha, mat, r, hand, joint):
    n = 'l' if s > 0 else 'r'
    b.bone('arm_' + n, sh, el, 'body')
    b.bone('fore_' + n, el, ha, 'arm_' + n)
    m = b.on('arm_' + n)
    m.ball(r * 1.5, at=sh, mat=joint, seg=8)
    m.tube([sh, el], r, mat=mat, seg=7)
    m = b.on('fore_' + n)
    m.ball(r * 1.2, at=el, mat=joint, seg=7)
    m.tube([el, ha], r * 0.9, mat=mat, seg=7)
    m.ball(r * 1.6, at=ha, mat=hand, seg=8)
    return m


def sun_head(m, z, r, p, n=12, y=0.0, face=True):
    m.cyl(r, r * 0.5, at=(0, y, z), rot=(90, 0, 0), mat=p['metal'], seg=18)
    m.cyl(r * 0.82, r * 0.56, at=(0, y, z), rot=(90, 0, 0), mat=p['glow'], seg=18)
    for k in range(n):
        a = 2 * math.pi * k / n
        m.cyl(r * 0.2, r * (0.95 if k % 2 else 0.65), at=(r * 1.4 * math.cos(a), y, z + r * 1.4 * math.sin(a)), rot=(0, 90 - math.degrees(a), 0),
              r2=0.0, mat=p['metal'], seg=6)
    if face:
        for s in (-1, 1):
            m.ball(r * 0.13, at=(s * r * 0.32, y - r * 0.3, z + r * 0.18), mat='wd_ink', seg=6)
        m.tube([(-r * 0.38, y - r * 0.29, z - r * 0.18), (0, y - r * 0.29, z - r * 0.4), (r * 0.38, y - r * 0.29, z - r * 0.18)], r * 0.06, mat='wd_ink', seg=5)


def moon_head(m, z, r, p, y=0.0):
    m.push(T(r * 0.3, y + r * 0.2, 0))
    W.crescent(m, 0, z, r * 1.5, 0, p['metal'], thick=r * 0.45, full=0.5)
    m.push(T(-r * 0.12, -r * 0.42, 0))
    W.crescent(m, 0, z, r * 1.2, 0, p['glow'], thick=r * 0.08, full=0.5)
    m.pop()
    m.pop()
    m.ball(r * 0.14, at=(-r * 0.62, y - r * 0.32, z + r * 0.2), mat='wd_ink', seg=6)


def footman(house):
    """A footman, 2.1 m: a tailcoat, white gloves, long thin legs, his master's emblem for a head, a sceptre in his right hand."""
    mats()
    p = W.PAL[house]
    b = Build('wd_footman_' + house)
    b.bone('body', (0, 0, 0.95), (0, 0, 1.5))
    b.bone('head', (0, 0, 1.55), (0, 0, 2.1), 'body')
    m = b.on('body')
    m.lathe([(0.17, 0.88), (0.15, 1.08), (0.24, 1.38), (0.2, 1.5), (0.07, 1.55)], mat=p['cloth'], seg=12)
    for s in (-1, 1):
        m.box((0.16, 0.05, 0.62), at=(s * 0.1, 0.17, 0.72), rot=(-10, 0, s * 6), mat=p['cloth'], bevel=0.02)
        m.box((0.1, 0.18, 0.05), at=(s * 0.23, 0, 1.47), mat=p['metal'], bevel=0.015)
        for k in range(3):
            m.ball(0.02, at=(s * 0.07, -0.2 - 0.02 * (k == 0), 1.34 - 0.12 * k), mat=p['metal'], seg=5)
    m.box((0.12, 0.05, 0.3), at=(0, -0.2, 1.36), mat='wd_white', bevel=0.02)
    m.cyl(0.05, 0.12, at=(0, 0, 1.58), mat=p['metal'], seg=8)
    m = b.on('head')
    if house == 'sun':
        sun_head(m, 1.86, 0.19, p)
    else:
        moon_head(m, 1.86, 0.2, p)
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.1, 0, 0.92), (s * 0.11, -0.05, 0.48), (s * 0.11, 0.02, 0.0), r=(0.06, 0.045),
              mats=('wd_white', 'wd_white'), joint=p['metal'], kind='under', phase=0 if s > 0 else 0.5, pad=0.085)
    arm(b, 1, (0.26, 0, 1.42), (0.32, 0.08, 1.14), (0.16, 0.2, 1.0), p['cloth'], 0.05, 'wd_white', p['metal'])
    m = arm(b, -1, (-0.26, 0, 1.42), (-0.34, -0.04, 1.14), (-0.3, -0.34, 1.16), p['cloth'], 0.05, 'wd_white', p['metal'])
    m.cyl(0.022, 1.3, at=(-0.3, -0.36, 1.0), rot=(6, 0, 0), mat=p['metal'], seg=7)
    m.ball(0.09, at=(-0.3, -0.43, 1.7), mat=p['glow'], seg=10)
    m.ring(0.12, 0.018, at=(-0.3, -0.43, 1.7), rot=(90, 0, 0), mat=p['metal'], seg=14, tseg=5)
    shoot = {'arm_r': K((0, Z3), (0.25, (-28, 0, 0)), (0.36, (-60, 0, 8)), (0.6, Z3)),
             'fore_r': K((0, Z3), (0.25, (15, 0, 0)), (0.36, (-25, 0, 0)), (0.6, Z3)),
             'body': K((0, Z3), (0.25, (-6, 0, -10)), (0.36, (8, 0, 6)), (0.6, Z3))}
    return b.finish(idle=2.8, walk=0.85, bob=0.015, swing=26, lift=24, attack=shoot, attack_len=0.6, die='drop', drop=0.7, die_len=0.9, lean=3,
                    idle_extra={'head': cyc(2.8, 8, lambda q: (0, 6 * sn(q), 8 * sn(q, 0.3)))},
                    walk_extra={'arm_l': cyc(0.85, 8, lambda q: (10 * sn(q), 0, 0))}, die_extra={'head': K((0, Z3), (0.9, (40, 0, 20)))})


def admirer(house):
    """An admirer, 1.75 m: smooth porcelain, no eyes, a smile painted on, a sash in the house's cloth. It claps. It was made to
    clap, and when there is nothing to clap at it comes to see what is wrong."""
    mats()
    p = W.PAL[house]
    b = Build('wd_admirer_' + house)
    b.bone('body', (0, 0, 0.85), (0, 0, 1.35))
    b.bone('head', (0, 0, 1.42), (0, 0, 1.75), 'body')
    m = b.on('body')
    m.lathe([(0.15, 0.8), (0.17, 0.95), (0.13, 1.08), (0.2, 1.32), (0.06, 1.42)], mat='wd_porcelain', seg=10)
    m.tube([(0.17, -0.04, 1.34), (0, -0.2, 1.14), (-0.16, -0.06, 0.93)], 0.045, mat=p['cloth'], seg=6)
    m.ball(0.06, at=(0.08, -0.19, 1.24), mat=p['metal'], seg=8, scale=(1, 0.4, 1))
    m = b.on('head')
    m.ball(0.145, at=(0, 0, 1.58), mat='wd_porcelain', seg=12, scale=(0.9, 1, 1.2))
    m.tube([(-0.08, -0.125, 1.56), (0, -0.15, 1.5), (0.08, -0.125, 1.56)], 0.014, mat=p['dado'], seg=5)
    m.cyl(0.15, 0.03, at=(0, 0, 1.68), mat=p['metal'], seg=12)
    for s in (-1, 1):
        m.ball(0.03, at=(s * 0.09, -0.1, 1.575), mat=p['dado'], seg=6, scale=(1, 0.4, 0.7))
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.09, 0, 0.82), (s * 0.1, -0.04, 0.43), (s * 0.1, 0.02, 0), r=(0.055, 0.04),
              mats=('wd_porcelain', 'wd_porcelain'), joint=p['metal'], kind='under', phase=0 if s > 0 else 0.5, seg=6)
        arm(b, s, (s * 0.21, 0, 1.3), (s * 0.27, -0.16, 1.1), (s * 0.09, -0.4, 1.2), 'wd_porcelain', 0.04, 'wd_porcelain', p['metal'])
    clap = {'fore_l': cyc(1.0, 16, lambda q: (0, 0, 16 * sn(q * 3))), 'fore_r': cyc(1.0, 16, lambda q: (0, 0, -16 * sn(q * 3))),
            'head': cyc(1.0, 8, lambda q: (0, 5 * sn(q), 0))}
    grab = {'arm_l': K((0, Z3), (0.12, (20, 0, 20)), (0.24, (-45, 0, -12)), (0.45, Z3)), 'arm_r': K((0, Z3), (0.12, (20, 0, -20)), (0.24, (-45, 0, 12)), (0.45, Z3)),
            'body': K((0, Z3), (0.12, (-6, 0, 0)), (0.24, (16, 0, 0)), (0.45, Z3))}
    sit = dict(clap)
    for s in 'lr':
        sit['leg_%s_a' % s] = cyc(1.0, 4, lambda q: (-80, 0, 0))
        sit['leg_%s_b' % s] = cyc(1.0, 4, lambda q: (78, 0, 0))
    sit['body'] = cyc(1.0, 4, lambda q: (-4, 0, 0))
    return b.finish(idle=1.0, walk=0.5, bob=0.03, swing=36, lift=26, attack=grab, attack_len=0.45, die='drop', drop=0.62, die_len=0.6, lean=10,
                    idle_extra=clap, more={'sit-loop': (1.0, sit)})


def heliotrope():
    """A heliotrope: a sunflower three metres tall in a gilt urn, its disc a face of glowing seed, that turned to follow the sun
    and was taught to follow the neighbours."""
    mats()
    p = W.PAL['sun']
    b = Build('wd_heliotrope')
    b.bone('body', (0, 0, 0), (0, 0, 0.7))
    m = b.on('body')
    m.lathe([(0.3, 0), (0.24, 0.12), (0.5, 0.55), (0.55, 0.75), (0.45, 0.78)], mat=p['metal'], seg=16)
    m.ring(0.5, 0.05, at=(0, 0, 0.7), mat=p['dado'], seg=18, tseg=5)
    names = b.chain('stem', [(0, 0, 0.7), (0.1, 0.05, 1.3), (-0.04, 0.02, 1.9), (0, -0.05, 2.4)], 0.07, 'wd_leaf', sway=5)
    b.bone('head', (0, -0.05, 2.4), (0, -0.1, 3.0), names[-1])
    for k, (z, a) in enumerate(((1.1, 30), (1.4, 200), (1.75, 100))):
        m = b.on(names[min(k, 2)])
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.ball(0.3, at=(0.32 * c, 0.32 * s, z), mat='wd_grass2', seg=8, scale=(1, 0.6, 0.12), rot=(0, -15, a))
    m = b.on('head')
    for ring, (n, r, mat) in enumerate(((16, 0.62, 'wd_petal_y'), (12, 0.52, 'wd_apricot'))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring) / n
            m.ball(0.26, at=(r * math.cos(a), -0.12 - 0.05 * ring, 2.5 + r * math.sin(a)), mat=mat, seg=7, scale=(1, 0.16, 0.42), rot=(0, -math.degrees(a), 0))
    m.cyl(0.42, 0.16, at=(0, -0.17, 2.5), rot=(90, 0, 0), mat='wd_bark', seg=20)
    m.cyl(0.28, 0.2, at=(0, -0.2, 2.5), rot=(90, 0, 0), mat=p['glow'], seg=16)
    m.cyl(0.1, 0.3, at=(0, -0.24, 2.5), rot=(90, 0, 0), mat=p['metal'], seg=10)
    spit = {'head': K((0, Z3, Z3), (0.25, (-18, 0, 0), (0, 0.1, 0)), (0.33, (12, 0, 0), (0, -0.12, 0)), (0.6, Z3, Z3))}
    return b.finish(idle=3.6, walk=1.0, bob=0, attack=spit, attack_len=0.6, die='sink', drop=0.0, die_len=1.1,
                    idle_extra={'body': cyc(3.6, 4, lambda q: Z3), 'head': cyc(3.6, 8, lambda q: (4 * sn(q), 5 * sn(q, 0.25), 0))},
                    die_extra={'body': K((0, Z3), (1.1, Z3)), names[1]: K((0, Z3), (0.6, (45, 0, 10)), (1.1, (55, 0, 10))), 'head': K((0, Z3), (0.7, (50, 0, 0)), (1.1, (70, 0, 0)))})


def moth():
    """A moth of the Moon house: a body of blue plush, feather horns, four wings a metre and a half across like leaded glass, an
    eye of light on each."""
    mats()
    p = W.PAL['moon']
    b = Build('wd_moth')
    b.bone('body', (0, 0.3, 0), (0, -0.3, 0))
    m = b.on('body')
    m.ball(0.17, at=(0, 0.05, 0), mat=p['cloth'], seg=10, scale=(1, 1.7, 1))
    m.ball(0.14, at=(0, -0.28, 0.05), mat='wd_porcelain', seg=9)
    for s in (-1, 1):
        m.ball(0.06, at=(s * 0.09, -0.37, 0.08), mat=p['glow'], seg=8)
        m.tube([(s * 0.05, -0.35, 0.16), (s * 0.18, -0.5, 0.3), (s * 0.32, -0.5, 0.36)], 0.018, mat=p['metal'], seg=5)
        n = 'l' if s > 0 else 'r'
        b.bone('wing_' + n, (s * 0.1, -0.05, 0.05), (s * 0.9, -0.15, 0.05), 'body')
        b.bone('hind_' + n, (s * 0.1, 0.12, 0.03), (s * 0.6, 0.45, 0.03), 'body')
        for bone, pts, ex, ey in (('wing_', [(0.08, -0.12), (0.55, -0.5), (0.98, -0.42), (0.9, -0.08), (0.5, 0.12), (0.08, 0.05)], 0.68, -0.25),
                                  ('hind_', [(0.08, 0.02), (0.52, 0.1), (0.68, 0.42), (0.42, 0.66), (0.08, 0.3)], 0.42, 0.35)):
            m = b.on(bone + n)
            q = [(s * x, y) for x, y in pts]
            m.prism(q if s > 0 else q[::-1], 0.02, at=(0, 0, 0.04), mat=p['wall2'])
            inner = [(s * (ex + (x - ex) * 0.78), ey + (y - ey) * 0.78) for x, y in pts]
            m.prism(inner if s > 0 else inner[::-1], 0.035, at=(0, 0, 0.033), mat=p['dado'])
            m.cyl(0.11, 0.045, at=(s * ex, ey, 0.05), mat='wd_glow_star', seg=12)
            m = b.on('body')
    L = 0.32
    flap = {'wing_l': cyc(L, 8, lambda q: (0, -38 * sn(q), 0)), 'wing_r': cyc(L, 8, lambda q: (0, 38 * sn(q), 0)),
            'hind_l': cyc(L, 8, lambda q: (0, -28 * sn(q, -0.12), 0)), 'hind_r': cyc(L, 8, lambda q: (0, 28 * sn(q, -0.12), 0))}
    fold = {'wing_l': K((0, Z3), (0.6, (0, -70, 0))), 'wing_r': K((0, Z3), (0.6, (0, 70, 0)))}
    return b.finish(idle=L, walk=L, bob=0.05, attack_len=0.4, die='roll', drop=0.0, die_len=0.6, idle_extra=flap, walk_extra=flap, die_extra=fold)


def regards_sun():
    """The Sun's Regards, 3.9 m: a strongman, round, gold all over, a sun with a whole mane of rays for a head, his master's
    portrait on his chest (it is also a sun), fists like cauldrons."""
    mats()
    p = W.PAL['sun']
    b = Build('wd_regards_sun')
    b.bone('body', (0, 0, 1.3), (0, 0, 2.5))
    b.bone('head', (0, 0, 2.75), (0, 0, 3.8), 'body')
    m = b.on('body')
    m.ball(1.0, at=(0, 0, 1.95), mat=p['metal'], seg=22, scale=(1.05, 0.9, 1.0))
    m.ring(0.99, 0.09, at=(0, 0, 1.5), mat=p['dado'], seg=26, tseg=6)
    m.cyl(0.4, 0.12, at=(0, -0.87, 2.05), rot=(90, 0, 0), mat=p['dado'], seg=20)
    m.cyl(0.28, 0.16, at=(0, -0.88, 2.05), rot=(90, 0, 0), mat=p['glow'], seg=18)
    for s in (-1, 1):
        m.ball(0.42, at=(s * 0.98, 0, 2.5), mat=p['wall2'], seg=12)
        for k in range(5):
            m.cyl(0.07, 0.3, at=(s * (0.98 + 0.3 * math.cos(math.radians(k * 45 - 0))), 0.38 * math.cos(math.radians(k * 45)), 2.8), r2=0, mat=p['metal'], seg=5)
    m = b.on('head')
    sun_head(m, 3.12, 0.46, p, n=18, y=-0.1)
    for s in (-1, 1):
        n = 'l' if s > 0 else 'r'
        arm(b, s, (s * 1.12, 0, 2.45), (s * 1.6, 0.1, 1.75), (s * 1.45, -0.45, 1.15), p['wall2'], 0.2, p['metal'], p['metal'])
        m = b.on('fore_' + n)
        m.ball(0.44, at=(s * 1.45, -0.5, 1.05), mat=p['metal'], seg=14)
        m.ring(0.32, 0.07, at=(s * 1.48, -0.3, 1.35), rot=(35, 0, 0), mat=p['dado'], seg=16, tseg=5)
        b.leg('leg_' + n, (s * 0.45, 0, 1.15), (s * 0.55, -0.12, 0.6), (s * 0.55, 0, 0.0), r=(0.25, 0.22), mats=(p['wall2'], p['metal']), joint=p['metal'],
              kind='under', phase=0 if s > 0 else 0.5, pad=0.34, seg=10)
    slam = {'arm_l': K((0, Z3), (0.45, (-150, 0, 0)), (0.62, (-20, 0, 0)), (1.0, Z3)), 'arm_r': K((0, Z3), (0.45, (-150, 0, 0)), (0.62, (-20, 0, 0)), (1.0, Z3)),
            'body': K((0, Z3), (0.45, (-14, 0, 0)), (0.62, (26, 0, 0)), (1.0, Z3))}
    flex = {'arm_l': K((0, Z3), (0.5, (-20, -50, 0)), (1.3, (-20, -50, 0)), (1.6, Z3)), 'arm_r': K((0, Z3), (0.5, (-20, 50, 0)), (1.3, (-20, 50, 0)), (1.6, Z3)),
            'fore_l': K((0, Z3), (0.5, (-90, -60, 0)), (1.3, (-90, -60, 0)), (1.6, Z3)), 'fore_r': K((0, Z3), (0.5, (-90, 60, 0)), (1.3, (-90, 60, 0)), (1.6, Z3)),
            'head': K((0, Z3), (0.5, (-15, 0, 0)), (1.3, (-15, 0, 0)), (1.6, Z3))}
    return b.finish(idle=2.2, walk=1.1, bob=0.06, swing=26, lift=20, attack=slam, attack_len=1.0, die='drop', drop=0.7, die_len=1.6, lean=4,
                    walk_extra={'arm_l': cyc(1.1, 8, lambda q: (22 * sn(q), 0, 0)), 'arm_r': cyc(1.1, 8, lambda q: (-22 * sn(q), 0, 0))},
                    more={'beam': (1.6, flex)})


def regards_moon():
    """The Moon's Regards, 4.2 m: a bishop in a bell of night velvet that does not walk but glides, four long silver arms, a great
    crescent for a mitre, three small moons always going round it."""
    mats()
    p = W.PAL['moon']
    b = Build('wd_regards_moon')
    b.bone('body', (0, 0, 0.2), (0, 0, 2.4))
    b.bone('head', (0, 0, 2.75), (0, 0, 4.0), 'body')
    b.bone('moons', (0, 0, 2.0), (0, 0, 2.6), 'body')
    m = b.on('body')
    m.lathe([(1.05, 0.12), (0.9, 0.5), (0.52, 1.5), (0.4, 2.1), (0.52, 2.5), (0.16, 2.78)], mat=p['cloth'], seg=20)
    m.ring(1.02, 0.07, at=(0, 0, 0.18), mat=p['metal'], seg=28, tseg=5)
    m.box((0.36, 0.06, 1.9), at=(0, -0.68, 1.2), rot=(-14, 0, 0), mat=p['metal'], bevel=0.02)
    for k in range(4):
        m.push(T(0, -0.93 + 0.115 * k, 0.45 + k * 0.46))
        W.star(m, 0, 0, 0.17, 0, 'wd_glow_star')
        m.pop()
    m = b.on('head')
    m.ball(0.24, at=(0, 0, 2.98), mat='wd_porcelain', seg=12, scale=(0.85, 0.95, 1.25))
    for s in (-1, 1):
        m.ball(0.035, at=(s * 0.08, -0.2, 3.02), mat=p['glow'], seg=6)
    m.push(T(0, 0.12, 3.6) @ R(0, -90, 0))
    W.crescent(m, 0, 0, 0.75, 0, p['metal'], thick=0.16, full=0.42)
    m.pop()
    m = b.on('moons')
    for k in range(3):
        a = 2 * math.pi * k / 3
        m.ball(0.24, at=(1.65 * math.cos(a), 1.65 * math.sin(a), 2.1 + 0.25 * k), mat=p['glow'], seg=12)
        m.ring(0.34, 0.025, at=(1.65 * math.cos(a), 1.65 * math.sin(a), 2.1 + 0.25 * k), rot=(30 * k, 20, 0), mat=p['metal'], seg=16, tseg=4)
    for s in (-1, 1):
        n = 'l' if s > 0 else 'r'
        arm(b, s, (s * 0.5, 0, 2.45), (s * 1.0, 0.05, 2.0), (s * 0.95, -0.6, 2.2), p['metal'], 0.075, 'wd_porcelain', p['wall2'])
        b.bone('low_' + n, (s * 0.45, 0, 2.1), (s * 0.4, -0.6, 1.6), 'body')
        m = b.on('low_' + n)
        m.tube([(s * 0.45, 0, 2.1), (s * 0.85, -0.2, 1.65), (s * 0.12, -0.62, 1.75)], 0.06, mat=p['metal'], seg=7)
        m.ball(0.1, at=(s * 0.12, -0.62, 1.75), mat='wd_porcelain', seg=8)
    spin = {'moons': [(3.0 * k / 6, (0, 0, 60 * k)) for k in range(7)]}
    cast = {'arm_l': K((0, Z3), (0.45, (-55, 0, 25)), (0.6, (10, 0, -10)), (1.0, Z3)), 'arm_r': K((0, Z3), (0.45, (-55, 0, -25)), (0.6, (10, 0, 10)), (1.0, Z3)),
            'body': K((0, Z3), (0.45, (-10, 0, 0)), (0.6, (12, 0, 0)), (1.0, Z3)), 'moons': K((0, Z3), (0.5, (0, 0, 90)), (1.0, (0, 0, 179)))}
    return b.finish(idle=3.0, walk=3.0, bob=0.08, attack=cast, attack_len=1.0, die='drop', drop=0.1, die_len=1.6, idle_extra=spin,
                    walk_extra=dict(spin, body=cyc(3.0, 8, lambda q: (7, 0, 3 * sn(q)))), die_extra={'body': K((0, Z3, Z3), (0.8, (10, 0, 5), (0, 0, -0.6)), (1.6, (60, 0, 10), (0, 0, -0.2)))})


ACTORS_WONDERS = {'wd_heliotrope': heliotrope, 'wd_moth': moth, 'wd_regards_sun': regards_sun, 'wd_regards_moon': regards_moon}
for _h in ('sun', 'moon'):
    ACTORS_WONDERS['wd_footman_' + _h] = lambda h=_h: footman(h)
    ACTORS_WONDERS['wd_admirer_' + _h] = lambda h=_h: admirer(h)
