"""robotorium_a_wastes_floor.py - the Wasteland's floor and faces, for robotorium_a_wastes.py (which writes them): the
desert 160 m below the plate (dunes lit from the low sun in the south-west, cracked teal flats, rocks with their
shadows, old roads out from the pyramid's point, a worn magenta landing grid round its foot, haze with distance), the
pyramid's face sloping in under the plate's edge to its point (concrete in floors, lit windows thinning toward the
point, its west edge catching the sun), and the plate's face running on past the map's ends.
"""
import math

import numpy as np

from robotorium_a_wastes import C, noise2, ramp, sstep


# ---------------------------------------------------------------- the desert floor
BASE = (0.0, -102.0)             # where the pyramid's point meets the ground, in the prop's frame (x east, z south)


def ground_at(X, Z):
    """The desert floor's colour at (X, Z) metres from the helipad's middle (X east, Z south)."""
    h, w = X.shape
    span = float(X.max() - X.min())
    big = noise2(h, w, span / 900.0 + 2, 41, 4)
    mid = noise2(h, w, span / 120.0 + 2, 42, 4)
    fine = noise2(h, w, span / 18.0 + 2, 43, 3)
    col = ramp(big, [(0.2, C('#7a4a84')), (0.5, C('#a8607a')), (0.8, C('#c87a6a'))])
    warp = (mid - 0.5) * 60
    phase = (X * 0.6 + Z * 0.8 + warp) / 23.0                                # dunes, crests toward the south-west
    crest = np.sin(phase * 2 * math.pi)
    lit = np.clip(crest, 0, 1) ** 2
    lee = np.clip(-np.cos(phase * 2 * math.pi + 0.6), 0, 1) ** 3
    dunes = sstep(0.45, 0.65, big)
    col = col * (1 - (lee * dunes * 0.45)[..., None]) + C('#ffae7a') * (lit * dunes * 0.35)[..., None]
    col = col * (1 - (lee * dunes * 0.25)[..., None]) + C('#3a2462') * (lee * dunes * 0.25)[..., None]
    playa = sstep(0.5, 0.42, big) * sstep(0.35, 0.55, mid)                 # cracked flats, teal-grey
    cracks = np.abs(fine - 0.5) < 0.025
    col = col * (1 - playa[..., None] * 0.6) + C('#5c8a98') * playa[..., None] * 0.6
    col = col * (1 - (cracks * playa * 0.5)[..., None])
    rocks = (fine > 0.86) * (mid > 0.55)                                    # rocks, their shadows to the north-east
    sh = np.roll(np.roll(rocks, -2, axis=0), 2, axis=1)
    col = col * (1 - (sh * 0.5)[..., None])
    col = col * (1 - (rocks * 0.55)[..., None]) + C('#2a1a3a') * (rocks * 0.55)[..., None]
    bx, bz = BASE
    R = np.hypot(X - bx, Z - bz)
    ang = np.degrees(np.arctan2(X - bx, Z - bz))
    for a, wid in ((10.0, 4.0), (-48.0, 3.0), (77.0, 3.0), (152.0, 4.0)):    # old roads out from the point
        d = np.abs(((ang - a + 180) % 360) - 180) * np.pi / 180 * R
        road = (d < wid) * (R > 40)
        col = col * (1 - (road * 0.3)[..., None]) + C('#e0a090') * (road * 0.3)[..., None]
    grid = ((np.abs(((X - bx) % 24) - 12) > 11.4) | (np.abs(((Z - bz) % 24) - 12) > 11.4)) * sstep(330, 120, R) * (R > 45)
    col = col * (1 - (grid * 0.25)[..., None]) + C('#ff4aa8') * (grid * 0.25)[..., None]      # a landing grid, worn
    foot = np.maximum(np.abs(X - bx), np.abs(Z - bz)) < 34                 # the point's foot: concrete, a few lights
    col = np.where(foot[..., None], C('#3a3442') * (0.8 + 0.3 * fine[..., None]), col)
    lights = foot * (fine > 0.8) * (((X - bx) % 6) < 1.2)
    col = np.where(lights[..., None], C('#ffc07a'), col)
    far = sstep(600, 2600, np.hypot(X, Z))                                  # haze with distance, pinker
    return col * (1 - far[..., None] * 0.5) + C('#c46a8a') * far[..., None] * 0.5


def ground(size, n):
    xs = (np.arange(n, dtype=np.float32) + 0.5) / n * size - size / 2
    X, Z = np.meshgrid(xs, xs)                       # rows run north to south as the picture lies (top = north)
    return ground_at(X, Z)


# ---------------------------------------------------------------- the pyramid's face, and the plate's
def flank():
    w, h = 2048, 1024
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 760 - 380            # metres across
    v = (np.arange(h, dtype=np.float32) + 0.5) / h                         # 0 the plate's edge .. 1 the point
    U, V = np.meshgrid(u, v)
    half = 380 * (1 - V)
    alpha = np.clip((half - np.abs(U)) / 1.2, 0, 1)
    s = V * 184.8                                                           # metres down the slope
    base = noise2(h, w, 40, 61, 4)
    col = ramp(base, [(0, C('#24202e')), (1, C('#3e3648'))])
    floors = (np.abs((s % 4.6) - 2.3) > 2.1).astype(np.float32)
    col = col * (1 - floors[..., None] * 0.35)
    cell_u, cell_s = np.floor(U / 2.2), np.floor(s / 4.6)
    rnd = np.sin(cell_u * 12.9898 + cell_s * 78.233) * 43758.5453
    rnd = rnd - np.floor(rnd)
    win = (np.abs((U % 2.2) - 1.1) < 0.55) & (np.abs((s % 4.6) - 1.6) < 0.7)
    lit = win & (rnd < 0.62 - 0.45 * V)
    tint = np.where(rnd[..., None] < 0.08, C('#7ae8ff'), np.where(rnd[..., None] < 0.13, C('#ff6ab0'), C('#ffbe78')))
    col = np.where(lit[..., None], tint * (0.85 + 0.3 * base[..., None]), col)
    shafts = (np.abs((U % 76) - 38) < 1.6).astype(np.float32)
    col = col * (1 - shafts[..., None] * 0.4)
    edge = sstep(4, 0, half - np.abs(U))
    col += (edge * (U < 0))[..., None] * C('#ff7ab0') * 0.7                 # the west edge catches the sun
    haze = sstep(0.55, 1.0, V)
    col = col * (1 - haze[..., None] * 0.6) + C('#a05878') * haze[..., None] * 0.6
    return np.dstack([col, alpha])


def facade():
    w, h = 2048, 64
    u = (np.arange(w, dtype=np.float32) + 0.5) / w * 430
    z = 13.0 - (np.arange(h, dtype=np.float32) + 0.5) / h * 14.0            # metres up the face
    U, Z = np.meshgrid(u, z)
    col = np.tile(C('#1c1626'), (h, w, 1))
    storey = Z % 4.0
    band = np.abs(storey - 2.4) < 0.22
    rnd = np.sin(np.floor(U / 0.45) * 12.9898 + np.floor(Z / 4) * 78.233) * 43758.5453
    rnd = rnd - np.floor(rnd)
    lit = band & (rnd < 0.7) & ((U % 0.45) < 0.28)
    col = np.where(lit[..., None], np.where(rnd[..., None] < 0.12, C('#7ae8ff'), C('#ffbe78')), col)
    col = np.where((Z < 0)[..., None], C('#0c0a12'), col)
    return col
