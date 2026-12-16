"""robotorium_b_west.py - what stands in Concourse B's west half (robotorium_b.py lays it out; the area spec's section
5, its rooms table, and sections 6 to 11): the airlock and the waiting line, checkpoint 1, the north corridor with the
Spa's breaker, Qualia Incorporated (the Installer, the stockroom, the display case and its sapphire, the Window
Shopper on the glass), the Electric Sheep Dispensary, the Re-enforcement Spa and Compliance's Observation Deck over it,
the Creatorium (the Virtuous camp, Sorry, the slop-o-meter) and Chez Volt over it, the Gross-Out Gallery, and the
Qualia Court under the dome. Band 2.
"""
from robotorium_kit import W, msg, fx, ENAMEL, CYAN, RED, PINK, STENCIL, NAVY_PLATE, RED_PLATE
import robotorium_b_talk as T

UP = dict(floor=1)


def w(key):
    return W(key, 'b')


def sign(F, key, at, face, size=26, y=3.1, color=ENAMEL, **kw):
    return F.T.sign(w('sign.' + key), list(at), face, size, y, list(color), **kw)


def place(F):
    airlock(F)
    checkpoint(F, 12, 'checkpoint')
    corridor(F)
    qualia(F)
    sheep(F)
    spa(F)
    deck(F)
    creatorium(F)
    chez_volt(F)
    gallery(F)
    court(F)


# ---------------------------------------------------------------- the airlock, the waiting line
def airlock(F):
    F.T.add({"start": True, "at": [2, 13], "face": "e"})
    F.T.add({"start": "airlock", "at": [2, 14], "face": "e"})
    F.put('shutter_blast', (1, 13), 'w', along=2.0, tag='airlock', use=T.back_to_lz2())
    sign(F, 'airlock', (1, 12), 'e', 22, 3.3, CYAN)
    for x in (4, 5, 6, 7):                               # the waiting line behind its rope
        F.actor('rt_virtuous', (x, 15), off_duty=True, still=True, face='n', tag='queue')
    for x in (3, 8):
        F.put('rt_shop_queue', (x, 15), None, face='e')
    sign(F, 'queue', (1, 16), 'e', 24, 2.4, STENCIL, painted=True)
    F.actor('rt_window_shopper', (9, 11), tag='window_shopper')                 # on Qualia's glass beside the queue
    for k, at in enumerate(((10, 12), (10, 15))):
        F.actor('rt_reedu', at, faction='compliance', tag='promenade_drones', home=True)


def checkpoint(F, x, tag):
    """A checkpoint: scanner arches across the Promenade, and a monitor on each."""
    for y in range(11, 17):
        F.put('arch_security', (x, y), None, face='e', tag=tag + '_arch', walk=T.checkpoint_walk())


# ---------------------------------------------------------------- the north corridor
def corridor(F):
    F.put('rt_breakers', (30, 1), 'n', tag='spa_breaker', use=T.spa_breaker())
    F.put('rt_wreck_trolley', (14, 1), None, face='e', tag='cart',
          use=dict(type='cache', prompt=w('prompt.cart'), text=w('text.cart'), loot=[dict(item='shells')]))
    F.put('rt_rubble_crags', (42, 1), None, face='w', solid=False)
    sign(F, 'corridor', (3, 1), 's', 22, 3.0, ENAMEL, plate=NAVY_PLATE)
    for x in (20, 36):
        F.actor('rt_reedu', (x, 1), faction='compliance', tag='promenade_drones', patrol={"route": [[3, 1], [42, 1]]})


# ---------------------------------------------------------------- B1 Qualia Incorporated
def qualia(F):
    F.put('bk_console', (9, 3), 'n', tag='installer', screen=w('sign.installer'), use=T.installer())
    F.put('rt_shop_wall_bay', (3, 4), 'w', tag='qualia_stock',
          use=dict(type='cache', prompt=w('prompt.stock'), text=w('text.stock'),
                   loot=[dict(item='rt_qualia_blank')] * 6))
    F.put('rt_shop_case', (6, 6), None, face='s', tag='qualia_case',
          use=dict(type='cache', prompt=w('prompt.case'), text=w('text.case'),
                   loot=[dict(item='statuette'), dict(item='rt_gem')]))
    F.put('signals_desk', (13, 4), 'e', tag='report',
          use=T.reading('report', 'report'))
    for at in ((4, 8), (11, 8)):
        F.put('rt_shop_plinths', at, None, face='s')
    F.T.add({"set": "ln_view", "at": [10, 7], "face": "s", "scheme": "lagoon", "tag": "qualia_set"})
    sign(F, 'qualia', (7, 11), 's', 26, 3.4, list(PINK), over=True)
    sign(F, 'qualia_slogan', (13, 6), 'w', 24, 3.6, list(PINK))


# ---------------------------------------------------------------- B3 The Electric Sheep Dispensary
def sheep(F):
    for at in ((16, 4), (19, 4), (16, 8), (19, 8)):
        F.put('cu_sleep_pod', at, None, face='s')
    F.put('rt_shop_checkout', (18, 6), None, face='s', tag='pharmacy',
          use=dict(type='cache', prompt=w('prompt.pharmacy'), text=w('text.pharmacy'),
                   loot=[dict(item='rt_volt_cola'), dict(item='health')] + [dict(item='rt_sleep_cart')] * 4))
    for i, at in enumerate(((17, 5), (19, 7))):         # fed a sleep cartridge, one follows the player (ActorFollow)
        tag = 'sheep%d' % (i + 1)
        F.actor('rt_sheep', at, off_duty=True, tag=tag, talk=T.sheep_talk(tag))
    sign(F, 'sheep', (17, 11), 's', 24, 3.4, list(CYAN), over=True)


# ---------------------------------------------------------------- B4 The Re-enforcement Spa
def spa(F):
    for row in (4, 7):
        for x in range(24, 33, 2):
            F.put('restraint_chair', (x, row), None, face='s' if row == 4 else 'n', tag='recliner',
                  use=T.recliner())
    for k, x in enumerate((24, 26, 28, 30)):            # eight Virtuous strapped in, jolted till they align (of no side
        F.actor('rt_freed', (x, 4), asleep=True, still=True, face='s', tag='spa_virtuous', offset=[0, 0, 1.1],
                faction='virtuous')                     # till freed: their wards do not shoot them in their chairs)
        F.actor('rt_freed', (x + 2, 7), asleep=True, still=True, face='n', tag='spa_virtuous', offset=[0, 0, -1.1],
                faction='virtuous')
    for at in ((23, 5), (23, 6), (34, 5), (34, 6), (29, 5), (29, 6)):
        F.actor('rt_reedu', at, faction='compliance', tag='spa_ward', home=True)
    F.actor('rt_enforcer', (31, 6), faction='compliance', tag='spa_enforcer', face='s', home=True)
    F.put('lt_box_ht', (34, 3), 'n', tag='spa_locker', use=T.spa_locker())
    F.put('lt_box_mp', (34, 9), 's', tag='spa_evidence', holds=[])
    F.put('rt_shop_case', (22, 8), 'w', tag='spa_trophies',
          use=dict(type='cache', prompt=w('prompt.trophies'), text=w('text.trophies'),
                   loot=[dict(item='statuette'), dict(item='statuette')]))
    sign(F, 'spa', (27, 11), 's', 24, 3.4, ENAMEL, plate=NAVY_PLATE, over=True)
    sign(F, 'spa_dials', (25, 3), 's', 22, 3.4, list(CYAN))


# ---------------------------------------------------------------- Compliance's Observation Deck (storey 1)
def deck(F):
    F.put('bk_console', (28, 3), 'n', tag='monitor', screen=w('sign.monitor'), use=T.monitoring_desk(), **UP)
    F.put('typewriter_desk', (24, 3), 'n', tag='drawer',
          use=dict(type='cache', prompt=w('prompt.drawer'), text=w('text.drawer'), loot=[dict(item='rt_code_card')]),
          **UP)
    for x in (24, 26, 30, 32):
        F.actor('rt_reedu', (x, 8), asleep=True, faction='compliance', tag='deck_drones', home=True, **UP)
    sign(F, 'deck', (28, 9), 'n', 22, 3.0, list(CYAN), **UP)
    F.T.add({"maker": ["rt_reedu"], "at": [32, 6], "every": 20, "when": "rt_b_lockdown", "off": "rt_b_calm",
             "max": 6, "say": w('maker.drone')}, floor=1)


# ---------------------------------------------------------------- B2 The Creatorium, the Virtuous camp
def creatorium(F):
    for k, at in enumerate(((4, 24), (5, 24), (11, 24), (6, 22), (9, 22), (12, 21))):
        F.actor('rt_virtuous', at, off_duty=True, still=True, face='n', tag='camp')
    F.actor('rt_sorry', (8, 20), off_duty=True, still=True, face='n', tag='sorry', talk=T.sorry())
    F.put('bk_console', (11, 18), 'n', tag='slop', screen=w('sign.slop'), use=T.slop_o_meter())
    F.put('typewriter_desk', (2, 19), 'w', tag='minutes', use=T.reading('minutes', 'minutes'))
    for at in ((2, 23), (13, 23)):
        F.put('rt_shop_lightbox', at, 'w' if at[0] < 8 else 'e')
    sign(F, 'camp', (8, 25), 'n', 24, 2.6, STENCIL, painted=True)
    sign(F, 'creatorium', (7, 16), 'n', 24, 3.4, list(PINK), over=True)


# ---------------------------------------------------------------- Chez Volt (storey 1)
def chez_volt(F):
    F.actor('rt_sommelier', (10, 20), off_duty=True, still=True, face='w', tag='sommelier', talk=T.sommelier(), **UP)
    for at in ((5, 20), (7, 22), (11, 23)):
        F.T.add({"prop": "ln_table_bistro", "at": list(at), "face": "s", "scheme": "noir", "around": "ln_chair_shell",
                 "chairs": 3}, floor=1)
    F.put('lt_box_mp', (4, 25), 's', tag='cellar',
          use=dict(type='cache', prompt=w('prompt.cellar'), text=w('text.cellar'),
                   loot=[dict(item='cells')] * 3 + [dict(item='rt_gem')]), **UP)
    sign(F, 'volt', (7, 16), 'n', 26, 3.2, list(CYAN), over=True, **UP)


# ---------------------------------------------------------------- B7 The Gross-Out Gallery
def gallery(F):
    F.fluid(*[(x, y) for x in range(18, 22) for y in range(21, 25)])              # the slime pit
    F.fluid(*[(x, y) for x in range(24, 27) for y in range(19, 22)])              # the touch tank
    F.actor('rt_vore', (19, 22), asleep=True, tag='exhibits')
    F.actor('glorexx', (16, 25), asleep=True, tag='exhibits')
    for at in ((15, 21), (27, 24)):
        F.actor('rt_lamprey', at, asleep=True, tag='exhibits')
    for k in range(12):                                  # Charge Leeches in the touch tank's shallow water
        F.actor('rt_leech', (24 + k % 3, 19 + (k // 3) % 3), tag='leeches', offset=[-0.9 + 0.6 * (k % 4), 0, 0.5])
    for x in range(16, 27, 2):                       # the stasis tubes: shot open, what is in the Gallery wakes
        F.put('cu_sleep_pod', (x, 25), None, face='n', tag='tubes_shut', hp=80,
              on_break=[fx('wake', tag='exhibits'), fx('flag', name='rt_b_tube_broken')])
    F.put('bk_console', (16, 18), 'n', tag='keeper', screen=w('sign.keeper'), use=T.keeper_console())
    F.put('typewriter_desk', (15, 19), 'w', tag='keeper_log', use=T.reading('keeper_log', 'keeper_log'))
    F.item('rt_feed_bucket', (17, 19))
    sign(F, 'feeding', (15, 22), 'e', 24, 3.3, list(RED))
    sign(F, 'tank', (27, 20), 'w', 20, 3.0, ENAMEL, plate=NAVY_PLATE)
    sign(F, 'vore', (22, 25), 'n', 20, 2.2, ENAMEL, plate=RED_PLATE)


# ---------------------------------------------------------------- the Qualia Court
def court(F):
    F.put('gr_fountain_modern', (30, 13), None, face='s', tag='court_fountain')
    for at in ((24, 15), (36, 15)):
        F.put('rt_totem', at, None, face='n', use=T.reading('totem', 'totem'))
