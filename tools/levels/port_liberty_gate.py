#!/usr/bin/env python3
"""port_liberty_gate.py - writes games/havenot/levels/pl_concourse.json: PORT LIBERTY, THE GATE, Section 1 of the design
doc "Port Liberty: level spec" (14 Dec 2026, from a play-tester's brief). Threat 2.

The forecourt outside the facade at dusk (open to the sky), the checkpoint concourse behind the main doors, and
reception beyond the gate; a drainage culvert runs from a grate at the forecourt's west end, under the facade, up into
reception's utility closet. Four ways past the checkpoint, none of them a fight or a wager: check the weapons (and
collect them at reception's Armed Guest hatch), show a faction ID at the badge reader (an armed contractor), come up
through the culvert (and be a Person of Interest until registered), or walk through the scanner arch armed (and be a
Trespasser: the gate locks, the checkpoint's turrets go to war, and the security console's reset puts it right).
Miss Peaches registers guests at the desk: the account (the kept systems tier and status, the tally debt, and the
character's Reward Points for loyalty, as Eric chose on 14 Dec) is the character's, and carries to the floors above when they are built.

The map is laid a cell of wall between rooms (the engine's walls are cells). Its things are port_liberty_gate_things.py;
its words are games/havenot/words/port_liberty.json.

    python3 tools/levels/port_liberty_gate.py
"""
import port_liberty_kit as K
from port_liberty_kit import W, msg, flag, fx, system, PINK
import port_liberty_gate_things as things

F = K.Floor(21, 23)
DECO = dict(color=PINK, pattern='deco', base=0.0, top=0.0)
DECO_LOW = dict(color=PINK, pattern='deco', base=0.25, top=0.0)

# ---------------------------------------------------------------- rooms (name, x, y, w, h, style)
F.room('The Lounge', 4, 1, 4, 4, 'pl_lounge', trim=DECO)
F.room('Reception', 8, 1, 10, 7, 'pl_lobby', trim=DECO_LOW)
F.room('Reception', 4, 5, 4, 3, 'pl_lobby', trim=DECO_LOW)
F.room('The Utility Closet', 1, 6, 2, 2, 'pl_service')
F.room('The Weapons Check', 4, 9, 4, 1, 'pl_concourse', trim=DECO)
F.room('The Scanner', 10, 9, 1, 1, 'pl_concourse', trim=DECO)
F.room('The Security Booth', 13, 9, 4, 1, 'pl_concourse', trim=DECO)
F.room('The Checkpoint Concourse', 4, 10, 13, 2, 'pl_concourse', trim=DECO)
F.room('The Culvert', 1, 9, 1, 10, 'pl_culvert', lamps=3)
F.room('The Forecourt', 3, 13, 16, 8, 'pl_forecourt', height=2, trim=DECO)

# ---------------------------------------------------------------- doors
F.door(10, 8, door='door_pl_gate', flag='pl_gate_open', needs=K.OK_STATUS, need=W('gate.need'), tag='pl_gate')
F.door(10, 12, door='door_ex_double')                                  # the main doors, under the marquee
F.door(2, 18, door='door_pl_grate', flag='pl_grate_open', need=W('text.pry'), tag='pl_grate')
F.door(1, 8)                                                           # the culvert up into the closet
F.door(3, 6, flag='pl_closet_open', need=W('closet.need'), tag='pl_closet_door')

L = {"id": "pl_concourse", "name": "Port Liberty: The Gate", "kit": "port_liberty", "style": "pl_concourse",
     "intro": W('intro'), "threat": 2, "ambient": [0.6, 0.5, 0.62], "ambient_energy": 0.42, "exposure": 1.05,
     "fog": {"color": [0.42, 0.3, 0.42], "density": 0.005},
     "sky": {"top": [0.08, 0.05, 0.18], "horizon": [0.9, 0.45, 0.5], "ground": [0.06, 0.04, 0.07], "energy": 1.0, "fog": 0.15},
     "objectives": [{"text": W('objective.in'), "done": "pl_inside"},
                    {"text": W('objective.register'), "done": "pl_registered"},
                    {"text": W('objective.done')}]}

# ---------------------------------------------------------------- the account: kept for the whole of Port Liberty
CHECKPOINT = ['The Checkpoint Concourse', 'The Scanner', 'The Weapons Check', 'The Security Booth']
L["systems"] = {
    "tier": {"kind": "tier", "keep": "installation", "start": "unregistered", "rooms": [],
             "do": {"guest": [msg(W('tier.guest'), 'good')], "valued": [msg(W('tier.valued'), 'good')]}},
    "staff": {"kind": "staff", "keep": "installation", "start": "none", "rooms": []},
    "status": {"kind": "status", "keep": "installation", "start": "clear", "rooms": CHECKPOINT,
               "do": {"watched": [msg(W('status.watched'), 'warn')],
                      "trespasser": [msg(W('status.trespasser'), 'warn'), flag('pl_trespassed'),
                                     fx('war', side='pl_security', on='player'), fx('alarm', radius=30)],
                      "clear": [msg(W('status.clear'), 'good'), fx('peace', side='pl_security', on='player')]}},
}
L["tallies"] = {"debt": {"name": "Medical debt", "cross": [{"at": 0, "up": [system('status', 'delinquent')]}]}}
L["factions"] = {"pl_security": {"name": "Port Liberty Security", "hostile": []},
                 "neutral": {"name": "Neutral", "hostile": []}}

# ---------------------------------------------------------------- tags
F.tag('pl_closet', (1, 6), (2, 6), (1, 7), (2, 7))
F.tag('pl_scanner_zone', (9, 10), (10, 10), (11, 10))
F.tag('pl_turret_post', (8, 10), (12, 11))

things.place(F)

F.trigger({"type": "room", "name": "Reception"}, [flag('pl_inside')], once=True)
F.trigger({"type": "enter", "name": "pl_closet"}, [flag('pl_closet_open'), msg(W('closet.out'))], once=True)
F.trigger({"type": "enter", "name": "pl_scanner_zone"}, [msg(W('scanner_warn'), 'warn')], once=True,
          unless=['pl_screened', 'pl_trespassed'])
F.trigger({"type": "room", "name": "The Checkpoint Concourse"}, [msg(W('welcome'))], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('wrote pl_concourse: %d things' % len(F.T))
