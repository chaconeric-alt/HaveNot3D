"""kits_port_liberty.py - Port Liberty's kit (tag pl; the design doc "Port Liberty: level spec", 14 Dec, and the
play-tester's brief): Age of War institutional concrete outside, Age of Wonders consumer technology in it. The shell is
one white distressed concrete, whatever the zone (the zones are told apart by their trim, TrimDeco); gray industrial
walls for the culvert; wet asphalt outside, polished tiles and rose carpet in. The Gate's pieces (Section 1) are in
kits_port_liberty_gate.py; Floor One's (Section 2) in kits_port_liberty_f1.py, its cast in kits_port_liberty_cast.py
(Floor Two's too); Floor Two's (Section 3) in kits_port_liberty_f2.py (the casino) and kits_port_liberty_f2b.py (the
red and amber wings). The creatures are rigged monsters, actors_port_liberty.py.

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y. Shapes come from fixed numbers and seeds, so a rebuild makes the same model. Built with build_all.py
(MZ_KITS=port_liberty python3 build_all.py), which writes kits/port_liberty/models/*.glb, generated.json and
materials.json.
"""
import math
import random
from mz import Mesh
from tiles import C, H
import palette
import kits_port_liberty_gate as GATE
import kits_port_liberty_f1 as F1
import kits_port_liberty_cast as CAST
import kits_port_liberty_f2 as F2
import kits_port_liberty_f2b as F2B

MATS = {k: palette.MATERIALS[k] for k in ('hull', 'hull_dark', 'trim', 'hazard', 'rubber', 'chrome', 'glass', 'pane',
                                          'screen', 'glow_red', 'glow_green', 'glow_amber', 'glow_cyan', 'gold', 'lock')}
MATS.update({
    'pl_concrete':   dict(color=(0.80, 0.78, 0.74), metal=0.0, rough=0.9, shader='worn', grime=0.55),
    'pl_concrete_d': dict(color=(0.52, 0.51, 0.49), metal=0.0, rough=0.92, shader='worn', grime=0.65),
    'pl_gray':       dict(color=(0.36, 0.38, 0.40), metal=0.1, rough=0.85, shader='worn', grime=0.6),
    'pl_steel':      dict(color=(0.46, 0.48, 0.52), metal=0.85, rough=0.35, shader='worn', grime=0.45),
    'pl_dark':       dict(color=(0.06, 0.05, 0.08), metal=0.4, rough=0.4),
    'pl_pink':       dict(color=(0.92, 0.26, 0.6), metal=0.05, rough=0.5, shader='worn', grime=0.35),
    'pl_rose':       dict(color=(0.98, 0.72, 0.8), metal=0.05, rough=0.3),                    # porcelain pink
    'pl_cream':      dict(color=(0.95, 0.9, 0.84), metal=0.05, rough=0.25),                   # porcelain white
    'pl_velvet':     dict(color=(0.42, 0.06, 0.2), metal=0.0, rough=0.95),
    'pl_carpet':     dict(color=(0.30, 0.05, 0.14), metal=0.0, rough=1.0),
    'pl_tile':       dict(color=(0.86, 0.84, 0.86), metal=0.1, rough=0.15, shader='worn', grime=0.3),
    'pl_asphalt':    dict(color=(0.06, 0.06, 0.07), metal=0.15, rough=0.3, shader='worn', grime=0.5),
    'pl_puddle':     dict(color=(0.03, 0.03, 0.05), metal=0.6, rough=0.04),
    'pl_paint':      dict(color=(0.85, 0.75, 0.2), metal=0.0, rough=0.7, shader='worn', grime=0.7),
    'pl_brass':      dict(color=(0.75, 0.55, 0.22), metal=0.9, rough=0.3),
    'pl_neon_pink':  dict(color=(1.0, 0.3, 0.7), emit=(1.0, 0.25, 0.65), energy=4.0, shader='glow'),
    'pl_neon_warm':  dict(color=(1.0, 0.78, 0.45), emit=(1.0, 0.75, 0.4), energy=3.5, shader='glow'),
    'pl_fabric':     dict(color=(0.5, 0.12, 0.3), metal=0.0, rough=0.9),
    'pl_leather':    dict(color=(0.2, 0.12, 0.08), metal=0.0, rough=0.6),
    'pl_rust':       dict(color=(0.32, 0.14, 0.06), metal=0.4, rough=0.85, shader='worn', grime=0.8),
    'pl_trash':      dict(color=(0.15, 0.13, 0.12), metal=0.0, rough=0.7),
    'pl_token':      dict(color=(0.95, 0.35, 0.65), metal=0.2, rough=0.35),
    'status':        dict(color=(0.08, 0.08, 0.09), metal=0.2, rough=0.5),                   # a camera's lamp (PropWatch lights it)
})


# ---------------------------------------------------------------- walls
def pl_base(m, rnd, mat='pl_concrete'):
    """Poured concrete in tall panels: the slab, its panel joints, tie holes, and the stains of years of rain."""
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='pl_concrete_d')
    for i, x in enumerate((-1.34, 0.0, 1.34)):
        m.box((1.3, 0.05, H - 0.04), at=(x, -0.025, H / 2), mat=mat, bevel=0.01)
        for z in (0.7, 2.0, 3.3):
            m.cyl(0.03, 0.02, at=(x - 0.4, -0.05, z), rot=(90, 0, 0), mat='pl_concrete_d', seg=8)
            m.cyl(0.03, 0.02, at=(x + 0.4, -0.05, z), rot=(90, 0, 0), mat='pl_concrete_d', seg=8)
    m.box((C, 0.08, 0.18), at=(0, -0.04, 0.09), mat='pl_concrete_d')                     # the skirting, scuffed
    for k in range(rnd.randint(1, 3)):                                                    # rain stains, from the top down
        x = rnd.uniform(-1.8, 1.8)
        m.box((rnd.uniform(0.08, 0.25), 0.012, rnd.uniform(0.8, 2.4)), at=(x, -0.056, H - 0.9), mat='pl_concrete_d')


def wall_pl_concrete(seed):
    rnd = random.Random(seed)
    m = Mesh('wall')
    pl_base(m, rnd)
    return m


def wall_pl_cables(seed):
    """Concrete with a cable tray along it and a junction box: the back of house, the culvert."""
    rnd = random.Random(seed)
    m = Mesh('wall')
    pl_base(m, rnd, 'pl_gray')
    m.box((C, 0.3, 0.06), at=(0, -0.2, 3.1), mat='pl_steel')
    for k in range(3):
        m.cyl(0.03 + 0.01 * k, C, at=(0, -0.12 - k * 0.07, 3.16), rot=(0, 90, 0), mat='rubber', seg=6)
    m.box((0.5, 0.18, 0.6), at=(rnd.uniform(-1.2, 1.2), -0.1, 1.9), mat='pl_steel', bevel=0.02)
    m.cyl(0.035, 1.1, at=(0.9, -0.08, 2.6), mat='pl_steel', seg=6)
    return m


def wall_pl_cracked(seed):
    rnd = random.Random(seed)
    m = Mesh('wall')
    pl_base(m, rnd)
    m.box((1.2, 0.08, 1.4), at=(0.4, 0.0, 1.9), mat='pl_concrete_d')
    pts = [(1.0, 3.6), (0.6, 2.9), (0.8, 2.4), (0.2, 1.8), (0.4, 1.2), (-0.1, 0.5)]
    for a, b in zip(pts, pts[1:]):
        m.tube([(a[0], -0.06, a[1]), (b[0], -0.06, b[1])], 0.03, mat='pl_concrete_d', seg=4)
    for i in range(4):
        m.tube([(0.0 + i * 0.24, -0.05, 1.4), (0.0 + i * 0.24 + rnd.uniform(-0.05, 0.05), -0.12, 2.5)], 0.015, mat='pl_rust', seg=4)
    return m


def wall_pl_lamp(seed):
    """Concrete with a caged lamp: outside, and down the culvert."""
    m = wall_pl_concrete(seed)
    m.box((0.36, 0.1, 0.24), at=(0, -0.06, 3.2), mat='pl_steel', bevel=0.02)
    m.ball(0.12, at=(0, -0.2, 3.1), mat='pl_neon_warm', seg=10, scale=(1.2, 1, 0.8))
    for k in range(4):
        a = k * math.pi / 4
        m.tube([(-0.16 * math.cos(a), -0.12, 3.1 + 0.16 * math.sin(a)), (0, -0.34, 3.1), (0.16 * math.cos(a), -0.12, 3.1 - 0.16 * math.sin(a))], 0.01, mat='pl_steel', seg=4)
    return m


# ---------------------------------------------------------------- floors
def floor_pl_asphalt(seed):
    """Wet asphalt, cracked; now and then a painted lane line and a puddle catching the neon."""
    rnd = random.Random(seed)
    m = Mesh('floor')
    m.box((C, C, 0.2), at=(0, 0, -0.1), mat='pl_asphalt')
    for k in range(rnd.randint(2, 4)):
        x, y = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6)
        m.box((rnd.uniform(0.6, 1.8), 0.04, 0.01), at=(x, y, 0.001), rot=(0, 0, rnd.uniform(0, 180)), mat='pl_concrete_d')
    if seed % 2:
        m.box((0.18, C * 0.6, 0.008), at=(rnd.uniform(-1, 1), 0, 0.002), mat='pl_paint')
    if seed % 3 == 0:
        m.cyl(rnd.uniform(0.5, 0.9), 0.006, at=(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.004), mat='pl_puddle', seg=20)
    return m


def floor_pl_tile(seed):
    """Reception's floor: big polished tiles, a pink inlay where four meet."""
    m = Mesh('floor')
    m.box((C, C, 0.2), at=(0, 0, -0.12), mat='pl_concrete_d')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.97, 1.97, 0.04), at=(i, j, -0.02), mat='pl_tile', bevel=0.004)
    m.cyl(0.14, 0.01, at=(0, 0, 0.001), mat='pl_brass', seg=24)
    return m


def floor_pl_carpet(seed):
    m = Mesh('floor')
    m.box((C, C, 0.2), at=(0, 0, -0.1), mat='pl_carpet')
    for d in (-1.6, 1.6):
        m.box((C, 0.06, 0.006), at=(0, d, 0.002), mat='gold')
        m.box((0.06, C, 0.006), at=(d, 0, 0.002), mat='gold')
    return m


def floor_pl_slab(seed):
    rnd = random.Random(seed)
    m = Mesh('floor')
    m.box((C, C, 0.2), at=(0, 0, -0.12), mat='pl_concrete_d')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.96, 1.96, 0.04), at=(i, j, -0.02), mat='pl_concrete', bevel=0.006)
    if seed % 2:
        m.box((0.12, C, 0.004), at=(rnd.uniform(-1.4, 1.4), 0, 0.001), mat='hazard')
    return m


def floor_pl_drain(seed):
    """The culvert's floor: a channel down the middle where the water runs, walkways either side."""
    m = Mesh('floor')
    m.box((C, C, 0.06), at=(0, 0, -0.42), mat='pl_concrete_d')
    m.box((1.6, C, 0.03), at=(0, 0, -0.36), mat='pl_puddle')
    for s in (-1, 1):
        m.box((1.2, C, 0.4), at=(s * 1.4, 0, -0.2), mat='pl_gray', bevel=0.01)
    return m


# ---------------------------------------------------------------- ceilings
def ceil_pl_slab(seed):
    m = Mesh('ceil')
    m.box((C, C, 0.2), at=(0, 0, 0.5), mat='pl_concrete_d')
    for y in (-2, 2):
        m.box((C, 0.4, 0.4), at=(0, y, 0.2), mat='pl_concrete', bevel=0.02)
    for x in (-2, 2):
        m.box((0.4, C, 0.4), at=(x, 0, 0.2), mat='pl_concrete', bevel=0.02)
    return m


def ceil_pl_light(seed):
    m = ceil_pl_slab(seed)
    m.box((1.4, 1.4, 0.06), at=(0, 0, 0.36), mat='pl_steel')
    m.box((1.2, 1.2, 0.03), at=(0, 0, 0.33), mat='pl_neon_warm')
    return m


def ceil_pl_neon(seed):
    """Reception's ceiling: a ring of pink neon in each coffer."""
    m = ceil_pl_slab(seed)
    m.ring(0.9, 0.035, at=(0, 0, 0.35), mat='pl_neon_pink', seg=32, tseg=6)
    return m


def ceil_pl_pipes(seed):
    m = ceil_pl_slab(seed)
    for x in (-1.0, -0.6, 0.9):
        m.cyl(0.09, C, at=(x, 0, 0.12), rot=(90, 0, 0), mat='pl_gray', seg=8)
    return m


TILES = {
    'wall_pl_concrete': lambda: wall_pl_concrete(1), 'wall_pl_concrete2': lambda: wall_pl_concrete(4),
    'wall_pl_cables': lambda: wall_pl_cables(2), 'wall_pl_cracked': lambda: wall_pl_cracked(3),
    'wall_pl_lamp': lambda: wall_pl_lamp(5),
    'floor_pl_asphalt': lambda: floor_pl_asphalt(1), 'floor_pl_asphalt2': lambda: floor_pl_asphalt(2),
    'floor_pl_asphalt3': lambda: floor_pl_asphalt(3), 'floor_pl_tile': lambda: floor_pl_tile(1),
    'floor_pl_carpet': lambda: floor_pl_carpet(1), 'floor_pl_slab': lambda: floor_pl_slab(1),
    'floor_pl_slab2': lambda: floor_pl_slab(2), 'floor_pl_drain': lambda: floor_pl_drain(1),
    'ceil_pl_slab': lambda: ceil_pl_slab(1), 'ceil_pl_light': lambda: ceil_pl_light(1),
    'ceil_pl_neon': lambda: ceil_pl_neon(1), 'ceil_pl_pipes': lambda: ceil_pl_pipes(1),
}
TILE_META = {
    'wall_pl_lamp': dict(light=dict(color=[1.0, 0.78, 0.5], energy=1.2, range=8, at=[0, 3.0, 0.4])),
    'ceil_pl_light': dict(light=dict(color=[1.0, 0.9, 0.8], energy=2.2, range=11, at=[0, -0.5, 0])),
    'ceil_pl_neon': dict(light=dict(color=[1.0, 0.78, 0.82], energy=1.2, range=10, at=[0, -0.5, 0])),
}

TILES.update(F1.TILES)
TILES.update(F2.TILES)
TILE_META.update(F1.TILE_META)
TILE_META.update(F2.TILE_META)
MATS.update(GATE.MATS)
MATS.update(F1.MATS)
MATS.update(CAST.MATS)
MATS.update(F2.MATS)
MATS.update(F2B.MATS)
KITS = {'port_liberty': dict(mats=MATS, tiles=TILES, meta=TILE_META,
                             props={**GATE.PROPS, **F1.PROPS, **CAST.PROPS, **F2.PROPS, **F2B.PROPS})}
