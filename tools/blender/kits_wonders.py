"""kits_wonders.py - the Wonders kit (tag `wd`): an Age of Wonders place as it was, whole and shining, not a ruin. Two
neighbours' palaces built from one plan in two tempers: the Sun house (cream marble, coral, apricot, gold) and the Moon
house (indigo, night marble, teal, silver, starlight), the garden between them, and the one plain kitchen both of them
started from. Made for the level Good Fences (tools/levels/good_fences.py).

Here: the materials, the tiles, the doors, and KITS for build_all.py. The garden's pieces are kits_wonders_court.py,
the houses' furniture and the things to find kits_wonders_house.py. Nothing here is worn or grimy: clean plain
materials, few to a tile (each is a draw).

A tile's face is y = 0 looking at -Y (tiles.py); doors fill a cell (4 x 4 m), the opening centred.
"""
import math
from mz import Mesh, T, R

C = 4.0
SUN, MOON = 'sun', 'moon'
# a house's materials by the part they play, so one function builds both houses' piece
PAL = {
    SUN: dict(wall='wd_cream', wall2='wd_apricot', dado='wd_coral', metal='wd_gold', glow='wd_glow_sun', floor='wd_sunstone',
              floor2='wd_peach', glass='wd_glass_sun', cloth='wd_velvet_sun', wood='wd_honey', light=(1.0, 0.8, 0.5)),
    MOON: dict(wall='wd_indigo', wall2='wd_lilac', dado='wd_teal', metal='wd_silver', glow='wd_glow_moon', floor='wd_night',
               floor2='wd_dusk', glass='wd_glass_moon', cloth='wd_velvet_moon', wood='wd_ebony', light=(0.55, 0.72, 1.0)),
}


def plain(r, g, b, rough=0.5, metal=0.0):
    return dict(color=(r, g, b), rough=rough, metal=metal)


def glow(r, g, b, energy, pulse=0.0):
    return dict(color=(r, g, b), emit=(r, g, b), energy=energy, shader='glow', pulse=pulse)


MATS = {
    # the Sun house
    'wd_cream': plain(0.86, 0.76, 0.6, 0.45), 'wd_apricot': plain(0.88, 0.5, 0.27, 0.45), 'wd_coral': plain(0.74, 0.27, 0.22, 0.4),
    'wd_gold': plain(1.0, 0.8, 0.38, 0.28, 0.65), 'wd_sunstone': plain(0.8, 0.64, 0.44, 0.2), 'wd_peach': plain(0.72, 0.38, 0.28, 0.22),
    'wd_velvet_sun': plain(0.42, 0.05, 0.08, 0.95), 'wd_honey': plain(0.62, 0.34, 0.12, 0.4),
    'wd_glow_sun': glow(1.0, 0.6, 0.18, 2.4, 0.05),
    'wd_glass_sun': dict(shader='stained', look=0, c1=(1.0, 0.45, 0.12), c2=(1.0, 0.75, 0.2), c3=(0.95, 0.2, 0.2), c4=(1.0, 0.9, 0.55),
                         lead=(0.35, 0.2, 0.05), energy=1.15, color=(1.0, 0.7, 0.3)),
    # the Moon house
    'wd_indigo': plain(0.17, 0.15, 0.46, 0.35), 'wd_lilac': plain(0.52, 0.45, 0.85, 0.4), 'wd_teal': plain(0.06, 0.42, 0.5, 0.3),
    'wd_silver': plain(0.78, 0.85, 0.95, 0.2, 0.85), 'wd_night': plain(0.07, 0.08, 0.24, 0.1), 'wd_dusk': plain(0.2, 0.2, 0.5, 0.14),
    'wd_velvet_moon': plain(0.12, 0.1, 0.5, 0.95), 'wd_ebony': plain(0.09, 0.08, 0.16, 0.3),
    'wd_glow_moon': glow(0.4, 0.72, 1.0, 2.2, 0.08), 'wd_glow_star': glow(0.85, 0.92, 1.0, 3.0, 0.25),
    'wd_glass_moon': dict(shader='stained', look=0, c1=(0.2, 0.4, 1.0), c2=(0.1, 0.75, 0.85), c3=(0.55, 0.35, 1.0), c4=(0.75, 0.9, 1.0),
                          lead=(0.1, 0.12, 0.3), energy=1.1, color=(0.4, 0.6, 1.0)),
    # the garden
    'wd_grass': plain(0.2, 0.52, 0.2, 0.95), 'wd_grass2': plain(0.3, 0.62, 0.22, 0.95), 'wd_leaf': plain(0.1, 0.42, 0.2, 0.8),
    'wd_blossom': plain(1.0, 0.55, 0.72, 0.8), 'wd_petal_y': plain(1.0, 0.85, 0.2, 0.7), 'wd_petal_w': plain(0.97, 0.95, 1.0, 0.7),
    'wd_bark': plain(0.32, 0.2, 0.13, 0.9), 'wd_pale': plain(0.85, 0.82, 0.78, 0.6), 'wd_rock': plain(0.42, 0.33, 0.42, 0.9),
    'wd_brick': plain(0.62, 0.25, 0.18, 0.85), 'wd_cloud': dict(color=(1.0, 0.93, 0.96), emit=(1.0, 0.75, 0.8), energy=0.35, rough=1.0),
    # the kitchen: the only plain things in the place
    'wd_plaster': plain(0.92, 0.88, 0.78, 0.9), 'wd_duck': plain(0.42, 0.62, 0.66, 0.7), 'wd_oak': plain(0.55, 0.36, 0.2, 0.7),
    'wd_oak2': plain(0.46, 0.29, 0.16, 0.7), 'wd_white': plain(0.96, 0.96, 0.94, 0.4), 'wd_iron': plain(0.12, 0.12, 0.13, 0.5, 0.5),
    'wd_check': plain(0.85, 0.2, 0.2, 0.8), 'wd_paper': plain(0.97, 0.95, 0.88, 0.9), 'wd_crust': plain(0.8, 0.5, 0.2, 0.7),
    'wd_porcelain': plain(0.98, 0.97, 0.97, 0.15), 'wd_ink': plain(0.05, 0.05, 0.12, 0.6),
    'wd_flame': glow(1.0, 0.72, 0.3, 4.0, 0.3),
    'glass': dict(color=(0.6, 0.85, 1.0), alpha=0.18, shader='glass'),
    'lock': glow(1.0, 1.0, 1.0, 3.0),
    'hull_dark': plain(0.86, 0.8, 0.74, 0.4), 'accent': plain(1.0, 0.8, 0.38, 0.28, 0.65), 'trim': plain(0.86, 0.8, 0.74, 0.4),
}


def arch(w, h, n=8, y0=0.0, point=0.0):
    """An arch's outline in x, up: straight sides to where it turns, then round (or, with `point`, drawn up to a tip)."""
    r = w / 2
    pts = [(-r, y0), (r, y0)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((r * math.cos(a), h - r + r * math.sin(a) + point * math.sin(a) ** 6))
    return pts


def flat(m, pts, thick, y, mat, at=(0, 0)):
    """A flat shape on the wall: its outline in x and up, its back `y` in front of the wall (towards the room)."""
    m.prism([(p[0], p[1]) for p in pts], thick, at=(at[0], -y, at[1]), rot=(90, 0, 0), mat=mat)


def rays(m, cx, cz, r0, r1, n, y, mat, a0=0.0, a1=360.0, w=0.07, alt=0.75):
    """A sun's rays: thin wedges from r0 to r1, every other one shorter."""
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        r = r1 if k % 2 == 0 else r0 + (r1 - r0) * alt
        c, s = math.cos(a), math.sin(a)
        flat(m, [(cx + r0 * c - w * s, cz + r0 * s + w * c), (cx + r0 * c + w * s, cz + r0 * s - w * c), (cx + r * c, cz + r * s)][::-1],
             0.03, y, mat)


def crescent(m, cx, cz, r, y, mat, thick=0.04, full=0.55, n=12, turn=0.0):
    """A crescent moon lying on the wall: two arcs, the inner one pushed over by `full` of the radius."""
    out = []
    for k in range(n + 1):
        a = math.radians(90 + 180 * k / n)
        out.append((r * math.cos(a), r * math.sin(a)))
    for k in range(1, n):
        a = math.radians(270 - 180 * k / n)
        out.append((r * math.cos(a) * (1 - full), r * math.sin(a)))
    t = math.radians(turn)
    flat(m, [(cx + x * math.cos(t) - z * math.sin(t), cz + x * math.sin(t) + z * math.cos(t)) for x, z in out], thick, y, mat)


def star(m, cx, cz, r, y, mat, n=4):
    pts = []
    for k in range(n * 2):
        a = math.pi * k / n + math.pi / 2
        q = r if k % 2 == 0 else r * 0.28
        pts.append((cx + q * math.cos(a), cz + q * math.sin(a)))
    flat(m, pts, 0.02, y, mat)


# ---------------------------------------------------------------- walls
def wall_base(house, up=False):
    """What every wall of a house shares: the slab, a pilaster at the tile's left edge, the cornice, and at ground level
    a dado with its rail."""
    p = PAL[house]
    m = Mesh('wall')
    m.box((C, 0.3, 4.0), at=(0, 0.15, 2.0), mat=p['wall'])
    m.box((0.34, 0.1, 4.0), at=(-1.83, -0.05, 2.0), mat=p['wall2'], bevel=0.02)
    for x in (-1.92, -1.83, -1.74):
        m.box((0.035, 0.03, 3.3), at=(x, -0.112, 2.05), mat=p['metal'])
    m.box((0.44, 0.15, 0.16), at=(-1.78, -0.075, 3.76), mat=p['metal'], bevel=0.02)
    m.box((C, 0.08, 0.1), at=(0, -0.04, 3.93), mat=p['metal'])
    if not up:
        m.box((3.6, 0.05, 0.95), at=(0.18, -0.025, 0.5), mat=p['dado'])
        m.box((3.6, 0.09, 0.07), at=(0.18, -0.045, 1.0), mat=p['metal'])
        m.box((C, 0.1, 0.14), at=(0, -0.05, 0.07), mat=p['metal'])
    return m


def wall_house(house):
    """The common wall: an arched panel picked out in the house's second colour with a metal line round it; round-headed
    in the Sun house, drawn up to a point in the Moon house."""
    p = PAL[house]
    m = wall_base(house)
    tip = 0.0 if house == SUN else 0.35
    flat(m, arch(2.5, 2.3 - tip, y0=0, point=tip), 0.02, 0.0, p['metal'], at=(0.18, 1.2))
    flat(m, arch(2.36, 2.2 - tip, y0=0.07, point=tip), 0.03, 0.0, p['wall2'], at=(0.18, 1.2))
    return m


def wall_up(house):
    """Upper storeys: no dado, a long panel, a garland of discs (suns) or a scatter of stars."""
    p = PAL[house]
    m = wall_base(house, up=True)
    if house == SUN:
        for k in range(5):
            a = math.pi * k / 4
            m.cyl(0.13, 0.05, at=(0.18 + 1.35 * math.cos(a), -0.025, 2.9 - 0.75 * math.sin(a)), rot=(90, 0, 0), mat=p['metal'], seg=10)
    else:
        for k, (x, z, r) in enumerate(((-0.9, 2.9, 0.16), (0.3, 2.1, 0.24), (1.3, 3.1, 0.18), (1.0, 1.0, 0.13), (-0.8, 1.3, 0.2))):
            star(m, x, z, r, 0.0, 'wd_glow_star' if k % 2 else p['metal'])
    return m


def wall_crest(house):
    """The house's crest, a storey high: a rising sun with its face's rays, or the moon's phases round a crescent."""
    p = PAL[house]
    m = wall_base(house)
    if house == SUN:
        rays(m, 0.18, 2.3, 0.62, 1.42, 24, 0.0, p['metal'], w=0.075)
        m.cyl(0.56, 0.1, at=(0.18, -0.05, 2.3), rot=(90, 0, 0), mat=p['metal'], seg=24)
        m.cyl(0.44, 0.04, at=(0.18, -0.11, 2.3), rot=(90, 0, 0), mat=p['glow'], seg=24)
    else:
        crescent(m, 0.38, 2.35, 0.75, 0.0, p['glow'], full=0.5)
        m.ring(0.98, 0.035, at=(0.18, -0.03, 2.35), rot=(90, 0, 0), mat=p['metal'], seg=28, tseg=5)
        for k in range(8):
            a = math.pi * 2 * k / 8
            m.cyl(0.1, 0.05, at=(0.18 + 1.22 * math.cos(a), -0.025, 2.35 + 1.1 * math.sin(a)), rot=(90, 0, 0),
                  mat=p['metal'] if k % 2 else p['wall2'], seg=10)
    return m


def wall_glass(house, up=False):
    """A stained window lit from behind, round or pointed, in a metal frame."""
    p = PAL[house]
    m = wall_base(house, up)
    tip = 0.0 if house == SUN else 0.45
    z0 = 0.5 if up else 1.2
    h = 3.65 - z0
    flat(m, arch(2.2, h - tip, y0=0, point=tip), 0.06, 0.0, p['metal'], at=(0.18, z0))
    flat(m, arch(1.95, h - 0.24 - tip, y0=0, point=tip), 0.08, 0.0, p['glass'], at=(0.18, z0 + 0.12))
    m.box((0.05, 0.05, h - 0.3), at=(0.18, -0.1, z0 + h / 2), mat=p['metal'])
    m.box((1.95, 0.05, 0.05), at=(0.18, -0.1, z0 + h * 0.42), mat=p['metal'])
    m.box((2.5, 0.14, 0.1), at=(0.18, -0.07, z0 - 0.03), mat=p['metal'])
    return m


def wall_drape():
    """The theatre's wall: red velvet in heavy folds from a gilt pelmet."""
    p = PAL[SUN]
    m = wall_base(SUN, up=True)
    for k in range(9):
        m.cyl(0.21, 3.3, at=(-1.42 + k * 0.4, 0.06, 1.95), mat=p['cloth'], seg=8, caps=False)
    m.box((3.66, 0.15, 0.4), at=(0.17, -0.075, 3.55), mat=p['metal'], bevel=0.03)
    for k in range(9):
        m.ball(0.07, at=(-1.42 + k * 0.4, -0.08, 3.3), mat=p['metal'], seg=6)
    return m


def wall_letters():
    """The Letter Room's wall: pigeonholes from floor to cornice, every one crammed with drafts."""
    p = PAL[MOON]
    m = Mesh('wall')
    m.box((C, 0.3, 4.0), at=(0, 0.15, 2.0), mat=p['wood'])
    for i in range(9):
        m.box((0.05, 0.14, 3.75), at=(-2.0 + i * 0.5, -0.07, 1.95), mat=p['metal'])
    for j in range(9):
        m.box((C, 0.14, 0.05), at=(0, -0.07, 0.1 + j * 0.46), mat=p['wood'])
    import random
    rnd = random.Random(7)
    for i in range(8):
        for j in range(8):
            if rnd.random() < 0.9:
                h = rnd.uniform(0.14, 0.36)
                m.box((0.36, 0.1, h), at=(-1.75 + i * 0.5, -0.06, 0.13 + j * 0.46 + h / 2), rot=(0, rnd.uniform(-4, 4), 0),
                      mat='wd_paper' if rnd.random() < 0.8 else p['wall2'])
    m.box((C, 0.12, 0.12), at=(0, -0.06, 3.92), mat=p['metal'])
    return m


def wall_cottage():
    """The old cottage's outside: whitewash, a stone foot, ivy grown up one side."""
    m = Mesh('wall')
    m.box((C, 0.3, 4.0), at=(0, 0.15, 2.0), mat='wd_plaster')
    for k in range(5):
        m.box((0.78, 0.12, 0.42), at=(-1.6 + k * 0.8, -0.03, 0.2), mat='wd_pale', bevel=0.04)
    import random
    rnd = random.Random(3)
    for k in range(26):
        z = rnd.uniform(0.2, 3.7)
        m.ball(rnd.uniform(0.14, 0.24), at=(-1.75 + rnd.uniform(0, 0.25 + z * 0.3), -0.02, z), mat='wd_leaf', seg=6, scale=(1, 0.4, 1))
    for k in range(7):
        z = rnd.uniform(0.8, 3.5)
        m.ball(0.07, at=(-1.7 + rnd.uniform(0, 0.9), -0.12, z), mat='wd_blossom', seg=5)
    return m


def wall_kitchen(shelf):
    """The kitchen's wall: plaster over duck-egg boards, a rail; with `shelf`, a shelf of plates in pairs."""
    m = Mesh('wall')
    m.box((C, 0.3, 4.0), at=(0, 0.15, 2.0), mat='wd_plaster')
    m.box((C, 0.05, 1.2), at=(0, -0.025, 0.6), mat='wd_duck')
    for k in range(10):
        m.box((0.02, 0.02, 1.1), at=(-1.8 + k * 0.4, -0.055, 0.6), mat='wd_plaster')
    m.box((C, 0.1, 0.06), at=(0, -0.05, 1.22), mat='wd_oak')
    if shelf:
        m.box((3.0, 0.15, 0.05), at=(0, -0.075, 2.1), mat='wd_oak')
        for k in range(4):
            for s in (-1, 1):
                m.cyl(0.17, 0.02, at=(-1.12 + k * 0.75 + s * 0.13, -0.05, 2.3), rot=(80, 0, 0),
                      mat='wd_porcelain' if s < 0 else 'wd_duck', seg=14)
    return m


# ---------------------------------------------------------------- floors
def floor_house(house, inlay):
    """Polished stone laid in a chequer with a metal line; with `inlay`, a sun (or a star) let into the middle."""
    p = PAL[house]
    m = Mesh('floor')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.98, 1.98, 0.05), at=(i, j, -0.025), mat=p['floor'] if i * j > 0 else p['floor2'])
    m.box((C, C, 0.03), at=(0, 0, -0.035), mat=p['metal'])
    if inlay:
        n = 16 if house == SUN else 8
        pts = []
        for k in range(n * 2):
            a = math.pi * k / n
            r = (1.35 if k % 4 == 0 else 1.05) if k % 2 == 0 else (0.62 if house == SUN else 0.35)
            pts.append((r * math.cos(a), r * math.sin(a)))
        m.prism(pts, 0.008, at=(0, 0, 0.002), mat=p['metal'])
        m.cyl(0.42, 0.012, at=(0, 0, 0.008), mat=p['glow'], seg=20)
    return m


def floor_starry():
    """The Moon house's quiet floor: night marble with stars of light let into it."""
    m = Mesh('floor')
    m.box((C, C, 0.05), at=(0, 0, -0.025), mat='wd_night')
    for x, y, r in ((-1.4, 1.1, 0.05), (0.5, 1.6, 0.035), (1.5, -0.4, 0.05), (-0.3, -0.2, 0.03), (-1.1, -1.5, 0.04), (0.9, -1.5, 0.03)):
        m.cyl(r, 0.008, at=(x, y, 0.004), mat='wd_glow_star', seg=8)
    return m


def floor_carpet(house):
    p = PAL[house]
    m = Mesh('floor')
    m.box((C, C, 0.05), at=(0, 0, -0.025), mat=p['cloth'])
    for k in range(4):
        x, y = -1 + 2 * (k % 2), -1 + 2 * (k // 2)
        m.prism([(0.32, 0), (0, 0.32), (-0.32, 0), (0, -0.32)], 0.006, at=(x, y, 0.001), mat=p['metal'])
    return m


def floor_grass(seed, path=False):
    """The garden's: turf in two greens with small flowers; with `path`, round stepping stones across it."""
    import random
    rnd = random.Random(seed)
    m = Mesh('floor')
    m.box((C, C, 0.05), at=(0, 0, -0.025), mat='wd_grass')
    for k in range(6):
        m.cyl(rnd.uniform(0.3, 0.7), 0.01, at=(rnd.uniform(-1.3, 1.3), rnd.uniform(-1.3, 1.3), 0.004), mat='wd_grass2', seg=9)
    if path:
        for x, y in ((-1.3, -1.2), (0.0, -1.0), (1.3, -1.3), (-1.0, 0.1), (0.5, 0.3), (1.5, 0.1), (-1.4, 1.4), (0.0, 1.5), (1.3, 1.4)):
            m.cyl(0.55, 0.03, at=(x, y, 0.012), mat='wd_pale', seg=10, r2=0.5)
        return m
    for k in range(9):
        x, y = rnd.uniform(-1.8, 1.8), rnd.uniform(-1.8, 1.8)
        for j in range(3):
            m.box((0.012, 0.012, 0.2), at=(x + rnd.uniform(-0.07, 0.07), y + rnd.uniform(-0.07, 0.07), 0.1),
                  rot=(rnd.uniform(-20, 20), rnd.uniform(-20, 20), 0), mat='wd_leaf')
        m.ball(0.05, at=(x, y, 0.2), mat=('wd_blossom', 'wd_petal_y', 'wd_petal_w')[k % 3], seg=6, scale=(1, 1, 0.6))
    return m


def floor_bridge():
    """The garden's paving: pale flags, and down its middle a line, gold to one side, silver to the other."""
    m = Mesh('floor')
    for i in range(3):
        for j in range(3):
            m.box((1.31, 1.31, 0.05), at=(-1.333 + i * 1.333, -1.333 + j * 1.333, -0.025), mat='wd_pale')
    m.box((C, C, 0.03), at=(0, 0, -0.04), mat='wd_gold')
    return m


def floor_boards(stage=False):
    m = Mesh('floor')
    m.box((C, C, 0.03), at=(0, 0, -0.035), mat='wd_oak2')
    for k in range(10):
        m.box((0.385, C, 0.04), at=(-1.8 + k * 0.4, 0, -0.02), mat='wd_honey' if stage else ('wd_oak' if k % 3 else 'wd_oak2'))
    return m


# ---------------------------------------------------------------- ceilings
def ceil_house(house, lit):
    """A coffer: deep, its edge metal; lit, a sun (a ring of light round a disc) or a crescent and its stars in it."""
    p = PAL[house]
    m = Mesh('ceil')
    for s in (-1, 1):
        m.box((C, 0.5, 0.35), at=(0, s * 1.75, 0.175), mat=p['wall'])
        m.box((0.5, 3.0, 0.35), at=(s * 1.75, 0, 0.175), mat=p['wall'])
        m.box((3.0, 0.06, 0.06), at=(0, s * 1.5, 0.02), mat=p['metal'])
        m.box((0.06, 3.0, 0.06), at=(s * 1.5, 0, 0.02), mat=p['metal'])
    m.box((3.0, 3.0, 0.06), at=(0, 0, 0.36), mat=p['wall2'] if house == SUN else 'wd_night')
    if lit and house == SUN:
        m.cyl(0.5, 0.1, at=(0, 0, 0.26), mat=p['glow'], seg=20)
        for k in range(12):
            a = math.pi * k / 6
            m.box((0.6, 0.06, 0.04), at=(0.92 * math.cos(a), 0.92 * math.sin(a), 0.29), rot=(0, 0, math.degrees(a)), mat=p['metal'])
    elif lit:
        m.cyl(0.55, 0.08, at=(0, 0, 0.27), mat=p['glow'], seg=20)
        m.cyl(0.48, 0.09, at=(0.26, 0.0, 0.255), mat='wd_night', seg=20)
    if house == MOON:
        for x, y in ((-1.1, 0.9), (1.0, 1.1), (1.2, -0.8), (-0.9, -1.2), (0.1, -1.2)):
            m.cyl(0.035, 0.03, at=(x, y, 0.32), mat='wd_glow_star', seg=6)
    return m


def ceil_beam(lit):
    m = Mesh('ceil')
    m.box((C, C, 0.06), at=(0, 0, 0.03), mat='wd_plaster')
    for x in (-1.3, 0, 1.3):
        m.box((0.2, C, 0.26), at=(x, 0, -0.12), mat='wd_oak2', bevel=0.02)
    if lit:
        m.cyl(0.01, 0.9, at=(0.6, 0, -0.45), mat='wd_iron', seg=5)
        m.cyl(0.28, 0.2, at=(0.6, 0, -0.8), r2=0.07, mat='wd_duck', seg=14)
        m.ball(0.09, at=(0.6, 0, -0.9), mat='wd_flame', seg=8)
    return m


TILES = {
    'wall_wd_kitchen': lambda: wall_kitchen(False), 'wall_wd_kitchen_shelf': lambda: wall_kitchen(True),
    'wall_wd_cottage': wall_cottage, 'wall_wd_drape': wall_drape, 'wall_wd_letters': wall_letters,
    'floor_wd_starry': floor_starry, 'floor_wd_grass': lambda: floor_grass(1), 'floor_wd_grass2': lambda: floor_grass(2),
    'floor_wd_stones': lambda: floor_grass(3, True), 'floor_wd_flags': floor_bridge,
    'floor_wd_boards': lambda: floor_boards(), 'floor_wd_stage': lambda: floor_boards(True),
    'ceil_wd_beam': lambda: ceil_beam(False), 'ceil_wd_beam_lit': lambda: ceil_beam(True),
}
for _h in (SUN, MOON):
    TILES.update({
        'wall_wd_%s' % _h: lambda h=_h: wall_house(h), 'wall_wd_%s_up' % _h: lambda h=_h: wall_up(h),
        'wall_wd_%s_crest' % _h: lambda h=_h: wall_crest(h), 'wall_wd_%s_glass' % _h: lambda h=_h: wall_glass(h),
        'wall_wd_%s_glass_up' % _h: lambda h=_h: wall_glass(h, True),
        'floor_wd_%s' % _h: lambda h=_h: floor_house(h, False), 'floor_wd_%s_inlay' % _h: lambda h=_h: floor_house(h, True),
        'floor_wd_%s_carpet' % _h: lambda h=_h: floor_carpet(h),
        'ceil_wd_%s' % _h: lambda h=_h: ceil_house(h, False), 'ceil_wd_%s_lit' % _h: lambda h=_h: ceil_house(h, True)})
TILE_META = {
    'ceil_wd_sun_lit': dict(light=dict(color=[1.0, 0.8, 0.52], energy=1.0, range=13, at=[0, -0.5, 0])),
    'ceil_wd_moon_lit': dict(light=dict(color=[0.55, 0.68, 1.0], energy=1.4, range=13, at=[0, -0.5, 0])),
    'ceil_wd_beam_lit': dict(light=dict(color=[1.0, 0.8, 0.55], energy=1.2, range=10, at=[0.6, -1.1, 0])),
}


# ---------------------------------------------------------------- doors
def door_frame(m, mat, mat2, w=2.6, h=3.1):
    side = (C - w) / 2
    for s in (-1, 1):
        m.box((side, 0.7, C), at=(s * (w / 2 + side / 2), 0, C / 2), mat=mat)
        m.box((0.12, 0.8, h), at=(s * (w / 2 + 0.05), 0, h / 2), mat=mat2, bevel=0.02)
    m.box((w, 0.7, C - h), at=(0, 0, h + (C - h) / 2), mat=mat)
    m.box((w + 0.3, 0.8, 0.12), at=(0, 0, h + 0.05), mat=mat2, bevel=0.02)


def door_house(house):
    """A palace's double doors: half the crest on each leaf, so opening them parts the sun (or the moon)."""
    p = PAL[house]
    f = Mesh('frame')
    door_frame(f, p['wall'], p['metal'])
    for s in (-1, 1):
        f.cyl(0.13, 0.06, at=(0, s * 0.4, 3.55), rot=(90, 0, 0), mat='lock', seg=14)
        f.ring(0.2, 0.04, at=(0, s * 0.4, 3.55), rot=(90, 0, 0), mat=p['metal'], seg=16, tseg=5)
    objs = [f.to_object()]
    for side, nm in ((-1, 'leaf_l'), (1, 'leaf_r')):
        m = Mesh(nm)
        m.box((1.3, 0.16, 3.1), at=(side * 0.65, 0, 1.55), mat=p['dado'])
        for s in (-1, 1):
            m.box((1.1, 0.03, 2.9), at=(side * 0.65, s * 0.09, 1.55), mat=p['wall2'])
            half = []
            for k in range(13):
                a = math.radians(-90 + 180 * k / 12)
                r = 0.95 if k % 2 == 0 else 0.6
                if house == MOON:
                    r = 0.85
                half.append((side * r * math.cos(a), r * math.sin(a)))
            if side < 0:
                half = half[::-1]
            m.prism(half, 0.04, at=(0, s * 0.105 + (0.02 if s > 0 else -0.02) + (0.02 if s > 0 else 0.02), 1.7), rot=(90, 0, 0), mat=p['metal'])
            m.box((0.05, 0.1, 0.6), at=(side * 0.12, s * 0.16, 1.2), mat=p['glow'])
        objs.append(m.to_object())
    return dict(objects=objs, meta=dict(type='door', time=0.5, sound='door_slide',
                                        parts={'leaf_l': dict(move=(-1.28, 0, 0)), 'leaf_r': dict(move=(1.28, 0, 0), delay=0.08)}))


def door_kitchen():
    """The kitchen door: boards, painted duck-egg blue a long time ago, a latch worn bright, and two keyholes side by side,
    one in a gold plate and one in a silver. It swings in on strap hinges. The only door here that does not slide."""
    f = Mesh('frame')
    door_frame(f, 'wd_plaster', 'wd_oak', w=1.5, h=2.4)
    f.box((1.9, 1.0, 0.08), at=(0, 0, 2.62), mat='wd_oak2', rot=(0, 0, 0))
    for s in (-1, 1):
        f.box((0.12, 0.1, 0.3), at=(1.05, s * 0.4, 2.1), mat='wd_iron')
        f.ball(0.08, at=(1.05, s * 0.45, 1.95), mat='lock', seg=10)
    m = Mesh('leaf')
    for k in range(5):
        m.box((0.29, 0.07, 2.38), at=(-0.6 + k * 0.3, 0, 1.2), mat='wd_duck', bevel=0.012)
    for s in (-1, 1):
        for z in (0.5, 1.9):
            m.box((1.2, 0.03, 0.09), at=(-0.13, s * 0.045, z), mat='wd_iron')
        m.box((0.1, 0.03, 0.17), at=(0.44, s * 0.05, 1.2), mat='wd_gold', bevel=0.01)
        m.box((0.1, 0.03, 0.17), at=(0.59, s * 0.05, 1.2), mat='wd_silver', bevel=0.01)
        for x in (0.44, 0.59):
            m.box((0.02, 0.03, 0.07), at=(x, s * 0.055, 1.2), mat='wd_ink')
        m.cyl(0.03, 0.12, at=(0.52, s * 0.09, 1.03), rot=(90, 0, 0), mat='wd_porcelain', seg=10)
        m.ball(0.055, at=(0.52, s * 0.15, 1.03), mat='wd_porcelain', seg=10)
    objs = [f.to_object(), m.to_object(origin=(-0.75, 0, 0))]
    return dict(objects=objs, meta=dict(type='door', time=1.1, sound='door_heavy', parts={'leaf': dict(rot_axis=(0, 0, 1), rot_deg=100)}))


def door_secret(house):
    """A door that is not one: the house's own wall (the Letter Room's pigeonholes, or the sun's crest) on a leaf that
    sinks into the floor. What gives it away is the floor in front of it, walked bare."""
    p = PAL[house]
    f = Mesh('frame')
    for s in (-1, 1):
        f.box((0.36, 0.7, C), at=(s * 1.82, 0, C / 2), mat=p['wood'] if house == MOON else p['wall2'])
        f.box((0.05, 0.76, C), at=(s * 1.62, 0, C / 2), mat=p['metal'])
    f.box((3.28, 0.7, 0.3), at=(0, 0, 3.85), mat=p['metal'])
    m = Mesh('leaf')
    m.box((3.26, 0.2, 3.7), at=(0, 0, 1.85), mat=p['wood'] if house == MOON else p['wall'])
    for s in (-1, 1):
        if house == MOON:
            for i in range(7):
                for j in range(8):
                    m.box((0.34, 0.06, 0.2 + 0.03 * ((i * 3 + j) % 4)), at=(-1.38 + i * 0.46, s * 0.12, 0.25 + j * 0.46), mat='wd_paper')
        else:
            m.push(R(0, 0, 0 if s < 0 else 180))
            m.push(T(-0.18, -0.1, -0.2))
            rays(m, 0.18, 2.0, 0.6, 1.4, 20, 0.0, p['metal'], w=0.07)
            m.cyl(0.52, 0.06, at=(0.18, -0.03, 2.0), rot=(90, 0, 0), mat=p['glow'], seg=20)
            m.pop()
            m.pop()
    return dict(objects=[f.to_object(), m.to_object()],
                meta=dict(type='door', time=1.0, sound='door_heavy', parts={'leaf': dict(move=(0, 0, -3.75))}))


def window(house):
    """The window over a house's front door: a wide clear pane in a metal frame, so whoever sits behind it sees out. The
    cottage's (house None): small panes in white wood, a sill."""
    p = PAL[house] if house else dict(wall='wd_plaster', metal='wd_white', wall2='wd_duck')
    w, z0, z1 = (3.2, 0.7, 3.3) if house else (2.2, 1.0, 2.5)
    side = (C - w) / 2
    m = Mesh('window')
    for s in (-1, 1):
        m.box((side, 0.7, C), at=(s * (w / 2 + side / 2), 0, C / 2), mat=p['wall'])
        m.box((0.1, 0.8, z1 - z0), at=(s * w / 2, 0, (z0 + z1) / 2), mat=p['metal'], bevel=0.02)
    m.box((w, 0.7, z0), at=(0, 0, z0 / 2), mat=p['wall'])
    m.box((w, 0.7, C - z1), at=(0, 0, (z1 + C) / 2), mat=p['wall'])
    m.box((w + 0.3, 0.95, 0.1), at=(0, 0, z0), mat=p['metal'], bevel=0.02)
    m.box((w + 0.3, 0.8, 0.1), at=(0, 0, z1), mat=p['metal'], bevel=0.02)
    for x in ((-w / 6, w / 6) if house else (0,)):
        m.box((0.05, 0.1, z1 - z0), at=(x, 0, (z0 + z1) / 2), mat=p['metal'])
    m.box((w, 0.1, 0.05), at=(0, 0, z1 - 0.7 if house else (z0 + z1) / 2), mat=p['metal'])
    m.box((w, 0.03, z1 - z0), at=(0, 0, (z0 + z1) / 2), mat='glass')
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def column(house, storeys):
    """A column: fluted cream with a gold sunflower capital, or night marble wound with a silver ribbon and a star at each turn."""
    p = PAL[house]
    h = 4.0 * storeys
    m = Mesh('wd_column')
    m.box((1.1, 1.1, 0.35), at=(0, 0, 0.175), mat=p['dado'], bevel=0.03)
    m.ring(0.46, 0.08, at=(0, 0, 0.42), mat=p['metal'], seg=18, tseg=6)
    m.cyl(0.42, h - 0.9, at=(0, 0, 0.4 + (h - 0.9) / 2), r2=0.36, mat=p['wall'] if house == SUN else 'wd_night', seg=14)
    if house == SUN:
        for k in range(8):
            a = math.pi * k / 4
            m.box((0.05, 0.05, h - 1.3), at=(0.41 * math.cos(a), 0.41 * math.sin(a), h / 2), rot=(0, 0, math.degrees(a)), mat=p['metal'])
        for k in range(12):
            a = math.pi * k / 6
            m.ball(0.2, at=(0.45 * math.cos(a), 0.45 * math.sin(a), h - 0.45), mat=p['wall2'], seg=6, scale=(1, 0.4, 1.2), rot=(0, 0, math.degrees(a)))
    else:
        n = 14 * storeys
        m.tube([(0.44 * math.cos(k * 0.6), 0.44 * math.sin(k * 0.6), 0.5 + (h - 1.1) * k / n) for k in range(n + 1)], 0.04, mat=p['metal'], seg=5)
        for k in range(3 * storeys):
            a = k * 2.1
            m.ball(0.07, at=(0.45 * math.cos(a), 0.45 * math.sin(a), 0.9 + k * 1.25), mat='wd_glow_star', seg=6)
    m.cyl(0.4, 0.3, at=(0, 0, h - 0.35), r2=0.6, mat=p['metal'], seg=14)
    m.box((1.2, 1.2, 0.2), at=(0, 0, h - 0.1), mat=p['metal'], bevel=0.03)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Column', solid=(1.0, h, 1.0)))


DOORS = {'wd_window_sun': lambda: window(SUN), 'wd_window_moon': lambda: window(MOON), 'wd_window_cottage': lambda: window(None),
         **{'wd_column_%s_%d' % (_h, _n): (lambda h=_h, n=_n: column(h, n)) for _h in (SUN, MOON) for _n in (1, 2, 3)},
         'door_wd_sun': lambda: door_house(SUN), 'door_wd_moon': lambda: door_house(MOON), 'door_wd_kitchen': door_kitchen,
         'door_wd_secret_sun': lambda: door_secret(SUN), 'door_wd_secret_moon': lambda: door_secret(MOON)}

import kits_wonders_court, kits_wonders_house         # noqa: E402  (they use the helpers above)
KITS = {'wonders': dict(tiles=TILES, meta=TILE_META, mats=MATS,
                        props={**DOORS, **kits_wonders_court.PROPS, **kits_wonders_house.PROPS})}
