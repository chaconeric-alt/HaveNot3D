"""kits_lounge.py - the lounge kit's seats, tables, lamps and rugs (kit `lounge`, tag ln; see lounge_parts.py for the
materials, the schemes and the shapes; the wall pieces and the lights hung from the ceiling are kits_lounge_wall.py,
the sets they are laid out in kits_lounge_sets.py).

Every piece stands at the origin with its front to -Y. The seats are sculpted shells round soft upholstery, with
throw pillows in the scheme's second colour; the tables stand on flared pedestals with a ring of light under the rim;
the lamps on the end tables are lit.

    MZ_KITS=lounge python3 build_all.py"""
import math
from mz import Mesh, T, R
from lounge_parts import (sweep, arc, revolve, rbox, pillow, side, soften, rounded_rect, lathe, curve, P, LAMP)

# the sofas' cross-section (u back, v up), round the path their seat's middle follows
PLINTH = soften([(-0.40, 0.05), (0.38, 0.05), (0.38, 0.22), (-0.42, 0.22)], 0.03)
KICK = [(-0.33, 0.0), (0.33, 0.0), (0.33, 0.05), (-0.33, 0.05)]
TOE = [(-0.38, 0.012), (-0.35, 0.012), (-0.35, 0.05), (-0.38, 0.05)]
SHELL = soften([(-0.46, 0.22), (0.44, 0.22), (0.47, 0.78), (0.42, 0.92), (0.30, 0.94), (0.22, 0.86), (0.18, 0.38),
                (-0.46, 0.34)], 0.05, 3)
SEAT = soften([(-0.48, 0.33), (0.19, 0.36), (0.19, 0.50), (-0.48, 0.49)], 0.06, 3)
BACK = soften([(0.04, 0.48), (0.20, 0.44), (0.27, 0.86), (0.13, 0.88)], 0.05, 3)
ARM = soften([(-0.48, 0.22), (0.44, 0.22), (0.45, 0.66), (-0.44, 0.60)], 0.07, 3)
RP = 2.0                                         # the curved sofa's radius, to its seat's middle


def _sofa_body(m, path, path_shell, ends):
    """A sofa's plinth, toe light, shell and cushions along a path; ends: the short paths its arms are swept along."""
    sweep(m, KICK, path_shell, 'ln_frame', smooth=False)
    sweep(m, TOE, path_shell, 'ln_glow', smooth=False)
    sweep(m, PLINTH, path_shell, 'ln_frame')
    sweep(m, SHELL, path_shell, 'ln_shell')
    sweep(m, SEAT, path, 'ln_seat')
    sweep(m, BACK, path, 'ln_seat')
    for e in ends:
        sweep(m, ARM, e, 'ln_shell')


def ln_sofa_arc():
    """The curved sofa (the conversation pit): a hundred degrees of a circle 2 m round its seat, wrapping the table it
    faces, three throw pillows."""
    m = Mesh('ln_sofa_arc')
    c = (0.0, -RP)
    _sofa_body(m, arc(RP, 229, 131, 28, c), arc(RP, 232, 128, 30, c),
               [arc(RP, 233, 227, 3, c), arc(RP, 133, 127, 3, c)])
    for a in (207, 180, 153):
        x, y = c[0] + RP * math.sin(math.radians(a)), c[1] - RP * math.cos(math.radians(a))
        pillow(m, (x, y, 0.66), a + 180)
    solids = [(0.0, 0.47, 0.0, 1.7, 0.94, 0.92), (1.25, 0.47, -0.42, 0.95, 0.94, 0.95), (-1.25, 0.47, -0.42, 0.95, 0.94, 0.95)]
    return P(m, 'Curved Lounge Sofa', (3.9, 0.95, 1.5), solids=solids)


def ln_sofa():
    """The straight sofa: the same section, rounded arms at the ends, two pillows."""
    m = Mesh('ln_sofa')
    _sofa_body(m, [(-1.22, 0.0), (0.0, 0.0), (1.22, 0.0)], [(-1.25, 0.0), (0.0, 0.0), (1.25, 0.0)], [])
    for s in (-1, 1):
        rbox(m, (0.2, 0.94, 0.62), at=(s * 1.34, 0.0, 0.36), mat='ln_shell', r=0.07, seg=3)
        m.box((0.03, 0.8, 0.02), at=(s * 1.34, -0.03, 0.03), mat='ln_glow')
        pillow(m, (s * 0.82, 0.02, 0.66), 0)
    return P(m, 'Lounge Sofa', (2.9, 0.95, 0.95))


def _pedestal(m, foot=0.34, top=0.37, glow=True):
    """A swivel chair's disc foot and stem, a ring of light round the foot."""
    lathe(m, [(0.0, 0.0), (foot, 0.0), (foot, 0.03), (0.12, 0.07), (0.065, 0.12), (0.065, top - 0.07), (0.16, top - 0.01),
             (0.0, top)], mat='ln_frame', seg=28)
    if glow:
        m.ring(foot - 0.005, 0.012, at=(0, 0, 0.022), mat='ln_glow', seg=32, tseg=6)


def ln_chair_egg():
    """The pod chair: a shell high at the back, falling away to its open front, on a swivel pedestal; a round seat
    cushion, a padded back and a pillow (the first and fourth pictures)."""
    m = Mesh('ln_chair_egg')
    _pedestal(m)
    shell = soften([(0.10, 0.36), (0.46, 0.60), (0.51, 1.00), (0.45, 1.22), (0.40, 1.20), (0.45, 0.98), (0.41, 0.66),
                    (0.08, 0.42)], 0.04, 2)
    revolve(m, shell, 68, 292, 26, 'ln_shell', low=lambda a: 0.6 + 0.4 * (1 - math.cos(math.radians(a))) / 2)
    lathe(m, [(0.0, 0.38), (0.44, 0.38), (0.45, 0.41), (0.0, 0.42)], mat='ln_shell', seg=28)
    lathe(m, [(0.0, 0.41), (0.36, 0.41), (0.40, 0.45), (0.39, 0.50), (0.34, 0.52), (0.0, 0.52)], mat='ln_seat', seg=24)
    pad = soften([(0.30, 0.52), (0.38, 0.60), (0.41, 0.95), (0.37, 1.12), (0.33, 1.10), (0.35, 0.94), (0.32, 0.62)], 0.03, 2)
    revolve(m, pad, 128, 232, 10, 'ln_seat', low=lambda a: 0.85 + 0.15 * (1 - math.cos(math.radians(a))) / 2)
    pillow(m, (0.0, 0.14, 0.68), 0, tilt=-18, size=0.38)
    return P(m, 'Pod Chair', (0.98, 1.22, 0.98))


def ln_chair_lounge():
    """The sculpted armchair: two swooping side panels that are its legs and arms, a deep seat and back between them
    (the second and fourth pictures)."""
    m = Mesh('ln_chair_lounge')
    rib = soften([(-0.05, -0.035), (0.05, -0.035), (0.05, 0.035), (-0.05, 0.035)], 0.02, 2)
    for s in (-1, 1):                                  # each side a ribbon: a runner on the floor sweeping up into
        m.push(T(s * 0.42, 0, 0) @ R(90, 0, 90))       # the back, and an arm curling down to the seat's front
        sweep(m, rib, curve([(-0.44, 0.04), (0.18, 0.04), (0.40, 0.12), (0.47, 0.42), (0.52, 0.98)]), 'ln_shell')
        sweep(m, rib, curve([(0.48, 0.64), (0.05, 0.63), (-0.34, 0.6), (-0.46, 0.48), (-0.44, 0.38)]), 'ln_shell')
        m.pop()
        m.box((0.012, 0.42, 0.02), at=(s * 0.46, -0.05, 0.628), mat='ln_trim')
    rbox(m, (0.76, 0.64, 0.08), at=(0, -0.02, 0.36), mat='ln_frame', r=0.03)
    for y in (-0.3, 0.25):                             # the struts the seat sits on, runner to runner
        m.tube([(-0.42, y, 0.06), (-0.3, y, 0.3), (0.3, y, 0.3), (0.42, y, 0.06)], 0.02, mat='ln_trim', seg=6)
    rbox(m, (0.74, 0.66, 0.16), at=(0, -0.05, 0.47), mat='ln_seat', r=0.06, seg=3)
    rbox(m, (0.74, 0.16, 0.56), at=(0, 0.30, 0.80), rot=(-14, 0, 0), mat='ln_seat', r=0.06, seg=3)
    pillow(m, (0.0, 0.16, 0.74), 0, tilt=-16, size=0.36)
    return P(m, 'Lounge Armchair', (0.96, 1.0, 1.0))


def ln_chair_shell():
    """The meeting chair: a tulip bucket on a flared foot, upholstered inside (the fifth picture's)."""
    m = Mesh('ln_chair_shell')
    lathe(m, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.04), (0.16, 0.07), (0.09, 0.18), (0.14, 0.34), (0.26, 0.44), (0.0, 0.44)],
            mat='ln_frame', seg=24)
    m.ring(0.235, 0.012, at=(0, 0, 0.045), mat='ln_trim', seg=28, tseg=6)
    low = lambda a: 0.45 + 0.55 * (1 - math.cos(math.radians(a))) / 2
    bucket = soften([(0.06, 0.42), (0.30, 0.44), (0.33, 0.70), (0.30, 0.86), (0.27, 0.85), (0.29, 0.70), (0.26, 0.48),
                     (0.06, 0.47)], 0.025, 2)
    revolve(m, bucket, 52, 308, 24, 'ln_shell', low=low)
    lining = soften([(0.24, 0.48), (0.28, 0.70), (0.255, 0.84), (0.24, 0.83), (0.255, 0.70), (0.225, 0.50)], 0.015, 2)
    revolve(m, lining, 70, 290, 20, 'ln_seat', low=lambda a: 0.6 + 0.4 * (1 - math.cos(math.radians(a))) / 2)
    lathe(m, [(0.0, 0.46), (0.25, 0.46), (0.27, 0.50), (0.24, 0.54), (0.0, 0.54)], mat='ln_seat', seg=20)
    return P(m, 'Shell Chair', (0.66, 0.88, 0.66))


def ln_table_round():
    """The coffee table: a dark round top with a rim and a ring of light under it, on a flared pedestal, a puck of
    light in its middle (the first picture's)."""
    m = Mesh('ln_table_round')
    lathe(m, [(0.0, 0.0), (0.42, 0.0), (0.44, 0.03), (0.30, 0.08), (0.17, 0.18), (0.15, 0.25), (0.22, 0.34), (0.40, 0.39),
             (0.0, 0.39)], mat='ln_shell', seg=32)
    m.ring(0.54, 0.01, at=(0, 0, 0.386), mat='ln_glow', seg=40, tseg=5)
    lathe(m, [(0.0, 0.40), (0.60, 0.40), (0.62, 0.42), (0.60, 0.44), (0.0, 0.44)], mat='ln_top', seg=40)
    m.ring(0.62, 0.022, at=(0, 0, 0.42), mat='ln_shell', seg=40, tseg=8)
    m.cyl(0.13, 0.03, at=(0, 0, 0.455), mat='ln_frame', seg=20)
    m.cyl(0.10, 0.012, at=(0, 0, 0.474), mat='ln_glow', seg=20)
    return P(m, 'Coffee Table', (1.28, 0.48, 1.28))


def ln_table_meet():
    """The meeting table: a round top 1.7 m across with a banded edge, on a column caged in a flare of metal rods, a
    small console of screens in its middle (the fifth picture's). Chairs go round it evenly ("round")."""
    m = Mesh('ln_table_meet')
    lathe(m, [(0.0, 0.0), (0.55, 0.0), (0.56, 0.04), (0.40, 0.10), (0.0, 0.10)], mat='ln_shell', seg=32)
    m.cyl(0.14, 0.62, at=(0, 0, 0.41), mat='ln_frame', seg=16)
    for k in range(14):
        a = 2 * math.pi * k / 14
        ca, sa = math.cos(a), math.sin(a)
        m.tube([(0.42 * ca, 0.42 * sa, 0.09), (0.2 * ca, 0.2 * sa, 0.3), (0.18 * ca, 0.18 * sa, 0.46), (0.32 * ca, 0.32 * sa, 0.70)],
               0.016, mat='ln_trim', seg=5, smooth=True)
    lathe(m, [(0.0, 0.70), (0.84, 0.70), (0.85, 0.74), (0.84, 0.76), (0.0, 0.76)], mat='ln_top', seg=44)
    revolve(m, soften([(0.80, 0.69), (0.87, 0.69), (0.88, 0.73), (0.87, 0.775), (0.80, 0.775)], 0.015, 2), 0, 360, 44, 'ln_shell')
    m.cyl(0.24, 0.06, at=(0, 0, 0.79), mat='ln_frame', seg=20)
    for k in range(3):
        m.push(R(0, 0, k * 120))
        m.box((0.26, 0.025, 0.17), at=(0, -0.12, 0.91), rot=(-12, 0, 0), mat='ln_frame')
        m.box((0.22, 0.004, 0.13), at=(0, -0.135, 0.912), rot=(-12, 0, 0), mat='ln_glow')
        m.pop()
    return P(m, 'Meeting Table', (1.76, 0.8, 1.76), round=True)


def _lamp(m, x=0.0, y=0.0, z=0.56, s=1.0):
    """A table lamp: a swelling body in the scheme's inlay colour under a glowing drum shade."""
    m.push(T(x, y, z) @ R(0, 0, 0))
    lathe(m, [(0.0, 0.0), (0.07 * s, 0.0), (0.11 * s, 0.06 * s), (0.10 * s, 0.16 * s), (0.04 * s, 0.24 * s),
             (0.025 * s, 0.36 * s), (0.0, 0.36 * s)], mat='ln_accent', seg=18)
    m.cyl(0.17 * s, 0.2 * s, at=(0, 0, 0.42 * s), r2=0.12 * s, mat='ln_lamp', seg=20)
    m.pop()


def ln_table_end():
    """The end table with its lamp, lit (the fourth picture's): a small round top on a waisted stem."""
    m = Mesh('ln_table_end')
    lathe(m, [(0.0, 0.0), (0.22, 0.0), (0.22, 0.025), (0.07, 0.06), (0.05, 0.3), (0.09, 0.48), (0.2, 0.52), (0.0, 0.52)],
            mat='ln_shell', seg=24)
    lathe(m, [(0.0, 0.52), (0.27, 0.52), (0.28, 0.54), (0.27, 0.56), (0.0, 0.56)], mat='ln_top', seg=28)
    m.ring(0.28, 0.011, at=(0, 0, 0.54), mat='ln_trim', seg=28, tseg=5)
    _lamp(m)
    return P(m, 'End Table and Lamp', (0.58, 1.1, 0.58), light=LAMP((0.0, 0.0, 1.0)))


def ln_lamp_floor():
    """The arc lamp: a weighted foot, a bowed rod reaching over a seat, a domed shade lit from under (the third
    picture's corner)."""
    m = Mesh('ln_lamp_floor')
    lathe(m, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.03), (0.2, 0.06), (0.0, 0.07)], mat='ln_frame', seg=24)
    m.tube([(0.0, 0.0, 0.05), (0.0, 0.0, 1.2), (0.12, 0.0, 1.72), (0.45, 0.0, 1.98), (0.85, 0.0, 1.96), (1.02, 0.0, 1.86)],
           0.018, mat='ln_trim', seg=8)
    m.push(T(1.02, 0.0, 1.82))
    lathe(m, [(0.0, 0.14), (0.12, 0.12), (0.2, 0.02), (0.21, 0.0), (0.0, 0.0)], mat='ln_shell', seg=24)
    m.cyl(0.19, 0.012, at=(0, 0, -0.004), mat='ln_lamp', seg=24)
    m.pop()
    return P(m, 'Arc Lamp', (0.5, 2.0, 0.5), light=LAMP((1.02, 0.0, 1.6), energy=0.8, rng=5.0))


def ln_rug_round():
    """A round rug 5 m across, banded in the scheme's colours: it lies under a set, and has no collision."""
    m = Mesh('ln_rug_round')
    lathe(m, [(0.0, 0.0), (2.5, 0.0), (2.5, 0.012), (0.0, 0.012)], mat='ln_rug', seg=56)
    revolve(m, [(1.55, 0.0), (1.75, 0.0), (1.75, 0.017), (1.55, 0.017)], 0, 360, 56, 'ln_accent', smooth=False)
    revolve(m, [(2.24, 0.0), (2.31, 0.0), (2.31, 0.017), (2.24, 0.017)], 0, 360, 56, 'ln_cushion', smooth=False)
    return P(m, 'Round Rug')


def ln_rug_small():
    """A round rug 2.8 m across: a reading nook's."""
    m = Mesh('ln_rug_small')
    lathe(m, [(0.0, 0.0), (1.4, 0.0), (1.4, 0.012), (0.0, 0.012)], mat='ln_rug', seg=40)
    revolve(m, [(1.1, 0.0), (1.22, 0.0), (1.22, 0.017), (1.1, 0.017)], 0, 360, 40, 'ln_accent', smooth=False)
    return P(m, 'Small Round Rug')


def ln_rug():
    """A long rug 4.2 by 3 m with rounded corners and a border: the media set's."""
    m = Mesh('ln_rug')
    m.prism(rounded_rect(4.2, 3.0, 0.5), 0.012, mat='ln_rug')
    sweep(m, [(-0.08, 0.0), (0.08, 0.0), (0.08, 0.017), (-0.08, 0.017)], rounded_rect(3.7, 2.5, 0.3), 'ln_accent',
          smooth=False, closed=True)
    return P(m, 'Rug')


PROPS = {'ln_sofa_arc': ln_sofa_arc, 'ln_sofa': ln_sofa, 'ln_chair_egg': ln_chair_egg, 'ln_chair_lounge': ln_chair_lounge,
         'ln_chair_shell': ln_chair_shell, 'ln_table_round': ln_table_round, 'ln_table_meet': ln_table_meet,
         'ln_table_end': ln_table_end, 'ln_lamp_floor': ln_lamp_floor, 'ln_rug_round': ln_rug_round,
         'ln_rug_small': ln_rug_small, 'ln_rug': ln_rug}
