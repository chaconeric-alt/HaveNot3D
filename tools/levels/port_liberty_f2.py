#!/usr/bin/env python3
"""port_liberty_f2.py - writes games/havenot/levels/pl_f2.json: Port Liberty's Floor Two (Section 3 of the design doc
"Port Liberty: level spec", 14 Dec 2026, from a play-tester's brief).

The gambling floor, up Floor One's guest escalator (or the VIP elevator from reception, for a High Roller): Bet Your
Paycheck in the middle (green: the casino floor with its slots, card tables, roulette and wheel, Mother Fortune and the
cashier's cage; the prize arcade's claw machines; the escalator head), the High Rollers' Lounge north of it, Bet Your
Life to the east (red: its HP machines, the IV lounge, the collections office and the medical waste reservoir; the
security node off the casino) and Bet Someone Else's Life to the west (amber: the auction hall, the cell block with
cells 14, 21 and 33, the observation walkway behind it, and the service stair up to Floor Three).

The one gate on the way through is the pit boss at the casino's west exit, who lets only a Clear guest past: the
casino's cameras mark a guest who has not yet wagered as a loiterer, a Person of Interest. Ways back to Clear: stay out
of the cameras' sight, play any machine, dispute the account at the cashier's cage, reset the security node; or make
a scene. The red wing's Collection Department is optional (the auto-treatment module, for home); the amber wing's cell
nest stands before the stair. Until Floor Three is built, the stair is roped off.

The map is laid a cell of wall between rooms. Its things are port_liberty_f2_casino.py (the green and gold) and
port_liberty_f2_wings.py (the red and amber); its machines' panels port_liberty_f2_machines.py; its words
games/havenot/words/port_liberty_f2.json; its monsters and items games/havenot/defs/port_liberty_f2.json (written by
port_liberty_f2_defs.py).

    python3 tools/levels/port_liberty_f2.py
"""
import port_liberty_kit as K
from port_liberty_kit import msg, flag, fx, system
import port_liberty_f2_casino as casino
import port_liberty_f2_wings as wings


def W(key):
    return K.W(key, 'f2')


GREEN = [0.21, 0.78, 0.45]
RED = [0.87, 0.24, 0.26]
AMBER = [0.91, 0.64, 0.17]
GOLD = [0.85, 0.65, 0.25]
GRAYT = [0.53, 0.57, 0.61]

F = K.Floor(40, 28)


def deco(color, base=0.0):
    return dict(color=color, pattern='deco', base=base, top=0.0)


# ---------------------------------------------------------------- rooms (name, x, y, w, h, style)
F.room('Cell 14', 1, 1, 2, 3, 'pl_cells', trim=deco(AMBER))
F.room('Cell 21', 4, 1, 2, 3, 'pl_cells', trim=deco(AMBER))
F.room('Cell 33', 7, 1, 2, 3, 'pl_cells', trim=deco(AMBER))
F.room('The Service Stair', 10, 1, 3, 3, 'pl_service')
F.room('The Cell Block', 1, 5, 10, 9, 'pl_cells', height=2, trim=deco(AMBER, 0.25))
F.room('The Observation Walkway', 12, 5, 1, 9, 'pl_service')
F.room('The Auction Hall', 1, 15, 12, 12, 'pl_auction', height=2, trim=deco(AMBER))
F.room("The High Rollers' Lounge", 15, 1, 10, 5, 'pl_vip', trim=deco(GOLD))
F.room('Bet Your Paycheck', 14, 7, 12, 13, 'pl_casino', height=2, trim=deco(GREEN))
F.room('The Prize Arcade', 14, 21, 5, 6, 'pl_arcade', trim=deco(GOLD))
F.room('The Escalator Head', 20, 21, 6, 6, 'pl_arcade', trim=deco(GREEN))
F.room('The Security Node', 27, 7, 3, 4, 'pl_service')
F.room('The IV Lounge', 31, 1, 8, 10, 'pl_iv', trim=deco(RED))
F.room('Bet Your Life', 27, 12, 12, 6, 'pl_life', height=2, trim=deco(RED, 0.25))
F.room('The Collections Office', 27, 19, 6, 4, 'pl_life', trim=deco(RED))
F.room('The Medical Waste Reservoir', 34, 19, 5, 8, 'pl_waste')
K.lk.carve(F.g, 22, 20, 2, 1)                                          # the escalator head opens into the casino

# ---------------------------------------------------------------- doors
for x, tag in ((1, 'pl_cell14'), (4, 'pl_cell21'), (7, 'pl_cell33')):  # the cells: a release on both sides of each
    F.door(x, 4, door='door_pl_cell', tag=tag)
F.door(10, 4)                                                          # the stair, from the block
F.door(12, 4)                                                          # the stair, from the walkway
F.door(12, 14, flag='pl_walkway', need=W('walkway.need'), tag='pl_walkway')   # the walkway, staff only
F.door(5, 14)                                                          # the block, from the auction hall
F.door(13, 17, flag='pl_pit_pass', need=W('pit.need'), tag='pl_pit_door')     # the casino's west exit: the pit boss
F.door(19, 6, flag='pl_vip_door', need=W('vip.need'), tag='pl_vip_door')      # the lounge, High Rollers only
F.door(16, 20)                                                         # the prize arcade
F.door(26, 8, flag='pl_node_door', need=W('node.need'), tag='pl_node_door')   # the security node, staff only
F.door(26, 14, door='door_mp_glass')                                   # Bet Your Life
F.door(34, 11, flag='pl_collection_over', need=W('iv.need'), tag='pl_iv_door')  # the IV lounge, held while the collection is on
F.door(29, 18)                                                         # the collections office
F.door(33, 20, sealed=True, tag='pl_sluice')                           # the reservoir's sluice

L = {"id": "pl_f2", "name": "Port Liberty: Floor Two", "kit": "port_liberty", "style": "pl_casino",
     "intro": W('intro'), "threat": 2, "ambient": [0.5, 0.58, 0.5], "ambient_energy": 0.3, "exposure": 0.9,
     "fog": {"color": [0.2, 0.28, 0.22], "density": 0.004},
     "objectives": [{"text": W('objective.pit'), "done": "pl_pit_pass"},
                    {"text": W('objective.stair'), "done": "pl_f2_stair"},
                    {"text": W('objective.done')}]}

# ---------------------------------------------------------------- systems: the account (kept), the cameras, the hatch, the sluice
WAR = fx('war', side='pl_collector', on='player')
L["systems"] = {
    "tier": {"kind": "tier", "keep": "installation", "start": "unregistered", "rooms": []},
    "staff": {"kind": "staff", "keep": "installation", "start": "none", "rooms": []},
    "status": {"kind": "status", "keep": "installation", "start": "clear", "rooms": [],
               "do": {"watched": [msg(W('status.watched'), 'warn'), fx('war', side='pl_patrol', on='player')],
                      "delinquent": [msg(W('status.delinquent'), 'warn'), WAR],
                      "clear": [msg(W('status.clear'), 'good'), fx('peace', side='pl_patrol', on='player'),
                                fx('peace', side='pl_collector', on='player')]}},
    "cams": {"kind": "pl_cams", "start": "watching", "rooms": ['Bet Your Paycheck', 'The Prize Arcade', 'The Escalator Head'],
             "do": {"reset": [flag('pl_cams_reset')]}},
    "hatch": {"kind": "pl_hatch", "start": "open", "rooms": "*", "do": {"sealed": [flag('pl_hatch_sealed')]}},
}
L["tallies"] = {"debt": {"name": "Medical debt", "cross": [{"at": 0, "up": [system('status', 'delinquent')],
                                                          "down": [system('status', 'clear')]}]}}
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []},
                 "pl_collector": {"name": "Collections", "hostile": ["pl_debtor"]},
                 "pl_debtor": {"name": "Debtors", "hostile": ["player"]},
                 "pl_patrol": {"name": "Cell patrol", "hostile": ["pl_brood"]},
                 "pl_brood": {"name": "Kibble Brood", "hostile": ["player"]}}

casino.place(F)
wings.place(F)

F.trigger({"type": "room", "name": "Bet Your Paycheck"}, [msg(W('casino.first'))], once=True)
F.trigger({"type": "room", "name": "The High Rollers' Lounge"}, [flag('pl_vip_door'), msg(W('lounge.first'))], once=True)
F.trigger({"type": "room", "name": 'Bet Your Life'}, [msg(W('life.first'))], once=True)
F.trigger({"type": "room", "name": 'The Auction Hall'}, [msg(W('auction.first'))], once=True)
F.trigger({"type": "room", "name": 'The Cell Block'}, [flag('pl_block_seen'), msg(W('block.first'), 'warn')], once=True)
F.trigger({"type": "room", "name": 'Cell 14'}, [msg(W('cell14.first'))], once=True)
F.trigger({"type": "clear", "name": "pl_account_holder"}, [flag('pl_collection_over'), flag('pl_holder_dead'),
                                                           fx('park', tag='pl_collector', at='pl_dock'), msg(W('holder.dead'))],
          once=True)
F.trigger({"type": "clear", "name": "pl_collector"}, [flag('pl_collection_over'), msg(W('collectors.dead'))], once=True)
F.trigger({"type": "flag", "name": "pl_collection_over"}, [fx('open', tag='pl_iv_door')], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('wrote pl_f2: %d things' % len(F.T))
