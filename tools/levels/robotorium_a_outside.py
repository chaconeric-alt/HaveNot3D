"""robotorium_a_outside.py - Concourse A's outside (Eric's playtesters, 14 Dec: "windows that looked out on the
Wasteland ... parallax images of painted, wastelands, distant mountains and rocks, done in psychedelic, faintly
vapor-wave colors and styles. Bonus points if there's a helicopter pad. Super bonus points if windows are in some of
the exterior-facing back rooms and if the helicopter pad is accessible (open to the sky, etc. That would be exciting!
Falling off would be fatal!)").

The plate's outer wall (row 31) has windows in the rim's back rooms (`rt_outer_window`, each the wall's own face, its
reveal running through the wall to the plate's face) and the Overlook's glass, three storeys of it across the court's
south end (`rt_overlook_glass`, the Ledge behind its ground storey). Beyond the wall is open sky (SPEC 4.2: "drop"
cells, nothing under them, the plate's face drawn on them), and out from the Overlook, through a staff door, the
Shuttle Pad: a deck on the open sky ("sky" cells), no rail, the courtesy shuttle set down on it and left, the wind
across it now and then (the "gust" effect), a Mall Watch Arachno keeping it, whose shots knock you back. Off its edge it is 160 m to the desert.

The Wasteland itself is one prop on the pad, `rt_vista_wastes`: painted cards in rings round the plate at their real
distances (the far ranges at 2.6 km, mesas at 1.1 km, spires and ruins at 420 m), so they slide past one another as
you walk along the glass; the desert floor 160 m below; the pyramid's face sloping in under the edge
(tools/pictures/robotorium_a_wastes.py paints them).
"""
from robotorium_kit import W, msg, fx
import robotorium_kit as K
import robotorium_a_plan as P
from robotorium_a_talk import cache

A = 'a'
PAD = (33, 32, 6, 5)                 # the Shuttle Pad: x, y, w, h (six cells by five: 24 by 20 m)
RING = 2                             # open sky round it, cells
PAD_DOOR = (35, 31)                  # through the Overlook's glass, from the court
RIM_WINDOWS = (3, 5, 10, 14, 23, 25, 46, 49, 58, 63, 66, 69)       # the rim's back rooms (clear of its signs and holes)
OVERLOOK = range(30, 42)             # the court's south wall
FAR = 4500.0                         # how far the camera sees here (the level's "far"): the view's cards to 3.2 km off
SKY = {"top": [0.09, 0.04, 0.22], "horizon": [1.0, 0.5, 0.55], "ground": [0.2, 0.08, 0.22], "energy": 1.0, "fog": 0.0}


def w(key):
    return W(key, A)


def shape(F):
    """Rows 32 on: outside. The pad first (its room listed first, so its cells are its own), then the open sky along
    the plate's whole face and round the pad; the rest is void."""
    x0, y0, pw, ph = PAD
    F.room('The Shuttle Pad', x0, y0, pw, ph, 'rt_helipad', height=3)
    F.room('Outside the Plate', 0, P.INSIDE, P.W, P.H - P.INSIDE, 'rt_outside', height=3)
    for y in range(P.INSIDE, P.H):
        for x in range(P.W):
            F.g[y][x] = ' '
    drop = F.legend.letter({'drop': True})
    sky = F.legend.letter({'sky': True})
    for x in range(P.W):
        F.g[P.INSIDE][x] = drop                                      # all along the plate's face
    for y in range(y0, y0 + ph + RING):
        for x in range(x0 - RING, x0 + pw + RING):
            F.g[y][x] = drop
    for y in range(y0, y0 + ph):
        for x in range(x0, x0 + pw):
            F.g[y][x] = sky
    F.door(*PAD_DOOR, door='door_bk_blast', flag='rt_staff_badge', need=w('pad.need'), tag='pad_door')


def place(F):
    windows(F)
    pad(F)
    triggers(F)


def windows(F):
    """The rim's windows, and the Overlook's glass (the ground storey's bays either side of the pad's door, and all
    twelve bays on the two storeys over them)."""
    for x in RIM_WINDOWS:
        F.put('rt_outer_window', (x, 30), 's', tag='rim_window')
    for x in OVERLOOK:
        if (x, 31) != PAD_DOOR:
            F.put('rt_overlook_glass', (x, 30), 's', tag='overlook_glass')
        for s in (1, 2):
            F.put('rt_overlook_glass_up', (x, 30), 's', floor=s, tag='overlook_glass')
    F.T.sign(w('sign.overlook'), list(PAD_DOOR), 'n', 22, 3.6, list(K.ENAMEL), plate=K.NAVY_PLATE, over=True)
    F.T.sign(w('sign.pad'), list(PAD_DOOR), 's', 20, 3.6, list(K.RED), plate=K.YELLOW_PLATE, over=True)


def vista():
    """The Wasteland's pictures, by the view's places (kits_robotorium_outside.wastes_places)."""
    pics = {'ground': 'pictures/rt_waste_ground.jpg', 'ground_near': 'pictures/rt_waste_ground_near.jpg',
            'flank': 'pictures/rt_waste_flank.png', 'facade_w': 'pictures/rt_waste_facade.jpg',
            'facade_e': 'pictures/rt_waste_facade.jpg'}
    for k in range(6):
        pics['sky_%d' % k] = 'pictures/rt_waste_sky_%d.jpg' % k
        for layer in ('peaks', 'mesas', 'spires'):
            pics['%s_%d' % (layer, k)] = 'pictures/rt_waste_%s_%d.png' % (layer, k)
    return pics


def pad(F):
    """The Shuttle Pad: its markings and lights, the shuttle, the view (on the pad's middle, facing out), the
    floodlights, its guard (on its feet: a flyer would drift out over the open sky)."""
    x0, y0, pw, ph = PAD
    mid = (x0 + pw // 2 - 1, y0 + ph // 2)                             # the cell west of the deck's middle line
    F.put('rt_helipad_marks', mid, None, face='s', offset=[2.0, 0, 0], solid=False, tag='pad_marks')
    F.put('rt_vista_wastes', mid, None, face='s', offset=[2.0, 0, 0], solid=False, tag='wasteland', pictures=vista())
    F.put('rt_heli', (x0 + 3, y0 + 1), None, face='w', offset=[2.0, 0, 2.0], blocks=True, tag='shuttle',
          use=cache('shuttle', 'shuttle', ['rt_a_shuttle_box', 'health', 'cells', 'rt_volt_cola']))
    for at, face in (((x0, y0), 's'), ((x0 + pw - 1, y0), 's'), ((x0 + pw - 1, y0 + ph - 1), 'n')):      # (the windsock: south-west)
        F.put('rt_pad_flood', at, None, face=face, tag='pad_flood')
    F.actor('rt_mallwatch', (x0 + 1, y0 + 3), faction='robots', tag='pad_guard')   # its shots knock you back
    F.tag('on_pad', *[(x, y0) for x in range(x0, x0 + pw) if (x, y0) != (PAD_DOOR[0], y0)])


def triggers(F):
    x0, y0, pw, ph = PAD
    F.trigger({"type": "room", "name": "The Shuttle Pad"}, [msg(w('pad.first'), 'warn')], once=True)
    F.trigger({"type": "every", "secs": [11, 19]}, [fx('gust', dirs=['s', 'e', 'w'], speed=3.4, secs=1.7, lead=1.6,
                                                       say=w('pad.gust'), sound='rt_whoosh')])
    F.tag('overlook_view', *[(x, 30) for x in OVERLOOK if x not in (33, 35, 38)])
    F.trigger({"type": "enter", "name": "overlook_view"}, [msg(w('window.overlook'), 'info')], once=True)
    F.tag('rim_view', *[(x, 30) for x in RIM_WINDOWS])
    F.trigger({"type": "enter", "name": "rim_view"}, [msg(w('window.rim'), 'info')], once=True)
