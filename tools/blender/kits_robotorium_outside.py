"""kits_robotorium_outside.py - Concourse A's pieces for its playtest round (Eric's playtesters, 14 Dec): the ambushes
from behind (the demo pods between the shopfronts, robots asleep behind their glass; the floor vents the bugs come up
out of), the windows onto the Wasteland (the rim's back rooms, the Overlook's glass wall over its ledge), the view
itself (a prop of nothing but picture places: painted cards in rings round the plate at their real distances, the
desert floor far below, the pyramid's face under the edge: tools/pictures/robotorium_a_wastes.py paints them), and the
helipad out on the open sky (its deck and the plate's outside face as tiles, its markings and lights, the shuttle).

Every piece faces -Y with its back at +Y, standing on the floor at z = 0; a wall piece's face is at y = 0 and what is
behind it (in the wall) at +Y.
"""
import math
from mz import Mesh
from tiles import C, H

MATS = {
    'rt_facade':    dict(color=(0.16, 0.13, 0.2), metal=0.3, rough=0.55, shader='worn', grime=0.5),
    'rt_facade_d':  dict(color=(0.07, 0.06, 0.09), metal=0.2, rough=0.7, shader='worn', grime=0.6),
    'rt_win_lit':   dict(color=(1.0, 0.72, 0.42), emit=(1.0, 0.66, 0.36), energy=2.2, shader='glow', pulse=0.0),
    'rt_win_cyan':  dict(color=(0.4, 0.9, 1.0), emit=(0.35, 0.85, 1.0), energy=2.0, shader='glow', pulse=0.0),
    'rt_deck':      dict(color=(0.36, 0.36, 0.39), metal=0.12, rough=0.7, shader='worn', grime=0.5),
    'rt_deck_paint': dict(color=(0.95, 0.78, 0.12), metal=0.0, rough=0.7, shader='worn', grime=0.6),
    'rt_deck_white': dict(color=(0.9, 0.9, 0.86), metal=0.0, rough=0.7, shader='worn', grime=0.6),
    'rt_heli':      dict(color=(0.9, 0.86, 0.78), metal=0.25, rough=0.4, shader='worn', grime=0.55),
}                                      # (and the wreckage's rt_void, robotorium_wreck_parts.py)
POD_W, POD_D, POD_H = 2.0, 1.5, 3.1       # a demo pod: width, depth, height


# ---------------------------------------------------------------- the plate's outside, and the helipad's deck
def wall_rt_facade(seed):
    """The plate's outside face, seen from the helipad: dark violet cladding in tall panels, a band of small windows
    (most lit warm, a few cyan, some dark: as the Robotorium is seen from the wastes), a fin up one edge."""
    m = Mesh('wall')
    m.box((C, 0.3, H), at=(0, 0.15, H / 2), mat='rt_facade_d')
    for i, x in enumerate((-1.34, 0.0, 1.34)):
        m.box((1.28, 0.06, H - 0.1), at=(x, -0.03, H / 2), mat='rt_facade', bevel=0.012)
        for k in range(3):                                            # the window band, three to a panel
            lit = (seed * 7 + i * 3 + k) % 5
            mat = 'rt_void' if lit == 0 else ('rt_win_cyan' if lit == 1 else 'rt_win_lit')
            m.box((0.26, 0.02, 0.42), at=(x - 0.38 + k * 0.38, -0.065, 2.4), mat=mat)
        m.box((1.2, 0.05, 0.05), at=(x, -0.07, 2.13), mat='rt_steel')
    m.box((0.14, 0.22, H), at=(1.93, -0.11, H / 2), mat='rt_steel', bevel=0.02)          # a fin
    m.box((C, 0.12, 0.12), at=(0, -0.06, H - 0.06), mat='rt_steel')                     # the band at the top
    return m


def floor_rt_deck(seed):
    """The helipad's deck: steel plate in four squares, anti-slip studs, tie-down rings in the plate joints."""
    m = Mesh('floor')
    m.box((C, C, 0.24), at=(0, 0, -0.12), mat='rt_facade_d')
    for i in (-1, 1):
        for j in (-1, 1):
            m.box((1.96, 1.96, 0.03), at=(i, j, -0.016), mat='rt_deck', bevel=0.005)
    for k in range(-3, 4):                                             # studs in rows across each plate
        for j in (-1, 1):
            m.box((1.7, 0.03, 0.006), at=(-1, j + k * 0.24, 0.002), mat='rt_steel')
            m.box((0.03, 1.7, 0.006), at=(1 + k * 0.24, j, 0.002), mat='rt_steel')
    if seed % 2:
        m.ring(0.09, 0.018, at=(0, 0, 0.012), mat='rt_steel', seg=10, tseg=4)
    return m


TILES = {'wall_rt_facade': lambda: wall_rt_facade(1), 'wall_rt_facade2': lambda: wall_rt_facade(2),
         'wall_rt_facade3': lambda: wall_rt_facade(3), 'floor_rt_deck': lambda: floor_rt_deck(1),
         'floor_rt_deck2': lambda: floor_rt_deck(2)}


# ---------------------------------------------------------------- the ambushes
def demo_pod():
    """A demo pod (a station, section 4.6 of SPEC): a robot on show between two shopfronts, asleep behind sliding
    glass on a turntable, under a crown with the pod's header (its picture place "top"). Navy plinth with the mall's
    cyan toe light, cream back and pillars with the kiosk's teal pinstripe, a halo of light behind its head. The glass
    is two leaves (its parts "left" and "right") that slide out past the pillars as it wakes."""
    w, d, h = POD_W, POD_D, POD_H
    m = Mesh('rt_demo_pod')
    m.box((w, d, 0.18), at=(0, 0, 0.09), mat='rt_navy', bevel=0.02)                        # the plinth
    m.box((w - 0.1, 0.02, 0.04), at=(0, -d / 2 - 0.005, 0.1), mat='glow_cyan')
    m.cyl(0.62, 0.04, at=(0, -0.05, 0.2), mat='chrome', seg=24)                             # the turntable
    m.ring(0.6, 0.015, at=(0, -0.05, 0.22), mat='glow_cyan', seg=24, tseg=4)
    m.box((w, 0.12, h), at=(0, d / 2 - 0.06, h / 2), mat='rt_cream', bevel=0.02)            # the back
    m.box((w - 0.4, 0.02, 0.03), at=(0, d / 2 - 0.125, 1.0), mat='rt_teal')
    m.ring(0.42, 0.03, at=(0, d / 2 - 0.14, 2.15), rot=(90, 0, 0), mat='glow_cyan', seg=28, tseg=4)    # the halo
    for s in (-1, 1):                                                                       # the pillars
        x = s * (w / 2 - 0.1)
        m.box((0.2, d, h), at=(x, 0, h / 2), mat='rt_cream', bevel=0.04)
        m.box((0.03, 0.02, h - 0.7), at=(x - s * 0.02, -d / 2 - 0.005, h / 2), mat='glow_cyan')
        m.box((0.022, d - 0.2, 0.02), at=(x - s * 0.105, 0, 1.6), mat='rt_teal')
    m.box((w + 0.1, d + 0.06, 0.4), at=(0, 0, h - 0.2), mat='rt_navy', bevel=0.03)          # the crown
    m.box((w - 0.5, d - 0.5, 0.02), at=(0, 0, h - 0.41), mat='rt_glow_pk')                  # its downlight
    m.box((w + 0.02, 0.02, 0.04), at=(0, -d / 2 - 0.035, h - 0.43), mat='rt_yellow')
    leaves = []
    for s, name in ((-1, 'left'), (1, 'right')):                                            # the glass, two leaves
        g = Mesh(name)
        x = s * (w / 2 - 0.2) / 2
        g.box(((w - 0.4) / 2, 0.02, h - 0.62), at=(x, -d / 2 + 0.06, 0.18 + (h - 0.62) / 2), mat='glass')
        g.box(((w - 0.4) / 2, 0.035, 0.04), at=(x, -d / 2 + 0.06, 0.2), mat='chrome')
        g.box(((w - 0.4) / 2, 0.035, 0.04), at=(x, -d / 2 + 0.06, h - 0.44), mat='chrome')
        g.box((0.03, 0.04, h - 0.62), at=(-s * 0.01, -d / 2 + 0.06, 0.18 + (h - 0.62) / 2), mat='chrome')
        leaves.append(g.to_object(origin=(0, 0, 0)))
    solids = [[0, h / 2, d / 2 - 0.06, w, h, 0.12]] + [[s * (w / 2 - 0.1), h / 2, 0, 0.2, h, d] for s in (-1, 1)]
    return dict(objects=[m.to_object()] + leaves,
                meta=dict(type='prop', name='Demo Pod', station=True, solids=solids, time=0.7, sound='locker',
                          parts={'left': dict(move=(-0.75, 0, 0)), 'right': dict(move=(0.75, 0, 0))},
                          shut_box=[0, 1.3, d / 2 - 0.06, w - 0.4, 2.5, 0.1], stand=[0, 0, 0.05], front=1.1,
                          light=dict(color=(1.0, 0.82, 0.95), energy=1.1, range=4.0, at=(0, -0.2, h - 0.6)),
                          pictures=dict(top=dict(at=(0, -d / 2 - 0.035, h - 0.2), size=(w - 0.1, 0.3), glow=0.95))))


def floor_vent():
    """A floor vent in the arcade: a steel frame round a dark shaft, the grille hinged at its back edge (its part
    "grate"), flung up when something comes out of it."""
    m = Mesh('rt_floor_vent')
    m.box((1.5, 1.5, 0.03), at=(0, 0, 0.015), mat='rt_steel', bevel=0.01)
    m.box((1.24, 1.24, 0.034), at=(0, 0, 0.017), mat='rt_void')
    for s in (-1, 1):
        m.box((1.52, 0.06, 0.012), at=(0, s * 0.72, 0.035), mat='hazard')
    g = Mesh('grate')
    g.box((1.22, 1.22, 0.025), at=(0, 0, 0.05), mat='hull_dark', bevel=0.005)
    for k in range(-5, 6):
        g.box((1.18, 0.05, 0.03), at=(0, k * 0.105, 0.066), mat='rt_steel')
    return dict(objects=[m.to_object(), g.to_object(origin=(0, 0.6, 0.05))],
                meta=dict(type='prop', name='Floor Vent', blocks=False, time=0.3, sound='door_heavy',
                          parts={'grate': dict(rot_axis=(1, 0, 0), rot_deg=-105)}))


# ---------------------------------------------------------------- the windows onto the Wasteland
def outer_window():
    """A window in the rim's outer wall (its face is the wall's: `wall_face`): a pane 3.4 by 2.6 m in a navy frame with
    two mullions, a concrete surround, a deep reveal through the plate's wall to an outer frame flush with its face."""
    m = Mesh('rt_outer_window')
    x0, x1, z0, z1 = -1.7, 1.7, 0.7, 3.3
    m.box((C, 0.12, z0), at=(0, 0.06, z0 / 2), mat='rt_concrete')                         # the wall round it
    m.box((C, 0.12, H - z1), at=(0, 0.06, (H + z1) / 2), mat='rt_concrete')
    for s in (-1, 1):
        m.box((C / 2 - x1, 0.12, z1 - z0), at=(s * (x1 + (C / 2 - x1) / 2), 0.06, (z0 + z1) / 2), mat='rt_concrete')
    for (sx, sz, ax, az) in ((x1 - x0 + 0.24, 0.12, 0, z0 - 0.06), (x1 - x0 + 0.24, 0.12, 0, z1 + 0.06),
                             (0.12, z1 - z0, x0 - 0.06, (z0 + z1) / 2), (0.12, z1 - z0, x1 + 0.06, (z0 + z1) / 2)):
        m.box((sx, 0.14, sz), at=(ax, -0.04, az), mat='rt_navy', bevel=0.01)                 # the frame
    for x in (-0.57, 0.57):
        m.box((0.07, 0.08, z1 - z0), at=(x, -0.01, (z0 + z1) / 2), mat='rt_navy')
    m.box((x1 - x0 + 0.4, 0.34, 0.06), at=(0, -0.14, z0 - 0.13), mat='rt_steel')             # the sill
    m.box((x1 - x0, 0.02, z1 - z0), at=(0, 0.0, (z0 + z1) / 2), mat='pane')
    deep = C                                                                                  # the reveal
    m.box((x1 - x0, deep, 0.06), at=(0, deep / 2, z0 - 0.03), mat='rt_concrete_d')
    m.box((x1 - x0, deep, 0.06), at=(0, deep / 2, z1 + 0.03), mat='rt_concrete_d')
    for s in (-1, 1):
        m.box((0.06, deep, z1 - z0), at=(s * (x1 + 0.03), deep / 2, (z0 + z1) / 2), mat='rt_concrete_d')
    for (sx, sz, ax, az) in ((x1 - x0 + 0.3, 0.15, 0, z0 - 0.075), (x1 - x0 + 0.3, 0.15, 0, z1 + 0.075),
                             (0.15, z1 - z0, x0 - 0.075, (z0 + z1) / 2), (0.15, z1 - z0, x1 + 0.075, (z0 + z1) / 2)):
        m.box((sx, 0.1, sz), at=(ax, deep - 0.05, az), mat='rt_steel')                       # the outer frame
    m.box((C, 0.3, z0 - 0.15), at=(0, deep - 0.15, (z0 - 0.15) / 2), mat='rt_facade')         # the plate's face round it
    m.box((C, 0.3, H - z1 - 0.15), at=(0, deep - 0.15, (H + z1 + 0.15) / 2), mat='rt_facade')
    for s in (-1, 1):
        m.box((C / 2 - x1 - 0.15, 0.3, z1 - z0 + 0.3), at=(s * (C / 2 + x1 + 0.15) / 2, deep - 0.15, (z0 + z1) / 2),
              mat='rt_facade')
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='Window onto the Wasteland', mount='wall', wall_face=True, blocks=False))


def overlook_glass(upper):
    """A bay of the Overlook's glass wall, a storey tall (`upper`: the second and third storeys, plain), its face the
    wall's: brass mullions and a transom, a kick plate, glass; behind it, on the ground storey, the Ledge (the spec's
    ledge outside the plate's edge, invented): a deck 4 m deep to the plate's face, a low rail at its end."""
    name = 'rt_overlook_glass_up' if upper else 'rt_overlook_glass'
    m = Mesh(name)
    for s in (-1, 1):
        m.box((0.1, 0.16, H), at=(s * (C / 2 - 0.05), -0.02, H / 2), mat='brass')
    m.box((C, 0.16, 0.1), at=(0, -0.02, H - 0.05), mat='brass')
    m.box((C, 0.08, 0.06), at=(0, -0.01, 2.6), mat='brass')
    m.box((C - 0.1, 0.02, H - 0.1), at=(0, 0.0, H / 2), mat='pane')
    if not upper:
        m.box((C, 0.12, 0.3), at=(0, -0.02, 0.15), mat='rt_navy')
        m.box((C, C, 0.2), at=(0, C / 2, -0.1), mat='rt_deck')                                # the Ledge
        m.box((C, 0.06, 0.08), at=(0, C - 0.1, 1.0), mat='rt_steel')
        for x in (-1.5, 0.0, 1.5):
            m.box((0.06, 0.06, 1.0), at=(x, C - 0.1, 0.5), mat='rt_steel')
        m.box((C, 0.04, 0.03), at=(0, C - 0.1, 0.02), mat='hazard')
    else:
        m.box((0.12, 0.6, H), at=(0, C - 0.3, H / 2), mat='rt_facade')                       # a fin at the plate's face
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='The Overlook\'s glass', mount='wall', wall_face=True, blocks=False))


# ---------------------------------------------------------------- the view
FACADE = -10.0                   # the plate's face, metres in front of the prop (behind it: it stands on the helipad's middle)
FLOOR = -160.0                   # the desert floor, metres below the plate
RINGS = {                        # layer -> (radius, bottom, top): cards round the plate, six of 45 degrees each
    'sky': (3200.0, -330.0, 2300.0), 'peaks': (2600.0, -420.0, 250.0),
    'mesas': (1100.0, FLOOR - 8.0, 30.0), 'spires': (420.0, FLOOR - 5.0, -40.0)}
PANELS = 6
SPAN = 270.0                     # degrees round, from south-west through south to south-east (north is the plate)


def panel_angles():
    """The middle of each panel, degrees from straight out (south, the prop's front) toward the east."""
    step = SPAN / PANELS
    return [-SPAN / 2 + step / 2 + k * step for k in range(PANELS)]


def wastes_places(facade_z):
    """The picture places of the view: each ring's panels facing in, the desert floor (and a sharper patch of it under
    the plate), the pyramid's face sloping in under the edge, and the plate's face running on past the map either
    side. `facade_z` is how far in front of the prop the plate's face is (negative: behind it)."""
    out = {}
    half = math.radians(SPAN / PANELS / 2)
    for layer, (r, lo, hi) in RINGS.items():
        for k, a in enumerate(panel_angles()):
            t = math.radians(a)
            d = r * math.cos(half)                                     # the chord's middle
            out['%s_%d' % (layer, k)] = dict(at=(round(d * math.sin(t), 2), round(-d * math.cos(t), 2), (lo + hi) / 2),
                                            size=(round(2 * r * math.sin(half), 1), hi - lo), turn=round(a + 180, 3),
                                            glow=1.0, far=True, cut=layer != 'sky')
    out['ground'] = dict(at=(0, 0, FLOOR), size=(5600, 5600), tilt=-90, glow=1.0, far=True)
    out['ground_near'] = dict(at=(0, 0, FLOOR + 0.3), size=(1200, 1200), tilt=-90, glow=1.0, far=True)
    drop, lean = 160.0, math.radians(60)                               # the face: 60 degrees, down to the point
    slope = drop / math.sin(lean)
    inward = drop / math.tan(lean)
    out['flank'] = dict(at=(0, -facade_z + inward / 2, -1.0 - drop / 2), size=(760, round(slope, 1)), tilt=30,
                        glow=1.0, far=True, cut=True)
    for s, name in ((-1, 'facade_w'), (1, 'facade_e')):                # the plate's face past the map's ends
        out[name] = dict(at=(s * 360.0, -facade_z - 0.05, 6.0), size=(430, 14.0), glow=1.0, far=True)
    return out


def vista_wastes():
    """The Wasteland seen from the plate: nothing but picture places (and a token speck to carry them), set in the
    level on the helipad facing out (south)."""
    m = Mesh('rt_vista_wastes')
    m.box((0.02, 0.02, 0.02), at=(0, 0, -0.5), mat='rt_void')
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='The Wasteland', blocks=False, pictures=wastes_places(FACADE)))


# ---------------------------------------------------------------- the helipad
PAD_W, PAD_D = 24.0, 20.0         # the deck: six cells by five


def helipad_marks():
    """What is painted on the helipad and stands round its edge: the yellow edge line, the circle and the H, LANDING
    ZONE 1-A in white, edge lights (green on the corners, amber between), a windsock on its mast at the outer corner,
    and the truss under the deck where it leaves the plate. Its middle is the deck's."""
    m = Mesh('rt_helipad_marks')
    z = 0.012
    hw, hd = PAD_W / 2 - 0.5, PAD_D / 2 - 0.5
    for s in (-1, 1):                                                  # the edge line
        m.box((2 * hw, 0.25, 0.01), at=(0, s * hd, z), mat='rt_deck_paint')
        m.box((0.25, 2 * hd, 0.01), at=(s * hw, 0, z), mat='rt_deck_paint')
    for k in range(48):                                                # the circle, in short straight strokes
        a = 2 * math.pi * (k + 0.5) / 48
        m.box((0.95, 0.42, 0.01), at=(7.0 * math.cos(a), 7.0 * math.sin(a), z), rot=(0, 0, math.degrees(a) + 90),
              mat='rt_deck_paint')
    for s in (-1, 1):                                                  # the H
        m.box((0.7, 6.0, 0.01), at=(s * 1.8, 0, z + 0.002), mat='rt_deck_white')
    m.box((3.0, 0.7, 0.01), at=(0, 0, z + 0.002), mat='rt_deck_white')
    n = 0
    for (x, y) in [(sx * hw, sy * hd) for sx in (-1, 1) for sy in (-1, 1)] + \
            [(x, sy * hd) for x in (-6.0, 0.0, 6.0) for sy in (-1, 1)] + [(sx * hw, y) for sx in (-1, 1) for y in (-4.0, 4.0)]:
        corner = abs(abs(x) - hw) < 0.1 and abs(abs(y) - hd) < 0.1
        m.cyl(0.14, 0.1, at=(x, y, 0.05), mat='rt_steel', seg=10)
        m.ball(0.11, at=(x, y, 0.13), mat='glow_green' if corner else 'glow_amber', seg=10, scale=(1, 1, 0.7))
        n += 1
    mx, my = -hw + 0.6, -hd + 0.6                                      # the windsock, at the outer south-west corner
    m.cyl(0.06, 5.0, at=(mx, my, 2.5), mat='rt_steel', seg=8)
    m.ring(0.32, 0.025, at=(mx + 0.32, my, 4.8), rot=(0, 90, 0), mat='rt_steel', seg=12, tseg=4)
    m.cyl(0.3, 1.6, at=(mx + 1.1, my, 4.75), rot=(0, 90, 0), mat='glow_amber', seg=10, r2=0.14, caps=False)
    m.ball(0.12, at=(mx, my, 5.05), mat='glow_red', seg=8)
    for s in (-1, 1):                                                  # the truss under the deck, to the plate
        m.box((0.4, PAD_D, 0.5), at=(s * 6.0, 0, -0.55), mat='rt_steel')
        m.tube([(s * 6.0, -hd, -0.6), (s * 6.0, hd, -6.0)], 0.18, mat='rt_steel', seg=6)
    m.box((PAD_W, PAD_D, 0.3), at=(0, 0, -0.27), mat='rt_facade_d')
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='Landing Zone 1-A', blocks=False))


def shuttle():
    """The mall's courtesy shuttle, set down on the pad and left: a cream helicopter in the mall's teal and pink, its
    side door slid open on a cargo bay, its rotor drooping. 12 m nose to tail. A cargo bay you can reach into."""
    m = Mesh('rt_heli')
    prof = [(0.0, -3.6), (0.55, -3.45), (1.05, -2.9), (1.25, -2.0), (1.3, 0.0), (1.2, 1.4), (0.85, 2.4), (0.0, 2.8)]
    m.lathe([(r, z) for r, z in prof], at=(0, 0, 1.75), rot=(-90, 0, 0), mat='rt_heli', seg=18)      # the body, nose at -Y
    m.box((2.4, 4.0, 0.05), at=(0, -0.4, 1.95), mat='rt_teal')                                     # the livery band
    m.box((2.5, 4.0, 0.12), at=(0, -0.4, 1.6), mat='rt_pink')
    m.ball(1.05, at=(0, -2.85, 1.95), mat='glass', seg=14, scale=(1, 0.95, 0.8))                   # the canopy
    m.tube([(0, 2.6, 2.1), (0, 5.2, 2.5), (0, 8.0, 2.9)], lambda t: 0.42 - 0.26 * t, mat='rt_heli', seg=10)   # the boom
    m.box((0.12, 1.3, 1.5), at=(0, 7.9, 3.4), rot=(-20, 0, 0), mat='rt_teal')                     # the fin
    m.cyl(0.65, 0.06, at=(0.2, 7.9, 3.0), rot=(0, 90, 0), mat='hull_dark', seg=12)                 # the tail rotor
    for k in range(2):
        m.box((0.08, 1.3, 0.12), at=(0.25, 7.9, 3.0), rot=(k * 90 + 30, 0, 0), mat='rt_steel')
    for s in (-1, 1):                                                                             # the skids
        m.cyl(0.07, 5.6, at=(s * 1.2, -0.6, 0.1), rot=(90, 0, 0), mat='rt_steel', seg=8)
        for y in (-2.0, 1.0):
            m.tube([(s * 1.2, y, 0.1), (s * 0.9, y, 0.85)], 0.06, mat='rt_steel', seg=6)
    m.box((0.06, 1.8, 1.4), at=(-1.25, 0.2, 1.75), mat='rt_void')                                  # the open door
    m.box((0.08, 1.7, 1.35), at=(-1.32, 1.95, 1.75), mat='rt_heli')                                # slid back
    m.cyl(0.32, 0.5, at=(0, 0.2, 3.3), mat='hull_dark', seg=12)                                    # the mast
    m.cyl(0.18, 0.4, at=(0, 0.2, 3.7), mat='rt_steel', seg=10)
    for k in range(4):                                                                            # the blades, drooping
        a = math.radians(45 + k * 90)
        tip = (math.cos(a) * 5.6, 0.2 + math.sin(a) * 5.6, 3.25)
        m.tube([(math.cos(a) * 0.3, 0.2 + math.sin(a) * 0.3, 3.85), tip], lambda t: 0.16 - 0.05 * t, mat='hull_dark',
               seg=4, smooth=False)
    m.box((1.8, 0.02, 0.32), at=(-1.31, -1.3, 2.35), rot=(0, 0, 90), mat='rt_navy')                # a name plate
    solids = [[0, 1.6, 0.0, 2.6, 2.9, 6.0], [0, 2.6, -6.0, 0.8, 1.5, 4.0]]
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='Courtesy Shuttle', solids=solids, cells=(2, 3), blocks=True,
                          focus=(-1.3, 0.2, 1.5)))


def pad_flood():
    """A floodlight on its mast at the pad's inner corner: a lamp head on a yoke, aimed across the deck."""
    m = Mesh('rt_pad_flood')
    m.cyl(0.32, 0.12, at=(0, 0, 0.06), mat='rt_steel', seg=10)
    m.cyl(0.09, 4.4, at=(0, 0, 2.2), mat='rt_steel', seg=8)
    m.box((0.7, 0.08, 0.08), at=(0, 0, 4.4), mat='rt_steel')
    m.box((0.8, 0.45, 0.5), at=(0, -0.2, 4.55), rot=(-28, 0, 0), mat='hull_dark', bevel=0.04)
    m.box((0.66, 0.02, 0.38), at=(0, -0.44, 4.44), rot=(-28, 0, 0), mat='rt_win_lit')
    m.ball(0.08, at=(0, 0.1, 4.95), mat='glow_red', seg=8)
    return dict(objects=[m.to_object()],
                meta=dict(type='prop', name='Pad Floodlight', solid=(0.5, 4.6, 0.5), blocks=False,
                          light=dict(color=(1.0, 0.86, 0.7), energy=4.0, range=26.0, at=(0, -1.2, 4.2))))


PROPS = {'rt_pad_flood': pad_flood, 'rt_demo_pod': demo_pod, 'rt_floor_vent': floor_vent, 'rt_outer_window': outer_window,
         'rt_overlook_glass': lambda: overlook_glass(False), 'rt_overlook_glass_up': lambda: overlook_glass(True),
         'rt_vista_wastes': vista_wastes, 'rt_helipad_marks': helipad_marks, 'rt_heli': shuttle}
