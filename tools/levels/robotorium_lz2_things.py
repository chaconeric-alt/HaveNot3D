"""robotorium_lz2_things.py - what stands in Landing Zone 2 (robotorium_lz2.py lays it out; the area spec's section 4,
its rooms table, and sections 6 to 11): the ways in, the Visitor Lounge (the dry fountain and the Gamma's cocoon over
it, the kiosks, the planters with roaches asleep in them, the dead till with Receipt Worms in it, the three floor vents),
Lift Lobby 2 and Alastair's car, the machine room, Quarantine Control (the booth, the key switches, the chamber and the
airlock), the Quarantine Strip beyond the glass, the Compliance office and the Quarantine Cell, the first-aid room, and
upstairs the gallery and the smoking balcony. The monsters of the Long Ride are tagged `ride`: the last of them dying
after the car is up lets Alastair open his doors.
"""
from robotorium_kit import W, msg, fx, ENAMEL, CYAN, RED, PINK, STENCIL, NAVY_PLATE, RED_PLATE, YELLOW_PLATE
from asylum_kit import read
import robotorium_lz2_talk as T

KICK = W('kicker', 'lz2')
UP = dict(floor=1)


def w(key):
    return W(key, 'lz2')


def sign(F, key, at, face, size=26, y=3.1, color=ENAMEL, **kw):
    return F.T.sign(w('sign.' + key), list(at), face, size, y, list(color), **kw)


def cache(F, model, at, wall, key, loot, **kw):
    return F.put(model, at, wall, use=dict(type='cache', prompt=w('prompt.' + key), text=w('text.' + key),
                                          loot=[dict(item=i) for i in loot]), **kw)


def reading(F, model, at, wall, key, **kw):
    return F.put(model, at, wall, use=read(w('prompt.' + key), w(key + '.title'), w(key + '.text'), kicker=KICK), **kw)


def place(F):
    ways_in(F)
    lounge(F)
    lobby(F)
    machine_room(F)
    quarantine(F)
    strip(F)
    office(F)
    first_aid(F)
    upstairs(F)


# ---------------------------------------------------------------- the ways in from Concourse A
def ways_in(F):
    F.T.add({"start": True, "at": [2, 10], "face": "e"})
    F.T.add({"start": "a", "at": [2, 11], "face": "e"})
    F.put('shutter_blast', (1, 10), 'w', along=2.0, tag='fire_shutter', use=T.back_to_a())
    F.put('bk_console', (3, 8), 'n', tag='shutter_console', screen=w('sign.shutter'), use=T.shutter_console())
    sign(F, 'shutter_mon', (2, 8), 's', 20, 2.9, RED)
    cache(F, 'lt_box_mp', (1, 13), 'w', 'fire_cab', ['health'])
    reading(F, 'rt_wall_map', (3, 12), 'e', 'evac')
    F.T.add({"start": "staff", "at": [2, 3], "face": "e"}, floor=1)
    F.put('shutter_roller', (1, 3), 'w', tag='staff_door', use=T.staff_back(), **UP)
    sign(F, 'staff', (3, 2), 's', 20, 2.9, ENAMEL, plate=NAVY_PLATE, **UP)


# ---------------------------------------------------------------- the Visitor Lounge
def lounge(F):
    F.put('gr_fountain_classic', (10, 9), None, face='s', tag='fountain',
          use=read(w('prompt.fountain'), w('fountain.title'), w('fountain.text'), kicker=KICK))
    F.put('rt_cocoon', (10, 9), None, face='s', tag='cocoon', hp=90, solid=False,
          on_break=[fx('flag', name='rt_lz2_cocoon_burned')], loot=[{"item": "rt_gamma_plate"}])
    sign(F, 'fountain', (10, 4), 's', 24, 3.3, ENAMEL, plate=NAVY_PLATE)
    F.put('mp_kiosk', (6, 4), 's', tag='heavy_fuel', screen=w('sign.heavy_fuel'), use=T.heavy_fuel())
    F.put('mp_kiosk', (15, 4), 's', tag='coffee', screen=w('sign.coffee'), use=T.coffee())
    F.put('rt_shop_checkout_wrecked', (6, 14), 'w', tag='dead_till')
    F.T.add({"set": "ln_conversation", "at": [7, 7], "face": "e", "scheme": "crimson", "tag": "lounge_set_a"})
    F.T.add({"set": "ln_meeting", "at": [14, 8], "face": "s", "scheme": "neon", "tag": "lounge_set_b"})
    for n, at in enumerate(((8, 13), (14, 13), (12, 5)), 1):
        F.put('rt_floor_vent', at, None, face='s', tag='vent_%d' % n)
    for at, loot in (((6, 9), ['cells']), ((15, 11), ['rt_coolant']), ((9, 14), None), ((12, 14), None),
                     ((6, 11), None), ((15, 6), None)):
        if loot:
            cache(F, 'ln_planter', at, None, 'planter', loot, scheme='crimson', face='s')
        else:
            F.put('ln_planter', at, None, face='s', scheme='crimson')
        F.actor('roach', at, asleep=True, tag='ride', offset=[0.9, 0, 0.6])
    for k in range(3):                                   # Receipt Worms in the dead till
        F.actor('rt_worm', (7, 14), asleep=True, tag='ride', offset=[-0.6 + 0.6 * k, 0, 0.4])


# ---------------------------------------------------------------- Lift Lobby 2, the car
def lobby(F):
    F.T.add({"start": "lift", "at": [20, 4], "face": "s"})
    F.put('ag_kiosk', (22, 3), 'n', tag='call_panel', use=T.call_panel())
    F.T.sign(w('sign.call'), [23, 3], 's', 20, 2.9, list(CYAN), tag='call_sign')
    sign(F, 'lift2', (20, 3), 's', 24, 3.45, ENAMEL, plate=NAVY_PLATE, over=True)
    F.put('mp_bench', (19, 8), 's')
    F.put('mp_bench', (22, 8), 's')
    F.put('rt_shop_queue', (21, 6), None, face='e')
    F.actor('rt_attendant', (21, 1), off_duty=True, still=True, face='s', tag='alastair', talk=T.alastair())
    F.T.add({"lift": [0], "at": [20, 1], "color": [1.0, 0.75, 0.35],
             "lock": {"flag": ["rt_lz2_car"], "need": w('car.need')},
             "travel": {"level": "robotorium_ground", "arrive": "lift2", "way": "down", "show": "lift2_down",
                        "text": w('lift.down')}})
    F.tag('car', (20, 1), (21, 1))


# ---------------------------------------------------------------- the machine room
def machine_room(F):
    F.put('gr_machine_turbine', (27, 2), None, face='s', tag='gear', use=T.winding_gear())
    F.put('bk_console', (26, 6), 's', tag='vents_console', screen=w('sign.vents'), use=T.vents_console())
    cache(F, 'lt_box_mp', (25, 1), 'n', 'tools', ['aa_crowbar'])
    reading(F, 'typewriter_desk', (29, 6), 's', 'logbook')
    sign(F, 'machine', (25, 3), 'e', 20, 2.9, STENCIL, painted=True)


# ---------------------------------------------------------------- Quarantine Control
def quarantine(F):
    F.put('ex_desk', (26, 10), 'n', tag='booth_desk')
    F.put('bk_console', (27, 10), 'n', tag='booth', screen=w('sign.booth'), use=T.booth())
    F.put('rt_key_switch', (28, 11), None, face='e', tag='key1', use=T.key_switch_1())
    F.put('rt_key_switch', (30, 11), 'e', tag='key2', use=T.key_switch_2())
    F.put('ag_kiosk', (30, 12), 'e', tag='glass_panel', use=T.window_signal())
    F.put('shutter_blast', (30, 14), 'e', along=2.0, tag='airlock', use=T.airlock())
    F.T.sign(w('sign.airlock'), [29, 12], 'n', 18, 3.2, list(RED), tag='airlock_sign')
    sign(F, 'notice', (23, 10), 's', 22, 3.0, list(CYAN))
    sign(F, 'stencil', (26, 15), 'n', 22, 0.9, STENCIL, painted=True)
    sign(F, 'symptoms', (18, 11), 'e', 22, 2.8, ENAMEL, plate=RED_PLATE)
    for x in (24, 25):
        F.put('rt_shop_queue', (x, 13), None, face='e')
    for k, at in enumerate(((19, 14), (20, 14))):
        F.actor('rt_reedu', at, asleep=True, faction='compliance', tag='qc_drones', home=True)
    F.actor('rt_enforcer', (27, 14), faction='compliance', tag='enforcer', face='w', home=True)
    F.T.add({"start": "b", "at": [29, 14], "face": "w"})


# ---------------------------------------------------------------- the Quarantine Strip: Concourse B, beyond the glass
def strip(F):
    for k, at in enumerate(((32, 10), (32, 11), (32, 12))):
        F.actor('rt_virtuous', at, off_duty=True, still=True, face='w', faction='virtuous', beyond=True,
                tag='virtuous_sorry' if k == 0 else 'virtuous')
    F.actor('rt_eggbot_b', (33, 8), faction='eggs', beyond=True, tag='strip_egg',
            patrol={"route": [[33, 8], [33, 17]], "pause": 6.0})
    for key, y in (('not_sick', 10), ('please', 12), ('sorry', 15)):
        sign(F, key, (34, y), 'w', 30, 2.4, STENCIL, painted=True)
    sign(F, 'directory_b', (34, 17), 'w', 22, 3.0, list(PINK))


# ---------------------------------------------------------------- the Compliance office, the Quarantine Cell
def office(F):
    F.put('lt_box_ht', (18, 17), 'n', tag='confiscation', use=T.confiscation())
    F.put('lt_box_mp', (18, 19), 's', tag='q_evidence', holds=[])
    cache(F, 'lt_box_mp', (21, 17), 'n', 'lockbox', ['rt_qualia'], tag='lockbox')
    reading(F, 'typewriter_desk', (20, 19), 's', 'order')
    reading(F, 'rt_shop_cabinet', (21, 19), 'e', 'relog')
    sign(F, 'office', (19, 17), 's', 20, 3.0, ENAMEL, plate=NAVY_PLATE)
    F.put('ag_kiosk', (24, 17), 'e', tag='remorse', use=T.dispenser())
    F.put('cell_cot', (24, 19), 's')
    F.put('rt_door_lock', (23, 17), 'w', tag='cell_lock', use=T.cell_lock())
    sign(F, 'cell', (23, 19), 'n', 20, 2.9, ENAMEL, plate=NAVY_PLATE)


# ---------------------------------------------------------------- the first-aid room
def first_aid(F):
    F.put('arch_medical', (8, 18), None, face='e', tag='aid_arch')
    F.put('cell_cot', (5, 19), 's')
    F.put('cell_cot', (10, 19), 's')
    cache(F, 'lt_box_mp', (10, 17), 'n', 'aid_cabinet', ['health', 'health'])
    F.put('rt_door_lock', (8, 17), 'n', along=-1.4, tag='aid_lock',
          use=dict(type='lock', door=[7, 16], prompt=[W('lock.lock', 'a'), W('lock.unlock', 'a')],
                   said=[W('lock.locked', 'a'), W('lock.unlocked', 'a')]))
    sign(F, 'first_aid', (7, 15), 'n', 20, 3.4, ENAMEL, plate=NAVY_PLATE, over=True)


# ---------------------------------------------------------------- upstairs: the gallery, the smoking balcony
def upstairs(F):
    F.put('mp_bench', (9, 4), 'n', **UP)
    F.put('mp_bench', (5, 9), 'w', **UP)
    for at in ((19, 19), (20, 19)):
        F.actor('monoid', at, off_duty=True, still=True, face='s', tag='smoker', talk=T.monoids(), **UP)
    F.put('ln_chair_lounge', (17, 20), None, face='n', scheme='noir', **UP)
    F.put('ln_chair_lounge', (22, 20), None, face='n', scheme='noir', **UP)
    F.item('rt_coolant', (17, 20), offset=[0.6, 0, 0.3], **UP)
    F.put('rt_shop_bin', (15, 18), None, face='s', **UP)
    F.put('ag_kiosk', (24, 19), 'e', tag='telescope',
          use=read(w('prompt.telescope'), w('telescope.title'), w('telescope.text'), kicker=KICK), **UP)
    sign(F, 'balcony', (19, 18), 's', 22, 2.6, STENCIL, painted=True, **UP)
