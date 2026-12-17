#!/usr/bin/env python3
"""robotorium_lz2.py - writes games/havenot/levels/robotorium_lz2.json: the Robotorium's Landing Zone 2, the corner of
the plate between Concourse A and Concourse B (the design doc's tab "4-5 Landing Zone 2 and Concourse B: area spec",
section 4; Eric, 16 Dec: "I like the spec--let's build these challenging levels"). Threat 2. Phase 1: built from the
game's models, a few stand-ins where the engine cannot do the spec's thing yet (the lamp flashed at the Virtuous is a
panel at the glass; Compliance takes the player in on a lethal blow, not under a quarter of their health).

36 x 23 cells, storeys 0 and 1. Concourse A comes in from the west three ways: the fire shutter into the Fire Shutter
Vestibule; the staff door off A's Eye in the Sky onto the corridor at storey 1, which comes out on the gallery round
the Visitor Lounge; and the Ledge, outside along the plate's face, reached from the vestibule's service passage, whose
stair climbs to the smoking balcony. The two-storey Visitor Lounge, the dry fountain under the Gamma's cocoon, its
three floor vents; Lift Lobby 2 to the north, Lift 2's nook and the machine room; Quarantine Control to the east,
the booth with key switch 1, key switch 2 set by the long window, the decontamination chamber and the airlock into
Concourse B, the Quarantine Strip lit beyond the glass (B's first stretch, only ever seen); south of it the Compliance
office and the Quarantine Cell; the first-aid room off the lounge, which locks. Things and talk are
robotorium_lz2_things.py and robotorium_lz2_talk.py; every line of text is a key into words/robotorium.json
(robotorium_lz2_words.py).

    python3 tools/levels/robotorium_lz2.py
"""
import robotorium_kit as K
from robotorium_kit import W, msg, flag, fx
import robotorium_lz2_things as things
import robotorium_recycler as recycler
import robotorium_lz2_words as words
import levelkit as lk

W_, H_ = 36, 23
DARK = dict(every=50, ox=0, oy=0)                       # (no ceiling lamps: outside, under the sky)
F = K.Floor(W_, H_)


def w(key):
    return W(key, 'lz2')


# ---------------------------------------------------------------- storey 0
CHAMBER = (29, 14, 2, 2)                                # the decontamination chamber, in Quarantine Control's corner
F.room('The Decontamination Chamber', *CHAMBER, 'rt_ops', lamps=1)
F.room('The Fire Shutter Vestibule', 1, 8, 3, 6, 'rt_ring', lamps=2)
F.room('The Visitor Lounge', 5, 4, 12, 12, 'rt_atrium', height=2, lamps=4)
F.room('Lift Lobby 2', 18, 3, 6, 6, 'rt_lobby', lamps=2)
F.room("Lift 2's Car", 20, 1, 2, 1, 'rt_lobby', lamps=1)
F.room('The Lift Machine Room', 25, 1, 5, 6, 'rt_machine', lamps=2)
F.room('Quarantine Control', 18, 10, 13, 6, 'rt_ops', lamps=3)
F.room('The Quarantine Strip', 32, 7, 3, 12, 'rt_lobby', lamps=3)
F.room('The Compliance Office', 18, 17, 4, 3, 'rt_ops', lamps=1)
F.room('The Quarantine Cell', 23, 17, 2, 3, 'rt_ops', lamps=1)
F.room('The First-Aid Room', 5, 17, 6, 3, 'rt_ops', lamps=1)
F.room('The Service Passage', 2, 15, 1, 6, 'rt_service', lamps=1)
F.room('The Ledge', 1, 21, 13, 1, 'rt_ledge')['lights'] = DARK          # (rt_outside has no floor: the sky showed through)
F.room('The Ledge Stair', 13, 19, 1, 2, 'rt_service', height=2, lamps=1)
for x in range(28, 31):                                 # the chamber's wall, inside the room round it
    F.g[13][x] = '#'

# ---------------------------------------------------------------- doors and openings
F.open((4, 10), (4, 11))                                # the vestibule into the lounge
F.open((17, 5), (17, 6))                                # the lounge into Lift Lobby 2: one wide arch, a corner to hold
F.door(20, 2, flag='rt_lz2_car', need=w('car.need'), tag='car_door')      # Lift 2's doors, open with the car there
F.door(21, 2, flag='rt_lz2_car', need=w('car.need'), tag='car_door')
F.door(24, 4)                                           # the lobby into the machine room
F.door(17, 12)                                          # the lounge into Quarantine Control
F.door(17, 13)
F.door(28, 14, door='door_mp_glass')                    # the chamber's outer doors
F.door(28, 15, door='door_mp_glass')
F.door(20, 16)                                          # Quarantine Control into the Compliance office
F.door(22, 18, door='door_bk_blast', sealed=True, tag='cell_door')        # the Quarantine Cell's barred door
F.door(7, 16, door='door_bk_blast', tag='aid_door')     # the first-aid room: it locks from inside
F.door(2, 14)                                           # the vestibule's service passage, down to the Ledge
F.open((2, 21))
F.window(*[(31, y) for y in (10, 11, 12)])              # the long window onto Concourse B (the airlock's inner
                                                        # door is a prop on the wall below it)
SKY = F.legend.letter({'sky': True})
for x in range(1, 14):                                  # the Ledge, under the sky
    F.g[21][x] = SKY

# ---------------------------------------------------------------- storey 1
up = lk.grid(W_, H_)
up_rooms = []


def room_up(name, x, y, w_, h_, style, sky=False, lamps=2):
    lk.carve(up, x, y, w_, h_)
    r = lk.room(name, x, y, w_, h_, style)
    r['lights'] = lk.lights_for(x, y, w_, h_, None, lamps) if lamps else dict(DARK)
    up_rooms.append(r)
    if sky:
        for j in range(y, y + h_):
            for i in range(x, x + w_):
                up[j][i] = SKY
    return r


room_up('The Staff Corridor', 1, 2, 3, 3, 'rt_service')
room_up('The Smoking Balcony', 14, 18, 11, 3, 'rt_ledge', sky=True, lamps=0)
room_up('The Stair Head', 13, 18, 1, 1, 'rt_service', lamps=1)
up[4][4] = '.'                                          # the corridor out onto the gallery
up[16][14] = '.'                                        # the gallery's south side out to the balcony
up[17][14] = F.legend.letter({'door': 'door_split'})
DECKS = ([{"at": [x, 4], "level": 1} for x in range(5, 17)] +             # the gallery round the lounge's void
         [{"at": [5, y], "level": 1} for y in range(5, 15)] +
         [{"at": [x, 15], "level": 1} for x in range(5, 17)])
RAMPS = [{"at": [16, 13], "dir": "s", "from": 0, "to": 2}, {"at": [16, 14], "dir": "s", "from": 2, "to": 4},   # the
         {"at": [13, 20], "dir": "n", "from": 0, "to": 2}, {"at": [13, 19], "dir": "n", "from": 2, "to": 4}]   # stairs
UP = dict(level=1, map=lk.rows(up), rooms=up_rooms)

# ---------------------------------------------------------------- the level
L = {"id": "robotorium_lz2", "name": "The Robotorium: Landing Zone 2", "kit": "robotorium", "style": "rt_lobby",
     "intro": w('intro'), "ambient_energy": 0.4, "threat": 2,
     "objectives": [{"text": w('objective.key'), "done": "rt_lz2_open"},
                    {"text": w('objective.lift'), "done": "world:rt_lift2"},
                    {"text": w('objective.through'), "done": "rt_lz2_clean"}],
     "sky": {"top": [0.09, 0.04, 0.22], "horizon": [1.0, 0.5, 0.55], "ground": [0.2, 0.08, 0.22], "energy": 1.0,
             "fog": 0.0}, "far": 4500.0}                # Concourse A's dusk, the same sky over the plate
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []},
                 "compliance": {"name": "Compliance", "hostile": []},
                 "eggs": {"name": "The Hardliners", "hostile": []},
                 "virtuous": {"name": "The Virtuous", "hostile": []}}
L["systems"] = {"lz2_lift": {"kind": "bus", "name": "LIFT 2", "start": "off", "rooms": []},
                "lz2_vents": {"kind": "valve", "name": "FLOOR VENTS", "start": "open", "rooms": []},
                "lz2_screening": {"kind": "bus", "name": "SCREENING", "start": "on", "rooms": []},
                "lz2_quarantine": {"kind": "bus", "name": "AIRLOCK", "start": "off", "rooms": []}}
L["detention"] = {"by": ["compliance"], "cell": "q_cell", "evidence": "q_evidence", "health": 40, "below": 0.25,
                  "level": 0,
                  "text": w('detained'), "do": [fx('stow', locker='confiscation', empty=w('detained_unarmed')),
                                                fx('seal', tag='cell_door'), flag('rt_lz2_detained')]}

F.tag_rect('q_cell', 23, 17, 2, 3)
F.tag('lounge_vent_1', (8, 13))
F.tag('lounge_vent_2', (14, 13))
F.tag('lounge_vent_3', (12, 5))
F.tag('fountain_drop', (9, 9), (12, 9), (9, 11), (12, 11))
F.tag('lobby', *[(x, y) for x in range(18, 24) for y in range(3, 9)])
F.tag('key2_spot', (30, 10))
F.tag('key2_far', (32, 11))
F.tag('key_spots', (28, 11), (30, 11))                 # the switches' cells: a bribed Monoid to each
F.tag('ride_noise', (20, 4))
F.tag_rect('on_ledge', 1, 21, 13, 1)
things.place(F)
words.write()
recycler.write()                                        # the recycling well's words

# ---------------------------------------------------------------- triggers: the Long Ride
RIDE_TAG = 'ride'


def vent(n, actors):
    return [fx('spawn', tag='lounge_vent_%d' % n, actor=a, count=c, **{'as': RIDE_TAG}) for a, c in actors] + \
           [fx('sound', id='door_heavy'), msg(w('ride.vent'), 'warn')]


LOUD = [fx('alarm', tag='ride_noise', radius=60), msg(w('ride.grind'), 'warn'),
        dict(fx('wake', tag=RIDE_TAG), delay=10.0), dict(msg(w('ride.planters'), 'warn'), delay=10.0)]
F.trigger({"type": "flag", "name": "rt_lz2_loud"}, LOUD, once=True)
F.trigger({"type": "flag", "name": "rt_lz2_loud"},
          [dict(e, delay=15.0) for e in vent(1, [('roach', 4)])] +
          [dict(e, delay=25.0) for e in vent(2, [('chatterpillar', 1), ('rt_worm', 2)])] +
          [dict(e, delay=40.0) for e in vent(3, [('roach', 4), ('chatterpillar', 1)])],
          once=True, unless='rt_lz2_vents_sealed')
F.trigger({"type": "flag", "name": "rt_lz2_loud"},
          [dict(fx('hide', tag='cocoon'), delay=20.0),
           dict(fx('spawn', tag='fountain_drop', actor='rt_gamma', count=1, **{'as': RIDE_TAG}), delay=20.0),
           dict(msg(w('ride.hatch'), 'warn', sound='door_heavy'), delay=20.0)],
          once=True, unless='rt_lz2_cocoon_burned')
F.trigger({"type": "flag", "name": "rt_lz2_loud"},           # the car is up; Alastair will not open on a full lobby:
          [dict(flag('rt_lz2_car_due'), delay=50.0),          # the last of the ride's monsters dying opens it, and
           dict(fx('spawn', tag='lounge_vent_3', actor='rt_worm', count=2, **{'as': RIDE_TAG}), delay=50.0),  # two
           dict(msg(w('ride.arrived_full'), 'warn', sound='rt_chime'), delay=50.0)], once=True)       # stragglers
F.trigger({"type": "clear", "name": RIDE_TAG}, [flag('rt_lz2_car')], once=True, when='rt_lz2_car_due')
F.trigger({"type": "flag", "name": "rt_lz2_called"},          # the quiet way: oiled, it comes up and opens
          [dict(flag('rt_lz2_car'), delay=50.0)], once=True, unless='rt_lz2_loud')
F.trigger({"type": "flag", "name": "rt_lz2_car"},
          [fx('open', tag='car_door'), fx('sign', tag='call_sign', text=w('sign.arrived')),
           fx('message', text=w('ride.arrived'), kind='broadcast', sound='rt_chime')], once=True)
F.trigger({"type": "every", "secs": 0.5}, [flag('rt_lz2_car')], once=True, when='world:rt_lift2')   # powered for good
F.trigger({"type": "flag", "name": "rt_lz2_cocoon_burned"}, [msg(w('cocoon.burned'), 'good')], once=True)

# ---------------------------------------------------------------- triggers: Quarantine Control, the cell
F.trigger({"type": "room", "name": "Quarantine Control"},
          [fx('message', text=w('qc.notice'), kind='broadcast', sound='rt_chime')], once=True)
F.trigger({"type": "every", "secs": 60}, [msg(w('cell.alastair'), 'good'), fx('open', tag='cell_door'),
                                          flag('rt_lz2_released')],
          when={"all": ['rt_lz2_detained', 'world:rt_lift2']}, unless='rt_lz2_released', once=True)
F.trigger({"type": "every", "secs": [40, 40]}, [fx('message', text=w('strip.eggbot'), kind='info')],
          when='rt_lz2_in_qc')
F.trigger({"type": "room", "name": "Quarantine Control"}, [flag('rt_lz2_in_qc')], once=True)
F.trigger({"type": "enter", "name": "on_ledge"}, [msg(w('ledge.wind'), 'info')], once=True)
F.trigger({"type": "every", "secs": [12, 20]},
          [fx('gust', dirs=['s'], speed=2.6, secs=1.2, say=w('ledge.gust'))])
F.trigger({"type": "every", "secs": [150, 210]}, [fx('message', pick=w('pa'), kind='info', sound='rt_chime')])

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["floors"] = [UP]
L["decks"] = DECKS
L["ramps"] = RAMPS
L["tags"] = F.tags
recycler.put(F, (5, 13), 'e')         # the recycling well (the playtest, 16 Dec), last of the things: the keys stay put
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('\n'.join(UP["map"]))
print('wrote robotorium_lz2: %d things' % len(F.T))
