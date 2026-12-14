"""kits_lounge_sets.py - the lounge kit (kit `lounge`, tag ln) put together: its pieces, materials and schemes, and the
sets its pieces are laid out in (the kit's `sets`, SPEC 2.3; Eric, 14 Dec: "furniture within them should be arranged
to work together (versus individual pieces sitting isolated)").

A set is one level thing ({"set": id, "at", "face", "scheme"}) that makes all its pieces where they stand to one
another, so a lounge reads as a lounge: chairs round a table, seats facing a screen, a lamp at the end of a sofa, a
rug under them and a light hung over their middle. Each set says how many cells it covers ("cells": [across, deep],
as a model's) and whether it stands with its front or its back against a wall ("against"); each piece where it stands
from the set's middle ("at": [x, z] in metres in Godot's frame: x across, z towards the set's front, the way it faces)
and which way it turns from the set's facing ("turn", degrees). A piece hung on a wall stands on the wall's face; one
hung from the ceiling is hung at the ceiling's height there.

Eric, 14 Dec, on how a lounge is laid out: in a small room, "the seats, sofas, and artwork against the walls, the
table in the middle, and room to walk easily between" (the furnishing does that with no set: a purpose's "small");
in a large room, "all the furniture close together in a large open space (not necessarily the middle) and some kind
of stand or partial wall for art, screens or windows. Plenty of room to avoid the furniture assembly entirely -- but
possible to thread between tables and chairs with careful walking" (the island sets); or "a central view screen or
window against a wall and the tables, chairs, clustered near it with just enough room to walk between them" (the sets
against a wall). Between a set's seats and tables there is 0.85 to 1.1 m (the player is 0.8 m across): room to thread
through, walking carefully.

  ln_island        2 x 2 cells, in the open: a curved partition with a screen facing the seats and a picture on its
                   back, the sofa facing it across the coffee table, an armchair either side turned to it, lamps at
                   the sofa's ends, the long rug, the halo over them.
  ln_island_view   the same round a partition with a window onto another world.
  ln_conversation  2 x 2 cells, in the open: the curved sofa round the coffee table, two pod chairs across it, an end
                   table and lamp at each end of the sofa, the round rug, the halo light over it (the first picture).
  ln_view          2 x 2 cells, its front against a wall: the panoramic window centred on the wall, two bistro tables
                   with their shell chairs in front of it, the sofa behind them facing it, lamps, the cluster of lit
                   discs over them.
  ln_media         2 x 2 cells, its front against a wall: the wall display on the wall, the sofa facing it across the
                   coffee table, an armchair either side turned to it, lamps at the sofa's ends, the long rug, the
                   ellipses over it (the second).
  ln_meeting       1 cell, in the open: the round meeting table, four shell chairs round it, the small rug, the
                   cluster of discs over it (the fifth).
  ln_nook          1 cell, its back against a wall: two armchairs turned a little to each other, the end table and
                   lamp behind them, the arc lamp reaching over one, the small rug (the third's corner).

    MZ_KITS=lounge python3 build_all.py"""
import math
import kits_lounge
import kits_lounge_wall
import kits_lounge_stands
from lounge_parts import materials, kit_schemes


def face_to(x, z, tx=0.0, tz=0.0):
    """The turn that faces a piece at (x, z) towards (tx, tz): a piece's front is +z, turned by Godot's yaw."""
    return round(math.degrees(math.atan2(tx - x, tz - z)), 1)


def _piece(prop, x, z, turn=0.0, **more):
    d = dict(prop=prop, at=[round(x, 3), round(z, 3)])
    if turn:
        d['turn'] = turn
    d.update(more)
    return d


def _conversation():
    cz = 0.1                                     # the sofa's arc is centred here, on the table
    out = [_piece('ln_rug_round', 0, 0.15), _piece('ln_table_round', 0, cz), _piece('ln_sofa_arc', 0, cz - 2.0, solid=False)]
    for s in (-1, 1):
        a = math.radians(42)                       # far enough apart to walk between them to the table
        x, z = s * 1.85 * math.sin(a), cz + 1.85 * math.cos(a)
        out.append(_piece('ln_chair_egg', x, z, face_to(x, z, 0, cz)))
        a2 = math.radians(62)
        out.append(_piece('ln_table_end', s * 2.0 * math.sin(a2), cz - 2.0 * math.cos(a2)))
    out.append(_piece('ln_light_ring', 0, cz))
    return dict(name='Conversation Pit', cells=[2, 2], pieces=out)


def _media():
    out = [_piece('ln_wall_display', 0, 3.99, 180), _piece('ln_rug', 0, 0.7), _piece('ln_sofa', 0, -1.1),
           _piece('ln_table_round', 0, 0.85)]
    for s in (-1, 1):
        out.append(_piece('ln_chair_lounge', s * 2.2, 0.95, face_to(s * 2.2, 0.95, 0, 2.6)))
        out.append(_piece('ln_table_end', s * 1.78, -1.1))
    out.append(_piece('ln_light_swirl', 0, 0.6))
    return dict(name='Media Lounge', cells=[2, 2], against='front', pieces=out)


def _island(stand):
    out = [_piece('ln_rug', 0, 0.2), _piece(stand, 0, 2.35, 180, solid=False), _piece('ln_sofa', 0, -1.15),
           _piece('ln_table_round', 0, 0.85)]
    for s in (-1, 1):
        out.append(_piece('ln_chair_lounge', s * 2.2, 0.55, face_to(s * 2.2, 0.55, 0, 2.35)))
        out.append(_piece('ln_table_end', s * 1.8, -1.15))
    out.append(_piece('ln_light_ring', 0, 0.5))
    return dict(name='Lounge Island', cells=[2, 2], pieces=out)


def _view():
    out = [_piece('ln_view_wall', 0, 3.99, 180), _piece('ln_rug', 0, 0.6), _piece('ln_sofa', 0, -0.3)]
    for s in (-1, 1):
        tx, tz = s * 2.0, 2.25
        out.append(_piece('ln_table_bistro', tx, tz))
        for a in (120, 180, 240):                      # three chairs on the room's side of it
            x, z = tx + 0.95 * math.sin(math.radians(a)), tz + 0.95 * math.cos(math.radians(a))
            out.append(_piece('ln_chair_shell', x, z, face_to(x, z, tx, tz)))
        out.append(_piece('ln_table_end', s * 1.78, -0.3))
    out.append(_piece('ln_light_petals', 0, 1.4))
    return dict(name='View Lounge', cells=[2, 2], against='front', pieces=out)


def _meeting():
    out = [_piece('ln_rug_small', 0, 0), _piece('ln_table_meet', 0, 0)]
    for k in range(4):
        a = math.radians(45 + 90 * k)
        x, z = 1.22 * math.sin(a), 1.22 * math.cos(a)
        out.append(_piece('ln_chair_shell', x, z, face_to(x, z)))
    out.append(_piece('ln_light_petals', 0, 0))
    return dict(name='Meeting Table', cells=[1, 1], pieces=out)


def _nook():
    out = [_piece('ln_rug_small', 0, -0.9)]
    for s in (-1, 1):
        out.append(_piece('ln_chair_lounge', s * 0.72, -0.9, face_to(s * 0.72, -0.9, 0, 1.5)))
    out += [_piece('ln_table_end', 0, -1.55), _piece('ln_lamp_floor', 1.7, -1.6, 180)]
    return dict(name='Reading Nook', cells=[1, 1], against='back', pieces=out)


SETS = {'ln_island': _island('ln_partition_screen'), 'ln_island_view': _island('ln_partition_window'),
        'ln_conversation': _conversation(), 'ln_view': _view(), 'ln_media': _media(), 'ln_meeting': _meeting(),
        'ln_nook': _nook()}

PROPS = dict(kits_lounge.PROPS)
PROPS.update(kits_lounge_wall.PROPS)
PROPS.update(kits_lounge_stands.PROPS)
KITS = {'lounge': dict(mats=materials(), tiles={}, props=PROPS, meta={}, schemes=kit_schemes(), sets=SETS)}
