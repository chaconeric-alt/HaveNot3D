#!/usr/bin/env python3
"""proving.py - writes games/havenot/levels/proving.json: THE PROVING GROUND, the test level for how monsters get about
(the monster AI review, 12 Dec: "HaveNot monster AI: a structural review", recommendation 0). Each room is one
situation, played many times by its test (proving_test.gd) with a monster made fresh each time, and measured as a
spread: fastest, middle, slowest and failures. The rooms are walled off from one another; nothing joins them.

    The Two Lanes     a corridor two cells wide; a laser across its north lane, always on
    The One Lane      a corridor one cell wide; a laser across it, on 1.5 s and off 3 s
    The Wall Run      a corridor one cell wide; a laser across it, always on (climbers)
    The Beat          a corridor one cell wide; a laser across it, always on (flyers walking a beat, searching, lured)
    The Side Lane     a corridor two cells wide; a laser across its north lane, always on (the same, with a way round)
    The Showroom      a room with a shelving run three cells long across its middle and a desk
    The Narrow Room   two cells wide and ten long (a monster that keeps its distance)
    The Corner        an L: the long arm east and west, the short arm south from its east end
    The Nest          a room with a nest in its far corner (a thief)

The level has no monsters of its own: its test makes each where it needs it.

    python3 tools/levels/proving.py
"""
import levelkit as lk

W, H = 36, 21
g = lk.grid(W, H)
ROOMS = []
T = lk.Things()


def room(name, x, y, w, h, style='corridor', **kw):
    lk.carve(g, x, y, w, h)
    ROOMS.append(lk.room(name, x, y, w, h, style, **kw))


def laser(at, tag, **kw):
    T.trap('laser', at, tag=tag, damage=14, **kw)


# the lasers: each 5 cells in from its corridor's west end, the way across it
room("The Two Lanes", 1, 1, 22, 2)
laser((6, 1), 'two_lanes')
room("The One Lane", 1, 4, 22, 1)
laser((6, 4), 'one_lane', cycle=[1.5, 3.0])
room("The Wall Run", 1, 6, 22, 1)
laser((6, 6), 'wall_run')
room("The Beat", 1, 8, 22, 1)
laser((8, 8), 'beat')
room("The Side Lane", 1, 10, 22, 2)
laser((8, 10), 'side_lane')

# furniture, distance, a corner, a nest
room("The Showroom", 25, 1, 9, 6, style='white_hall')
for y in (2, 3, 4):                                  # a shelving run three cells long, north and south across the middle
    T.add({"prop": "rt_shop_gondola", "face": "e", "at": [29, y], "tag": "run"})
T.add({"prop": "ex_desk", "face": "e", "at": [27, 5], "tag": "desk"})
room("The Narrow Room", 25, 8, 10, 2, style='white_hall')
room("The Corner", 1, 13, 10, 2)
room("The Corner", 9, 15, 2, 5)
room("The Nest", 13, 13, 8, 6, style='storage')
T.add({"prop": "crate", "at": [19, 17], "tag": "rat_nest", "blocks": False})          # the thief's nest

T.add({"start": True, "face": "n", "at": [16, 15]})
T.sign("THE PROVING GROUND\nhow monsters get about", [16, 13], "s", size=40, y=3.0)

L = {"id": "proving", "name": "The Proving Ground (how monsters get about)", "kit": "omni", "style": "corridor",
     "intro": "Every way through, tried a dozen times.", "ambient_energy": 0.8,
     "legend": {"+": {"door": "door_split"}}, "map": lk.rows(g), "rooms": ROOMS,
     "things": T, "objectives": [{"text": "Watch them go."}], "triggers": []}
lk.write(L)
print('\n'.join(lk.rows(g)))
