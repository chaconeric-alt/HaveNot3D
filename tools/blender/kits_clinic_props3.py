"""kits_clinic_props3.py - the Age of War Clinic's neural suite (kit `clinic`): the conversion chair, the canopy of
surgical lights hung over it and the neural display that faces it. Eric's playtesters, 14 Dec: the Carbon House's
Indoctrination Centre should set its chair in the middle of the room under a canopy of boom-mounted lights, "5 or 6
pointing inward at the chair", facing "a display on the wall showing something approximating a human brain", and the
Cybernetics Theatre's chair was "a little low-technology for the otherwise awesome high-tech medical devices".

Marco's hard-surface vocabulary, as the Clinic already speaks it (Wonders Medical worn as Corporate Institutional:
ivory enamel, sage, coral, graphite, cyan screens, amber beacons). Each piece has one dominant shape and one busy
place: the chair's reclined ivory shell with its neural crown, the canopy's ring of six dishes (two tiers, so the
silhouette breaks up, one dish carrying a camera pod), the display's big screen with its processing module set off to
one side. Coral marks what a hand or a body touches (the cuffs, the headrest, the lights' sterile handles), sage bands
mark the housings, graphite carries the load. Fasteners, vents and lettering are the Clinic's picture (clinic_art.py:
the brain, the plates), not geometry. Every piece faces -Y; the canopy hangs from the ceiling (its origin there)."""
import math
from mathutils import Vector
from mz import Mesh, T, R
from cafe_parts import block, P
from clinic_parts import art, screen, beacon, plinth, hoop

CEILING = 4.0                   # the canopy aims its lights for a room this tall (the Carbon House's, the Clinic's)
AIM = 1.25                      # at a point this high over the floor under its middle: the sitter's chest
RECLINE = -22.0                 # the chair's back, leaned back from upright (degrees about X)


def _back(m):
    """The chair's frame from the back's foot, leaned back: z up the back, -y out of its face."""
    return m.push(T(0, 0.27, 0.56) @ R(RECLINE, 0, 0))


def md_neural_chair():
    """The conversion chair: a graphite foot with amber lights, an ivory pedestal on a steel ram, a reclined ivory shell
    with sage pads and a coral headrest, coral cuffs at wrist and ankle lit cyan, and over the head a neural crown on a
    gantry from behind (a ring of cyan emitters looking in); an operator's screen on a jointed arm at its left, a beacon
    at its right, the crown's cable down its back. The sitter's head rests 1.45 m up, 0.4 m behind its middle."""
    m = Mesh('md_neural_chair')
    plinth(m, 0.96, 1.5, 0.12, lights=2)
    block(m, 0.42, 0.56, 0.22, 0.06, at=(0, 0.12, 0.12), mat='md_ivory')                    # the pedestal and its ram
    m.cyl(0.08, 0.17, at=(0, 0.12, 0.42), mat='md_steel', seg=12)
    m.ring(0.09, 0.014, at=(0, 0.12, 0.36), mat='md_sage', seg=12, tseg=4)
    block(m, 0.74, 0.66, 0.1, 0.07, at=(0, -0.06, 0.5), mat='md_ivory')                     # the seat
    m.box((0.6, 0.58, 0.07), at=(0, -0.08, 0.635), mat='md_mattress', bevel=0.025)
    _back(m)
    block(m, 0.74, 0.14, 0.96, 0.06, at=(0, 0.07, 0), mat='md_ivory')
    m.box((0.58, 0.07, 0.74), at=(0, -0.03, 0.44), mat='md_mattress', bevel=0.025)
    m.box((0.34, 0.1, 0.2), at=(0, -0.05, 0.86), mat='md_coral', bevel=0.03)                # the headrest
    m.box((0.745, 0.006, 0.1), at=(0, 0.143, 0.62), mat='md_sage')
    art(m, 'plate5', 0.5, 0.0625, at=(0, 0.146, 0.3), rot=(0, 0, 180))
    hoop(m, [(0.15, -0.035), (0.2, -0.035), (0.21, 0.0), (0.2, 0.035), (0.15, 0.035)], at=(0, -0.21, 0.98), seg=20)
    m.ring(0.206, 0.012, at=(0, -0.21, 0.98), mat='md_sage', seg=20, tseg=4)               # the crown, round the brow
    for k in range(6):
        a = 2 * math.pi * k / 6
        m.cyl(0.02, 0.03, at=(0.145 * math.cos(a), -0.21 + 0.145 * math.sin(a), 0.97), rot=(0, 90, math.degrees(a)),
              mat='md_glow_c', seg=6)
    m.tube([(0, 0.14, 0.3), (0, 0.3, 0.86), (0, 0.22, 1.14), (0, -0.01, 1.14)], 0.035, mat='md_graphite', seg=6)    # its gantry
    m.ball(0.05, at=(0, 0.3, 0.86), mat='md_brass', seg=8)
    m.box((0.05, 0.05, 0.14), at=(0, -0.01, 1.07), mat='md_graphite')
    m.tube([(0.05, 0.16, 0.25), (0.06, 0.33, 0.84), (0.05, 0.25, 1.1), (0.04, 0.0, 1.11)], 0.02, mat='md_rubber', seg=5)
    m.pop()
    for s in (-1, 1):                                                                        # arms, cuffs
        block(m, 0.1, 0.12, 0.2, 0.03, at=(s * 0.42, 0.06, 0.58), mat='md_ivory')
        m.box((0.11, 0.56, 0.06), at=(s * 0.42, -0.08, 0.8), mat='md_ivory', bevel=0.02)
        m.box((0.15, 0.12, 0.1), at=(s * 0.42, -0.24, 0.84), mat='md_coral', bevel=0.02)
        m.box((0.04, 0.124, 0.012), at=(s * 0.42, -0.24, 0.893), mat='md_glow_c')
    m.push(T(0, -0.39, 0.56) @ R(-38, 0, 0))                                                 # the leg rest, ankle cuffs open
    m.box((0.5, 0.08, 0.5), at=(0, 0, -0.25), mat='md_ivory', bevel=0.02)
    for s in (-1, 1):
        m.box((0.12, 0.1, 0.08), at=(s * 0.13, -0.06, -0.4), mat='md_coral', bevel=0.02)
    m.pop()
    m.tube([(-0.47, 0.1, 0.6), (-0.6, 0.12, 1.05), (-0.62, -0.18, 1.22)], 0.025, mat='md_graphite', seg=6)    # the screen
    m.ball(0.04, at=(-0.6, 0.12, 1.05), mat='md_brass', seg=8)
    screen(m, 'ecg', 0.26, 0.16, at=(-0.64, -0.24, 1.24), rot=(0, 0, -28), rim=0.03)
    beacon(m, (0.42, 0.16, 0.83), h=0.3)
    return P(m, 'Conversion Chair', (0.96, 1.75, 1.5),                 # the crown's glow on the sitter's face
             light=dict(color=(0.45, 0.95, 0.9), energy=0.6, range=2.6, at=(0.0, 0.0, 1.7)))


def _head(m, at, aim, camera=False):
    """One light: a softly radiused ivory dish on a graphite yoke, six white lenses and a cyan ring under it and the
    coral sterile handle at its middle, turned so its face looks along `aim`."""
    q = Vector(aim).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    m.push(T(*at) @ q)
    m.lathe([(0.0, 0.07), (0.15, 0.065), (0.23, 0.035), (0.255, 0.0), (0.245, -0.03), (0.0, -0.025)], mat='md_ivory', seg=16)
    m.ring(0.22, 0.01, at=(0, 0, -0.034), mat='md_glow_c', seg=16, tseg=3)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        m.cyl(0.048, 0.012, at=(0.135 * math.cos(a), 0.135 * math.sin(a), -0.035), mat='md_glow_w', seg=10)
    m.cyl(0.022, 0.11, at=(0, 0, -0.085), mat='md_coral', seg=8)
    m.ball(0.032, at=(0, 0, -0.14), mat='md_coral', seg=8)
    m.tube([(-0.27, 0, 0.0), (-0.24, 0, 0.11), (0, 0, 0.17), (0.24, 0, 0.11), (0.27, 0, 0.0)], 0.02, mat='md_graphite', seg=5)
    if camera:                                                                               # the one that records
        m.box((0.09, 0.14, 0.08), at=(0.32, 0, 0.0), mat='md_graphite', bevel=0.015)
        m.cyl(0.03, 0.02, at=(0.32, 0, -0.045), mat='md_glow_c', seg=8)
    m.pop()


def md_light_canopy():
    """The canopy of surgical lights: a stepped ivory hub banded in sage under a graphite ceiling rose, a drum ringed in
    cyan with amber status lights, and six booms, three long and high, three short and low, each an ivory arm, a
    knuckle, a drop link and a light aimed in at the point AIM metres over the floor under the hub."""
    m = Mesh('md_light_canopy')
    block(m, 0.9, 0.9, 0.06, 0.22, at=(0, 0, -0.06), mat='md_graphite')
    block(m, 0.62, 0.62, 0.2, 0.15, at=(0, 0, -0.26), mat='md_ivory')
    block(m, 0.63, 0.63, 0.04, 0.15, at=(0, 0, -0.16), mat='md_sage')
    m.cyl(0.2, 0.22, at=(0, 0, -0.37), mat='md_graphite', seg=16)
    m.ring(0.205, 0.012, at=(0, 0, -0.46), mat='md_glow_c', seg=16, tseg=3)
    m.lathe([(0.2, 0.0), (0.15, -0.05), (0.0, -0.07)], at=(0, 0, -0.48), mat='md_ivory', seg=16)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m.box((0.05, 0.02, 0.03), at=(0.205 * math.cos(a), 0.205 * math.sin(a), -0.33), rot=(0, 0, math.degrees(a) + 90),
              mat='md_glow_a')
    m.box((0.14, 1.3, 0.05), at=(0.0, 1.05, -0.025), mat='md_graphite')                      # its service run to the wall
    target = Vector((0, 0, AIM - CEILING))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        far = k % 2 == 0
        reach, zp, drop = (1.35, -0.3, 1.0) if far else (0.95, -0.42, 1.15)
        m.push(R(0, 0, math.degrees(a)))
        m.ball(0.06, at=(0.27, 0, zp), mat='md_brass', seg=8)
        m.box((reach - 0.27, 0.08, 0.07), at=((reach + 0.27) / 2, 0, zp), mat='md_ivory', bevel=0.02)
        m.box((0.1, 0.084, 0.074), at=(reach - 0.12, 0, zp), mat='md_sage')
        m.cyl(0.055, 0.1, at=(reach, 0, zp), mat='md_graphite', seg=10)
        wrist = Vector((reach, 0, zp - drop))
        m.tube([(reach, 0, zp), tuple(wrist)], 0.03, mat='md_graphite', seg=6)
        m.ball(0.05, at=tuple(wrist), mat='md_brass', seg=8)
        aim = target - (wrist - Vector((0, 0, 0.17)))
        back = aim.normalized().to_track_quat('-Z', 'Y').to_matrix() @ Vector((0, 0, 0.17))
        _head(m, tuple(wrist - back), aim, camera=(k == 2))
        m.pop()
    return P(m, 'Surgical Light Canopy', mount='ceiling',
             light=dict(color=(1.0, 0.97, 0.92), energy=2.4, range=5.5, at=(0.0, 0.0, -1.9)))


def md_neural_display():
    """The neural display, hung on the wall to face the chair: a brain seen from the side on a big screen in a graphite
    bezel under an ivory hood edged coral, a processing module standing off to its right (vents, status lamps, a keypad,
    a trace, the beacon), an eye over it that watches the chair, the data plate under it, its cables down to a box on
    the floor; two steel rails hold it off the wall."""
    m = Mesh('md_neural_display')
    for x in (-0.95, 0.62):
        m.box((0.08, 0.06, 2.3), at=(x, -0.03, 1.55), mat='md_steel')
    block(m, 1.8, 1.2, 0.16, 0.18, at=(-0.18, -0.06, 1.75), mat='md_ivory', rot=(90, 0, 0))
    m.box((1.805, 0.006, 0.08), at=(-0.18, -0.13, 1.18), mat='md_sage')
    block(m, 1.56, 0.98, 0.05, 0.12, at=(-0.18, -0.22, 1.75), mat='md_graphite', rot=(90, 0, 0))
    art(m, 'neuro', 1.44, 0.9, at=(-0.18, -0.274, 1.75), mat='md_lit')
    m.box((1.84, 0.34, 0.08), at=(-0.18, -0.2, 2.4), mat='md_ivory', bevel=0.02)            # the hood
    m.box((1.84, 0.03, 0.06), at=(-0.18, -0.375, 2.4), mat='md_coral')
    art(m, 'plate4', 0.88, 0.11, at=(-0.18, -0.223, 1.22))
    art(m, 'studs', 0.5, 0.1, at=(-0.18, -0.223, 1.33))
    m.ball(0.12, at=(-0.18, -0.3, 2.56), mat='md_graphite', seg=12)                          # the eye
    m.cyl(0.055, 0.03, at=(-0.18, -0.41, 2.52), rot=(70, 0, 0), mat='md_glow_c', seg=10)
    block(m, 0.42, 1.6, 0.3, 0.08, at=(0.98, -0.04, 1.6), mat='md_ivory', rot=(90, 0, 0))   # the processing module
    for s in (-1, 1):                                                                        # its coral corners
        m.box((0.08, 0.08, 1.6), at=(0.98 + s * 0.18, -0.31, 1.6), mat='md_coral', bevel=0.015)
    m.box((0.425, 0.006, 0.1), at=(0.98, -0.345, 1.5), mat='md_sage')
    art(m, 'bars', 0.3, 0.18, at=(0.98, -0.346, 1.25))
    art(m, 'keypad', 0.24, 0.18, at=(0.98, -0.346, 1.72))
    screen(m, 'wave', 0.2, 0.2, at=(0.98, -0.36, 2.08), rim=0.03)
    for k, mat in enumerate(('md_glow_a', 'md_glow_a', 'md_glow_r', 'md_glow_c')):
        m.box((0.06, 0.012, 0.03), at=(0.86 + 0.08 * k, -0.346, 1.95), mat=mat)
    beacon(m, (1.05, -0.2, 2.4), h=0.25)
    for k in range(3):                                                                       # its cables, to the floor
        x = -1.02 - 0.05 * k
        m.tube([(x + 0.1, -0.1, 1.5), (x, -0.16, 1.1), (x + 0.02, -0.12, 0.25)], 0.025, mat='md_rubber', seg=5)
    block(m, 0.34, 0.24, 0.26, 0.05, at=(-1.06, -0.14, 0), mat='md_graphite')
    m.box((0.12, 0.01, 0.03), at=(-1.06, -0.265, 0.18), mat='md_glow_a')
    return P(m, 'Neural Display', mount='wall',
             light=dict(color=(0.45, 0.9, 0.88), energy=0.7, range=4.5, at=(-0.18, -0.7, 1.75)))


PROPS3 = {'md_neural_chair': md_neural_chair, 'md_light_canopy': md_light_canopy, 'md_neural_display': md_neural_display}
