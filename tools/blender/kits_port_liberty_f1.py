"""kits_port_liberty_f1.py - Port Liberty's Floor One (Section 2 of the design doc "Port Liberty: level spec"): the
Central Atrium, the House of Affections (pink) and the Chemical Republic (blue). Its floors and ceilings, its furniture
(overstuffed sofas, recliners, triangular tables, neon cubicles and partitions, vanities, costume racks, planters, the
chemical fountain, the bar and its stools, the pill counter, the guest escalator and the staff lift), the wall panels
the level's systems are worked from (garden lights, fountain valves, vents, a keypad), and the doses and quest items
lying about. The cast and the creatures are kits_port_liberty_cast.py. Part of the Port Liberty kit.

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y; a wall-mounted one (mount "wall") has its back on the wall at y = 0. An item is centred on its own middle.
"""
import math
import random
from mz import Mesh
import kits_grand as G
from tiles import C, H

P, LAMP = G.P, G.LAMP
BLUE = (0.25, 0.6, 1.0)
PINKL = (1.0, 0.35, 0.7)
GOLD = (1.0, 0.75, 0.4)
MATS = {
    'pl_blue':       dict(color=(0.2, 0.45, 0.85), metal=0.1, rough=0.4, shader='worn', grime=0.3),
    'pl_blue_tile':  dict(color=(0.55, 0.72, 0.92), metal=0.1, rough=0.15, shader='worn', grime=0.3),
    'pl_neon_blue':  dict(color=(0.3, 0.65, 1.0), emit=(0.25, 0.6, 1.0), energy=4.0, shader='glow'),
    'pl_chem':       dict(color=(0.25, 0.75, 1.0), metal=0.0, rough=0.05, alpha=0.55, shader='glass'),
    'pl_chem_glow':  dict(color=(0.35, 0.9, 1.0), emit=(0.3, 0.85, 1.0), energy=2.2, shader='glow'),
    'pl_turf':       dict(color=(0.12, 0.3, 0.16), metal=0.0, rough=0.95, shader='worn', grime=0.4),
    'pl_leaf':       dict(color=(0.2, 0.55, 0.3), metal=0.1, rough=0.45),                  # plastic leaves
    'pl_gilt':       dict(color=(0.85, 0.62, 0.25), metal=0.9, rough=0.25, shader='worn', grime=0.3),
    'pl_wood':       dict(color=(0.22, 0.11, 0.06), metal=0.0, rough=0.45),
    'pl_mirror':     dict(color=(0.75, 0.8, 0.85), metal=1.0, rough=0.04),
    'pl_red_neon':   dict(color=(1.0, 0.2, 0.3), emit=(1.0, 0.15, 0.25), energy=3.5, shader='glow'),
    'pl_satin':      dict(color=(0.75, 0.35, 0.55), metal=0.05, rough=0.55),
}


# ---------------------------------------------------------------- floors and ceilings
def floor_pl_blue(seed):
    """The Chemical Republic's floor: pale blue tiles, a blue disc where four meet."""
    m = Mesh('floor')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.97, 1.97, 0.04), at=(i, j, -0.02), mat='pl_blue_tile', bevel=0.004)
    m.cyl(0.16, 0.01, at=(0, 0, 0.005), mat='pl_blue', seg=16)
    return m


def floor_pl_turf(seed):
    """The Moonlight Garden: plastic turf with a stepping-stone path wandering over it."""
    rnd = random.Random(seed)
    m = Mesh('floor')
    m.box((C, C, 0.06), at=(0, 0, -0.03), mat='pl_turf')
    for k in range(4):
        m.cyl(0.28, 0.03, at=(rnd.uniform(-1.4, 1.4), -1.5 + k, 0.015), mat='pl_concrete', seg=10)
    return m


def ceil_pl_neon_blue(seed):
    """The Chemical Republic's ceiling: a ring of blue neon in each coffer."""
    m = Mesh('ceil')
    for y in (-2, 2):
        m.box((C, 0.4, 0.5), at=(0, y, 0.25), mat='pl_concrete_d')
    for x in (-2, 2):
        m.box((0.4, C, 0.5), at=(x, 0, 0.25), mat='pl_concrete_d')
    m.box((C, C, 0.1), at=(0, 0, 0.55), mat='pl_concrete')
    m.ring(0.9, 0.035, at=(0, 0, 0.35), mat='pl_neon_blue', seg=32, tseg=6)
    return m


def ceil_pl_moon(seed):
    """The Moonlight Garden's ceiling: dark blue, a painted moon gone grey, its lamps out."""
    m = Mesh('ceil')
    m.box((C, C, 0.1), at=(0, 0, 0.05), mat='pl_dark')
    m.cyl(0.6, 0.04, at=(0.8, -0.6, -0.02), mat='pl_concrete_d', seg=20)
    return m


TILES = {
    'floor_pl_blue': lambda: floor_pl_blue(1), 'floor_pl_turf': lambda: floor_pl_turf(1),
    'floor_pl_turf2': lambda: floor_pl_turf(2), 'ceil_pl_neon_blue': lambda: ceil_pl_neon_blue(1),
    'ceil_pl_moon': lambda: ceil_pl_moon(1),
}
TILE_META = {
    'ceil_pl_neon_blue': dict(light=dict(color=[0.7, 0.85, 1.0], energy=1.2, range=10, at=[0, -0.5, 0])),
    'ceil_pl_moon': dict(light=dict(color=[0.75, 0.82, 1.0], energy=1.4, range=11, at=[0, -0.6, 0])),      # moonlight, when the garden's circuit is on
}


# ---------------------------------------------------------------- the House of Affections
def sofa():
    """An overstuffed sofa in pink satin, buttoned deep, gilt feet: Age of Wonders comfort for two mercenaries."""
    m = Mesh('pl_sofa')
    m.box((2.2, 0.9, 0.42), at=(0, 0, 0.32), mat='pl_satin', bevel=0.12)
    m.box((2.2, 0.32, 0.7), at=(0, 0.34, 0.75), mat='pl_satin', bevel=0.14)                 # the back
    for s in (-1, 1):
        m.box((0.3, 0.9, 0.55), at=(s * 1.05, 0, 0.5), mat='pl_satin', bevel=0.13)
        for y in (-0.35, 0.35):
            m.cyl(0.05, 0.12, at=(s * 0.95, y, 0.06), mat='pl_gilt', seg=8)
    for x in (-0.6, 0.0, 0.6):
        m.ball(0.03, at=(x, 0.18, 0.85), mat='pl_gilt', seg=6)
    return P(m, 'Overstuffed Sofa', (2.3, 1.1, 1.0))


def recliner():
    """A reclining armchair, its foot-rest up and its back down, as if somebody just left it."""
    m = Mesh('pl_recliner')
    m.box((0.95, 0.85, 0.4), at=(0, 0, 0.3), mat='pl_satin', bevel=0.1)
    m.box((0.95, 0.3, 0.85), at=(0, 0.42, 0.75), rot=(-22, 0, 0), mat='pl_satin', bevel=0.12)
    m.box((0.8, 0.55, 0.12), at=(0, -0.65, 0.36), rot=(12, 0, 0), mat='pl_satin', bevel=0.05)
    for s in (-1, 1):
        m.box((0.18, 0.85, 0.5), at=(s * 0.48, 0, 0.5), mat='pl_satin', bevel=0.08)
    m.box((0.1, 0.06, 0.06), at=(0.58, -0.2, 0.62), mat='pl_gilt')                          # its lever
    return P(m, 'Recliner', (1.1, 1.2, 1.4))


def tri_table():
    """A triangular cocktail table of black glass on a gilt stem: three drinks, three chairs, no arguments."""
    m = Mesh('pl_tri_table')
    m.prism([(0, 0.62), (-0.55, -0.32), (0.55, -0.32)], 0.04, at=(0, 0, 0.72), mat='pl_dark', bevel=0.01)
    m.prism([(0, 0.66), (-0.58, -0.34), (0.58, -0.34)], 0.015, at=(0, 0, 0.7), mat='pl_gilt')
    m.cyl(0.05, 0.7, at=(0, 0, 0.35), mat='pl_gilt', seg=10)
    m.cyl(0.3, 0.04, at=(0, 0, 0.02), mat='pl_gilt', seg=12)
    m.cyl(0.04, 0.12, at=(0.1, 0.05, 0.8), mat='pl_chem', seg=8)                            # a drink left
    return P(m, 'Triangular Table', (1.2, 0.8, 1.0))


def cubicle():
    """A privacy cubicle against the wall: a curved booth under a red neon arch, its curtain half drawn. Companions'
    conversation booths; nothing more."""
    m = Mesh('pl_cubicle')
    w = 2.4
    m.box((w, 0.2, 2.6), at=(0, 1.0, 1.3), mat='pl_velvet')                                  # the back
    m.box((w - 0.2, 0.7, 0.42), at=(0, 0.55, 0.25), mat='pl_satin', bevel=0.1)             # the seat
    for s in (-1, 1):
        m.box((0.15, 1.3, 2.7), at=(s * w / 2, 0.45, 1.35), mat='pl_dark', bevel=0.03)
    m.tube([(-w / 2, -0.2, 2.6), (-w / 4, -0.2, 3.05), (w / 4, -0.2, 3.05), (w / 2, -0.2, 2.6)], 0.05,
           mat='pl_red_neon', seg=6)
    for k in range(6):                                                                       # the curtain, gathered
        m.cyl(0.07, 2.5, at=(-w / 2 + 0.18 + k * 0.1, -0.15, 1.35), mat='pl_velvet', seg=6)
    return P(m, 'Neon Cubicle', (2.5, 3.2, 1.4), light=LAMP((0, -0.4, 2.6), 0.6, 4.5, (1.0, 0.3, 0.4)))


def partition():
    """A privacy partition: three tall panels of frosted pink glass in a gilt frame."""
    m = Mesh('pl_partition')
    for k in (-1, 0, 1):
        m.box((0.7, 0.04, 1.9), at=(k * 0.72, 0, 1.05), rot=(0, 0, k * 12), mat='pane')
        m.box((0.74, 0.06, 0.05), at=(k * 0.72, 0, 2.02), rot=(0, 0, k * 12), mat='pl_gilt')
        m.box((0.74, 0.06, 0.05), at=(k * 0.72, 0, 0.1), rot=(0, 0, k * 12), mat='pl_gilt')
    return P(m, 'Privacy Partition', (2.2, 2.1, 0.5), blocks=False)


def vanity():
    """A vanity against the wall: a round mirror ringed with bulbs over a little table of bottles and brushes."""
    m = Mesh('pl_vanity')
    m.box((1.4, 0.5, 0.06), at=(0, 0.1, 0.78), mat='pl_cream', bevel=0.02)
    for s in (-1, 1):
        m.box((0.35, 0.45, 0.72), at=(s * 0.5, 0.1, 0.38), mat='pl_cream', bevel=0.03)
    m.cyl(0.5, 0.04, at=(0, 0.33, 1.6), rot=(90, 0, 0), mat='pl_mirror', seg=24)
    m.ring(0.55, 0.035, at=(0, 0.3, 1.6), rot=(90, 0, 0), mat='pl_gilt', seg=24, tseg=6)
    for k in range(10):
        a = k * 2 * math.pi / 10
        m.ball(0.04, at=(0.6 * math.cos(a), 0.27, 1.6 + 0.6 * math.sin(a)), mat='pl_neon_warm', seg=6)
    for x, h in ((-0.4, 0.16), (-0.25, 0.1), (0.3, 0.13)):
        m.cyl(0.035, h, at=(x, 0.0, 0.81 + h / 2), mat='pl_chem', seg=8)
    return P(m, 'Vanity', (1.5, 2.2, 0.6), light=LAMP((0, -0.3, 1.6), 0.5, 4.0, GOLD))


def costume_rack():
    """A rolling rack of costumes: sequins, a cape, a uniform with too much braid."""
    rnd = random.Random(7)
    m = Mesh('pl_costume_rack')
    m.cyl(0.025, 1.7, at=(0, 0, 1.7), rot=(0, 90, 0), mat='pl_gilt', seg=6)
    for s in (-1, 1):
        m.cyl(0.025, 1.7, at=(s * 0.85, 0, 0.85), mat='pl_gilt', seg=6)
        m.box((0.05, 0.5, 0.04), at=(s * 0.85, 0, 0.06), mat='pl_gilt')
    for k in range(7):
        mat = rnd.choice(['pl_satin', 'pl_velvet', 'pl_pink', 'pl_fabric', 'pl_blue'])
        m.box((0.08, 0.5, rnd.uniform(0.8, 1.2)), at=(-0.7 + k * 0.23, 0, 1.08), mat=mat, bevel=0.03)
    return P(m, 'Costume Rack', (1.8, 1.8, 0.6))


def planter():
    """A planter of artificial greenery: a concrete box, plastic ferns and one lily, a little dusty."""
    rnd = random.Random(3)
    m = Mesh('pl_planter')
    m.box((1.2, 1.2, 0.6), at=(0, 0, 0.3), mat='pl_concrete', bevel=0.04)
    m.box((1.1, 1.1, 0.04), at=(0, 0, 0.58), mat='pl_turf')
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.05, 0.4)
        x, y = r * math.cos(a), r * math.sin(a)
        m.tube([(x, y, 0.6), (x * 1.4, y * 1.4, 1.1), (x * 2.0, y * 2.0, 1.25)], 0.035, mat='pl_leaf', seg=5)
        m.ball(0.12, at=(x * 2.0, y * 2.0, 1.25), mat='pl_leaf', seg=6, scale=(1.4, 0.5, 0.3))
    m.ball(0.1, at=(0.1, 0.1, 1.35), mat='pl_pink', seg=8)
    return P(m, 'Planter', (1.3, 1.4, 1.3))


def bench():
    """A low upholstered bench with gilt legs: somewhere to wait for the escalator, or a companion."""
    m = Mesh('pl_bench')
    m.box((1.8, 0.6, 0.2), at=(0, 0, 0.42), mat='pl_satin', bevel=0.07)
    for x in (-0.75, 0.75):
        for y in (-0.22, 0.22):
            m.cyl(0.035, 0.34, at=(x, y, 0.17), mat='pl_gilt', seg=6)
    return P(m, 'Bench', (1.9, 0.6, 0.7))


def podium():
    """Lieutenant Lovelace's podium: a pink drum with a gilt rim and a microphone on a goose-neck."""
    m = Mesh('pl_podium')
    m.cyl(0.7, 0.3, at=(0, 0, 0.15), mat='pl_pink', seg=20)
    m.cyl(0.72, 0.04, at=(0, 0, 0.3), mat='pl_gilt', seg=20)
    m.tube([(0.4, -0.3, 0.3), (0.45, -0.35, 1.2), (0.25, -0.45, 1.5)], 0.02, mat='pl_steel', seg=5)
    m.ball(0.05, at=(0.24, -0.47, 1.52), mat='pl_dark', seg=8)
    return P(m, 'Podium', (1.4, 0.4, 1.4), blocks=False)


# ---------------------------------------------------------------- the Chemical Republic
def fountain():
    """The chemical fountain, the Chemical Republic's landmark: three tiers of brass and blue glass seven metres across,
    the basin cracked and a glowing blue spill running out of it, seen from across the plaza."""
    m = Mesh('pl_fountain')
    k = 1.9                                                                                   # the whole drawn larger
    m.lathe([(0.02, 0.0), (1.7 * k, 0.0), (1.75 * k, 0.1), (1.75 * k, 0.6), (1.6 * k, 0.65), (1.55 * k, 0.2), (0.02, 0.2)],
            mat='pl_gilt', seg=32)
    m.cyl(1.55 * k, 0.08, at=(0, 0, 0.48), mat='pl_chem', seg=32)                          # the basin's pool
    m.cyl(0.18 * k, 2.6 * k, at=(0, 0, 1.3 * k), mat='pl_gilt', seg=12)
    for z, r in ((1.25, 0.95), (2.05, 0.6), (2.7, 0.32)):                                    # the tiers
        z, r = z * k, r * k
        m.lathe([(0.02, 0.0), (r, 0.0), (r + 0.08, 0.18), (r - 0.08, 0.24), (0.02, 0.15)], at=(0, 0, z), mat='pl_gilt', seg=24)
        m.cyl(r - 0.08, 0.05, at=(0, 0, z + 0.18), mat='pl_chem_glow', seg=24)
        for n in range(10):                                                                  # what spills over the rim
            a = n * math.pi / 5
            m.cyl(0.05, 0.6, at=((r + 0.08) * math.cos(a), (r + 0.08) * math.sin(a), z - 0.25), mat='pl_chem', seg=6)
    m.ball(0.38, at=(0, 0, 3.05 * k), mat='pl_chem_glow', seg=14)
    m.box((0.15, 0.9, 0.55), at=(1.62 * k, -1.1, 0.4), rot=(0, 0, 30), mat='pl_dark')       # the crack
    m.cyl(2.0, 0.02, at=(4.0, -2.2, 0.01), mat='pl_chem_glow', seg=18)                     # the spill
    return P(m, 'Chemical Fountain', (6.8, 6.0, 6.8), light=LAMP((0, 0, 4.2), 3.5, 18.0, BLUE))


def spill():
    """A glowing chemical puddle on the floor, where a fountain has leaked. It stops nothing."""
    rnd = random.Random(5)
    m = Mesh('pl_spill')
    for k in range(4):
        m.cyl(rnd.uniform(0.35, 0.8), 0.015, at=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0.008),
              mat='pl_chem_glow', seg=14)
    return P(m, 'Chemical Spill', (2.0, 0.02, 2.0), blocks=False)


def bar():
    """The bar: a long counter of brass and blue-lit glass, bottles on a shelf behind (the bartender stands between)."""
    m = Mesh('pl_bar')
    w = 4.2
    m.box((w, 0.8, 1.05), at=(0, 0, 0.52), mat='pl_wood', bevel=0.04)
    m.box((w + 0.1, 0.9, 0.06), at=(0, 0, 1.08), mat='pl_gilt', bevel=0.02)
    m.box((w - 0.2, 0.02, 0.5), at=(0, -0.41, 0.55), mat='pl_neon_blue')                    # the lit front
    m.cyl(0.03, w, at=(0, -0.55, 0.2), rot=(0, 90, 0), mat='pl_gilt', seg=6)               # the foot rail
    rnd = random.Random(11)
    for k in range(12):                                                                      # what is left on the bar
        if rnd.random() < 0.4:
            m.cyl(0.035, 0.22, at=(-w / 2 + 0.3 + k * 0.33, 0.1, 1.22), mat='pl_chem', seg=8)
    return P(m, 'Bar Counter', (w + 0.1, 1.15, 0.9), light=LAMP((0, -0.6, 1.2), 0.5, 4.0, BLUE))


def stool():
    """A bar stool: a padded brass drum on a column."""
    m = Mesh('pl_stool')
    m.cyl(0.22, 0.12, at=(0, 0, 0.78), mat='pl_satin', seg=14)
    m.cyl(0.04, 0.72, at=(0, 0, 0.38), mat='pl_gilt', seg=8)
    m.cyl(0.25, 0.04, at=(0, 0, 0.02), mat='pl_gilt', seg=14)
    m.ring(0.17, 0.015, at=(0, 0, 0.35), mat='pl_gilt', seg=14, tseg=4)
    return P(m, 'Bar Stool', (0.5, 0.85, 0.5), blocks=False)


def pill_counter():
    """A self-service pill counter against the wall: a bank of little glass drawers lit blue, a coin slot, a smiling
    pill on top. Runs on power: drained, it goes dark."""
    m = Mesh('pl_pill_counter')
    m.box((2.0, 0.7, 1.0), at=(0, 0.1, 0.5), mat='pl_cream', bevel=0.04)
    m.box((2.0, 0.35, 1.3), at=(0, 0.28, 1.65), mat='pl_cream', bevel=0.03)
    for i in range(6):
        for j in range(3):
            m.box((0.26, 0.04, 0.3), at=(-0.75 + i * 0.3, 0.08, 1.2 + j * 0.38), mat='screen')
    m.box((0.12, 0.03, 0.2), at=(0.75, -0.26, 0.85), mat='pl_dark')
    m.ball(0.18, at=(0, 0.2, 2.45), mat='pl_blue', seg=12, scale=(2.0, 0.8, 0.9))           # the smiling pill
    m.box((0.18, 0.02, 0.03), at=(0, 0.05, 2.43), mat='pl_cream')
    return P(m, 'Pill Counter', (2.1, 2.7, 0.9), dark=['screen'], light=LAMP((0, -0.5, 1.6), 0.5, 4.0, BLUE))


def escalator():
    """The guest escalator to Floor Two, along the wall: a gilt-sided moving stair rising into a dark doorway high on
    the wall, a velvet rope across its foot."""
    m = Mesh('pl_escalator')
    L, rise, w = 7.0, 4.2, 1.6
    ang = math.degrees(math.atan2(rise, L - 2.0))
    m.box((1.0, w, 0.3), at=(L / 2 - 0.5, -0.9, 0.15), mat='pl_steel')                      # the foot, east
    m.box((L - 2.0, w, 0.35), at=(0, -0.9, rise / 2 + 0.1), rot=(0, ang, 0), mat='pl_steel')
    for s in (-1, 1):                                                                        # the gilt sides and handrails
        m.box((L - 1.8, 0.1, 1.0), at=(0, -0.9 + s * (w / 2), rise / 2 + 0.55), rot=(0, ang, 0), mat='pl_gilt')
        m.box((L - 1.6, 0.12, 0.08), at=(0, -0.9 + s * (w / 2), rise / 2 + 1.1), rot=(0, ang, 0), mat='rubber')
    m.box((1.4, w + 0.3, 0.3), at=(-L / 2 + 0.7, -0.9, rise + 0.15), mat='pl_steel')         # the top, west
    m.box((1.8, 0.1, 2.6), at=(-L / 2 + 0.7, 0.05, rise + 1.3), mat='pl_dark')             # the doorway up
    m.box((2.1, 0.14, 0.18), at=(-L / 2 + 0.7, 0.0, rise + 2.66), mat='pl_gilt')
    for x in (L / 2 - 1.0, L / 2 + 0.2):                                                    # the rope across the foot
        m.cyl(0.05, 1.0, at=(x, -1.9, 0.5), mat='pl_gilt', seg=8)
    m.tube([(L / 2 - 1.0, -1.9, 0.9), (L / 2 - 0.4, -1.9, 0.75), (L / 2 + 0.2, -1.9, 0.9)], 0.035, mat='pl_velvet', seg=6)
    return P(m, 'Guest Escalator', (L, 5.0, 2.0), mount='wall')


def staff_lift():
    """The staff lift: a plain steel door in the wall, a dead call panel, STAFF in glyphs. Opened from above."""
    m = Mesh('pl_staff_lift')
    w = 2.2
    m.box((w + 0.4, 0.12, 3.0), at=(0, -0.06, 1.5), mat='pl_gray', bevel=0.02)
    for s in (-1, 1):
        m.box((w / 2 - 0.03, 0.06, 2.6), at=(s * w / 4, -0.15, 1.3), mat='pl_steel')
    m.box((0.18, 0.06, 0.32), at=(w / 2 + 0.45, -0.08, 1.4), mat='pl_dark')
    m.ball(0.035, at=(w / 2 + 0.45, -0.12, 1.45), mat='glow_red', seg=6)
    return P(m, 'Staff Lift', (w + 0.9, 3.0, 0.3), mount='wall')


# ---------------------------------------------------------------- what the systems are worked from
def wall_panel(name, title, face, lamp):
    """A wall panel of the Sultan's maintenance: a steel box, a hinged door with a lit face, a lamp."""
    m = Mesh(name)
    m.box((0.9, 0.16, 1.2), at=(0, -0.08, 1.45), mat='pl_steel', bevel=0.02)
    m.box((0.7, 0.03, 0.5), at=(0, -0.17, 1.6), mat=face)
    m.ball(0.04, at=(0.3, -0.17, 1.15), mat=lamp, seg=8)
    for k in range(3):
        m.box((0.12, 0.05, 0.08), at=(-0.25 + k * 0.17, -0.18, 1.15), mat='pl_dark')
    return P(m, title, (0.9, 1.4, 0.2), mount='wall', blocks=False)


def valve_panel():
    """The fountains' feed valves: three red wheels on blue pipes coming out of the wall, a gauge."""
    m = Mesh('pl_valve_panel')
    for k in (-1, 0, 1):
        m.cyl(0.08, 2.6, at=(k * 0.6, -0.12, 1.6), mat='pl_blue', seg=8)
        m.ring(0.2, 0.03, at=(k * 0.6, -0.34, 1.3), rot=(90, 0, 0), mat='glow_red', seg=14, tseg=4)
        m.cyl(0.03, 0.22, at=(k * 0.6, -0.24, 1.3), rot=(90, 0, 0), mat='pl_steel', seg=6)
    m.cyl(0.14, 0.06, at=(0, -0.22, 2.1), rot=(90, 0, 0), mat='pl_cream', seg=14)
    return P(m, 'Fountain Valves', (1.8, 2.9, 0.4), mount='wall', blocks=False)


def vent_machine():
    """The air plant's fan: a big round housing in a steel frame, the blades still."""
    m = Mesh('pl_vent_machine')
    m.box((2.2, 1.0, 2.2), at=(0, 0.2, 1.1), mat='pl_gray', bevel=0.04)
    m.cyl(0.85, 0.1, at=(0, -0.32, 1.2), rot=(90, 0, 0), mat='pl_dark', seg=24)
    for k in range(5):
        m.box((0.16, 0.04, 0.75), at=(0, -0.38, 1.2), rot=(0, k * 36, 0), mat='pl_steel')
    m.ring(0.88, 0.04, at=(0, -0.38, 1.2), rot=(90, 0, 0), mat='pl_steel', seg=24, tseg=4)
    return P(m, 'Air Plant Fan', (2.3, 2.3, 1.1))


def bed():
    """A guest bed: a quilted pink headboard, rumpled sheets, a gilt lamp on a shelf."""
    m = Mesh('pl_bed')
    m.box((1.9, 2.2, 0.45), at=(0, -0.1, 0.25), mat='pl_cream', bevel=0.05)
    m.box((1.95, 1.6, 0.12), at=(0, -0.35, 0.52), mat='pl_satin', bevel=0.05)
    m.box((2.1, 0.2, 1.3), at=(0, 1.0, 0.65), mat='pl_pink', bevel=0.08)
    for x in (-0.5, 0.5):
        m.box((0.6, 0.35, 0.15), at=(x, 0.65, 0.58), mat='pl_cream', bevel=0.06)
    return P(m, 'Guest Bed', (2.1, 1.3, 2.3))


# ---------------------------------------------------------------- doses and quest items (centred on their middle)
def pills(name, cap):
    """A pill bottle: a translucent body, a cap in its colour, a label, so a dose is seen from across a room."""
    m = Mesh(name)
    m.cyl(0.07, 0.18, at=(0, 0, 0), mat='pl_chem', seg=12)
    m.cyl(0.075, 0.05, at=(0, 0, 0.11), mat=cap, seg=12)
    m.cyl(0.072, 0.07, at=(0, 0, -0.01), mat='pl_cream', seg=12)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def vial():
    """A stoppered vial of something blue that glows."""
    m = Mesh('pl_item_vial')
    m.cyl(0.04, 0.2, at=(0, 0, 0), mat='pl_chem_glow', seg=10)
    m.cyl(0.045, 0.05, at=(0, 0, 0.12), mat='pl_dark', seg=10)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def module():
    """A personality module: a gilt cartridge with a row of contacts and a little lamp."""
    m = Mesh('pl_item_module')
    m.box((0.22, 0.08, 0.14), at=(0, 0, 0), mat='pl_gilt', bevel=0.015)
    m.box((0.16, 0.02, 0.03), at=(0, 0, -0.08), mat='pl_dark')
    m.ball(0.015, at=(0.07, -0.045, 0.03), mat='pl_neon_pink', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def tape():
    """A cassette of customer recordings in a pink case."""
    m = Mesh('pl_item_tape')
    m.box((0.24, 0.04, 0.15), at=(0, 0, 0), mat='pl_pink', bevel=0.01)
    for x in (-0.05, 0.05):
        m.cyl(0.025, 0.05, at=(x, 0, 0.01), rot=(90, 0, 0), mat='pl_dark', seg=10)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


PROPS = {
    'pl_sofa': sofa, 'pl_recliner': recliner, 'pl_tri_table': tri_table, 'pl_cubicle': cubicle, 'pl_partition': partition,
    'pl_vanity': vanity, 'pl_costume_rack': costume_rack, 'pl_planter': planter, 'pl_bench': bench, 'pl_podium': podium,
    'pl_fountain': fountain, 'pl_spill': spill, 'pl_bar': bar, 'pl_stool': stool, 'pl_pill_counter': pill_counter,
    'pl_escalator': escalator, 'pl_staff_lift': staff_lift,
    'pl_breaker': lambda: wall_panel('pl_breaker', 'Garden Lighting', 'pl_neon_warm', 'glow_amber'),
    'pl_vent_panel': lambda: wall_panel('pl_vent_panel', 'Vent Controls', 'screen', 'glow_green'),
    'pl_keypad': lambda: wall_panel('pl_keypad', 'Staff Door Keypad', 'pl_neon_blue', 'glow_red'),
    'pl_valve_panel': valve_panel, 'pl_vent_machine': vent_machine, 'pl_bed': bed,
    'pl_item_pills': lambda: pills('pl_item_pills', 'pl_blue'), 'pl_item_pills_pink': lambda: pills('pl_item_pills_pink', 'pl_pink'),
    'pl_item_pills_gold': lambda: pills('pl_item_pills_gold', 'pl_gilt'), 'pl_item_vial': vial,
    'pl_item_module': module, 'pl_item_tape': tape,
}
