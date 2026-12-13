"""robotorium_showcase_windows.py - the mall's showcase windows hung in a level's walls (Eric, 12 Dec: his pictures of
window displays "not associated with a specific store", made into windows that look deep like SVELTE's, in place of
the plain mannequin displays the walls show): rt_showcase_<name>, a wall piece that is the wall's face itself, its
display inside the wall, hung from the open cell in front of it and given its cards' pictures. The models are
tools/blender/kits_robotorium_showcase.py; the pictures were cut by tools/pictures/robotorium_showcases.py, which wrote
where each card stands (tools/blender/rt_vitrine_<name>.json).

Landing Zone 1 has three (the atrium's back wall either side of its welcome sign, the East Promenade's south wall by
the Security Office); Concourse A three (the West Arcade's end wall by the A shutter, the pier between the Echo
Chamber and While-U-Wait, the East Arcade's end wall by the fire shutter).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EXTRA = {'fountain': ['sign']}               # pictures a showcase has beyond its cards: the fountain's glyph sign

# (display, the open cell it is seen from, the side of that cell its wall is on)
LZ1 = (('heads', (14, 6), 'n'), ('fountain', (16, 6), 'n'), ('helix', (26, 10), 's'))
CONCOURSE_A = (('fountain', (1, 17), 'w'), ('heads', (57, 14), 'n'), ('helix', (69, 14), 'e'))


def cards(name):
    with open(os.path.join(HERE, '..', 'blender', 'rt_vitrine_%s.json' % name)) as f:
        return list(json.load(f)['cards']) + EXTRA.get(name, [])


def showcase(F, name, at, wall, tag='showcase'):
    """Showcase `name` in the wall on side `wall` of the open cell `at`."""
    pictures = {k: 'pictures/rt_win_%s_%s.png' % (name, k) for k in cards(name)}
    return F.put('rt_showcase_' + name, at, wall, tag=tag, pictures=pictures)


def place(F, where):
    for name, at, wall in where:
        showcase(F, name, at, wall)
