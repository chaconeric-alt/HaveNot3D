"""robotorium_a_ambush.py - Concourse A's fights from behind (Eric's playtesters, 14 Dec: "the wide open space and
the hand-to-hand attackers made tactics a little basic ... having monsters emerge from behind the player, as they
advanced through the level -- with roaches or chatterpillars spawning / 'emerging' from vents in the walls or floors,
or robots in alcoves between stores in containers activating and attacking from behind").

Demo pods (`rt_demo_pod`, a station: SPEC 4.6) stand against the walls between the shopfronts, a robot asleep behind
each one's glass on a turntable (Monoids that shoot, Dancers, High Fashion Monoids, a Mall Watch Arachno, an Eggbot:
most of them fight from range). Their own sensors are off (`wake` 0) and their robots are deep asleep (`asleep`: what
they see and their side's calls leave them be), so the player walks past them; a few cells on, a line across the arcade sets them off behind (the "wake" effect: the pod
opens, the robot comes out hunting) with the mall's chime. Gunfire near one still wakes it.

Floor vents (`rt_floor_vent`) in the arcades open behind the player at other lines: roaches boil up out of one, and
out of another, first heard typing under the floor, a Chatterpillar.
"""
from robotorium_kit import W, msg, fx
import robotorium_kit as K

A = 'a'
BUGS, ROBOTS = 'monsters', 'robots'
# pods: (cell, the wall it stands against, robot, header, its wave)
PODS = (((8, 14), 'n', 'monoid', 'unit', 'pods_w1'), ((7, 17), 's', 'dancer', 'new', 'pods_w1'),
        ((13, 17), 's', 'rt_hfm_pink', 'sleep', 'pods_w2'), ((19, 14), 'n', 'monoid', 'unit', 'pods_w2'),
        ((52, 14), 'n', 'rt_mallwatch', 'new', 'pods_e1'), ((50, 17), 's', 'dancer', 'unit', 'pods_e1'),
        ((62, 14), 'n', 'eggbot', 'unit', 'pods_e2'), ((63, 17), 's', 'rt_hfm_blue', 'sleep', 'pods_e2'))
# (not (57, 14), SVELTE's showcase of heads, nor (57, 17), under the Muzak Cicadas)
# each wave goes off when the player crosses this column of the arcade, east of it
LINES = {'pods_w1': 14, 'pods_w2': 24, 'pods_e1': 56, 'pods_e2': 68}
# vents: (cell, what comes out, how many, the column whose crossing opens it, the words); in the order they are met,
# going east, a pod's wave or a vent's every few cells (columns whose cells carry no other tag: a cell has one); a vent
# over 10 m from any pod, or what comes out of it wakes the pod's robot with its own waking (ActorSenses.wake_others)
VENTS = (((3, 15), 'roach', 4, 11, 'vent.roaches'), ((26, 15), 'chatterpillar', 1, 30, 'vent.typing'),
         ((47, 16), 'roach', 3, 51, 'vent.roaches'), ((54, 17), 'chatterpillar', 1, 61, 'vent.typing'))
ARCADE = range(14, 18)
POD_DEPTH = 1.5                     # rt_demo_pod's depth: its back stands this far off its wall, less the gap


def w(key):
    return W(key, A)


def place(F):
    pods(F)
    vents(F)


def pods(F):
    """The pods, against the end of the wall between two shopfronts; their waves' lines across the arcade."""
    off = 2.0 - POD_DEPTH / 2 - 0.08
    for (x, y), wall, robot, header, wave in PODS:
        face = {'n': 's', 's': 'n'}[wall]
        F.T.add({"station": "rt_demo_pod", "actor": robot, "at": [x, y], "face": face, "shut": True, "wake": 0, "asleep": True,
                 "blocks": True, "faction": ROBOTS, "tag": wave,
                 "offset": [0, 0, -off if wall == 'n' else off],
                 "pictures": {"top": "pictures/rt_demo_%s.png" % header}})
    for wave, x in LINES.items():
        F.tag(wave + '_line', *[(x, y) for y in ARCADE])
        F.trigger({"type": "enter", "name": wave + '_line'},
                  [fx('wake', tag=wave), fx('sound', id='rt_jingle'), msg(w('ambush.' + wave), 'warn')], once=True)


def vents(F):
    """The floor vents, and the lines that open them: the grille flung up, what was under it coming out."""
    for n, ((x, y), kind, count, line, words) in enumerate(VENTS):
        vent = 'floor_vent_%d' % (n + 1)                              # (the West and East Vents' nests are vent_1, vent_2)
        F.put('rt_floor_vent', (x, y), None, face='s', solid=False, tag=vent)
        F.tag(vent + '_spot', (x, y))
        F.tag(vent + '_line', *[(line, yy) for yy in ARCADE])
        before = [fx('sound', id='chatter_alert', delay=0.0)] if kind == 'chatterpillar' else []
        F.trigger({"type": "enter", "name": vent + '_line'},
                  before + [msg(w(words), 'warn'), fx('open', tag=vent, delay=0.8), fx('sound', id='rt_knock', delay=0.8),
                            fx('spawn', tag=vent + '_spot', actor=kind, count=count, delay=1.0, **{"as": vent + '_out'})],
                  once=True)
