"""robotorium_a_backtrack.py - the first shops' back doors, and what is behind them (Eric's playtesters, 14 Dec:
"the doors to the back areas be locked for the first few stores--only accessible from stores deeper in, and then to
have some interesting / valuable stuff to be found for characters who back-track. The back-rooms could be opened from
inside the backrooms from any place").

A1's, A5's and A6's back doors are locked from the shop side (robotorium_a_plan.LOCKED_BACK). From the back of house
each has a push bar: step up to it and it drops, and the door opens both ways from then on. The west back of house is
reached from further in: north through A3's fallen back wall into the Compactor Room, the Staff Wellness Room and the
corridor; south through Cash 4 Cores' Counting Room onto the rim. What is there for whoever comes back that way:
Receiving's unopened delivery, a lost-and-found shelf in the west corridor (a suit of armour, whatever this place's
threat finds), and in the Hotbox a lit case with its vintage coolant and a gun.
"""
from robotorium_kit import W, msg, flag, fx
import robotorium_kit as K
import robotorium_a_plan as P
from robotorium_a_talk import cache

A = 'a'
NAMES = {(6, 6): 'a1', (3, 25): 'a5', (9, 25): 'a6'}


def w(key):
    return W(key, A)


def place(F):
    bars(F)
    finds(F)


def bars(F):
    """Each locked door's push bar: the cell before it on the back of house's side, and a sign on the door saying so
    (painted on the back of house's side, read from there)."""
    for door, (fl, cell) in P.LOCKED_BACK.items():
        name = NAMES[door]
        F.tag('bar_' + name, cell)
        F.trigger({"type": "enter", "name": 'bar_' + name},
                  [flag(fl), fx('sound', id='rt_breaker'), msg(w('back.bar_' + name), 'good')], once=True)
        face = 'n' if cell[1] < door[1] else 's'
        F.T.sign(w('sign.push_bar'), list(door), face, 14, 3.55, list(K.ENAMEL), plate=K.RED_PLATE, over=True)


def finds(F):
    """What is worth coming back for."""
    F.put('crate', (1, 4), None, face='e', tag='unopened',
          use=cache('unopened', 'unopened', ['rt_a_unopened', 'cells', 'cells']))
    F.put('lt_shelf_hs', (10, 5), 's', tag='lost_found', holds=['find:armor', 'shells', 'rt_a_radio'])
    F.put('rt_shop_case', (5, 26), None, face='w', blocks=True, tag='hotbox_case',
          holds=['rt_a_vintage_coolant', 'find:weapon', 'rt_coolant'])
