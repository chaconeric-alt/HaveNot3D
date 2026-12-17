"""robotorium_recycler.py - a recycling well in each of the Robotorium's landing zones (the playtest, 16 Dec: "a recycling
station in each Landing Zone so that players can convert a pack full of money items ... into money without returning to
the Bunker. The station should look like a high technology well ... 'Recycle All' or select individual items ... 60% of
what they'd get at the Bunker"). put() stands one (the kit's `rt_recycler`, its use `recycle`: engine/recycler.gd) with
its words, keyed "rt.recycler.<key>" in games/havenot/words/robotorium.json; write() puts them there (adding or
replacing these keys only). Landing Zone 1's and 2's scripts call both.
"""
import json
import os

PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'games', 'havenot', 'words', 'robotorium.json')
RATE = 0.6

WORDS = {
    'prompt': "Use the recycling well",
    'kicker': "MANAGEMENT RECYCLING · LANDING ZONE SERVICES",
    'title': "The Recycling Well",
    'text': "WASTE NOTHING. The well takes salvage from your pack at %d%% of what your bunker would give for it: what "
            "your credits counted as you picked it up, less the well's share. It frees the space it took.",
    'line': "  %s ×%d: %d cr here (%d at the bunker)",
    'totals': "All of it: %d cr here, %d at the bunker. It frees %d of your pack.",
    'all': "Recycle all: keep %d cr",
    'one': "Recycle %s ×%d: keep %d cr",
    'more': "More salvage...",
    'none': "The well hums at you. Nothing in your pack is salvage it takes: no trophies, nothing worth nothing, no "
            "weapons, no gear.",
    'done': "The well takes %s with a sound like a sigh: %d cr kept of %d.",
}


def W(key):
    return '@rt.recycler.' + key


def use():
    """The well's use block: its type, its rate and its words."""
    u = {"type": "recycle", "rate": RATE}
    u.update({k: W(k) for k in WORDS})
    return u


def put(F, at, face, tag='recycler', **kw):
    """A recycling well in cell `at`, its lectern looking `face`, lit from its column of light."""
    return F.put('rt_recycler', at, None, face=face, tag=tag, use=use(), lit=True, blocks=True, **kw)


def write():
    with open(PATH, encoding='utf-8') as f:
        words = json.load(f)
    for k, v in WORDS.items():
        words['rt.recycler.' + k] = v
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
        f.write('\n')
