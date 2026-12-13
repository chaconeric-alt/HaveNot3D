"""kits_robotorium_showcase.py - the mall's showcase windows (Eric, 12 Dec: pictures of window displays "not
associated with a specific store", made into windows that look deep, like SVELTE's: kits_robotorium_vitrine.py), set
into the arcades' walls in place of the plain mannequin displays the walls show (the Megaplex's wall_mp_store tiles).
Part of the Robotorium kit (kits_robotorium.py's PROPS).

Each is one wall piece (`mount: "wall"`, built like a wall tile: its face on y = 0, looking at -Y) that is the wall's
face itself (`wall_face`: the engine lays no tile there, and the rock behind it hides nothing): a cream surround with
the window in it, a brass frame, a teal plinth railed in brass, the glass on the face, and behind the glass, inside
the wall, the case: Eric's picture cut into cards at their depths (tools/pictures/robotorium_showcases.py), each made
bigger by as much as it stands further back, so from 6 m out the picture lines up, and walking past, its things slide
over one another (kits_robotorium_vitrine.vitrine).

  rt_showcase_heads     a brass ring hung with faces of gold, glass and light, between reel-to-reel consoles
  rt_showcase_helix     a column of glass holding twisting strands of light, between consoles, under a drum of glyphs
  rt_showcase_fountain  a fountain of glass bowls, crystals and coins floating over it, between consoles: its pane the
                        shape of its picture (wider than tall, its sill higher), two brass bars through the glass where
                        the picture had them painted, and over it the picture's glyph sign lit in a brass band ("sign")

A level hangs one on a wall (a placement with the wall's side) and gives it its cards' pictures, rt_win_<name>_<card>.png.
"""
from tiles import C, H
import kits_robotorium_vitrine as V

FOUNTAIN_Z0 = 0.75           # the fountain's pane is short: its sill higher, so the eye is in its middle
SIGN_PX = (490, 56)          # the glyph sign's picture
BARS_U = (197 / 1032, 833 / 1032)        # where its picture's bars were, across it (robotorium_showcases.BARS)
SKIN = 0.06                  # the surround's thickness, standing out from the wall's face


def _face(Z0, bars=(), sign=False):
    """What is on the wall's face: the surround round the opening, its reveal back to the case, the frame, the
    plinth, the glass and its bars, and (the fountain) the sign over it. `extra` for kits_robotorium_vitrine.vitrine."""
    def draw(m, Z1):
        side = (C - V.WW) / 2
        y = -SKIN / 2
        for s in (-1, 1):
            m.box((side, SKIN, H), at=(s * (V.WW / 2 + side / 2), y, H / 2), mat='rt_cream')         # the piers
        m.box((V.WW, SKIN, Z0), at=(0, y, Z0 / 2), mat='rt_cream')                                 # under the glass
        m.box((V.WW, SKIN, H - Z1), at=(0, y, (Z1 + H) / 2), mat='rt_cream')                       # over it
        zc, zh = (Z0 + Z1) / 2, Z1 - Z0
        for (sx, sz, ax, az) in ((V.WW, 0.02, 0, Z0 + 0.01), (V.WW, 0.02, 0, Z1 - 0.01),
                                 (0.02, zh, -V.WW / 2 + 0.01, zc), (0.02, zh, V.WW / 2 - 0.01, zc)):
            m.box((sx, V.AP, sz), at=(ax, V.AP / 2, az), mat='rt_navy')                            # the reveal
        for (sx, sz, ax, az) in ((V.WW + 0.16, 0.08, 0, Z0 - 0.04), (V.WW + 0.16, 0.08, 0, Z1 + 0.04),
                                 (0.08, zh + 0.16, -V.WW / 2 - 0.04, zc), (0.08, zh + 0.16, V.WW / 2 + 0.04, zc)):
            m.box((sx, 0.05, sz), at=(ax, -SKIN - 0.02, az), mat='brass')                         # the frame
        m.box((V.WW + 0.5, 0.16, 0.08), at=(0, -SKIN - 0.08, Z0 - 0.16), mat='rt_navy', bevel=0.02)   # its ledge
        ph = Z0 - 0.28
        m.box((V.WW, 0.02, ph), at=(0, -SKIN - 0.01, 0.06 + ph / 2), mat='rt_teal')                # the plinth
        m.box((V.WW, 0.04, 0.03), at=(0, -SKIN - 0.02, 0.06 + ph), mat='brass')
        for x in bars:                                                                            # through the glass
            m.box((0.06, 0.1, zh), at=(x, 0, zc), mat='brass', bevel=0.01)
        m.box((V.WW, 0.03, zh), at=(0, 0, zc), mat='pane')
        return _sign(m, Z1) if sign else {}
    return draw


def _sign(m, Z1):
    """The fountain's glyph sign, in a brass band over the window's frame."""
    w = 2.3
    h = w * SIGN_PX[1] / SIGN_PX[0]
    y = -SKIN - 0.04
    z = Z1 + 0.2 + h / 2
    m.box((w + 0.24, 0.08, h + 0.14), at=(0, y, z), mat='brass', bevel=0.02)
    for x in (-(w / 2 + 0.16), w / 2 + 0.16):
        m.cyl(0.05, 0.1, at=(x, y, z), rot=(90, 0, 0), mat='brass', seg=12)                      # its two bosses
    return {'sign': dict(at=(0, y - 0.045, z), size=(w, h), tilt=0, glow=1.0)}


def showcase(name, z0=V.Z0, bars=(), sign=False):
    out = V.vitrine(name, z0, extra=_face(z0, bars, sign), model='rt_showcase_' + name)
    meta = out['meta']
    meta.pop('solids', None)                     # (the case is inside the wall's rock: nothing walks into it)
    meta.update(mount='wall', wall_face=True, name='Showcase')
    return out


def rt_showcase_heads():
    return showcase('heads')


def rt_showcase_helix():
    return showcase('helix')


def rt_showcase_fountain():
    return showcase('fountain', FOUNTAIN_Z0, bars=[(u - 0.5) * V.WW for u in BARS_U], sign=True)


PROPS = {'rt_showcase_heads': rt_showcase_heads, 'rt_showcase_helix': rt_showcase_helix,
         'rt_showcase_fountain': rt_showcase_fountain}
