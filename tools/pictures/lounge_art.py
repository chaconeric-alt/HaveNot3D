"""lounge_art.py - the framed pictures on a lounge's walls (Eric, 14 Dec: "framed artwork"): a carved labyrinth on a
bronze disc (the fifth concept picture's, and the Linear Maze's own), the plan of a ship in two inks (the fourth's), a
chart of orbits, a field of soft colour, and two wide prints, a horizon at dusk and a sea of wave crests. Painted in
code; the furnishing picks one for each frame.

    python3 tools/pictures/lounge_art.py      -> games/havenot/pictures/ln_art_*.jpg"""
import math
import numpy as np
from lounge_paint import hexc, bands, noise, glow, disc, stars, draw, blur, grain, save

PW, PH = 660, 900                 # a portrait frame's picture (1.1 x 1.5 m)
WW, WH = 950, 600                 # a wide one's (1.9 x 1.2 m)


def maze():
    """A round labyrinth carved in a cream disc set in bronze, on deep teal."""
    img = bands(PH, PW, [(0, '#1c4447'), (1, '#122e31')])
    cx, cy = PW / 2, PH / 2
    disc(img, cx, cy, 300, hexc('#8a6a3e'), 2)
    disc(img, cx, cy, 284, hexc('#e4d8bd'), 2)
    img *= 0.95 + 0.1 * noise(PH, PW, 20, 111)[..., None]
    for off, col in ((3, '#6f5f43'), (0, '#b6a47e')):        # each wall's shadow, then the wall: carved in relief
        rnd = np.random.RandomState(112)

        def walls(d, s, ox=cx + off, oy=cy + off, col=col):
            rings = list(range(40, 280, 24))
            for k, r in enumerate(rings):                 # each ring a wall with a gap or two in it
                gaps = sorted(rnd.uniform(0, 360, 1 + (k % 2)))
                start = gaps[-1] + 14
                for g in gaps:
                    d.arc([(ox - r) * s, (oy - r) * s, (ox + r) * s, (oy + r) * s], start, g, fill=255, width=6 * s)
                    start = g + 14
                if k + 1 < len(rings):                     # and spokes across to the next, so it twists
                    for _ in range(2 + k // 3):
                        a = math.radians(rnd.uniform(0, 360))
                        d.line([(ox + math.cos(a) * r) * s, (oy + math.sin(a) * r) * s,
                                (ox + math.cos(a) * rings[k + 1]) * s, (oy + math.sin(a) * rings[k + 1]) * s], fill=255, width=6 * s)
            d.ellipse([(ox - 12) * s, (oy - 12) * s, (ox + 12) * s, (oy + 12) * s], fill=255)
            return hexc(col)
        draw(img, walls)
    save(grain(img, 11), 'ln_art_maze')


def blueprint():
    """The plan of a sailing ship for the stars, in teal and gold ink on black, with its measurements."""
    img = bands(PH, PW, [(0, '#0f1d20'), (1, '#0a1416')])

    def grid(d, s):
        for x in range(40, PW - 30, 30):
            d.line([x * s, 40 * s, x * s, (PH - 40) * s], fill=60, width=s)
        for y in range(40, PH - 30, 30):
            d.line([40 * s, y * s, (PW - 40) * s, y * s], fill=60, width=s)
        d.rectangle([30 * s, 30 * s, (PW - 30) * s, (PH - 30) * s], outline=200, width=3 * s)
        return hexc('#3fc6b5')
    draw(img, grid)

    def ship(d, s):
        hull = [(120, 640), (540, 640), (580, 600), (520, 560), (150, 560), (90, 600)]
        d.line([(x * s, y * s) for x, y in hull + hull[:1]], fill=255, width=3 * s)
        for k in range(1, 4):
            d.line([(130 + k * 8) * s, (560 + k * 20) * s, (540 - k * 10) * s, (560 + k * 20) * s], fill=200, width=2 * s)
        for mx, top in ((220, 170), (340, 120), (450, 210)):     # masts, and the sails off them
            d.line([mx * s, 560 * s, mx * s, top * s], fill=255, width=3 * s)
            d.polygon([(mx * s, (top + 20) * s), ((mx + 90) * s, 500 * s), (mx * s, 500 * s)], outline=255, width=2 * s)
            d.arc([(mx - 70) * s, (top + 40) * s, (mx + 10) * s, (top + 260) * s], 270, 90, fill=180, width=2 * s)
        for k in range(6):                                # portholes, and the engines at the stern
            d.ellipse([(170 + k * 55) * s, 590 * s, (182 + k * 55) * s, 602 * s], outline=255, width=2 * s)
        d.polygon([(90 * s, 600 * s), (40 * s, 580 * s), (40 * s, 620 * s)], outline=255, width=2 * s)
        return hexc('#3fc6b5')
    draw(img, ship)

    def marks(d, s):
        d.line([90 * s, 700 * s, 580 * s, 700 * s], fill=255, width=2 * s)
        for x in (90, 580):
            d.line([x * s, 690 * s, x * s, 710 * s], fill=255, width=2 * s)
        d.line([600 * s, 120 * s, 600 * s, 640 * s], fill=255, width=2 * s)
        for y in (120, 640):
            d.line([590 * s, y * s, 610 * s, y * s], fill=255, width=2 * s)
        d.ellipse([280 * s, 760 * s, 380 * s, 860 * s], outline=255, width=2 * s)
        d.line([330 * s, 750 * s, 330 * s, 870 * s], fill=255, width=s)
        d.line([270 * s, 810 * s, 390 * s, 810 * s], fill=255, width=s)
        return hexc('#c9a45c')
    draw(img, marks)
    img += blur(img, 2) * 0.25
    save(grain(img, 12), 'ln_art_blueprint')


def orbits():
    """A chart of a star's planets, gold on midnight blue."""
    img = bands(PH, PW, [(0, '#101a36'), (1, '#0a1026')])
    stars(img, 260, 121, 1.0, 0.45)
    cx, cy = PW / 2, PH * 0.52
    rnd = np.random.RandomState(122)

    def chart(d, s):
        for k in range(1, 8):
            rx, ry = 38 * k + 10, (38 * k + 10) * 0.62
            d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], outline=220, width=2 * s)
            a = rnd.uniform(0, 2 * math.pi)
            px, py = cx + math.cos(a) * rx, cy + math.sin(a) * ry
            pr = rnd.uniform(5, 13)
            d.ellipse([(px - pr) * s, (py - pr) * s, (px + pr) * s, (py + pr) * s], fill=255)
        d.line([60 * s, 90 * s, (PW - 60) * s, 90 * s], fill=200, width=2 * s)
        d.line([60 * s, (PH - 90) * s, (PW - 60) * s, (PH - 90) * s], fill=200, width=2 * s)
        return hexc('#d8b15e')
    draw(img, chart)
    disc(img, cx, cy, 22, hexc('#ffe09a'), 2)
    glow(img, cx, cy, 70, (0.5, 0.35, 0.1))
    save(grain(img, 13), 'ln_art_orbits')


def colourfield():
    """Two soft fields of colour, one over the other, on oxblood."""
    img = bands(PH, PW, [(0, '#5a1c1e'), (1, '#4a1618')])
    for (y0, y1, col) in ((70, 470, '#c4552b'), (510, 830, '#e2a24c')):
        f = np.zeros_like(img)
        f[y0:y1, 60:PW - 60] = 1
        f = blur(f, 14)
        img[:] = img * (1 - f) + hexc(col) * f * (0.9 + 0.2 * noise(PH, PW, 25, 131 + y0)[..., None])
    save(grain(img, 14, 0.025), 'ln_art_colourfield')


def horizon():
    """A wide print: a pale sun on the horizon of a desert at dusk, in flat bands."""
    img = bands(WH, WW, [(0, '#2b3550'), (0.45, '#c97d63'), (0.62, '#f2c592'), (0.621, '#7a4a3a'), (1, '#3a2228')])
    disc(img, WW * 0.62, WH * 0.58, 90, hexc('#fbe7c6'), 2)
    img[int(WH * 0.62):] = bands(WH - int(WH * 0.62), WW, [(0, '#7a4a3a'), (1, '#3a2228')])
    for k in range(6):
        y = int(WH * (0.66 + k * 0.055))
        img[y:y + 2] = img[y:y + 2] * 0.7 + hexc('#e9b08a') * 0.3
    save(grain(img, 15), 'ln_art_horizon')


def waves():
    """A wide print: rows of overlapping wave crests, cream on teal."""
    img = bands(WH, WW, [(0, '#1c5c62'), (1, '#123f45')])

    def crests(d, s):
        r = 60
        for row in range(-1, WH // 30 + 2):
            for col in range(-1, WW // (2 * r) + 2):
                x = col * 2 * r + (r if row % 2 else 0)
                y = row * 30
                for k in range(4):
                    rr = r - k * 14
                    d.pieslice([(x - rr) * s, (y - rr) * s, (x + rr) * s, (y + rr) * s], 180, 360, fill=255 if k % 2 == 0 else 0)
        return hexc('#e8dcc0')
    draw(img, crests)
    save(grain(img, 16), 'ln_art_waves')


if __name__ == '__main__':
    for fn in (maze, blueprint, orbits, colourfield, horizon, waves):
        fn()
