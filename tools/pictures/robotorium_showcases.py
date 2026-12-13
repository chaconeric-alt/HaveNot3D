#!/usr/bin/env python3
"""robotorium_showcases.py - the mall's showcase windows (Eric, 12 Dec: pictures of window displays "not associated
with a specific store", to be made into windows that look deep, like SVELTE's): each picture cut into cards at their
depths by window_cards.py, for the cases in tools/blender/kits_robotorium_showcase.py.

Eric's pictures (tools/pictures/source/rt_showcase_<name>.jpg, 4:3) each have a window of their own painted round the
display: a bronze frame, bowed glass, a plinth. The game draws the real window, so each is cut down to the inside of
its painted frame (CROP), to the shape of the case's pane: 4:3 for the heads and the helix (the pane of SVELTE's
window), wider for the fountain. The fountain's window bars are painted out of it (the case's window has real bars
where they were: BARS), and the glyph sign over its window is kept as a picture of its own for the window's band
(rt_win_fountain_sign.png).

  heads     a brass ring hung with faces of gold, glass and light, between reel-to-reel consoles
  helix     a column of glass holding twisting strands of light, between consoles, under a drum of glyphs
  fountain  a fountain of glass bowls and coloured water, crystals and coins floating over it, between consoles

The cards' shapes are by hand, in the cropped picture's pixels (robotorium_showcase_cards.py). Run from the game's
folder; --preview writes /tmp/showcase_<name>.png, the cards laid back together and outlined, beside each other:

    python3 tools/pictures/robotorium_showcases.py [--preview]
"""
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import window_cards as WC                    # noqa: E402
import robotorium_showcase_cards as CARDS    # noqa: E402

SRC = os.path.join(WC.HERE, 'source', 'rt_showcase_%s.jpg')
CROP = {'heads': (99, 84, 1051, 798),        # inside the painted arch: 952 x 714, 4:3
        'helix': (0, 0, 1152, 864),          # no frame painted round it
        'fountain': (60, 118, 1092, 742)}    # inside the bronze frame and over the plinth: 1032 x 624
BARS = {'fountain': [(186, 208), (822, 844)]}          # its window's two bars, in the cropped picture
SIGN = {'fountain': (330, 40, 820, 96)}                # the glyph sign over its window, in the picture as given


def main():
    for name in ('heads', 'helix', 'fountain'):
        src = cv2.imread(SRC % name)
        x0, y0, x1, y1 = CROP[name]
        im = src[y0:y1, x0:x1].copy()
        if name in BARS:
            im = WC.unbar(im, BARS[name])
        if name in CARDS.FRAMES:
            im = WC.paint_out(im, CARDS.FRAMES[name])
        print(name, im.shape[1], 'x', im.shape[0])
        layout = WC.cut(name, im, CARDS.CARDS[name])
        if name in SIGN:
            sx0, sy0, sx1, sy1 = SIGN[name]
            cv2.imwrite(os.path.join(WC.OUT, 'rt_win_%s_sign.png' % name), src[sy0:sy1, sx0:sx1])
        if '--preview' in sys.argv:
            WC.preview(name, im, layout, '/tmp/showcase_%s.png' % name)


if __name__ == '__main__':
    main()
