#!/usr/bin/env python3
"""port_liberty_f1.py - writes games/havenot/levels/pl_f1.json: Port Liberty's Floor One (Section 2 of the design doc
"Port Liberty: level spec", 14 Dec 2026, from a play-tester's brief).

The Grand Arcade's first floor, reached from reception's Grand Arcade doors: the two-storey Central Atrium, the House
of Affections to the west (pink: the Affections Lounge, the Salon, the Moonlight Garden), the Chemical Republic to the
east (blue: the Fountain Plaza, the Bar, the Pharmacy, the Plumbing room behind the bar) and the guest suites to the
north (Rooms 115, 117 and 119, the Air Plant). The one gate on the way through is the Fountain Plaza in front of the
guest escalator, where Fizz Mites breed while the chemical fountain leaks; three ways past it: fight, shut the feed at
the plumbing room's valves (for this visit: the valve does not hold), or bring Doctor Happy a Fizz Mite sample and he
sterilizes the fountains for good. Two optional rooms: the Moonlight Garden, dark, where Velvet Creepers hide until the
garden's lights are restored; Room 117, where the Lost Guest grows until the air plant's vents run. Until Floor Two is
built, the escalator is roped off.

The map is laid a cell of wall between rooms. Its things are port_liberty_f1_things.py; its words are
games/havenot/words/port_liberty_f1.json; its monsters and items games/havenot/defs/port_liberty_f1.json (written by
port_liberty_f1_defs.py).

    python3 tools/levels/port_liberty_f1.py
"""
import port_liberty_kit as K
from port_liberty_kit import msg, flag, fx, system, PINK
import port_liberty_f1_things as things


def W(key):
    return K.W(key, 'f1')


BLUE = [0.2, 0.56, 0.94]
GOLD = [0.85, 0.65, 0.25]
VIOLET = [0.6, 0.3, 0.95]
GRAYT = [0.53, 0.57, 0.61]

F = K.Floor(34, 26)


def deco(color, base=0.0):
    return dict(color=color, pattern='deco', base=base, top=0.0)


# ---------------------------------------------------------------- rooms (name, x, y, w, h, style)
F.room('The Moonlight Garden', 1, 1, 8, 5, 'pl_garden', height=2, trim=deco(VIOLET))
F.room('Room 115', 11, 1, 3, 2, 'pl_suites', trim=deco(GRAYT))
F.room('Room 117', 15, 1, 4, 2, 'pl_suites', trim=deco(GRAYT))
F.room('Room 119', 20, 1, 3, 2, 'pl_suites', trim=deco(GRAYT))
F.room('The Guest Suites', 10, 4, 15, 2, 'pl_suites', trim=deco(GRAYT))
F.room('The Air Plant', 26, 1, 3, 5, 'pl_service')
F.room('The Salon', 1, 7, 10, 3, 'pl_salon', trim=deco(PINK))
F.room('The Affections Lounge', 1, 11, 10, 9, 'pl_affections', trim=deco(PINK, 0.25))
F.room('The Central Atrium', 12, 7, 10, 13, 'pl_atrium', height=2, trim=deco(GOLD))
F.room('The Fountain Plaza', 23, 7, 10, 9, 'pl_plaza', height=2, trim=deco(BLUE))
F.room('The Bar', 23, 17, 10, 4, 'pl_bar', trim=deco(BLUE))
F.room('The Pharmacy', 23, 22, 5, 3, 'pl_pharmacy', trim=deco(BLUE))
F.room('The Plumbing Room', 29, 22, 4, 3, 'pl_service')
F.room('The Arcade Landing', 13, 21, 8, 4, 'pl_landing', trim=deco(PINK))
K.lk.carve(F.g, 16, 20, 2, 1)                                          # the landing opens into the atrium

# ---------------------------------------------------------------- doors
for x in (12, 16, 21):                                                 # the guest rooms
    F.door(x, 3)
F.door(25, 4)                                                          # the air plant
F.door(9, 4, flag='pl_backdoor', need=W('backdoor.need'), tag='pl_backdoor')      # the garden's back door, jammed
F.door(4, 6)                                                           # the garden's front door, from the salon
F.door(16, 6)                                                          # the suites, from the atrium
F.door(11, 8)                                                          # the salon, from the atrium
F.door(5, 10)                                                          # the salon to the lounge
F.door(11, 13)
F.door(11, 17)                                                         # the lounge, from the atrium
F.door(22, 10, door='door_mp_glass')                                   # the plaza
F.door(22, 18, door='door_mp_glass')                                   # the bar
F.door(24, 16)                                                         # the bar to the plaza
F.door(25, 21)                                                         # the pharmacy
F.door(30, 21, flag='pl_staffdoor', need=W('staffdoor.need'), tag='pl_staffdoor')  # the plumbing room, staff only

L = {"id": "pl_f1", "name": "Port Liberty: Floor One", "kit": "port_liberty", "style": "pl_atrium",
     "intro": W('intro'), "threat": 2, "ambient": [0.55, 0.48, 0.6], "ambient_energy": 0.32, "exposure": 0.9,
     "fog": {"color": [0.3, 0.22, 0.32], "density": 0.004},
     "objectives": [{"text": W('objective.escalator'), "done": "pl_f1_escalator"},
                    {"text": W('objective.done')}]}

# ---------------------------------------------------------------- systems: the account (kept), the plaza, the garden, the air
L["systems"] = {
    "tier": {"kind": "tier", "keep": "installation", "start": "unregistered", "rooms": []},
    "staff": {"kind": "staff", "keep": "installation", "start": "none", "rooms": []},
    "status": {"kind": "status", "keep": "installation", "start": "clear", "rooms": []},
    "fountains": {"kind": "pl_fountains", "start": "leaking", "forget": True, "rooms": "*",
                  "do": {"shut": [flag('pl_leaks_stopped')]}},
    "sterilizer": {"kind": "pl_sterilizer", "start": "off", "rooms": "*",
                   "do": {"on": [flag('pl_leaks_stopped'), flag('pl_sterile')]}},
    "garden": {"kind": "pl_lighting", "start": "dark", "rooms": ['The Moonlight Garden'],
               "do": {"lit": [flag('pl_garden_lit')]}},
    "air": {"kind": "air", "start": "off", "rooms": ['Room 117', 'Room 115', 'Room 119', 'The Guest Suites', 'The Air Plant'],
            "do": {"on": [flag('pl_vents_on')]}},
}
L["tallies"] = {"debt": {"name": "Medical debt", "cross": [{"at": 0, "up": [system('status', 'delinquent')]}]}}
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []}}

things.place(F)

F.trigger({"type": "room", "name": "The Central Atrium"}, [msg(W('atrium.first'))], once=True)
F.trigger({"type": "room", "name": "The Fountain Plaza"}, [flag('pl_plaza_seen'), msg(W('plaza.first'), 'warn')], once=True)
F.trigger({"type": "room", "name": "The Moonlight Garden"}, [msg(W('garden.first'), 'warn')], once=True, unless='pl_garden_lit')
F.trigger({"type": "room", "name": "Room 117"}, [msg(W('room117.first'), 'warn')], once=True, unless='pl_vents_on')
F.trigger({"type": "room", "name": "The Affections Lounge"}, [msg(W('lounge.first'))], once=True)
F.trigger({"type": "room", "name": "The Bar"}, [msg(W('bar.first'))], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('wrote pl_f1: %d things' % len(F.T))
