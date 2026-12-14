"""port_liberty_kit.py - what Port Liberty's level scripts share (port_liberty_gate.py and port_liberty_gate_things.py):
a floor being built, the shapes of panels and effects, the words. The design is the doc "Port Liberty: level spec"
(14 Dec 2026), from a play-tester's brief.

Every line of text is a key into games/havenot/words/port_liberty.json: W('kiosk.cash') is "@pl.gate.kiosk.cash",
resolved by the engine (Words) as the game boots. Change the words there, not here.
"""
import levelkit as lk
from asylum_kit import msg, flag, fx, opt, panel, read

META = lk.models('port_liberty', 'hightech', 'fittings', 'curios', 'bunker', 'cafe', 'executive', 'megaplex',
                 'robotorium', 'loot', 'robots', 'arms', 'anomalous', 'lounge')
PINK = [0.94, 0.27, 0.61]
GRAY = [0.53, 0.57, 0.61]
OK_STATUS = {'status': ['clear', 'watched', 'delinquent']}       # anything but a Trespasser


def W(key, area='gate'):
    """The words file's key for this line of Port Liberty (pl.<area>.<key>)."""
    return '@pl.%s.%s' % (area, key)


KICK = W('kicker')


def pic(name):
    return 'pictures/%s.png' % name


def system(name, to):
    return fx('system', system=name, to=to)


def tally(name, add=None, to=None, quiet=False):
    e = fx('tally', name=name)
    if add is not None:
        e['add'] = add
    if to is not None:
        e['set'] = to
    if quiet:
        e['quiet'] = True
    return e


def drop(*items, **kw):
    return fx('drop', items=list(items), **kw)


def terminal(prompt, title, text, options=(), **kw):
    return panel(W('prompt.' + prompt), W('title.' + title), text, options, kicker=KICK, **kw)


class Floor:
    """A Port Liberty level being built: its grid, rooms, legend, things, tags and triggers."""

    def __init__(self, w, h):
        self.g = lk.grid(w, h)
        self.rooms = []
        self.T = lk.Things(META, gap=0.3)
        self.tags = {}
        self.legend = lk.Legend()
        self.triggers = []

    def room(self, name, x, y, w, h, style, height=1, lamps=2, **kw):
        lk.carve(self.g, x, y, w, h)
        r = lk.room(name, x, y, w, h, style, height=height, **kw)
        r['lights'] = lk.lights_for(x, y, w, h, None, lamps)
        self.rooms.append(r)
        return r

    def door(self, x, y, **spec):
        spec.setdefault('door', 'door_split')
        self.g[y][x] = self.legend.letter(spec)

    def tag(self, name, *cells):
        lk.tag(self.tags, name, *cells)

    def put(self, model, at, wall=None, along=0.0, out=0.0, **kw):
        return self.T.put(model, at, wall, along, out, **kw)

    def actor(self, kind, at, **kw):
        return self.T.actor(kind, at, **kw)

    def item(self, kind, at, **kw):
        return self.T.item(kind, at, **kw)

    def trigger(self, on, do, **kw):
        t = dict(on=on, do=do)
        t.update(kw)
        self.triggers.append(t)

    def check(self, level):
        bad = ['NO WALL behind %s at %s (its %s side)' % h for h in lk.unhung(level, META)]
        if bad:
            raise SystemExit('\n'.join(bad) + '\nnot written: put those against a wall')
