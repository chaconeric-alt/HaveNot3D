"""robotorium_a_wastes.py - the Wasteland seen from Concourse A's windows and its helipad (Eric's playtesters, 14 Dec:
"windows that looked out on the Wasteland -- they wanted parallax images of painted, wastelands, distant mountains and
rocks, done in psychedelic, faintly vapor-wave colors and styles"). The view is the kit's `rt_vista_wastes`
(tools/blender/kits_robotorium_outside.py): cards in rings round the plate at their real distances, so they slide
past each other as you walk along the glass, and the desert floor 160 m below. This paints what goes on them, into
games/havenot/pictures/:

    rt_waste_sky_<k>.jpg      the sunset, its striped sun and its streaks of cloud (3.2 km off; 1024 x 1024)
    rt_waste_peaks_<k>.png    the far ranges, violet with a pink rim of light (2.6 km; 2048 x 640, cut out)
    rt_waste_mesas_<k>.png    mesas and buttes in coral and orange, teal in their shadows (1.1 km; 2048 x 512)
    rt_waste_spires_<k>.png   hoodoos, standing stones and a few ruins (420 m; 2048 x 512)
    rt_waste_ground.jpg       the desert floor, 5.6 km square; rt_waste_ground_near.jpg its middle 1.2 km, sharper
    rt_waste_flank.png        the pyramid's face below the plate's edge, down to its point (cut out)
    rt_waste_facade.jpg       the plate's face running on past the map's ends
                              (these three in robotorium_a_wastes_floor.py)
    rt_demo_<kind>.png        the demo pods' headers

Each ring's six panels are painted as one panorama (its columns even in angle) and cut into flat panels, each column
moved to where its direction meets the flat card, so the panels meet without a seam. Every shape comes from fixed
seeds: a rebuild paints the same pictures.

    python3 tools/pictures/robotorium_a_wastes.py
"""
import math
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'blender'))
sys.path.insert(0, HERE)

SPAN, PANELS, FLOOR = 270.0, 6, -160.0     # as the kit's rt_vista_wastes (kits_robotorium_outside.py)
RINGS = {'sky': (3200.0, -330.0, 2300.0, 1024, 1024), 'peaks': (2600.0, -420.0, 250.0, 2048, 640),
         'mesas': (1100.0, FLOOR - 8.0, 30.0, 2048, 512), 'spires': (420.0, FLOOR - 5.0, -40.0, 2048, 512)}
SUN = (-38.0, 6.0, 4.6)          # the sun: degrees round (east +), up, its radius in degrees


def C(hexs):
    h = hexs.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


# ---------------------------------------------------------------- noise
def noise1(t, seed, octaves=5, gain=0.5):
    """Smooth value noise along t (any array), about -1..1: octaves of random values on the integers, eased between."""
    rng = np.random.RandomState(seed)
    out = np.zeros_like(t, dtype=np.float64)
    amp, f, total = 1.0, 1.0, 0.0
    for _ in range(octaves):
        tt = t * f
        lo = np.floor(tt)
        vals = rng.uniform(-1, 1, 4096)
        a = vals[lo.astype(np.int64) % 4096]
        b = vals[(lo.astype(np.int64) + 1) % 4096]
        u = tt - lo
        u = u * u * (3 - 2 * u)
        out += amp * (a + (b - a) * u)
        total += amp
        amp *= gain
        f *= 2.03
    return out / total


def noise2(h, w, cells, seed, octaves=4):
    """2D value noise 0..1 of an h x w picture, its coarsest cells `cells` across (resized random grids)."""
    rng = np.random.RandomState(seed)
    out = np.zeros((h, w), np.float32)
    amp, total, c = 1.0, 0.0, cells
    for _ in range(octaves):
        gw, gh = max(2, int(c)), max(2, int(c * h / w))
        g = rng.uniform(0, 1, (gh, gw)).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        total += amp
        amp *= 0.5
        c *= 2.1
    return np.clip(out / total, 0, 1)


def ramp(x, stops):
    """Colours along x (array) through stops [(x0, rgb), ...]."""
    xs = np.array([s[0] for s in stops], np.float32)
    out = np.zeros(x.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(x, xs, [s[1][ch] for s in stops])
    return out


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- a ring: painted round, cut into flat panels
def panorama_grid(layer, scale=1):
    """The panorama's angle (degrees, east +) and height (m) at each pixel: columns even in angle across SPAN."""
    r, lo, hi, pw, ph = RINGS[layer]
    w, h = pw * PANELS * scale, ph * scale
    th = -SPAN / 2 + SPAN * (np.arange(w, dtype=np.float32) + 0.5) / w
    hh = hi - (hi - lo) * (np.arange(h, dtype=np.float32) + 0.5) / h
    return np.meshgrid(th, hh)


def cut_panels(layer, rgba, by_elevation=False):
    """The panorama (h x w x 4, even in angle) cut into the ring's flat panels: each column of a panel taken from the
    angle its point on the flat card is seen at. `by_elevation`: each pixel also from the height it is seen at, as
    the panorama was painted (a point on a flat card is nearer the middle of it than at its ends, so a height there is
    seen higher up; the sky's bands, painted by elevation, would kink at every seam)."""
    r, lo, hi, pw, ph = RINGS[layer]
    h, w = rgba.shape[:2]
    step = SPAN / PANELS
    half = math.radians(step / 2)
    out = []
    for k in range(PANELS):
        mid = -SPAN / 2 + step / 2 + k * step
        u = 1 - (np.arange(pw, dtype=np.float32) + 0.5) / pw * 2          # (a card faces in: its left is the east end)
        ang = mid + np.degrees(np.arctan(u * math.tan(half)))
        xs = (ang + SPAN / 2) / SPAN * w - 0.5
        mx = np.tile(xs, (ph, 1)).astype(np.float32)
        my = np.tile(((np.arange(ph, dtype=np.float32) + 0.5) / ph * h - 0.5)[:, None], (1, pw)).astype(np.float32)
        if by_elevation:
            hc = hi - (hi - lo) * (np.arange(ph, dtype=np.float32) + 0.5) / ph          # the card's height of each row
            stretch = np.cos(np.radians(ang - mid)) / math.cos(half)                 # R / distance to the card there
            hp = hc[:, None] * stretch[None, :]                                       # the panorama's height seen alike
            my = ((hi - hp) / (hi - lo) * h - 0.5).astype(np.float32)
        out.append(cv2.remap(rgba, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    return out


def save(name, img, alpha=True):
    """Write a float picture (h x w x 3 or 4, 0..1) as PNG (with alpha) or JPEG."""
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    path = os.path.join(OUT, name)
    if alpha:
        cv2.imwrite(path, cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA))
    else:
        cv2.imwrite(path, cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('  ', name, a.shape[1], 'x', a.shape[0])


# ---------------------------------------------------------------- the sky
def sky():
    th, hh = panorama_grid('sky')
    r = RINGS['sky'][0]
    el = np.degrees(np.arctan2(hh, r))
    col = ramp(el, [(-6, C('#3a1c40')), (-1.5, C('#8a4466')), (0, C('#ff9a8a')), (1.6, C('#ffb27a')),
                    (4, C('#ff6f9a')), (9, C('#c33f9a')), (16, C('#6a2a92')), (26, C('#2c1460')), (37, C('#160a3a'))])
    sx, se, sr = SUN
    dx = (th - sx) * np.cos(np.radians(el))
    dist = np.sqrt(dx ** 2 + (el - se) ** 2)
    glow = np.exp(-np.maximum(dist - sr, 0) / 7.0) * 0.55 + np.exp(-np.maximum(dist - sr, 0) / 1.6) * 0.5
    col += glow[..., None] * C('#ff8f6a')[None, None, :] * (el > -1)[..., None]
    streak = noise2(th.shape[0], th.shape[1], 9, 11, 5)                     # long streaks of cloud, lit from below
    stretch = cv2.resize(cv2.resize(streak, (th.shape[1] // 24, th.shape[0])), (th.shape[1], th.shape[0]))
    band = sstep(1.5, 4.0, el) * (1 - sstep(10.0, 18.0, el))
    cloud = sstep(0.56, 0.7, stretch) * band
    near_sun = np.exp(-np.abs(th - sx) / 40.0)
    cloud_col = ramp(el, [(1, C('#ffb07a')), (6, C('#ff6aa8')), (14, C('#8a3aa0'))]) * (0.75 + 0.35 * near_sun[..., None])
    under = sstep(0.62, 0.74, stretch) * band * 0.6                         # their lit undersides
    col = col * (1 - cloud[..., None] * 0.8) + cloud_col * cloud[..., None] * 0.8
    col += under[..., None] * C('#ffd08a') * 0.25
    disc = sstep(sr + 0.08, sr - 0.08, dist)                                # the sun, striped below its middle
    t = np.clip((el - (se - sr)) / (2 * sr), 0, 1)
    sun_col = ramp(t, [(0, C('#ff2f8a')), (0.5, C('#ff8a4a')), (1, C('#ffe66a'))])
    rel = (se - el) / sr + 0.55                                             # from a little above its middle, down
    stripes = np.where(rel > 0.05, (np.sin(rel * 19 * (1 + rel)) > -0.55 + 0.75 * rel).astype(np.float32), 1.0)
    disc = disc * stripes * (el > 0.15)
    col = col * (1 - disc[..., None]) + sun_col * disc[..., None]
    rng = np.random.RandomState(5)                                          # a few stars, high up
    stars = (rng.uniform(0, 1, th.shape) > 0.9993) * sstep(18, 30, el)
    stars[:24, :] = 0                                                       # (the top rows stretch over a panel's middle)
    col += cv2.GaussianBlur(stars.astype(np.float32), (3, 3), 0.6)[..., None] * C('#c8e8ff') * 1.6
    return col


# ---------------------------------------------------------------- the far ranges
def ridge(th, seed, base, amp, scale):
    return base + amp * (0.5 + 0.5 * noise1((th + 400) / scale, seed, 6))


def peaks():
    th, hh = panorama_grid('peaks')
    sx = SUN[0]
    out = np.zeros(th.shape + (4,), np.float32)
    for (seed, base, amp, scale, top, low, rim) in ((3, 40, 260, 26, '#8a6ac0', '#5e4a8e', 0.5),
                                                    (8, -20, 210, 11, '#4a2f86', '#2a1a56', 1.0)):
        rg = ridge(th[0], seed, base, amp, scale)[None, :]
        under = rg - hh
        alpha = np.clip(under / 3.0 + 0.5, 0, 1)
        t = np.clip(under / 160.0, 0, 1)
        col = ramp(t, [(0, C(top)), (1, C(low))])
        gully = noise2(th.shape[0], th.shape[1], 70, seed + 1, 4)            # gullies down the slopes
        g2 = cv2.resize(cv2.resize(gully, (th.shape[1], th.shape[0] // 10)), (th.shape[1], th.shape[0]))
        col *= (0.82 + 0.3 * g2)[..., None]
        slope = np.gradient(rg[0])                                          # slopes turned to the sun catch it
        facing = np.clip(-slope * np.sign(th[0] - sx) * 0.9, 0, 1)[None, :]
        lit = np.exp(-under / 14.0) * (0.35 + facing) * rim * (0.5 + np.exp(-np.abs(th - sx) / 50.0))
        col += lit[..., None] * C('#ff7ab4') * 0.9
        col += (np.exp(-np.maximum(under, 0) / 2.0) * 0.4 * rim)[..., None] * C('#ffc0d8')
        haze = sstep(-60, -200, hh)                                         # their feet in the haze
        col = col * (1 - haze[..., None] * 0.75) + C('#9a5276') * haze[..., None] * 0.75
        out[..., :3] = out[..., :3] * (1 - alpha[..., None]) + col * alpha[..., None]
        out[..., 3] = np.maximum(out[..., 3], alpha)
    return out


# ---------------------------------------------------------------- mesas and buttes
def mesas():
    th, hh = panorama_grid('mesas')
    rng = np.random.RandomState(21)
    h, W = th.shape
    alpha = np.zeros(th.shape, np.float32)
    col = np.zeros(th.shape + (3,), np.float32)
    a = -SPAN / 2 - 4
    k = 0
    while a < SPAN / 2 + 4:
        butte = rng.rand() < 0.3
        w = rng.uniform(1.0, 3.2) if butte else rng.uniform(3.5, 13)            # degrees across its top
        hgt = rng.uniform(55, 150)
        c0 = max(0, int((a - w - 6 + SPAN / 2) / SPAN * W))
        c1 = min(W, int((a + w + 6 + SPAN / 2) / SPAN * W) + 1)
        if c1 > c0:
            sl = (slice(None), slice(c0, c1))
            _mesa(th[sl], hh[sl], col[sl], alpha[sl], a, w, hgt, 100 + k)
        k += 1
        a += w + rng.uniform(2, 20)
    return np.dstack([col, alpha])


def _mesa(th, hh, col, alpha, a, w, hgt, seed):
    """One mesa or butte: a caprock over cliffs that wander as they go down, strata of uneven thickness, a skirt of
    scree; lit on its west side, in teal shadow on its east."""
    top = FLOOR + hgt + 3 * noise1((th - a) / 0.25, seed, 3)               # a ragged top
    up = np.clip((hh - FLOOR) / hgt, 0, 1)
    cliff = w / 2 + 0.9 * noise1(hh / 11.0 + seed, seed + 1, 2) * (0.4 + up)  # the cliff's edge wanders with height
    skirt = cliff + (1 - up) ** 2.2 * (w * 0.45 + 2.5)                     # scree spreading at the foot
    edge = np.abs(th - a) - skirt
    inside = sstep(0.06, -0.06, edge) * sstep(0.6, -0.6, hh - top) * (hh > FLOOR - 7)
    rel = (th - a) / (skirt + 1e-3)
    warp = hh + 6 * noise1((th + 500) / 1.7, seed + 2, 3)
    bands = 0.5 + 0.5 * np.sin(warp * 0.31 + 2.6 * noise1(warp / 23.0, seed + 3, 3))
    body = ramp(bands, [(0, C('#c9503e')), (0.35, C('#f07a4a')), (0.65, C('#ff8f6a')), (1, C('#e0607e'))])
    body = body * (0.9 + 0.1 * np.sin(warp * 1.7))[..., None]
    body = body * (0.72 + 0.4 * up[..., None])
    cap = sstep(top - 9, top - 3, hh)                                       # the caprock, paler
    body = body * (1 - cap[..., None] * 0.5) + C('#ffc49a') * cap[..., None] * 0.5
    scree = sstep(0.0, 0.25, np.abs(th - a) - cliff) * (1 - up)
    body = body * (1 - scree[..., None] * 0.55) + C('#b86a74') * scree[..., None] * 0.55
    shade = sstep(-0.05, 0.75, rel)                                         # the east side, away from the sun
    shadow = ramp(up, [(0, C('#30566e')), (1, C('#7a3a82'))])
    body = body * (1 - shade[..., None] * 0.62) + shadow * shade[..., None] * 0.62
    lit = sstep(-0.55, -0.95, rel) * (1 - scree)
    body += lit[..., None] * C('#ffb08a') * 0.35
    rim = np.exp(-np.maximum(top - hh, 0) / 1.5) * (1 - shade)
    body += rim[..., None] * C('#ffe0b0') * 0.4
    col[:] = col * (1 - inside[..., None]) + body * inside[..., None]
    alpha[:] = np.maximum(alpha, inside)


# ---------------------------------------------------------------- spires, stones and ruins
def spires():
    th, hh = panorama_grid('spires')
    r = RINGS['spires'][0]
    rng = np.random.RandomState(33)
    alpha = np.zeros(th.shape, np.float32)
    col = np.zeros(th.shape + (3,), np.float32)
    mpd = math.pi * r / 180.0                                                # metres for a degree round the ring
    a = -SPAN / 2 - 2
    W = th.shape[1]
    while a < SPAN / 2 + 2:
        kind = rng.rand()
        hgt = rng.uniform(25, 105)
        w = rng.uniform(5, 16)                                              # width at the foot, metres
        lean = rng.uniform(-0.12, 0.12)
        reach = (w * 1.5 + 0.13 * 130) / mpd                                # the columns it can touch
        c0 = max(0, int((a - reach + SPAN / 2) / SPAN * W) - 2)
        c1 = min(W, int((a + reach + SPAN / 2) / SPAN * W) + 3)
        if c1 <= c0:
            a += (w + rng.uniform(8, 45)) / mpd
            continue
        sl = (slice(None), slice(c0, c1))
        _spire(th[sl], hh[sl], col[sl], alpha[sl], a, kind, hgt, w, lean, mpd)
        a += (w + rng.uniform(8, 45)) / mpd
    _ruins(th, hh, col, alpha, mpd)
    return np.dstack([col, alpha])


def _spire(th, hh, col, alpha, a, kind, hgt, w, lean, mpd):
    """One hoodoo, standing stone or stack of boulders, painted into these columns (views into the panorama)."""
    if True:
        t = np.clip((hh - FLOOR) / hgt, 0, 1.2)
        x = (th - a) * mpd - lean * (hh - FLOOR)                            # metres across it
        seed = int(abs(a) * 1000) % 9973
        rough = 1 + 0.2 * noise1(hh / 5.0 + seed, seed, 2)                 # weathered: the outline wanders
        if kind < 0.45:                                                     # a hoodoo: thin neck, a cap on top
            half = w / 2 * (1 - 0.6 * t) * rough + w * 0.4 * np.exp(-((t - 0.92) / 0.08) ** 2)
        elif kind < 0.7:                                                    # a standing stone, a slab
            half = w / 3 * (1 - 0.2 * t) * (1 + 0.08 * noise1(hh / 4.0 + seed, seed + 2, 2))
        else:                                                               # a rock mass, broader, weathered
            half = w * (0.75 - 0.45 * t ** 1.5) * rough
        inside = sstep(0.4, -0.4, np.abs(x) - half) * (hh < FLOOR + hgt * (1 - 0.04 * np.abs(x) / (half + 1e-3))) * (hh > FLOOR - 5)
        rel = x / (half + 1e-3)
        tone = (seed % 7) / 7.0
        body = ramp(t, [(0, C('#3a1f4a')), (0.6, C('#5a2c5e') * (0.8 + 0.4 * tone)), (1.2, C('#8a4070'))])
        band = 0.93 + 0.07 * np.sin(hh * 0.9 + 3 * noise1(hh / 9.0 + seed, seed + 3, 2))
        body = body * band[..., None]
        lit = sstep(-0.2, -0.9, rel) * 0.9                                  # the west edge, toward the sun
        body = body + lit[..., None] * C('#ff8a6a') * 0.8
        dark = sstep(0.3, 0.95, rel)
        body = body * (1 - dark[..., None] * 0.5) + C('#1f3a5a') * dark[..., None] * 0.5
        col[:] = col * (1 - inside[..., None]) + body * inside[..., None]
        alpha[:] = np.maximum(alpha, inside)


def _ruins(th, hh, col, alpha, mpd):
    """A few things the mall left out there: a leaning pylon, a billboard's frame with its sign half gone, the tail of
    a shuttle that came down short."""
    def put(mask, rgb):
        m = np.clip(mask, 0, 1).astype(np.float32)
        col[:] = col * (1 - m[..., None]) + C(rgb) * m[..., None]
        alpha[:] = np.maximum(alpha, m)
    for a0, hgt in ((-71.0, 70.0), (52.0, 58.0)):                          # pylons: two legs and a lattice
        x = (th - a0) * mpd - 0.08 * (hh - FLOOR)
        t = (hh - FLOOR) / hgt
        half = 6 * (1 - 0.8 * np.clip(t, 0, 1))
        legs = (np.abs(np.abs(x) - half) < 0.55) * (t > 0) * (t < 1)
        lattice = (np.abs((x + (hh % 9) - 4.5)) < 0.4) * (np.abs(x) < half) * (t > 0) * (t < 1)
        arms = (np.abs(hh - (FLOOR + hgt * 0.82)) < 0.6) * (np.abs(x) < 9)
        put(legs + lattice + arms, '#2a1638')
    a0 = 14.0                                                               # the billboard
    x = (th - a0) * mpd
    frame = ((np.abs(x) < 16) & (np.abs(hh - (FLOOR + 38)) < 9)).astype(np.float32)
    put(frame, '#2a1a3a')
    face = ((np.abs(x) < 15) & (np.abs(hh - (FLOOR + 38)) < 8) & (noise2(th.shape[0], th.shape[1], 300, 77, 2) > 0.4)).astype(np.float32)
    stripes = 0.5 + 0.5 * np.sin(x * 0.35)
    m = np.clip(face, 0, 1)
    col[:] = col * (1 - m[..., None]) + ramp(stripes, [(0, C('#ff5aa8')), (1, C('#4ae0ff'))]) * m[..., None] * 0.85
    posts = ((np.abs(np.abs(x) - 10) < 0.8) & (hh < FLOOR + 30) & (hh > FLOOR - 4)).astype(np.float32)
    put(posts, '#2a1a3a')
    a0 = -18.0                                                              # the shuttle's tail, nose down in the sand
    x = (th - a0) * mpd
    tail = ((np.abs(x - (hh - FLOOR) * 0.55) < 2.6) & (hh < FLOOR + 22) & (hh > FLOOR - 4)).astype(np.float32)
    fin = ((np.abs(x - 13) < 1.0) & (hh > FLOOR + 16) & (hh < FLOOR + 28)).astype(np.float32)
    put(tail + fin, '#d8c8b0')
    band = ((np.abs(x - (hh - FLOOR) * 0.55) < 2.7) & (np.abs(hh - (FLOOR + 12)) < 1.0)).astype(np.float32)
    put(band, '#2aa0a0')


# ---------------------------------------------------------------- the demo pods' headers
def headers():
    from PIL import Image
    import vapor_kit as V
    for name, big, small, color in (('unit', 'DEMO UNIT', 'TRY ME!  ASK STAFF', V.PINK),
                                    ('new', 'NEW MODEL', 'NOW WITH 40% MORE MODEL', V.CYAN),
                                    ('sleep', 'ON DISPLAY', 'DO NOT WAKE THE MERCHANDISE', V.YELLOW)):
        im = V.bands(1024, 160, [(0.0, (18, 22, 60)), (1.0, (10, 12, 34))])
        V.neon(im, big, V.fit(big, 'wide', 74, 900), (512, 62), color)
        V.neon(im, small, V.fit(small, 'pixel', 26, 900), (512, 128), V.CYAN if color != V.CYAN else V.PINK, blur=5)
        path = os.path.join(OUT, 'rt_demo_%s.png' % name)
        im.save(path)
        print('  ', os.path.basename(path), im.size[0], 'x', im.size[1])


def main():
    print('the sky')
    for k, p in enumerate(cut_panels('sky', sky(), by_elevation=True)):
        save('rt_waste_sky_%d.jpg' % k, p, alpha=False)
    print('the far ranges')
    for k, p in enumerate(cut_panels('peaks', peaks())):
        save('rt_waste_peaks_%d.png' % k, p)
    print('the mesas')
    for k, p in enumerate(cut_panels('mesas', mesas())):
        save('rt_waste_mesas_%d.png' % k, p)
    print('the spires')
    for k, p in enumerate(cut_panels('spires', spires())):
        save('rt_waste_spires_%d.png' % k, p)
    import robotorium_a_wastes_floor as floor                            # (it uses this file's noise and colours)
    print('the floor')
    save('rt_waste_ground.jpg', floor.ground(5600.0, 2048), alpha=False)
    save('rt_waste_ground_near.jpg', floor.ground(1200.0, 2048), alpha=False)
    print('the faces')
    save('rt_waste_flank.png', floor.flank())
    save('rt_waste_facade.jpg', floor.facade(), alpha=False)
    print('the demo pods')
    headers()


if __name__ == '__main__':
    main()
