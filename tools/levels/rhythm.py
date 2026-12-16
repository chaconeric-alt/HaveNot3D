#!/usr/bin/env python3
"""rhythm.py - writes games/havenot/levels/rhythm.json: THE RHYTHM ROOM, the test level for rhythm floors (RhythmFloor,
ActorWatcher, a "keeps_step" actor; SPEC.md 4.5 and 5.20).

One studio, two floors, each with a turret over it that fires only at whoever is out of step:
  - the Steady floor (3 x 3): every plate lit, always; only standing still is out of step.
  - the Wave floor (6 x 4): a band two plates wide moving one plate east a beat; its song is twelve seconds long, and on
    its last beat the way out (sealed) opens for three seconds. Two Dancers who keep step on it wait off the floor.
A robot of the escort's side follows the player, to be left standing on a floor; a camera watches from the north wall.
Its own test plays them, and paints over eyes with a Tagger Gun's shots.

    python3 tools/levels/rhythm.py
"""
import levelkit as lk

W, H = 19, 12
g = lk.grid(W, H)
lk.carve(g, 1, 1, 14, 10)                          # the studio
lk.carve(g, 16, 2, 2, 3)                           # the way out
g[3][15] = 'X'

STEADY = {"kind": "wave", "width": 3, "period": 3, "advance": 0, "beats": 20}
WAVE = {"kind": "wave", "width": 2, "advance": 1, "beats": 20}
T = [{"start": True, "face": "n", "at": [7, 8]},
     {"sign": "THE RHYTHM ROOM\nkeep moving, keep lit", "face": "s", "color": [1.0, 0.3, 0.85], "size": 50, "y": 3.0,
      "at": [7, 1]},
     {"rhythm_floor": "steady", "at": [2, 2], "size": [3, 3], "beat": 0.6, "song": 12, "still": 1.0,
      "routine": [STEADY], "lit": [0.3, 0.9, 1.0], "sounds": {"beat": "rt_kick", "bar": "rt_clap"}, "tag": "steady_floor"},
     {"rhythm_floor": "wave", "at": [6, 2], "size": [6, 4], "beat": 0.6, "song": 12, "still": 1.0,
      "routine": [WAVE], "lit": [1.0, 0.3, 0.8], "sounds": {"beat": "rt_kick", "bar": "rt_clap"}, "tag": "wave_floor"},
     {"actor": "rt_dance_turret", "at": [3, 3], "tag": "steady_turret", "watches": {"floor": "steady", "damage": 35}},
     {"actor": "rt_dance_turret", "at": [9, 3], "tag": "wave_turret", "watches": {"floor": "wave", "damage": 35}},
     {"actor": "rt_dancer_b", "at": [8, 8], "tag": "dancers", "faction": "studio",
      "keeps_step": {"floor": "wave", "grudge": 6}},
     {"actor": "rt_dancer_b", "at": [11, 8], "tag": "dancers", "faction": "studio",
      "keeps_step": {"floor": "wave", "grudge": 6}},
     {"actor": "eggbot", "at": [2, 8], "faction": "escort", "tag": "escort", "follow": {"keep": 3.0, "leash": 14}},
     {"prop": "pl_camera_cluster", "at": [13, 1], "face": "s", "blocks": False, "tag": "camera",   # (for the Tagger Gun)
      "watch": {"range": 16, "cone": 110, "eye": 3.0, "again": 5}}]
L = {"id": "rhythm", "name": "The Rhythm Room (rhythm floors)", "kit": "omni", "style": "corridor",
     "intro": "Keep moving. Keep lit.", "ambient_energy": 0.6,
     "legend": {"X": {"door": "door_split", "sealed": True, "tag": "way_out"}}, "map": lk.rows(g),
     "rooms": [{"name": "The Studio", "rect": [1, 1, 14, 10], "style": "lab"},
               {"name": "The Way Out", "rect": [16, 2, 2, 3], "style": "corridor"}],
     "factions": {"studio": {"name": "The Studio", "hostile": ["player"]},
                  "escort": {"name": "The Escort", "hostile": []}},
     "things": T, "objectives": [{"text": "Dance."}],
     "triggers": [{"on": {"type": "song", "name": "wave"},
                   "do": [{"type": "open", "tag": "way_out"}, {"type": "seal", "tag": "way_out", "delay": 3.0}],
                   "once": False}]}
lk.write(L)
print('\n'.join(lk.rows(g)))
