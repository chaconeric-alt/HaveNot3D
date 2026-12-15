"""kits_robotorium_ground2.py - the Ground Floor's second round of pieces (Eric's playtesters, 14 Dec): the Returns
Cage's bank of small lockers (a carcass of nine compartments, each locker's door a piece of its own so it opens by
itself, and the signal lamps over them, green and red, shown and hidden by the level), the unused banks beside it, and
the Server Hall's security cage that lifts into the ceiling, with the wall hatches the roaches wait behind.

The lockers are 18 by 12 inches (0.44 by 0.28 m inside a frame of 5 cm), three by three on a cabinet, their compartments
0.66, 0.99 and 1.32 m up; a door's model stands on the floor under it (so what comes out of it falls from where a
locker's does) and says where the eye picks it out (`focus`) and where its number is lettered (`screen`, big on the
door itself, on its part so it swings with it). Every piece faces -Y with its back at +Y."""
from mz import Mesh

COLS = (-0.49, 0.0, 0.49)            # the compartments' middles across the bank
ROWS = (0.66, 0.99, 1.32)            # ... and up it
CW, CH = 0.44, 0.28                  # a compartment's opening
FRONT = -0.25                        # the bank's face
DEPTH = 0.5


def _carcass(m):
    """The cabinet, its frame of stiles and rails, the header band, and a lamp housing up and right of every
    compartment (a dead lens: the level hangs the lit ones over them)."""
    m.box((1.56, DEPTH, 0.46), at=(0, 0, 0.27), mat='hull_dark', bevel=0.02)                 # the cabinet under it
    m.box((1.5, 0.02, 0.06), at=(0, FRONT - 0.005, 0.07), mat='hazard')
    m.box((1.56, DEPTH, 0.03), at=(0, 0, 0.5), mat='rt_steel')
    m.box((1.56, 0.04, 0.98), at=(0, -FRONT - 0.02, 0.99), mat='hull_dark')                   # the back
    for x in (-0.76, -0.245, 0.245, 0.76):                                                     # stiles
        m.box((0.05, DEPTH, 0.99), at=(x, 0, 0.995), mat='rt_steel')
    for z in (0.505, 0.825, 1.155, 1.485):                                                      # rails
        m.box((1.56, DEPTH, 0.05), at=(0, 0, z), mat='rt_steel')
    for x in COLS:
        for z in ROWS:
            m.box((CW, 0.02, CH), at=(x, -FRONT - 0.05, z), mat='rt_void')                      # the dark inside
            m.cyl(0.03, 0.02, at=(x + 0.245, FRONT - 0.005, z + 0.165), rot=(90, 0, 0), mat='rt_lamp_dead', seg=10)
    m.box((1.6, DEPTH + 0.04, 0.26), at=(0, 0, 1.64), mat='rt_navy', bevel=0.02)              # the header
    m.box((1.4, 0.01, 0.05), at=(0, FRONT - 0.025, 1.64), mat='rt_yellow')
    return m


def return_bank():
    """The Returns Cage's bank: nine compartments open at the front (their doors are pieces of their own)."""
    m = _carcass(Mesh('rt_return_bank'))
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Returns Locker Bank', solid=(1.6, 1.78, DEPTH)))


def return_bank_shut():
    """An unused bank beside it: every door shut and flush, its lamps dead, OUT OF SERVICE taped across it."""
    m = _carcass(Mesh('rt_return_bank_shut'))
    for x in COLS:
        for z in ROWS:
            m.box((CW - 0.01, 0.025, CH - 0.01), at=(x, FRONT - 0.012, z), mat='hull', bevel=0.006)
            m.box((0.012, 0.03, 0.07), at=(x + 0.17, FRONT - 0.03, z), mat='chrome')
    m.box((1.62, 0.01, 0.08), at=(0, FRONT - 0.05, 1.1), rot=(0, -14, 0), mat='hazard')       # the tape
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Returns Locker Bank (out of service)',
                                                   solid=(1.6, 1.78, DEPTH)))


def return_door(row):
    """One locker's door, for the compartment in row `row` (0 the bottom): a navy steel door hinged at its left with a
    chrome pull at its right, swinging open (its part "door"); the model stands on the floor under it."""
    def make():
        z = ROWS[row]
        d = Mesh('door')
        d.box((CW - 0.01, 0.025, CH - 0.01), at=(0, FRONT - 0.012, z), mat='rt_navy', bevel=0.006)
        d.box((CW - 0.08, 0.027, 0.012), at=(0.02, FRONT - 0.013, z + 0.08), mat='rt_steel')
        d.box((0.016, 0.04, 0.08), at=(0.17, FRONT - 0.035, z), mat='chrome', bevel=0.004)
        hinge = (-(CW - 0.01) / 2, FRONT - 0.012, z)
        return dict(objects=[d.to_object(origin=hinge)],
                    meta=dict(type='prop', name='Returns Locker', time=0.45, blocks=False,
                              parts={'door': dict(rot_axis=(0, 0, 1), rot_deg=-110)},
                              focus=(0.0, FRONT - 0.03, z),
                              # its number, big and yellow on the door itself, swinging with it (Eric, 15 Dec)
                              screen=dict(at=(-0.05, FRONT - 0.0155, z - 0.02), size=(0.16, 0.16), height=0.14,
                                          color=(1.0, 0.85, 0.25), part='door')))
    return make


def signal(name, mat):
    """A signal lamp's lit lens, hung by the level over a locker's dead one (green: something in it, free to take;
    red: something in it, locked)."""
    def make():
        m = Mesh(name)
        m.ball(0.034, at=(0, -0.006, 0), mat=mat, seg=10, scale=(1, 0.55, 1))
        return dict(objects=[m.to_object()], meta=dict(type='prop', name='Signal Lamp', blocks=False))
    return make


def security_cage():
    """The Server Hall's security cage, two cells square round the valuable racks: a steel track on the floor with a
    hazard band, and the cage itself (its part "cage": corner and middle posts, a top rail and a kick rail, close bars
    between, SECURITY plates) that lifts 2.2 m on its switch, into the ceiling, the bottom of it over a head (`clears`:
    lifted, it stops nothing)."""
    m = Mesh('rt_security_cage')
    h = 3.7                                                         # half its width
    for s in (-1, 1):
        m.box((2 * h + 0.12, 0.12, 0.05), at=(0, s * h, 0.025), mat='rt_steel')
        m.box((0.12, 2 * h, 0.05), at=(s * h, 0, 0.025), mat='rt_steel')
        m.box((2 * h + 0.13, 0.04, 0.03), at=(0, s * (h + 0.07), 0.03), mat='hazard')
        m.box((0.04, 2 * h, 0.03), at=(s * (h + 0.07), 0, 0.03), mat='hazard')
    c = Mesh('cage')
    for (x, y) in ((-h, -h), (h, -h), (-h, h), (h, h), (0, -h), (0, h), (-h, 0), (h, 0)):
        c.box((0.1, 0.1, 2.85), at=(x, y, 1.47), mat='hull_dark')
    for z in (0.12, 1.4, 2.82):
        for s in (-1, 1):
            c.box((2 * h, 0.06, 0.07), at=(0, s * h, z), mat='rt_steel' if z < 2 else 'hull_dark')
            c.box((0.06, 2 * h, 0.07), at=(s * h, 0, z), mat='rt_steel' if z < 2 else 'hull_dark')
    n = 26
    for k in range(1, n):
        t = -h + 2 * h * k / n
        for s in (-1, 1):
            c.cyl(0.014, 2.7, at=(t, s * h, 1.47), mat='rt_steel', seg=4, smooth=False)
            c.cyl(0.014, 2.7, at=(s * h, t, 1.47), mat='rt_steel', seg=4, smooth=False)
    for s in (-1, 1):
        c.box((0.7, 0.02, 0.22), at=(1.85, s * (h + 0.04), 1.85), mat='rt_red')
        c.box((0.6, 0.022, 0.06), at=(1.85, s * (h + 0.045), 1.85), mat='rt_card')
    solids = [(0, 1.45, s * h, 2 * h + 0.1, 2.9, 0.12) for s in (-1, 1)] + \
             [(s * h, 1.45, 0, 0.12, 2.9, 2 * h + 0.1) for s in (-1, 1)]
    return dict(objects=[m.to_object(), c.to_object(origin=(0, 0, 0))],
                meta=dict(type='prop', name='Security Cage', cells=(2, 2), blocks=False, solids=solids, clears=True,
                          time=2.5, sound='door_heavy', parts={'cage': dict(move=(0, 0, 2.2))}))


def wall_hatch():
    """A service hatch low in the wall, its cover hinged at the bottom (its part "cover") and dropping open: what was
    asleep behind it comes out."""
    m = Mesh('rt_wall_hatch')
    m.box((0.9, 0.06, 0.66), at=(0, -0.03, 0.42), mat='hull_dark', bevel=0.02)
    m.box((0.78, 0.02, 0.54), at=(0, -0.055, 0.42), mat='rt_void')
    cv = Mesh('cover')
    cv.box((0.78, 0.03, 0.54), at=(0, -0.08, 0.42), mat='hull', bevel=0.01)
    for k in range(5):
        cv.box((0.6, 0.035, 0.025), at=(0, -0.085, 0.24 + k * 0.09), mat='rt_steel')
    return dict(objects=[m.to_object(), cv.to_object(origin=(0, -0.08, 0.15))],
                meta=dict(type='prop', name='Service Hatch', mount='wall', blocks=False, time=0.35,
                          parts={'cover': dict(rot_axis=(1, 0, 0), rot_deg=95)}))


def _item(m):
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def desk_gyro():
    """Locker 5's: the Balance Engine as a desk model, gold-plated, its ring round a spire on a black base."""
    m = Mesh('rt_ret_gyro')
    m.cyl(0.12, 0.04, at=(0, 0, -0.12), mat='hull_dark', seg=12)
    m.cyl(0.012, 0.26, at=(0, 0, 0.0), mat='gold', seg=6, r2=0.002)
    m.ring(0.09, 0.012, at=(0, 0, -0.02), rot=(20, 0, 0), mat='gold', seg=16, tseg=4)
    m.ring(0.065, 0.008, at=(0, 0, -0.02), rot=(-25, 30, 0), mat='gold', seg=14, tseg=4)
    return _item(m)


def mug():
    """Locker 4's: a mug, WORLD'S BEST OWNER."""
    m = Mesh('rt_ret_mug')
    m.cyl(0.07, 0.15, mat='rt_cream', seg=12)
    m.ring(0.045, 0.012, at=(0.08, 0, 0), rot=(90, 0, 0), mat='rt_cream', seg=10, tseg=4)
    m.box((0.06, 0.012, 0.05), at=(0, -0.068, 0.01), mat='rt_red')
    return _item(m)


def rock():
    """Locker 2's: a pet rock, its eyes stuck on."""
    m = Mesh('rt_ret_rock')
    m.ball(0.09, mat='rt_concrete_d', seg=8, scale=(1.2, 1.0, 0.75))
    for x in (-0.035, 0.035):
        m.ball(0.022, at=(x, -0.085, 0.03), mat='rt_card', seg=8)
        m.ball(0.01, at=(x + 0.005, -0.1, 0.025), mat='rubber', seg=6)
    return _item(m)


PROPS = {'rt_ret_gyro': desk_gyro, 'rt_ret_mug': mug, 'rt_ret_rock': rock,
         'rt_return_bank': return_bank, 'rt_return_bank_shut': return_bank_shut,
         'rt_return_door_1': return_door(0), 'rt_return_door_2': return_door(1), 'rt_return_door_3': return_door(2),
         'rt_signal_g': signal('rt_signal_g', 'glow_green'), 'rt_signal_r': signal('rt_signal_r', 'glow_red'),
         'rt_security_cage': security_cage, 'rt_wall_hatch': wall_hatch}
