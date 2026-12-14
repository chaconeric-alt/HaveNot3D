"""actors_port_liberty.py - Port Liberty's creatures and security machines as rigged monsters (the design doc "Port
Liberty: level spec"). Floor One's: the Fizz Mite, a fist-sized sac of fizzing chemical on six thread legs; the Velvet
Creeper, a heap of pink velvet tendrils like a fallen curtain; the Lost Guest, a fungal mass grown out of a hotel
bathrobe. Floor Two's: the Marrow Slug, the Kibble Brood, the collector (a floating debt robot) and the cell patrol. Each
has the clips every monster plays (idle, walk, attack, hurt, die) on a rig of two or three bones, so it breathes,
sways and lunges rather than sliding about stiff. Their materials are the Port Liberty kit's (their defs say "kit":
"port_liberty"). Built with build_all.py into actors/.

A model stands on the floor (z = 0) and faces -Y.
"""
import math
import random
import mz
from mz import Mesh, Rig
from actors import cyc, sn
import kits_port_liberty as PL


def _kit():
    mz.define_materials(PL.MATS)
    mz.ATLAS = {}


def fizz_mite():
    """The Fizz Mite: a translucent blue sac with a glowing core, six thread legs; it pulses as it breathes, bobs as it
    darts, and lunges to bite."""
    _kit()
    m = Mesh('pl_fizz_mite')
    m.bone = 'legs'
    for k in range(6):
        a = math.radians(30 + k * 60)
        m.tube([(0.15 * math.cos(a), 0.15 * math.sin(a), 0.25), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.2),
                (0.36 * math.cos(a), 0.36 * math.sin(a), 0.0)], 0.012, mat='pl_dark', seg=4)
    m.bone = 'sac'
    m.ball(0.22, at=(0, 0, 0.3), mat='pl_sac', seg=12, scale=(1.0, 1.1, 0.85))
    m.ball(0.1, at=(0, 0, 0.3), mat='pl_chem_glow', seg=8)
    ob = m.to_object()
    r = Rig('pl_fizz_mite_rig')
    r.bone('legs', (0, 0, 0), (0, 0, 0.2))
    r.bone('sac', (0, 0, 0.2), (0, 0, 0.5), 'legs')
    r.build(ob)
    r.clip('idle-loop', 1.6, {'sac': cyc(1.6, 8, lambda p: ((0, 0, 0), (0, 0, 0), (1 + 0.06 * sn(p), 1 + 0.06 * sn(p), 1 - 0.05 * sn(p))))})
    r.clip('walk-loop', 0.4, {'sac': cyc(0.4, 4, lambda p: ((6 * sn(p), 0, 0), (0, 0, 0.04 * abs(sn(p)))))})
    r.clip('attack', 0.45, {'sac': [(0, (0, 0, 0), (0, 0, 0)), (0.15, (-25, 0, 0), (0, -0.18, 0.05)), (0.45, (0, 0, 0), (0, 0, 0))]})
    r.clip('hurt', 0.25, {'sac': [(0, (0, 0, 0)), (0.08, (0, 18, 0)), (0.25, (0, 0, 0))]})
    r.clip('die', 0.7, {'sac': [(0, (0, 0, 0), (0, 0, 0), (1, 1, 1)), (0.3, (0, 0, 0), (0, 0, -0.05), (1.3, 1.3, 0.6)),
                                (0.7, (0, 0, 0), (0, 0, -0.18), (1.5, 1.5, 0.15))]})
    return ob, r


def creeper():
    """The Velvet Creeper: a heap of pink velvet tendrils that sways like a curtain in a draught, rears up as it hunts and
    lashes forward to strike."""
    _kit()
    rnd = random.Random(21)
    m = Mesh('pl_creeper')
    m.bone = 'base'
    m.ball(0.45, at=(0, 0, 0.3), mat='pl_tendril', seg=12, scale=(1.2, 1.1, 0.7))
    m.bone = 'top'
    for k in range(9):
        a = k * 2 * math.pi / 9 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.5, 0.9)
        h = rnd.uniform(0.7, 1.2)
        m.tube([(0.1 * math.cos(a), 0.1 * math.sin(a), 0.5), (0.3 * math.cos(a), 0.3 * math.sin(a), h),
                (r * math.cos(a), r * math.sin(a), h * 0.6), (r * 1.1 * math.cos(a), r * 1.1 * math.sin(a), 0.0)],
               0.05, mat='pl_tendril', seg=6)
    ob = m.to_object()
    rig = Rig('pl_creeper_rig')
    rig.bone('base', (0, 0, 0), (0, 0, 0.4))
    rig.bone('top', (0, 0, 0.4), (0, 0, 1.1), 'base')
    rig.build(ob)
    rig.clip('idle-loop', 3.0, {'top': cyc(3.0, 8, lambda p: (4 * sn(p), 6 * sn(p, 0.25), 0))})
    rig.clip('walk-loop', 0.8, {'top': cyc(0.8, 6, lambda p: (-8 + 5 * sn(p), 8 * sn(p, 0.25), 0))})
    rig.clip('attack', 0.7, {'top': [(0, (0, 0, 0)), (0.3, (20, 0, 0)), (0.42, (-35, 0, 0)), (0.7, (0, 0, 0))]})
    rig.clip('hurt', 0.3, {'top': [(0, (0, 0, 0)), (0.1, (14, 0, 10)), (0.3, (0, 0, 0))]})
    rig.clip('die', 1.0, {'top': [(0, (0, 0, 0), (0, 0, 0), (1, 1, 1)), (0.5, (30, 0, 20), (0, 0, -0.1), (1.2, 1.2, 0.7)),
                                  (1.0, (60, 0, 30), (0, 0, -0.35), (1.4, 1.4, 0.35))]})
    return ob, rig


def lost_guest():
    """The Lost Guest: a fungal mass the size of a man in a pink bathrobe, pale lumps and flat grey caps, glowing spores.
    It breathes slowly, lurches when it moves, and slams down to strike."""
    _kit()
    rnd = random.Random(31)
    m = Mesh('pl_lost_guest')
    m.bone = 'base'
    m.box((1.0, 0.8, 0.5), at=(0, 0.05, 0.25), mat='pl_satin', bevel=0.2)
    m.bone = 'mass'
    m.ball(0.6, at=(0, 0, 0.6), mat='pl_fungus', seg=14, scale=(1.1, 1.0, 0.95))
    for k in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.2, 0.55)
        m.ball(rnd.uniform(0.15, 0.3), at=(r * math.cos(a), r * math.sin(a), rnd.uniform(0.7, 1.5)), mat='pl_fungus', seg=10)
    for k in range(5):
        a = rnd.uniform(0, 2 * math.pi)
        m.cyl(rnd.uniform(0.15, 0.3), 0.05, at=(0.3 * math.cos(a), 0.3 * math.sin(a), rnd.uniform(1.3, 1.75)), mat='pl_gray', seg=12)
        m.ball(0.05, at=(0.4 * math.cos(a), 0.4 * math.sin(a), rnd.uniform(0.8, 1.4)), mat='pl_spore', seg=6)
    ob = m.to_object()
    rig = Rig('pl_lost_guest_rig')
    rig.bone('base', (0, 0, 0), (0, 0, 0.45))
    rig.bone('mass', (0, 0, 0.45), (0, 0, 1.6), 'base')
    rig.build(ob)
    rig.clip('idle-loop', 4.0, {'mass': cyc(4.0, 8, lambda p: ((0, 0, 0), (0, 0, 0), (1 + 0.05 * sn(p), 1 + 0.05 * sn(p), 1 + 0.03 * sn(p))))})
    rig.clip('walk-loop', 1.6, {'mass': cyc(1.6, 6, lambda p: (-6, 7 * sn(p), 0))})
    rig.clip('attack', 1.2, {'mass': [(0, (0, 0, 0)), (0.55, (18, 0, 0)), (0.75, (-30, 0, 0)), (1.2, (0, 0, 0))]})
    rig.clip('hurt', 0.4, {'mass': [(0, (0, 0, 0)), (0.12, (10, 0, -8)), (0.4, (0, 0, 0))]})
    rig.clip('die', 1.6, {'mass': [(0, (0, 0, 0), (0, 0, 0), (1, 1, 1)), (0.8, (20, 0, 10), (0, 0, -0.2), (1.15, 1.15, 0.7)),
                                   (1.6, (35, 0, 20), (0, 0, -0.5), (1.3, 1.3, 0.35))]})
    return ob, rig


# ---------------------------------------------------------------- Floor Two
def marrow_slug():
    """The Marrow Slug: a pale bulky crawler from the red wing's medical waste, three fat segments and a puckered mouth
    ringed with bone-white teeth, sacs of green along its back. It heaves along, rears and spits."""
    _kit()
    m = Mesh('pl_marrow_slug')
    m.bone = 'tail'
    m.ball(0.42, at=(0, 0.75, 0.38), mat='pl_bone', seg=14, scale=(0.9, 1.3, 0.85))
    m.ball(0.18, at=(0, 1.3, 0.22), mat='pl_bone', seg=10, scale=(0.8, 1.4, 0.7))
    m.bone = 'body'
    m.ball(0.55, at=(0, 0.0, 0.5), mat='pl_bone', seg=16, scale=(1.0, 1.25, 0.9))
    for k in range(4):
        m.ball(0.12, at=((-1) ** k * 0.22, -0.2 + k * 0.25, 0.95), mat='pl_waste', seg=8)
    m.bone = 'head'
    m.ball(0.38, at=(0, -0.7, 0.62), mat='pl_bone', seg=14, scale=(0.95, 0.9, 0.9))
    m.cyl(0.2, 0.12, at=(0, -1.0, 0.65), rot=(90, 0, 0), mat='pl_red', seg=12)
    for k in range(8):
        a = k * 2 * math.pi / 8
        m.cyl(0.03, 0.08, at=(0.16 * math.cos(a), -1.06, 0.65 + 0.16 * math.sin(a)), rot=(90, 0, 0), r2=0.005, mat='pl_ivory', seg=5)
    ob = m.to_object()
    r = Rig('pl_marrow_slug_rig')
    r.bone('body', (0, 0.35, 0.5), (0, -0.35, 0.5))
    r.bone('head', (0, -0.35, 0.55), (0, -1.0, 0.65), 'body')
    r.bone('tail', (0, 0.35, 0.45), (0, 1.3, 0.25), 'body')
    r.build(ob)
    r.clip('idle-loop', 3.0, {'body': cyc(3.0, 8, lambda p: ((0, 0, 0), (0, 0, 0), (1 + 0.04 * sn(p), 1 + 0.04 * sn(p), 1)))})
    r.clip('walk-loop', 1.4, {'body': cyc(1.4, 8, lambda p: ((0, 0, 0), (0, 0.06 * sn(p), 0), (1, 1, 1 + 0.1 * sn(p)))),
                              'head': cyc(1.4, 8, lambda p: (6 * sn(p, 0.25), 0, 0)),
                              'tail': cyc(1.4, 8, lambda p: (-6 * sn(p, 0.25), 0, 8 * sn(p)))})
    r.clip('attack', 0.9, {'head': [(0, (0, 0, 0)), (0.4, (30, 0, 0)), (0.55, (-20, 0, 0)), (0.9, (0, 0, 0))],
                           'body': [(0, (0, 0, 0)), (0.4, (8, 0, 0)), (0.9, (0, 0, 0))]})
    r.clip('hurt', 0.35, {'body': [(0, (0, 0, 0)), (0.1, (0, 10, 6)), (0.35, (0, 0, 0))]})
    r.clip('die', 1.2, {'body': [(0, (0, 0, 0), (0, 0, 0), (1, 1, 1)), (1.2, (0, 0, 0), (0, 0, -0.3), (1.3, 1.3, 0.4))],
                        'head': [(0, (0, 0, 0)), (1.2, (-25, 0, 10))]})
    return ob, r


def kibble_brood():
    """A Kibble Brood: a squat segmented body the size of a dog, brown as the pellets it grew in, a wide mouth and six
    stubby legs; they come in swarms."""
    _kit()
    m = Mesh('pl_kibble_brood')
    m.bone = 'body'
    for k in range(3):
        m.ball(0.22 - k * 0.03, at=(0, 0.05 + k * 0.22, 0.28), mat='pl_kibble' if k % 2 == 0 else 'pl_ochre', seg=12,
               scale=(1.1, 0.9, 0.85))
    for k in range(6):
        sx = (-1) ** k
        y = -0.05 + (k // 2) * 0.22
        m.tube([(sx * 0.16, y, 0.22), (sx * 0.3, y - 0.04, 0.12), (sx * 0.32, y - 0.06, 0.0)], 0.03, mat='pl_dark', seg=5)
    m.bone = 'head'
    m.ball(0.2, at=(0, -0.22, 0.3), mat='pl_kibble', seg=12, scale=(1.15, 0.9, 0.85))
    m.box((0.22, 0.04, 0.05), at=(0, -0.39, 0.25), mat='pl_dark')
    for x in (-0.08, 0.08):
        m.ball(0.035, at=(x, -0.36, 0.38), mat='glow_amber', seg=6)
    ob = m.to_object()
    r = Rig('pl_kibble_brood_rig')
    r.bone('body', (0, 0.4, 0.28), (0, -0.1, 0.28))
    r.bone('head', (0, -0.1, 0.3), (0, -0.42, 0.3), 'body')
    r.build(ob)
    r.clip('idle-loop', 1.2, {'body': cyc(1.2, 6, lambda p: ((0, 0, 0), (0, 0, 0), (1 + 0.05 * sn(p), 1 + 0.05 * sn(p), 1)))})
    r.clip('walk-loop', 0.35, {'body': cyc(0.35, 4, lambda p: ((0, 4 * sn(p), 0), (0, 0, 0.03 * abs(sn(p)))))})
    r.clip('attack', 0.4, {'head': [(0, (0, 0, 0)), (0.12, (-20, 0, 0)), (0.22, (25, 0, 0)), (0.4, (0, 0, 0))]})
    r.clip('hurt', 0.25, {'body': [(0, (0, 0, 0)), (0.08, (0, 0, 15)), (0.25, (0, 0, 0))]})
    r.clip('die', 0.7, {'body': [(0, (0, 0, 0), (0, 0, 0)), (0.7, (0, 180, 0), (0, 0, 0.05))]})
    return ob, r


def collector():
    """A collector: a floating debt robot, a polished gunmetal egg with an amber visor, a ledger clamped in one arm and
    a hooked grabber in the other, a little fan skirt under it. Polite to a fault."""
    _kit()
    Z = 1.6
    m = Mesh('pl_collector')
    m.bone = 'body'
    m.ball(0.42, at=(0, 0, Z), mat='pl_gunmetal', seg=16, scale=(1.0, 0.9, 1.15))
    m.box((0.5, 0.06, 0.12), at=(0, -0.37, Z + 0.15), mat='pl_neon_amber')
    m.cyl(0.3, 0.12, at=(0, 0, Z - 0.5), r2=0.18, mat='pl_dark', seg=14)
    m.ring(0.32, 0.03, at=(0, 0, Z - 0.56), mat='pl_neon_red', seg=16, tseg=4)
    m.box((0.2, 0.02, 0.08), at=(0, -0.38, Z - 0.1), mat='pl_red')
    m.bone = 'arm_l'
    m.tube([(-0.38, 0, Z), (-0.55, -0.15, Z - 0.2), (-0.45, -0.35, Z - 0.3)], 0.04, mat='pl_steel', seg=6)
    m.box((0.25, 0.04, 0.32), at=(-0.45, -0.42, Z - 0.3), rot=(15, 0, 0), mat='pl_red', bevel=0.01)   # the ledger
    m.bone = 'arm_r'
    m.tube([(0.38, 0, Z), (0.58, -0.15, Z - 0.15), (0.55, -0.35, Z - 0.35)], 0.04, mat='pl_steel', seg=6)
    m.tube([(0.55, -0.35, Z - 0.35), (0.6, -0.45, Z - 0.5), (0.52, -0.5, Z - 0.55)], 0.025, mat='pl_steel', seg=5)
    ob = m.to_object()
    r = Rig('pl_collector_rig')
    r.bone('body', (0, 0.2, Z), (0, -0.3, Z))
    r.bone('arm_l', (-0.35, 0, Z), (-0.5, -0.35, Z - 0.3), 'body')
    r.bone('arm_r', (0.35, 0, Z), (0.55, -0.35, Z - 0.35), 'body')
    r.build(ob)
    r.clip('idle-loop', 2.4, {'body': cyc(2.4, 8, lambda p: ((0, 0, 3 * sn(p)), (0, 0, 0.05 * sn(p))))})
    r.clip('walk-loop', 1.2, {'body': cyc(1.2, 6, lambda p: ((-10, 0, 0), (0, 0, 0.04 * sn(p))))})
    r.clip('attack', 0.8, {'arm_r': [(0, (0, 0, 0)), (0.3, (-50, 0, 0)), (0.5, (40, 0, 0)), (0.8, (0, 0, 0))],
                           'body': [(0, (0, 0, 0)), (0.4, (12, 0, 0)), (0.8, (0, 0, 0))]})
    r.clip('hurt', 0.3, {'body': [(0, (0, 0, 0)), (0.1, (0, 15, 0)), (0.3, (0, 0, 0))]})
    r.clip('die', 1.0, {'body': [(0, (0, 0, 0), (0, 0, 0)), (1.0, (40, 30, 0), (0, 0, -1.3))]})
    return ob, r


def cell_patrol():
    """A cell patrol robot: an amber-striped warden on two reverse-jointed legs, a box of a torso with a strobe on top
    and a shock baton for an arm; it walks the block and herds."""
    _kit()
    m = Mesh('pl_cell_patrol')
    for side, bone in ((-1, 'leg_l'), (1, 'leg_r')):
        m.bone = bone
        m.tube([(side * 0.22, 0, 1.0), (side * 0.25, -0.2, 0.55), (side * 0.22, 0.1, 0.12)], 0.07, mat='pl_gunmetal', seg=8)
        m.box((0.16, 0.36, 0.08), at=(side * 0.22, -0.02, 0.04), mat='pl_dark', bevel=0.02)
    m.bone = 'torso'
    m.box((0.7, 0.5, 0.65), at=(0, 0, 1.35), mat='pl_amber', bevel=0.06)
    for z in (1.2, 1.5):
        m.box((0.72, 0.52, 0.06), at=(0, 0, z), mat='hazard')
    m.box((0.4, 0.04, 0.12), at=(0, -0.26, 1.42), mat='glow_red')
    m.cyl(0.07, 0.12, at=(0, 0, 1.74), mat='pl_neon_amber', seg=10)
    m.tube([(0.36, 0, 1.4), (0.45, -0.2, 1.15), (0.4, -0.55, 1.1)], 0.05, mat='pl_gunmetal', seg=6)
    m.cyl(0.035, 0.35, at=(0.4, -0.72, 1.1), rot=(90, 0, 0), mat='glow_cyan', seg=6)
    ob = m.to_object()
    r = Rig('pl_cell_patrol_rig')
    r.bone('torso', (0, 0, 1.0), (0, 0, 1.75))
    r.bone('leg_l', (-0.22, 0, 1.0), (-0.22, 0.1, 0.1), 'torso')
    r.bone('leg_r', (0.22, 0, 1.0), (0.22, 0.1, 0.1), 'torso')
    r.build(ob)
    r.clip('idle-loop', 2.0, {'torso': cyc(2.0, 8, lambda p: ((0, 0, 4 * sn(p)), (0, 0, 0)))})
    r.clip('walk-loop', 0.9, {'leg_l': cyc(0.9, 8, lambda p: (25 * sn(p), 0, 0)),
                              'leg_r': cyc(0.9, 8, lambda p: (-25 * sn(p), 0, 0)),
                              'torso': cyc(0.9, 8, lambda p: ((0, 0, 0), (0, 0, 0.03 * abs(sn(p)))))})
    r.clip('attack', 0.7, {'torso': [(0, (0, 0, 0)), (0.25, (0, 0, 30)), (0.45, (8, 0, -20)), (0.7, (0, 0, 0))]})
    r.clip('hurt', 0.3, {'torso': [(0, (0, 0, 0)), (0.1, (-10, 8, 0)), (0.3, (0, 0, 0))]})
    r.clip('die', 1.1, {'torso': [(0, (0, 0, 0), (0, 0, 0)), (1.1, (-70, 0, 15), (0, 0.4, -0.6))],
                        'leg_l': [(0, (0, 0, 0)), (1.1, (40, 0, 0))], 'leg_r': [(0, (0, 0, 0)), (1.1, (50, 0, 0))]})
    return ob, r


ACTORS_PORT_LIBERTY = {'pl_fizz_mite': fizz_mite, 'pl_velvet_creeper': creeper, 'pl_lost_guest': lost_guest,
                       'pl_marrow_slug': marrow_slug, 'pl_kibble_brood': kibble_brood, 'pl_collector': collector,
                       'pl_cell_patrol': cell_patrol}
