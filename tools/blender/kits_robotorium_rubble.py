"""kits_robotorium_rubble.py - the mountain of rubble across Concourse A's East Arcade (Eric's playtesters, 15 Dec: "a
'mountain' of debris & rubble in the concourse that 1. could have monsters slither out of it ... 2. could be climbed
over ... and 3. would be a fairly awesome visual indicating the extreme destruction this place has undergone").

Two halves that meet in the arcade's middle, each 12 m along the arcade (X) and 8 m across (Y; -Y the front, +Y the
back), standing on the floor at z = 0:
  - the crags (the north half): three terraces of broken floor slab, 1.1 m one over the next, climbed (PlayerClimb:
    jump at a ledge) from either end to a top 3.3 m up; heaped against the back wall to 6 m; a crevice at each foot
    that things come out of;
  - the ramp (the south half): a slope of loose rubble up from either end to the same top, gentle enough to walk
    (monsters come over it), heaped against the front wall to 5 m.
What is solid is each half's 'core' (its own shape: `collide`, Prop); the slabs, girders, rebar, shop wreckage, robot
parts and cables over it are only seen. The crags' cells are shut to walking (their `cells`, placed `blocks`), the
ramp's are not.
"""
import math
import random
from mz import Mesh, T, R

MATS = {
    'rt_rebar': dict(color=(0.32, 0.17, 0.09), metal=0.6, rough=0.75, shader='worn', grime=0.6),
    'rt_girder': dict(color=(0.42, 0.12, 0.08), metal=0.55, rough=0.55, shader='worn', grime=0.55),
    'rt_ember': dict(color=(1.0, 0.32, 0.05), emit=(1.0, 0.28, 0.04), energy=3.2, shader='glow', pulse=0.6, flicker=0.25),
}
L = 6.0                     # half its length along the arcade
STEP = 1.1                  # a terrace over the one below
EDGES = (5.0, 3.6, 2.0)     # each terrace's edge, either side of the middle
TOP = STEP * 3              # the top, 3.3 m


def P(m, core, name, cells, light=None, **meta):
    objs = [m.to_object(), core.to_object()]
    objs[1].name = 'core'
    d = dict(type='prop', name=name, cells=cells, collide=['core'], **meta)       # (no `solid`: its core is its shape)
    if light:
        d['light'] = light
    return dict(objects=objs, meta=d)


def _slab(m, rng, x, y, z, w=None, d=None):
    """A broken slab of floor, lying tilted where it fell, rebar out of its torn edge."""
    w = w or rng.uniform(1.0, 2.4)
    d = d or rng.uniform(0.8, 1.8)
    rot = (rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 180))
    m.box((w, d, rng.uniform(0.16, 0.26)), at=(x, y, z), rot=rot, mat=rng.choice(('rt_concrete', 'rt_concrete_d')),
          bevel=0.03)
    for k in range(rng.randint(1, 3)):                 # its rebar, bent out of the break
        a = math.radians(rot[2]) + rng.uniform(-0.4, 0.4)
        x0, y0 = x + math.cos(a) * w / 2, y + math.sin(a) * w / 2
        m.tube([(x0, y0, z), (x0 + math.cos(a) * 0.4, y0 + math.sin(a) * 0.4, z + rng.uniform(0.1, 0.4)),
                (x0 + math.cos(a + 0.6) * 0.7, y0 + math.sin(a + 0.6) * 0.7, z + rng.uniform(0.2, 0.6))],
               0.015, mat='rt_rebar', seg=4)


def _chunks(m, rng, n, x0, x1, y0, y1, height):
    """Loose lumps of concrete lying on a surface whose height at x is height(x)."""
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.uniform(0.12, 0.45)
        m.ball(r, at=(x, y, height(x) + r * 0.35), seg=5, mat=rng.choice(('rt_concrete', 'rt_concrete_d', 'rt_dust')),
               scale=(1.3, 1.0, 0.7), rot=(rng.uniform(0, 90), rng.uniform(0, 90), rng.uniform(0, 90)))


def _girder(m, a, b, mat='rt_girder'):
    """An I-beam from a to b: its web and its two flanges."""
    ax, ay, az = a
    bx, by, bz = b
    ln = math.dist(a, b)
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    pitch = -math.degrees(math.atan2(bz - az, math.hypot(bx - ax, by - ay)))
    m.push(T((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2) @ R(0, 0, yaw) @ R(0, pitch, 0))
    m.box((ln, 0.03, 0.4), mat=mat)
    for z in (-0.2, 0.2):
        m.box((ln, 0.24, 0.03), at=(0, 0, z), mat=mat)
    m.pop()


def _robot_bits(m, rng, x, y, z):
    """What is left of a shopper: a head with its screen dead, an arm."""
    m.ball(0.22, at=(x, y, z + 0.2), mat='hull', seg=10, scale=(1.0, 0.9, 0.8))
    m.box((0.24, 0.05, 0.14), at=(x, y - 0.2, z + 0.22), rot=(0, 0, 0), mat='rt_void')
    m.cyl(0.05, 0.6, at=(x + 0.35, y + 0.1, z + 0.1), rot=(0, 80, rng.uniform(0, 180)), mat='chrome', seg=6)


def _cables(m, rng, n, x0, x1, y0, y1, z_end):
    """Cables hanging out of the torn ceiling, 8 m up, down onto the heap."""
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        end = rng.uniform(z_end, z_end + 1.5)
        m.tube([(x, y, 8.0), (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), (8.0 + end) / 2),
                (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), end)], 0.02, mat='rubber', seg=4)


def _embers(m, rng, spots):
    """Fires still smouldering in its cracks: glowing lumps tucked where slabs meet, breathing and failing."""
    for x, y, z in spots:
        for _ in range(rng.randint(2, 4)):
            r = rng.uniform(0.07, 0.17)
            m.ball(r, at=(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), z), seg=5, mat='rt_ember',
                   scale=(1.0, 1.0, 0.55))


def _fascia(m, at, rot):
    """A shop's fascia come down with the ceiling, leaning on the heap's face, its neon still lit: what the eye finds
    first down the arcade (Eric's playtesters: "a fairly awesome visual indicating the extreme destruction"). Its face
    is its local -X."""
    m.push(T(*at) @ R(*rot))
    m.box((0.14, 3.6, 1.0), mat='rt_navy', bevel=0.03)
    for z, ln, y in ((0.42, 3.4, 0.0), (-0.42, 2.1, -0.6)):    # its neon tubes, top and bottom, one snapped short
        m.box((0.05, ln, 0.05), at=(-0.09, y, z), mat='rt_glow_pk')
    for k in range(5):                                 # its lettering, bars of light (the mall's brands are pictures)
        m.box((0.04, 0.42, 0.34), at=(-0.09, -1.3 + k * 0.62, 0.0), mat='glow_cyan' if k != 3 else 'rt_glow_fail')
    m.pop()


def crags():
    rng = random.Random('rt_rubble_crags')
    core = Mesh('core')
    for k, e in enumerate(EDGES):                      # the terraces, the walls of each the ledge climbed
        core.box((2 * e, 8.0, STEP), at=(0, 0, STEP * k + STEP / 2), mat='rt_concrete_d')
    core.box((2 * L - 1.0, 1.4, 6.0), at=(0, 3.3, 3.0), mat='rt_concrete_d')      # heaped against the back wall
    m = Mesh('rt_rubble_crags')
    for k, e in enumerate(EDGES):                      # slabs over each terrace's top and leaning on its face
        top = STEP * (k + 1)
        for s in (-1, 1):
            for y in (-3.0, -1.4, 0.4, 2.0):
                _slab(m, rng, s * (e - 0.4 + rng.uniform(-0.2, 0.3)), y + rng.uniform(-0.3, 0.3), top + 0.05)
            for y in (-2.6, -0.4, 1.6):                # leaning on the climbed face, a hand's breadth proud of it
                m.box((0.18, rng.uniform(1.2, 2.0), STEP * 0.9), at=(s * (e + 0.06), y, top - STEP / 2),
                      rot=(rng.uniform(-8, 8), s * rng.uniform(6, 14), 0), mat='rt_concrete', bevel=0.02)
    for _ in range(12):                                # the back wall's heap: slabs on end, broken and stacked
        _slab(m, rng, rng.uniform(-L + 0.8, L - 0.8), rng.uniform(2.6, 3.9), rng.uniform(1.0, 5.8),
              w=rng.uniform(1.2, 2.6), d=rng.uniform(0.8, 1.4))
    _girder(m, (-4.5, 3.6, 6.4), (1.5, 0.6, 3.5))      # girders down from the ceiling across it
    _girder(m, (5.6, 3.2, 5.8), (2.6, -2.5, 3.35))
    _girder(m, (-1.0, 3.8, 7.5), (-3.2, -3.0, 2.25))
    for x, y, z in ((-2.6, -1.0, 2.2), (3.0, 1.2, 2.2), (0.5, -2.8, 3.3), (-4.2, 1.5, 1.1)):
        _robot_bits(m, rng, x, y, z)
    for s in (-1, 1):                                  # the crevices at its feet, dark, that things come out of
        for y in (-2.2, 1.0):
            m.box((0.1, 1.1, 0.7), at=(s * (EDGES[0] + 0.02), y, 0.35), mat='rt_void')
            m.box((0.2, 1.4, 0.18), at=(s * (EDGES[0] + 0.08), y, 0.78), rot=(0, s * 8, 0), mat='rt_concrete')
    m.box((3.2, 0.12, 0.7), at=(0.4, 2.4, 4.4), rot=(0, -22, 8), mat='rt_navy')        # a shop's fallen sign
    m.box((2.6, 0.02, 0.18), at=(0.4, 2.33, 4.45), rot=(0, -22, 8), mat='rt_glow_fail')
    _fascia(m, (-(EDGES[0] + 0.45), -2.6, 0.55), (0, 18, -24))                          # on the west face, off the way up
    _fascia(m, (EDGES[1] + 0.4, -1.0, STEP + 0.52), (0, 18, 200))                       # on the east, up a terrace
    _embers(m, rng, [(-EDGES[0] + 0.3, -3.2, STEP + 0.05), (-EDGES[1] + 0.3, 2.4, 2 * STEP + 0.05),
                     (EDGES[1] - 0.3, -3.0, 2 * STEP + 0.05), (EDGES[0] - 0.3, 2.0, STEP + 0.05),
                     (-1.2, 2.5, TOP + 0.4), (1.8, 2.5, TOP + 1.2), (-3.5, 2.5, 2.6), (0.2, -3.3, TOP + 0.05)])
    _cables(m, rng, 10, -L, L, -3.5, 3.5, 3.6)
    return P(m, core, 'The Rubble: Its Crags', [3, 2], light=dict(color=(1.0, 0.55, 0.28), energy=1.4, range=13.0,
                                                                   at=(0, 0, 5.2), pulse=0.35))


def ramp():
    rng = random.Random('rt_rubble_ramp')
    core = Mesh('core')
    flat = 1.2                                         # half the top's width; the slopes run down from it to the ends
    core.prism([(-L, 0), (L, 0), (flat, TOP), (-flat, TOP)], 6.6, at=(0, 4.0, 0), rot=(90, 0, 0), mat='rt_dust')
    core.box((2 * L - 1.0, 1.4, 5.0), at=(0, -3.3, 2.5), mat='rt_concrete_d')     # heaped against the front wall

    def height(x):
        return TOP if abs(x) < flat else TOP * (L - abs(x)) / (L - flat)
    m = Mesh('rt_rubble_ramp')
    _chunks(m, rng, 70, -L + 0.2, L - 0.2, -2.4, 3.8, height)
    for _ in range(8):                                 # slabs lying on the slope, flat to it
        x = rng.uniform(-L + 1.0, L - 1.0)
        y = rng.uniform(-2.2, 3.4)
        slope = 0.0 if abs(x) < flat else math.degrees(math.atan(TOP / (L - flat))) * (1 if x < 0 else -1)
        m.box((rng.uniform(1.0, 1.8), rng.uniform(0.8, 1.4), 0.16), at=(x, y, height(x) + 0.1),
              rot=(rng.uniform(-6, 6), slope, rng.uniform(-20, 20)), mat=rng.choice(('rt_concrete', 'rt_concrete_d')))
    for _ in range(10):                                # the front wall's heap
        _slab(m, rng, rng.uniform(-L + 0.8, L - 0.8), rng.uniform(-3.9, -2.6), rng.uniform(0.8, 4.8),
              w=rng.uniform(1.2, 2.4), d=rng.uniform(0.8, 1.3))
    _girder(m, (4.8, -3.7, 6.2), (0.5, -1.0, 3.4))
    for x, y in ((-3.6, 0.8), (2.4, 2.6)):             # a shopping trolley half buried, a vending machine on its back
        m.push(T(x, y, height(x) + 0.2) @ R(rng.uniform(-30, 30), 70, rng.uniform(0, 90)))
        for k in range(6):
            m.box((0.56, 0.012, 0.012), at=(0, -0.4 + k * 0.16, 0.45), mat='chrome')
            m.box((0.012, 0.012, 0.5), at=(-0.28, -0.4 + k * 0.16, 0.7), mat='chrome')
        m.pop()
    m.box((1.0, 0.85, 1.9), at=(-0.4, -1.6, TOP + 0.3), rot=(80, 0, 25), mat='rt_navy', bevel=0.04)
    m.box((0.7, 0.05, 1.2), at=(-0.4, -1.95, TOP + 0.62), rot=(80, 0, 25), mat='rt_glow_fail')
    _robot_bits(m, rng, 3.8, -0.6, height(3.8))
    _cables(m, rng, 6, -L, L, -2.5, 3.5, 3.6)
    _embers(m, rng, [(x, y, height(x) + 0.03) for x, y in ((-2.8, -1.8), (2.4, 2.2), (3.6, -1.5), (-0.6, 0.8))])
    return P(m, core, 'The Rubble: Its Slope', [3, 2], light=dict(color=(1.0, 0.4, 0.7), energy=0.9, range=8.0,
                                                                  at=(-0.4, -1.6, TOP + 1.4)))


PROPS = {'rt_rubble_crags': crags, 'rt_rubble_ramp': ramp}
