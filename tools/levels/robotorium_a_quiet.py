"""robotorium_a_quiet.py - Concourse A's first leg, from Landing Zone 1's door to the Court, deserted (Eric, 15 Dec: "the
robots and monsters swarming the player as soon as they fired at the attacking roaches proved overwhelming ... have the
first leg of concourse A -- to the central plaza -- be deserted of active monsters ... just creepy empty stores and
'sleeping' roaches way up near or on the ceiling. Shooting activates everyone -- but if the player walks, then they can
collect treasure and move through the area without being attacked").

Everything that would fight the player west of the Court (its column QUIET_X) lies deep asleep (an actor's `asleep`:
SPEC 4.5): what it sees, a call, or another falling to a quiet blow does not wake it; a hit, a loud noise (gunfire, a
blast, the Insult Factory's klaxon) or the level does. The roaches out in the arcade and in Everything Mart hang on the
ceiling, the custodians stand powered down on their beat, the demo pods of the first two waves stay shut, and the floor
vents at the arcade's start and at its end (whose roaches came up behind a player stepping into the Court) stay shut. The first loud shot anywhere in the concourse (the bus's
`player.fired`, `loud`) wakes the lot: every sleeper of the first leg at once, its pods opening, its vent flung up.
Talkers off duty, the cleaners and the turrets (who fire on nobody) are left as they were. Run last of the things
(robotorium_a.build), over what the other scripts placed.
"""
from robotorium_kit import W, msg, flag, fx

A = 'a'
QUIET_X = 30                       # the Court's first column: west of it is the first leg
ON_THE_CEILING = ('customers_w', 'mart_roaches')     # out in the arcade and the Mart: up on the ceiling, asleep
SHARED = ('rats', 'worms', 'cicadas', 'vent_roaches')   # tags the far side shares: the first leg's get their own (_w)
LEAVE = ('turrets', 'smokers', 'vape', 'cleaners')    # fire on nobody, or off duty and talking
PODS = ('pods_w1', 'pods_w2')
VENTS = ('floor_vent_1', 'floor_vent_2')


def w(key):
    return W(key, A)


def place(F):
    tags = []
    for t in F.T:
        if not (t.get('actor') or t.get('station')) or t['at'][0] >= QUIET_X or t.get('off_duty'):
            continue
        tag = t.get('tag', '')
        if tag in LEAVE:
            continue
        if tag in SHARED:
            tag = t['tag'] = tag + '_w'
        t['asleep'] = True
        t.pop('patrol', None)                         # (the custodians stand where their beat began)
        if not t.get('station'):
            t['still'] = True
        if tag in ON_THE_CEILING:
            t['perch'] = 'ceiling'
        if tag and tag not in tags:
            tags.append(tag)
    rouse = [flag('rt_a_roused'), msg(w('quiet.roused'), 'warn'), fx('sound', id='rt_shriek')]
    rouse += [fx('wake', tag=tag) for tag in tags]
    rouse += _taken_over(F)
    F.trigger({"type": "event", "name": "player.fired", "loud": True}, rouse, once=True)


def _taken_over(F):
    """The first two waves of pods and the first leg's vents: their lines across the arcade taken out, what they did done by
    the first loud shot instead (the pods' wake is the tags' own)."""
    out = []
    names = [p + '_line' for p in PODS + VENTS]
    keep = []
    for tr in F.triggers:
        if tr.get('on', {}).get('type') == 'enter' and tr['on'].get('name') in names:
            for e in tr['do']:                        # (their words and the pods' chime once: the rouse says it all)
                if e.get('type') not in ('wake', 'message') and e not in out:
                    out.append(e)
        else:
            keep.append(tr)
    F.triggers[:] = keep
    for n in names:
        F.tags.pop(n, None)
    return out
