"""lounge_paint.py - the brushes the lounge kit's pictures are painted with (lounge_views.py, lounge_art.py): skies in
bands of colour, soft noise, ridgelines, layers that fade into the haze behind them, glows and antialiased shapes.
Everything works on float RGB arrays (h, w, 3) in 0..1 and is saved as JPEG."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = __import__('os').path.normpath(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', '..'))
OUT = ROOT + '/games/havenot/pictures/'


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def bands(h, w, stops, axis=0):
    """A gradient through colour stops [(t, '#hex'), ...], t 0..1 down the picture (axis 0) or across it (1)."""
    n = h if axis == 0 else w
    t = np.linspace(0, 1, n)
    ts = [s[0] for s in stops]
    cols = np.array([hexc(s[1]) for s in stops])
    line = np.stack([np.interp(t, ts, cols[:, k]) for k in range(3)], axis=1)
    return np.repeat(line[:, None, :], w, axis=1) if axis == 0 else np.repeat(line[None, :, :], h, axis=0)


def noise(h, w, scale, seed, octaves=4):
    """Soft fractal noise 0..1: random grids smoothly enlarged, finer ones weaker."""
    rnd = np.random.RandomState(seed)
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gh, gw = max(2, int(h / scale * 2 ** o)), max(2, int(w / scale * 2 ** o))
        g = Image.fromarray((rnd.rand(gh, gw) * 255).astype(np.uint8))
        out += np.asarray(g.resize((w, h), Image.BICUBIC), dtype=float) / 255.0 * amp
        tot += amp
        amp *= 0.5
    return out / tot


def ridge(w, base, amp, seed, rough=0.55, steps=9):
    """A ridgeline across the picture: heights (rows) for each column, by midpoint displacement."""
    rnd = np.random.RandomState(seed)
    pts = np.array([0.0, 0.0])
    a = 1.0
    for _ in range(steps):
        mid = (pts[:-1] + pts[1:]) / 2 + rnd.uniform(-1, 1, len(pts) - 1) * a
        new = np.empty(len(pts) * 2 - 1)
        new[0::2], new[1::2] = pts, mid
        pts, a = new, a * rough
    pts = (pts - pts.min()) / max(1e-6, pts.max() - pts.min())
    return base - np.interp(np.linspace(0, 1, w), np.linspace(0, 1, len(pts)), pts) * amp


def layer(img, line, col, light=None, haze=None, fade=0.0, shade=0.25):
    """Fill below a ridgeline with a colour, its slopes facing the light (light: +1 from the left, -1 from the right)
    a little brighter, the whole faded `fade` towards the haze colour (distance)."""
    h, w, _ = img.shape
    rows = np.arange(h)[:, None]
    mask = rows >= line[None, :]
    c = np.repeat(np.repeat(np.asarray(col, float)[None, None, :], h, 0), w, 1)
    if light is not None:
        slope = np.convolve(np.gradient(line), np.ones(21) / 21, 'same')       # the lie of the slope, not every jag
        lit = np.clip(-slope * light * 0.12, -1, 1)
        c = c * (1 + shade * lit[None, :, None])
        depth = np.clip((rows - line[None, :]) / 140.0, 0, 1)
        c = c * (1 - 0.25 * depth[..., None])
    if haze is not None:
        c = c * (1 - fade) + np.asarray(haze, float) * fade
    img[mask] = c[mask]
    return img


def glow(img, cx, cy, r, col, strength=1.0):
    """A soft round light added on top (a sun, a lamp, a planet's halo)."""
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    g = np.exp(-d * d * 2.2) * strength
    img += g[..., None] * np.asarray(col, float)
    return img


def disc(img, cx, cy, r, col, soft=1.5):
    """A filled circle, its edge softened over `soft` pixels."""
    h, w, _ = img.shape
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.clip((r - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)) / soft + 0.5, 0, 1)
    img[:] = img * (1 - a[..., None]) + np.asarray(col, float) * a[..., None]
    return a


def stars(img, n, seed, top=1.0, bright=1.0):
    """Points of light scattered over the top `top` of the picture."""
    rnd = np.random.RandomState(seed)
    h, w, _ = img.shape
    for _ in range(n):
        x, y = rnd.randint(0, w), rnd.randint(0, int(h * top))
        b = rnd.uniform(0.3, 1.0) ** 2 * bright
        img[y, x] = np.minimum(1.0, img[y, x] + b)
        if b > 0.6:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    img[y + dy, x + dx] = np.minimum(1.0, img[y + dy, x + dx] + b * 0.35)
    return img


def draw(img, fn, ss=2):
    """Antialiased shapes drawn by fn(ImageDraw, scale) at ss times the size onto a mask, laid over img: fn returns
    the colour to lay. For line drawings (a blueprint, a maze)."""
    h, w, _ = img.shape
    m = Image.new('L', (w * ss, h * ss), 0)
    col = fn(ImageDraw.Draw(m), ss)
    a = np.asarray(m.resize((w, h), Image.LANCZOS), dtype=float)[..., None] / 255.0
    img[:] = img * (1 - a) + np.asarray(col, float) * a
    return img


def blur(img, r):
    return np.asarray(Image.fromarray(to8(img)).filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255.0


def to8(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def grain(img, seed, amount=0.018):
    rnd = np.random.RandomState(seed)
    return img + (rnd.rand(*img.shape[:2])[..., None] - 0.5) * amount


def save(img, name):
    """As a JPEG: painted pictures with grain, nothing see-through, a fifth the size of a PNG."""
    Image.fromarray(to8(img)).save(OUT + name + '.jpg', quality=88)
    print('wrote', name)
