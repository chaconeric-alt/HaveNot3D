"""staffonly_late.py - the kits Staff Only took in last: the Exalted Cup's cafe, the Clinic, the War Bunker (Dec 2026)
the Robotorium (6 Dec; its latest wing, Landing Zone 2 and Concourse B, 16 Dec) and Port Liberty (14 Dec). Each has a wing after everything before it, so adding one moved nothing already on the
floor: its rooms and furniture (staffonly.kit_wing), its monsters wandering its rooms, and, for a kit that brings its
monsters and things in a defs file of its own (the Robotorium's defs/robotorium.json), those things on the floor of its
rooms, three to a cell along the row under their north walls.

Given staffonly.py's helpers and lists (a namespace of its globals), as the other staffonly_ modules are.
"""

KITS = ('cafe', 'clinic', 'warbunker', 'robotorium', 'port_liberty', 'wonders')
ONLY_LAST = ('wonders',)         # taken in after everything (21 Dec, Good Fences): all its wings are LAST ones, so nothing moved
NEWER = ('port_liberty',)       # taken in after the Robotorium's further wings were laid: their wings after those, so nothing moved
# a NEWER kit's further wings, after its first: their styles, the pieces they took in, and the defs file whose monsters
# and things stand in them (or None); Port Liberty's Floor One (14 Dec): the House of Affections and the suites, then
# the Chemical Republic with the cast and the creatures (a wing of four or five rooms, so each has three places apart)
F1_PINK = ('pl_sofa', 'pl_recliner', 'pl_tri_table', 'pl_cubicle', 'pl_partition', 'pl_vanity', 'pl_costume_rack',
           'pl_planter', 'pl_bench', 'pl_podium', 'pl_staff_lift', 'pl_breaker', 'pl_vent_panel', 'pl_vent_machine', 'pl_bed',
           'pl_lovelace', 'pl_duchess', 'pl_honey', 'pl_velvet9', 'pl_absolutely', 'pl_martini')
F1_BLUE = ('pl_fountain', 'pl_spill', 'pl_bar', 'pl_stool', 'pl_pill_counter', 'pl_escalator', 'pl_keypad', 'pl_valve_panel',
           'pl_bartender', 'pl_drink_server', 'pl_pharmabot')
F2_GREEN = ('pl_slot_cabinet', 'pl_deco_cabinet', 'pl_card_table', 'pl_roulette', 'pl_wheel', 'pl_oracle', 'pl_claw_cabinet',
            'pl_cashier_cage', 'pl_velvet_rope', 'pl_dealer', 'pl_pit_boss')
F2_RED = ('pl_hp_machine', 'pl_iv_couch', 'pl_autodoc', 'pl_waste_vat', 'pl_collector_dock', 'door_pl_cell', 'pl_dispenser',
          'pl_intake_tube', 'pl_auction_display', 'pl_registry', 'pl_scrawl', 'pl_service_hatch', 'pl_node_rack',
          'pl_service_stair', 'pl_custodian')
NEWER_MORE = {'port_liberty': [(('pl_atrium', 'pl_affections', 'pl_salon', 'pl_garden', 'pl_suites'), lambda n: n in F1_PINK, None),
                               (('pl_bar', 'pl_pharmacy', 'pl_plaza', 'pl_landing'), lambda n: n in F1_BLUE, 'port_liberty_f1.json'),
                               (('pl_casino', 'pl_arcade', 'pl_vip'), lambda n: n in F2_GREEN, None),
                               (('pl_life', 'pl_iv', 'pl_waste', 'pl_cells', 'pl_auction'), lambda n: n in F2_RED, 'port_liberty_f2.json')]}
# the Robotorium's latest wing (16 Dec), after every wing before it, so adding it moved nothing: Landing Zone 2's and
# Concourse B's pieces and Concourse A's hole in the roof, and the monsters and things of defs/robotorium_b.json
LZ2B = ('rt_cocoon', 'rt_key_switch', 'rt_roof_hole', 'rt_catwalk_fallen', 'rt_walk_broken')
# then the playtest of 16 Dec's: the landing zones' recycling well, in a room of the Ledge's new style (rt_ledge)
PLAYTEST_16 = ('rt_recycler',)
LAST = {'robotorium': [(('rt_ops', 'rt_cooling', 'rt_machine', 'rt_boutique', 'rt_atrium'), lambda n: n in LZ2B,
                        'robotorium_b.json'),
                       (('rt_ledge',), lambda n: n in PLAYTEST_16, None)],
        # the Wonders kit (Good Fences): the Sun house with what neither house owns, then the Moon house, then the garden
        'wonders': [(('wd_sun_hall', 'wd_sun_room', 'wd_theatre', 'wd_stage'), lambda n: _wd(n) == 'sun', None),
                    (('wd_moon_hall', 'wd_moon_room', 'wd_letters', 'wd_passage', 'wd_kitchen'), lambda n: _wd(n) == 'moon', 'wonders.json'),
                    (('wd_garden', 'wd_landing', 'wd_sun_face', 'wd_moon_face', 'wd_sun_stand', 'wd_moon_stand'), lambda n: _wd(n) == 'court', None)]}
WD_COURT = ('wd_fence', 'wd_rival', 'wd_island', 'wd_apple', 'wd_hedge', 'wd_bench', 'wd_cloud', 'wd_dome', 'wd_flower', 'wd_lantern', 'wd_topiary')


def _wd(n):
    """Which of the Wonders kit's wings a piece stands in."""
    return 'court' if n.startswith(WD_COURT) else 'moon' if 'moon' in n or n in ('wd_telescope', 'wd_drafts', 'wd_paper_drift', 'wd_table_two', 'wd_range') else 'sun'


NEW_STYLES = {'robotorium': ('rt_ledge',)}      # styles a kit took in after its first wing was laid: kept out of it
WING_OF = {}                    # a monster's or thing's id -> the further wing it stands in (from NEWER_MORE's defs files)
# a late kit's wings after its first, after every other wing: the styles and the pieces each took in since its first
# was laid, so the first moved nothing: the Robotorium's shop fixtures and shop styles (9 Dec), then the shops' wreckage
# and the wrecked store (10 Dec), with Concourse A's mountain of rubble (15 Dec); a wing holds about 39 pieces
# (staffonly.WING_HOLDS)
WRECK_IDS = ('rt_wreck_', 'rt_window_smashed', 'rt_rubble_')
WRECK_ENDS = ('_looted', '_fallen', '_smashed', '_wrecked')
OUTSIDE = ('rt_demo_pod', 'rt_floor_vent', 'rt_outer_window', 'rt_overlook_glass', 'rt_overlook_glass_up', 'rt_vista_wastes',
           'rt_helipad_marks', 'rt_pad_flood', 'rt_heli')       # Concourse A's playtest round (15 Dec): a wing of their own
MORE = {'robotorium': [(('rt_store', 'rt_store_soft'), lambda n: n.startswith('rt_shop_') and not n.endswith(WRECK_ENDS)),
                       (('rt_store_wreck',), lambda n: n.startswith(WRECK_IDS) or (n.startswith('rt_shop_') and
                                                                                   n.endswith(WRECK_ENDS))),
                       (('rt_outside', 'rt_helipad'), lambda n: n in OUTSIDE)]}


def more_wings(kits):
    """The names of the late kits' further wings, in the order they are laid ('robotorium+', 'robotorium++'), then the
    kits taken in after them (NEWER), then those kits' further wings (NEWER_MORE: 'port_liberty+')."""
    return [k + '+' * (i + 1) for k in MORE if k in kits for i in range(len(MORE[k]))] + [k for k in NEWER if k in kits] + \
        [k + '+' * (i + 1) for k in NEWER_MORE if k in kits for i in range(len(NEWER_MORE[k]))]


def last_wings(kits):
    """The names of the LAST wings, laid after everything, the lounge's wing too ('robotorium++++')."""
    return [_last_name(k, i) for k in LAST if k in kits for i in range(len(LAST[k]))]


def first_wings(kits):
    """The late kits whose wings come before the further wings: all but NEWER."""
    return [k for k in kits if k not in NEWER and k not in ONLY_LAST]


def later_styles(k):
    return [st for (styles, _) in MORE.get(k, []) for st in styles] + [st for (styles, _, _) in NEWER_MORE.get(k, []) for st in styles] \
        + list(NEW_STYLES.get(k, ()))


def in_later_wing(k, n):
    return any(takes(n) for (_, takes) in MORE.get(k, [])) or any(takes(n) for (_, takes, _) in NEWER_MORE.get(k, [])) \
        or any(takes(n) for (_, takes, _) in LAST.get(k, []))


def _last_name(k, i):
    """The name of a kit's LAST wing i: after its MORE wings ('robotorium++++')."""
    return k + '+' * (len(MORE.get(k, [])) + i + 1)


OWN_DEFS = {'robotorium': [('defs', 'robotorium.json'), ('defs', 'robotorium_b.json')],      # kit -> its own defs files
            'wonders': [('defs', 'wonders.json')],
            'port_liberty': [('defs', 'port_liberty.json'), ('defs', 'port_liberty_f1.json'), ('defs', 'port_liberty_f2.json')]}


def own_defs(load, game_dir, kits):
    """The monsters and things the late kits bring in defs files of their own: (actors, items, kit of each id)."""
    actors, items, kit_of = {}, {}, {}
    for kid, paths in OWN_DEFS.items():
        if kid not in kits:
            continue
        for path in paths:
            d = load(game_dir, *path)
            wing = next((kid + '+' * (i + 1) for i, w in enumerate(NEWER_MORE.get(kid, [])) if w[2] == path[-1]), None) \
                or next((_last_name(kid, i) for i, w in enumerate(LAST.get(kid, [])) if w[2] == path[-1]), None)
            for aid, a in d.get('actors', {}).items():
                actors[aid] = a
                kit_of[aid] = kid
            for iid, it in d.get('items', {}).items():
                items[iid] = it
                kit_of[iid] = kid
            if wing:
                WING_OF.update({i: wing for i in list(d.get('actors', {})) + list(d.get('items', {}))})
    return actors, items, kit_of


def lay(S):
    """Each late kit's wing, its monsters, and its own things; then the second wings; then the kits taken in since."""
    for k in first_wings(S.LATE_KITS):
        _wing(S, k)
    for k, wings in MORE.items():
        if k in S.LATE_KITS:
            for i, (styles, takes) in enumerate(wings):
                S.kit_wing(*S.later[k + '+' * (i + 1)], k, more=True, styles=list(styles),
                           pieces=[n for n in S.kit_furniture(k) if takes(n)])
    for k in [k for k in NEWER if k in S.LATE_KITS]:
        _wing(S, k)
    for k, wings in NEWER_MORE.items():
        if k in S.LATE_KITS:
            for i, (styles, takes, _) in enumerate(wings):
                _wing(S, k, k + '+' * (i + 1), list(styles), takes)


def lay_last(S):
    """The LAST wings, after the lounge's: Landing Zone 2's and Concourse B's (16 Dec)."""
    for k, wings in LAST.items():
        if k in S.LATE_KITS:
            for i, (styles, takes, _) in enumerate(wings):
                _wing(S, k, _last_name(k, i), list(styles), takes)


def _wing(S, k, name=None, styles=None, takes=None):
    """A late kit's wing (or its further wing `name`, of those `styles` and the pieces it `takes`), its monsters
    wandering its rooms, and its own things along their north walls."""
    if name:
        rooms_of = styles
        S.kit_wing(*S.later[name], k, more=True, styles=styles, pieces=[n for n in S.kit_furniture(k) if takes(n)])
    else:
        later = later_styles(k)
        rooms_of = [st for st in S.KITS[k]['styles'] if st != S.HALLS[k] and st not in later] or [S.HALLS[k]]
        S.kit_wing(*S.later[k], k, styles=rooms_of if later else None,
                   pieces=[n for n in S.kit_furniture(k) if not in_later_wing(k, n)] if later else None)
    mine = lambda i: S.KIT_OF.get(i, S.actors[i].get('kit') if i in S.actors else None) == k and WING_OF.get(i) == name
    spots = _spread(S, rooms_of) if name in last_wings(S.LATE_KITS) else None
    ids = [a for a in S.LATE_ACTORS if mine(a)]
    if spots:                                    # turrets first, each on its room's first cell: its target (staffonly.put,
        rooted = lambda a: S.actors[a].get('behavior') == 'turret' or bool(S.actors[a].get('mount'))   # three cells
        ids.sort(key=lambda a: (not rooted(a), a))                        # along) then stands in the same room
    for i, aid in enumerate(ids):
        S.put(aid, spots[i] if spots else S.wander_spots[rooms_of[i % len(rooms_of)]].pop(-1))
    _things(S, rooms_of, sorted((n for n in S.LATE_ITEMS if mine(n)), key=_brought))


def _spread(S, rooms_of):
    """A LAST wing's monsters, each on a cell of its own (a wing's wander spots are one cell a room once its rooms are
    narrow, and monsters put on one cell shove each other into the ceiling): the two rows in front of its things, every
    cell inside the side walls, round the rooms in turn."""
    per_room = []
    for st in rooms_of:
        x, y, w, h = S.home_of[st]
        per_room.append([(cx, cy) for cy in (y + 3, y + 4) for cx in range(x + 1, x + w - 1)])
    return [c for row in zip(*per_room) for c in row]


LATER = ('rt_a_', 'rt_staff_badge')                         # Concourse A's things (10 Dec), after the ones before them
LATEST = ('rt_lp_', 'rt_ret_', 'rt_a_unopened', 'rt_a_vintage_coolant', 'rt_a_shuttle_box')   # the playtest rounds
#                                                             (14 Dec: the Ground Floor's, Concourse A's), after those


def _brought(n):
    """Things in name order, but those a later area brought after the rest, so adding them moved nothing."""
    return (2 if n.startswith(LATEST) else 1 if n.startswith(LATER) else 0, n)


def _things(S, rooms_of, ids):
    """`ids` on the floor of the wing's rooms: the row under the north wall, inside the side walls, three to a cell
    (four, 0.9 m apart, once the Robotorium's wing had a room more and so narrower ones: SVELTE's, 7 Dec); what that
    row has no floor for goes on the row in front of it (Landing Zone 1's things, 7 Dec), and then the row in front of
    that (Concourse A's, 10 Dec)."""
    cells, more, third = [], [], []
    for st in rooms_of:
        x, y, w, h = S.home_of[st]
        cells += [(cx, y + 1) for cx in range(x + 1, x + w - 1)]
        more += [(cx, y + 2) for cx in range(x + 1, x + w - 1)] if h > 3 else []
        third += [(cx, y + 3) for cx in range(x + 1, x + w - 1)] if h > 4 else []
    per, gap = (3, 1.2) if len(ids) <= 3 * len(cells) else (4, 0.9)
    cells += more + third
    room = per * len(cells)
    if len(ids) > 2 * room:
        raise SystemExit("staffonly_late.py: more things than the wing's rooms have floor for (%d things, %d cells, %d a cell)" % (len(ids), len(cells), per))
    for j, n in enumerate(ids):                  # past the rows' room, a second line behind the first in each cell from the
        k = j % room                             # first (the Ground Floor's playtest round, 14 Dec), so nothing moves
        cx, cy = cells[k // per]
        S.item(n, cx, cy, offset=[round((k % per - (per - 1) / 2) * gap, 2), 0, 1.3 if j >= room else 0])
