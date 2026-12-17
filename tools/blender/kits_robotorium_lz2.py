"""kits_robotorium_lz2.py - Landing Zone 2's own pieces (the design doc's tab "4-5 Landing Zone 2 and Concourse B",
sections 4 and 14; Eric, 16 Dec: "let's build these challenging levels"). Phase 1 makes only what no stand-in can be:
  - the cocoon (`rt_cocoon`): the Gamma Chatterpillar's, hung from the Visitor Lounge's ceiling 8 m up over the dry
    fountain, a lumpy chitin husk wound in pale silk, strands up to the ceiling and down to the fountain's rim. It is
    shot or burned from the gallery or the floor (its box is up where it hangs, `solids`), and burns open with the Gamma
    still inside it (the level's `on_break`);
  - a key switch (`rt_key_switch`): Compliance's two-person rule, a waist-high brass post with a key in a lit collar
    and a handle each side, one set in the booth and one in the glass, 8 m apart;
  - a recycling well (`rt_recycler`; the playtest, 16 Dec): a high-technology well, one in each landing zone, where
    salvage is recycled for part of its worth (the prop's use `recycle`, engine/recycler.gd).
"""
import math
import random
from mz import Mesh, T, R
from cafe_parts import LAMP

MATS = {
    'rt_chitin': dict(color=(0.24, 0.2, 0.16), metal=0.25, rough=0.3, shader='worn', grime=0.4),
    'rt_silk': dict(color=(0.86, 0.84, 0.76), rough=0.9, shader='worn', grime=0.3),
}
TOPZ = 8.0                  # the lounge's ceiling, two storeys up


def cocoon():
    """A husk 3.2 m long hanging from 8 m to about 4.4 m, its middle at the cell's middle."""
    rng = random.Random('rt_cocoon')
    m = Mesh('rt_cocoon')
    bottom, top = 4.5, 7.4
    for k in range(9):                                   # the husk: lumps of chitin down its length, fattest low down
        t = k / 8.0
        z = bottom + 0.3 + t * (top - bottom - 0.6)
        r = 0.55 + 0.45 * math.sin(math.pi * (0.25 + 0.7 * (1 - t)))
        m.ball(r, at=(rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), z), seg=14, mat='rt_chitin',
               scale=(1.0 + rng.uniform(-0.1, 0.1), 0.9 + rng.uniform(-0.1, 0.1), 0.7), rot=(0, 0, rng.uniform(0, 90)))
    for k in range(7):                                   # silk wound round it
        z = bottom + 0.5 + k * 0.38
        r = 0.9 + 0.25 * math.sin(k)
        m.cyl(r, 0.07, at=(0, 0, z), rot=(rng.uniform(-14, 14), rng.uniform(-14, 14), 0), mat='rt_silk', seg=14)
    for k in range(8):                                   # strands up to the ceiling, spread over a few metres
        a = k * math.tau / 8 + rng.uniform(-0.2, 0.2)
        x0, y0 = math.cos(a) * 0.5, math.sin(a) * 0.5
        x1, y1 = math.cos(a) * rng.uniform(1.0, 2.6), math.sin(a) * rng.uniform(1.0, 2.6)
        m.tube([(x0, y0, top - 0.2), ((x0 + x1) / 2, (y0 + y1) / 2, top + 0.4), (x1, y1, TOPZ)], 0.03, mat='rt_silk',
               seg=4)
    for k in range(4):                                   # and a few down to the fountain's rim, drooping
        a = k * math.tau / 4 + 0.4
        x1, y1 = math.cos(a) * 2.2, math.sin(a) * 2.2
        m.tube([(math.cos(a) * 0.6, math.sin(a) * 0.6, bottom + 0.4), (x1 * 0.6, y1 * 0.6, 2.8), (x1, y1, 1.0)], 0.02,
               mat='rt_silk', seg=4)
    m.ball(0.22, at=(0.3, -0.6, 5.6), mat='rt_glow_pk', seg=10, scale=(1, 0.6, 1.4))        # something showing through
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='The Cocoon', blocks=False,
                                                    solids=[[0, 5.95, 0, 1.8, 3.0, 1.8]]))


def key_switch():
    """A brass post 1.1 m tall with the key in a lit collar on top and a handle each side; its front is -Y. The key is
    an object of its own, 'key', turned a quarter round when the switch is (the `open` effect: its `parts`): a lit bar
    standing upright that lies flat once turned, so the turn is seen across the room (Eric, 16 Dec: it "wasn't clear
    that they had")."""
    m = Mesh('rt_key_switch')
    m.cyl(0.22, 0.08, at=(0, 0, 0.04), mat='rt_steel', seg=16)
    m.cyl(0.09, 0.95, at=(0, 0, 0.5), mat='brass', seg=12)
    m.box((0.34, 0.26, 0.22), at=(0, 0, 1.0), mat='brass', bevel=0.03)
    m.cyl(0.08, 0.03, at=(0, -0.14, 1.02), rot=(90, 0, 0), mat='glow_cyan', seg=16)
    for x in (-0.24, 0.24):                                                   # the handles
        m.tube([(x * 0.7, 0, 0.92), (x, 0, 0.92), (x, 0, 1.12), (x * 0.7, 0, 1.12)], 0.02, mat='rt_steel', seg=6)
    k = Mesh('key')                                                           # the key in it: a lit bar standing upright,
    k.box((0.075, 0.035, 0.26), at=(0, -0.19, 1.02), mat='glow_amber')        # turned, it lies flat
    k.box((0.085, 0.02, 0.05), at=(0, -0.21, 1.02), mat='rt_steel')
    return dict(objects=[m.to_object(), k.to_object(origin=(0, -0.18, 1.02))],
                meta=dict(type='prop', name='Key Switch', blocks=False, solid=[0.5, 1.2, 0.4], time=0.3,
                          parts={'key': dict(rot_axis=(0, 1, 0), rot_deg=90)}))      # about the key's length: clockwise, seen from the front


def recycler():
    """A recycling well for the landing zones (the playtest, 16 Dec: "a high technology well"): a white ring 2.1 m across
    on an octagonal step, chrome at its lip and a lit band round it; inside, a dark shaft with a glowing core and rings
    of light, a glass column of light rising out of it through three hoops of light, under an emitter hung from a
    crossbeam on two pylons; a lectern with a screen and a chute in front. Its front is -Y."""
    m = Mesh('rt_recycler')
    m.cyl(1.25, 0.12, at=(0, 0, 0.06), mat='rt_steel', seg=8)                   # the step
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        m.box((0.5, 0.06, 0.02), at=(1.1 * math.cos(a), 1.1 * math.sin(a), 0.125), rot=(0, 0, math.degrees(a) + 90), mat='hazard')
    m.lathe([(0.84, 0.16), (0.86, 0.88), (0.98, 0.92), (1.06, 0.86), (1.04, 0.14)], mat='rt_sc_everything_body', seg=24)
    m.ring(0.99, 0.045, at=(0, 0, 0.92), mat='chrome', seg=24, tseg=5)          # its lip
    m.ring(1.06, 0.03, at=(0, 0, 0.55), mat='glow_cyan', seg=24, tseg=4)        # the band of light round it
    m.cyl(0.84, 0.04, at=(0, 0, 0.18), mat='rt_lacquer', seg=24)                # the shaft's dark floor
    m.cyl(0.42, 0.02, at=(0, 0, 0.21), mat='glow_cyan', seg=20)                 # its core
    for r in (0.56, 0.7):
        m.ring(r, 0.015, at=(0, 0, 0.22), mat='glow_cyan', seg=24, tseg=3)
    for k in range(6):                                                         # the vanes of the shredder down in it
        a = 60 * k
        m.box((0.36, 0.04, 0.12), at=(0.62 * math.cos(math.radians(a)), 0.62 * math.sin(math.radians(a)), 0.3),
              rot=(25, 0, a + 90), mat='chrome')
    m.cyl(0.22, 2.0, at=(0, 0, 1.2), mat='glass', seg=16)                       # the column of light
    m.cyl(0.05, 2.0, at=(0, 0, 1.2), mat='glow_cyan', seg=8)
    hoops = Mesh('hoops')                                                      # hoops of light, turning slowly
    for z, r, tilt in ((1.25, 0.55, 6), (1.65, 0.46, -5), (2.05, 0.37, 4)):
        hoops.ring(r, 0.014, at=(0, 0, z), rot=(tilt, tilt / 2, 0), mat='glow_cyan', seg=24, tseg=3)
    for x in (-1.0, 1.0):                                                      # the pylons and their beam
        m.box((0.14, 0.2, 1.8), at=(x, 0, 1.75), mat='rt_sc_everything_body', bevel=0.03)
        m.box((0.16, 0.22, 0.06), at=(x, 0, 1.2), mat='glow_cyan')
    m.box((2.2, 0.22, 0.16), at=(0, 0, 2.66), mat='rt_steel', bevel=0.03)
    m.cyl(0.26, 0.22, at=(0, 0, 2.47), mat='chrome', seg=16)                    # the emitter, looking down
    m.cyl(0.2, 0.03, at=(0, 0, 2.35), mat='glow_cyan', seg=16)
    m.cyl(0.06, 0.95, at=(0, -1.28, 0.6), mat='rt_steel', seg=8)                # the lectern
    m.box((0.62, 0.14, 0.42), at=(0, -1.3, 1.12), rot=(-28, 0, 0), mat='rt_sc_everything_body', bevel=0.02)
    m.box((0.52, 0.02, 0.32), at=(0, -1.37, 1.15), rot=(-28, 0, 0), mat='screen')
    m.box((0.4, 0.16, 0.08), at=(0, -1.22, 0.86), mat='rt_lacquer')            # the chute
    m.box((0.44, 0.02, 0.03), at=(0, -1.3, 0.92), mat='glow_cyan')
    objs = [m.to_object(), hoops.to_object(origin=(0, 0, 0))]
    objs[1].name = 'hoops'
    return dict(objects=objs, meta=dict(type='prop', name='Recycling Well', blocks=True, solid=[2.4, 1.0, 2.4],
                                        spin={'hoops': 24}, light=LAMP((0, 0, 1.6), (0.5, 0.95, 1.0), 1.1, 7.0)))


PROPS = {'rt_cocoon': cocoon, 'rt_key_switch': key_switch, 'rt_recycler': recycler}
