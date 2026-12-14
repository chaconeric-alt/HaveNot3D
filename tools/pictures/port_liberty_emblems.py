#!/usr/bin/env python3
"""Port Liberty's emblems, cut from the play-tester's five sheets (tools/pictures/source/port_liberty/emblems_*.png).

Four sheets are neon emblems on white: each is taken off the white ("un-blended": the alpha is how far the pixel is
from white, the colour what it would be at full strength), and the emblems are found as the connected blots of what
is left, near pieces joined. The second sheet is thirty emblems on a purple grid, five across and six down: it is cut
by its grid and the purple keyed out.

    python3 tools/pictures/port_liberty_emblems.py --contact /tmp/sheet.png   every blot found, numbered, to choose
    python3 tools/pictures/port_liberty_emblems.py                           writes the chosen ones (PICKS) and tints

The chosen emblems are written to games/havenot/pictures/pl_em_<name>.png, at most 512 px, with alpha; TINTS writes a
chosen emblem again in a zone's colour (pl_em_<name>_<zone>.png). The cover art of the brief becomes the approach's
picture (pl_vista.jpg). Emblems with readable Latin letters are left out: the brief allows only invented glyphs.
"""
import argparse
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'source', 'port_liberty')
OUT = os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures')
SHEETS = ['emblems_1.png', 'emblems_2.png', 'emblems_3.png', 'emblems_4.png', 'emblems_5.png']
GRID = {'emblems_2.png': (5, 6)}          # cut by a grid: columns, rows
MOST = 512

# name -> (sheet number, blot number on the contact sheet). Section 1 (the Gate) uses these; the floors above will add.
PICKS = {
    'corp': (2, 28),            # Port Liberty's mark: a four-pointed star in a ring
    'badge_eagle': (2, 10),     # the four mercenary factions whose IDs are honoured
    'badge_mask': (3, 11),
    'badge_phoenix': (5, 10),
    'badge_eye': (5, 28),
    'logo_lounge': (3, 1),      # glyph logotypes for shop and service signs
    'logo_glitch': (4, 22),
    'logo_bar': (5, 30),
    'glyph_gate': (2, 21),      # a cyan glyph: the gate, the checkpoint
    'glyph_staff': (2, 24),
    'coin': (4, 21),            # payroll: a coin
    'coin_cross': (5, 26),
    'watch': (5, 23),           # surveillance: an eye in a frame
    'target': (5, 25),          # security: a sight
    'wait': (5, 20),            # the valet: an hourglass
    'vip': (4, 9),              # the High Roller's diamond
    'sun': (3, 13),             # a sunburst seal
    'static': (5, 14),          # broken signs: glitch and noise
    'spatter': (5, 19),
    'noise': (2, 22),
}

# name -> [zones]: the emblem again in each zone's colour
TINTS = {'corp': ['gray', 'blue', 'green', 'red', 'amber'], 'glyph_gate': ['pink'], 'target': ['red'], 'coin': ['green', 'amber']}

ZONES = {'pink': (239, 70, 156), 'blue': (52, 143, 240), 'green': (54, 200, 115), 'red': (223, 62, 67),
         'amber': (233, 164, 44), 'gray': (135, 145, 155)}


def unblend_white(rgb):
    """RGBA from a picture on white: alpha is the strongest channel's distance from white."""
    f = rgb.astype(np.float32) / 255.0
    a = np.clip((1.0 - f).max(axis=2), 0.0, 1.0)
    a = np.where(a < 0.06, 0.0, a)
    safe = np.maximum(a, 1e-4)[..., None]
    col = np.clip((f - (1.0 - a[..., None])) / safe, 0.0, 1.0)
    return np.dstack([col, a])


def key_grid_cell(rgb):
    """RGBA from a grid cell: the cell's own purple (the median of its border) keyed out by colour distance."""
    f = rgb.astype(np.float32) / 255.0
    border = np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    d = np.sqrt(((f - bg) ** 2).sum(axis=2))
    a = np.clip((d - 0.24) / 0.28, 0.0, 1.0)
    return np.dstack([f, a])


def blots(rgba, join=5, big=2500, reach=30):
    """The boxes of the emblems on a sheet: what is not white, in blots; a small piece near a big blot (a sunburst's
    ray, a glyph's dot) joins it, and a small piece on its own is left out."""
    mask = (rgba[..., 3] > 0.25).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (join, join))
    joined = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    n, _, stats, _ = cv2.connectedComponentsWithStats(joined)
    bigs, smalls = [], []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        (bigs if area >= big else smalls).append([x, y, x + w, y + h])
    for b in smalls:
        near = min(bigs, key=lambda o: gap(o, b), default=None)
        if near is not None and gap(near, b) <= reach:
            near[0], near[1], near[2], near[3] = min(near[0], b[0]), min(near[1], b[1]), max(near[2], b[2]), max(near[3], b[3])
    boxes = merge([b for b in bigs if b[2] - b[0] >= 24 and b[3] - b[1] >= 24])
    boxes.sort(key=lambda b: (round(b[1] / 120), b[0]))   # rows, then left to right
    return boxes


def gap(a, b):
    """How far apart two boxes are (0 if they touch or overlap)."""
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
    return max(dx, dy)


def merge(boxes):
    """Boxes that overlap become one."""
    changed = True
    while changed:
        changed = False
        out = []
        for b in boxes:
            for o in out:
                if b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3]:
                    o[0], o[1], o[2], o[3] = min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])
                    changed = True
                    break
            else:
                out.append(list(b))
        boxes = out
    return boxes


def sheet_emblems(name):
    """Every emblem of a sheet, as RGBA float arrays, in reading order."""
    rgb = np.array(Image.open(os.path.join(SRC, name)).convert('RGB'))
    if name in GRID:
        cols, rows = GRID[name]
        h, w = rgb.shape[:2]
        out = []
        for r in range(rows):
            for c in range(cols):
                cell = rgb[r * h // rows:(r + 1) * h // rows, c * w // cols:(c + 1) * w // cols]
                out.append(trim(key_grid_cell(cell)))
        return out
    rgba = unblend_white(rgb)
    return [trim(rgba[b[1]:b[3], b[0]:b[2]]) for b in blots(rgba)]


def trim(rgba, pad=6):
    """Cut to what shows, with a little room round it."""
    ys, xs = np.nonzero(rgba[..., 3] > 0.05)
    if len(xs) == 0:
        return rgba
    y0, y1 = max(0, ys.min() - pad), min(rgba.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(rgba.shape[1], xs.max() + pad + 1)
    return rgba[y0:y1, x0:x1]


def to_image(rgba):
    im = Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), 'RGBA')
    if max(im.size) > MOST:
        k = MOST / max(im.size)
        im = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    return im


def tint(rgba, color):
    """The emblem in one colour: its light kept (white stays white, the colour under it the zone's)."""
    lum = rgba[..., :3].max(axis=2)
    white = rgba[..., :3].min(axis=2)
    c = np.array(color, np.float32) / 255.0
    col = c[None, None, :] * lum[..., None] * (1.0 - white[..., None]) + white[..., None]
    return np.dstack([np.clip(col, 0, 1), rgba[..., 3]])


def contact(path):
    """Every emblem found, numbered by sheet and blot, on one picture to choose from."""
    tiles = []
    for si, name in enumerate(SHEETS, 1):
        for bi, e in enumerate(sheet_emblems(name)):
            im = to_image(e)
            im.thumbnail((150, 150))
            tiles.append((f'{si}.{bi}', im))
    cols = 10
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 170, rows * 180), (40, 40, 46))
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * 170 + 10, (i // cols) * 180 + 22
        sheet.paste(im, (x, y), im)
        d.text((x, y - 18), label, fill=(255, 255, 255))
    sheet.save(path)
    print(f'{len(tiles)} emblems -> {path}')


def write():
    found = {si: sheet_emblems(name) for si, name in enumerate(SHEETS, 1)}
    for name, (si, bi) in PICKS.items():
        e = found[si][bi]
        to_image(e).save(os.path.join(OUT, f'pl_em_{name}.png'))
        for zone in TINTS.get(name, []):
            to_image(tint(e, ZONES[zone])).save(os.path.join(OUT, f'pl_em_{name}_{zone}.png'))
    cover = Image.open(os.path.join(SRC, 'cover.png')).convert('RGB')
    cover.save(os.path.join(OUT, 'pl_vista.jpg'), quality=88)
    print(f'{len(PICKS)} emblems, {sum(len(v) for v in TINTS.values())} tints and the vista written to {os.path.normpath(OUT)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--contact', help='write a numbered sheet of every emblem found, to choose from')
    args = ap.parse_args()
    if args.contact:
        contact(args.contact)
    else:
        write()
