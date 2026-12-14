#!/usr/bin/env python3
"""Port Liberty's signs, drawn in neon with cairo (the brief: "original pictograms and illegible fictional glyphs rather
than modern English or real brands"; "readable pictograms at gameplay distance"; every colour with a symbol):

    pl_sign_<name>.png      1024 x 384   a wall sign: a pictogram and a word in Port Liberty's glyphs, in a zone colour
    pl_board_<name>.png      512 x 768   a facade billboard: one zone's neon pictogram (the cover art's frames)
    pl_screen_<name>.png     512 x 384   a kiosk's display
    pl_marquee.png          2048 x 512   the marquee over the main doors: the mark and the name in glyphs

The glyphs are an invented alphabet: each letter a few strokes on a three-by-four grid, drawn from a fixed seed, so a
word is always written the same way and a patient player could learn to read it. Drawn from fixed numbers and seeds,
so a rebuild draws the same pictures.

    python3 tools/pictures/port_liberty_signs.py
"""
import math
import os
import random

import cairocffi as cairo
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures'))

PINK = (239, 70, 156)
BLUE = (52, 143, 240)
GREEN = (54, 200, 115)
RED = (223, 62, 67)
AMBER = (233, 164, 44)
GRAY = (150, 160, 170)
CYAN = (60, 230, 240)
VIOLET = (150, 70, 250)
GOLD = (245, 200, 80)
PANEL = (16, 12, 22)


# ---------------------------------------------------------------- the glyph alphabet
def _glyph(letter):
    """A letter's strokes: 2 to 4 segments between neighbouring points of a 3 x 4 grid, one always upright."""
    rnd = random.Random(f'port-liberty-{letter}')
    pts = [(x, y) for x in range(3) for y in range(4)]
    strokes = [((rnd.randrange(3), 0), (rnd.randrange(3), 3))]          # a spine, so every glyph stands
    while len(strokes) < rnd.randint(3, 4):
        a = rnd.choice(pts)
        b = (a[0] + rnd.choice([-2, -1, 0, 1, 2]), a[1] + rnd.choice([-1, 0, 1]))
        if 0 <= b[0] < 3 and 0 <= b[1] < 4 and b != a and (a, b) not in strokes:
            strokes.append((a, b))
    return strokes


GLYPHS = {ch: _glyph(ch) for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'}


def word(ctx, text, x, y, h):
    """A word in the glyphs, its top left at x, y, `h` high; returns how wide it was."""
    w = h * 0.55
    step = w * 1.3
    cx = x
    for ch in text.upper():
        if ch == ' ':
            cx += step * 0.6
            continue
        for a, b in GLYPHS.get(ch, []):
            ctx.move_to(cx + a[0] / 2 * w, y + a[1] / 3 * h)
            ctx.line_to(cx + b[0] / 2 * w, y + b[1] / 3 * h)
        cx += step
    return cx - x - (step - w)


def word_width(text, h):
    w = h * 0.55
    step = w * 1.3
    n = sum(1 for c in text if c != ' ')
    gaps = text.count(' ')
    return n * step + gaps * step * 0.6 - (step - w)


# ---------------------------------------------------------------- neon
def neon(w, h, draw, color, width=6.0, bg=PANEL, glow=1.0, border=None):
    """A picture of what `draw(ctx)` traces, lit as neon: a wide soft glow, the tube in its colour, a white core."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if border:
        ctx.rectangle(border, border, w - 2 * border, h - 2 * border)
    draw(ctx)
    path = ctx.copy_path()
    ctx.new_path()
    tube = _stroke(w, h, path, color, width * 1.6)
    core = _stroke(w, h, path, (255, 255, 255), width * 0.55)
    small = cv2.resize(tube, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), max(2.0, width * 0.9)), (w, h), interpolation=cv2.INTER_LINEAR)
    out = np.zeros((h, w, 3), np.float32)
    out[:] = np.array(bg, np.float32) / 255.0
    out += halo[..., :3] * 1.8 * glow
    a = tube[..., 3:4]
    out = out * (1 - a) + tube[..., :3] * a
    c = core[..., 3:4] * 0.85
    out = out * (1 - c) + c
    return np.clip(out, 0, 1)


def _stroke(w, h, path, color, width):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.append_path(path)
    ctx.set_source_rgb(*(c / 255.0 for c in color))
    ctx.set_line_width(width)
    ctx.stroke()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32) / 255.0
    rgb = a[..., [2, 1, 0]]
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 0, rgb / np.maximum(alpha, 1e-4), 0)
    return np.dstack([rgb, alpha])


def save(arr, name):
    img = (np.clip(arr, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, name), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))


# ---------------------------------------------------------------- pictograms, in a box of side s at x, y
def bell(c, x, y, s):
    c.move_to(x + s * 0.12, y + s * 0.78)
    c.line_to(x + s * 0.88, y + s * 0.78)
    c.move_to(x + s * 0.2, y + s * 0.7)
    c.curve_to(x + s * 0.2, y + s * 0.25, x + s * 0.8, y + s * 0.25, x + s * 0.8, y + s * 0.7)
    c.close_path()
    c.move_to(x + s * 0.5, y + s * 0.3)
    c.line_to(x + s * 0.5, y + s * 0.2)
    c.move_to(x + s * 0.43, y + s * 0.18)
    c.line_to(x + s * 0.57, y + s * 0.18)


def gun_box(c, x, y, s):
    c.rectangle(x + s * 0.08, y + s * 0.15, s * 0.84, s * 0.7)
    c.move_to(x + s * 0.22, y + s * 0.34)
    for px, py in [(0.8, 0.34), (0.8, 0.44), (0.42, 0.44), (0.36, 0.74), (0.24, 0.74), (0.3, 0.44), (0.22, 0.44)]:
        c.line_to(x + s * px, y + s * py)
    c.close_path()
    c.move_to(x + s * 0.42, y + s * 0.44)                 # the trigger guard
    c.curve_to(x + s * 0.44, y + s * 0.58, x + s * 0.56, y + s * 0.58, x + s * 0.56, y + s * 0.44)


def coin_card(c, x, y, s):
    c.rectangle(x + s * 0.1, y + s * 0.28, s * 0.62, s * 0.42)
    c.move_to(x + s * 0.1, y + s * 0.4)
    c.line_to(x + s * 0.72, y + s * 0.4)
    c.new_sub_path()
    c.arc(x + s * 0.68, y + s * 0.62, s * 0.2, 0, 2 * math.pi)
    c.move_to(x + s * 0.68, y + s * 0.52)
    c.line_to(x + s * 0.68, y + s * 0.72)


def car(c, x, y, s):
    c.move_to(x + s * 0.08, y + s * 0.62)
    for px, py in [(0.08, 0.5), (0.25, 0.45), (0.35, 0.3), (0.65, 0.3), (0.78, 0.45), (0.92, 0.5), (0.92, 0.62)]:
        c.line_to(x + s * px, y + s * py)
    c.close_path()
    for cx in (0.28, 0.72):
        c.new_sub_path()
        c.arc(x + s * cx, y + s * 0.66, s * 0.09, 0, 2 * math.pi)


def suitcase(c, x, y, s):
    c.rectangle(x + s * 0.12, y + s * 0.32, s * 0.76, s * 0.5)
    c.move_to(x + s * 0.38, y + s * 0.32)
    c.line_to(x + s * 0.38, y + s * 0.2)
    c.line_to(x + s * 0.62, y + s * 0.2)
    c.line_to(x + s * 0.62, y + s * 0.32)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.08, math.pi, 2.2 * math.pi)
    c.line_to(x + s * 0.5, y + s * 0.64)
    c.move_to(x + s * 0.5, y + s * 0.72)
    c.line_to(x + s * 0.5, y + s * 0.73)


def eye(c, x, y, s):
    c.move_to(x + s * 0.08, y + s * 0.5)
    c.curve_to(x + s * 0.3, y + s * 0.2, x + s * 0.7, y + s * 0.2, x + s * 0.92, y + s * 0.5)
    c.curve_to(x + s * 0.7, y + s * 0.8, x + s * 0.3, y + s * 0.8, x + s * 0.08, y + s * 0.5)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.13, 0, 2 * math.pi)


def arch_up(c, x, y, s):
    c.move_to(x + s * 0.15, y + s * 0.9)
    c.line_to(x + s * 0.15, y + s * 0.45)
    c.curve_to(x + s * 0.15, y + s * 0.1, x + s * 0.85, y + s * 0.1, x + s * 0.85, y + s * 0.45)
    c.line_to(x + s * 0.85, y + s * 0.9)
    c.move_to(x + s * 0.5, y + s * 0.75)
    c.line_to(x + s * 0.5, y + s * 0.35)
    c.move_to(x + s * 0.38, y + s * 0.47)
    c.line_to(x + s * 0.5, y + s * 0.35)
    c.line_to(x + s * 0.62, y + s * 0.47)


def no_entry(c, x, y, s):
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.22, s * 0.08, 0, 2 * math.pi)
    c.move_to(x + s * 0.5, y + s * 0.32)
    c.line_to(x + s * 0.5, y + s * 0.6)
    c.line_to(x + s * 0.38, y + s * 0.85)
    c.move_to(x + s * 0.5, y + s * 0.6)
    c.line_to(x + s * 0.62, y + s * 0.85)
    c.move_to(x + s * 0.32, y + s * 0.42)
    c.line_to(x + s * 0.68, y + s * 0.42)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.44, 0, 2 * math.pi)
    c.move_to(x + s * 0.19, y + s * 0.19)
    c.line_to(x + s * 0.81, y + s * 0.81)


def diamond(c, x, y, s):
    c.move_to(x + s * 0.5, y + s * 0.85)
    for px, py in [(0.1, 0.38), (0.25, 0.18), (0.75, 0.18), (0.9, 0.38)]:
        c.line_to(x + s * px, y + s * py)
    c.close_path()
    c.move_to(x + s * 0.1, y + s * 0.38)
    c.line_to(x + s * 0.9, y + s * 0.38)
    c.move_to(x + s * 0.38, y + s * 0.18)
    c.line_to(x + s * 0.5, y + s * 0.85)
    c.line_to(x + s * 0.62, y + s * 0.18)


def cards(c, x, y, s):
    for i, ang in enumerate((-0.35, 0.0, 0.35)):
        c.save()
        c.translate(x + s * 0.5, y + s * 0.85)
        c.rotate(ang)
        c.rectangle(-s * 0.17, -s * 0.62, s * 0.34, s * 0.5)
        c.restore()
    c.new_sub_path()
    c.arc(x + s * 0.46, y + s * 0.46, s * 0.05, 0, 2 * math.pi)
    c.new_sub_path()
    c.arc(x + s * 0.54, y + s * 0.46, s * 0.05, 0, 2 * math.pi)
    c.move_to(x + s * 0.5, y + s * 0.38)
    c.line_to(x + s * 0.5, y + s * 0.56)


def cocktail(c, x, y, s):
    c.move_to(x + s * 0.18, y + s * 0.2)
    c.line_to(x + s * 0.82, y + s * 0.2)
    c.line_to(x + s * 0.5, y + s * 0.55)
    c.close_path()
    c.move_to(x + s * 0.5, y + s * 0.55)
    c.line_to(x + s * 0.5, y + s * 0.82)
    c.move_to(x + s * 0.34, y + s * 0.84)
    c.line_to(x + s * 0.66, y + s * 0.84)
    c.new_sub_path()
    c.arc(x + s * 0.62, y + s * 0.3, s * 0.05, 0, 2 * math.pi)
    for bx, by in ((0.72, 0.1), (0.78, 0.02), (0.66, 0.04)):
        c.new_sub_path()
        c.arc(x + s * bx, y + s * by, s * 0.02, 0, 2 * math.pi)


def flask(c, x, y, s):
    c.move_to(x + s * 0.42, y + s * 0.12)
    c.line_to(x + s * 0.42, y + s * 0.38)
    c.line_to(x + s * 0.18, y + s * 0.82)
    c.line_to(x + s * 0.82, y + s * 0.82)
    c.line_to(x + s * 0.58, y + s * 0.38)
    c.line_to(x + s * 0.58, y + s * 0.12)
    c.move_to(x + s * 0.3, y + s * 0.62)
    c.line_to(x + s * 0.7, y + s * 0.62)
    for bx, by, r in ((0.45, 0.72, 0.03), (0.56, 0.68, 0.025), (0.5, 0.52, 0.02)):
        c.new_sub_path()
        c.arc(x + s * bx, y + s * by, s * r, 0, 2 * math.pi)


def porcelain(c, x, y, s):
    """A porcelain hostess, as a cameo: a head in profile under a swept wave of hair."""
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.48, s * 0.4, 0, 2 * math.pi)
    c.move_to(x + s * 0.58, y + s * 0.28)
    c.curve_to(x + s * 0.4, y + s * 0.3, x + s * 0.36, y + s * 0.5, x + s * 0.4, y + s * 0.56)
    c.line_to(x + s * 0.36, y + s * 0.62)
    c.line_to(x + s * 0.41, y + s * 0.64)
    c.curve_to(x + s * 0.42, y + s * 0.72, x + s * 0.5, y + s * 0.72, x + s * 0.54, y + s * 0.7)
    c.line_to(x + s * 0.56, y + s * 0.8)
    c.move_to(x + s * 0.58, y + s * 0.28)
    c.curve_to(x + s * 0.8, y + s * 0.3, x + s * 0.78, y + s * 0.6, x + s * 0.62, y + s * 0.62)


def coins(c, x, y, s):
    for i in range(4):
        cy = y + s * (0.78 - i * 0.1)
        c.new_sub_path()
        c.save()
        c.translate(x + s * 0.5, cy)
        c.scale(1.0, 0.32)
        c.arc(0, 0, s * 0.3, 0, 2 * math.pi)
        c.restore()
    c.move_to(x + s * 0.3, y + s * 0.3)
    for px, py in [(0.34, 0.12), (0.42, 0.22), (0.5, 0.08), (0.58, 0.22), (0.66, 0.12), (0.7, 0.3)]:
        c.line_to(x + s * px, y + s * py)
    c.close_path()


def skull(c, x, y, s):
    c.move_to(x + s * 0.3, y + s * 0.62)
    c.curve_to(x + s * 0.12, y + s * 0.5, x + s * 0.2, y + s * 0.12, x + s * 0.5, y + s * 0.12)
    c.curve_to(x + s * 0.8, y + s * 0.12, x + s * 0.88, y + s * 0.5, x + s * 0.7, y + s * 0.62)
    c.line_to(x + s * 0.68, y + s * 0.74)
    c.line_to(x + s * 0.32, y + s * 0.74)
    c.close_path()
    for ex in (0.38, 0.62):
        c.new_sub_path()
        c.arc(x + s * ex, y + s * 0.44, s * 0.08, 0, 2 * math.pi)
    c.move_to(x + s * 0.15, y + s * 0.82)
    c.line_to(x + s * 0.85, y + s * 0.95)
    c.move_to(x + s * 0.85, y + s * 0.82)
    c.line_to(x + s * 0.15, y + s * 0.95)


def hex_people(c, x, y, s):
    for i in range(6):
        a = math.pi / 3 * i + math.pi / 6
        px, py = x + s * 0.5 + math.cos(a) * s * 0.44, y + s * 0.5 + math.sin(a) * s * 0.44
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.close_path()
    for hx in (0.32, 0.5, 0.68):
        c.new_sub_path()
        c.arc(x + s * hx, y + s * 0.42, s * 0.06, 0, 2 * math.pi)
        c.new_sub_path()
        c.arc(x + s * hx, y + s * 0.7, s * 0.1, math.pi, 2 * math.pi)


PICTOS = {'bell': bell, 'gun_box': gun_box, 'coin_card': coin_card, 'car': car, 'suitcase': suitcase, 'eye': eye,
          'arch_up': arch_up, 'no_entry': no_entry, 'diamond': diamond}


# ---------------------------------------------------------------- the pictures
def sign(name, picto, text, color):
    w, h = 1024, 384

    def draw(c):
        PICTOS[picto](c, 40, 52, 280)
        ww = word_width(text, 96)
        k = min(1.0, 600.0 / ww)
        word(c, text, 360, 192 - 48 * k, 96 * k)
    save(neon(w, h, draw, color, width=7, border=14), f'pl_sign_{name}.png')


def board(name, picto, color):
    w, h = 512, 768

    def draw(c):
        picto(c, 56, 200, 400)
        word(c, name.replace('_', ' ')[:6], 96, 64, 72)
    save(neon(w, h, draw, color, width=8, border=20), f'pl_board_{name}.png')


def kiosk_screen():
    w, h = 512, 384

    def draw(c):
        coin_card(c, 24, 60, 220)
        word(c, 'PAYROLL', 260, 96, min(52, 52 * 220 / word_width('PAYROLL', 52)))
        word(c, 'INSERT', 260, 190, min(36, 36 * 220 / word_width('INSERT', 36)))
        word(c, 'CARD', 260, 250, 36)
    save(neon(w, h, draw, GREEN, width=5, bg=(6, 18, 12), border=10), 'pl_screen_payroll.png')
    rnd = random.Random('port-liberty-static')
    img = np.zeros((h, w, 3), np.float32)
    for y in range(0, h, 2):
        v = rnd.random() * 0.25
        img[y:y + 2] = (v * 0.7, v * 0.5, v * 0.9)
    img += np.array([[rnd.random() * 0.2 for _ in range(w)] for _ in range(h)], np.float32)[..., None]
    save(img, 'pl_screen_dead.png')


def marquee():
    w, h = 2048, 512

    def draw(c):
        c.new_sub_path()
        c.arc(256, 256, 180, 0, 2 * math.pi)
        for i in range(4):
            a = math.pi / 2 * i
            c.move_to(256 + math.cos(a) * 150, 256 + math.sin(a) * 150)
            c.line_to(256 + math.cos(a + math.pi / 4) * 50, 256 + math.sin(a + math.pi / 4) * 50)
            c.line_to(256 + math.cos(a + math.pi / 2) * 150, 256 + math.sin(a + math.pi / 2) * 150)
        h0 = min(210.0, 210.0 * 1480 / word_width('PORT LIBERTY', 210))
        word(c, 'PORT LIBERTY', 500, 256 - h0 / 2, h0)
    save(neon(w, h, draw, PINK, width=12, border=24), 'pl_marquee.png')


def main():
    for name, picto, text, color in [
            ('reception', 'bell', 'RECEPTION', PINK), ('check', 'gun_box', 'WEAPONS CHECK', GRAY),
            ('payroll', 'coin_card', 'PAYROLL', GREEN), ('valet', 'car', 'VALET', AMBER),
            ('lost', 'suitcase', 'LOST PROPERTY', AMBER), ('security', 'eye', 'SECURITY', RED),
            ('arcade', 'arch_up', 'GRAND ARCADE', PINK), ('staff', 'no_entry', 'STAFF ONLY', GRAY),
            ('vip', 'diamond', 'HIGH ROLLERS', GOLD)]:
        sign(name, picto, text, color)
    for name, picto, color in [('affections', porcelain, PINK), ('chemical', flask, BLUE), ('bar', cocktail, CYAN),
                               ('paycheck', coins, GREEN), ('cards', cards, GOLD), ('life', skull, RED),
                               ('others', hex_people, AMBER)]:
        board(name, picto, color)
    kiosk_screen()
    marquee()
    print('Port Liberty signs written to', OUT)


if __name__ == '__main__':
    main()
