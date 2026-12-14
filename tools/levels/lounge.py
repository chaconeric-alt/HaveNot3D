#!/usr/bin/env python3
"""lounge.py - writes games/havenot/levels/lounge.json: THE LOUNGE SHOWROOM, the lounge kit laid out to be walked
through and tested (Eric, 14 Dec: lounge-like high-tech furniture "arranged to work together", in colour schemes
that carry into the walls, with lights over the middle of each group and windows onto worlds that are not there).

Six rooms off a long gallery, each laid out one of the ways Eric described (14 Dec), in a scheme of its own, its
walls hung in the same scheme: the Island (the group out on the floor round a partition with a screen, ivory), the
View Lounge (tables, chairs and a sofa clustered at a panoramic window, lagoon), the Salon (the curved sofa round its
table, emerald, under oval windows), the Media Lounge (seats facing the wall display, noir), the Quiet Room (a small
room: seats against the walls with pictures over them, the table between, jade) and the Meeting Room (the round table
and its shell chairs, a reading nook, a bistro table, mesa). Down the gallery every
scheme side by side: a sofa and a pod chair in each, its name on the wall. Its own test (lounge_test.gd) checks the
sets: their pieces where the set says, the lights at the ceiling, the scheme on every piece, the pictures, the cells
blocked to path-finding, the plain wall behind the screen, a broken piece not made again, and chairs evenly round a
round table.

    python3 tools/levels/lounge.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import levelkit as lk
from lounge_schemes import SCHEMES

W, H = 42, 17
g = lk.grid(W, H)
ROOMS = [("The Island", 1, 1, 6, 6, "ex_office"), ("The View Lounge", 8, 1, 6, 6, "an_office"),
         ("The Salon", 15, 1, 6, 6, "ex_office"), ("The Media Lounge", 22, 1, 6, 6, "an_office"),
         ("The Quiet Room", 29, 2, 3, 3, "ex_office"), ("The Meeting Room", 33, 1, 7, 5, "an_office")]
for (_, x, y, w, h, _) in ROOMS:
    lk.carve(g, x, y, w, h)
lk.carve(g, 1, 9, 40, 6)                              # the gallery
for x, y in ((3, 7), (4, 7), (3, 8), (4, 8), (10, 7), (11, 7), (10, 8), (11, 8), (17, 7), (18, 7), (17, 8), (18, 8),
             (24, 7), (25, 7), (24, 8), (25, 8), (30, 5), (30, 6), (30, 7), (30, 8), (36, 6), (36, 7), (36, 8)):
    g[y][x] = '.'                                     # the ways from each room into the gallery

V = lambda n: "pictures/ln_view_%s.jpg" % n
A = lambda n: "pictures/ln_art_%s.jpg" % n
SCREENS = ["pictures/ln_screen_%s.jpg" % n for n in ("warp", "survey", "jelly")]

T = [{"start": True, "face": "n", "at": [5, 10]},
     # the Island: the group out on the floor round a partition, its screen to the seats, a picture on its back
     {"set": "ln_island", "at": [2, 2], "face": "s", "scheme": "ivory", "tag": "island",
      "pictures": {"screen": SCREENS, "art": A("maze")}},
     {"prop": "ln_window", "at": [2, 1], "face": "s", "scheme": "ivory", "pictures": {"view": V("alpine")}, "tag": "pit_window"},
     {"prop": "ln_window", "at": [5, 1], "face": "s", "scheme": "ivory", "pictures": {"view": V("forest")}},
     {"prop": "ln_wall_panel", "at": [1, 5], "face": "e", "scheme": "ivory"},
     {"prop": "ln_frame_wide", "at": [6, 4], "face": "w", "scheme": "ivory", "pictures": {"art": A("horizon")}},
     {"prop": "ln_planter", "at": [6, 6], "face": "w", "scheme": "ivory"},
     # the View Lounge: tables, chairs and a sofa clustered at a panoramic window centred on the north wall
     {"set": "ln_view", "at": [10, 1], "face": "n", "scheme": "lagoon", "pictures": {"pano": "pictures/ln_pano_desert.jpg"},
      "tag": "view"},
     {"prop": "ln_wall_panel", "at": [8, 3], "face": "e", "scheme": "lagoon"},
     {"prop": "ln_frame_art", "at": [13, 3], "face": "w", "scheme": "lagoon", "pictures": {"art": A("blueprint")}},
     {"prop": "ln_sideboard", "at": [13, 5], "face": "w", "scheme": "lagoon", "offset": [1.5, 0, 0]},
     # the Salon: the conversation pit, emerald, under oval windows
     {"set": "ln_conversation", "at": [17, 3], "face": "n", "scheme": "emerald", "tag": "salon"},
     {"prop": "ln_porthole", "at": [16, 1], "face": "s", "scheme": "emerald", "pictures": {"view": V("ocean")}},
     {"prop": "ln_porthole", "at": [19, 1], "face": "s", "scheme": "emerald", "pictures": {"view": V("orbit")}},
     {"prop": "ln_wall_panel", "at": [15, 3], "face": "e", "scheme": "emerald"},
     {"prop": "ln_wall_panel", "at": [20, 3], "face": "w", "scheme": "emerald"},
     {"prop": "ln_frame_art", "at": [15, 5], "face": "e", "scheme": "emerald", "pictures": {"art": A("orbits")}},
     {"prop": "ln_sideboard", "at": [20, 5], "face": "w", "scheme": "emerald", "offset": [1.5, 0, 0]},
     # the Media Lounge: seats facing the wall display on the north wall
     {"set": "ln_media", "at": [24, 1], "face": "n", "scheme": "noir", "pictures": {"screen": SCREENS}, "tag": "media"},
     {"prop": "ln_frame_art", "at": [22, 3], "face": "e", "scheme": "noir", "pictures": {"art": A("colourfield")}},
     {"prop": "ln_window", "at": [27, 3], "face": "w", "scheme": "noir", "pictures": {"view": V("city")}},
     # the Quiet Room: a small room's way, seats against the walls with pictures over them, a table between
     {"prop": "ln_sofa", "at": [30, 2], "face": "s", "scheme": "jade", "offset": [0, 0, -1.4], "tag": "quiet_sofa"},
     {"prop": "ln_frame_wide", "at": [30, 2], "face": "s", "scheme": "jade", "pictures": {"art": A("waves")}},
     {"prop": "ln_chair_lounge", "at": [29, 3], "face": "e", "scheme": "jade", "offset": [-1.4, 0, 0]},
     {"prop": "ln_frame_art", "at": [29, 3], "face": "e", "scheme": "jade", "pictures": {"art": A("maze")}},
     {"prop": "ln_chair_lounge", "at": [31, 3], "face": "w", "scheme": "jade", "offset": [1.4, 0, 0]},
     {"prop": "ln_porthole", "at": [31, 4], "face": "w", "scheme": "jade", "pictures": {"view": V("aurora")}},
     {"prop": "ln_table_round", "at": [30, 3], "face": "s", "scheme": "jade", "tag": "quiet_table"},
     {"prop": "ln_planter", "at": [29, 4], "face": "e", "scheme": "jade", "offset": [-1.2, 0, 1.2]},
     # the Meeting Room: the round table and its chairs under the cluster of discs, a reading nook, a window
     {"set": "ln_meeting", "at": [34, 3], "face": "s", "scheme": "mesa", "tag": "meeting"},
     {"set": "ln_nook", "at": [38, 1], "face": "s", "scheme": "mesa", "tag": "nook"},
     {"prop": "ln_window", "at": [34, 1], "face": "s", "scheme": "mesa", "pictures": {"view": V("desert")}},
     {"prop": "ln_frame_wide", "at": [39, 3], "face": "w", "scheme": "mesa", "pictures": {"art": A("waves")}},
     {"prop": "ln_table_bistro", "at": [38, 4], "face": "s", "scheme": "mesa", "around": "ln_chair_shell", "chairs": 3,
      "tag": "round"},
     {"sign": "THE LOUNGE SHOWROOM\nsets and colour schemes", "face": "e", "color": [0.4, 0.9, 1.0], "size": 44, "y": 2.8,
      "at": [1, 11]}]
for i, (name, x, y, w, h, _) in enumerate(ROOMS):     # each room's name on the wall beside its way out
    T.append({"sign": name.upper(), "face": "n", "size": 30, "y": 3.0, "color": [1.0, 0.85, 0.55],
              "at": [x + 1, y + h - 1], "plain": True})
for i, s in enumerate(SCHEMES):                        # the gallery: every scheme side by side along its south wall
    x = 2 + i * 3 + (1 if i > 4 else 0)
    T.append({"prop": "ln_sofa", "at": [x, 14], "face": "n", "scheme": s, "offset": [1.5, 0, 0.9], "tag": "swatch_" + s})
    T.append({"prop": "ln_chair_egg", "at": [x + 1, 12], "face": "s", "scheme": s})
    T.append({"prop": "ln_wall_panel", "at": [x, 14], "face": "n", "scheme": s, "offset": [1.5, 0, 0]})
    T.append({"sign": SCHEMES[s]['title'].upper(), "face": "n", "size": 26, "y": 3.7, "at": [x + 1, 14],
              "color": [0.95, 0.95, 0.95], "plain": True})
T.append({"prop": "ln_light_swirl", "at": [16, 11], "face": "s"})
T.append({"prop": "ln_light_ring", "at": [33, 11], "face": "s", "tag": "hung"})
T.append({"prop": "ln_partition_window", "at": [36, 12], "face": "s", "scheme": "steel", "pictures": {"view": V("city")}})

L = {"id": "lounge", "name": "The Lounge Showroom", "kit": "omni", "style": "an_hall",
     "intro": "Furniture that sits together, in colours that carry through a room.", "ambient_energy": 0.7,
     "legend": {"+": {"door": "door_split"}},
     "rooms": [lk.room(n, x, y, w, h, st) for (n, x, y, w, h, st) in ROOMS] + [lk.room("The Gallery", 1, 9, 40, 6, "an_reception")],
     "objectives": [{"text": "Look round the lounges."}], "triggers": []}
L["map"] = lk.rows(g)
L["things"] = T
lk.write(L)
print('\n'.join(lk.rows(g)))
