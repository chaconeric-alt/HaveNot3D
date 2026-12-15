"""kits_robotorium_refuge.py - Concourse A's third round of pieces (Eric's playtesters, 15 Dec): the lock beside a back
room's door that turns the room into a refuge ("a locking panel by each door in the back rooms"), and the Insult
Composer's scoreboard, hung from the Court's ceiling, on which its insults are typed out and voted on ("graphics
suggesting some kind of scoring or voting mechanism"). Its crawl round the Composer's spire is the Balance Engine's
"band" (kits_robotorium.py), drawn by the engine (PropFeed).

Every piece faces -Y with its back at +Y, standing on the floor at z = 0; a wall piece's face is at y = 0 and what is
behind it (in the wall) at +Y.
"""
import math
from mz import Mesh

MATS = {
    'rt_lockbox':   dict(color=(0.2, 0.22, 0.26), metal=0.6, rough=0.4, shader='worn', grime=0.45),
    'rt_board':     dict(color=(0.05, 0.05, 0.07), metal=0.4, rough=0.5),
}
SW, SH = 7.2, 4.05          # the scoreboard's screens, 16:9: big enough to read from down the arcade
BZ = 6.9                    # the bottom of its frame above the floor: over the Composer's gallery, which crosses the
                            # arcades' line at 4 to 5 m, as seen from down the West Arcade
TOP = 12.0                  # the Court's ceiling, where its cables are hung from


def P(m, name, solid=None, **meta):
    d = dict(type='prop', name=name, **meta)
    if solid:
        d['solid'] = solid
    return dict(objects=[m.to_object()], meta=d)


def door_lock():
    """A refuge's lock: a steel box on the wall at shoulder height, hazard-striped round its face, a big mushroom button
    in the middle, and over it a padlock lit in the door's own colour (the 'lock' surfaces: the engine shows its door's
    lamp on them), the shackle open while the door is."""
    m = Mesh('rt_door_lock')
    z = 1.35
    m.box((0.34, 0.1, 0.52), at=(0, -0.05, z), mat='rt_lockbox', bevel=0.02)
    for k in range(7):                                             # the hazard border round its face, top and bottom
        for zz in (z + 0.235, z - 0.235):
            m.box((0.048, 0.012, 0.04), at=(-0.144 + k * 0.048, -0.104, zz), mat='hazard' if k % 2 == 0 else 'hull_dark')
    for k in range(9):                                             # and up its sides
        for xx in (-0.15, 0.15):
            m.box((0.036, 0.012, 0.05), at=(xx, -0.104, z - 0.2 + k * 0.05), mat='hazard' if k % 2 == 0 else 'hull_dark')
    m.box((0.26, 0.012, 0.42), at=(0, -0.106, z), mat='rt_lockbox')
    m.cyl(0.07, 0.04, at=(0, -0.13, z - 0.08), rot=(90, 0, 0), mat='hull_dark', seg=16)        # the button's collar
    m.ball(0.065, at=(0, -0.16, z - 0.08), mat='glow_red', seg=14)                              # the button
    m.box((0.1, 0.02, 0.08), at=(0, -0.125, z + 0.1), mat='lock', bevel=0.01)                  # the padlock's body
    m.tube([(-0.032 + 0.064 * (1 - math.cos(a)) / 2, -0.125, z + 0.14 + 0.05 * math.sin(a)) for a in
            [math.pi * i / 10 for i in range(11)]], 0.009, mat='lock', seg=6)                  # its shackle
    return P(m, 'Door Lock', (0.4, 1.0, 0.16), mount='wall', blocks=False, focus=(0, -0.15, z - 0.08))


def insult_board():
    """The Insult Composer's scoreboard: two screens back to back in a black frame lit along its top and bottom, hung on
    four cables from the Court's ceiling, high over the floor in the arcades' line: one face down the West Arcade, the
    other down the East.
    The engine draws on its two faces ('front', 'back'): the insult being composed, and the focus group's vote."""
    m = Mesh('rt_insult_board')
    fw, fh, fd = SW + 0.3, SH + 0.34, 0.36
    zc = BZ + fh / 2
    m.box((fw, fd, fh), at=(0, 0, zc), mat='rt_board', bevel=0.04)
    for s in (-1, 1):
        m.box((SW, 0.02, SH), at=(0, s * (fd / 2 + 0.005), zc), mat='screen')
        for zz in (BZ + 0.06, BZ + fh - 0.06):                       # its lit edges, top and bottom
            m.box((fw - 0.1, 0.03, 0.05), at=(0, s * (fd / 2 + 0.01), zz), mat='glow_amber')
    for sx in (-1, 1):
        for sy in (-1, 1):                                           # its cables, to the ceiling
            m.cyl(0.015, TOP - (BZ + fh), at=(sx * (fw / 2 - 0.25), sy * 0.1, (BZ + fh + TOP) / 2), mat='rt_steel', seg=6)
            m.box((0.12, 0.12, 0.06), at=(sx * (fw / 2 - 0.25), sy * 0.1, BZ + fh + 0.03), mat='rt_steel')
    pics = {'front': dict(at=(0, -(fd / 2 + 0.02), zc), size=(SW, SH), tilt=0, glow=1.0),
            'back': dict(at=(0, fd / 2 + 0.02, zc), size=(SW, SH), tilt=0, turn=180, glow=1.0)}
    return P(m, 'The Insult Composer\'s Scoreboard', None, blocks=False, pictures=pics)


PROPS = {'rt_door_lock': door_lock, 'rt_insult_board': insult_board}
