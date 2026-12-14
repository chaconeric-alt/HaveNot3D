"""kits_lounge_wall.py - the lounge kit's walls and ceilings (kit `lounge`; see lounge_parts.py): what hangs on a
lounge's walls in the scheme of its furniture, and the big lights hung over the middle of a set.

On the wall (`mount`: wall, the back at the origin, the front to -Y), each with a picture the placement gives it
(`pictures`, SPEC 2.3): the wall display, a screen 16:9 in a stepped surround over a low console (`screen`); the arched
window and the pointed oval porthole, each a window onto a world that is not there (`view`, a tall picture, lit);
two framed pictures with a light over them (`art`); and the accent panel, a pointed leaf of the shell round an inlay
and a round lamp, with nothing to show. Their faces stand 7 to 16 cm proud of the wall, so the mouldings of a
wall's tiles (an executive floor's panels) stay behind what hangs there. Standing against a wall: the sideboard, its lamp lit, books and an ornament on
it. In a corner: the planter.

Hung from the ceiling (`mount`: ceiling: the origin where it meets the ceiling, the light hanging below it; the level
hangs it at the height of the ceiling over where it is put): the halo ring, 5.5 m across (the sixth picture's), the
cluster of lit discs (the third's) and the two lit ellipses (the fourth's). Each spans more than a cell, centred over a
set, and lights it."""
import math
import random
from mz import Mesh, T, R
from lounge_parts import (sweep, revolve, plate, rbox, soften, rounded_rect, arch, vesica, ellipse, lathe, P, LAMP)
from kits_lounge import _lamp

SCREEN_Z = 1.72


def ln_wall_display():
    """The wall display (the second picture's): a screen in a shell surround stepped with three rings, a cluster of
    lit controls over it and a low console under it."""
    m = Mesh('ln_wall_display')
    c = (0.0, SCREEN_Z)
    plate(m, rounded_rect(3.5, 2.9, 0.35, c=(0.0, 1.75)), rounded_rect(2.66, 1.6, 0.06, c=c), -0.12, 0.0, 'ln_shell', c=c)
    for k, mat in enumerate(('ln_accent', 'ln_trim', 'ln_accent')):
        w, h = 2.76 + k * 0.24, 1.7 + k * 0.24
        plate(m, rounded_rect(w + 0.1, h + 0.1, 0.1 + k * 0.05, c=c), rounded_rect(w, h, 0.08 + k * 0.05, c=c), -0.16, -0.12, mat, c=c)
    m.box((2.66, 0.04, 1.6), at=(0, -0.09, SCREEN_Z), mat='ln_screen')
    for x in (-0.4, 0.0, 0.4):
        m.box((0.32, 0.03, 0.11), at=(x, -0.135, 3.0), mat='ln_frame')
        m.box((0.24, 0.005, 0.025), at=(x, -0.152, 3.0), mat='ln_glow')
    rbox(m, (2.4, 0.28, 0.36), at=(0, -0.26, 0.2), mat='ln_frame', r=0.04)
    m.box((2.36, 0.24, 0.012), at=(0, -0.26, 0.384), mat='ln_shell')
    m.box((2.2, 0.01, 0.015), at=(0, -0.405, 0.045), mat='ln_glow')
    pics = {'screen': dict(at=(0.0, -0.11, SCREEN_Z), size=(2.56, 1.44), glow=1.0)}
    return P(m, 'Wall Display', (3.5, 2.9, 0.4), mount='wall', pictures=pics,
             light=dict(color=(0.75, 0.88, 1.0), energy=0.5, range=5.0, at=(0.0, -0.9, 1.7)))


def ln_window():
    """A tall arched window onto a world that is not there (the fifth picture's): a shell surround, a bead of metal
    round the arch, a sill with a line of light under it. The world is its picture, `view`, lit."""
    m = Mesh('ln_window')
    a = arch(1.94, 2.68, 20, base=0.52)
    plate(m, rounded_rect(2.5, 3.2, 0.25, c=(0.0, 1.8)), a, -0.16, 0.0, 'ln_shell', c=(0.0, 1.8))
    m.box((2.0, 0.02, 2.76), at=(0, -0.085, 1.86), mat='ln_screen')    # (the picture's blank: the wall's mouldings stay behind it)
    m.push(T(0, -0.16, 0) @ R(90, 0, 0))
    sweep(m, soften([(-0.05, 0.0), (0.05, 0.0), (0.05, 0.05), (-0.05, 0.05)], 0.015, 2), a, 'ln_trim', closed=True)
    m.pop()
    rbox(m, (2.3, 0.3, 0.08), at=(0, -0.2, 0.48), mat='ln_frame', r=0.03)
    m.box((2.1, 0.01, 0.015), at=(0, -0.345, 0.435), mat='ln_glow')
    pics = {'view': dict(at=(0.0, -0.095, 1.86), size=(1.96, 2.7), glow=0.95)}
    return P(m, 'Arched Window', (2.5, 3.2, 0.35), mount='wall', pictures=pics,
             light=dict(color=(0.95, 0.95, 1.0), energy=0.6, range=6.0, at=(0.0, -1.0, 1.9)))


def ln_porthole():
    """A pointed oval window in an oval surround, rimmed in the inlay colour (the fourth picture's)."""
    m = Mesh('ln_porthole')
    c = (0.0, 1.85)
    plate(m, ellipse(1.7, 2.6, 48, c=c), vesica(1.2, 2.1, 20, c=c), -0.14, 0.0, 'ln_shell', c=c)
    plate(m, vesica(1.36, 2.28, 20, c=c), vesica(1.2, 2.1, 20, c=c), -0.18, -0.14, 'ln_accent', c=c)
    m.box((1.26, 0.02, 2.16), at=(0, -0.075, 1.85), mat='ln_screen')
    pics = {'view': dict(at=(0.0, -0.085, 1.85), size=(1.24, 2.14), glow=0.95)}
    return P(m, 'Oval Window', (1.7, 2.6, 0.2), mount='wall', pictures=pics)


def _frame(name, title, w, h, zc=1.75):
    """A framed picture, `art`, with a light on an arm over it."""
    m = Mesh(name)
    c = (0.0, zc)
    plate(m, rounded_rect(w + 0.16, h + 0.16, 0.03, c=c), rounded_rect(w, h, 0.01, c=c), -0.11, 0.0, 'ln_trim', c=c)
    m.box((w, 0.06, h), at=(0, -0.04, zc), mat='ln_frame')
    top = zc + h / 2 + 0.17
    m.box((0.03, 0.18, 0.03), at=(0, -0.09, top), mat='ln_trim')
    rbox(m, (0.5 * w, 0.08, 0.05), at=(0, -0.19, top), mat='ln_frame', r=0.015)
    m.box((0.46 * w, 0.004, 0.02), at=(0, -0.21, top - 0.03), mat='ln_lamp')
    pics = {'art': dict(at=(0.0, -0.07, zc), size=(w, h), glow=0.45)}
    return P(m, title, (w + 0.16, h + 0.16, 0.24), mount='wall', pictures=pics)


def ln_frame_art():
    return _frame('ln_frame_art', 'Framed Picture', 1.1, 1.5)


def ln_frame_wide():
    return _frame('ln_frame_wide', 'Framed Print', 1.9, 1.2)


def ln_wall_panel():
    """The accent panel: a pointed leaf of the shell round an inlay in the scheme's colour, a line of light between,
    a round lamp in it (the third and fourth pictures' walls)."""
    m = Mesh('ln_wall_panel')
    c = (0.0, 1.8)
    plate(m, vesica(1.5, 3.4, 24, c=c), vesica(1.12, 2.92, 24, c=c), -0.13, 0.0, 'ln_shell', c=c)
    plate(m, vesica(1.12, 2.92, 24, c=c), vesica(1.06, 2.86, 24, c=c), -0.10, 0.0, 'ln_glow', c=c)
    plate(m, vesica(1.06, 2.86, 24, c=c), None, -0.07, 0.0, 'ln_accent', c=c)
    m.ring(0.2, 0.025, at=(0, -0.09, 2.3), rot=(90, 0, 0), mat='ln_trim', seg=28, tseg=6)
    m.cyl(0.18, 0.02, at=(0, -0.085, 2.3), rot=(90, 0, 0), mat='ln_glow', seg=24)
    return P(m, 'Accent Panel', (1.5, 3.4, 0.14), mount='wall')


def ln_sideboard():
    """A low sideboard for a wall: a rounded shell body, three doors in the inlay colour, a lit lamp, books and an
    ornament on its top."""
    m = Mesh('ln_sideboard')
    m.prism(rounded_rect(2.2, 0.38, 0.15), 0.07, mat='ln_frame')
    m.box((2.0, 0.01, 0.02), at=(0, -0.2, 0.025), mat='ln_glow')
    m.prism(rounded_rect(2.4, 0.48, 0.2), 0.6, at=(0, 0, 0.07), mat='ln_shell')
    for x in (-0.78, 0.0, 0.78):
        rbox(m, (0.72, 0.02, 0.48), at=(x, -0.24, 0.37), mat='ln_accent', r=0.008, seg=1)
        m.box((0.12, 0.02, 0.015), at=(x, -0.255, 0.56), mat='ln_trim')
    m.prism(rounded_rect(2.46, 0.52, 0.22), 0.04, at=(0, 0, 0.67), mat='ln_top')
    _lamp(m, x=0.85, y=0.02, z=0.71, s=0.9)
    for k, mat in enumerate(('ln_cushion', 'ln_accent', 'ln_seat', 'ln_frame', 'ln_cushion')):
        m.box((0.045, 0.22, 0.24 + 0.03 * (k % 3)), at=(-0.85 + k * 0.05, 0.02, 0.71 + 0.12 + 0.015 * (k % 3)), mat=mat)
    m.cyl(0.06, 0.04, at=(-0.2, 0.0, 0.73), mat='ln_frame', seg=16)
    m.ball(0.09, at=(-0.2, 0.0, 0.84), mat='ln_trim', seg=16)
    return P(m, 'Sideboard', (2.46, 0.75, 0.52), light=LAMP((0.85, 0.0, 1.12), energy=0.55))


def ln_planter():
    """A sculpted planter with a spray of long leaves."""
    m = Mesh('ln_planter')
    lathe(m, [(0.0, 0.0), (0.22, 0.0), (0.30, 0.2), (0.32, 0.5), (0.29, 0.6), (0.27, 0.58), (0.0, 0.58)], 'ln_shell', seg=28)
    m.cyl(0.27, 0.02, at=(0, 0, 0.565), mat='ln_soil', seg=24)
    m.ring(0.315, 0.018, at=(0, 0, 0.42), mat='ln_accent', seg=28, tseg=6)
    rnd = random.Random(7)
    for k in range(16):
        a = math.radians(k * 22.5 + rnd.uniform(-8, 8))
        lean = math.radians(rnd.uniform(12, 42))
        ln = rnd.uniform(0.8, 1.25)
        path = []
        for i in range(6):
            t = i / 5
            r = 0.04 + math.sin(lean) * ln * t + 0.12 * t * t
            path.append((r * math.cos(a), r * math.sin(a), 0.57 + ln * t * math.cos(lean) - 0.25 * t * t))
        m.tube(path, lambda t: 0.032 * (1 - t) + 0.004, mat='ln_leaf', seg=4)
    return P(m, 'Planter', (0.64, 1.5, 0.64))


def ln_light_ring():
    """The halo (the sixth picture's): a ring of lit panels 5.5 m across round a lit disc, on spokes and rods."""
    m = Mesh('ln_light_ring')
    revolve(m, soften([(2.2, -0.42), (2.75, -0.42), (2.78, -0.36), (2.75, -0.30), (2.2, -0.30), (2.17, -0.36)], 0.02, 2),
            0, 360, 64, 'ln_shell')
    revolve(m, [(2.26, -0.436), (2.69, -0.436), (2.69, -0.42), (2.26, -0.42)], 0, 360, 64, 'ln_glow', smooth=False)
    for k in range(16):
        m.push(R(0, 0, k * 22.5))
        m.box((0.05, 0.5, 0.035), at=(0, -2.475, -0.43), mat='ln_frame')
        m.pop()
    lathe(m, [(0.0, -0.34), (1.3, -0.34), (1.33, -0.38), (1.3, -0.42), (0.0, -0.42)], 'ln_shell', seg=48)
    lathe(m, [(0.0, -0.428), (1.18, -0.428), (1.18, -0.42), (0.0, -0.42)], 'ln_glow', seg=48, smooth=False)
    for k in range(4):
        m.push(R(0, 0, k * 90 + 45))
        m.box((0.08, 0.86, 0.05), at=(0, -1.75, -0.36), mat='ln_frame')
        m.cyl(0.015, 0.3, at=(0, -2.45, -0.15), mat='ln_trim', seg=6)
        m.cyl(0.015, 0.34, at=(0, -0.9, -0.17), mat='ln_trim', seg=6)
        m.pop()
    return P(m, 'Halo Light', mount='ceiling', light=dict(color=(1.0, 0.96, 0.9), energy=1.6, range=10.0, at=(0.0, 0.0, -0.9)))


PETALS = [(0.0, 0.0, 0.62, 0.5), (1.3, 0.35, 0.5, 0.42), (-1.25, 0.45, 0.52, 0.6), (0.35, 1.3, 0.45, 0.38),
          (-0.55, -1.25, 0.48, 0.45), (1.15, -0.95, 0.42, 0.55), (-1.5, -0.6, 0.4, 0.36)]


def ln_light_petals():
    """A cluster of seven lit discs at different heights, pleated (the third picture's), 3.6 m across."""
    m = Mesh('ln_light_petals')
    for (x, y, r, d) in PETALS:
        m.push(T(x, y, 0))
        revolve(m, soften([(r - 0.05, -d - 0.02), (r, -d - 0.02), (r + 0.03, -d + 0.03), (r, -d + 0.08), (r - 0.05, -d + 0.08)],
                          0.015, 1), 0, 360, 28, 'ln_shell')
        lathe(m, [(0.0, -d - 0.005), (r - 0.04, -d - 0.005), (r - 0.04, -d + 0.01), (0.0, -d + 0.01)], 'ln_glow', seg=28, smooth=False)
        for k in range(8):
            m.push(R(0, 0, k * 45))
            m.box((0.01, r - 0.1, 0.006), at=(0, -(r - 0.1) / 2, -d - 0.008), mat='ln_shell')
            m.pop()
        m.cyl(0.01, d - 0.08, at=(0, 0, -(d - 0.08) / 2), mat='ln_trim', seg=6)
        m.pop()
    return P(m, 'Cluster Light', mount='ceiling', light=dict(color=(1.0, 0.96, 0.9), energy=1.5, range=9.0, at=(0.0, 0.0, -0.8)))


SWIRL = [(-0.5, 0.25, 4.4, 2.7, 15, 0.35), (0.9, -0.3, 3.2, 2.0, -20, 0.5)]


def ln_light_swirl():
    """Two lit ellipses, one over the other, banded in the shell (the fourth picture's), 5 m across."""
    m = Mesh('ln_light_swirl')
    for (cx, cy, w, h, rot, d) in SWIRL:
        a = math.radians(rot)
        turn = lambda p: (cx + p[0] * math.cos(a) - p[1] * math.sin(a), cy + p[0] * math.sin(a) + p[1] * math.cos(a))
        band = [turn(p) for p in ellipse(w, h, 56)]
        sweep(m, soften([(-0.12, -d - 0.08), (0.12, -d - 0.08), (0.12, -d), (-0.12, -d)], 0.02, 2), band, 'ln_shell', closed=True)
        m.prism([turn(p) for p in ellipse(w - 0.2, h - 0.2, 56)], 0.012, at=(0, 0, -d - 0.06), mat='ln_glow')
        for k in (0, 19, 37):
            px, py = band[k]
            m.cyl(0.012, d, at=(px, py, -d / 2), mat='ln_trim', seg=6)
    return P(m, 'Swirl Light', mount='ceiling', light=dict(color=(1.0, 0.96, 0.9), energy=1.6, range=10.0, at=(0.0, 0.0, -0.9)))


PROPS = {'ln_wall_display': ln_wall_display, 'ln_window': ln_window, 'ln_porthole': ln_porthole,
         'ln_frame_art': ln_frame_art, 'ln_frame_wide': ln_frame_wide, 'ln_wall_panel': ln_wall_panel,
         'ln_sideboard': ln_sideboard, 'ln_planter': ln_planter, 'ln_light_ring': ln_light_ring,
         'ln_light_petals': ln_light_petals, 'ln_light_swirl': ln_light_swirl}
