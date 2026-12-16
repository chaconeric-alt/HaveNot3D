"""actors_robotorium_gallery.py - the Gross-Out Gallery's living exhibits and the things on Concourse B's glass and
escalators (the design doc's tab "4-5 Landing Zone 2 and Concourse B: area spec", section 14): the Happy-Fun Vore, the
Charge Leech, the Window Shopper and the Handrail Lamprey.

The Vore is drawn in the jelly shader (its def's `jelly`, with `own_materials`: the shader takes each part's own
colour), so it is built in plain colours: a candy-pink mound with a grin of bubbles, and the things it has not
finished digesting sticking half out of it, since the jelly is not clear. The others wear the Robotorium kit's
materials. All face -Y; real metres.
"""
import math
import mz
from mz import Mesh, Rig
from actors import cyc, sn
from actors2 import K
from actors_robotorium_b import mats

Z3 = (0, 0, 0)


# ---------------------------------------------------------------- the Happy-Fun Vore
def front(x, z):
    """Where the mound's skin is, in front (y), at x across and z up."""
    return -1.3 * math.sqrt(max(0.0, 1 - (x / 1.3) ** 2 - ((z - 0.75) / 0.806) ** 2)) + 0.05


def vore():
    """A mound of candy-pink jelly 2.6 m across and 2 m high, a second lump riding on it, a wide grin of pale bubbles on
    its front, and half out of it what it is digesting: the corner of a shopping trolley, a mannequin's arm, a shoe."""
    mats()
    m = Mesh('rt_vore')
    m.bone = 'body'
    m.ball(1.3, at=(0, 0.05, 0.75), mat='rt_pink', seg=16, scale=(1.0, 1.0, 0.62))
    for k in range(9):                                                               # the grin
        a = math.radians(205 + 16.25 * k)
        x, z = 0.75 * math.cos(a), 1.0 + 0.32 * math.sin(a)
        m.ball(0.09 + 0.03 * math.sin(math.pi * k / 8), at=(x, front(x, z) + 0.02, z), mat='rt_paper', seg=6)
    for s in (-1, 1):                                                                # two bubbles for eyes
        m.ball(0.12, at=(s * 0.32, front(s * 0.32, 1.25) + 0.04, 1.25), mat='rt_paper', seg=8)
        m.ball(0.05, at=(s * 0.32, front(s * 0.32, 1.25) - 0.07, 1.27), mat='rt_lacquer', seg=6)
    for x, y in ((-0.7, 0.4), (0.2, 0.8), (0.9, 0.1)):                              # bubbles rising in it
        m.ball(0.07, at=(x, y, 1.05), mat='rt_paper', seg=6)
    m.push(mz.T(0.95, 0.5, 0.55))                                                    # the trolley's corner
    for z in (0.0, 0.2, 0.4):
        m.box((0.6, 0.02, 0.02), at=(0.25, 0, z), rot=(0, 0, 30), mat='chrome')
    for x in (0.0, 0.25, 0.5):
        m.cyl(0.012, 0.45, at=(x * 0.87, x * 0.5, 0.2), mat='chrome', seg=4)
    m.cyl(0.06, 0.04, at=(0.45, 0.26, -0.3), rot=(90, 0, 30), mat='rubber', seg=8)
    m.pop()
    m.tube([(-0.6, 0.6, 1.0), (-0.9, 0.75, 1.35), (-1.0, 0.7, 1.7)], 0.06, mat='rt_cream', seg=6)    # the arm
    m.ball(0.08, at=(-1.02, 0.7, 1.75), mat='rt_cream', seg=6)
    m.box((0.12, 0.28, 0.1), at=(0.55, -0.6, 1.25), rot=(20, 30, 10), mat='rt_red', bevel=0.03)        # the shoe
    m.bone = 'top'
    m.ball(0.65, at=(-0.1, 0.25, 1.5), mat='rt_pink', seg=12, scale=(1.0, 0.9, 0.75))
    ob = m.to_object()
    r = Rig('rt_vore_rig')
    r.bone('body', (0, 0.05, 0.0), (0, 0.05, 1.2))
    r.bone('top', (-0.1, 0.25, 1.2), (-0.1, 0.25, 1.95), 'body')
    r.build(ob)
    _vore_clips(r)
    return ob, r


def _vore_clips(r):
    wob = lambda L, a: {'body': cyc(L, 12, lambda p: (Z3, Z3, (1 + a * sn(p), 1 + a * sn(p, 0.25), 1 - a * sn(p)))),
                        'top': cyc(L, 12, lambda p: ((4 * sn(p, 0.3), 0, 6 * sn(p)), Z3, (1 + a * sn(p, 0.5), 1, 1 - a * sn(p, 0.5))))}
    r.clip('idle-loop', 2.4, wob(2.4, 0.05))                                          # wobbling
    slide = wob(1.4, 0.08)
    slide['body'] = cyc(1.4, 12, lambda p: ((-4, 0, 0), (0, -0.04 * sn(p), 0), (1 - 0.05 * sn(p), 1 + 0.1 * sn(p), 1 - 0.05 * sn(p))))
    r.clip('walk-loop', 1.4, slide)
    r.clip('attack', 0.9, {'top': K((0, Z3, Z3, (1, 1, 1)), (0.45, (12, 0, 0), (0, 0.1, -0.1), (1.15, 1.1, 0.8)),
                                    (0.6, (-25, 0, 0), (0, -0.3, 0.1), (0.9, 1.3, 1.1)), (0.9, Z3, Z3, (1, 1, 1)))})       # spit
    r.clip('grapple', 1.4, {'body': K((0, Z3, Z3, (1, 1, 1)), (0.5, (-8, 0, 0), (0, -0.4, 0), (1.15, 1.3, 1.1)),
                                      (1.4, (-6, 0, 0), (0, -0.35, 0), (1.12, 1.25, 1.12))),                                 # engulf
                            'top': K((0, Z3), (0.5, (-30, 0, 0)), (1.4, (-25, 0, 0)))})
    r.clip('split', 1.0, {'body': K((0, Z3, Z3, (1, 1, 1)), (0.5, Z3, Z3, (1.4, 0.8, 0.7)), (1.0, Z3, Z3, (1, 1, 1)))})
    r.clip('hurt', 0.35, {'body': K((0, Z3, Z3, (1, 1, 1)), (0.1, Z3, Z3, (1.1, 1.1, 0.85)), (0.35, Z3, Z3, (1, 1, 1)))})
    r.clip('die', 2.0, {'body': K((0, Z3, Z3, (1, 1, 1)), (1.0, Z3, Z3, (1.3, 1.3, 0.5)), (2.0, Z3, Z3, (1.6, 1.6, 0.12))),     # melting
                        'top': K((0, Z3, Z3, (1, 1, 1)), (1.0, Z3, (0, 0, -0.5), (1.2, 1.2, 0.4)), (2.0, Z3, (0, 0, -0.8), (1.4, 1.4, 0.1)))})


# ---------------------------------------------------------------- the Charge Leech
def charge_leech():
    """A Charge Leech from the touch tank: half a metre of dark navy eel with lit cyan bands down its back, a round
    sucker of a mouth with copper teeth, and a tail like a plug's prongs. It latches on to whatever holds a charge."""
    mats()
    m = Mesh('rt_leech')
    pts = [(0, -0.26, 0.07), (0, -0.1, 0.07), (0, 0.06, 0.06), (0, 0.22, 0.05)]
    m.tube(pts, lambda t: 0.06 - 0.03 * t, mat='rt_navy', seg=6, bones=['seg1', 'seg2', 'seg3'])
    for k, y in enumerate((-0.12, 0.0, 0.12)):
        m.bone = 'seg%d' % (k + 1)
        m.box((0.05, 0.025, 0.01), at=(0, y, 0.125 - 0.008 * k), mat='glow_cyan')
    m.bone = 'seg3'
    for s in (-1, 1):
        m.box((0.008, 0.06, 0.012), at=(s * 0.012, 0.27, 0.05), mat='copper')
    m.bone = 'head'
    m.cyl(0.065, 0.05, at=(0, -0.3, 0.07), rot=(90, 0, 0), mat='rt_navy', seg=8)
    m.cyl(0.045, 0.02, at=(0, -0.326, 0.07), rot=(90, 0, 0), mat='rt_flesh_pk', seg=8)
    for k in range(6):
        a = 2 * math.pi * k / 6
        m.box((0.008, 0.012, 0.008), at=(0.035 * math.cos(a), -0.335, 0.07 + 0.035 * math.sin(a)), mat='copper')
    ob = m.to_object()
    r = Rig('rt_leech_rig')
    r.bone('seg1', (0, -0.26, 0.07), (0, -0.1, 0.07))
    r.bone('seg2', (0, -0.1, 0.07), (0, 0.06, 0.06), 'seg1')
    r.bone('seg3', (0, 0.06, 0.06), (0, 0.3, 0.05), 'seg2')
    r.bone('head', (0, -0.26, 0.07), (0, -0.34, 0.07), 'seg1')
    r.build(ob)
    wave = lambda L, a: {'seg%d' % (i + 1): cyc(L, 8, lambda p, i=i: (0, 0, a * sn(p, -0.2 * i))) for i in range(3)}
    r.clip('idle-loop', 2.0, wave(2.0, 8))
    r.clip('walk-loop', 0.6, wave(0.6, 24))
    r.clip('swim-loop', 0.8, wave(0.8, 30))
    latch = {'seg1': K((0, Z3, Z3), (0.15, (-25, 0, 0), (0, 0.04, 0)), (0.3, (10, 0, 0), (0, -0.12, 0)), (0.6, Z3, Z3)),
             'head': K((0, Z3, Z3, (1, 1, 1)), (0.3, (0, 0, 0), Z3, (1.3, 1.3, 1)), (0.6, Z3, Z3, (1, 1, 1)))}
    r.clip('attack', 0.6, latch)
    r.clip('hurt', 0.3, {'seg2': K((0, Z3), (0.1, (0, 0, 30)), (0.3, Z3))})
    r.clip('die', 0.8, {'seg1': K((0, Z3), (0.8, (0, 0, 60))), 'seg2': K((0, Z3), (0.8, (0, 0, 60))), 'seg3': K((0, Z3), (0.8, (0, 0, 50)))})
    return ob, r


# ---------------------------------------------------------------- the Window Shopper
def window_shopper():
    """A Window Shopper: a sheet of pale, nearly clear flesh 1.3 m long that lies flat on glass and flows over what it
    catches, a fringe round its edge and two dark spots for eyes at the front. It is all but invisible (its def's
    `cloak`); seen at all, it is a ripple."""
    mats()
    m = Mesh('rt_window_shopper')
    parts = (('front', -0.42, 0.5), ('body', 0.0, 0.56), ('back', 0.42, 0.44))
    for n, y, w in parts:
        m.bone = n
        m.ball(w, at=(0, y, 0.04), mat='rt_skyglass', seg=10, scale=(1.0, 0.36 / w, 0.06))
        for s in (-1, 1):
            m.ball(0.05, at=(s * w * 0.92, y, 0.03), mat='rt_silk', seg=6, scale=(1, 3.5, 0.3))     # its fringe
    m.bone = 'front'
    for s in (-1, 1):
        m.ball(0.035, at=(s * 0.12, -0.6, 0.06), mat='rt_lacquer', seg=6)
    m.bone = 'body'
    for k in range(3):
        m.box((0.6, 0.012, 0.005), at=(0, -0.1 + 0.1 * k, 0.075), mat='rt_silk')                     # its veins
    ob = m.to_object()
    r = Rig('rt_window_shopper_rig')
    r.bone('body', (0, 0.2, 0.04), (0, -0.2, 0.04))
    r.bone('front', (0, -0.2, 0.04), (0, -0.7, 0.04), 'body')
    r.bone('back', (0, 0.2, 0.04), (0, 0.7, 0.04), 'body')
    r.build(ob)
    flow = lambda L, a: {'front': cyc(L, 8, lambda p: (a * sn(p), 0, 0)), 'back': cyc(L, 8, lambda p: (-a * sn(p, 0.4), 0, 0)),
                         'body': cyc(L, 8, lambda p: (Z3, Z3, (1 + 0.04 * sn(p * 2), 1, 1)))}
    r.clip('idle-loop', 3.0, flow(3.0, 3))                                            # lying still, breathing
    r.clip('walk-loop', 0.9, flow(0.9, 12))                                           # flowing
    smother = {'front': K((0, Z3, Z3), (0.3, (-50, 0, 0), (0, 0, 0.4)), (0.6, (40, 0, 0), (0, -0.3, 0.6)), (1.4, (45, 0, 0), (0, -0.3, 0.6))),
               'body': K((0, Z3, Z3), (0.3, (-20, 0, 0), (0, 0, 0.3)), (0.6, (-30, 0, 0), (0, -0.2, 0.9)), (1.4, (-30, 0, 0), (0, -0.2, 0.9))),
               'back': K((0, Z3), (0.6, (40, 0, 0)), (1.4, (40, 0, 0)))}
    r.clip('grapple', 1.4, smother)
    r.clip('attack', 1.4, smother)
    r.clip('hurt', 0.3, {'body': K((0, Z3, Z3, (1, 1, 1)), (0.1, Z3, Z3, (0.85, 0.9, 1)), (0.3, Z3, Z3, (1, 1, 1)))})
    r.clip('die', 1.0, {'body': K((0, Z3, Z3, (1, 1, 1)), (1.0, Z3, Z3, (0.5, 0.6, 1))),
                        'front': K((0, Z3), (1.0, (-30, 0, 0))), 'back': K((0, Z3), (1.0, (30, 0, 0)))})
    return ob, r


# ---------------------------------------------------------------- the Handrail Lamprey
def lamprey():
    """A Handrail Lamprey: three metres of black rubber, flat on top and rounded beneath like the handrail it lies on,
    until one end opens into a round pink mouth ringed with pale teeth. It lies along an escalator's rail, grabs and
    drags."""
    mats()
    m = Mesh('rt_lamprey')
    n = 6
    pts = [(0, -1.5 + 3.0 * i / n, 0.07) for i in range(n + 1)]
    names = ['seg%d' % (i + 1) for i in range(n)]
    m.tube(pts, lambda t: 0.075 if t > 0.05 else 0.09, mat='rubber', seg=8, bones=names)
    for i in range(n):                                                               # the rail's flat top: a strip along it
        m.bone = names[i]
        m.box((0.1, 3.0 / n - 0.02, 0.012), at=(0, -1.5 + 3.0 * (i + 0.5) / n, 0.145), mat='rt_lacquer')
    m.bone = 'mouth'
    m.cyl(0.1, 0.06, at=(0, -1.53, 0.08), rot=(90, 0, 0), mat='rubber', seg=12)
    m.cyl(0.075, 0.02, at=(0, -1.565, 0.08), rot=(90, 0, 0), mat='rt_flesh_pk', seg=12)
    for k in range(10):
        a = 2 * math.pi * k / 10
        m.cyl(0.01, 0.03, at=(0.06 * math.cos(a), -1.575, 0.08 + 0.06 * math.sin(a)), rot=(90, 0, 0), r2=0.002, mat='rt_paper', seg=4)
    ob = m.to_object()
    r = Rig('rt_lamprey_rig')
    for i in range(n):
        r.bone(names[i], pts[i], pts[i + 1], names[i - 1] if i else None)
    r.bone('mouth', (0, -1.5, 0.08), (0, -1.6, 0.08), 'seg1')
    r.build(ob)
    _lamprey_clips(r, names)
    return ob, r


def _lamprey_clips(r, names):
    wave = lambda L, a, up=0.0: {nm: cyc(L, 8, lambda p, i=i: (up * (i == 0), 0, a * sn(p, -0.18 * i))) for i, nm in enumerate(names)}
    r.clip('idle-loop', 4.0, wave(4.0, 1.5))                                          # lying along the rail
    r.clip('walk-loop', 0.8, wave(0.8, 18))
    grab = {names[0]: K((0, Z3), (0.25, (-35, 0, 0)), (0.4, (15, 0, 0)), (1.2, (10, 0, 0))),
            names[1]: K((0, Z3), (0.25, (-15, 0, 0)), (0.4, (8, 0, 0)), (1.2, (6, 0, 0))),
            'mouth': K((0, Z3, Z3, (1, 1, 1)), (0.3, Z3, Z3, (1.4, 1.4, 1)), (1.2, Z3, Z3, (1.2, 1.2, 1)))}
    for i, nm in enumerate(names[2:]):                                               # and it drags back along itself
        grab[nm] = K((0, Z3), (0.4, (0, 0, 0)), (0.8, (0, 0, 14 * (-1) ** i)), (1.2, (0, 0, -10 * (-1) ** i)))
    r.clip('grapple', 1.2, grab)
    r.clip('attack', 1.2, grab)
    r.clip('hurt', 0.3, {names[2]: K((0, Z3), (0.1, (0, 0, 25)), (0.3, Z3))})
    die = {nm: K((0, Z3), (1.2, (0, 0, 28 * (1 if i % 2 else -1)))) for i, nm in enumerate(names)}
    r.clip('die', 1.2, die)


ACTORS_ROBOTORIUM_GALLERY = {'rt_vore': vore, 'rt_leech': charge_leech, 'rt_window_shopper': window_shopper,
                             'rt_lamprey': lamprey}
