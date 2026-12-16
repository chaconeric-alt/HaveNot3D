"""robotorium_a_caveout.py - the hole the rubble fell through, over Concourse A's East Arcade (Eric's playtesters,
16 Dec: "the caved in area in the second part of Concourse A should reflect ceiling damage--maybe a complex ceiling open
to the sky?"; the design doc's tab "4-5 Landing Zone 2 and Concourse B", section 3; Eric: dusk, and monsters may follow).

Over the rubble (robotorium_a_rubble.py, cells 58 to 60) the arcade's roof is gone: cells HOLE are floors under the sky
(`sky`), the level's dusk over them, and the roof's wreckage (`rt_roof_hole`) hangs round the rim. West of the heap a
catwalk has fallen from the Eye in the Sky's walk: the level's own ramp (RAMPS, two cells rising east) up to a piece of
the walk's floor left hanging (DECK, a balcony on storey 1), and through its broken glass (GAP, opened on storey 1) to
the walk itself, so the walk, and the staff door at its east end toward Landing Zone 2, can be reached from the arcade's
floor, by the player and by whatever follows them. A dusk light down the hole, and the wind through it now and then.
Placed after everything else in the level, so what was there keeps its keys.
"""
from robotorium_kit import W, fx

A = 'a'
HOLE = [(x, y) for x in range(56, 62) for y in range(14, 18)]
RAMPS = [{"at": [54, 14], "dir": "e", "from": 0, "to": 2}, {"at": [55, 14], "dir": "e", "from": 2, "to": 4}]
DECK = (56, 14)                     # the walk's fallen floor, at storey 1, where the catwalk ends
GAP = (56, 13)                      # the walk's glass, broken out, on storey 1

WORDS = {
    'caveout.gust': "Wind comes down through the hole in the roof, cold, smelling of dust and dusk.",
}


def w(key):
    return W(key, A)


def sky(F):
    """The cells under the hole: floors under the sky, the roof gone over them."""
    letter = F.legend.letter({'sky': True})
    for (x, y) in HOLE:
        F.g[y][x] = letter


def upstairs(up, decks):
    """Storey 1: the walk's glass broken out where the catwalk reaches it, and the piece of floor it lies on."""
    rows = [list(r) for r in up['map']]
    rows[GAP[1]][GAP[0]] = '.'
    up['map'] = [''.join(r) for r in rows]
    decks.append({"at": list(DECK), "level": 1})


def place(F):
    F.put('rt_roof_hole', HOLE[0], None, face='s', blocks=False, solid=False, tag='roof_hole')
    F.put('rt_catwalk_fallen', tuple(RAMPS[0]["at"]), None, face='s', blocks=False, solid=False, tag='catwalk_fallen')
    F.put('rt_walk_broken', GAP, None, face='s', blocks=False, solid=False, floor=1, tag='walk_broken')
    F.T.append({"light": {"color": [1.0, 0.56, 0.5], "energy": 2.4, "range": 20.0}, "at": [59, 15], "y": 7.4,
                "shadows": True, "tag": "dusk_light"})
    F.tag('under_hole', *HOLE)
    F.trigger({"type": "every", "secs": [15, 25]}, [fx('gust', dirs=['s', 'e'], speed=2.0, secs=1.0,
                                                       say=w('caveout.gust'))])
