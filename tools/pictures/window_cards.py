"""window_cards.py - cuts a flat picture of a window display into cards at their depths: the mall's showcases
(robotorium_showcases.py). SVELTE's window was cut the same way by hand (robotorium_window_layers.py).

Each card is a thing in the picture that stands at its own depth behind the glass. In the case (the vitrine models,
tools/blender/kits_robotorium_vitrine.py), each card is made bigger by as much as it stands further back, so that from
where the picture was taken they line up into it, and walking past, the near things slide over the far ones.

A card is given as shapes (by hand: polygons, boxes, circles, ellipses, in the picture's pixels), and
  depth   metres behind the glass;
  see     a see-through thing (rings and glass, wire, floating crystals): only some of the pixels inside its shapes,
          so the wall shows through its gaps: {"light": L} those lighter than L (CIELAB lightness, 0..255: bright
          things on a dark wall), {"sat": S} those more saturated than S (HSV, 0..255: glowing cables on a pale
          wall), or {"diff": d} those that differ from the wall behind them by more than d (the wall
          guessed by painting the shapes out); holes in what is kept smaller than {"holes": area} are filled;
  solid   shapes of a see-through card kept whole (a dark rim of it, its base);
  minus   shapes taken out of it.
Where two cards' shapes overlap, the pixel is the nearer card's. The part of a solid card hidden behind a nearer one
is kept in it, painted in from its own pixels (cv2.inpaint), so walking past shows a guess at it, not a hole; the
back wall is painted in wherever any card covers it. Each card's colours outside its outline are what lies behind it,
so its edge blends into the scene when the picture is filtered.

Writes games/havenot/pictures/rt_win_<name>_<card>.png (the back wall opaque, every other card with its outline in its
alpha) and tools/blender/rt_vitrine_<name>.json: the picture's size and each card's box and depth.

Needs OpenCV (pip install opencv-python-headless).
"""
import json
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
LAYOUTS = os.path.join(ROOT, 'tools', 'blender')


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def shapes(hw, items):
    """A mask from shapes: ('poly', [(x, y), ...]), ('box', x0, y0, x1, y1), ('circle', x, y, r),
    ('ellipse', x, y, rx, ry), ('line', [(x, y), ...], width)."""
    m = np.zeros(hw, np.uint8)
    for s in items:
        kind = s[0]
        if kind == 'poly':
            cv2.fillPoly(m, [np.array(s[1], np.int32)], 255)
        elif kind == 'box':
            cv2.rectangle(m, (s[1], s[2]), (s[3] - 1, s[4] - 1), 255, -1)
        elif kind == 'circle':
            cv2.circle(m, (s[1], s[2]), s[3], 255, -1)
        elif kind == 'ellipse':
            cv2.ellipse(m, (s[1], s[2]), (s[3], s[4]), 0, 0, 360, 255, -1)
        elif kind == 'line':
            cv2.polylines(m, [np.array(s[1], np.int32)], False, 255, s[2])
        else:
            raise ValueError(kind)
    return m


def unbar(im, bars):
    """Paints out window bars drawn down the picture (x0, x1: its columns): each row across the bar blended from the
    pixels either side of it (inpainting from round it smears the bar's own colour down it)."""
    out = im.astype(np.float32)
    for x0, x1 in bars:
        left = out[:, x0 - 3:x0].mean(axis=1)
        right = out[:, x1:x1 + 3].mean(axis=1)
        for x in range(x0, x1):
            t = (x - x0 + 0.5) / (x1 - x0)
            out[:, x] = left * (1 - t) + right * t
    return out.astype(np.uint8)


def _lab(x):
    return cv2.cvtColor(x, cv2.COLOR_BGR2LAB).astype(np.float32)


def see_through(im, outline, see):
    """The pixels inside `outline` that are the thing and not the wall seen through it (see the card's `see`)."""
    if 'light' in see:
        keep = _lab(im)[..., 0] > see['light']
    elif 'sat' in see:
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        keep = (hsv[..., 1] > see['sat']) & (hsv[..., 2] > 90)
    else:
        bg = cv2.GaussianBlur(cv2.inpaint(im, cv2.dilate(outline, disc(6)), 12, cv2.INPAINT_TELEA), (0, 0), 4)
        keep = np.linalg.norm(_lab(im) - _lab(bg), axis=2) > see['diff']
    fg = (keep & (outline > 0)).astype(np.uint8) * 255
    fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_OPEN, disc(1)), cv2.MORPH_CLOSE, disc(2))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    for i in range(1, n):                                       # specks
        if st[i, cv2.CC_STAT_AREA] < 40:
            fg[lab == i] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.bitwise_not(fg))
    for i in range(1, n):                                       # pinholes in it
        if st[i, cv2.CC_STAT_AREA] < see.get('holes', 150):
            fg[lab == i] = 255
    return fg


def _fill(im, own, keep):
    """`im` inside `keep` but outside `own` painted in from `own`'s pixels alone."""
    hole = cv2.dilate(keep, disc(9)) & ~own                     # (a ring round it too: no colour from outside it)
    if not (keep & ~own).any():
        return im
    return cv2.inpaint(im, hole, 7, cv2.INPAINT_TELEA)


def _back(im, cover):
    """The back wall: everything on it painted out, the streaks inpainting leaves smoothed."""
    hole = cv2.dilate(cover, disc(5))
    wall = cv2.inpaint(im, hole, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(wall, (0, 0), 6)
    a = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 4)[..., None]
    return (wall * (1 - a) + soft * a).astype(np.uint8)


def paint_out(im, items):
    """Paints out of the picture what is no part of the display (a painted frame's corner), from round it."""
    return cv2.inpaint(im, shapes(im.shape[:2], items), 9, cv2.INPAINT_TELEA)


def cut(name, im, cards, back_depth=1.4, verbose=True):
    """Cuts `im` into the back wall and `cards` ({key: {"depth", "shapes", "see"?, "solid"?, "minus"?}}); writes
    the pictures and the layout. Returns the layout."""
    h, w = im.shape[:2]
    keys = sorted(cards, key=lambda k: cards[k]['depth'])             # nearest first
    masks = {}
    for k in keys:
        c = cards[k]
        m = shapes((h, w), c['shapes'])
        if c.get('see'):
            m = see_through(im, m, c['see'])
            if c.get('solid'):
                m |= shapes((h, w), c['solid'])
        if c.get('minus'):
            m &= ~shapes((h, w), c['minus'])
        masks[k] = m
    own, nearer = {}, np.zeros((h, w), np.uint8)
    for k in keys:
        own[k] = masks[k] & ~nearer
        nearer |= masks[k]
    back = _back(im, nearer)
    os.makedirs(OUT, exist_ok=True)
    cv2.imwrite(os.path.join(OUT, 'rt_win_%s_back.png' % name), back)
    layout = {'size': [w, h], 'cards': {'back': {'box': [0, 0, w, h], 'depth': back_depth}}}
    for k in keys:
        alpha = own[k] if cards[k].get('see') else masks[k]
        rgb = _fill(im, own[k], alpha) if not cards[k].get('see') else im
        rgb = np.where(alpha[..., None] > 0, rgb, back)
        ys, xs = np.nonzero(alpha)
        if not len(xs):
            raise ValueError('card %s is empty' % k)
        x0, y0 = max(0, xs.min() - 4), max(0, ys.min() - 4)
        x1, y1 = min(w, xs.max() + 5), min(h, ys.max() + 5)
        cv2.imwrite(os.path.join(OUT, 'rt_win_%s_%s.png' % (name, k)), np.dstack([rgb, alpha])[y0:y1, x0:x1])
        layout['cards'][k] = {'box': [int(x0), int(y0), int(x1), int(y1)], 'depth': cards[k]['depth']}
        if verbose:
            print('  %-10s %4d x %3d at %4d, %3d   depth %.2f' % (k, x1 - x0, y1 - y0, x0, y0, cards[k]['depth']))
    with open(os.path.join(LAYOUTS, 'rt_vitrine_%s.json' % name), 'w') as f:
        json.dump(layout, f, indent=1)
        f.write('\n')
    return layout


def preview(name, im, layout, path):
    """A check: the cards laid over one another as the case shows them from straight in front, each outlined in a
    colour by depth (near red, far blue), beside the picture."""
    h, w = im.shape[:2]
    canvas = cv2.imread(os.path.join(OUT, 'rt_win_%s_back.png' % name))
    lines = canvas.copy()
    order = sorted((k for k in layout['cards'] if k != 'back'), key=lambda k: -layout['cards'][k]['depth'])
    for k in order:
        x0, y0, x1, y1 = layout['cards'][k]['box']
        card = cv2.imread(os.path.join(OUT, 'rt_win_%s_%s.png' % (name, k)), cv2.IMREAD_UNCHANGED)
        a = card[..., 3:] > 0
        canvas[y0:y1, x0:x1] = np.where(a, card[..., :3], canvas[y0:y1, x0:x1])
        t = (layout['cards'][k]['depth'] - 0.3) / 1.1
        col = (int(255 * t), 60, int(255 * (1 - t)))
        cs, _ = cv2.findContours(a.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(lines[y0:y1, x0:x1], cs, -1, col, 2)
        cv2.putText(lines, k, (x0 + 4, y0 + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
    cv2.imwrite(path, np.hstack([canvas, lines]))
