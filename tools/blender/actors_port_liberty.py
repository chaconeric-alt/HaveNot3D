"""actors_port_liberty.py - Port Liberty's Floor One creatures as rigged monsters (Section 2 of the design doc "Port
Liberty: level spec"): the Fizz Mite, a fist-sized sac of fizzing chemical on six thread legs; the Velvet Creeper, a
heap of pink velvet tendrils like a fallen curtain; the Lost Guest, a fungal mass grown out of a hotel bathrobe. Each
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


ACTORS_PORT_LIBERTY = {'pl_fizz_mite': fizz_mite, 'pl_velvet_creeper': creeper, 'pl_lost_guest': lost_guest}
