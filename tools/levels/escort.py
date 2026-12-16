#!/usr/bin/env python3
"""escort.py - writes games/havenot/levels/escort.json: THE ESCORT, the test level for followers (ActorFollow,
SPEC.md 5.20).

Three robots of the escort's own side (at war with nobody) follow the player from the start; a fourth stands in the
Muster until it is recruited (the "follow" effect). Through a door, a corridor that turns, and a second door, the Far
Room: long enough for a monster at its far end to be beyond the followers' leash. The Den off the corridor holds the
game's roaches (at war with the player, and so with the player's followers), asleep until the test lets them out.
Its own test plays the following, the waiting, the fighting, the leash and the player's friendly fire, and travels
to the Yard and back to see the followers left behind.

    python3 tools/levels/escort.py
"""
import levelkit as lk

W, H = 26, 16
g = lk.grid(W, H)
lk.carve(g, 1, 1, 8, 6)                            # the Muster
lk.carve(g, 10, 3, 7, 1)                           # the corridor east ...
lk.carve(g, 15, 4, 1, 4)                           # ... and its turn south
lk.carve(g, 2, 9, 22, 6)                           # the Far Room
lk.carve(g, 18, 1, 6, 5)                           # the Den
g[3][9] = '+'                                      # the Muster's door
g[8][15] = '+'                                     # the Far Room's
g[3][17] = '+'                                     # the Den's

ESCORT = {"keep": 3.0, "leash": 14, "lost": 2.0}
T = [{"start": True, "face": "n", "at": [4, 5]},
     {"sign": "THE ESCORT\nwho follows whom", "face": "s", "color": [0.4, 1.0, 0.6], "size": 56, "y": 3.0, "at": [4, 1]},
     {"actor": "eggbot", "at": [2, 2], "faction": "escort", "tag": "escort", "follow": ESCORT},
     {"actor": "eggbot", "at": [7, 2], "faction": "escort", "tag": "escort", "follow": ESCORT},
     {"actor": "eggbot", "at": [2, 6], "faction": "escort", "tag": "escort", "follow": ESCORT},
     {"actor": "eggbot", "at": [8, 6], "faction": "escort", "tag": "recruit", "still": True},
     {"actor": "roach", "at": [20, 2], "tag": "den", "perch": "floor", "asleep": True},
     {"actor": "roach", "at": [22, 4], "tag": "den", "perch": "floor", "asleep": True},
     {"actor": "roach", "at": [22, 13], "tag": "far", "perch": "floor", "asleep": True, "still": True},
     {"item": "health", "at": [12, 3]}]
L = {"id": "escort", "name": "The Escort (followers)", "kit": "omni", "style": "corridor",
     "intro": "Three of them, and they go where you go.", "ambient_energy": 0.75,
     "legend": {"+": {"door": "door_split"}}, "map": lk.rows(g),
     "rooms": [{"name": "The Muster", "rect": [1, 1, 8, 6], "style": "lab"},
               {"name": "The Corridor", "rect": [10, 3, 6, 5], "style": "corridor"},
               {"name": "The Far Room", "rect": [2, 9, 22, 6], "style": "storage"},
               {"name": "The Den", "rect": [18, 1, 6, 5], "style": "storage"}],
     "factions": {"escort": {"name": "The Escort", "hostile": []}},
     "things": T, "objectives": [{"text": "Take them with you."}], "triggers": []}
lk.write(L)
print('\n'.join(lk.rows(g)))
