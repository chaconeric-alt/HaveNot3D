"""kits_lounge_stands.py - what a lounge's seats face (kit `lounge`; see lounge_parts.py). Eric, 14 Dec, on the three
ways a lounge is laid out: a large room's furniture "close together in a large open space ... and some kind of stand
or partial wall for art, screens or windows", and "a central view screen or window against a wall and the tables,
chairs, clustered near it".

  ln_partition_screen  a free-standing curved wall 3 m across and 2.8 m tall, its ends curving round the seats in
                       front of it: a screen on its front (`screen`, 16:9) and a framed picture on its back (`art`), so
                       from the room it is a gallery wall and from the seats a display. On a plinth, a line of light
                       along its top and toe.
  ln_partition_window  the same wall with a window onto another world in its front (`view`), and an inlaid panel with
                       a round lamp on its back.
  ln_view_wall         a panoramic window across two cells of wall, 6.7 by 2.7 m in three panes (`pano`, a picture
                       2.5 times as wide as it is tall: ln_pano_*), a sill lit under it.
  ln_table_bistro      a small round table for two or three, chairs evenly round it ("round")."""
import math
from mz import Mesh, T, R
from lounge_parts import (sweep, arc, plate, rbox, soften, rounded_rect, arch, vesica, lathe, P)

WALL = soften([(-0.14, 0.12), (0.14, 0.12), (0.14, 2.7), (0.08, 2.8), (-0.08, 2.8), (-0.14, 2.7)], 0.04, 2)
SOLIDS = [(0.0, 1.4, -0.05, 1.6, 2.8, 0.6), (1.15, 1.4, -0.22, 0.9, 2.8, 0.55), (-1.15, 1.4, -0.22, 0.9, 2.8, 0.55)]


def _wall(m):
    """The curved wall itself: 3 m of a circle 4 m round, concave to the front (-Y), so its ends reach forward."""
    path = arc(4.0, 202, 158, 18, (0.0, -4.0))
    sweep(m, soften([(-0.22, 0.0), (0.22, 0.0), (0.22, 0.12), (-0.22, 0.12)], 0.03, 2), path, 'ln_frame')
    for u in (-0.215, 0.185):
        sweep(m, [(u, 0.012), (u + 0.03, 0.012), (u + 0.03, 0.05), (u, 0.05)], path, 'ln_glow', smooth=False)
    sweep(m, WALL, path, 'ln_shell')
    sweep(m, [(-0.03, 2.79), (0.03, 2.79), (0.03, 2.825), (-0.03, 2.825)], path, 'ln_glow', smooth=False)
    sweep(m, [(0.135, 0.5), (0.15, 0.5), (0.15, 0.56), (0.135, 0.56)], path, 'ln_accent', smooth=False)


def ln_partition_screen():
    m = Mesh('ln_partition_screen')
    _wall(m)
    rbox(m, (2.5, 0.27, 1.56), at=(0, -0.265, 1.55), mat='ln_frame', r=0.03)
    m.box((2.36, 0.02, 1.36), at=(0, -0.405, 1.55), mat='ln_screen')
    m.box((1.4, 0.006, 0.02), at=(0, -0.4, 0.74), mat='ln_glow')
    m.box((1.28, 0.06, 1.68), at=(0, 0.16, 1.6), mat='ln_trim')
    m.box((1.14, 0.02, 1.54), at=(0, 0.2, 1.6), mat='ln_frame')
    pics = {'screen': dict(at=(0.0, -0.415, 1.55), size=(2.3, 1.29), glow=1.0),
            'art': dict(at=(0.0, 0.21, 1.6), size=(1.12, 1.52), glow=0.45, turn=180)}
    return P(m, 'Screen Partition', (3.2, 2.85, 0.8), solids=SOLIDS, pictures=pics,
             light=dict(color=(0.75, 0.88, 1.0), energy=0.45, range=5.0, at=(0.0, -1.0, 1.5)))


def ln_partition_window():
    m = Mesh('ln_partition_window')
    _wall(m)
    c = (0.0, 1.5)
    plate(m, rounded_rect(2.0, 2.5, 0.2, c=c), arch(1.62, 2.12, 18, base=0.44), -0.42, -0.13, 'ln_shell', c=c)
    m.box((1.62, 0.02, 2.12), at=(0, -0.3, 1.5), mat='ln_screen')
    m.push(T(0, -0.42, 0) @ R(90, 0, 0))
    sweep(m, soften([(-0.04, 0.0), (0.04, 0.0), (0.04, 0.04), (-0.04, 0.04)], 0.012, 2), arch(1.62, 2.12, 18, base=0.44),
          'ln_trim', closed=True)
    m.pop()
    cb = (0.0, 1.45)
    plate(m, vesica(1.0, 2.2, 20, c=cb), None, 0.22, 0.12, 'ln_accent', c=cb)
    m.ring(0.16, 0.02, at=(0, 0.23, 1.85), rot=(90, 0, 0), mat='ln_trim', seg=24, tseg=6)
    m.cyl(0.14, 0.02, at=(0, 0.228, 1.85), rot=(90, 0, 0), mat='ln_glow', seg=20)
    pics = {'view': dict(at=(0.0, -0.31, 1.5), size=(1.62, 2.12), glow=0.95)}
    return P(m, 'Window Partition', (3.2, 2.85, 0.8), solids=SOLIDS, pictures=pics,
             light=dict(color=(0.95, 0.95, 1.0), energy=0.45, range=5.0, at=(0.0, -1.0, 1.5)))


def ln_view_wall():
    """The panoramic window: three panes in one surround across two cells of wall."""
    m = Mesh('ln_view_wall')
    c = (0.0, 1.85)
    inner = rounded_rect(6.7, 2.7, 0.25, c=c)
    plate(m, rounded_rect(7.4, 3.3, 0.4, c=(0.0, 1.8)), inner, -0.16, 0.0, 'ln_shell', n=128, c=c)
    m.box((6.7, 0.02, 2.7), at=(0, -0.085, 1.85), mat='ln_screen')
    for x in (-2.23, 2.23):
        rbox(m, (0.09, 0.1, 2.7), at=(x, -0.12, 1.85), mat='ln_trim', r=0.02)
    m.push(T(0, -0.16, 0) @ R(90, 0, 0))
    sweep(m, soften([(-0.05, 0.0), (0.05, 0.0), (0.05, 0.05), (-0.05, 0.05)], 0.015, 2), inner, 'ln_trim', closed=True)
    m.pop()
    rbox(m, (7.0, 0.32, 0.09), at=(0, -0.2, 0.47), mat='ln_frame', r=0.03)
    m.box((6.8, 0.01, 0.015), at=(0, -0.355, 0.42), mat='ln_glow')
    pics = {'pano': dict(at=(0.0, -0.095, 1.85), size=(6.7, 2.7), glow=0.95)}
    return P(m, 'Panoramic Window', (7.4, 3.3, 0.36), mount='wall', pictures=pics,
             light=dict(color=(0.95, 0.97, 1.0), energy=0.9, range=9.0, at=(0.0, -1.5, 1.9)))


def ln_table_bistro():
    m = Mesh('ln_table_bistro')
    lathe(m, [(0.0, 0.0), (0.3, 0.0), (0.3, 0.03), (0.12, 0.08), (0.06, 0.25), (0.06, 0.6), (0.14, 0.7), (0.0, 0.71)],
          'ln_shell', seg=24)
    m.ring(0.295, 0.01, at=(0, 0, 0.02), mat='ln_glow', seg=28, tseg=5)
    lathe(m, [(0.0, 0.71), (0.44, 0.71), (0.45, 0.73), (0.44, 0.75), (0.0, 0.75)], 'ln_top', seg=32)
    m.ring(0.45, 0.012, at=(0, 0, 0.73), mat='ln_trim', seg=32, tseg=5)
    return P(m, 'Bistro Table', (0.92, 0.78, 0.92), round=True)


PROPS = {'ln_partition_screen': ln_partition_screen, 'ln_partition_window': ln_partition_window,
         'ln_view_wall': ln_view_wall, 'ln_table_bistro': ln_table_bistro}
