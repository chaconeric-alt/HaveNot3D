"""kits_port_liberty_f2.py - Port Liberty's Floor Two, the casino (Section 3 of the design doc "Port Liberty: level
spec"): Bet Your Paycheck's machines (the gold slot cabinet, the Art Deco tall cabinet, the card table, the horizontal
roulette, the Wheel of Misfortune, Mother Fortune's booth), the prize arcade's claw cabinet, the cashier's cage, velvet
ropes and the green floor and ceilings. The red and amber wings are kits_port_liberty_f2b.py. Part of the Port Liberty
kit.

A machine takes its pictures from the level's entry (its meta's "pictures": a slot cabinet's "face" and "marquee", the
tall cabinet's "jackpot"), so one model serves every machine of its kind; the art is tools/pictures/
port_liberty_signs_f2.py. The claw cabinet's goods sit on its grid (claw_grid, claw_box, slots) behind its glass and
come out by its hatch (ClawCabinet, SPEC 4.12).

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y; a wall-mounted one (mount "wall") has its back on the wall at y = 0.
"""
import math
from mz import Mesh, T, R
import kits_grand as G
from tiles import C, H

P, LAMP = G.P, G.LAMP
GOLD = (1.0, 0.78, 0.4)
GREENL = (0.3, 1.0, 0.55)
MATS = {
    'pl_green':      dict(color=(0.12, 0.55, 0.3), metal=0.1, rough=0.45, shader='worn', grime=0.3),
    'pl_felt':       dict(color=(0.05, 0.32, 0.16), metal=0.0, rough=1.0),
    'pl_emerald':    dict(color=(0.05, 0.45, 0.25), metal=0.3, rough=0.15),
    'pl_ivory':      dict(color=(0.93, 0.9, 0.8), metal=0.05, rough=0.3),
    'pl_neon_green': dict(color=(0.3, 1.0, 0.5), emit=(0.2, 1.0, 0.45), energy=4.0, shader='glow'),
    'pl_bulb':       dict(color=(1.0, 0.85, 0.5), emit=(1.0, 0.8, 0.45), energy=6.0, shader='glow'),
    'pl_chip_red':   dict(color=(0.75, 0.1, 0.12), metal=0.1, rough=0.4),
    'pl_chip_blue':  dict(color=(0.1, 0.2, 0.7), metal=0.1, rough=0.4),
    'pl_green_tile': dict(color=(0.6, 0.78, 0.66), metal=0.1, rough=0.15, shader='worn', grime=0.3),
    'pl_casino_carpet': dict(color=(0.08, 0.2, 0.12), metal=0.0, rough=1.0),
}


# ---------------------------------------------------------------- floors and ceilings
def floor_pl_casino(seed):
    """The casino's carpet: deep green with a gold lozenge where four squares meet."""
    m = Mesh('floor')
    m.box((C, C, 0.04), at=(0, 0, -0.02), mat='pl_casino_carpet')
    m.prism([(0, 0.5), (0.5, 0), (0, -0.5), (-0.5, 0)], 0.008, at=(0, 0, 0.004), mat='pl_gilt')
    for x in (-C / 2 + 0.02, C / 2 - 0.02):
        m.box((0.04, C, 0.006), at=(x, 0, 0.003), mat='pl_gilt')
    return m


def floor_pl_green(seed):
    """The arcade's and the lounge's floor: pale green tiles, a gold disc where four meet."""
    m = Mesh('floor')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.97, 1.97, 0.04), at=(i, j, -0.02), mat='pl_green_tile', bevel=0.004)
    m.cyl(0.16, 0.01, at=(0, 0, 0.005), mat='pl_gilt', seg=16)
    return m


def ceil_pl_casino(seed):
    """The casino's ceiling: a gold-rimmed coffer with a ring of green neon and a cluster of bulbs."""
    m = Mesh('ceil')
    for y in (-2, 2):
        m.box((C, 0.4, 0.5), at=(0, y, 0.25), mat='pl_concrete_d')
    for x in (-2, 2):
        m.box((0.4, C, 0.5), at=(x, 0, 0.25), mat='pl_concrete_d')
    m.box((C, C, 0.1), at=(0, 0, 0.55), mat='pl_concrete')
    m.ring(1.0, 0.035, at=(0, 0, 0.35), mat='pl_neon_green', seg=32, tseg=6)
    m.ring(1.25, 0.03, at=(0, 0, 0.42), mat='pl_gilt', seg=32, tseg=6)
    for k in range(6):
        a = k * math.pi / 3
        m.ball(0.06, at=(0.35 * math.cos(a), 0.35 * math.sin(a), 0.4), mat='pl_bulb', seg=6)
    return m


TILES = {
    'floor_pl_casino': lambda: floor_pl_casino(1), 'floor_pl_green': lambda: floor_pl_green(1),
    'ceil_pl_casino': lambda: ceil_pl_casino(1),
}
TILE_META = {
    'ceil_pl_casino': dict(light=dict(color=[0.8, 1.0, 0.8], energy=1.0, range=10, at=[0, -0.5, 0])),
}


def bulbs(m, x0, x1, z, y, n):
    for k in range(n):
        m.ball(0.035, at=(x0 + (x1 - x0) * k / max(1, n - 1), y, z), mat='pl_bulb', seg=6)


# ---------------------------------------------------------------- Bet Your Paycheck
def slot_cabinet():
    """A gold slot cabinet: a rounded marquee on top (the picture "marquee", 3:1), its face behind glass (the picture
    "face", square: the machine's character), a button deck, a coin tray and a lever on its right side; bulbs chase
    round the marquee. One model for every slot machine: the pictures say which."""
    m = Mesh('pl_slot_cabinet')
    m.box((1.0, 0.85, 0.95), at=(0, 0.05, 0.48), mat='pl_gilt', bevel=0.04)                  # the base
    m.box((1.04, 0.1, 0.2), at=(0, -0.38, 0.7), mat='pl_green')
    m.box((1.0, 0.25, 0.1), at=(0, -0.33, 1.0), rot=(-15, 0, 0), mat='pl_dark', bevel=0.02)   # the button deck
    for k, mat in enumerate(('glow_red', 'glow_amber', 'glow_green', 'glow_amber')):
        m.cyl(0.04, 0.03, at=(-0.3 + k * 0.2, -0.38, 1.04), rot=(-15, 0, 0), mat=mat, seg=10)
    m.box((0.95, 0.6, 1.0), at=(0, 0.12, 1.55), mat='pl_gilt', bevel=0.04)                    # the body round the face
    m.box((0.78, 0.04, 0.78), at=(0, -0.2, 1.55), mat='pane')
    m.box((0.5, 0.25, 0.08), at=(0, -0.34, 0.35), mat='pl_dark')                              # the coin tray
    m.box((1.05, 0.7, 0.5), at=(0, 0.1, 2.3), mat='pl_dark', bevel=0.05)                      # the marquee
    m.cyl(0.35, 1.05, at=(0, 0.1, 2.55), rot=(0, 90, 0), mat='pl_gilt', seg=18)
    bulbs(m, -0.48, 0.48, 2.06, -0.27, 9)
    m.cyl(0.03, 0.55, at=(0.58, 0.0, 1.4), mat='pl_steel', seg=8)                             # the lever
    m.ball(0.07, at=(0.58, 0.0, 1.7), mat='glow_red', seg=10)
    m.box((0.1, 0.2, 0.2), at=(0.52, 0.0, 1.15), mat='pl_gilt', bevel=0.02)
    return P(m, 'Slot Machine', (1.15, 2.7, 0.95), light=LAMP((0, -0.7, 1.8), 0.35, 3.0, GOLD),
             pictures={'face': dict(at=(0, -0.225, 1.55), size=(0.74, 0.74), tilt=0, glow=1.1),
                       'marquee': dict(at=(0, -0.255, 2.32), size=(0.96, 0.32), tilt=0, glow=1.2)})


def deco_cabinet():
    """An Art Deco tall cabinet: a stepped top like a skyscraper, a jackpot display (the picture "jackpot", 2:1) over its
    face (the picture "face", square), sunray inlay in gold and emerald. The Millionaire Maker."""
    m = Mesh('pl_deco_cabinet')
    m.box((1.2, 0.9, 1.0), at=(0, 0.05, 0.5), mat='pl_dark', bevel=0.03)
    m.box((1.1, 0.75, 1.2), at=(0, 0.1, 1.6), mat='pl_emerald', bevel=0.03)
    m.box((0.82, 0.04, 0.82), at=(0, -0.29, 1.55), mat='pane')
    for k, (w, z) in enumerate(((1.15, 2.35), (0.9, 2.75), (0.6, 3.05), (0.3, 3.25))):        # the stepped top
        m.box((w, 0.7, 0.4 - k * 0.06), at=(0, 0.12, z), mat='pl_gilt' if k % 2 == 0 else 'pl_dark', bevel=0.02)
    for k in range(7):                                                                         # the sunray
        a = math.radians(-60 + k * 20)
        m.box((0.03, 0.02, 0.55), at=(0.3 * math.sin(a), -0.31, 0.45 + 0.3 * math.cos(a) * 0.4), rot=(0, math.degrees(a), 0),
              mat='pl_gilt')
    bulbs(m, -0.5, 0.5, 2.12, -0.25, 9)
    return P(m, 'Art Deco Cabinet', (1.25, 3.4, 0.95), light=LAMP((0, -0.8, 2.2), 0.4, 3.5, (0.5, 1.0, 0.6)),
             pictures={'jackpot': dict(at=(0, -0.24, 2.35), size=(1.0, 0.36), tilt=0, glow=1.3),
                       'face': dict(at=(0, -0.315, 1.55), size=(0.78, 0.78), tilt=0, glow=1.1)})


def card_table():
    """A half-moon card table in green felt with a padded gold rail, the dealer's tray and a shoe at the straight back
    (+Y), cards and chip stacks laid out. The dealer stands behind it."""
    m = Mesh('pl_card_table')
    pts = [(1.2 * math.cos(math.radians(a)), -1.2 * math.sin(math.radians(a)) + 0.4) for a in range(0, 181, 15)]
    m.prism(pts, 0.08, at=(0, 0, 0.82), mat='pl_felt')
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        m.tube([(a[0] * 1.03, (a[1] - 0.4) * 1.03 + 0.4, 0.88), (b[0] * 1.03, (b[1] - 0.4) * 1.03 + 0.4, 0.88)], 0.05,
               mat='pl_leather', seg=6)
    m.box((2.4, 0.12, 0.12), at=(0, 0.4, 0.86), mat='pl_gilt')
    m.cyl(0.12, 0.8, at=(0, 0, 0.4), mat='pl_gilt', seg=12)
    m.cyl(0.5, 0.05, at=(0, 0, 0.03), mat='pl_dark', seg=16)
    m.box((0.6, 0.18, 0.06), at=(0, 0.25, 0.89), mat='pl_dark')                                # the chip tray
    for k, mat in enumerate(('pl_chip_red', 'pl_chip_blue', 'pl_ivory', 'pl_chip_red')):
        m.cyl(0.03, 0.04 + 0.02 * k, at=(-0.2 + k * 0.13, 0.25, 0.94 + 0.01 * k), mat=mat, seg=10)
    m.box((0.25, 0.15, 0.14), at=(0.6, 0.22, 0.93), mat='pl_dark', bevel=0.02)                 # the shoe
    for k in range(4):
        a = math.radians(30 + k * 40)
        m.box((0.07, 0.1, 0.005), at=(0.75 * math.cos(a), -0.75 * math.sin(a) + 0.4, 0.865), rot=(0, 0, k * 13), mat='pl_ivory')
    return P(m, 'Card Table', (2.5, 1.0, 1.4))


def roulette():
    """A horizontal roulette table: the wheel in its bowl at one end (turning: "wheel"), the betting layout in green
    and gold down the rest, a rail round it."""
    m = Mesh('pl_roulette')
    m.box((2.8, 1.3, 0.1), at=(0, 0, 0.82), mat='pl_wood', bevel=0.03)
    m.box((2.0, 1.1, 0.02), at=(0.35, 0, 0.88), mat='pl_felt')
    for i in range(12):
        for j in range(3):
            m.box((0.14, 0.3, 0.004), at=(-0.45 + i * 0.155, -0.33 + j * 0.33, 0.892), mat='pl_chip_red' if (i + j) % 2 else 'pl_dark')
    for s in (-1, 1):
        for x in (-1.2, 1.2):
            m.cyl(0.06, 0.78, at=(x, s * 0.5, 0.39), mat='pl_gilt', seg=8)
    m.cyl(0.6, 0.14, at=(-1.0, 0, 0.92), mat='pl_wood', seg=24)
    wheel = Mesh('wheel')
    wheel.cyl(0.48, 0.06, at=(0, 0, 0), mat='pl_dark', seg=24)
    for k in range(18):
        a = k * 2 * math.pi / 18
        wheel.box((0.12, 0.05, 0.02), at=(0.38 * math.cos(a), 0.38 * math.sin(a), 0.035), rot=(0, 0, math.degrees(a)),
                  mat='pl_chip_red' if k % 2 else 'pl_ivory')
    wheel.cyl(0.08, 0.14, at=(0, 0, 0.07), mat='pl_gilt', seg=10)
    for k in range(4):
        a = k * math.pi / 2
        wheel.box((0.2, 0.02, 0.02), at=(0.1 * math.cos(a), 0.1 * math.sin(a), 0.13), rot=(0, 0, math.degrees(a)), mat='pl_gilt')
    objs = [m.to_object(), wheel.to_object(origin=(0, 0, 0))]
    objs[1].location = (-1.0, 0, 0.98)
    objs[1].name = 'wheel'
    return dict(objects=objs, meta=dict(type='prop', name='Roulette Table', solid=(2.9, 1.1, 1.4), spin={'wheel': 30}))


def wheel():
    """The Wheel of Misfortune on the wall: a great wheel of twelve gold and green wedges (its face, "wheel", square),
    bulbs round its rim, a pointer at the top and a pull handle at its side."""
    m = Mesh('pl_wheel')
    m.cyl(1.35, 0.25, at=(0, -0.15, 2.0), rot=(90, 0, 0), mat='pl_dark', seg=32)
    m.ring(1.38, 0.06, at=(0, -0.3, 2.0), rot=(90, 0, 0), mat='pl_gilt', seg=32, tseg=6)
    for k in range(24):
        a = k * 2 * math.pi / 24
        m.ball(0.04, at=(1.32 * math.cos(a), -0.34, 2.0 + 1.32 * math.sin(a)), mat='pl_bulb', seg=6)
    m.prism([(-0.12, 0.0), (0.12, 0.0), (0.0, -0.3)], 0.08, at=(0, -0.38, 3.5), rot=(90, 0, 0), mat='glow_red')
    m.box((0.3, 0.2, 0.9), at=(0, -0.1, 0.45), mat='pl_dark', bevel=0.03)                     # the stand
    m.cyl(0.03, 0.5, at=(1.55, -0.2, 1.6), mat='pl_steel', seg=8)
    m.ball(0.07, at=(1.55, -0.2, 1.85), mat='glow_amber', seg=10)
    return P(m, 'Wheel of Misfortune', (3.0, 3.7, 0.5), mount='wall',
             pictures={'wheel': dict(at=(0, -0.285, 2.0), size=(2.5, 2.5), tilt=0, glow=1.0)})


def oracle():
    """Mother Fortune's booth: a cabinet of midnight blue with gold stars, a glass dome over a porcelain oracle's head
    and hands, a crystal ball between them; a marquee over it (the picture "marquee", 3:1) and a token slot."""
    m = Mesh('pl_oracle')
    m.box((1.3, 0.9, 1.0), at=(0, 0.05, 0.5), mat='pl_dark', bevel=0.04)
    m.box((1.3, 0.9, 1.3), at=(0, 0.05, 1.65), mat='pl_dark', bevel=0.04)
    m.box((1.1, 0.04, 1.15), at=(0, -0.41, 1.65), mat='pane')
    m.ball(0.22, at=(0, 0.1, 1.85), mat='pl_cream', seg=16, scale=(0.9, 0.9, 1.05))            # her head
    m.cyl(0.24, 0.08, at=(0, 0.1, 2.03), r2=0.12, mat='pl_violet', seg=14)
    for x in (-0.07, 0.07):
        m.ball(0.025, at=(x, -0.09, 1.88), mat='pl_dark', seg=8)
    m.ball(0.18, at=(0, -0.05, 1.3), mat='pl_chem_glow', seg=14)                               # the crystal ball
    for s in (-1, 1):
        m.ball(0.07, at=(s * 0.22, -0.05, 1.3), mat='pl_cream', seg=8, scale=(1.2, 1.0, 0.6))
    for k in range(9):                                                                         # the stars
        a = k * 2 * math.pi / 9
        m.ball(0.035, at=(0.5 * math.cos(a), -0.36, 1.7 + 0.45 * math.sin(a)), mat='pl_neon_warm', seg=6)
    m.box((1.4, 0.6, 0.45), at=(0, 0.05, 2.55), mat='pl_violet', bevel=0.05)
    m.box((0.2, 0.06, 0.04), at=(0.4, -0.41, 0.95), mat='pl_gilt')                             # the token slot
    return P(m, "Mother Fortune's Booth", (1.4, 2.8, 1.0), light=LAMP((0, -0.6, 1.6), 0.5, 3.5, (0.6, 0.5, 1.0)),
             pictures={'marquee': dict(at=(0, -0.255, 2.55), size=(1.3, 0.43), tilt=0, glow=1.2)})


# ---------------------------------------------------------------- the prize arcade
CLAW_GRID = (4, 3)
CLAW_BOX = (-0.6, -0.45, 0.6, 0.45)            # in the model's own space as the engine reads it: x, then z out of its front
CLAW_FLOOR = 1.0


def claw_slots():
    """The places of the goods: the middle of each cell of the grid, spread so the first few are far apart."""
    order = [(0, 0), (2, 1), (1, 2), (3, 0), (3, 2), (0, 2), (1, 0), (2, 2), (0, 1), (3, 1), (1, 1), (2, 0)]
    x0, z0, x1, z1 = CLAW_BOX
    gx, gz = CLAW_GRID
    return [[round(x0 + (i + 0.5) * (x1 - x0) / gx, 3), CLAW_FLOOR, round(z0 + (j + 0.5) * (z1 - z0) / gz, 3)]
            for i, j in order]


def claw_cabinet():
    """A claw machine: a glass case on a gilt base, its goods on a felt floor (held, on a 4 x 3 grid), the gantry and
    the claw hanging in a corner, a marquee over it (the picture "marquee", 3:1), the prize hatch low at the front."""
    m = Mesh('pl_claw_cabinet')
    m.box((1.6, 1.2, CLAW_FLOOR - 0.02), at=(0, 0, (CLAW_FLOOR - 0.02) / 2), mat='pl_gilt', bevel=0.04)
    m.box((1.5, 1.1, 0.02), at=(0, 0, CLAW_FLOOR - 0.01), mat='pl_felt')
    m.box((0.45, 0.06, 0.35), at=(0.45, -0.6, 0.3), mat='pl_dark', bevel=0.02)                 # the hatch
    m.box((0.4, 0.02, 0.06), at=(0.45, -0.63, 0.45), mat='glow_amber')
    for x in (-0.78, 0.78):                                                                    # posts and glass
        for y in (-0.58, 0.58):
            m.box((0.05, 0.05, 1.2), at=(x, y, CLAW_FLOOR + 0.6), mat='pl_gilt')
    m.box((1.55, 0.02, 1.2), at=(0, -0.58, CLAW_FLOOR + 0.6), mat='pane')
    for x in (-0.78, 0.78):
        m.box((0.02, 1.15, 1.2), at=(x, 0, CLAW_FLOOR + 0.6), mat='pane')
    m.box((1.6, 1.2, 0.12), at=(0, 0, CLAW_FLOOR + 1.26), mat='pl_dark', bevel=0.02)
    m.box((1.4, 0.06, 0.05), at=(0, 0.45, CLAW_FLOOR + 1.15), mat='pl_steel')                  # the gantry
    m.box((0.06, 0.06, 0.4), at=(-0.6, 0.45, CLAW_FLOOR + 0.95), mat='pl_steel')
    for k in range(3):                                                                         # the claw
        a = k * 2 * math.pi / 3
        m.tube([(-0.6, 0.45, CLAW_FLOOR + 0.75), (-0.6 + 0.07 * math.cos(a), 0.45 + 0.07 * math.sin(a), CLAW_FLOOR + 0.62),
                (-0.6 + 0.04 * math.cos(a), 0.45 + 0.04 * math.sin(a), CLAW_FLOOR + 0.52)], 0.015, mat='pl_steel', seg=5)
    m.box((1.7, 0.5, 0.5), at=(0, 0.2, CLAW_FLOOR + 1.57), mat='pl_dark', bevel=0.04)          # the marquee
    bulbs(m, -0.75, 0.75, CLAW_FLOOR + 1.34, -0.06, 9)
    m.box((0.5, 0.2, 0.12), at=(-0.4, -0.66, 0.9), rot=(-20, 0, 0), mat='pl_dark', bevel=0.02)  # the stick and button
    m.cyl(0.02, 0.15, at=(-0.5, -0.7, 1.0), mat='pl_steel', seg=6)
    m.ball(0.04, at=(-0.5, -0.7, 1.08), mat='glow_red', seg=8)
    m.cyl(0.04, 0.03, at=(-0.28, -0.7, 0.96), rot=(-20, 0, 0), mat='glow_green', seg=10)
    x0, z0, x1, z1 = CLAW_BOX
    return P(m, 'Claw Machine', (1.6, CLAW_FLOOR + 1.85, 1.3), light=LAMP((0, 0, CLAW_FLOOR + 1.0), 0.5, 2.5, (1.0, 0.9, 0.7)),
             slots=claw_slots(), claw_grid=list(CLAW_GRID), claw_box=[x0, z0, x1, z1], hatch=[0.45, 0.0, 1.05],
             pictures={'marquee': dict(at=(0, -0.055, CLAW_FLOOR + 1.57), size=(1.5, 0.45), tilt=0, glow=1.2)})


def cashier_cage():
    """The cashier's cage on the wall: a counter of dark wood, brass bars over it with a window cut in them, a lamp and
    a bell. Debts are paid here, and accounts disputed."""
    m = Mesh('pl_cashier_cage')
    m.box((3.4, 0.7, 1.1), at=(0, 0.2, 0.55), mat='pl_wood', bevel=0.03)
    m.box((3.5, 0.8, 0.06), at=(0, 0.15, 1.12), mat='pl_dark')
    for k in range(17):
        x = -1.6 + k * 0.2
        if abs(x) > 0.35:
            m.cyl(0.018, 1.6, at=(x, 0.4, 1.95), mat='pl_brass', seg=6)
    m.box((3.4, 0.06, 0.08), at=(0, 0.4, 2.75), mat='pl_brass')
    m.box((0.8, 0.06, 0.06), at=(0, 0.4, 1.7), mat='pl_brass')                                # the window's lintel
    m.cyl(0.07, 0.06, at=(0.6, 0.0, 1.18), mat='pl_brass', seg=10)
    m.ball(0.05, at=(0.6, 0.0, 1.22), mat='pl_brass', seg=8)
    return P(m, "Cashier's Cage", (3.5, 2.8, 0.9), light=LAMP((0, -0.5, 2.2), 0.4, 3.5, GOLD))


def velvet_rope():
    """Two brass stanchions with a red velvet rope slung between them."""
    m = Mesh('pl_velvet_rope')
    for x in (-0.9, 0.9):
        m.cyl(0.04, 1.0, at=(x, 0, 0.5), mat='pl_brass', seg=8)
        m.cyl(0.17, 0.04, at=(x, 0, 0.02), mat='pl_brass', seg=12)
        m.ball(0.06, at=(x, 0, 1.02), mat='pl_brass', seg=8)
    m.tube([(-0.9, 0, 0.92), (-0.45, 0, 0.72), (0, 0, 0.66), (0.45, 0, 0.72), (0.9, 0, 0.92)], 0.035, mat='pl_velvet', seg=6)
    return P(m, 'Velvet Rope', (1.9, 1.1, 0.3), blocks=False)


PROPS = {
    'pl_slot_cabinet': slot_cabinet, 'pl_deco_cabinet': deco_cabinet, 'pl_card_table': card_table,
    'pl_roulette': roulette, 'pl_wheel': wheel, 'pl_oracle': oracle, 'pl_claw_cabinet': claw_cabinet,
    'pl_cashier_cage': cashier_cage, 'pl_velvet_rope': velvet_rope,
}
