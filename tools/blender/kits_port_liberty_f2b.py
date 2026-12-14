"""kits_port_liberty_f2b.py - Port Liberty's Floor Two, its red and amber wings and its back of house (Section 3 of the
design doc "Port Liberty: level spec"): Bet Your Life's red HP machine, the IV couch and the portable auto-treatment
module, the medical waste vat and the collectors' dock; Bet Someone Else's Life's hex cell door and its release, the
kibble dispenser, the intake tube, the auction display, the ownership registry, a wall of scrawled drawings and a
service hatch; the security node's rack and the service stair; and the floor's small things to pick up (souvenirs,
records, a key). Part of the Port Liberty kit (kits_port_liberty_f2.py is the casino).

A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that stands against a wall has its back at
+Y; a wall-mounted one (mount "wall") has its back on the wall at y = 0. An item is centred on its own middle.
"""
import math
from mz import Mesh, T, R
import kits_grand as G
from tiles import C, H

P, LAMP = G.P, G.LAMP
RED = (1.0, 0.25, 0.25)
AMBER = (1.0, 0.65, 0.2)
DW, DH, DT = 2.6, 3.2, 0.7          # a door's opening, as the other kits'
MATS = {
    'pl_bone':       dict(color=(0.88, 0.85, 0.76), metal=0.05, rough=0.4, shader='worn', grime=0.4),
    'pl_gunmetal':   dict(color=(0.2, 0.21, 0.23), metal=0.8, rough=0.35, shader='worn', grime=0.4),
    'pl_red':        dict(color=(0.6, 0.1, 0.12), metal=0.1, rough=0.45, shader='worn', grime=0.35),
    'pl_neon_red':   dict(color=(1.0, 0.2, 0.2), emit=(1.0, 0.15, 0.15), energy=4.0, shader='glow'),
    'pl_amber':      dict(color=(0.85, 0.55, 0.12), metal=0.1, rough=0.5, shader='worn', grime=0.45),
    'pl_neon_amber': dict(color=(1.0, 0.65, 0.2), emit=(1.0, 0.6, 0.15), energy=3.5, shader='glow'),
    'pl_ochre':      dict(color=(0.55, 0.38, 0.15), metal=0.0, rough=0.9, shader='worn', grime=0.6),
    'pl_waste':      dict(color=(0.35, 0.4, 0.2), metal=0.2, rough=0.1, alpha=0.85, shader='glass'),
    'pl_iv':         dict(color=(0.8, 0.15, 0.2), metal=0.0, rough=0.1, alpha=0.6, shader='glass'),
    'pl_kibble':     dict(color=(0.5, 0.33, 0.15), metal=0.0, rough=0.9),
    'pl_paper':      dict(color=(0.9, 0.87, 0.78), metal=0.0, rough=0.9),
}


# ---------------------------------------------------------------- Bet Your Life
def hp_machine():
    """A red HP machine: a bone-white cabinet, a stylized skull in red neon over it (the picture "marquee", 3:1), a
    medical monitor (the picture "screen", 4:3), two bone handles to grip and a cuff on a coiled line."""
    m = Mesh('pl_hp_machine')
    m.box((1.1, 0.8, 1.0), at=(0, 0.05, 0.5), mat='pl_bone', bevel=0.04)
    m.box((1.15, 0.1, 0.12), at=(0, -0.36, 0.85), mat='pl_red')
    m.box((1.0, 0.6, 1.1), at=(0, 0.12, 1.55), mat='pl_gunmetal', bevel=0.04)
    m.box((0.78, 0.04, 0.6), at=(0, -0.19, 1.6), mat='screen')
    for s in (-1, 1):                                                                         # the handles
        m.cyl(0.05, 0.32, at=(s * 0.38, -0.35, 1.08), rot=(90, 0, 0), mat='pl_bone', seg=8)
        m.ball(0.06, at=(s * 0.38, -0.52, 1.08), mat='pl_bone', seg=8)
    m.tube([(0.2, -0.36, 0.95), (0.3, -0.5, 0.7), (0.15, -0.45, 0.45), (0.3, -0.38, 0.3)], 0.015, mat='pl_dark', seg=5)
    m.box((0.18, 0.06, 0.12), at=(0.3, -0.38, 0.28), mat='pl_dark', bevel=0.02)               # the cuff
    m.box((1.15, 0.65, 0.45), at=(0, 0.1, 2.35), mat='pl_dark', bevel=0.04)
    return P(m, 'HP Machine', (1.15, 2.6, 0.9), light=LAMP((0, -0.7, 1.8), 0.35, 3.0, RED),
             pictures={'screen': dict(at=(0, -0.215, 1.6), size=(0.72, 0.54), tilt=0, glow=1.0),
                       'marquee': dict(at=(0, -0.235, 2.35), size=(1.05, 0.35), tilt=0, glow=1.3)})


def iv_couch():
    """An IV couch: a reclining treatment couch in red vinyl, a drip stand with its bag, a monitor on an arm."""
    m = Mesh('pl_iv_couch')
    m.box((0.9, 1.9, 0.45), at=(0, 0, 0.35), mat='pl_red', bevel=0.1)
    m.box((0.9, 0.5, 0.7), at=(0, 0.75, 0.75), rot=(-25, 0, 0), mat='pl_red', bevel=0.12)
    m.box((0.8, 1.7, 0.14), at=(0, 0, 0.1), mat='pl_gunmetal')
    m.cyl(0.02, 1.9, at=(0.6, 0.6, 0.95), mat='pl_steel', seg=6)
    m.box((0.18, 0.06, 0.28), at=(0.6, 0.6, 1.75), mat='pl_iv', bevel=0.03)
    m.tube([(0.6, 0.6, 1.6), (0.5, 0.3, 1.0), (0.4, 0.1, 0.62)], 0.008, mat='pl_iv', seg=4)
    m.box((0.4, 0.06, 0.3), at=(-0.55, 0.6, 1.4), mat='screen')
    m.cyl(0.02, 0.8, at=(-0.55, 0.65, 0.95), mat='pl_steel', seg=6)
    return P(m, 'IV Couch', (1.3, 2.0, 2.0))


def autodoc():
    """The portable auto-treatment module: a wheeled cart with a monitor, a drip, and two jointed arms folded over it,
    a red cross on its side. It goes home to the bunker."""
    m = Mesh('pl_autodoc')
    m.box((0.8, 0.6, 0.8), at=(0, 0, 0.55), mat='pl_bone', bevel=0.05)
    for x in (-0.32, 0.32):
        for y in (-0.22, 0.22):
            m.cyl(0.07, 0.05, at=(x, y, 0.07), rot=(0, 90, 0), mat='pl_dark', seg=10)
    m.box((0.12, 0.5, 0.04), at=(0.41, 0, 0.6), mat='pl_neon_red')
    m.box((0.04, 0.12, 0.5), at=(0.41, 0, 0.6), mat='pl_neon_red')
    m.cyl(0.03, 0.6, at=(0, 0.15, 1.2), mat='pl_steel', seg=6)
    m.box((0.5, 0.06, 0.36), at=(0, 0.1, 1.55), rot=(-15, 0, 0), mat='screen')
    for s in (-1, 1):
        m.tube([(s * 0.3, -0.2, 0.95), (s * 0.4, -0.35, 1.25), (s * 0.15, -0.45, 1.35), (s * 0.05, -0.4, 1.2)], 0.03,
               mat='pl_steel', seg=6)
    m.cyl(0.015, 1.1, at=(-0.35, 0.25, 1.5), mat='pl_steel', seg=6)
    m.box((0.14, 0.05, 0.22), at=(-0.35, 0.25, 2.0), mat='pl_iv', bevel=0.02)
    return P(m, 'Auto-Treatment Module', (0.9, 2.1, 0.8), light=LAMP((0, -0.5, 1.3), 0.3, 2.5, RED))


def waste_vat():
    """A medical waste vat: a squat steel tank with a hazard band, murky green through its port, a pipe to the floor."""
    m = Mesh('pl_waste_vat')
    m.cyl(1.0, 2.0, at=(0, 0, 1.0), mat='pl_gunmetal', seg=20)
    m.cyl(1.02, 0.2, at=(0, 0, 1.3), mat='hazard', seg=20)
    m.cyl(0.95, 0.06, at=(0, 0, 2.02), mat='pl_dark', seg=20)
    m.cyl(0.25, 0.08, at=(0, -0.99, 1.0), rot=(90, 0, 0), mat='pl_waste', seg=14)
    m.tube([(0.7, -0.6, 0.3), (1.0, -0.9, 0.2), (1.3, -1.1, 0.05)], 0.08, mat='pl_rust', seg=8)
    return P(m, 'Medical Waste Vat', (2.0, 2.1, 2.0))


def collector_dock():
    """The collectors' dock on the wall: three charging cradles under a sign of a hand holding a ledger, amber lamps."""
    m = Mesh('pl_collector_dock')
    m.box((3.2, 0.3, 0.2), at=(0, -0.15, 2.4), mat='pl_gunmetal')
    for x in (-1.05, 0.0, 1.05):
        m.ring(0.35, 0.04, at=(x, -0.35, 2.0), rot=(90, 0, 0), mat='pl_steel', seg=20, tseg=6)
        m.box((0.08, 0.2, 0.4), at=(x, -0.2, 2.25), mat='pl_gunmetal')
        m.ball(0.05, at=(x, -0.3, 2.5), mat='pl_neon_amber', seg=6)
    m.box((3.2, 0.2, 0.08), at=(0, -0.1, 0.6), mat='pl_red')
    return P(m, "Collectors' Dock", (3.3, 2.6, 0.5), mount='wall')


# ---------------------------------------------------------------- Bet Someone Else's Life
def door_pl_cell():
    """A hex cell's door: a hexagonal frame of amber steel round a gate of bars, sliding up; a release lever on each side
    of it (a cell must never trap anyone)."""
    fr = Mesh('frame')
    side = (C - DW) / 2
    for s in (-1, 1):
        fr.box((side, DT, H), at=(s * (DW / 2 + side / 2), 0, H / 2), mat='pl_concrete')
    fr.box((DW, DT, H - DH), at=(0, 0, DH + (H - DH) / 2), mat='pl_concrete')
    hexp = [(1.45 * math.cos(math.radians(30 + 60 * k)), 1.7 + 1.45 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    for k in range(6):
        a, b = hexp[k], hexp[(k + 1) % 6]
        if a[1] < 0.05 and b[1] < 0.05:
            continue
        fr.tube([(a[0], -DT / 2 - 0.05, max(0.0, a[1])), (b[0], -DT / 2 - 0.05, max(0.0, b[1]))], 0.08, mat='pl_amber', seg=6)
    for s in (-1, 1):
        fr.box((0.12, 0.1, 0.35), at=(s * (DW / 2 + 0.25), -DT / 2 - 0.08, 1.2), mat='hazard')
        fr.cyl(0.03, 0.3, at=(s * (DW / 2 + 0.25), -DT / 2 - 0.2, 1.3), rot=(70, 0, 0), mat='glow_red', seg=6)
    leaf = Mesh('leaf')
    for k in range(10):
        leaf.box((0.06, 0.08, DH - 0.1), at=(-DW / 2 + 0.15 + k * (DW - 0.3) / 9, 0, DH / 2), mat='pl_gunmetal')
    for z in (0.4, 1.6, 2.8):
        leaf.box((DW - 0.1, 0.1, 0.1), at=(0, 0, z), mat='pl_amber')
    objs = [fr.to_object(), leaf.to_object(origin=(0, 0, 0))]
    objs[1].name = 'leaf'
    return dict(objects=objs, meta=dict(type='door', time=1.0, sound='door_heavy', parts={'leaf': dict(move=(0, 0, DH - 0.4))}))


def dispenser():
    """A kibble dispenser on the wall: a hopper with a sight glass of brown pellets, a chute and a bowl, amber lamps;
    its service hatch behind the hopper."""
    m = Mesh('pl_dispenser')
    m.box((1.0, 0.5, 1.2), at=(0, -0.25, 2.0), mat='pl_amber', bevel=0.04)
    m.box((0.5, 0.04, 0.6), at=(0, -0.51, 2.1), mat='pane')
    m.box((0.46, 0.02, 0.4), at=(0, -0.49, 2.0), mat='pl_kibble')
    m.cyl(0.12, 0.7, at=(0, -0.35, 1.1), r2=0.08, mat='pl_gunmetal', seg=10)
    m.cyl(0.3, 0.12, at=(0, -0.4, 0.06), r2=0.22, mat='pl_gunmetal', seg=14)
    m.ball(0.05, at=(0.4, -0.52, 2.55), mat='pl_neon_amber', seg=6)
    return P(m, 'Kibble Dispenser', (1.0, 2.6, 0.6), mount='wall')


def intake_tube():
    """An intake tube: a ribbed tube a person wide, from the ceiling to a hatch in the floor, its glass fogged."""
    m = Mesh('pl_intake_tube')
    m.cyl(0.55, H - 0.2, at=(0, 0, (H - 0.2) / 2), mat='pane', seg=16)
    for z in range(1, 8):
        m.ring(0.57, 0.04, at=(0, 0, z * (H - 0.2) / 8), mat='pl_gunmetal', seg=16, tseg=5)
    m.cyl(0.75, 0.2, at=(0, 0, 0.1), mat='pl_amber', seg=16)
    m.cyl(0.75, 0.3, at=(0, 0, H - 0.15), mat='pl_amber', seg=16)
    return P(m, 'Intake Tube', (1.5, H, 1.5))


def auction_display():
    """The auction display: a great screen in a gilt frame on the wall (the picture "screen", 16:9) over a gavel
    stand, still auctioning a dead administrator's record."""
    m = Mesh('pl_auction_display')
    m.box((3.4, 0.15, 2.0), at=(0, -0.08, 2.6), mat='pl_gilt', bevel=0.04)
    m.box((3.2, 0.04, 1.8), at=(0, -0.17, 2.6), mat='screen')
    m.box((0.9, 0.5, 1.1), at=(1.0, -0.5, 0.55), mat='pl_wood', bevel=0.03)
    m.cyl(0.05, 0.3, at=(1.0, -0.5, 1.15), rot=(0, 90, 0), mat='pl_wood', seg=8)
    return P(m, 'Auction Display', (3.4, 3.6, 0.8), mount='wall', light=LAMP((0, -1.0, 2.6), 0.4, 4.0, AMBER),
             pictures={'screen': dict(at=(0, -0.195, 2.6), size=(3.1, 1.74), tilt=0, glow=1.0)})


def registry():
    """The ownership registry: a tall cabinet of card drawers in amber steel, a screen in the middle of it (the picture
    "screen", 4:3), a slot for certificates printing endlessly for nobody."""
    m = Mesh('pl_registry')
    m.box((1.6, 0.7, 2.4), at=(0, 0.05, 1.2), mat='pl_amber', bevel=0.03)
    for i in range(4):
        for j in range(6):
            if 1 <= i <= 2 and 2 <= j <= 3:
                continue
            m.box((0.34, 0.04, 0.3), at=(-0.57 + i * 0.38, -0.31, 0.35 + j * 0.34), mat='pl_ochre', bevel=0.01)
            m.box((0.08, 0.03, 0.02), at=(-0.57 + i * 0.38, -0.34, 0.42 + j * 0.34), mat='pl_brass')
    m.box((0.7, 0.04, 0.58), at=(0, -0.31, 1.2), mat='screen')
    m.box((0.5, 0.2, 0.03), at=(0, -0.38, 0.95), mat='pl_paper')
    return P(m, 'Ownership Registry', (1.6, 2.4, 0.8), light=LAMP((0, -0.6, 1.4), 0.3, 2.5, AMBER),
             pictures={'screen': dict(at=(0, -0.335, 1.2), size=(0.66, 0.5), tilt=0, glow=1.0)})


def scrawl():
    """A cell wall's hidden drawings: a panel prised off the wall, the drawings and a dated record scratched behind it
    (the picture "art", square, unlit)."""
    m = Mesh('pl_scrawl')
    m.box((1.4, 0.05, 1.4), at=(0, -0.03, 1.5), mat='pl_concrete_d')
    m.box((0.8, 0.04, 1.2), at=(0.95, -0.25, 0.6), rot=(0, 0, 20), mat='pl_amber')
    return P(m, 'Scratched Drawings', (1.6, 2.2, 0.3), mount='wall',
             pictures={'art': dict(at=(0, -0.06, 1.5), size=(1.3, 1.3), tilt=0)})


def service_hatch():
    """A service hatch low on the wall: a square grille on hinges, a hazard frame, a handle."""
    m = Mesh('pl_service_hatch')
    m.box((1.2, 0.08, 1.2), at=(0, -0.04, 0.7), mat='hazard')
    m.box((1.0, 0.1, 1.0), at=(0, -0.08, 0.7), mat='pl_gunmetal')
    for k in range(7):
        m.box((0.9, 0.04, 0.04), at=(0, -0.14, 0.32 + k * 0.125), mat='pl_dark')
    m.box((0.06, 0.08, 0.3), at=(0.4, -0.18, 0.7), mat='pl_steel')
    return P(m, 'Service Hatch', (1.2, 1.4, 0.3), mount='wall')


# ---------------------------------------------------------------- the back of house
def node_rack():
    """The casino's security node: a rack of servers on the wall, their lights chasing, a screen and a keyboard shelf."""
    m = Mesh('pl_node_rack')
    m.box((1.4, 0.8, 2.4), at=(0, -0.4, 1.2), mat='pl_gunmetal', bevel=0.03)
    for k in range(9):
        m.box((1.2, 0.04, 0.18), at=(0, -0.81, 0.4 + k * 0.22), mat='pl_dark')
        for j in range(5):
            m.box((0.04, 0.02, 0.03), at=(-0.5 + j * 0.08, -0.83, 0.4 + k * 0.22),
                  mat=('glow_green', 'glow_amber', 'glow_red', 'glow_green', 'glow_cyan')[(j + k) % 5])
    m.box((0.6, 0.35, 0.04), at=(0.2, -0.95, 1.0), mat='pl_dark')
    return P(m, 'Security Node', (1.4, 2.4, 1.0), mount='wall', light=LAMP((0, -1.2, 1.4), 0.25, 2.5, (0.4, 1.0, 0.7)))


def service_stair():
    """The service stair: concrete steps climbing into a dark doorway in the wall, a chain across it with a sign."""
    m = Mesh('pl_service_stair')
    for k in range(8):
        m.box((2.4, 0.35, 0.2 * (k + 1)), at=(0, -0.2 - (7 - k) * 0.35, 0.1 * (k + 1)), mat='pl_concrete_d')
    m.box((2.8, 0.2, H), at=(0, 0.1, H / 2), mat='pl_dark')
    for s in (-1, 1):
        m.box((0.2, 2.9, 0.08), at=(s * 1.3, -1.45, 0.95), rot=(-30, 0, 0), mat='pl_steel')
    m.tube([(-1.2, -3.0, 0.9), (0, -3.0, 0.7), (1.2, -3.0, 0.9)], 0.02, mat='pl_steel', seg=4)
    m.box((0.5, 0.02, 0.3), at=(0, -3.02, 0.65), mat='hazard')
    return P(m, 'Service Stair', (2.8, H, 3.0), mount='wall')


# ---------------------------------------------------------------- things to pick up
def item(name, build):
    m = Mesh(name)
    build(m)
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def _globe(m):
    m.ball(0.07, at=(0, 0, 0.03), mat='pane', seg=12)
    m.cyl(0.06, 0.04, at=(0, 0, -0.05), mat='pl_gilt', seg=12)
    m.cyl(0.02, 0.05, at=(0, 0, 0.0), mat='pl_pink', seg=6)


def _keychain(m):
    m.ring(0.03, 0.006, at=(0, 0, 0.04), rot=(90, 0, 0), mat='pl_steel', seg=12, tseg=4)
    m.box((0.06, 0.012, 0.08), at=(0, 0, -0.02), mat='pl_neon_pink', bevel=0.01)


def _mug(m):
    m.cyl(0.05, 0.1, at=(0, 0, 0), mat='pl_cream', seg=12)
    m.ring(0.03, 0.01, at=(0.06, 0, 0), rot=(90, 0, 0), mat='pl_cream', seg=10, tseg=4)
    m.box((0.06, 0.005, 0.04), at=(0, -0.05, 0.0), mat='pl_green')


def _chip(m):
    m.cyl(0.07, 0.015, at=(0, 0, 0), mat='pl_gilt', seg=16)
    m.cyl(0.045, 0.02, at=(0, 0, 0), mat='pl_emerald', seg=16)


def _ledger(m):
    m.box((0.16, 0.22, 0.03), at=(0, 0, 0), mat='pl_paper', bevel=0.004)
    m.box((0.17, 0.23, 0.01), at=(0, 0, -0.02), mat='pl_red')


def _key(m):
    m.ring(0.03, 0.008, at=(-0.05, 0, 0), rot=(90, 0, 0), mat='pl_brass', seg=12, tseg=4)
    m.box((0.09, 0.012, 0.016), at=(0.02, 0, 0), mat='pl_brass')
    m.box((0.015, 0.012, 0.03), at=(0.06, 0, -0.015), mat='pl_brass')


PROPS = {
    'pl_hp_machine': hp_machine, 'pl_iv_couch': iv_couch, 'pl_autodoc': autodoc, 'pl_waste_vat': waste_vat,
    'pl_collector_dock': collector_dock, 'door_pl_cell': door_pl_cell, 'pl_dispenser': dispenser,
    'pl_intake_tube': intake_tube, 'pl_auction_display': auction_display, 'pl_registry': registry, 'pl_scrawl': scrawl,
    'pl_service_hatch': service_hatch, 'pl_node_rack': node_rack, 'pl_service_stair': service_stair,
    'pl_item_globe': lambda: item('pl_item_globe', _globe), 'pl_item_keychain': lambda: item('pl_item_keychain', _keychain),
    'pl_item_mug': lambda: item('pl_item_mug', _mug), 'pl_item_chip': lambda: item('pl_item_chip', _chip),
    'pl_item_ledger': lambda: item('pl_item_ledger', _ledger), 'pl_item_key': lambda: item('pl_item_key', _key),
}
