"""robotorium_b_east.py - what stands in Concourse B's east half (robotorium_b.py lays it out; the area spec's sections
5 to 11): checkpoint 2, the Decanter floor (the Decanter and its queue, Button among them, the Princess at the back
door, two squads), the Atrium (the unfinished Eggernaut, its scaffold and the Brain Cradle on it), the boudoir and the
Overseer's office, the yard (egg-crate barricades, the Overseer, the squads, the Decanted), Rise & Grind (its belts
toward the grindstones), the Re-Alignment Desk, the Hall of Meat over them with its Overlook, the Dance Studio (the
Safety Dance: shock plates lit in a wave, the mirror-ball turret, twelve Dancers), the DJ's back office, and the way on.
Band 3.
"""
from robotorium_kit import W, msg, fx, ENAMEL, CYAN, RED, PINK, STENCIL, NAVY_PLATE, RED_PLATE
import robotorium_b_talk as T
import robotorium_b_west as west

UP = dict(floor=1)
sign = west.sign


def w(key):
    return W(key, 'b')


def place(F):
    west.checkpoint(F, 37, 'checkpoint')
    decanter(F)
    atrium(F)
    office(F)
    yard(F)
    gym(F)
    desk(F)
    hall(F)
    studio(F)


def squad(F, cells, tag, **kw):
    for at in cells:
        F.actor('rt_eggbot_b', at, tag=tag, **kw)


# ---------------------------------------------------------------- B5 the Decanter floor
def decanter(F):
    F.actor('rt_decanter', (38, 5), tag='decanter', face='s')
    F.T.add({"maker": ["rt_decanted"], "at": [38, 7], "every": 180, "max": 8, "off": "rt_b_decanter",
             "say": w('maker.decanted')})
    for k, x in enumerate((36, 37, 41, 42)):             # the cradle queue: four Virtuous, Button among them
        if k == 0:
            F.actor('rt_button', (x, 8), off_duty=True, still=True, face='n', tag='button', talk=T.button())
        else:
            F.actor('rt_virtuous', (x, 8), off_duty=True, still=True, face='n', tag='decanter_queue')
    F.actor('rt_egg_princess', (40, 3), off_duty=True, still=True, face='s', tag='princess', faction='eggs')
    F.put('rt_door_lock', (41, 1), 's', tag='grille', use=T.princess_grille())
    squad(F, ((37, 4), (41, 4), (37, 6), (41, 6), (36, 4), (42, 6)), 'decanter_squad', asleep=True)
    F.put('bk_crates', (39, 9), None, face='s', tag='front_barricade', hp=300, blocks=True)
    F.put('lt_box_mp', (42, 3), 'n', tag='power_banks',
          use=dict(type='cache', prompt=w('prompt.banks'), text=w('text.banks'), loot=[dict(item='cells')] * 4))
    F.put('typewriter_desk', (36, 3), 'n', tag='plans', use=T.reading('plans', 'plans'))
    sign(F, 'decanter', (38, 3), 's', 22, 3.3, list(PINK))


# ---------------------------------------------------------------- B5 the Atrium: the Eggernaut and its Brain Cradle
def atrium(F):
    F.actor('rt_eggernaut', (50, 5), tag='eggernaut', face='s')
    F.actor('rt_cradle', (50, 5), tag='cradle', face='s', rides={"tag": "eggernaut", "at": [0, 5.4, -0.3]})
    F.put('lt_box_mp', (46, 5), 'n', tag='scaffold_pack', holds=['find:weapon'], **UP)
    squad(F, ((45, 8), (47, 8), (50, 8), (51, 7), (45, 4), (51, 4)), 'atrium_squad', asleep=True)
    F.put('rt_wreck_glass', (47, 10), None, face='s', solid=False)
    sign(F, 'atrium', (44, 8), 'e', 22, 2.8, ENAMEL, plate=NAVY_PLATE)


# ---------------------------------------------------------------- the boudoir, the Overseer's office
def office(F):
    F.put('rt_shop_mirror', (55, 3), 'n')
    F.put('rt_shop_plinths', (54, 5), None, face='s')
    F.actor('rt_decanted', (55, 4), tag='boudoir', asleep=True)
    F.put('lt_box_ht', (56, 9), 's', tag='safe', use=T.overseer_safe())
    F.put('typewriter_desk', (56, 7), 'e')
    sign(F, 'overseer', (56, 8), 'w', 20, 3.0, ENAMEL, plate=NAVY_PLATE)


# ---------------------------------------------------------------- the yard: barricades, the Overseer, the squads
BARRICADES = ((46, 12), (46, 13), (46, 15), (49, 13), (49, 14), (52, 12), (52, 15), (55, 13), (55, 16), (58, 12))


def yard(F):
    for at in BARRICADES:
        F.put('bk_crates', at, None, face='e', tag='barricade')
    F.actor('rt_overseer', (53, 14), tag='overseer', patrol={"route": [[47, 14], [57, 14]], "pause": 3.0},
            hail=T.overseer_hail())
    squad(F, ((48, 12), (48, 15), (51, 13), (54, 12), (57, 15), (59, 13)), 'yard_squad')
    for at in ((47, 16), (50, 11), (53, 16), (56, 11)):
        F.actor('rt_decanted', at, tag='yard_decanted')
    squad(F, ((14, 13), (15, 14), (16, 12), (17, 15), (18, 13), (19, 14)), 'promenade_squad',
          patrol={"route": [[13, 12], [40, 12]], "pause": 4.0}, hail=T.filing_hail('promenade_squad'))
    sign(F, 'yard', (58, 11), 's', 26, 3.2, list(RED))


# ---------------------------------------------------------------- B6 Rise & Grind
def gym(F):
    for y in range(20, 24):
        for x in range(31, 39):
            F.T.add({"belt": "E", "at": [x, y], "speed": 3.0, "tag": "gym_belt", "off": "rt_b_gym_off"})
        F.trap('crusher', (39, y), period=1.2, damage=30, warn=0.6, tag='grind')
    F.put('aw_lever', (29, 19), 'w', tag='gym_switch', use=T.gym_switch())
    F.put('lt_box_mp', (30, 25), 's', tag='gym_lockers',
          use=dict(type='cache', prompt=w('prompt.lockers'), text=w('text.lockers'),
                   loot=[dict(item='rt_volt_cola')] * 3))
    for at in ((30, 22), (40, 25)):
        F.put('weight_bench', at, None, face='e')
    squad(F, ((31, 19), (35, 19), (38, 25), (33, 25), (36, 24), (30, 24)), 'gym_squad', asleep=True)
    sign(F, 'gym', (35, 25), 'n', 24, 3.2, list(RED))


# ---------------------------------------------------------------- the Re-Alignment Desk
def desk(F):
    F.put('lt_box_ht', (46, 25), 's', tag='bins',
          use=dict(type='cache', prompt=w('prompt.bins'), text=w('text.bins'),
                   loot=[dict(item='shells'), dict(item='shells'), dict(item='rockets')]))
    F.put('ex_desk', (42, 20), 'w')
    for at in ((43, 21), (45, 21), (43, 23), (45, 23)):
        F.actor('rt_reedu', at, asleep=True, faction='compliance', tag='desk_ward', home=True)
    F.actor('rt_enforcer', (44, 24), faction='compliance', tag='desk_ward', face='n', home=True)
    F.T.add({"maker": ["rt_reedu"], "at": [43, 19], "every": 20, "when": "rt_b_lockdown", "off": "rt_b_calm",
             "max": 6, "say": w('maker.drone')})
    sign(F, 'desk', (42, 19), 'e', 22, 3.0, ENAMEL, plate=NAVY_PLATE)


# ---------------------------------------------------------------- the Hall of Meat (storey 1): the Overlook
def hall(F):
    F.put('rt_shop_case', (33, 21), None, face='s', tag='relics',
          use=dict(type='cache', prompt=w('prompt.relics'), text=w('text.relics'),
                   loot=[dict(item='ch_watch'), dict(item='rt_gem')]), **UP)
    for at in ((30, 19), (36, 23), (40, 20)):
        F.put('rt_mannequin_stylish', at, None, face='s', **UP)
    F.put('typewriter_desk', (37, 25), 's', tag='curator', use=T.reading('curator', 'curator'), **UP)
    sign(F, 'overlook', (41, 18), 's', 20, 3.3, ENAMEL, plate=NAVY_PLATE, **UP)
    sign(F, 'posts', (29, 23), 'e', 20, 2.6, ENAMEL, **UP)
    for at in ((32, 24), (44, 22)):
        F.actor('rt_decanted', at, tag='hall', **UP)


# ---------------------------------------------------------------- B8 the Dance Studio: the Safety Dance
ROUTINE = [{"kind": "wave", "width": 4, "advance": 0.5, "beats": 36},           # east, a plate every two beats
           {"kind": "wave", "width": 3, "advance": 0.5, "along": "y", "beats": 24},  # down the floor
           {"kind": "checker", "every": 2, "beats": 16},                          # every other plate, swapping
           {"kind": "wave", "width": 4, "advance": -0.5, "beats": 36}]           # and back west


def studio(F):
    F.T.add({"rhythm_floor": "studio", "at": [50, 20], "size": [9, 6], "beat": 0.6, "song": 90, "still": 1.0,
           "routine": ROUTINE, "lit": [1.0, 0.28, 0.78], "dark": [0.06, 0.04, 0.09],
           "sounds": {"beat": "rt_kick", "bar": "rt_clap"}, "bar": 4}, 0, tag='dance_floor')
    F.actor('rt_dance_turret', (54, 22), tag='dance_turret')      # it fires only at the out of step (its "watches")
    for k, at in enumerate(((49, 19), (49, 21), (49, 23), (49, 25), (59, 19), (59, 21), (59, 23), (59, 24),
                            (52, 19), (56, 19), (52, 26), (56, 26))):
        F.actor('rt_dancer_b', at, tag='dancers', keeps_step={"floor": "studio", "grudge": 6})
    F.put('rt_mannequin_stylish', (53, 23), None, face='s', tag='riddled')
    for x in (50, 53, 56):                               # the bleachers, cover from the turret
        F.put('mp_bench', (x, 27), 's')
    F.put('bk_console', (60, 18), 'n', tag='dj_booth',
          use=dict(type='cache', prompt=w('prompt.crate'), text=w('text.crate'), loot=[dict(item='ch_trophy_cup')]))
    F.put('ag_kiosk', (59, 24), 's', tag='dj_keypad', use=T.dj_keypad())
    F.put('aw_lever', (61, 26), 'e', tag='dj_switch', use=T.dj_switch())
    F.put('lt_box_mp', (59, 27), 's', tag='spinner',
          use=dict(type='cache', prompt=w('prompt.spinner'), text=w('text.spinner'), loot=[dict(item='statuette')]))
    F.put('shutter_roller', (63, 23), 'e', along=2.0, tag='way_on', use=T.way_on())
    sign(F, 'studio', (55, 16), 'n', 24, 3.4, list(PINK), over=True)
    sign(F, 'dancers', (48, 21), 'e', 22, 3.4, list(CYAN))
    sign(F, 'lz3', (63, 22), 's', 20, 3.0, ENAMEL, plate=NAVY_PLATE)
    for at in ((46, 27), (2, 27)):
        F.actor('rt_reedu', at, faction='compliance', tag='promenade_drones', patrol={"route": [[3, 27], [46, 27]]})
