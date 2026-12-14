#!/usr/bin/env python3
"""Port Liberty's Floor One signs (Section 2 of the design doc "Port Liberty: level spec"), drawn as the Gate's are
(port_liberty_signs.py: its neon, its invented glyphs, its sizes), with the pictograms the brief names for the floor:
hearts for the House of Affections, pills and the fountain for the Chemical Republic, a moon for the garden, a bed for
the guest suites, a fan for the air plant, the stair up for the escalator. Every colour has its symbol.

    pl_sign_<name>.png      1024 x 384   a wall sign: a pictogram and a word in Port Liberty's glyphs
    pl_board_<name>.png      512 x 768   a billboard: one pictogram large

    python3 tools/pictures/port_liberty_signs_f1.py
"""
import math

import port_liberty_signs as S
from port_liberty_signs import PINK, BLUE, CYAN, GOLD, GRAY, VIOLET


def heart(c, x, y, s):
    c.move_to(x + s * 0.5, y + s * 0.85)
    c.curve_to(x + s * 0.05, y + s * 0.5, x + s * 0.15, y + s * 0.12, x + s * 0.5, y + s * 0.32)
    c.curve_to(x + s * 0.85, y + s * 0.12, x + s * 0.95, y + s * 0.5, x + s * 0.5, y + s * 0.85)
    c.close_path()


def pill(c, x, y, s):
    """A capsule on the slant, its two halves, and a sparkle."""
    c.save()
    c.translate(x + s * 0.5, y + s * 0.5)
    c.rotate(-math.pi / 4)
    r, h = s * 0.16, s * 0.3
    c.move_to(-h, -r)
    c.line_to(h, -r)
    c.arc(h, 0, r, -math.pi / 2, math.pi / 2)
    c.line_to(-h, r)
    c.arc(-h, 0, r, math.pi / 2, 3 * math.pi / 2)
    c.close_path()
    c.move_to(0, -r)
    c.line_to(0, r)
    c.restore()
    for k in range(4):
        a = math.pi / 2 * k
        c.move_to(x + s * 0.8, y + s * 0.18)
        c.line_to(x + s * 0.8 + math.cos(a) * s * 0.08, y + s * 0.18 + math.sin(a) * s * 0.08)


def moon(c, x, y, s):
    c.new_sub_path()
    c.arc(x + s * 0.5, y + s * 0.5, s * 0.36, math.pi * 0.35, math.pi * 1.65)
    c.arc_negative(x + s * 0.66, y + s * 0.5, s * 0.28, math.pi * 1.45, math.pi * 0.55)
    c.close_path()
    for sx, sy in ((0.8, 0.2), (0.86, 0.6)):
        c.new_sub_path()
        c.arc(x + s * sx, y + s * sy, s * 0.025, 0, 2 * math.pi)


def bed(c, x, y, s):
    c.move_to(x + s * 0.1, y + s * 0.3)
    c.line_to(x + s * 0.1, y + s * 0.82)
    c.move_to(x + s * 0.1, y + s * 0.62)
    c.line_to(x + s * 0.9, y + s * 0.62)
    c.line_to(x + s * 0.9, y + s * 0.82)
    c.new_sub_path()
    c.arc(x + s * 0.25, y + s * 0.5, s * 0.08, 0, 2 * math.pi)
    c.move_to(x + s * 0.38, y + s * 0.56)
    c.line_to(x + s * 0.88, y + s * 0.56)


def fan(c, x, y, s):
    cx, cy = x + s * 0.5, y + s * 0.5
    c.new_sub_path()
    c.arc(cx, cy, s * 0.42, 0, 2 * math.pi)
    for k in range(3):
        a = 2 * math.pi / 3 * k
        c.move_to(cx, cy)
        c.curve_to(cx + math.cos(a) * s * 0.3, cy + math.sin(a) * s * 0.3,
                   cx + math.cos(a + 0.9) * s * 0.35, cy + math.sin(a + 0.9) * s * 0.35, cx, cy)


def fountain(c, x, y, s):
    c.move_to(x + s * 0.15, y + s * 0.85)
    c.line_to(x + s * 0.85, y + s * 0.85)
    c.move_to(x + s * 0.22, y + s * 0.85)
    c.line_to(x + s * 0.3, y + s * 0.65)
    c.line_to(x + s * 0.7, y + s * 0.65)
    c.line_to(x + s * 0.78, y + s * 0.85)
    c.move_to(x + s * 0.5, y + s * 0.65)
    c.line_to(x + s * 0.5, y + s * 0.3)
    for sx in (-1, 1):
        c.move_to(x + s * 0.5, y + s * 0.3)
        c.curve_to(x + s * (0.5 + sx * 0.15), y + s * 0.1, x + s * (0.5 + sx * 0.3), y + s * 0.25,
                   x + s * (0.5 + sx * 0.28), y + s * 0.55)


def stair_up(c, x, y, s):
    c.move_to(x + s * 0.1, y + s * 0.85)
    for k in range(4):
        c.line_to(x + s * (0.1 + 0.2 * k), y + s * (0.85 - 0.18 * (k + 1)))
        c.line_to(x + s * (0.3 + 0.2 * k), y + s * (0.85 - 0.18 * (k + 1)))
    c.move_to(x + s * 0.55, y + s * 0.25)
    c.line_to(x + s * 0.85, y + s * 0.1)
    c.line_to(x + s * 0.8, y + s * 0.3)


def cross(c, x, y, s):
    for (a, b) in (((0.38, 0.12), (0.62, 0.88)), ((0.12, 0.38), (0.88, 0.62))):
        c.rectangle(x + s * a[0], y + s * a[1], s * (b[0] - a[0]), s * (b[1] - a[1]))


def mirror(c, x, y, s):
    c.new_sub_path()
    c.save()
    c.translate(x + s * 0.5, y + s * 0.42)
    c.scale(0.75, 1.0)
    c.arc(0, 0, s * 0.34, 0, 2 * math.pi)
    c.restore()
    c.move_to(x + s * 0.5, y + s * 0.76)
    c.line_to(x + s * 0.5, y + s * 0.9)
    c.move_to(x + s * 0.32, y + s * 0.9)
    c.line_to(x + s * 0.68, y + s * 0.9)
    c.move_to(x + s * 0.4, y + s * 0.28)
    c.line_to(x + s * 0.5, y + s * 0.2)


S.PICTOS.update({'heart': heart, 'pill': pill, 'moon': moon, 'bed': bed, 'fan': fan, 'fountain': fountain,
                 'stair_up': stair_up, 'cross': cross, 'mirror': mirror, 'cocktail': S.cocktail})


def main():
    for name, picto, text, color in [
            ('affections', 'heart', 'AFFECTIONS', PINK), ('salon', 'mirror', 'SALON', VIOLET),
            ('garden', 'moon', 'MOONLIGHT', VIOLET), ('suites', 'bed', 'GUEST SUITES', GRAY),
            ('air', 'fan', 'AIR PLANT', GRAY), ('chemical', 'pill', 'CHEMICAL REPUBLIC', BLUE),
            ('bar', 'cocktail', 'BAR', CYAN), ('pharmacy', 'cross', 'PHARMACY', BLUE),
            ('plaza', 'fountain', 'FOUNTAIN', BLUE), ('escalator', 'stair_up', 'FLOOR TWO', GOLD),
            ('lift', 'no_entry', 'STAFF LIFT', GRAY), ('down', 'arch_up', 'RECEPTION', PINK)]:
        S.sign(name, picto, text, color)
    for name, picto, color in [('hearts', heart, PINK), ('pills', pill, BLUE), ('moon', moon, VIOLET)]:
        S.board(name, picto, color)
    print('Port Liberty Floor One signs written to', S.OUT)


if __name__ == '__main__':
    main()
