#!/usr/bin/env python3
"""Port Liberty's Floor Two pictures (Section 3 of the design doc "Port Liberty: level spec"), drawn as the Gate's are
(port_liberty_signs.py: its neon, its invented glyphs) with the pictograms the brief names for the floor: coins and a
claw for Bet Your Paycheck, skulls, a drip and a ledger for Bet Your Life, hexagons and a lock for Bet Someone Else's
Life. Every colour has its symbol.

    pl_sign_<name>.png        1024 x 384   a wall sign: a pictogram and a word in Port Liberty's glyphs
    pl_face_<machine>.png      512 x 512   a machine's face (a slot cabinet's, a red machine's screen)
    pl_mq_<machine>.png       1024 x 340   a machine's marquee: its name in glyphs between two marks
    pl_sym_<symbol>.png        256 x 256   a reel's symbol (the reels panel)
    pl_jackpot.png            1024 x 368   the Millionaire Maker's jackpot display
    pl_wheel_face.png         1024 x 1024  the Wheel of Misfortune's twelve wedges
    pl_screen_<name>.png       various     the auction display, the registry, the HP monitor
    pl_scrawl_cell14.png       512 x 512   Cell 14's drawings and dated record, chalk on concrete

    python3 tools/pictures/port_liberty_signs_f2.py
"""
import math

import cairocffi as cairo
import numpy as np

import port_liberty_signs as S
import port_liberty_signs_f1 as F1                      # (its pictograms: stair_up, heart, cross)
from port_liberty_signs import GREEN, RED, AMBER, GOLD, GRAY, PINK, CYAN, VIOLET, word, word_width, neon, save

PANEL_G = (8, 20, 12)
PANEL_R = (22, 6, 8)


# ---------------------------------------------------------------- pictograms, in a box of side s at x, y
def claw(c, x, y, s):
    c.move_to(x + s * 0.5, y + s * 0.05)
    c.line_to(x + s * 0.5, y + s * 0.4)
    c.rectangle(x + s * 0.38, y + s * 0.4, s * 0.24, s * 0.1)
    for dx in (-1, 0, 1):
        c.move_to(x + s * (0.5 + dx * 0.08), y + s * 0.5)
        c.curve_to(x + s * (0.5 + dx * 0.3), y + s * 0.6, x + s * (0.5 + dx * 0.25), y + s * 0.75, x + s * (0.5 + dx * 0.12), y + s * 0.8)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.88, s * 0.07, 0, 2 * math.pi)


def drip(c, x, y, s):
    c.rectangle(x + s * 0.35, y + s * 0.08, s * 0.3, s * 0.3)
    c.move_to(x + s * 0.5, y + s * 0.38)
    c.curve_to(x + s * 0.5, y + s * 0.6, x + s * 0.3, y + s * 0.6, x + s * 0.3, y + s * 0.85)
    c.move_to(x + s * 0.7, y + s * 0.7)
    c.curve_to(x + s * 0.6, y + s * 0.82, x + s * 0.6, y + s * 0.9, x + s * 0.7, y + s * 0.92)
    c.curve_to(x + s * 0.8, y + s * 0.9, x + s * 0.8, y + s * 0.82, x + s * 0.7, y + s * 0.7)


def ledger(c, x, y, s):
    c.rectangle(x + s * 0.2, y + s * 0.12, s * 0.6, s * 0.76)
    for k in range(5):
        c.move_to(x + s * 0.3, y + s * (0.28 + k * 0.12))
        c.line_to(x + s * (0.7 if k % 2 else 0.55), y + s * (0.28 + k * 0.12))
    c.move_to(x + s * 0.62, y + s * 0.62)
    c.line_to(x + s * 0.92, y + s * 0.92)


def hazard(c, x, y, s):
    for k in range(3):
        a = k * 2 * math.pi / 3 - math.pi / 2
        c.new_sub_path()
        c.arc(x + s * (0.5 + 0.22 * math.cos(a)), y + s * (0.52 + 0.22 * math.sin(a)), s * 0.17, 0, 2 * math.pi)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.52, s * 0.06, 0, 2 * math.pi)


def hexagon(c, x, y, s, r=0.4):
    for k in range(7):
        a = math.pi / 6 + k * math.pi / 3
        (c.move_to if k == 0 else c.line_to)(x + s * (0.5 + r * math.cos(a)), y + s * (0.5 + r * math.sin(a)))


def cell(c, x, y, s):
    hexagon(c, x, y, s)
    for k in range(4):
        c.move_to(x + s * (0.32 + k * 0.12), y + s * 0.2)
        c.line_to(x + s * (0.32 + k * 0.12), y + s * 0.8)


def lock(c, x, y, s):
    c.rectangle(x + s * 0.25, y + s * 0.45, s * 0.5, s * 0.42)
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.45, s * 0.17, math.pi, 2 * math.pi)
    c.move_to(x + s * 0.5, y + s * 0.6)
    c.line_to(x + s * 0.5, y + s * 0.72)


def stair_down(c, x, y, s):
    c.move_to(x + s * 0.1, y + s * 0.2)
    for k in range(4):
        c.line_to(x + s * (0.1 + 0.2 * (k + 1)), y + s * (0.2 + 0.18 * k))
        c.line_to(x + s * (0.1 + 0.2 * (k + 1)), y + s * (0.2 + 0.18 * (k + 1)))


def crown(c, x, y, s):
    c.move_to(x + s * 0.15, y + s * 0.7)
    for px, py in ((0.1, 0.3), (0.32, 0.5), (0.5, 0.2), (0.68, 0.5), (0.9, 0.3), (0.85, 0.7)):
        c.line_to(x + s * px, y + s * py)
    c.close_path()
    c.move_to(x + s * 0.15, y + s * 0.8)
    c.line_to(x + s * 0.85, y + s * 0.8)
    for px, py in ((0.1, 0.27), (0.5, 0.17), (0.9, 0.27)):
        c.new_sub_path()
        c.arc(x + s * px, y + s * py, s * 0.04, 0, 2 * math.pi)


def cherry(c, x, y, s):
    for px in (0.32, 0.66):
        c.new_sub_path()
        c.arc(x + s * px, y + s * 0.7, s * 0.15, 0, 2 * math.pi)
    c.move_to(x + s * 0.32, y + s * 0.55)
    c.curve_to(x + s * 0.4, y + s * 0.3, x + s * 0.55, y + s * 0.2, x + s * 0.62, y + s * 0.15)
    c.move_to(x + s * 0.66, y + s * 0.55)
    c.line_to(x + s * 0.62, y + s * 0.15)


def bar(c, x, y, s):
    c.rectangle(x + s * 0.12, y + s * 0.36, s * 0.76, s * 0.28)
    word(c, 'BAR', x + s * 0.2, y + s * 0.41, s * 0.18)


def planet(c, x, y, s):
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.24, 0, 2 * math.pi)
    c.save()
    c.translate(x + s * 0.5, y + s * 0.5)
    c.rotate(-0.4)
    c.scale(1.0, 0.3)
    c.new_sub_path()
    c.arc(0, 0, s * 0.42, 0, 2 * math.pi)
    c.restore()


def star(c, x, y, s):
    for k in range(11):
        r = 0.42 if k % 2 == 0 else 0.18
        a = -math.pi / 2 + k * math.pi / 5
        (c.move_to if k == 0 else c.line_to)(x + s * (0.5 + r * math.cos(a)), y + s * (0.52 + r * math.sin(a)))


def seven(c, x, y, s):
    word(c, '7', x + s * 0.3, y + s * 0.15, s * 0.7)


def face(c, x, y, s, smile=1):
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.4, 0, 2 * math.pi)
    for px in (0.36, 0.64):
        c.new_sub_path()
        c.arc(x + s * px, y + s * 0.4, s * 0.05, 0, 2 * math.pi)
    c.new_sub_path()
    if smile > 0:
        c.arc(x + s * 0.5, y + s * 0.52, s * 0.22, 0.2 * math.pi, 0.8 * math.pi)
    else:
        c.arc_negative(x + s * 0.5, y + s * 0.82, s * 0.2, -0.2 * math.pi, -0.8 * math.pi)


def beat(c, x, y, s):
    c.move_to(x, y + s * 0.55)
    for px, py in ((0.3, 0.55), (0.38, 0.35), (0.45, 0.85), (0.55, 0.15), (0.62, 0.55), (1.0, 0.55)):
        c.line_to(x + s * px, y + s * py)


PICTOS = {'claw': claw, 'drip': drip, 'ledger': ledger, 'hazard': hazard, 'cell': cell, 'lock': lock,
          'stair_down': stair_down, 'crown': crown, 'coins': S.coins, 'skull': S.skull, 'others': S.hex_people}
S.PICTOS.update(PICTOS)


# ---------------------------------------------------------------- the pictures
def machine_face(name, draw, color, bg=S.PANEL):
    save(neon(512, 512, lambda c: draw(c, 56, 56, 400), color, width=8, bg=bg, border=16), f'pl_face_{name}.png')


def marquee(name, text, picto, color):
    w, h = 1024, 340

    def draw(c):
        picto(c, 24, 70, 200)
        picto(c, w - 224, 70, 200)
        hh = min(110.0, 110.0 * 540 / word_width(text, 110))
        word(c, text, (w - word_width(text, hh)) / 2, h / 2 - hh / 2, hh)
    save(neon(w, h, draw, color, width=7, border=14), f'pl_mq_{name}.png')


def symbol(name, draw, color):
    save(neon(256, 256, lambda c: draw(c, 28, 28, 200), color, width=6, bg=(10, 8, 14)), f'pl_sym_{name}.png')


def jackpot():
    w, h = 1024, 368

    def draw(c):
        word(c, 'JACKPOT', 60, 40, 90)
        word(c, '5000', 300, 170, 150)
    save(neon(w, h, draw, GOLD, width=8, bg=PANEL_G, border=14), 'pl_jackpot.png')


def wheel_face():
    """Twelve wedges round a hub, a mark in each: a coin, a skull, a star in turn."""
    n = 1024

    def draw(c):
        cx = cy = n / 2
        c.new_sub_path()
        c.arc(cx, cy, n * 0.46, 0, 2 * math.pi)
        c.new_sub_path()
        c.arc(cx, cy, n * 0.08, 0, 2 * math.pi)
        for k in range(12):
            a = k * math.pi / 6
            c.move_to(cx + n * 0.08 * math.cos(a), cy + n * 0.08 * math.sin(a))
            c.line_to(cx + n * 0.46 * math.cos(a), cy + n * 0.46 * math.sin(a))
            m = a + math.pi / 12
            px, py = cx + n * 0.3 * math.cos(m) - 50, cy + n * 0.3 * math.sin(m) - 50
            (S.coins, S.skull, star)[k % 3](c, px, py, 100)
    save(neon(n, n, draw, GOLD, width=9, bg=(20, 30, 14)), 'pl_wheel_face.png')


def screens():
    def auction(c):
        S.hex_people(c, 60, 120, 360)
        word(c, 'LOT 1', 520, 120, 90)
        word(c, 'ADMIN', 520, 260, 90)
        word(c, 'NO BIDS', 520, 400, 70)
    save(neon(1024, 576, auction, AMBER, width=7, bg=(24, 16, 6), border=12), 'pl_screen_auction.png')

    def registry(c):
        lock(c, 30, 80, 220)
        word(c, 'OWNED', 280, 110, 60)
        word(c, '0 PRESENT', 280, 220, 44)
    save(neon(512, 384, registry, AMBER, width=5, bg=(24, 16, 6), border=10), 'pl_screen_registry.png')

    def void(c):
        lock(c, 30, 80, 220)
        word(c, 'VOID', 280, 110, 70)
        word(c, 'ALL FREE', 280, 220, 44)
    save(neon(512, 384, void, GREEN, width=5, bg=PANEL_G, border=10), 'pl_screen_registry_void.png')

    def monitor(c):
        beat(c, 20, 40, 470)
        word(c, 'HP', 40, 280, 70)
    save(neon(512, 384, monitor, RED, width=5, bg=PANEL_R, border=10), 'pl_screen_hp.png')


def scrawl():
    """Chalk on concrete: figures in a row, the days counted in fives, a door drawn open, a line of glyphs (a date)."""
    n = 512
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, n, n)
    c = cairo.Context(surf)
    c.set_source_rgb(0.33, 0.32, 0.3)
    c.paint()
    c.set_source_rgba(0.92, 0.9, 0.85, 0.85)
    c.set_line_width(4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):                                        # figures
        x = 50 + k * 70
        c.new_sub_path()
        c.arc(x, 90, 14, 0, 2 * math.pi)
        for a, b in (((0, 104), (0, 160)), ((0, 120), (-18, 140)), ((0, 120), (18, 140)), ((0, 160), (-14, 195)), ((0, 160), (14, 195))):
            c.move_to(x + a[0], a[1])
            c.line_to(x + b[0], b[1])
    for g in range(7):                                        # the days, in fives
        x0 = 40 + g * 62
        for k in range(4):
            c.move_to(x0 + k * 10, 250)
            c.line_to(x0 + k * 10, 300)
        c.move_to(x0 - 6, 290)
        c.line_to(x0 + 38, 258)
    c.rectangle(60, 340, 110, 150)                            # a door, drawn open
    c.move_to(170, 340)
    c.line_to(230, 360)
    c.line_to(230, 470)
    c.line_to(170, 490)
    word(c, 'WE LEFT', 260, 350, 50)
    word(c, 'DAY 214', 260, 430, 50)
    c.stroke()
    img = np.frombuffer(surf.get_data(), np.uint8).reshape(n, n, 4)[..., [2, 1, 0]].astype(np.float32) / 255.0
    save(img, 'pl_scrawl_cell14.png')


def main():
    for name, picto, text, color in [
            ('paycheck', 'coins', 'BET YOUR PAYCHECK', GREEN), ('prizes', 'claw', 'PRIZE ARCADE', GOLD),
            ('cashier', 'coin_card', 'CASHIER', GREEN), ('life', 'skull', 'BET YOUR LIFE', RED),
            ('iv', 'drip', 'IV LOUNGE', RED), ('collections', 'ledger', 'COLLECTIONS', RED),
            ('waste', 'hazard', 'MEDICAL WASTE', RED), ('others', 'others', 'OWNERSHIP', AMBER),
            ('cells', 'cell', 'CELL BLOCK', AMBER), ('registry', 'lock', 'REGISTRY', AMBER),
            ('floor3', 'stair_up', 'FLOOR THREE', GRAY), ('floor1', 'stair_down', 'FLOOR ONE', GOLD)]:
        S.sign(name, picto, text, color)
    for name, draw, color in [('lucky', crown, GOLD), ('millionaire', S.coins, GREEN), ('planets', planet, CYAN),
                              ('double', lambda c, x, y, s: (face(c, x, y + s * 0.15, s * 0.5, 1),
                                                             face(c, x + s * 0.5, y + s * 0.35, s * 0.5, -1)), PINK),
                              ('deathtaxes', S.skull, RED), ('bloodbank', drip, RED), ('flatline', beat, RED)]:
        machine_face(name, draw, color, PANEL_R if color == RED else S.PANEL)
    for name, text, picto, color in [
            ('lucky', 'LUCKY BASTARD', crown, GOLD), ('millionaire', 'MILLIONAIRE', S.coins, GREEN),
            ('planets', 'PLANETARY', planet, CYAN), ('double', 'DOUBLE TROUBLE', star, PINK),
            ('doctorclaw', 'DOCTOR CLAW', F1.cross, RED), ('quartermaster', 'QUARTERMASTER', claw, GREEN),
            ('everybody', 'EVERYBODY WINS', star, GOLD), ('fortune', 'MOTHER FORTUNE', star, VIOLET),
            ('deathtaxes', 'DEATH AND TAXES', S.skull, RED), ('bloodbank', 'BLOOD BANK', drip, RED),
            ('flatline', 'FLATLINE', beat, RED)]:
        marquee(name, text, picto, color)
    for name, draw, color in [('crown', crown, GOLD), ('diamond', S.diamond, CYAN), ('cherry', cherry, RED),
                              ('bar', bar, GREEN), ('seven', seven, RED), ('planet', planet, CYAN),
                              ('star', star, GOLD), ('heart', F1.heart, PINK), ('skull', S.skull, RED)]:
        symbol(name, draw, color)
    jackpot()
    wheel_face()
    screens()
    scrawl()
    print('Port Liberty Floor Two pictures written to', S.OUT)


if __name__ == '__main__':
    main()
