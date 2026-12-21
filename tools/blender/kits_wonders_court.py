"""kits_wonders_court.py - the Wonders kit's garden: the fence between the two houses as it grew (a picket fence, a hedge,
a brick wall, a battlement, and at last the thing it became), the rival statues that grew with it (a garden gnome to an
eight-metre colossus, each house's facing the other's), the tree that stood on the line before there was one, and
what is seen out over the edge: other people's islands, the clouds, a Dome.

A fence section is 4 m long, along x, centred on its cell; put facing east it runs north to south. A piece faces -Y.
"""
import math
import random
from mz import Mesh, T, R
import kits_wonders as W

P2 = ('sun', 'moon')


def done(m, name, solid=None, **meta):
    d = dict(type='prop', name=name, **meta)
    if solid:
        d['solid'] = solid
    return dict(objects=[m.to_object()], meta=d)


def lamp(at, energy, rng, color):
    return dict(at=at, energy=energy, range=rng, color=color)


# ---------------------------------------------------------------- the fence, as it grew
def fence_1():
    """Where it began: a white picket fence, waist high, with a gate in it, latched on both sides."""
    m = Mesh('wd_fence_1')
    for z in (0.35, 0.8):
        m.box((4.0, 0.05, 0.09), at=(0, 0, z), mat='wd_white')
    for k in range(16):
        x = -1.87 + k * 0.25
        m.prism([(-0.05, 0), (0.05, 0), (0.05, 0.95), (0, 1.08), (-0.05, 0.95)], 0.03, at=(x, -0.03, 0.04), rot=(90, 0, 0), mat='wd_white')
    for x in (-0.65, 0.65):
        m.box((0.12, 0.12, 1.2), at=(x, 0, 0.6), mat='wd_white', bevel=0.01)
        m.ball(0.08, at=(x, 0, 1.25), mat='wd_white', seg=8)
    for s, mat in ((-1, 'wd_gold'), (1, 'wd_silver')):
        m.box((0.18, 0.04, 0.05), at=(0.55, s * 0.08, 0.8), mat=mat)
    return done(m, 'Picket Fence', (4.0, 1.1, 0.25))


def fence_2():
    """Then a hedge, higher than a head, and clipped along its top, by whichever of them it was, into two hands with their
    thumbs to two noses."""
    m = Mesh('wd_fence_2')
    m.box((4.0, 0.9, 2.1), at=(0, 0, 1.05), mat='wd_leaf', bevel=0.12)
    rnd = random.Random(5)
    for k in range(40):
        m.ball(rnd.uniform(0.12, 0.2), at=(rnd.uniform(-1.9, 1.9), rnd.choice((-0.42, 0.42)), rnd.uniform(0.2, 2.0)),
               mat='wd_leaf' if k % 4 else 'wd_grass2', seg=6)
    for s in (-1, 1):
        m.push(T(s * 1.0, 0, 2.1))
        m.ball(0.3, at=(0, 0, 0.15), mat='wd_leaf', seg=9, scale=(1, 0.8, 0.9))
        for k in range(4):
            a = math.radians(60 + k * 20)
            m.tube([(0, 0, 0.2), (0.55 * math.cos(a) * s, 0, 0.25 + 0.55 * math.sin(a))], 0.075, mat='wd_leaf', seg=6)
        m.tube([(0, 0, 0.2), (0.42 * s, 0, 0.26)], 0.08, mat='wd_leaf', seg=6)
        m.pop()
    return done(m, 'Hedge', (4.0, 2.2, 1.0))


def fence_3():
    """Then a brick wall, a coping of broken bottles set in it, gold glass on one side, blue on the other."""
    m = Mesh('wd_fence_3')
    m.box((4.0, 0.45, 2.9), at=(0, 0, 1.45), mat='wd_brick')
    for j in range(9):
        m.box((4.0, 0.47, 0.025), at=(0, 0, 0.3 + j * 0.3), mat='wd_pale')
    m.box((4.0, 0.62, 0.14), at=(0, 0, 2.95), mat='wd_pale', bevel=0.03)
    for x in (-1.85, 1.85):
        m.box((0.35, 0.62, 2.95), at=(x, 0, 1.47), mat='wd_brick')
    rnd = random.Random(2)
    for k in range(18):
        x = -1.85 + k * 0.218
        for s, mat in ((-1, 'wd_glow_sun'), (1, 'wd_glow_moon')):
            m.cyl(0.05, rnd.uniform(0.15, 0.32), at=(x, s * 0.15, 3.12), rot=(rnd.uniform(-14, 14), rnd.uniform(-14, 14), 0), r2=0.004,
                  mat=mat, seg=4)
    return done(m, 'Brick Wall', (4.0, 3.2, 0.7))


def fence_4():
    """Then a battlement: merlons, arrow slits, and a small cannon through it each way."""
    m = Mesh('wd_fence_4')
    for s, mat in ((-1, 'wd_cream'), (1, 'wd_indigo')):
        m.box((4.0, 0.6, 4.4), at=(0, s * 0.3, 2.2), mat=mat)
        for k in range(4):
            m.box((0.6, 0.35, 0.8), at=(-1.5 + k * 1.0, s * 0.42, 4.75), mat=mat, bevel=0.03)
            m.box((0.12, 0.05, 0.7), at=(-1.5 + k * 1.0, s * 0.61, 3.3), mat='wd_ink')
        met = 'wd_gold' if s < 0 else 'wd_silver'
        m.box((4.0, 0.1, 0.14), at=(0, s * 0.62, 4.2), mat=met)
        m.cyl(0.2, 0.9, at=(0, s * 0.85, 1.7), rot=(90, 0, 0), mat=met, seg=12)
        m.ring(0.21, 0.05, at=(0, s * 1.3, 1.7), rot=(90, 0, 0), mat=met, seg=12, tseg=5)
        m.cyl(0.13, 0.05, at=(0, s * 1.29, 1.7), rot=(90, 0, 0), mat='wd_ink', seg=10)
    return done(m, 'Battlement', (4.0, 5.1, 1.3))


def fence_5():
    """And what it is now: a gold cliff back to back with a silver one, seven metres high, bristling, a loud-hailer through it
    each way."""
    m = Mesh('wd_fence_5')
    for s, met, gl, wall in ((-1, 'wd_gold', 'wd_glow_sun', 'wd_coral'), (1, 'wd_silver', 'wd_glow_moon', 'wd_teal')):
        m.box((4.0, 0.7, 6.4), at=(0, s * 0.35, 3.2), mat=wall)
        for k in range(5):
            x = -1.6 + k * 0.8
            h = 6.6 + 0.9 * (k % 2)
            m.box((0.42, 0.16, h), at=(x, s * 0.76, h / 2), mat=met, bevel=0.02)
            m.cyl(0.2, 1.1, at=(x, s * 0.6, h + 0.5), r2=0.0, mat=met, seg=6)
            m.box((0.07, 0.04, h - 1.2), at=(x, s * 0.86, h / 2), mat=gl)
        m.cyl(0.18, 0.8, at=(0.4, s * 1.15, 3.4), rot=(s * 90, 0, 0), r2=0.5, mat=met, seg=14)
    return done(m, 'The Fence', (4.0, 7.4, 1.7))


def hedge():
    """A low clipped hedge, chest high, a ball at each end: something to be behind."""
    m = Mesh('wd_hedge')
    m.box((3.7, 0.95, 1.15), at=(0, 0, 0.58), mat='wd_leaf', bevel=0.1)
    rnd = random.Random(9)
    for k in range(26):
        m.ball(rnd.uniform(0.1, 0.17), at=(rnd.uniform(-1.7, 1.7), rnd.choice((-0.45, 0.45)), rnd.uniform(0.15, 1.1)),
               mat='wd_grass2' if k % 3 == 0 else 'wd_leaf', seg=6)
    for k in range(9):
        m.ball(0.06, at=(-1.6 + k * 0.4, (-1) ** k * 0.5, 0.45 + 0.13 * (k % 5)), mat='wd_blossom', seg=5)
    for s in (-1, 1):
        m.ball(0.42, at=(s * 1.55, 0, 1.4), mat='wd_leaf', seg=11)
    return done(m, 'Clipped Hedge', (3.7, 1.25, 1.0))


# ---------------------------------------------------------------- the rivals: four sizes of one quarrel
def rival(house, n):
    """A statue of the house's owner, faceless, a sun or a crescent for a halo, one arm flung out at the neighbour's.
    n = 1: a garden gnome with a rod, minding its own business; 2: a man's height; 3: four metres; 4: eight and a half."""
    p = W.PAL[house]
    m = Mesh('wd_rival_%s_%d' % (house, n))
    if n == 1:
        m.cyl(0.2, 0.3, at=(0, 0, 0.17), r2=0.15, mat=p['dado'], seg=10)
        m.ball(0.14, at=(0, 0, 0.42), mat='wd_porcelain', seg=10)
        m.ball(0.12, at=(0, -0.05, 0.36), mat='wd_white', seg=8, scale=(1, 0.7, 1.2))
        m.cyl(0.14, 0.32, at=(0, 0, 0.64), r2=0.0, mat=p['metal'], seg=10)
        m.tube([(0.15, -0.05, 0.25), (0.3, -0.45, 0.62), (0.32, -0.62, 0.6)], 0.012, mat='wd_oak', seg=5)
        return done(m, 'Garden Gnome', (0.4, 0.8, 0.4))
    k = {2: 1.0, 3: 2.3, 4: 4.6}[n]
    m.push(T(0, 0, 0) @ R(0, 0, 0))
    plinth = 0.35 * k if n < 4 else 0.9
    m.box((0.95 * k if n < 4 else 3.0, 0.95 * k if n < 4 else 3.0, plinth), at=(0, 0, plinth / 2), mat=p['wall2'], bevel=0.04)
    m.box((0.8 * k if n < 4 else 2.7, 0.8 * k if n < 4 else 2.7, 0.06 * k), at=(0, 0, plinth), mat=p['metal'])
    m.lathe([(0.3 * k, plinth), (0.34 * k, plinth + 0.1 * k), (0.2 * k, plinth + 0.7 * k), (0.17 * k, plinth + 0.85 * k),
             (0.25 * k, plinth + 1.18 * k), (0.2 * k, plinth + 1.32 * k), (0.07 * k, plinth + 1.38 * k)], mat=p['metal'], seg=14)
    top = plinth + 1.52 * k
    m.ball(0.13 * k, at=(0, 0, top), mat=p['metal'], seg=12, scale=(1, 1, 1.2))
    m.tube([(0.2 * k, 0, plinth + 1.24 * k), (0.32 * k, -0.3 * k, plinth + 1.3 * k), (0.28 * k, -0.68 * k, plinth + 1.42 * k)], 0.055 * k,
           mat=p['metal'], seg=8)
    m.tube([(0.28 * k, -0.68 * k, plinth + 1.42 * k), (0.27 * k, -0.86 * k, plinth + 1.44 * k)], 0.02 * k, mat=p['metal'], seg=6)
    m.tube([(-0.2 * k, 0, plinth + 1.24 * k), (-0.42 * k, -0.02 * k, plinth + 1.0 * k), (-0.22 * k, -0.12 * k, plinth + 0.84 * k)], 0.055 * k,
           mat=p['metal'], seg=8)
    m.push(T(0, 0.14 * k, top))
    if house == 'sun':
        for j in range(12):
            a = math.pi * j / 6
            m.cyl(0.035 * k, 0.24 * k, at=(0.33 * k * math.cos(a), 0, 0.33 * k * math.sin(a)), rot=(0, 90 - math.degrees(a), 0), r2=0.0,
                  mat=p['glow'], seg=5)
        m.ring(0.2 * k, 0.02 * k, rot=(90, 0, 0), mat=p['glow'], seg=20, tseg=5)
    else:
        m.push(T(0, 0.02 * k, 0))
        W.crescent(m, 0.08 * k, 0, 0.4 * k, 0.0, p['glow'], thick=0.05 * k, full=0.35)
        m.pop()
    m.pop()
    m.pop()
    side = {2: 0.95, 3: 2.2, 4: 3.0}[n]
    return done(m, {2: 'Portrait Statue', 3: 'Larger Statue', 4: 'Much Larger Statue'}[n], (side, plinth + 1.6 * k, side),
                **({} if n < 3 else dict(light=lamp((0, -0.3 * k, top), 1.2, 4 + 2 * k, p['light']))))


# ---------------------------------------------------------------- planting
def apple_tree():
    """The old tree on the property line, in blossom. Half its apples are gold and half are silver; they were not always. A
    swing hangs from it with a seat wide enough for two."""
    m = Mesh('wd_apple_tree')
    m.tube([(0, 0, 0), (0.1, 0.05, 1.2), (-0.05, 0, 2.3), (0.1, 0.1, 3.2)], lambda t: 0.42 - 0.2 * t, mat='wd_bark', seg=9)
    rnd = random.Random(11)
    for a in (20, 95, 170, 250, 320):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube([(0, 0, 2.4), (1.1 * c, 1.1 * s, 3.4), (2.1 * c, 2.1 * s, 3.9)], lambda t: 0.17 - 0.1 * t, mat='wd_bark', seg=6)
        m.ball(1.15, at=(2.0 * c, 2.0 * s, 4.4), mat='wd_blossom', seg=10, scale=(1, 1, 0.75))
    m.ball(1.6, at=(0, 0, 5.0), mat='wd_blossom', seg=12, scale=(1, 1, 0.75))
    m.ball(1.0, at=(0.7, -0.6, 5.7), mat='wd_petal_w', seg=9, scale=(1, 1, 0.7))
    for k in range(14):
        a = math.radians(k * 25.7)
        r = rnd.uniform(1.8, 2.9)
        x = r * math.cos(a)
        m.ball(0.11, at=(x, r * math.sin(a), rnd.uniform(3.35, 3.8)), mat='wd_gold' if x < 0 else 'wd_silver', seg=8)
    for x in (-0.55, 0.55):
        m.cyl(0.015, 2.9, at=(x, -1.75, 2.0), mat='wd_oak', seg=5)
    m.box((1.3, 0.35, 0.05), at=(0, -1.75, 0.55), mat='wd_oak', bevel=0.01)
    return done(m, 'Apple Tree', (0.8, 3.0, 0.8))


def topiary(house):
    """A clipped tree in a tub: an orange tree with its fruit, or a silver willow dripping light."""
    p = W.PAL[house]
    m = Mesh('wd_topiary_' + house)
    m.lathe([(0.28, 0), (0.42, 0.55), (0.46, 0.6), (0.4, 0.62)], mat=p['dado'], seg=12)
    m.ring(0.43, 0.035, at=(0, 0, 0.55), mat=p['metal'], seg=16, tseg=5)
    m.cyl(0.05, 1.0, at=(0, 0, 1.1), mat='wd_bark', seg=7)
    if house == 'sun':
        m.ball(0.62, at=(0, 0, 1.95), mat='wd_leaf', seg=12)
        for k in range(11):
            a, b = math.radians(k * 137.5), math.radians(-50 + k * 11)
            m.ball(0.09, at=(0.6 * math.cos(a) * math.cos(b), 0.6 * math.sin(a) * math.cos(b), 1.95 + 0.6 * math.sin(b)), mat='wd_apricot', seg=7)
    else:
        m.ball(0.4, at=(0, 0, 1.8), mat='wd_lilac', seg=10, scale=(1, 1, 0.6))
        for k in range(12):
            a = math.pi * k / 6
            c, s = math.cos(a), math.sin(a)
            m.tube([(0.2 * c, 0.2 * s, 1.95), (0.55 * c, 0.55 * s, 1.75), (0.66 * c, 0.66 * s, 1.0 + 0.2 * (k % 3))], 0.018, mat=p['metal'], seg=4)
            m.ball(0.045, at=(0.66 * c, 0.66 * s, 0.97 + 0.2 * (k % 3)), mat='wd_glow_star', seg=6)
    return done(m, 'Orange Tree' if house == 'sun' else 'Weeping Moon-Willow', (0.9, 1.5, 0.9))


def flowerbed():
    """A long bed of tulips in a stone kerb, two rows: they have been planted alternately, gold and white, by two people."""
    m = Mesh('wd_flowerbed')
    m.box((3.4, 1.0, 0.32), at=(0, 0, 0.16), mat='wd_pale', bevel=0.05)
    m.box((3.15, 0.76, 0.05), at=(0, 0, 0.32), mat='wd_bark')
    for k in range(18):
        x, y = -1.45 + (k // 2) * 0.36, -0.18 + 0.36 * (k % 2)
        m.cyl(0.014, 0.4, at=(x, y, 0.52), mat='wd_leaf', seg=4)
        m.ball(0.075, at=(x, y, 0.75), mat='wd_petal_y' if (k // 2 + k) % 2 else 'wd_petal_w', seg=7, scale=(1, 1, 1.35))
    return done(m, 'Flowerbed', (3.4, 0.6, 1.0))


def lantern(house):
    """A lamp post: a small sun in a gold cage, or a moon hung from a silver crook."""
    p = W.PAL[house]
    m = Mesh('wd_lantern_' + house)
    m.lathe([(0.24, 0), (0.18, 0.2), (0.06, 0.35), (0.05, 2.6)], mat=p['metal'], seg=10)
    if house == 'sun':
        m.ball(0.24, at=(0, 0, 2.95), mat=p['glow'], seg=12)
        for k in range(6):
            a = math.pi * k / 3
            m.tube([(0.05, 0, 2.55), (0.36, 0, 2.95), (0.0, 0, 3.4)] if k == 0 else
                   [(0.05 * math.cos(a), 0.05 * math.sin(a), 2.55), (0.36 * math.cos(a), 0.36 * math.sin(a), 2.95), (0, 0, 3.4)],
                   0.018, mat=p['metal'], seg=5)
    else:
        m.tube([(0, 0, 2.6), (0, 0, 3.0), (0, -0.25, 3.3), (0, -0.55, 3.2)], 0.04, mat=p['metal'], seg=7)
        m.ball(0.24, at=(0, -0.55, 2.8), mat=p['glow'], seg=12)
        m.cyl(0.01, 0.2, at=(0, -0.55, 3.1), mat=p['metal'], seg=4)
    return done(m, 'Lamp', (0.45, 2.6, 0.45), light=lamp((0, 0 if house == 'sun' else -0.55, 2.9), 2.4, 11, p['light']))


def bench():
    m = Mesh('wd_bench')
    for x in (-0.75, 0.75):
        m.box((0.08, 0.5, 0.42), at=(x, 0, 0.21), mat='wd_iron')
        m.box((0.08, 0.06, 0.5), at=(x, 0.24, 0.65), rot=(-10, 0, 0), mat='wd_iron')
    for k in range(4):
        m.box((1.8, 0.11, 0.04), at=(0, -0.2 + k * 0.13, 0.44), mat='wd_oak')
    for k in range(3):
        m.box((1.8, 0.03, 0.1), at=(0, 0.25 + k * 0.02, 0.6 + k * 0.13), mat='wd_oak')
    m.box((0.62, 0.42, 0.012), at=(-0.42, 0, 0.468), mat='wd_honey')          # two places worn in it, side by side
    m.box((0.62, 0.42, 0.012), at=(0.42, 0, 0.468), mat='wd_honey')
    return done(m, 'Garden Bench', (1.8, 0.9, 0.6))


# ---------------------------------------------------------------- out over the edge
def island(kind):
    """Somebody else's floating island, some way off: turf on a hanging root of rock, a house on it to its owner's taste, a
    stream falling off its edge. Seen only, never reached."""
    m = Mesh('wd_island_' + kind)
    m.lathe([(0.3, -9), (1.6, -6.5), (3.4, -3.4), (6.4, -1.0), (7.0, 0)], mat='wd_rock', seg=11, smooth=False)
    m.cyl(7.05, 0.5, at=(0, 0, 0.2), mat='wd_grass', seg=11)
    rnd = random.Random(kind)
    for k in range(5):
        a = rnd.uniform(0, 6.28)
        m.ball(rnd.uniform(0.7, 1.2), at=(5 * math.cos(a), 5 * math.sin(a), 1.4), mat='wd_blossom' if k % 2 else 'wd_leaf', seg=7)
    if kind == 'a':                                            # a candy-striped tower with an onion top
        for k in range(8):
            m.cyl(1.7 - k * 0.09, 1.2, at=(0, 0, 1.0 + k * 1.2), mat='wd_white' if k % 2 else 'wd_coral', seg=14)
        m.lathe([(1.2, 10.1), (1.9, 11.2), (1.5, 12.3), (0.3, 13.6), (0.0, 15.0)], mat='wd_gold', seg=14)
    elif kind == 'b':                                          # a teapot, four storeys high, still pouring
        m.lathe([(1.5, 0.4), (3.0, 2.0), (3.1, 3.6), (1.9, 5.2), (0.6, 5.6)], mat='wd_porcelain', seg=16)
        m.ball(0.5, at=(0, 0, 6.0), mat='wd_teal', seg=8)
        m.tube([(2.6, 0, 2.6), (4.2, 0, 3.4), (4.8, 0, 5.0)], lambda t: 0.6 - 0.3 * t, mat='wd_porcelain', seg=9)
        m.tube([(-2.7, 0, 4.2), (-4.3, 0, 4.0), (-4.2, 0, 2.2), (-2.7, 0, 1.8)], 0.25, mat='wd_porcelain', seg=8)
        m.tube([(4.9, 0, 5.0), (6.3, 0, 4.0), (7.6, 0, -4), (7.8, 0, -13)], 0.24, mat='wd_glow_moon', seg=6)
    else:                                                      # a ring of columns round nothing
        for k in range(10):
            a = math.pi * k / 5
            m.cyl(0.35, 6, at=(4.4 * math.cos(a), 4.4 * math.sin(a), 3.2), mat='wd_cream', seg=8)
        m.ring(4.4, 0.5, at=(0, 0, 6.4), mat='wd_cream', seg=24, tseg=6)
        m.ball(1.3, at=(0, 0, 7.8), mat='wd_glow_sun', seg=12)
    if kind != 'b':
        m.tube([(5.5, -3, 0.5), (7.0, -4, 0.2), (7.4, -4.2, -5), (7.4, -4.2, -12)], 0.3, mat='wd_glow_moon', seg=6)
    return done(m, 'Somebody Else\'s Island')


def cloud():
    m = Mesh('wd_cloud')
    for x, y, z, r in ((0, 0, 0, 4), (4, 1, -0.6, 3), (-4.4, 0, -0.8, 3.2), (7, 0, -1.2, 2), (-7.5, 1, -1.3, 2.1), (1.5, -1.5, 1.6, 2.8)):
        m.ball(r, at=(x, y, z), mat='wd_cloud', seg=12, scale=(1, 0.8, 0.55))
    return done(m, 'Cloud')


def dome():
    """A Have Dome on the horizon, dark."""
    m = Mesh('wd_dome')
    m.lathe([(60, 0), (59, 14), (52, 30), (38, 45), (18, 54), (0.01, 57)], mat='wd_dusk', seg=28)
    for k in range(3):
        m.ring((59, 50, 34)[k], 0.8, at=(0, 0, (14, 32, 47)[k]), mat='wd_ink', seg=40, tseg=5)
    return done(m, 'The Dome')


PROPS = {'wd_hedge': hedge, 'wd_fence_1': fence_1, 'wd_fence_2': fence_2, 'wd_fence_3': fence_3, 'wd_fence_4': fence_4, 'wd_fence_5': fence_5,
         'wd_apple_tree': apple_tree, 'wd_flowerbed': flowerbed, 'wd_bench': bench, 'wd_cloud': cloud, 'wd_dome': dome}
for _k in 'abc':
    PROPS['wd_island_' + _k] = lambda k=_k: island(k)
for _h in P2:
    PROPS['wd_topiary_' + _h] = lambda h=_h: topiary(h)
    PROPS['wd_lantern_' + _h] = lambda h=_h: lantern(h)
    for _n in (1, 2, 3, 4):
        PROPS['wd_rival_%s_%d' % (_h, _n)] = lambda h=_h, n=_n: rival(h, n)
