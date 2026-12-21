#!/usr/bin/env python3
"""good_fences.py - writes games/havenot/levels/good_fences.json: Good Fences, an Age of Wonders level played like a Doom or
Quake one (Eric, 21 Dec: "a beautiful Age of Wonders environment leaning into its colorful and chaotic story ... like a
Quake or Doom level, focusing on interesting tactical environments and challenges with story elements told exclusively
through items and architecture"). Threat 2. No terminals, no signs, no radio, nobody to talk to, no intro.

What the place says, to whoever looks (the books: the one thing the Machines could not deliver was "the real,
un-simulated esteem of other men"):
  Two neighbours lived either side of one small kitchen. They quarrelled over the fence. In an age when anything could
  be had for the wanting, each wanted to be told he had won, so the fence and the statues beside it grew (read the garden
  from the kitchen door south: gnome, statue, colossus; pickets, hedge, brick, battlement, cliff), and the houses, which
  are one plan mirrored, grew round them. Upstairs in each, the only worn thing is a chair at the window that faces the
  other's. The Sun rehearsed an apology on a stage dressed as the kitchen, one front-row seat kept empty; the Moon wrote
  it down nine thousand times and posted none, and pointed his telescope across the way. Each kept a hidden way through to
  the kitchen, and walked it bare, and stopped at its window. Then an invitation and a yes: both dressed, both parcels
  tied, every clock stopped at two minutes to seven, the Day the Domes Went Dark. The servants never heard about any of it.

57 x 34 cells, storeys 0 and 1 (halls three high). The player lands south, sees the kitchen door at the far end of the
garden with its gold keyhole and its silver one, and may go either way first.
  THE SUN HOUSE (west; heat, crowds): the Hall of Noon, a sundial: eight jets round the captive sun fire one after the
    other, so the safe shadow goes round and the fight goes round with it. The bedroom over the front door is locked until
    the show goes on: the lever on the theatre's stage, and the whole audience gets up.
  THE MOON HOUSE (east; water, height): the Hall of Tides, a pool whose charge runs outward in rings; dry round the edge
    but under the gallery's guns. The way up is the Observatory's ramps, among moths. Taking the key puts the lights out.
  Each house's guns hurt the other's servants most (shot and shell the Moon's, energy the Sun's), and the two are at war:
    a crossfire is a thing to use. Each half heart opens its house's lift, a short way out. With both, the two houses'
    champions meet in the garden, over the player. When both are down the war is over, the servants stand down, and the
    kitchen door opens.

    python3 tools/levels/good_fences.py
"""
import levelkit as lk
from asylum_kit import flag, fx

W, H = 57, 34
AX = 28                                                  # the property line: x' = 56 - x is the same place next door
META = lk.models('hightech', 'fittings', 'loot', 'robots', 'arms', 'wonders')
T = lk.Things(META, gap=0.25)
LEG = lk.Legend()
g, up = lk.grid(W, H), lk.grid(W, H)
rooms, up_rooms, tags, triggers = [], [], {}, []
LOW, DROP, SKY, POOL = (LEG.letter(s) for s in ({'solid': True, 'tall': 1}, {'drop': True}, {'sky': True}, {'fluid': True}))
MIRROR = {'e': 'w', 'w': 'e', 'n': 'n', 's': 's'}


def side(house, x, w=1):
    """A west-house x (of something w wide) in the house asked for."""
    return x if house == 'sun' else 2 * AX - x - (w - 1)


def way(house, f):
    return f if house == 'sun' else MIRROR[f]


def room(name, x, y, w, h, style, height=1, lamps=2, upstairs=False, carve=True, **kw):
    if carve:
        lk.carve(up if upstairs else g, x, y, w, h)
    r = lk.room(name, x, y, w, h, style, height=height, **kw)
    if lamps:
        r['lights'] = lk.lights_for(x, y, w, h, None, lamps)
    (up_rooms if upstairs else rooms).append(r)
    return r


def door(x, y, model, m=None, **spec):
    spec.setdefault('style', 'wd_moon_hall' if model.endswith('moon') else 'wd_sun_hall' if model.endswith('sun') else 'wd_kitchen')
    (g if m is None else m)[y][x] = LEG.letter(dict(door=model, **spec))


def window(x, y, m=None, model='wd_window_cottage', **kw):
    (g if m is None else m)[y][x] = LEG.letter(dict(window=model, **kw))


def tag(name, *cells):
    lk.tag(tags, name, *cells)


def chest(house, at, wall, loot, floor=0, **kw):
    return T.put('wd_chest_' + house, at, wall, floor=floor,
                 use=dict(type='cache', prompt='Open the chest', loot=[dict(item=i) for i in loot]), **kw)


def on(typ, name, do, **kw):
    triggers.append(dict(on=dict(type=typ, name=name), do=do, **{'once': True, **kw}))


# ================================================================ the ground: rock, sky, the island
for y in range(0, 6):                                    # the cottage and its passages stand one storey, sky over them
    for x in range(20, 37):
        g[y][x] = LOW
lk.carve(g, 20, 6, 17, H - 6, DROP)
lk.carve(g, 22, 6, 13, 21, SKY)                          # the garden's island
lk.carve(g, 28, 27, 1, 2, SKY)                           # the bridge to it, and the landing
lk.carve(g, 26, 29, 5, 3, SKY)
for house in ('sun', 'moon'):
    x = side(house, 20, 2)
    lk.carve(g, x, 16, 2, 1, SKY)                        # each house's bridge, four metres wide, no rail
    room('The %s Bridge' % house.title(), x, 6, 2, H - 6, 'wd_%s_face' % house, height=3, lamps=0, carve=False)
room('The Landing', 22, 27, 13, 7, 'wd_landing', height=3, lamps=0, carve=False)
room('The Garden', 22, 6, 13, 21, 'wd_garden', height=3, lamps=0, carve=False)

# ================================================================ the kitchen, and the two hidden ways to it
room('The Kitchen', 27, 3, 3, 2, 'wd_kitchen')
door(28, 5, 'door_wd_kitchen', flag='wd_peace', need='two halves of one thing, and some peace and quiet', tag='kitchen_door', tall=1)
window(26, 3)
window(30, 3)


# ================================================================ what both houses are: one plan, mirrored
def house_plan(h):
    s = lambda x, w=1: side(h, x, w)
    nm = 'Sun' if h == 'sun' else 'Moon'
    hall, rm = 'wd_%s_hall' % h, 'wd_%s_room' % h
    room('The %s Door' % nm, s(15, 4), 14, 4, 5, hall)
    room('The Hall of Noon' if h == 'sun' else 'The Hall of Tides', s(5, 9), 11, 9, 11, hall, height=3, lamps=3)
    room('The Orangery' if h == 'sun' else 'The Letter Room', s(4, 11), 5, 11, 5, hall if h == 'sun' else 'wd_letters')
    room("The %s's Bedroom" % nm, s(15, 4), 14, 4, 5, rm, height=2, upstairs=True)
    room("The %s's Back Way" % nm, s(12, 14), 3, 14, 1, 'wd_passage', lamps=0)
    d = 'door_wd_' + h
    door(s(19), 16, d)
    door(s(14), 16, d)
    door(s(9), 10, d)
    door(s(12), 4, 'door_wd_secret_' + h)
    for y in (15, 16, 17):
        window(s(19), y, up, 'wd_window_' + h, style=hall)
    door(s(14), 16, d, up, tag='bedroom_' + h, **({'flag': 'wd_show', 'need': 'the show to go on'} if h == 'sun' else {}))
    # upstairs: the chair at the window, a cup used and a cup not, the bed slept in on one side, the coat ready
    T.put('wd_armchair_' + h, (s(18), 16), None, floor=1, face=way(h, 'e'), offset=[side_off(h, 0.7), 0, 0])
    T.put('wd_tea_table_' + h, (s(18), 16), None, floor=1, face='s', offset=[side_off(h, 0.9), 0, 1.3])
    T.put('wd_bed_' + h, (s(16), 18), 's', floor=1)
    T.put('wd_valet_' + h, (s(15), 14), 'n', floor=1)
    T.put('wd_clock', (s(17), 14), 'n', floor=1)
    T.put('wd_clock', (s(17), 14), 'n')
    T.item('wd_heart_' + h, (s(16), 16), floor=1, tag='heart_' + h)
    T.add(dict(lift=[0, 1], at=[s(18), 18], home=1, color=[1.0, 0.7, 0.3] if h == 'sun' else [0.5, 0.75, 1.0],
               lock=dict(flag='wd_gold' if h == 'sun' else 'wd_silver', need='someone upstairs')))
    up[18][s(18)] = '.'
    # the way through to the kitchen: walked bare, a cup left on the sill, the window at its end
    T.item('wd_cup_1' if h == 'sun' else 'wd_cup_2', (s(24), 3))
    T.put('chair_plain', (s(25), 3), None, face=way(h, 'e'), offset=[side_off(h, 0.9), 0, 0.6])
    tag('secret_' + h, (s(13), 3))
    tag('hall_' + h, *[(s(x), y) for x, y in ((6, 12), (6, 20), (12, 12), (12, 20))])
    tag('foyer_' + h, (s(16), 15), (s(16), 17))


def side_off(h, dx):
    return dx if h == 'sun' else -dx


house_plan('sun')
house_plan('moon')
decks = [dict(rect=[13, 11, 1, 11], level=1), dict(rect=[5, 11, 8, 1], level=1)]                      # the Sun's gallery
ramps = [dict(at=[5, 13], dir='n', **{'from': 0, 'to': 2}), dict(at=[5, 12], dir='n', **{'from': 2, 'to': 4})]
decks += [dict(rect=[43, 11, 1, 11], level=1), dict(rect=[44, 21, 8, 1], level=1)]                    # the Moon's

# ================================================================ THE SUN HOUSE
room('The Stage', 5, 28, 9, 3, 'wd_stage', height=2, lamps=2)
room('The Theatre', 4, 23, 11, 5, 'wd_theatre', height=2, lamps=2)
door(9, 22, 'door_wd_sun')
T.put('wd_orb_sun', (9, 16), None, face='s', tag='orb_sun', blocks=True)
RING = [(9, 14), (11, 14), (11, 16), (11, 18), (9, 18), (7, 18), (7, 16), (7, 14)]                    # the dial, clockwise
for k, at in enumerate(RING):
    T.trap('flame', at, period=5.6, on=1.5, phase=round(5.6 - k * 0.7, 2), damage=9, reach=2.0, ignore='robots', hear=9, tag='hazard')
T.put('wd_awards', (13, 20), 'e')
T.put('wd_topiary_sun', (5, 21), None, face='n')
T.put('wd_topiary_sun', (13, 21), None, face='n')
T.put('wd_lantern_sun', (13, 11), None, face='s')
T.actor('wd_footman_sun', (6, 18))
T.actor('wd_footman_sun', (12, 13))
T.actor('wd_footman_sun', (7, 11), floor=1)
T.actor('wd_footman_sun', (13, 19), floor=1)
T.actor('wd_footman_sun', (5, 11), floor=1)
T.actor('wd_footman_sun', (6, 15))
T.actor('wd_admirer_sun', (6, 20))
T.actor('wd_admirer_sun', (12, 20))
T.item('health', (13, 13), floor=1)
T.item('shells', (5, 11), floor=1)
chest('sun', (13, 11), 'n', ['armor', 'shells'], floor=1)
T.put('wd_topiary_sun', (15, 14), None, face='s')
T.put('wd_topiary_sun', (15, 18), None, face='n')
T.item('wd_pie_returned', (17, 14))
# the Orangery: three heliotropes that cover each other, planters to break their lines, the launcher at the back
T.actor('wd_admirer_sun', (6, 5))
T.actor('wd_admirer_sun', (12, 5))
for at in ((5, 6), (13, 6), (9, 5)):
    T.actor('wd_heliotrope', at, face='s')
for at in ((7, 8), (11, 8), (7, 6), (11, 6)):
    T.put('wd_flowerbed', at, None, face='s')
for at in ((4, 9), (14, 9), (4, 5)):
    T.put('wd_topiary_sun', at, None, face='s')
chest('sun', (4, 7), 'w', ['launcher', 'rockets', 'rockets'])
T.item('wd_rosette_1', (14, 7))
T.item('health', (6, 9))
# the Theatre: a standing ovation for an empty stage
for y in (24, 26):
    for x in (6, 7, 8, 10, 11, 12):
        T.put('wd_seat_row', (x, y), None, face='s', offset=[0, 0, 0.6], blocks=True)
T.put('wd_seat_kept', (9, 26), None, face='s', offset=[0, 0, 0.6])
T.item('wd_ticket', (9, 27))
for k, (x, y) in enumerate([(x, y) for y in (25, 27) for x in (6, 7, 11, 12)] + [(8, 25), (10, 25)]):
    T.actor('wd_admirer_sun', (x, y), face='s', asleep=True, still=True, tag='audience')
T.put('wd_stage_set', (8, 30), None, face='n', offset=[0, 0, 1.4], blocks=False)
T.put('wd_table_two', (9, 29), None, face='n')
T.put('wd_kitchen_chair_sun', (9, 29), None, face='w', offset=[1.2, 0, 0])
T.put('wd_kitchen_chair_moon', (9, 29), None, face='e', offset=[-1.2, 0, 0])
T.put('wd_lever', (12, 29), None, face='n', tag='lever',
      use=dict(type='effects', prompt='Pull', once=True, effects=[fx('open', tag='lever'), flag('wd_show')]))
T.item('wd_script', (10, 30))
T.item('shells', (6, 29))
T.item('health', (5, 30))
on('flag', 'wd_show', [fx('sound', id='door_heavy'), fx('lights', room='The Theatre', color=[1.0, 0.25, 0.2], energy=1.6),
                       dict(fx('wake', tag='audience'), delay=0.8), dict(fx('spawn', tag='theatre_door', actor='wd_footman_sun', count=2), delay=6.0)])
tag('theatre_door', (8, 23), (10, 23))
on('flag', 'wd_gold', [fx('quake', strength=0.4), fx('sound', id='alarm'),
                       fx('spawn', tag='hall_sun', actor='wd_admirer_sun', count=5), fx('spawn', tag='foyer_sun', actor='wd_footman_sun', count=2),
                       fx('spawn', tag='gallery_sun', actor='wd_footman_sun', count=2, level=1),
                       fx('spawn', tag='moon_raid', actor='wd_footman_moon', count=2)])
tag('moon_raid', (24, 13), (25, 17))
tag('gallery_sun', (9, 11), (13, 20))
tag('gallery_moon', (43, 12), (43, 13), (47, 21))
T.item('wd_invite', (16, 15), floor=1)

# ================================================================ THE MOON HOUSE
room('The Observatory', 42, 23, 11, 8, 'wd_moon_hall', height=3, lamps=3)
door(47, 22, 'door_wd_moon')
door(45, 22, 'door_wd_moon', up)
for y in range(13, 20):                                  # the pool, dry for a cell all round, the captive moon on its islet
    for x in range(44, 51):
        if (x, y) != (47, 16):
            g[y][x] = POOL
T.put('wd_orb_moon', (47, 16), None, face='s', tag='orb_moon', blocks=True)
for (x, y) in [(x, y) for y in range(13, 20) for x in range(44, 51)]:                                 # the tide runs outward
    d = max(abs(x - 47), abs(y - 16))
    if d and (x + y) % 2 == 0:
        T.trap('shock', (x, y), period=4.2, phase=round(4.2 - 0.8 * d, 2), damage=14, bare=True, ignore='robots', hear=7, tag='hazard')
T.put('wd_topiary_moon', (51, 21), None, face='n')
T.put('wd_topiary_moon', (51, 11), None, face='s')
T.actor('wd_footman_moon', (51, 14))
T.actor('wd_footman_moon', (51, 19))
T.actor('wd_footman_moon', (43, 13), floor=1)
T.actor('wd_footman_moon', (49, 21), floor=1)
T.actor('wd_footman_moon', (45, 21), floor=1)
T.actor('wd_moth', (45, 12))
T.actor('wd_moth', (47, 12))
T.actor('wd_moth', (49, 20))
T.item('cells', (46, 14))
T.item('health', (50, 18))
chest('moon', (43, 11), 'n', ['armor', 'cells'], floor=1)
T.put('wd_topiary_moon', (41, 14), None, face='s')
T.put('wd_topiary_moon', (41, 18), None, face='n')
T.item('wd_pie_returned_2', (39, 14))
# the Letter Room: blind corners between drifts of letters, admirers who hold the pen; the arc carbine on the desk's far side
T.put('wd_drafts', (47, 6), None, face='s', blocks=True)
T.put('wd_drafts', (51, 7), None, face='w', blocks=True)
T.put('wd_drafts', (43, 7), None, face='e', blocks=True)
for at in ((45, 8), (49, 5), (46, 5), (50, 9), (42, 9), (52, 5)):
    T.put('wd_paper_drift', at, None, face='s')
for at in ((45, 6), (49, 7), (44, 5), (50, 6)):
    T.actor('wd_admirer_moon', at)
T.actor('wd_footman_moon', (52, 8))
chest('moon', (52, 7), 'e', ['arc', 'cells', 'cells'])
T.item('wd_draft_1', (42, 6))
T.item('wd_draft_2', (48, 8))
T.item('wd_draft_3', (47, 5))
T.item('health', (42, 5))
# the Observatory: up the ramps round the walls, moths all the way, the telescope level and pointing next door
decks += [dict(rect=[42, 23, 11, 1], level=1), dict(rect=[52, 24, 1, 4], level=1), dict(rect=[42, 24, 1, 4], level=1)]
ramps += [dict(at=[52, 29], dir='n', **{'from': 0, 'to': 2}), dict(at=[52, 28], dir='n', **{'from': 2, 'to': 4})]
T.put('wd_telescope', (46, 27), None, face='w', blocks=True)
T.item('wd_log', (48, 28))
for x, y in ((44, 25), (50, 25), (44, 29), (50, 29)):
    T.put('wd_lantern_moon', (x, y), None, face='s')
T.actor('wd_footman_moon', (43, 29))
T.actor('wd_footman_moon', (52, 25), floor=1)
T.actor('wd_footman_moon', (42, 25), floor=1)
for at in ((45, 25), (49, 27), (47, 24), (51, 26), (44, 27), (49, 30)):
    T.actor('wd_moth', at)
T.item('cells', (42, 27), floor=1)
T.item('health', (43, 30))
T.item('shells', (50, 30))
on('flag', 'wd_silver', [fx('quake', strength=0.3), fx('sound', id='charge'), dict(fx('lights', room='*', on=False), delay=0.3),
                         fx('spawn', tag='hall_moon', actor='wd_moth', count=5), fx('spawn', tag='foyer_moon', actor='wd_admirer_moon', count=3),
                         fx('spawn', tag='gallery_moon', actor='wd_admirer_moon', count=3, level=1),
                         fx('spawn', tag='sun_raid', actor='wd_footman_sun', count=2)])
tag('sun_raid', (32, 15), (32, 17))
T.item('wd_reply', (40, 15), floor=1)

# columns: cover, and something to be small beside
for h in ('sun', 'moon'):
    s = lambda x: side(h, x)
    for at in ((6, 13), (12, 19)) if h == 'sun' else ((5, 12), (12, 20)):
        T.put('wd_column_%s_3' % h, (s(at[0]), at[1]), None, face='s', blocks=True)
    for at in ((6, 7), (12, 7)):
        T.put('wd_column_%s_1' % h, (s(at[0]), at[1]), None, face='s', blocks=True)
for x in (4, 14):
    for y in (24, 27):
        T.put('wd_column_sun_2', (x, y), None, face='s', blocks=True)
for at in ((44, 28), (50, 28), (47, 30)):
    T.put('wd_column_moon_3', at, None, face='s', blocks=True)
for h in ('sun', 'moon'):                                # each house built a stand to see over with, behind its own battlement
    s = lambda x, w=1: side(h, x, w)
    decks.append(dict(rect=[s(23, 2), 18, 2, 4], level=1))
    ramps.extend([dict(at=[s(23), 23], dir='n', **{'from': 0, 'to': 2}), dict(at=[s(23), 22], dir='n', **{'from': 2, 'to': 4})])
    rooms.insert(0, lk.room("The %s's Stand" % h.title(), s(23, 2), 18, 2, 6, 'wd_%s_stand' % h, height=3))
    T.actor('wd_footman_' + h, (s(24), 19), floor=1, tag='garden')
    T.put('wd_lantern_' + h, (s(23), 18), None, floor=1, face='s', offset=[side_off(h, -1.4), 0, -1.4])
chest('sun', (23, 19), None, ['shells', 'health'], floor=1, face='s')
chest('moon', (33, 19), None, ['cells', 'armor'], floor=1, face='s')

# ================================================================ THE GARDEN: a quarrel, from its beginning (north) to now (south)
FENCE = {9: 1, 10: 1, 11: 1, 12: 2, 13: 2, 14: 2, 15: 3, 17: 3, 18: 3, 19: 4, 20: 4, 21: 4, 23: 5, 24: 5, 25: 5}   # gaps at 16, 22
for y, n in FENCE.items():
    T.put('wd_fence_%d' % n, (AX, y), None, face='w', blocks=True)
for y, n in ((10, 1), (13, 2), (19, 3), (24, 4)):
    T.put('wd_rival_sun_%d' % n, (25, y), None, face='e', blocks=n > 1)
    T.put('wd_rival_moon_%d' % n, (31, y), None, face='w', blocks=n > 1)
T.put('wd_apple_tree', (AX, 8), None, face='n', offset=[0, 0, 0.6], blocks=True)
T.put('wd_bench', (AX + 1, 7), None, face='s', offset=[1.2, 0, -1.2])
for h in ('sun', 'moon'):
    s = lambda x: side(h, x)
    for at in ((23, 13), (26, 12), (26, 23)):
        T.put('wd_flowerbed', (s(at[0]), at[1]), None, face='e')
    for at in ((22, 15), (22, 17), (22, 7), (26, 26), (22, 25)):
        T.put('wd_lantern_' + h, (s(at[0]), at[1]), None, face=way(h, 'e'), offset=[side_off(h, -1.6), 0, {15: -1.4, 17: 1.4}.get(at[1], 0)])
    for at in ((23, 9), (26, 16), (23, 25), (27, 6)):
        T.put('wd_topiary_' + h, (s(at[0]), at[1]), None, face='s')
    for at, f in (((25, 11), 's'), ((26, 14), 's'), ((24, 15), 'e'), ((25, 18), 's'), ((26, 21), 'e'), ((25, 26), 's'), ((23, 8), 's')):
        T.put('wd_hedge', (s(at[0]), at[1]), None, face=f, blocks=True)
    for at in ((25, 12), (26, 17)):                      # well up the garden: the landing is the player's own to look from
        T.actor('wd_footman_' + h, (s(at[0]), at[1]), tag='garden')
T.actor('wd_heliotrope', (24, 11), face='e', tag='garden')
T.actor('wd_moth', (32, 12), tag='garden')
T.actor('wd_moth', (30, 14), tag='garden')
T.item('wd_rosette_3', (22, 25))
T.item('wd_rosette_2', (34, 9))
T.item('shells', (34, 25))
T.item('health', (22, 12))
T.item('health', (34, 20))
T.item('cells', (34, 14))
tag('regards_sun_spot', (24, 14))
tag('regards_moon_spot', (32, 14))
tag('regards_guard_sun', (23, 11), (23, 20))
tag('regards_guard_moon', (33, 11), (33, 20))
# the landing: two doormats' worth of welcome, and the first gun
T.add(dict(start=True, at=[28, 31], face='n'))
T.put('wd_lantern_sun', (26, 29), None, face='s')
T.put('wd_lantern_moon', (30, 29), None, face='s')
chest('sun', (26, 31), None, ['scattergun', 'shells'], face='n')
chest('moon', (30, 31), None, ['armor', 'health'], face='n')
# out over the edge: other people's islands, clouds under them, a Dome gone dark on the horizon
for model, at, off in (('wd_island_a', (28, 6), [-42, 9, -52]), ('wd_island_b', (28, 6), [44, 13, -46]), ('wd_island_c', (28, 6), [8, 24, -78]),
                       ('wd_island_c', (28, 30), [-66, 5, 70]), ('wd_island_b', (28, 30), [-20, -8, 95]), ('wd_island_a', (28, 30), [58, 10, 82]),
                       ('wd_dome', (28, 6), [-60, -20, -260]), ('wd_cloud', (28, 6), [-34, -8, -60]), ('wd_cloud', (28, 6), [40, -5, -52]),
                       ('wd_cloud', (28, 6), [6, 18, -120]), ('wd_cloud', (28, 30), [30, -9, 48]), ('wd_cloud', (28, 30), [-40, -12, 40]),
                       ('wd_cloud', (28, 16), [-34, -26, 14]), ('wd_cloud', (28, 16), [34, -28, -10]), ('wd_cloud', (28, 30), [2, 30, 130])):
    T.put(model, at, None, face='s', offset=off, blocks=False, beyond=True)

# ---------------------------------------------------------------- both halves: the champions, then peace
BOTH = [flag('wd_both')]
on('flag', 'wd_gold', BOTH, when='wd_silver')
on('flag', 'wd_silver', BOTH, when='wd_gold')
on('flag', 'wd_both', [fx('quake', strength=0.8), fx('sound', id='aa_horn'),
                       fx('spawn', tag='regards_sun_spot', actor='wd_regards_sun', count=1, **{'as': 'regards'}),
                       fx('spawn', tag='regards_moon_spot', actor='wd_regards_moon', count=1, **{'as': 'regards'}),
                       fx('spawn', tag='regards_guard_sun', actor='wd_footman_sun', count=2),
                       fx('spawn', tag='regards_guard_moon', actor='wd_footman_moon', count=2)])
on('clear', 'regards', [fx('peace', side='wd_sun', on=['wd_moon', 'player']), fx('peace', side='wd_moon', on=['wd_sun', 'player']),
                        flag('wd_peace'), fx('disable', tag='hazard'), fx('open', tag='kitchen_door'), fx('sound', id='unlock'), fx('lights', room='*', on=True)], when='wd_both')

# ---------------------------------------------------------------- the kitchen: laid for two, at two minutes to seven
T.put('wd_table_two', (28, 3), None, face='s', offset=[0, 0, 1.2], blocks=True, tag='table')
SIT = dict(type='effects', prompt='Sit down', effects=[fx('end', title='Two Minutes to Seven', text='You eat both slices.')])
T.put('wd_kitchen_chair_sun', (28, 3), None, face='e', offset=[-1.75, 0, 1.5], turn=-25, tag='seat_sun', use=SIT)      # pulled out
T.put('wd_kitchen_chair_moon', (28, 3), None, face='w', offset=[1.1, 0, 1.2], tag='seat_moon', use=SIT)               # tucked in
T.put('wd_range', (27, 3), 'n')
T.put('wd_clock', (28, 3), 'n')

LEVEL = {"id": "good_fences", "name": "Good Fences", "kit": "wonders", "style": "wd_kitchen", "threat": {"level": 2, "cleared": "wd_peace"},
         "ambient": [0.72, 0.62, 0.78], "ambient_energy": 0.42, "exposure": 1.0, "fog": {"color": [0.95, 0.62, 0.72], "density": 0.0016, "volumetric": False},
         "sky": {"top": [0.22, 0.3, 0.72], "horizon": [1.0, 0.62, 0.6], "ground": [0.75, 0.45, 0.7], "energy": 1.0, "fog": 0.0}, "far": 1200.0,
         "fall_text": "It is a long way down, and very beautiful.",
         "factions": {"wd_sun": {"name": "The Sun House", "hostile": ["player", "wd_moon"]}, "wd_moon": {"name": "The Moon House", "hostile": ["player", "wd_sun"]}},
         "fluid": {"level": 0.6, "color": [0.12, 0.4, 0.85, 0.62], "glow": 0.5, "lip": [0.78, 0.85, 0.95]},
         "legend": dict(LEG), "map": lk.rows(g), "rooms": rooms, "floors": [dict(level=1, map=lk.rows(up), rooms=up_rooms)],
         "decks": decks, "ramps": ramps, "tags": tags, "things": T, "triggers": triggers}
bad = lk.unhung(dict(LEVEL, map=[r.replace(LOW, '#') for r in LEVEL['map']]), META)       # (low rock is rock)
if bad:
    raise SystemExit('nothing behind: %s' % bad)
lk.write(LEVEL, ensure_ascii=False)
print('\n'.join(LEVEL['map']))
print('wrote good_fences: %d things' % len(T))
