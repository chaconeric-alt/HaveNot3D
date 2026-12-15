"""robotorium_a_refuge.py - Concourse A's back rooms as refuges (Eric's playtesters, 15 Dec: "take refuge in the back
rooms by entering, locking the door behind them, and then sneaking out once the monsters & robots had gotten sick of
looking for them ... a locking panel by each door in the back rooms that, if pressed, locks that specific door until
it's pressed again"; "Monsters from the central plaza area should return to the central plaza when they get tired of
waiting").

A lock (`rt_door_lock`, "use" "lock") beside every door of every back room, on the room's side, on the wall the door is
in, in the cell next to the door's: one press seals that door, the next takes the seal off (whatever key or flag it had
stays); its lamp is the door's. Nothing that walks gets through a sealed door, and a monster that cannot reach the one
it is after searches as near as it can get, gives up, and goes back where the level put it ("home", every fighter
here that keeps no beat): the Court's to the Composer. The safe rooms keep their bolts (robotorium_a_back.py); the
corridors, stairs, vents and the rim are no refuge. Run after the things are placed (robotorium_a.build).
"""
from robotorium_kit import W
import robotorium_a_plan as P

A = 'a'
REFUGES = ('receiving', 'cust_stock', 'compactor', 'em_stock', 'kitchen', 'footfall', 'backstage', 'agreement',
           'printfarm', 'switchboard', 'hotbox', 'dentshop', 'toilets', 'couture_stock', 'feed', 'receipts',
           'meatdrag_ws', 'dept_stock')
STEP = {'n': (0, -1), 's': (0, 1), 'w': (-1, 0), 'e': (1, 0)}
ALONG = 1.4                 # metres from the middle of its cell towards the door: beside the doorway, not in it

WORDS = {
    'lock.lock': "Lock this door",
    'lock.unlock': "Unlock this door",
    'lock.locked': "LOCKED. The bolts go home with a clunk. Nothing that walks gets through this door until you "
                   "unlock it, and neither do you.",
    'lock.unlocked': "UNLOCKED. The bolts slide back. Have a productive day.",
}


def w(key):
    return W(key, A)


def _doors(F, x, y, wd, ht):
    """The doors in the walls round a room: [(door cell, the wall it is in, the room's cell inside it)]."""
    out = []
    for i in range(x, x + wd):
        out += [((i, y - 1), 'n', (i, y)), ((i, y + ht), 's', (i, y + ht - 1))]
    for j in range(y, y + ht):
        out += [((x - 1, j), 'w', (x, j)), ((x + wd, j), 'e', (x + wd - 1, j))]
    return [d for d in out if 'door' in F.legend.get(F.g[d[0][1]][d[0][0]], {})]


def _beside(F, rect, door, wall, inside):
    """Where the lock goes: the room's cell next to the door's inside cell, along the same wall, whose own wall there
    is solid; and how far along towards the door. None if neither side has one."""
    x, y, wd, ht = rect
    sx, sy = STEP[wall]
    for d in ((1, 0), (-1, 0)) if wall in 'ns' else ((0, 1), (0, -1)):
        c = (inside[0] + d[0], inside[1] + d[1])
        if not (x <= c[0] < x + wd and y <= c[1] < y + ht):
            continue
        if F.g[c[1] + sy][c[0] + sx] != '#':
            continue
        return c, -ALONG * (d[0] + d[1])
    return None


def place(F):
    rooms = {r[0]: r[2:6] for r in P.NORTH + P.SOUTH}
    n = 0
    for key in REFUGES:
        rect = rooms[key]
        for door, wall, inside in _doors(F, *rect):
            at = _beside(F, rect, door, wall, inside)
            if at is None:
                continue
            F.put('rt_door_lock', at[0], wall, along=at[1], tag='refuge_lock',
                  use=dict(type='lock', door=list(door), prompt=[w('lock.lock'), w('lock.unlock')],
                           said=[w('lock.locked'), w('lock.unlocked')]))
            n += 1
    for t in F.T:                                     # every fighter that keeps no beat goes home when it gives up
        if t.get('actor') and not t.get('station') and not t.get('patrol') and not t.get('off_duty'):
            t['home'] = True
    return n
