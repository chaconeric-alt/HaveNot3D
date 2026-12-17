#!/usr/bin/env python3
"""robotorium_b.py - writes games/havenot/levels/robotorium_b.json: the Robotorium's Concourse B (the design doc's tab
"4-5 Landing Zone 2 and Concourse B: area spec", sections 5 to 13; Eric, 16 Dec: "let's build these challenging
levels"). Threat 2 in the west, 3 east of the Qualia Court, room by room. Phase 1: built from the game's models and
the stand-ins of robotorium_b_defs.py; what the engine cannot do yet stands in (the Safety Dance's floor is shock
plates in a wave; the Eggernaut's searchlight is its two beams; freed Virtuous fight where they stand).

65 x 29 cells, storeys 0 and 1. The Promenade (rows 11 to 16) runs the whole length, two storeys tall, mezzanine decks
along both sides at storey 1 joined by two bridges, three escalators up; checkpoints at columns 12 and 37 and the
lockdown shutter lines at 22 and 43. North of it: Qualia Incorporated, the Electric Sheep Dispensary, the
Re-enforcement Spa (Compliance's Observation Deck over it), the Decanter floor, the Atrium with the unfinished Eggernaut
and its scaffold, the Princess's boudoir and the Overseer's office; behind them Compliance's north corridor, caved in
east of column 43. South: the Creatorium (Chez Volt over it), the Gross-Out Gallery, Rise & Grind and the Re-Alignment
Desk (the Hall of Meat over both, its Overlook looking across at the Eggernaut's Brain Cradle), and the Dance
Studio, with the way on to Landing Zone 3; behind them the south rim walk. The yard: the Promenade east of the shutter
line at column 43, barricaded with egg crates. Things and talk are robotorium_b_west.py, robotorium_b_east.py and
robotorium_b_talk.py; every line of text is a key into words/robotorium.json (robotorium_b_words.py).

    python3 tools/levels/robotorium_b.py
"""
import robotorium_kit as K
from robotorium_kit import W, msg, flag, fx
import levelkit as lk
import robotorium_b_west as west
import robotorium_b_east as east
import robotorium_b_words as words

W_, H_ = 65, 29
F = K.Floor(W_, H_)
DARK = dict(every=50, ox=0, oy=0)
NORTH = (11, 16)                                        # the Promenade's rows


def w(key):
    return W(key, 'b')


def room(name, x, y, wd, ht, style, threat=None, **kw):
    r = F.room(name, x, y, wd, ht, style, **kw)
    if threat:
        r['threat'] = threat
    return r


# ---------------------------------------------------------------- storey 0 (rooms listed first own the cells they share)
room('The DJ Back Office', 59, 26, 3, 2, 'rt_core', 3, lamps=1)
room('The Way to Landing Zone 3', 63, 22, 1, 4, 'rt_service', 3, lamps=1)
room('The North Corridor', 2, 1, 42, 1, 'rt_service', lamps=6)
room('The West Service Passage', 1, 1, 1, 10, 'rt_service', lamps=2)
room('B1 Qualia Incorporated', 3, 3, 11, 7, 'rt_boutique', height=2, lamps=3)
room('B3 The Electric Sheep Dispensary', 15, 3, 6, 7, 'rt_store_soft', lamps=2)
room('B4 The Re-enforcement Spa', 22, 3, 13, 7, 'rt_ops', lamps=3)
decanter = room('B5 The Decanter Floor', 36, 3, 7, 7, 'rt_machine', 3, lamps=2)
room('B5 The Atrium', 44, 3, 8, 7, 'rt_atrium', 3, height=2, lamps=2)
room("The Princess's Boudoir", 53, 3, 4, 3, 'rt_boutique', 3, lamps=1)
room("The Overseer's Office", 53, 7, 4, 3, 'rt_core', 3, lamps=1)
room('The Promenade (west)', 1, 11, 31, 6, 'rt_atrium', 2, height=2, lamps=6)
room('The Promenade (east)', 32, 11, 31, 6, 'rt_atrium', 3, height=2, lamps=6)
room('B2 The Creatorium', 2, 18, 12, 8, 'rt_store_soft', lamps=3)
room('B7 The Gross-Out Gallery', 15, 18, 13, 8, 'rt_cooling', lamps=3)
grind = room('B6 Rise & Grind', 29, 18, 12, 8, 'rt_machine', 3, lamps=3)
room('The Re-Alignment Desk', 42, 18, 5, 8, 'rt_ops', 3, lamps=2)
room('B8 The Dance Studio', 48, 18, 14, 10, 'rt_store', 3, height=2, lamps=4)
room('The South Rim Walk', 2, 27, 45, 1, 'rt_service', lamps=6)
for r in (decanter, grind):                             # their truss ceiling is a lamp in every other cell: some
    r['lights']['shadows'] = False                      # ninety-seven shadows, past the 64 places the game keeps
for x in range(59, 62):                                 # the back office's wall, inside the studio
    F.g[25][x] = '#'
F.g[26][58] = '#'
F.g[27][58] = '#'

# ---------------------------------------------------------------- doors, shopfronts, the ways in and on
F.open((1, 11))                                         # the service passage onto the Promenade
for x in (5, 18, 28):                                   # back doors onto the north corridor
    F.door(x, 2)
F.door(40, 2, flag='rt_b_back_open', need=w('back.need'), tag='back_door')     # the Decanter floor's, the Princess's
PANE = F.legend.letter({'window': True, 'hp': 150, 'broken': 'rt_window_smashed', 'takes': {'explosive': 3}})   # shop glass that breaks (Pane)
for x0, x1 in ((3, 13), (15, 20), (22, 34), (36, 42), (44, 51), (53, 56)):   # the north shopfronts' glass
    for x in range(x0, x1 + 1):
        F.g[10][x] = PANE
for x0, x1 in ((2, 13), (15, 27), (29, 40), (42, 46), (48, 61)):            # the south's
    for x in range(x0, x1 + 1):
        F.g[17][x] = PANE
F.door(7, 10)
F.door(8, 10)                                           # Qualia
F.door(17, 10)                                          # Electric Sheep
F.door(27, 10)
F.door(28, 10)                                          # the Spa
F.door(39, 10, door='door_bk_blast', tag='decanter_front')    # the Decanter floor's, barricaded from inside
F.open(*[(x, 10) for x in range(46, 50)])               # the Atrium's glass front, shattered
F.door(7, 17)
F.door(8, 17)                                           # the Creatorium
F.door(21, 17)                                          # the Gallery
F.door(34, 17)
F.door(35, 17)                                          # Rise & Grind
F.door(44, 17)                                          # the Desk
F.door(55, 17)
F.door(56, 17)                                          # the Dance Studio
for x in (10, 20, 33, 44):                              # the south bays onto the rim walk
    F.door(x, 26)
F.door(47, 22, tag='wings_door')                         # the Desk's staff door into the Dance Studio's wings
F.door(52, 4)
F.door(52, 8)                                           # the boudoir and the office, off the Atrium
F.door(43, 6)                                           # the Decanter floor into the Atrium
F.door(54, 6)                                           # the boudoir into the office
F.door(60, 25, door='door_bk_blast', sealed=True, tag='dj_office')            # fused; its keypad takes the code
for y in (23, 24):                                      # the way on: open ten seconds at each song's end
    F.door(62, y, door='door_wk_shutter', sealed=True, tag='lz3_door')
for x in (22, 43):                                      # the lockdown shutter lines across the Promenade
    for y in range(11, 17):
        F.door(x, y, door='door_wk_shutter', tag='lockdown_%d' % x)

# ---------------------------------------------------------------- storey 1
up = lk.grid(W_, H_)
up_rooms = []


def room_up(name, x, y, wd, ht, style, threat=None, lamps=3):
    lk.carve(up, x, y, wd, ht)
    r = lk.room(name, x, y, wd, ht, style)
    r['lights'] = lk.lights_for(x, y, wd, ht, None, lamps)
    if threat:
        r['threat'] = threat
    up_rooms.append(r)
    return r


room_up("Compliance's Observation Deck", 22, 3, 13, 7, 'rt_ops')
room_up('Chez Volt', 2, 18, 12, 8, 'rt_boutique')
room_up('The Hall of Meat', 29, 18, 18, 8, 'rt_store_soft', 3)
for x, y in ((27, 10), (7, 17), (37, 17)):              # their doors off the mezzanines
    up[y][x] = F.legend.letter({'door': 'door_split'})
for x in range(46, 50):                                 # the Atrium's upper front, shattered: a ledge over the drop
    up[10][x] = '.'
for x in (42, 43, 44, 45):                              # the Hall of Meat's Overlook, open onto the south mezzanine:
    up[17][x] = '.'                                     # across the Promenade, the Atrium's Brain Cradle
DECKS = ([{"at": [x, 11], "level": 1} for x in range(2, 62)] +           # the north mezzanine
         [{"at": [x, 16], "level": 1} for x in range(2, 62)] +           # the south mezzanine
         [{"at": [x, y], "level": 1} for x in (16, 17, 32, 33) for y in range(12, 16)] +       # two bridges
         [{"at": [x, y], "level": 1} for x in range(46, 49) for y in range(5, 8)])            # the Eggernaut's scaffold
DECKS = [d for d in DECKS if tuple(d['at']) not in ((4, 11), (60, 11), (26, 16))] + \
        [{"at": [4, 11], "level": 1}, {"at": [60, 11], "level": 1}, {"at": [26, 16], "level": 1}]
RAMPS = [{"at": [4, 13], "dir": "n", "from": 0, "to": 2}, {"at": [4, 12], "dir": "n", "from": 2, "to": 4},       # west
         {"at": [26, 14], "dir": "s", "from": 0, "to": 2}, {"at": [26, 15], "dir": "s", "from": 2, "to": 4},     # middle
         {"at": [60, 13], "dir": "n", "from": 0, "to": 2}, {"at": [60, 12], "dir": "n", "from": 2, "to": 4}]     # east
UP = dict(level=1, map=lk.rows(up), rooms=up_rooms)

# ---------------------------------------------------------------- the level
L = {"id": "robotorium_b", "name": "The Robotorium: Concourse B", "kit": "robotorium", "style": "rt_lobby",
     "intro": w('intro'), "ambient_energy": 0.45, "threat": 2,
     "objectives": [{"text": w('objective.through'), "done": "rt_b_studio_through"},
                    {"text": w('objective.key'), "done": "rt_manager_key"},
                    {"text": w('objective.war')}],
     "sky": {"top": [0.09, 0.04, 0.22], "horizon": [1.0, 0.5, 0.55], "ground": [0.2, 0.08, 0.22], "energy": 1.0,
             "fog": 0.0}, "far": 4500.0}
L["factions"] = {"neutral": {"name": "Neutral", "hostile": []},
                 "compliance": {"name": "Compliance", "hostile": []},
                 "eggs": {"name": "The Hardliners", "hostile": ["player", "freed"]},
                 "virtuous": {"name": "The Virtuous", "hostile": []},
                 "freed": {"name": "The Freed", "hostile": ["eggs", "compliance", "studio"]},
                 "studio": {"name": "The Dance Studio", "hostile": ["player", "freed"]},
                 "monsters": {"name": "Creatures", "hostile": ["player", "eggs", "compliance", "freed"]}}
L["systems"] = {"b_lockdown": {"kind": "lockdown", "name": "COMPLIANCE", "start": "stood down", "rooms": []},
                "b_spa": {"kind": "bus", "name": "SPA POWER", "start": "on", "rooms": ["B4 The Re-enforcement Spa"]},
                "b_gym": {"kind": "bus", "name": "RISE & GRIND", "start": "on", "rooms": []},
                "b_studio": {"kind": "bus", "name": "DJ BOOTH", "start": "on", "rooms": []}}
L["detention"] = {"by": ["compliance"], "cell": "spa_bed", "evidence": "spa_evidence", "health": 40, "below": 0.25,
                  "level": 0,
                  "text": w('detained'), "do": [fx('stow', locker='b_confiscation', empty=w('detained_unarmed')),
                                                flag('rt_b_detained')]}

F.tag('spa_bed', (24, 4), (26, 4), (30, 4))
F.tag_rect('yard', 45, 12, 15, 4)
F.tag('yard_sitin', (40, 13), (41, 14), (42, 12), (42, 15))
F.tag('decanted_out', (38, 7))
F.tag_rect('checkpoint_1', 12, 11, 1, 6)
west.place(F)
east.place(F)
words.write()

# ---------------------------------------------------------------- triggers
F.trigger({"type": "every", "secs": 1.0}, [fx('message', text=w('pa.welcome'), kind='broadcast', sound='rt_chime')],
          once=True)
F.trigger({"type": "every", "secs": [150, 210]}, [fx('message', pick=w('pa.calm'), kind='info', sound='rt_chime')],
          unless='rt_b_lockdown')
F.trigger({"type": "every", "secs": 30}, [fx('message', text=w('pa.count'), kind='warn', sound='alarm')],
          when='rt_b_lockdown', unless='rt_b_calm')
F.trigger({"type": "every", "secs": [120, 180]}, [fx('message', pick=w('pa.eggs'), kind='info')], unless='rt_b_decanter')
F.trigger({"type": "flag", "name": "rt_b_lockdown"},
          [fx('system', system='b_lockdown', to='engaged'), fx('seal', tag='lockdown_22'), fx('seal', tag='lockdown_43'),
           fx('message', text=w('pa.lockdown'), kind='broadcast', sound='alarm')], once=True)
F.trigger({"type": "flag", "name": "rt_b_calm"},
          [fx('system', system='b_lockdown', to='stood down'), fx('open', tag='lockdown_22'),
           fx('open', tag='lockdown_43')], once=True)
F.trigger({"type": "flag", "name": "rt_b_truce_broken"},
          [fx('war', side='eggs', on='compliance'),
           fx('message', text=w('pa.truce'), kind='broadcast', sound='alarm')], once=True)
F.trigger({"type": "clear", "name": "decanter"},
          [flag('rt_b_decanter'), fx('pacify', tag='eggernaut'), msg(w('decanter.stopped'), 'good')], once=True)
F.trigger({"type": "clear", "name": "cradle"},
          [flag('rt_b_cradle'), fx('pacify', tag='eggernaut'), msg(w('cradle.down'), 'good')], once=True)
F.trigger({"type": "clear", "name": "overseer"}, [flag('rt_b_overseer')], once=True)
F.trigger({"type": "song", "name": "studio"},          # the last beat of the Safety Dance's song: the way on opens ten seconds
          [fx('open', tag='lz3_door'), fx('message', text=w('studio.encore'), kind='info', sound='rt_chime'),
           dict(fx('seal', tag='lz3_door'), delay=10.0)], unless='rt_b_studio_dark', once=False)
F.trigger({"type": "flag", "name": "rt_b_studio_dark"},
          [fx('system', system='b_studio', to='off'), fx('disable', tag='dance_floor'), fx('pacify', tag='dance_turret'),
           fx('pacify', tag='dancers'), fx('open', tag='lz3_door'), msg(w('studio.dark'), 'good')], once=True)
F.trigger({"type": "flag", "name": "rt_b_gym_off"}, [fx('system', system='b_gym', to='off'), fx('disable', tag='gym_belt'),
                                                       fx('disable', tag='grind')], once=True)
F.trigger({"type": "room", "name": 'B8 The Dance Studio'}, [msg(w('studio.enter'), 'warn')], once=True)
F.trigger({"type": "room", "name": 'B7 The Gross-Out Gallery'}, [msg(w('gallery.enter'), 'info')], once=True)
F.trigger({"type": "enter", "name": "yard"}, [msg(w('yard.enter'), 'warn')], once=True)

L["legend"] = dict(F.legend)
L["map"] = K.lk.rows(F.g)
L["rooms"] = F.rooms
L["floors"] = [UP]
L["decks"] = DECKS
L["ramps"] = RAMPS
L["tags"] = F.tags
L["things"] = F.T
L["triggers"] = F.triggers
F.check(L)
K.lk.write(L, ensure_ascii=False)
print('\n'.join(L["map"]))
print('\n'.join(UP["map"]))
print('wrote robotorium_b: %d things' % len(F.T))
