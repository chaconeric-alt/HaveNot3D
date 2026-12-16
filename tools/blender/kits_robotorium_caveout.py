"""kits_robotorium_caveout.py - the hole the rubble fell through, over Concourse A's East Arcade (Eric's playtesters,
16 Dec: "the caved in area in the second part of Concourse A should reflect ceiling damage--maybe a complex ceiling open
to the sky?"; the design doc's tab "4-5 Landing Zone 2 and Concourse B", section 3).

Three pieces, all only seen (the level's own deck and ramp are what is walked):
  - the hole (`rt_roof_hole`): six cells along the arcade (X, 24 m) by four across (Y, 16 m; -Y the south, the front),
    its middle at the middle of its cells, the roof's broken rim 8 m up all round, two trusses snapped and hanging,
    a skylight's frame with a few panes left, a duct sagging with its lagging out, cables down, a lighting rig on two
    chains and a shop's fascia hanging by one corner; nothing lower than 5 m but over the arcade's floor where nobody
    climbs, and nothing below 6.4 m over the deck at its north-west cell;
  - the fallen catwalk (`rt_catwalk_fallen`): two cells along the arcade (X), the frame and broken rail of a catwalk
    lying along the level's ramp there, from the floor at its west end to the deck 4 m up at its east;
  - the walk's broken end (`rt_walk_broken`): one cell, on storey 1, the Eye in the Sky's one-way glass shattered out of
    its frame where the deck meets the walk.
"""
import math
import random
from mz import Mesh, T, R

MATS = {
    'rt_lagging': dict(color=(0.86, 0.6, 0.52), rough=0.95, shader='worn', grime=0.5),
    'rt_skyglass': dict(color=(0.55, 0.62, 0.72), metal=0.2, rough=0.08, shader='glass', alpha=0.35),
}
HX, HY = 12.0, 8.0          # the hole's half length and half width
TOPZ = 8.0                  # the roof, two storeys up


def _rebar(m, rng, x, y, z, a, n=3):
    """Rebar bent out of a broken edge, pointing roughly `a` (radians, in the XY plane) and down."""
    for _ in range(n):
        b = a + rng.uniform(-0.5, 0.5)
        x1, y1 = x + rng.uniform(-0.6, 0.6) * math.sin(a), y + rng.uniform(-0.6, 0.6) * math.cos(a)
        m.tube([(x1, y1, z), (x1 + math.cos(b) * 0.35, y1 + math.sin(b) * 0.35, z - rng.uniform(0.05, 0.3)),
                (x1 + math.cos(b) * 0.7, y1 + math.sin(b) * 0.7, z - rng.uniform(0.3, 0.9))], 0.016, mat='rt_rebar',
               seg=4)


def _edge(m, rng, a, b, inward):
    """A broken slab edge from a to b (x, y), its jagged lumps hanging toward `inward` (a unit XY vector)."""
    (x0, y0), (x1, y1) = a, b
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1.6))
    ang = math.atan2(inward[1], inward[0])
    for k in range(n):
        t = (k + rng.uniform(0.2, 0.8)) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        reach = rng.uniform(0.3, 1.4)
        drop = rng.uniform(0.1, 0.9)
        cx, cy = x + inward[0] * reach / 2, y + inward[1] * reach / 2
        m.box((rng.uniform(1.0, 1.9), reach + 0.4, 0.28), at=(cx, cy, TOPZ - 0.2 - drop / 2),
              rot=(rng.uniform(-6, 6) + drop * 18 * inward[1], rng.uniform(-6, 6) - drop * 18 * inward[0],
                   math.degrees(ang) + 90 + rng.uniform(-12, 12)),
              mat=rng.choice(('rt_concrete', 'rt_concrete_d')), bevel=0.03)
        if rng.random() < 0.7:
            _rebar(m, rng, cx + inward[0] * reach / 2, cy + inward[1] * reach / 2, TOPZ - 0.3 - drop, ang)


def _truss(m, rng, a, b, mat='rt_girder'):
    """A space-frame truss from a to b: two chords and their zigzag."""
    ax, ay, az = a
    bx, by, bz = b
    for dz in (0.0, -0.7):
        m.tube([(ax, ay, az + dz), (bx, by, bz + dz)], 0.07, mat=mat, seg=6)
    n = max(3, int(math.dist(a, b) / 1.2))
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t + (0.0 if k % 2 else -0.7)))
    m.tube(pts, 0.04, mat=mat, seg=5, smooth=False)


def _cable(m, rng, x, y, z_top, z_end):
    m.tube([(x, y, z_top), (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), (z_top + z_end) / 2),
            (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), z_end)], 0.025,
           mat=rng.choice(('rubber', 'rt_rebar')), seg=4)


def roof_hole():
    rng = random.Random('rt_roof_hole')
    m = Mesh('rt_roof_hole')
    _edge(m, rng, (-HX, -HY), (-HX, HY), (1, 0))        # across the arcade at the west end
    _edge(m, rng, (HX, -HY), (HX, HY), (-1, 0))         # and the east
    _edge(m, rng, (-HX, HY), (HX, HY), (0, -1))         # along the walls' tops, north
    _edge(m, rng, (-HX, -HY), (HX, -HY), (0, 1))        # and south
    # two trusses of the roof's space frame, snapped mid-span and hanging into the hole
    _truss(m, rng, (-HX - 0.5, -3.0, TOPZ + 0.3), (-4.0, -2.0, 5.6))
    _truss(m, rng, (HX + 0.5, 3.6, TOPZ + 0.3), (5.0, 1.0, 6.2))
    _truss(m, rng, (-HX - 0.5, 5.0, TOPZ + 0.4), (HX + 0.5, 5.0, TOPZ + 0.4))         # one still spanning, high
    # a skylight's frame along the east end, a few panes left in it
    for k in range(5):
        y = -6.0 + k * 3.0
        m.box((5.0, 0.08, 0.1), at=(HX - 2.6, y, TOPZ + 0.5), rot=(0, -8, 0), mat='rt_steel')
    for x in (HX - 5.0, HX - 2.6, HX - 0.2):
        m.box((0.08, 12.0, 0.1), at=(x, 0.0, TOPZ + 0.5 + (HX - x) * 0.14), mat='rt_steel')
    for (x, y, tilt) in ((HX - 3.8, -4.5, 0), (HX - 1.4, 1.5, 0), (HX - 3.8, 4.5, 34)):
        m.box((2.2, 2.8, 0.03), at=(x, y, TOPZ + 0.55 + (HX - x) * 0.14 - tilt * 0.03), rot=(tilt, -8, 0),
              mat='rt_skyglass')
    # a duct sagging from the south rim, broken open, its lagging hanging out
    m.tube([(HX - 1.0, -HY - 0.5, TOPZ - 0.4), (6.0, -6.6, 7.2), (2.0, -5.4, 5.8)], 0.42, mat='rt_steel', seg=10)
    for k in range(5):
        m.box((rng.uniform(0.4, 0.8), rng.uniform(0.3, 0.6), rng.uniform(0.5, 1.1)),
              at=(2.0 + rng.uniform(-0.6, 0.6), -5.4 + rng.uniform(-0.5, 0.5), 5.4 - k * 0.15),
              rot=(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 90)), mat='rt_lagging')
    # a lighting rig on two chains, its lamps dead
    m.box((5.0, 0.3, 0.3), at=(-1.0, 1.2, 6.6), rot=(0, 9, 4), mat='rt_steel')
    for x in (-3.0, -1.6, -0.2, 1.2):
        m.cyl(0.18, 0.32, at=(x, 1.2, 6.25 + (x + 1.0) * 0.15), rot=(0, 0, 0), mat='rt_navy', seg=8)
    for x in (-3.3, 1.4):
        _cable(m, rng, x, 1.2, TOPZ + 0.2, 6.7 + (x + 1.0) * 0.15)
    # a shop's fascia hanging by one corner from the north rim
    m.push(T(9.0, HY - 0.8, 6.0) @ R(0, 34, 6))
    m.box((3.6, 0.14, 1.0), mat='rt_navy', bevel=0.03)
    m.box((3.4, 0.05, 0.05), at=(0, -0.09, 0.42), mat='rt_glow_pk')
    for k in range(5):
        m.box((0.42, 0.04, 0.34), at=(-1.3 + k * 0.62, -0.09, 0.0), mat='glow_cyan' if k != 2 else 'rt_glow_fail')
    m.pop()
    _cable(m, rng, 10.4, HY - 0.6, TOPZ + 0.1, 7.0)
    # cables down from the rim (none over the deck, the north-west cell)
    for (x, y, z_end) in ((-6.0, -7.0, 4.8), (-2.0, -6.8, 5.2), (3.0, 7.0, 5.4), (7.0, -7.2, 4.6), (10.5, -2.0, 5.0),
                          (-11.0, -4.0, 5.0), (0.5, 7.3, 6.0)):
        _cable(m, rng, x, y, TOPZ + 0.1, z_end)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='The Hole in the Roof', cells=[6, 4],
                                                    blocks=False))


def catwalk_fallen():
    """Two cells along X: the floor at its west end (x = -4), the deck's height (4 m) at its east (x = +4)."""
    rng = random.Random('rt_catwalk_fallen')
    m = Mesh('rt_catwalk_fallen')

    def z(x):
        return (x + 4.0) / 8.0 * 4.0
    for y in (-1.85, 1.85):                              # its stringers along the ramp's edges, twisted at the foot
        m.tube([(-4.4, y * 0.8, 0.05), (-2.0, y, z(-2.0) + 0.08), (2.0, y, z(2.0) + 0.08), (4.2, y, 4.08)], 0.06,
               mat='rt_girder', seg=6, smooth=False)
    for k in range(7):                                   # its rail's posts on the south side, some bent flat
        x = -3.2 + k * 1.15
        lean = 0 if k % 3 else rng.uniform(25, 60)
        m.box((0.06, 0.06, 1.0), at=(x, -1.9, z(x) + 0.55), rot=(lean, 0, 0), mat='rt_steel')
    m.tube([(-3.2, -1.9, z(-3.2) + 1.05), (0.0, -1.95, z(0.0) + 1.0), (3.6, -2.2, z(3.6) + 0.7)], 0.03,
           mat='rt_steel', seg=5)
    m.tube([(4.0, 1.9, 4.1), (3.0, 2.3, 4.9), (1.8, 2.2, 5.6)], 0.035, mat='rt_steel', seg=5)    # its north rail, up
    for x in (-4.1, 4.15):                               # the torn ends of its grating
        m.box((0.3, 3.4, 0.05), at=(x, 0.0, z(min(max(x, -4.0), 4.0)) + 0.03), rot=(0, 18 if x < 0 else -12, 0),
              mat='rt_steel')
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='The Fallen Catwalk', cells=[2, 1],
                                                    blocks=False))


def walk_broken():
    """One cell on storey 1, its front (-Y) the arcade: the walk's one-way glass gone, shards left in the frame."""
    rng = random.Random('rt_walk_broken')
    m = Mesh('rt_walk_broken')
    for x in (-1.95, 1.95):                              # the frame's mullions, one bent
        m.box((0.12, 0.14, 3.2), at=(x, -1.9, 1.6), rot=(0, 0 if x < 0 else 9, 0), mat='rt_steel')
    m.box((4.0, 0.14, 0.12), at=(0, -1.9, 3.2), rot=(0, 3, 0), mat='rt_steel')
    for k in range(9):                                   # shards round the frame's edges
        side = k % 3
        if side == 0:
            at = (rng.uniform(-1.7, 1.7), -1.9, rng.uniform(2.6, 3.1))
        elif side == 1:
            at = (rng.choice((-1.75, 1.75)), -1.9, rng.uniform(0.6, 2.8))
        else:
            at = (rng.uniform(-1.7, 1.7), -1.9, rng.uniform(0.15, 0.4))
        m.prism([(0, 0), (rng.uniform(0.3, 0.7), 0), (rng.uniform(0.0, 0.4), rng.uniform(0.4, 0.9))], 0.02, at=at,
                rot=(90, rng.uniform(0, 360), 0), mat='rt_skyglass')
    for k in range(5):                                   # glass on the walk's floor
        m.box((rng.uniform(0.1, 0.3), rng.uniform(0.1, 0.25), 0.01),
              at=(rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 0.6), 0.01), rot=(0, 0, rng.uniform(0, 90)),
              mat='rt_skyglass')
    return dict(objects=[m.to_object()], meta=dict(type='prop', name="The Walk's Broken End", blocks=False))


PROPS = {'rt_roof_hole': roof_hole, 'rt_catwalk_fallen': catwalk_fallen, 'rt_walk_broken': walk_broken}
