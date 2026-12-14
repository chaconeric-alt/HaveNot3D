"""kits_port_liberty_gate.py - Port Liberty's Gate (Section 1 of the design doc "Port Liberty: level spec"): the facade's
marquee and billboards, the payroll kiosks, the checkpoint (its gate, badge reader, camera clusters), the weapons check
and its Armed Guest hatch, reception's desk and its Grand Arcade doors, the valet, lost property, the culvert's grate,
and the two robots of the Gate, Miss Peaches and the valet. Part of the Port Liberty kit (kits_port_liberty.py).

Signs, billboards, kiosks and banners take their pictures from the level's entry (their meta's "pictures": the art is
tools/pictures/port_liberty_signs.py and port_liberty_emblems.py). A camera's lamp is the material "status", which
PropWatch lights when the camera watches. A piece stands on the floor (z = 0) centred on its cell and faces -Y; one that
stands against a wall has its back at +Y; a wall-mounted one (mount "wall") has its back on the wall at y = 0.
"""
import math
from mz import Mesh, T, R
import kits_grand as G
from tiles import C, H

P, LAMP = G.P, G.LAMP
DW, DH, DT = 2.6, 3.2, 0.7          # a door's opening, as the other kits' (kits_works_bunker_crypt.py)
NEON = (1.0, 0.35, 0.75)
WARM = (1.0, 0.78, 0.5)
MATS = {}


# ---------------------------------------------------------------- the facade
def marquee():
    """The marquee over the main doors: a deep concrete canopy jutting from the facade, its face a long neon sign (the
    picture "sign", 4:1), bulbs along its underside. It hangs above head height, so it stops nothing."""
    m = Mesh('pl_marquee')
    w, d, z = 9.0, 3.2, 4.6
    m.box((w, d, 0.5), at=(0, 2.0 - d / 2, z), mat='pl_concrete', bevel=0.06)             # the canopy, its back on the facade
    m.box((w + 0.2, 0.3, 2.3), at=(0, 2.0 - d - 0.05, z + 1.1), mat='pl_dark', bevel=0.04)  # the sign's backing
    for sx in (-1, 1):
        m.box((0.5, 0.35, 2.5), at=(sx * (w / 2 + 0.15), 2.0 - d, z + 1.1), mat='pl_pink', bevel=0.04)
    for k in range(13):                                                                    # bulbs under it
        x = -w / 2 + 0.5 + k * (w - 1.0) / 12
        for y in (0.9, -0.6):
            m.ball(0.07, at=(x, y, z - 0.28), mat='pl_neon_warm', seg=8)
    for sx in (-1, 1):                                                                     # the struts back to the wall
        m.tube([(sx * 3.5, 2.0, z + 2.6), (sx * 3.5, 2.0 - d + 0.3, z + 0.3)], 0.06, mat='pl_steel', seg=6)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='The Marquee', blocks=False,
                pictures={'sign': dict(at=(0, 2.0 - d - 0.22, z + 1.1), size=(w - 0.3, 2.1), tilt=0, glow=1.3)},
                light=LAMP((0, -0.2, z - 0.8), 2.2, 13.0, WARM)))


def billboard():
    """A billboard high on the facade: a neon frame with a pictogram (the picture "face", 2:3), bulbs round it. The
    upper storey of a two-storey wall."""
    m = Mesh('pl_billboard')
    w, h, z = 2.4, 3.6, 5.8
    m.box((w + 0.3, 0.16, h + 0.3), at=(0, -0.08, z), mat='pl_dark', bevel=0.03)
    for (sx, sz, ax, az) in ((w + 0.3, 0.1, 0, z + h / 2 + 0.1), (w + 0.3, 0.1, 0, z - h / 2 - 0.1),
                             (0.1, h + 0.3, -w / 2 - 0.1, z), (0.1, h + 0.3, w / 2 + 0.1, z)):
        m.box((sx, 0.2, sz), at=(ax, -0.12, az), mat='pl_steel')
    for k in range(7):                                                                     # a cable down to the street
        m.box((0.05, 0.05, 0.5), at=(w / 2 + 0.3, -0.05, z - h / 2 - 0.3 - k * 0.5), mat='rubber')
    return P(m, 'Billboard', (w + 0.3, 2.0, 0.22), mount='wall', blocks=False,
             pictures={'face': dict(at=(0, -0.17, z), size=(w, h), tilt=0, glow=1.2)})


def sign_board():
    """A wall sign: a dark box with a neon picture (the picture "face", 8:3) above a door or a counter."""
    m = Mesh('pl_sign')
    w, h, z = 2.5, 0.94, 3.25
    m.box((w + 0.12, 0.14, h + 0.12), at=(0, -0.07, z), mat='pl_dark', bevel=0.02)
    for sx in (-1, 1):
        m.box((0.05, 0.25, 0.05), at=(sx * 0.9, -0.05, z + h / 2 + 0.1), mat='pl_steel')
    return P(m, 'Sign', (w, 1.0, 0.16), mount='wall', blocks=False,
             pictures={'face': dict(at=(0, -0.145, z), size=(w, h), tilt=0, glow=1.1)})


def banner():
    """A faction's banner hanging from a pole on the facade: deep red cloth with its badge (the picture "badge")."""
    m = Mesh('pl_banner')
    z0, z1 = 3.6, 7.0
    m.cyl(0.04, 1.3, at=(0, -0.35, z1 + 0.1), rot=(0, 90, 0), mat='pl_brass', seg=8)
    for sx in (-1, 1):
        m.box((0.06, 0.4, 0.06), at=(sx * 0.6, -0.18, z1 + 0.1), mat='pl_steel')
    m.box((1.1, 0.03, z1 - z0), at=(0, -0.35, (z0 + z1) / 2), mat='pl_velvet')
    m.prism([(-0.55, 0), (0.55, 0), (0, -0.5)], 0.03, at=(0, -0.335, z0), rot=(90, 0, 0), mat='pl_velvet')
    m.box((1.12, 0.035, 0.08), at=(0, -0.35, z1 - 0.05), mat='gold')
    return P(m, 'Banner', (1.2, 1.0, 0.4), mount='wall', blocks=False,
             pictures={'badge': dict(at=(0, -0.37, z1 - 0.85), size=(0.9, 0.9), tilt=0)})


# ---------------------------------------------------------------- the forecourt
def payroll_kiosk():
    """A payroll ATM: a squat steel cabinet with a hood, its screen (the picture "screen", 4:3) leaning back, a card
    slot and a cash tray, a coin sign on top ("top", square). It runs on the level's power ("dark")."""
    m = Mesh('pl_payroll_kiosk')
    m.box((1.2, 0.9, 1.9), at=(0, 0.05, 0.95), mat='pl_steel', bevel=0.05)
    m.box((1.24, 0.1, 0.18), at=(0, -0.42, 1.0), mat='pl_pink')
    m.box((1.3, 0.55, 0.12), at=(0, -0.3, 1.95), mat='pl_dark', bevel=0.02)               # the hood
    m.push(T(0, -0.36, 1.48) @ R(-12, 0, 0))
    m.box((0.82, 0.08, 0.6), at=(0, 0, 0), mat='pl_dark', bevel=0.02)
    m.box((0.7, 0.02, 0.5), at=(0, -0.045, 0), mat='screen')
    m.pop()
    m.box((0.32, 0.06, 0.05), at=(0.28, -0.42, 1.12), mat='glow_green')                    # the card slot
    m.box((0.5, 0.18, 0.08), at=(0, -0.38, 0.75), mat='pl_dark')                          # the cash tray
    for k in range(9):                                                                     # its keypad
        m.box((0.06, 0.03, 0.05), at=(-0.36 + (k % 3) * 0.09, -0.42, 1.18 - (k // 3) * 0.07), mat='pl_steel')
    m.box((0.6, 0.1, 0.6), at=(0, 0.2, 2.35), mat='pl_dark', bevel=0.02)                  # the sign on top
    return P(m, 'Payroll Kiosk', (1.2, 2.6, 0.9), light=LAMP((0, -0.8, 1.6), 0.3, 2.8, (0.3, 1.0, 0.5)),
             pictures={'screen': dict(at=(0, -0.43, 1.475), size=(0.68, 0.51), tilt=-12, glow=1.0),
                       'top': dict(at=(0, 0.145, 2.35), size=(0.54, 0.54), tilt=0, glow=1.0)},
             dark=['screen', 'glow_green', 'picture_lit'])


def bollard():
    m = Mesh('pl_bollard')
    m.cyl(0.18, 1.0, at=(0, 0, 0.5), mat='pl_concrete', seg=12)
    m.cyl(0.19, 0.12, at=(0, 0, 0.75), mat='hazard', seg=12)
    m.cyl(0.12, 0.08, at=(0, 0, 1.04), mat='glow_red', seg=12)
    return P(m, 'Bollard', (0.4, 1.1, 0.4))


def barrier():
    """The vehicle gate's barrier: a post with its striped arm down across the lane."""
    m = Mesh('pl_barrier')
    m.box((0.5, 0.5, 1.1), at=(-1.6, 0, 0.55), mat='pl_steel', bevel=0.04)
    m.box((3.4, 0.12, 0.14), at=(0.2, 0, 0.95), mat='hull')
    for k in range(6):
        m.box((0.28, 0.13, 0.15), at=(-1.0 + k * 0.6, 0, 0.95), mat='glow_red' if k % 2 else 'hazard')
    m.cyl(0.08, 0.1, at=(-1.6, 0, 1.15), mat='glow_amber', seg=10)
    return P(m, 'Vehicle Barrier', (3.8, 1.2, 0.5), blocks=False)


def lamp_post():
    m = Mesh('pl_lamp_post')
    m.cyl(0.22, 0.3, at=(0, 0, 0.15), mat='pl_concrete', seg=10)
    m.cyl(0.08, 5.6, at=(0, 0, 3.0), mat='pl_steel', seg=10)
    m.tube([(0, 0, 5.7), (0, -0.6, 5.9), (0, -1.1, 5.8)], 0.06, mat='pl_steel', seg=8)
    m.box((0.5, 0.4, 0.16), at=(0, -1.15, 5.7), mat='pl_dark', bevel=0.03)
    m.box((0.42, 0.32, 0.03), at=(0, -1.15, 5.61), mat='pl_neon_warm')
    return P(m, 'Lamp Post', (0.4, 6.0, 0.4), light=LAMP((0, -1.15, 5.3), 2.4, 16.0, (1.0, 0.75, 0.55)))


def trash_pile():
    """A heap of bags, crates and plastic tokens against the facade: a Credit Crab's nest."""
    import random
    rnd = random.Random(7)
    m = Mesh('pl_trash_pile')
    for k in range(14):
        s = rnd.uniform(0.35, 0.7)
        m.ball(s / 2, at=(rnd.uniform(-1.2, 1.2), rnd.uniform(-0.6, 0.9), s * 0.35), mat='pl_trash', seg=8,
               scale=(1.2, 1.0, 0.75))
    for k in range(3):
        m.box((0.6, 0.45, 0.4), at=(rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.9), 0.2), rot=(0, 0, rnd.uniform(0, 90)), mat='pl_rust')
    for k in range(30):
        m.cyl(0.05, 0.01, at=(rnd.uniform(-1.4, 1.4), rnd.uniform(-1.1, 1.0), rnd.uniform(0.0, 0.5)),
              rot=(rnd.uniform(-60, 60), rnd.uniform(-60, 60), 0), mat='pl_token', seg=8)
    return P(m, 'Trash Pile', (2.6, 0.9, 1.6), blocks=False)


def valet_stand():
    """The valet's podium: a lectern with a brass lamp and a key cabinet beside it."""
    m = Mesh('pl_valet_stand')
    m.box((0.7, 0.5, 1.1), at=(-0.3, 0, 0.55), mat='pl_velvet', bevel=0.03)
    m.box((0.8, 0.6, 0.06), at=(-0.3, -0.03, 1.13), rot=(-12, 0, 0), mat='pl_brass')
    m.box((0.6, 0.3, 1.5), at=(0.55, 0.15, 0.75), mat='pl_steel', bevel=0.03)
    for k in range(12):
        m.cyl(0.015, 0.06, at=(0.35 + (k % 4) * 0.13, -0.02, 0.9 + (k // 4) * 0.22), rot=(90, 0, 0), mat='pl_brass', seg=6)
    m.cyl(0.02, 0.4, at=(-0.55, 0.1, 1.35), mat='pl_brass', seg=6)
    m.ball(0.08, at=(-0.55, 0.1, 1.58), mat='pl_neon_warm', seg=8)
    return P(m, 'Valet Stand', (1.4, 1.6, 0.7))


# ---------------------------------------------------------------- the checkpoint
def camera_cluster():
    """Three to five cameras on a bracket, cables trailing; each with a lamp (the material "status")."""
    m = Mesh('pl_camera_cluster')
    z = 3.2
    m.box((0.5, 0.12, 0.3), at=(0, -0.06, z), mat='pl_steel', bevel=0.02)
    m.cyl(0.04, 0.6, at=(0, -0.35, z), rot=(90, 0, 0), mat='pl_steel', seg=8)
    for k, (ax, az, yaw, pitch) in enumerate(((-0.3, -0.12, 30, 20), (0.0, 0.1, 0, 25), (0.32, -0.1, -30, 15))):
        m.push(T(ax, -0.62, z + az) @ R(-pitch, 0, yaw))
        m.box((0.18, 0.42, 0.16), at=(0, 0, 0), mat='pl_cream' if k != 1 else 'pl_dark', bevel=0.03)
        m.cyl(0.06, 0.06, at=(0, -0.23, 0), rot=(90, 0, 0), mat='rubber', seg=10)
        m.cyl(0.04, 0.02, at=(0, -0.26, 0), rot=(90, 0, 0), mat='glass', seg=10)
        m.box((0.04, 0.03, 0.03), at=(0.06, -0.2, 0.09), mat='status')
        m.pop()
    m.tube([(0.2, -0.05, z - 0.15), (0.3, -0.08, z - 0.6), (0.25, -0.05, z - 1.1)], 0.015, mat='rubber', seg=4)
    return P(m, 'Camera Cluster', (0.9, 0.6, 0.9), mount='wall', blocks=False)


def badge_reader():
    """The gate's badge reader: a steel box with a slot, a little screen and a lamp."""
    m = Mesh('pl_badge_reader')
    z = 1.35
    m.box((0.36, 0.12, 0.55), at=(0, -0.06, z), mat='pl_steel', bevel=0.02)
    m.box((0.26, 0.02, 0.18), at=(0, -0.125, z + 0.12), mat='screen')
    m.box((0.2, 0.03, 0.03), at=(0, -0.13, z - 0.08), mat='pl_dark')
    m.box((0.06, 0.03, 0.06), at=(0.12, -0.13, z - 0.2), mat='status')
    return P(m, 'Badge Reader', (0.4, 0.6, 0.14), mount='wall', blocks=False, dark=['screen'])


def hasp():
    """The culvert grate's hasp: a rusted plate on the wall beside it with a padlock hanging open."""
    m = Mesh('pl_hasp')
    z = 1.0
    m.box((0.4, 0.06, 0.5), at=(0, -0.03, z), mat='pl_rust', bevel=0.01)
    m.box((0.14, 0.1, 0.16), at=(0, -0.1, z - 0.05), mat='pl_steel', bevel=0.02)
    m.ring(0.06, 0.012, at=(0, -0.1, z + 0.06), rot=(90, 0, 0), mat='pl_steel', seg=10, tseg=4)
    for zz in (z + 0.2, z - 0.2):
        m.cyl(0.025, 0.03, at=(0.15, -0.07, zz), rot=(90, 0, 0), mat='pl_steel', seg=6)
    return P(m, 'Hasp', (0.4, 0.6, 0.12), mount='wall', blocks=False)


def door_pl_gate():
    """The checkpoint's gate: a heavy grille of steel bars with a pink band and a lamp over it, sliding aside."""
    fr = Mesh('frame')
    side = (C - DW) / 2
    for s in (-1, 1):
        fr.box((side, DT, H), at=(s * (DW / 2 + side / 2), 0, H / 2), mat='pl_concrete')
        fr.box((0.2, DT + 0.16, DH + 0.1), at=(s * (DW / 2 + 0.1), 0, DH / 2), mat='pl_steel', bevel=0.03)
    fr.box((DW, DT, H - DH), at=(0, 0, DH + (H - DH) / 2), mat='pl_concrete')
    fr.box((DW + 0.4, DT + 0.16, 0.24), at=(0, 0, DH + 0.12), mat='pl_pink', bevel=0.03)
    fr.box((0.3, 0.1, 0.1), at=(0, -DT / 2 - 0.1, DH + 0.35), mat='lock')
    leaf = Mesh('leaf')
    for k in range(9):
        leaf.box((0.07, 0.12, DH - 0.1), at=(-DW / 2 + 0.15 + k * (DW - 0.3) / 8, 0, DH / 2), mat='pl_steel')
    for z in (0.3, 1.6, 2.9):
        leaf.box((DW - 0.1, 0.14, 0.12), at=(0, 0, z), mat='pl_steel')
    leaf.box((DW - 0.1, 0.16, 0.2), at=(0, 0, 1.15), mat='pl_pink')
    objs = [fr.to_object(), leaf.to_object(origin=(0, 0, 0))]
    objs[1].name = 'leaf'
    return dict(objects=objs, meta=dict(type='door', time=1.2, sound='door_heavy', parts={'leaf': dict(move=(DW - 0.2, 0, 0))}))


def door_pl_grate():
    """The culvert's grate: rusted bars in a concrete mouth, lifting up into the wall."""
    fr = Mesh('frame')
    side = (C - DW) / 2
    for s in (-1, 1):
        fr.box((side, DT, H), at=(s * (DW / 2 + side / 2), 0, H / 2), mat='pl_concrete_d')
    fr.box((DW, DT, H - 2.0), at=(0, 0, 2.0 + (H - 2.0) / 2), mat='pl_concrete_d')        # a low mouth: 2 m
    fr.box((DW + 0.2, DT + 0.1, 0.16), at=(0, 0, 2.0), mat='pl_rust')
    leaf = Mesh('leaf')
    for k in range(8):
        leaf.box((0.06, 0.06, 1.95), at=(-DW / 2 + 0.2 + k * (DW - 0.4) / 7, 0, 1.0), mat='pl_rust')
    for z in (0.2, 1.0, 1.8):
        leaf.box((DW - 0.1, 0.08, 0.06), at=(0, 0, z), mat='pl_rust')
    objs = [fr.to_object(), leaf.to_object(origin=(0, 0, 0))]
    objs[1].name = 'leaf'
    return dict(objects=objs, meta=dict(type='door', time=1.6, sound='door_heavy', parts={'leaf': dict(move=(0, 0, 1.9))}))


def check_counter():
    """The weapons check: a counter with a hatch in its grille, and behind it a wall of small numbered lockers."""
    m = Mesh('pl_check_counter')
    m.box((3.4, 0.5, 2.7), at=(0, 0.3, 1.35), mat='pl_steel')                              # the lockers
    for i in range(6):
        for j in range(4):
            x, z = -1.4 + i * 0.56, 0.5 + j * 0.6
            m.box((0.5, 0.04, 0.54), at=(x, 0.03, z), mat='pl_gray', bevel=0.01)
            m.box((0.12, 0.02, 0.06), at=(x + 0.14, 0.0, z + 0.15), mat='pl_cream')
            m.box((0.04, 0.03, 0.04), at=(x - 0.18, 0.0, z), mat='glow_green' if (i + j) % 3 else 'glow_red')
    m.box((3.4, 0.6, 1.1), at=(0, -0.45, 0.55), mat='pl_dark', bevel=0.03)                 # the counter
    m.box((3.5, 0.7, 0.06), at=(0, -0.45, 1.13), mat='pl_steel')
    m.box((3.4, 0.04, 0.16), at=(0, -0.77, 0.9), mat='pl_pink')
    for k in range(12):                                                                    # its grille, a hatch open in it
        if k in (5, 6):
            continue
        m.box((0.03, 0.03, 1.3), at=(-1.6 + k * 0.29, -0.7, 1.8), mat='pl_steel')
    m.box((3.4, 0.06, 0.06), at=(0, -0.7, 2.45), mat='pl_steel')
    return P(m, 'Weapons Check', (3.4, 2.7, 1.2))


def hatch():
    """The Armed Guest hatch on reception's side: a steel drawer in the wall, a lamp to say it holds something."""
    m = Mesh('pl_hatch')
    z = 1.1
    m.box((1.4, 0.2, 0.9), at=(0, -0.1, z), mat='pl_steel', bevel=0.03)
    m.box((1.1, 0.24, 0.35), at=(0, -0.12, z - 0.1), mat='pl_dark', bevel=0.02)
    m.box((0.5, 0.05, 0.05), at=(0, -0.25, z - 0.1), mat='pl_brass')
    m.box((0.1, 0.05, 0.1), at=(0.5, -0.23, z + 0.3), mat='glow_amber')
    return P(m, 'Armed Guest Hatch', (1.4, 1.6, 0.26), mount='wall', blocks=False)


# ---------------------------------------------------------------- reception
def desk():
    """Reception's guest desk: three angled pink panels with porcelain discs, a brass top, a bell, the hostess's
    screens facing her side (+Y)."""
    m = Mesh('pl_desk')
    for k, yaw in ((-1, 22), (0, 0), (1, -22)):
        m.push(T(k * 1.15, -0.2 * abs(k), 0) @ R(0, 0, yaw))
        m.box((1.2, 0.7, 1.05), at=(0, 0, 0.52), mat='pl_pink', bevel=0.04)
        m.cyl(0.26, 0.03, at=(0, -0.36, 0.55), rot=(90, 0, 0), mat='pl_cream', seg=20)
        m.ring(0.26, 0.02, at=(0, -0.37, 0.55), rot=(90, 0, 0), mat='pl_brass', seg=20, tseg=4)
        m.box((1.26, 0.82, 0.06), at=(0, 0.02, 1.08), mat='pl_brass')
        m.pop()
    m.cyl(0.09, 0.02, at=(0.3, -0.1, 1.12), mat='pl_brass', seg=12)                        # the bell
    m.ball(0.07, at=(0.3, -0.1, 1.14), mat='pl_brass', seg=10, scale=(1, 1, 0.8))
    for x in (-0.6, 0.6):
        m.push(T(x, 0.2, 1.3) @ R(15, 0, 180))
        m.box((0.5, 0.06, 0.34), at=(0, 0, 0), mat='pl_dark')
        m.box((0.44, 0.02, 0.28), at=(0, -0.035, 0), mat='screen')
        m.pop()
    return P(m, 'Guest Desk', (3.4, 1.2, 1.0), light=LAMP((0, -0.6, 1.8), 0.6, 5.0, NEON))


def arcade_doors():
    """The Grand Arcade doors: tall brass-framed doors under a neon arch, shut on the arcade beyond."""
    m = Mesh('pl_arcade_doors')
    w, h = 3.0, 3.2
    m.box((w + 0.5, 0.2, h + 0.3), at=(0, -0.1, (h + 0.3) / 2), mat='pl_brass', bevel=0.03)
    for s in (-1, 1):
        m.box((w / 2 - 0.08, 0.12, h - 0.1), at=(s * w / 4, -0.24, h / 2), mat='pl_dark', bevel=0.02)
        m.box((w / 2 - 0.4, 0.13, h - 0.7), at=(s * w / 4, -0.25, h / 2), mat='glass')
        m.box((0.05, 0.16, 0.7), at=(s * 0.12, -0.3, 1.3), mat='pl_brass')
    pts = [(math.cos(math.pi * k / 16) * (w / 2 + 0.2), h + 0.15 + math.sin(math.pi * k / 16) * 0.55) for k in range(17)]
    m.tube([(x, -0.28, z) for x, z in pts], 0.04, mat='pl_neon_pink', seg=6)
    return P(m, 'Grand Arcade Doors', (w + 0.5, 3.9, 0.35), mount='wall', light=LAMP((0, -0.8, 3.4), 0.8, 6.0, NEON))


def vip_lift():
    """The High Rollers' lift: gold doors with a diamond, shut, a call plate beside them."""
    m = Mesh('pl_vip_lift')
    w, h = 2.0, 3.0
    m.box((w + 0.4, 0.18, h + 0.3), at=(0, -0.09, (h + 0.3) / 2), mat='pl_dark', bevel=0.02)
    for s in (-1, 1):
        m.box((w / 2 - 0.04, 0.1, h - 0.1), at=(s * w / 4, -0.2, h / 2), mat='gold', bevel=0.01)
    m.prism([(0, 0.35), (-0.3, 0), (0, -0.45), (0.3, 0)], 0.04, at=(0, -0.24, 1.8), rot=(90, 0, 0), mat='pl_neon_warm')
    m.box((0.2, 0.06, 0.32), at=(w / 2 + 0.35, -0.04, 1.4), mat='pl_brass')
    m.box((0.08, 0.07, 0.08), at=(w / 2 + 0.35, -0.08, 1.45), mat='glow_amber')
    return P(m, 'VIP Lift', (w + 0.8, 3.3, 0.3), mount='wall')


def map_stand():
    """A map board: a lectern with a screen leaning back, the corporate mark on its post (the picture "mark")."""
    m = Mesh('pl_map_stand')
    m.box((0.6, 0.5, 0.1), at=(0, 0, 0.05), mat='pl_steel', bevel=0.02)
    m.box((0.3, 0.25, 1.1), at=(0, 0, 0.6), mat='pl_pink', bevel=0.03)
    m.push(T(0, -0.05, 1.3) @ R(-30, 0, 0))
    m.box((0.9, 0.08, 0.6), at=(0, 0, 0), mat='pl_dark', bevel=0.02)
    m.box((0.8, 0.02, 0.5), at=(0, -0.045, 0), mat='screen')
    m.pop()
    return P(m, 'Map Board', (0.9, 1.6, 0.6), pictures={'mark': dict(at=(0, -0.13, 0.7), size=(0.26, 0.26), tilt=0, glow=0.8)},
             dark=['screen'])


def lost_cage():
    """Lost property: a wire cage over a counter, shelves of luggage in it, a little window to ask at."""
    import random
    rnd = random.Random(11)
    m = Mesh('pl_lost_cage')
    m.box((3.4, 1.0, 0.08), at=(0, 0, 2.6), mat='pl_steel')
    for x in (-1.68, 1.68):
        m.box((0.06, 1.0, 2.6), at=(x, 0, 1.3), mat='pl_steel')
    for k in range(18):
        m.box((0.015, 0.015, 2.5), at=(-1.62 + k * 0.19, -0.5, 1.3), mat='pl_steel')
    for z in (0.3, 1.0, 1.6, 2.2):
        m.box((3.3, 0.02, 0.02), at=(0, -0.5, z), mat='pl_steel')
    for z in (0.05, 0.9, 1.7):
        m.box((3.3, 0.8, 0.05), at=(0, 0.05, z), mat='pl_gray')
        x = -1.4
        while x < 1.3:
            w = rnd.uniform(0.35, 0.7)
            hh = rnd.uniform(0.3, 0.6)
            m.box((w, 0.6, hh), at=(x + w / 2, 0.05, z + hh / 2 + 0.03), mat=rnd.choice(['pl_leather', 'pl_fabric', 'pl_rust', 'pl_velvet']), bevel=0.03)
            x += w + 0.05
    return P(m, 'Lost Property', (3.4, 2.7, 1.0))


def luggage():
    """Locked mercenary luggage: a battered steel trunk, its faction's stencil worn off, a lock with a lamp."""
    m = Mesh('pl_luggage')
    m.box((1.0, 0.6, 0.55), at=(0, 0, 0.3), mat='pl_rust', bevel=0.04)
    m.box((1.02, 0.62, 0.1), at=(0, 0, 0.58), mat='pl_steel', bevel=0.02)
    for x in (-0.35, 0.35):
        m.box((0.08, 0.64, 0.6), at=(x, 0, 0.3), mat='pl_steel')
    m.box((0.16, 0.06, 0.14), at=(0, -0.32, 0.45), mat='pl_steel')
    m.box((0.05, 0.03, 0.04), at=(0, -0.35, 0.48), mat='lock')
    return P(m, 'Mercenary Luggage', (1.0, 0.65, 0.62))


def shuttle_post():
    """The way home: a transit post where the Bunker's runners wait, a lamp on top."""
    m = Mesh('pl_shuttle_post')
    m.box((0.6, 0.6, 0.12), at=(0, 0, 0.06), mat='pl_concrete')
    m.box((0.3, 0.3, 2.2), at=(0, 0, 1.2), mat='hazard', bevel=0.03)
    m.box((0.8, 0.12, 0.5), at=(0, -0.2, 2.0), mat='pl_dark', bevel=0.02)
    m.box((0.6, 0.03, 0.3), at=(0, -0.27, 2.0), mat='glow_amber')
    m.cyl(0.12, 0.12, at=(0, 0, 2.4), mat='glow_amber', seg=10)
    return P(m, 'Transit Post', (0.6, 2.5, 0.6), light=LAMP((0, -0.6, 2.5), 0.8, 6.0, (1.0, 0.7, 0.3)))


# ---------------------------------------------------------------- the Gate's robots (actors: still, they talk)
def hostess():
    """Miss Peaches: a bubblegum-pink porcelain hostess on a hover column, a bob of glossy hair, painted eyes, hands
    folded. Stands behind the guest desk. An actor's model (defs: pl_miss_peaches)."""
    m = Mesh('pl_hostess')
    m.cyl(0.32, 0.1, at=(0, 0, 0.05), mat='pl_dark', seg=16)
    m.cyl(0.2, 0.8, at=(0, 0, 0.5), r2=0.32, mat='pl_rose', seg=16)                      # the skirt, a column
    m.ball(0.26, at=(0, 0, 1.12), mat='pl_rose', seg=14, scale=(1.0, 0.75, 1.1))          # the bodice
    m.cyl(0.07, 0.12, at=(0, 0, 1.42), mat='pl_cream', seg=10)
    m.ball(0.2, at=(0, 0, 1.62), mat='pl_cream', seg=16, scale=(0.9, 0.95, 1.05))         # the head
    m.ball(0.23, at=(0, 0.04, 1.68), mat='pl_pink', seg=14, scale=(1.0, 0.95, 0.85))      # the hair
    for x in (-0.07, 0.07):
        m.ball(0.03, at=(x, -0.18, 1.63), mat='pl_dark', seg=8)
        m.box((0.06, 0.01, 0.012), at=(x, -0.19, 1.67), mat='pl_dark')
    m.box((0.06, 0.01, 0.015), at=(0, -0.19, 1.54), mat='pl_pink')
    for s in (-1, 1):                                                                      # arms, hands folded before her
        m.tube([(s * 0.26, 0, 1.28), (s * 0.3, -0.08, 1.05), (s * 0.08, -0.22, 0.98)], 0.045, mat='pl_rose', seg=8)
    m.ball(0.06, at=(0, -0.22, 0.98), mat='pl_cream', seg=8)
    m.box((0.1, 0.012, 0.06), at=(0, -0.2, 1.22), mat='pl_neon_pink')                    # her name badge
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Miss Peaches'))


def valet():
    """The valet: a tall, thin, obsolete robot in a faded red jacket with brass buttons and a pillbox cap, white
    gloves, a visor for a face. An actor's model (defs: pl_valet)."""
    m = Mesh('pl_valet')
    for s in (-1, 1):
        m.cyl(0.05, 0.9, at=(s * 0.1, 0, 0.45), mat='pl_steel', seg=8)
        m.box((0.12, 0.22, 0.06), at=(s * 0.1, -0.05, 0.03), mat='pl_dark')
    m.box((0.42, 0.28, 0.7), at=(0, 0, 1.25), mat='pl_velvet', bevel=0.06)                # the jacket
    for k in range(4):
        m.ball(0.022, at=(0.06, -0.145, 1.05 + k * 0.13), mat='pl_brass', seg=6)
    m.cyl(0.05, 0.15, at=(0, 0, 1.66), mat='pl_steel', seg=8)
    m.box((0.26, 0.24, 0.28), at=(0, 0, 1.86), mat='pl_steel', bevel=0.06)                # the head
    m.box((0.22, 0.02, 0.07), at=(0, -0.125, 1.88), mat='glow_amber')                    # the visor
    m.cyl(0.13, 0.12, at=(0, 0, 2.06), mat='pl_velvet', seg=14)                          # the cap
    m.cyl(0.135, 0.02, at=(0, 0, 2.11), mat='pl_brass', seg=14)
    for s in (-1, 1):
        m.tube([(s * 0.23, 0, 1.52), (s * 0.27, -0.02, 1.2), (s * 0.24, -0.1, 0.95)], 0.04, mat='pl_velvet', seg=8)
        m.ball(0.055, at=(s * 0.24, -0.11, 0.92), mat='pl_cream', seg=8)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='The Valet'))


PROPS = {
    'pl_marquee': marquee, 'pl_billboard': billboard, 'pl_sign': sign_board, 'pl_banner': banner,
    'pl_payroll_kiosk': payroll_kiosk, 'pl_bollard': bollard, 'pl_barrier': barrier, 'pl_lamp_post': lamp_post,
    'pl_trash_pile': trash_pile, 'pl_valet_stand': valet_stand, 'pl_camera_cluster': camera_cluster,
    'pl_badge_reader': badge_reader, 'door_pl_gate': door_pl_gate, 'door_pl_grate': door_pl_grate,
    'pl_check_counter': check_counter, 'pl_hatch': hatch, 'pl_desk': desk, 'pl_arcade_doors': arcade_doors,
    'pl_vip_lift': vip_lift, 'pl_map_stand': map_stand, 'pl_lost_cage': lost_cage, 'pl_luggage': luggage,
    'pl_shuttle_post': shuttle_post, 'pl_hasp': hasp, 'pl_hostess': hostess, 'pl_valet': valet,
}
