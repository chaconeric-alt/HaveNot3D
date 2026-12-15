"""robotorium_a_area_x.py - a look down into Area X (Eric's playtesters, 14 Dec: "would it be possible to 'look
down' on the weird, dimly lit 'area X' from the interior back rooms, to get a whisper of what might be down there").

Area X is two storeys down, under the north back of house and the court's north end, behind its sealed brass gate:
a low hall eight metres high (storeys -2 and -1), dim, its lamps mostly dead and the rest gone green. Between the
Heavy Fuel Kitchen and the Footfall Office the floor was never built: the Well, two cells wide and five long, drops
from the back of house's level to Area X's floor, and both rooms have glass along it (thin walls with windows: SPEC
4.2), so from either you look down past your feet into the dark. What is down there is only glimpsed: under the court
a column of light turning in its rings, mannequins standing round it facing in, one of them walking slowly round, cables
hanging out of the dark, the hum; and on the Well's floor, right under the glass, a figure pacing. There is no way
down from here.
"""
from robotorium_kit import W, msg
import levelkit as lk
import robotorium_a_plan as P

A = 'a'
HALL = (30, 1, 12, 9)                # Area X's hall on storey -2: x, y, w, h
WELL = (35, 1, 2, 5)                 # the Well, up to the back of house's floor
GLASS = {(34, 2): 'e', (34, 4): 'e', (37, 2): 'w', (37, 3): 'w', (37, 4): 'w'}     # windows onto the Well
WALLS = {(34, 1): 'e', (34, 3): 'e', (34, 5): 'e', (37, 1): 'w', (37, 5): 'w'}       # and the rest of its sides
GREEN = dict(dead=0.6, flicker=0.45, tint=[0.35, 1.0, 0.55, 0.85])


def w(key):
    return W(key, A)


def shape(F):
    """The thin walls and windows along the Well on storey 0 (whose cells there are the Well's air), and storey -2:
    the Well listed first, three storeys tall, then the hall. Returns the floor entry."""
    for (x, y), side in GLASS.items():
        F.g[y][x] = F.legend.letter({'walls': {side: 'window'}})
    for (x, y), side in WALLS.items():
        F.g[y][x] = F.legend.letter({'walls': {side: 'wall'}})
    g = lk.grid(P.W, P.H)
    rooms = []
    for name, (x, y, ww, hh), height in (('The Well', WELL, 3), ('Area X', HALL, 2)):
        lk.carve(g, x, y, ww, hh)
        r = lk.room(name, x, y, ww, hh, P.BOH, height=height)
        r['lights'] = dict(lk.lights_for(x, y, ww, hh, None, 3), **GREEN)
        rooms.append(r)
    return dict(level=-2, map=lk.rows(g), rooms=rooms)


def place(F):
    """What is glimpsed: the column of light under the court, the mannequins round it, the one that walks, the
    cables; and the first look down from each room."""
    deep = dict(floor=-2, beyond=True)                                     # (only ever seen: SPEC 4.5)
    F.put('gr_machine_core', (35, 6), None, face='s', tag='x_core', **deep)
    ring = ((34, 5, 's'), (37, 5, 's'), (33, 6, 'e'), (38, 6, 'w'), (33, 8, 'e'), (38, 8, 'w'), (34, 9, 'n'), (37, 9, 'n'))
    looks = ('rt_mannequin_blue', 'rt_mannequin_pink', 'rt_mannequin_stylish', 'rt_mannequin_yellow')
    for n, (x, y, face) in enumerate(ring):
        F.put(looks[n % 4], (x, y), None, face=face, tag='x_figure', **deep)
    F.tag('x_round', (35, 2), (36, 2), (36, 4), (35, 4))                  # pacing the Well's floor, under the glass
    F.put('rt_mannequin_stylish', (35, 2), None, face='e', solid=False, tag='x_walker',
          glide={"route": "x_round", "speed": 0.3}, **deep)
    for at in ((31, 3), (33, 2), (40, 2), (39, 7)):
        F.put('rt_wreck_cables', at, None, solid=False, tag='x_cables', **deep)
    F.tag('x_look_kitchen', (34, 2), (34, 4))
    F.tag('x_look_office', (37, 2), (37, 3), (37, 4))
    F.trigger({"type": "enter", "name": "x_look_kitchen"}, [msg(w('x.glimpse'), 'warn')], once=True)
    F.trigger({"type": "enter", "name": "x_look_office"}, [msg(w('x.glimpse_office'), 'warn')], once=True)
