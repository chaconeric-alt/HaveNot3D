"""robotorium_a_rubble.py - the mountain of rubble across Concourse A's East Arcade (Eric's playtesters, 15 Dec: "a
'mountain' of debris & rubble in the concourse that 1. could have monsters slither out of it (spawning them) and 2.
could be climbed over (a new game mechanic?) and 3. would be a fairly awesome visual"; Eric: the climb is a jump at a
chest-high ledge, and what comes out comes as "a wave, then a trickle").

It fills the arcade from wall to wall between the first and second waves of eastern pods, cells X0 to X0 + 2: its
crags on the north half (`rt_rubble_crags`: terraces climbed, their cells shut to walking) and its slope on the south
(`rt_rubble_ramp`: walked over, so what chases the player comes over too). Coming to either foot of it (from the
Court, or back from the far end), the heap stirs: roaches, then worms, then a Chatterpillar come
out of the crevices at its feet (`spawn`, as `rubble_out`); from then on, while the player is in its zone, a maker at
its western foot puts out another now and then, three alive at most. Placed after everything else in the level
(robotorium_a.build), so what was there keeps its keys.
"""
from robotorium_kit import W, msg, flag, fx

A = 'a'
X0 = 58                      # its western cells; it is three cells long
LINES = (57, 62)             # the lines that stir it: at its western foot, and at its eastern coming back
HOLES = ((57, 14), (57, 15), (61, 14), (61, 15))      # the crevices at the crags' two feet
ZONE = {"id": "rubble", "name": W('rubble.zone', A), "rects": [[53, 14, 12, 4]], "level": 0, "color": [0.9, 0.6, 0.25]}

WORDS = {
    'rubble.zone': "The Rubble",
    'rubble.stirs': "The heap ahead shifts and clicks. Something under the rubble has heard you, and it is coming "
                    "out.",
    'rubble.more': "Something else squirms out of the rubble.",
}


def w(key):
    return W(key, A)


def place(F):
    F.put('rt_rubble_crags', (X0, 14), None, face='s', blocks=True, solid=False,       # (centred on its cells)
          tag='rubble_crags')
    F.put('rt_rubble_ramp', (X0, 16), None, face='s', blocks=False, solid=False,
          tag='rubble_ramp')
    F.tag('rubble_holes', *HOLES)
    F.tag('rubble_line', *[(x, y) for x in LINES for y in range(14, 18)])
    out = {'as': 'rubble_out'}
    F.trigger({"type": "enter", "name": "rubble_line"}, [
        flag('rt_a_rubble_stirs'), msg(w('rubble.stirs'), 'warn'), fx('sound', id='chatter_alert'),
        fx('spawn', tag='rubble_holes', actor='roach', count=3, delay=0.6, **out),
        fx('spawn', tag='rubble_holes', actor='rt_worm', count=2, delay=1.6, **out),
        fx('spawn', tag='rubble_holes', actor='chatterpillar', count=1, delay=2.8, **out)], once=True)
    F.T.append(dict(maker=['roach', 'rt_worm', 'roach'], at=[57, 16], every=20, zone='rubble',
                    when='rt_a_rubble_stirs', max=3, say=w('rubble.more'), tag='rubble_maker'))
    return [ZONE]
