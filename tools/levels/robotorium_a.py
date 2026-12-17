#!/usr/bin/env python3
"""robotorium_a.py - writes games/havenot/levels/robotorium_a.json: the Robotorium's Concourse A, from the design
doc's tab "3 Concourse A: area spec" (Eric, 10 Dec: "This is great! Let's build it!"). Threat 1, with Threat 2 shops
at the far end of the East Arcade.

The long south arcade of the mall, from Landing Zone 1's A shutter to the fire shutter before Landing Zone 2: two
open, lit, watched arcades either side of a three-storey court (the Insult Factory, Heavy Fuel, the Troll Farm, Area
X's gate), sixteen shops along them, and behind the shops a back of house that makes no sense on purpose, with four
rooms that bolt from inside. Built from today's models and monsters (phase 1 of the spec's build); what the engine
cannot do yet, and the new monsters, models and sounds, come in later phases (the spec's sections 16 and 17).

    robotorium_a_plan.py    the shape: rooms, doors, the three storeys
    robotorium_a_shops.py   the sixteen shops laid out and wrecked
    robotorium_a_stock.py   what is in them
    robotorium_a_court.py   the arcades and the court
    robotorium_a_back.py    the back of house, the safe rooms, the high road
    robotorium_a_who.py     who lives here
    robotorium_a_outside.py the windows onto the Wasteland, the view, the Shuttle Pad on the open sky
    robotorium_a_area_x.py  the look down into Area X
    robotorium_a_ambush.py  the demo pods and floor vents that open behind you
    robotorium_a_quiet.py   the first leg deep asleep until the first loud shot
    robotorium_a_backtrack.py   the first back doors, locked from the shop side, and what is behind them
    robotorium_a_talk.py    what the panels and people say and do
    robotorium_a_words.py   every line (written into words/robotorium.json)

    python3 tools/levels/robotorium_a.py
"""
import robotorium_kit as K
from robotorium_kit import W, msg, flag, fx
import robotorium_a_plan as P
import robotorium_a_shops as S
import robotorium_a_stock as stock
import robotorium_a_court as court
import robotorium_a_back as back
import robotorium_a_who as who
import robotorium_showcase_windows as showcases
import robotorium_a_words as words
import robotorium_a_talk as T
import robotorium_a_outside as outside
import robotorium_a_area_x as area_x
import robotorium_a_ambush as ambush
import robotorium_a_quiet as quiet
import robotorium_a_refuge as refuge
import robotorium_a_rubble as rubble
import robotorium_a_caveout as caveout
import robotorium_a_backtrack as backtrack

A = 'a'


def w(key):
    return W(key, A)


def systems():
    """The spec's section 11: kept in the level's memory, so a return visit finds them as the player left them."""
    valves = {"a_valve_%d" % n: {"kind": "valve", "name": "COOLANT VALVE %d" % n, "start": "shut", "rooms": [],
                                 "do": {"open": [flag('rt_a_valve_%d' % n)]}} for n in (1, 2, 3)}
    shutter_up = [flag('rt_a_shutter_up', delay=10.0), fx('sign', tag='fire_sign', text=w('sign.fire_up'), delay=10.0),
                  fx('sound', id='rt_rumble', delay=10.0), msg(w('fire.rises'), 'good', delay=10.0)]
    return dict(valves, **{
        "a_factory": {"kind": "bus", "name": "INSULT FACTORY", "start": "on", "rooms": [],
                      "names": {"on": w('factory.composing'), "off": w('factory.stopped')},
                      "requires": {"off": [{"a_valve_1": "open", "a_valve_2": "open", "a_valve_3": "open"}]},
                      "trip": w('factory.trip'), "trip_sound": "rt_trip",
                      "do": {"off": T.STOPPED + shutter_up}},
        "a_feed": {"kind": "bus", "name": "FEED", "start": "on", "rooms": [],
                   "do": {"off": [flag('rt_a_feed_cut'), fx('war', side='feed', on=['player']),
                                  fx('anger', tag='doomscrollers'), msg(w('feed.rage'), 'warn', delay=1.5)]}},
        "a_engine": {"kind": "bus", "name": "AGREEMENT ENGINE", "start": "on", "rooms": [],
                     "do": {"off": [flag('rt_a_engine_off')]}},
        "a_farm": {"kind": "bus", "name": "PRINT FARM", "start": "on", "rooms": [],
                   "do": {"off": [flag('rt_a_farm_off')]}},
        "a_track": {"kind": "bus", "name": "GARMENT TRACK", "start": "on", "rooms": []},
        "a_compactor": {"kind": "bus", "name": "COMPACTOR", "start": "off", "rooms": []},
    })


def triggers(F):
    PA = dict(kind='info', sound='rt_chime')
    F.trigger({"type": "every", "secs": 1.0}, [fx('message', text=w('pa.welcome'), kind='broadcast', sound='rt_chime')],
              once=True)
    F.trigger({"type": "every", "secs": [150, 210]}, [fx('message', pick=w('pa'), **PA)])
    F.trigger({"type": "every", "secs": 60}, [fx('message', pick=w('insults'), kind='broadcast', sound='rt_pleasant')],
              unless='rt_a_factory_stopped')                                    # TODAY'S IMPORTS
    # the warranty calls: walk past Extended Warranty's door and you are logged
    F.trigger({"type": "enter", "name": "a12_front"}, [flag('rt_a_logged'), fx('sound', id='rt_ring'),
              fx('message', text=w('calls.first'), kind='broadcast')], once=True)
    F.trigger({"type": "room", "name": "A12 Extended Warranty"}, [flag('rt_a_logged')], once=True)
    F.trigger({"type": "every", "secs": [60, 120]}, [fx('message', pick=w('calls'), kind='broadcast'),
              fx('alarm', radius=15, sound='rt_ring')], when='rt_a_logged', unless='rt_a_cancelled')
    # rooms first found
    F.trigger({"type": "room", "name": "Custodial Stockroom"}, [msg(w('found.barrels'), 'warn')], once=True)
    F.trigger({"type": "room", "name": "The Staff Wellness Room"}, [msg(w('found.safe_room'), 'good')], once=True)
    F.trigger({"type": "flag", "name": "rt_staff_badge"}, [msg(w('found.badge'), 'good')], once=True)



def build():
    F = K.Floor(P.W, P.H)
    P.court(F)
    P.back_of_house(F)
    outside.shape(F)                                  # the open sky past the plate's wall, the Shuttle Pad (14 Dec)
    deep = area_x.shape(F)                            # Area X under the back of house, and the glass over its Well
    bays, wear = S.shops(F)
    stock.place(F, bays)
    up, decks = P.storey_up(F)
    down = P.storey_down(F)
    court.place(F)
    back.place(F)
    who.place(F)
    showcases.place(F, showcases.CONCOURSE_A)        # the mall's showcase windows (Eric, 12 Dec)
    outside.place(F)                                  # Eric's playtesters, 14 Dec: the windows, the view, the pad,
    area_x.place(F)                                   # the look down into Area X,
    ambush.place(F)                                   # fights from behind,
    backtrack.place(F)                                # and the first back doors locked from the shop side
    F.tag('composer_floor', (35, 19), (33, 16), (38, 15))
    F.tag('rim_w', (17, 30), (21, 30))
    F.tag('a12_front', (65, 14), (66, 14), (67, 14))
    triggers(F)
    quiet.place(F)                                    # and the first leg deep asleep until a shot (Eric, 15 Dec)
    refuge.place(F)                                   # the back rooms' locks, and fighters that go home (15 Dec)
    zones = rubble.place(F)                           # the mountain of rubble across the East Arcade (15 Dec)
    caveout.sky(F)                                    # the hole it fell through, open to the dusk (16 Dec)
    caveout.upstairs(up, decks)
    caveout.place(F)
    F.T.add({"start": "lz2_staff", "at": [68, 12], "face": "w"}, floor=1)    # back from Landing Zone 2's staff door
    stock.tagger(F, bays)                             # A5's Tagger Gun and its cartridges (16 Dec)
    L = {"id": "robotorium_a", "name": "The Robotorium: Concourse A", "kit": "robotorium", "style": "rt_lobby",
         "intro": w('intro'), "ambient_energy": 0.42, "threat": 1,
         "objectives": [{"text": w('objective.badge'), "done": "rt_staff_badge"},
                        {"text": w('objective.east'), "done": "rt_a_shutter_up"},
                        {"text": w('objective.look')}],
         "factions": {"robots": {"name": "Machines", "hostile": ["player", "monsters"]},       # robots and bugs at war
                      "monsters": {"name": "Creatures", "hostile": ["player", "robots"]},     # (Eric, 15 Dec)
                      "stockwatch": {"name": "Stock Protection", "hostile": []},
                      "mallwatch": {"name": "Mall Watch", "hostile": []},
                      "cleaners": {"name": "Cleaners", "hostile": []},
                      "feed": {"name": "The Feed", "hostile": []},
                      "neutral": {"name": "Neutral", "hostile": []}},
         "systems": systems(), "floors": [up, down, deep], "decks": decks, "ramps": P.RAMPS + caveout.RAMPS,
         "sky": outside.SKY, "fall_text": w('fall'), "far": outside.FAR, "zones": zones}
    return F, L, wear


def write(F, L, wear):
    L["legend"] = dict(F.legend)
    L["map"] = K.lk.rows(F.g)
    L["rooms"] = F.rooms
    L["tags"] = F.tags
    L["things"] = F.T
    L["triggers"] = F.triggers
    L["wear"] = wear
    L["stir"] = {"near": 4.0, "near_chance": 0.75, "close": 2.5, "close_chance": 0.8}    # sleepers stir as the player
    F.check(L)                                            # comes near (the playtest, 16 Dec: killing them was unsporting)
    K.lk.write(L, ensure_ascii=False)
    print('\n'.join(L["map"]))
    print('wrote robotorium_a: %d things, %d rooms' % (len(F.T), len(F.rooms)))


if __name__ == '__main__':
    words.write()
    write(*build())
