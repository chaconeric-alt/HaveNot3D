"""lounge_views.py - the worlds outside the lounge kit's windows, and what its wall displays show (Eric, 14 Dec:
"windows or displays showing external, simulated worlds"). A lounge deep in an installation has no outside, so its
windows are screens playing somewhere else: a desert of red peaks (the fifth concept picture's), snowy mountains over
a city (the third's), a misty forest (the second's), a sea at dusk, a ringed planet from orbit, a city at night and
an aurora. The displays show the jump to light speed (the second picture's screen), a planet under survey and a tank
of jellyfish. All painted in code, no two alike in a room (the furnishing picks one per window).

    python3 tools/pictures/lounge_views.py   -> games/havenot/pictures/ln_view_*.jpg, ln_pano_*.jpg, ln_screen_*.jpg"""
import math
import numpy as np
from lounge_paint import (hexc, bands, noise, ridge, layer, glow, disc, stars, draw, blur, grain, save)

W, H = 768, 1056                  # a window's picture, as tall as the arched window is (1.96 x 2.7 m)
PW, PH = 1664, 672                # a panoramic window's (6.7 x 2.7 m)
SW, SH = 1280, 720                # a display's, 16:9


def desert(W=W, H=H, name='ln_view_desert'):
    img = bands(H, W, [(0, '#f1d9b8'), (0.3, '#f5c896'), (0.5, '#eaa86c'), (1, '#c4864f')])
    glow(img, W * 0.68, H * 0.3, 190, (0.55, 0.38, 0.2))
    disc(img, W * 0.68, H * 0.3, 30, hexc('#fff3dc'), 2)
    disc(img, W * 0.2, H * 0.12, 20, hexc('#f7ecdc') * 0.92 + 0.05, 1.5)
    haze = hexc('#efc49c')
    layer(img, ridge(W, H * 0.5, H * 0.2, 3, 0.58), hexc('#d6a07a'), 1, haze, 0.55)
    layer(img, ridge(W, H * 0.6, H * 0.3, 5, 0.6), hexc('#b77a4e'), 1, haze, 0.3, 0.4)
    layer(img, ridge(W, H * 0.8, H * 0.48, 11, 0.63), hexc('#8d5331'), 1, haze, 0.06, 0.55)
    layer(img, ridge(W, H * 0.94, H * 0.07, 2), hexc('#5a3722'), 1, haze, 0.0)
    img *= 0.93 + 0.14 * noise(H, W, 30, 4)[..., None]
    save(grain(img, 1), name)


def alpine(W=W, H=H, name='ln_view_alpine'):
    img = bands(H, W, [(0, '#b9c7d6'), (0.45, '#e6ecf1'), (1, '#e6ecf1')])
    haze = hexc('#e8edf2')
    far = ridge(W, H * 0.46, H * 0.28, 21, 0.6)
    layer(img, far, hexc('#f1f4f7'), 1, haze, 0.15, 0.7)
    rows = np.arange(H)[:, None]
    gully = np.asarray(__import__('PIL.Image', fromlist=['Image']).fromarray((noise(H // 8, W, 10, 22) * 255).astype(np.uint8))
                       .resize((W, H)), dtype=float) / 255                    # streaks running down the slopes
    rock = (gully > 0.6) & (rows > far[None, :] + 25) & (rows < H * 0.7)
    img[rock] = img[rock] * 0.5 + hexc('#56606c') * 0.5
    layer(img, ridge(W, H * 0.62, H * 0.16, 23, 0.55), hexc('#ccd5de'), 1, haze, 0.35, 0.5)
    rnd = np.random.RandomState(24)
    x = 0
    while x < W:                                  # the city at the mountains' feet, its windows lit
        w = rnd.randint(18, 52)
        top = int(H * 0.74 - rnd.randint(10, 150) * (0.6 + 0.4 * math.sin(x / W * math.pi)))
        img[top:int(H * 0.86), x:x + w] = hexc('#2a3340') * rnd.uniform(0.8, 1.2)
        for wy in range(top + 6, int(H * 0.84), 9):
            for wx in range(x + 3, x + w - 3, 7):
                if rnd.rand() < 0.38:
                    img[wy:wy + 3, wx:wx + 3] = hexc('#ffd892') * rnd.uniform(0.6, 1.0)
        x += w + rnd.randint(0, 6)
    img[int(H * 0.86):] = bands(H - int(H * 0.86), W, [(0, '#1d242c'), (1, '#12171d')])
    save(grain(img, 2), name)


def _pines(img, base, height, col, seed, n, fade_to=None, fade=0.0):
    H, W = img.shape[:2]
    rnd = np.random.RandomState(seed)
    c = hexc(col) if fade_to is None else hexc(col) * (1 - fade) + hexc(fade_to) * fade

    def shapes(d, s):
        for _ in range(n):
            x, h = rnd.uniform(-20, W + 20) * s, rnd.uniform(0.55, 1.0) * height * s
            y0 = (base + rnd.uniform(-12, 12)) * s
            tiers = 6
            for k in range(tiers):
                t = k / tiers
                wd = (1 - t) * h * 0.22
                d.polygon([(x - wd, y0 - h * t), (x + wd, y0 - h * t), (x, y0 - h * (t + 0.28))], fill=255)
            if y0 < H * s:
                d.rectangle([x - 2 * s, y0, x + 2 * s, H * s], fill=255)
        if base < H:
            d.rectangle([0, base * s, W * s, H * s], fill=255)
        return c
    draw(img, shapes)


def forest(W=W, H=H, name='ln_view_forest'):
    img = bands(H, W, [(0, '#f2f6f1'), (0.6, '#dfe8e1'), (1, '#c9d6cc')])
    fog = '#e4ebe5'
    for k, (base, ht, col, fade) in enumerate([(0.46, 260, '#9fb5a6', 0.7), (0.58, 330, '#7d9787', 0.5),
                                                (0.7, 420, '#5a7565', 0.32), (0.84, 560, '#38503f', 0.15), (1.02, 780, '#22332a', 0.0)]):
        _pines(img, H * base, ht * H / 1056, col, 30 + k, int((14 - k * 2) * W / 768), fog, fade)
        img = img * 0.82 + bands(H, W, [(0, '#f2f6f1'), (base, '#e8efe9'), (min(1, base + 0.1), '#dfe8e1'), (1, '#d0dcd3')]) * 0.18
    rays = noise(H, W, 400, 33, 2)
    yy, xx = np.mgrid[0:H, 0:W]
    beam = np.clip(np.sin((xx * 0.8 + yy * 0.5) / 38.0 + rays * 6) * 0.5 + 0.5, 0, 1) ** 6 * (1 - yy / H)
    img += beam[..., None] * 0.12
    save(grain(img, 3), name)


def ocean(W=W, H=H, name='ln_view_ocean'):
    img = bands(H, W, [(0, '#231c48'), (0.25, '#5a3471'), (0.42, '#b9567a'), (0.52, '#f39062'), (0.56, '#ffc98a'),
                       (0.561, '#4a3a66'), (0.75, '#2a2550'), (1, '#121633')])
    hy = int(H * 0.56)
    glow(img, W * 0.5, hy, 210, (0.6, 0.35, 0.2), 0.9)
    disc(img, W * 0.5, hy, 52, hexc('#ffe2b0'), 2)
    img[hy:] = img[hy:] * 0.0 + bands(H - hy, W, [(0, '#4a3a66'), (0.4, '#2a2550'), (1, '#121633')])
    shimmer = noise(H - hy, W, 6, 41, 3)
    shimmer = np.asarray(__import__('PIL.Image', fromlist=['Image']).fromarray((shimmer * 255).astype(np.uint8))
                         .resize((W // 4, H - hy)).resize((W, H - hy)), dtype=float) / 255
    xx = np.arange(W)[None, :]
    yy = np.arange(H - hy)[:, None]
    col = np.exp(-((xx - W * 0.5) / (30 + yy * 0.32)) ** 2)
    img[hy:] += (col * np.clip(shimmer * 2.2 - 1.0, 0, 1))[..., None] * hexc('#ffc890') * 0.95
    img[hy:] += (np.clip(shimmer * 3 - 2.2, 0, 1) * 0.12)[..., None] * hexc('#b08ad0')
    for seed, x0, x1, ht in ((42, 0.05, 0.3, 28), (43, 0.72, 0.98, 18)):
        line = np.full(W, float(hy))
        a, b = int(W * x0), int(W * x1)
        line[a:b] = hy - np.sin(np.linspace(0, math.pi, b - a)) * ht * (0.7 + 0.3 * noise(1, b - a, 8, seed)[0])
        mask = (np.arange(H)[:, None] >= line[None, :]) & (np.arange(H)[:, None] < hy + 2)
        img[mask] = hexc('#2a1f40')
    stars(img, 160, 44, 0.3, 0.7)
    save(grain(img, 4), name)


def orbit(W=W, H=H, name='ln_view_orbit'):
    img = bands(H, W, [(0, '#03040b'), (1, '#0a0d1e')])
    stars(img, 900, 51, 1.0, 1.0)
    cx, cy, r = (W * 0.5, H * 0.74, W * 0.56) if W < H else (W * 0.62, H * 0.95, H * 0.78)
    yy, xx = np.mgrid[0:H, 0:W]
    inside = ((xx - cx) ** 2 + (yy - cy) ** 2) < r * r
    lat = (yy - cy) / r
    wob = noise(H, W, 60, 52, 3)
    band = np.sin(lat * 46 + wob * 1.6) * 0.7 + np.sin(lat * 13 + wob * 0.8) * 0.3
    pal = np.stack([np.interp(band, [-1, 0, 1], [hexc(c)[k] for c in ('#9a5a33', '#e7c99a', '#c98a52')]) for k in range(3)], -1)
    nz, nx = (yy - cy) / r, (xx - cx) / r
    lit = np.clip(-nx * 0.55 - nz * 0.7 + 0.25, 0, 1) ** 0.8
    planet = pal * (0.08 + 0.92 * lit[..., None])
    img[inside] = planet[inside]
    t = math.radians(-16)                               # the ring's plane, tilted across the planet
    rx, ry = (xx - cx) * math.cos(t) - (yy - cy) * math.sin(t), (xx - cx) * math.sin(t) + (yy - cy) * math.cos(t)
    ring = (rx / (r * 1.75)) ** 2 + (ry / (r * 0.42)) ** 2
    ra = ((ring > 0.62) & (ring < 1.0)) * (0.5 + 0.5 * np.sin(ring * 70)) * 0.85 * np.clip((ring - 0.62) / 0.02, 0, 1)
    ra[(ring > 0.93) & (ring < 0.95)] *= 0.2            # a gap in it
    ra[inside & (ry < 0)] = 0                           # the far side of the ring goes behind the planet
    img[:] = img * (1 - ra[..., None]) + hexc('#e4cfa8')[None, None, :] * (0.25 + 0.75 * lit[..., None]) * ra[..., None]
    a = disc(img, W * 0.2, H * 0.16, 38, hexc('#b8b4ac'), 1.5)
    img[a > 0.5] *= np.clip(1.25 - ((xx - W * 0.2 + 15) ** 2 + (yy - H * 0.16 + 15) ** 2)[a > 0.5][..., None] / 3000, 0.25, 1.2)
    glow(img, cx - r * 0.5, cy - r * 0.85, 120, (0.15, 0.12, 0.08), 0.6)
    save(grain(img, 5, 0.012), name)


def city(W=W, H=H, name='ln_view_city'):
    img = bands(H, W, [(0, '#070a1c'), (0.45, '#1d1035'), (0.68, '#5a1d55'), (1, '#1a0c22')])
    stars(img, 120, 61, 0.35, 0.5)
    rnd = np.random.RandomState(62)
    for k, (dim, floor, tall, win) in enumerate([(0.35, 0.72, 0.4, 0.25), (0.6, 0.82, 0.5, 0.35), (1.0, 0.95, 0.62, 0.45)]):
        x = -10
        while x < W:
            w = rnd.randint(30, 80 + k * 30)
            top = int(H * (floor - rnd.uniform(0.15, tall)))
            img[top:, max(0, x):x + w] = hexc('#120e1e') * (1.4 - dim * 0.6)
            for wy in range(top + 8, H, 11):
                for wx in range(x + 4, x + w - 4, 9):
                    if rnd.rand() < win and 0 <= wx < W:
                        img[wy:wy + 4, wx:wx + 4] = hexc(rnd.choice(['#ffd28a', '#9fe6ff', '#ffb0e0'])) * dim
            if rnd.rand() < 0.35 and k > 0:
                sy, sh = top + rnd.randint(20, 120), rnd.randint(40, 110)
                c = hexc(rnd.choice(['#ff3fb4', '#29e6ff', '#b05cff', '#ffcf3a']))
                img[sy:sy + sh, max(0, x + 6):x + 6 + 10] = c
                glow(img, x + 11, sy + sh / 2, 40, c * 0.25)
            x += w + rnd.randint(2, 14)
        img[:] = img * 0.86 + bands(H, W, [(0, '#000000'), (0.7, '#3a1640'), (1, '#000000')]) * 0.14
    for _ in range(14):
        y, x, ln = rnd.randint(int(H * 0.2), int(H * 0.6)), rnd.randint(0, W), rnd.randint(16, 40)
        img[y:y + 2, x:x + ln] = hexc('#fff0d0')
    save(grain(img, 6), name)


def aurora(W=W, H=H, name='ln_view_aurora'):
    img = bands(H, W, [(0, '#02050f'), (0.6, '#081a33'), (1, '#0e2440')])
    stars(img, 700, 71, 0.75, 0.9)
    yy, xx = np.mgrid[0:H, 0:W]
    streak = noise(H, W, 9, 72, 2)
    streak = np.repeat(streak[:1], H, 0)
    for k, (base, amp, ph, col) in enumerate([(0.36, 70, 0.0, '#46ffae'), (0.3, 90, 2.0, '#38e0c8'), (0.24, 60, 4.0, '#a46bff')]):
        line = H * base + amp * np.sin(xx / W * 4.2 + ph) + 40 * noise(1, W, 60, 73 + k)[0][None, :]
        above = line - yy
        curtain = np.where(above > 0, np.exp(-above / (150 + 60 * k)), np.exp(-(above / 12) ** 2))
        img += (curtain * (0.35 + 0.65 * streak) * 0.75)[..., None] * hexc(col)
    layer(img, ridge(W, H * 0.8, H * 0.12, 74, 0.5), hexc('#a9bcd6'), -1, hexc('#20385a'), 0.2, 0.6)
    layer(img, ridge(W, H * 0.9, H * 0.06, 75, 0.5), hexc('#7d93b3'), -1, None, 0.0, 0.5)
    _pines(img, H * 1.0, 300, '#050a14', 76, 7)
    save(grain(img, 7, 0.012), name)


def warp():
    img = bands(SH, SW, [(0, '#01040c'), (0.5, '#04112a'), (1, '#01040c')])
    rnd = np.random.RandomState(81)
    cx, cy = SW / 2, SH / 2

    def streaks(d, s):
        for _ in range(520):
            a = rnd.uniform(0, 2 * math.pi)
            r0 = rnd.uniform(30, 420)
            r1 = r0 + rnd.uniform(60, 520) * (r0 / 420 + 0.3)
            d.line([((cx + math.cos(a) * r0) * s, (cy + math.sin(a) * r0 * 0.75) * s),
                    ((cx + math.cos(a) * r1) * s, (cy + math.sin(a) * r1 * 0.75) * s)], fill=int(rnd.uniform(90, 255)), width=int(rnd.choice([1, 2, 2, 3]) * s))
        return hexc('#bff4ff')
    draw(img, streaks)
    img += blur(img, 6) * 0.9
    glow(img, cx, cy, 120, (0.45, 0.9, 1.0), 0.9)
    disc(img, cx, cy, 10, hexc('#ffffff'), 4)
    save(np.clip(img, 0, 1), 'ln_screen_warp')


def survey():
    img = bands(SH, SW, [(0, '#03101c'), (1, '#061a2a')])
    cx, cy, r = SW * 0.42, SH * 0.52, 250
    yy, xx = np.mgrid[0:SH, 0:SW]
    nx, ny = (xx - cx) / r, (yy - cy) / r
    inside = nx ** 2 + ny ** 2 < 1
    land = noise(SH, SW, 70, 91, 4) > 0.53
    col = np.where(land[..., None], hexc('#2f8f73'), hexc('#164a7a'))
    lit = np.clip(0.35 - nx * 0.5 - ny * 0.4 + np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1)) * 0.6, 0.05, 1.1)
    img[inside] = (col * lit[..., None])[inside]

    def hud(d, s):
        for k in range(-5, 6):                      # the planet's grid, and rings and scales round it
            d.arc([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], 0, 360, fill=255, width=2 * s)
            w = r * math.cos(math.radians(k * 15))
            d.ellipse([(cx - abs(w * math.sin(math.radians(90 - abs(k) * 15)))) * s, (cy - r) * s,
                       (cx + abs(w * math.sin(math.radians(90 - abs(k) * 15)))) * s, (cy + r) * s], outline=150, width=s)
            yk = cy + r * math.sin(math.radians(k * 15))
            hw = r * math.cos(math.radians(k * 15))
            d.line([(cx - hw) * s, yk * s, (cx + hw) * s, yk * s], fill=150, width=s)
        for rr, a0, a1 in ((r + 30, 200, 340), (r + 48, 20, 150), (r + 70, 250, 290)):
            d.arc([(cx - rr) * s, (cy - rr) * s, (cx + rr) * s, (cy + rr) * s], a0, a1, fill=255, width=3 * s)
        rnd = np.random.RandomState(92)
        for k in range(14):                          # readouts down the right
            y = 90 + k * 40
            d.rectangle([860 * s, y * s, (860 + rnd.randint(60, 320)) * s, (y + 12) * s], fill=200)
            d.rectangle([1200 * s, y * s, 1230 * s, (y + 12) * s], outline=255, width=s)
        return hexc('#5ff0ff')
    draw(img, hud)
    img += blur(img, 3) * 0.35
    save(np.clip(img, 0, 1), 'ln_screen_survey')


def jellyfish():
    img = bands(SH, SW, [(0, '#05254a'), (0.5, '#031530'), (1, '#010814')])
    yy, xx = np.mgrid[0:SH, 0:SW]
    img += (np.clip(np.sin((xx + yy * 0.4) / 60.0) * 0.5 + 0.5, 0, 1) ** 8 * (1 - yy / SH) * 0.08)[..., None] * hexc('#9fd8ff')
    stars(img, 300, 101, 1.0, 0.35)
    rnd = np.random.RandomState(102)
    for k in range(6):
        x, y, s = rnd.uniform(150, SW - 150), rnd.uniform(120, SH - 260), rnd.uniform(0.6, 1.25)
        col = hexc(rnd.choice(['#ff6ad5', '#6af2ff', '#b48cff', '#ffb36a']))

        def body(d, ss, x=x, y=y, s=s):
            d.pieslice([(x - 70 * s) * ss, (y - 55 * s) * ss, (x + 70 * s) * ss, (y + 55 * s) * ss], 180, 360, fill=170)
            for t in range(7):
                tx = x + (t - 3) * 18 * s
                pts = [((tx + 10 * s * math.sin(j * 0.5 + t)) * ss, (y + j * 14 * s) * ss) for j in range(14)]
                d.line(pts, fill=120, width=int(2 * ss))
            return col
        draw(img, body)
        glow(img, x, y - 20 * s, 90 * s, col * 0.35)
    save(np.clip(img + blur(img, 5) * 0.3, 0, 1), 'ln_screen_jelly')


WORLDS = (desert, alpine, forest, ocean, orbit, city, aurora)

if __name__ == '__main__':
    for fn in WORLDS:
        fn()
        fn(PW, PH, 'ln_pano_' + fn.__name__)         # the same world through a panoramic window
    for fn in (warp, survey, jellyfish):
        fn()
