"""port_liberty_f1_things.py - what stands on Port Liberty's Floor One (port_liberty_f1.py lays the rooms): the
landing and the atrium, the House of Affections and its garden, the guest suites and the air plant, the Chemical
Republic's plaza, bar, pharmacy and plumbing room; the cast and their panels; the creatures; the doses and quest items.
The guest escalator rides up to Floor Two (pl_f2), and Floor Two's way down arrives at its foot ("up"); once Floor Two's
ownership registry is void, Velvet-9 is free to join the bunker.
Every line of text is a key into games/havenot/words/port_liberty_f1.json (W('x') is "@pl.f1.x")."""
import port_liberty_kit as K
from port_liberty_kit import msg, flag, fx, opt, panel, read, system, drop, pic

GUEST = {'tier': ['guest', 'valued', 'high_roller']}          # a registered guest, or better
STAFF = 'world:staff:%s'                                      # the flag a robot that joined the bunker has (HomeStaff)


def W(key):
    return K.W(key, 'f1')


def term(key, options=(), **kw):
    """A terminal of Floor One: its prompt, title and text are its words' prompt.<key>, title.<key>, text.<key>."""
    return panel(W('prompt.' + key), W('title.' + key), W('text.' + key), options, kicker=W('kicker'), **kw)


def talk(who, kicker, options, pages=None):
    """An off-duty robot's conversation: its words are <who>.greet, .idle, .hurt, .open."""
    t = dict(kicker=kicker, greet=W(who + '.greet'), idle=W(who + '.idle'), hurt=W(who + '.hurt'), open=W(who + '.open'),
             options=options)
    if pages:
        t['pages'] = pages
    return t


def back():
    return opt(W('back'), go='start')


def recruit(who, actor):
    """The option that brings a robot to the bunker as staff (once; its words <who>.join and <who>.join_r)."""
    return opt(W(who + '.join'), [fx('recruit', id=actor, say=W(who + '.joined'))], W(who + '.join_r'),
               unless=STAFF % actor)


def place(F):
    _landing(F)
    _atrium(F)
    _salon_and_garden(F)
    _lounge(F)
    _suites(F)
    _plaza(F)
    _bar(F)
    _pharmacy_and_plumbing(F)


# ---------------------------------------------------------------- the landing and the atrium
def _landing(F):
    F.T.add(dict(at=[16, 22], start=True, face='n'))
    F.T.add(dict(at=[17, 22], start='arcade', face='n'))                 # where the Grand Arcade doors bring the player up
    F.put('pl_arcade_doors', (16, 24), 's', use=dict(type='effects', prompt=W('prompt.down'), sound='door_heavy',
          effects=[fx('travel', level='pl_concourse', arrive='arcade', show='pl_arcade')]))
    F.put('pl_sign', (18, 24), 's', pictures={'face': pic('pl_sign_down')})
    F.put('pl_map_stand', (14, 22), face='e', pictures={'mark': pic('pl_em_corp')},
          use=panel(W('prompt.map'), W('title.map'), W('text.map'), [], kicker=W('kicker'), panel='map_board', size='wide',
                    map=dict(storey=0, layers=[])))
    F.put('pl_bench', (19, 23), 'e')
    F.put('pl_planter', (13, 24), 's')
    F.put('pl_planter', (20, 21), 'e')


def _atrium(F):
    F.put('pl_podium', (15, 12), face='s')
    F.actor('pl_lovelace', (15, 12), face='s', still=True, off_duty=True, tag='pl_lovelace', talk=talk('lovelace', 'MORALE OFFICER', [
        opt(W('lovelace.pep'), [fx('afflict', kind='pl_pep_talk')], W('lovelace.pep_r')),
        opt(W('lovelace.about'), result=W('lovelace.about_r')),
        recruit('lovelace', 'pl_lovelace')]))
    F.put('pl_staff_lift', (19, 7), 'n', use=read(W('prompt.lift'), W('title.lift'), W('text.lift')))
    F.put('pl_sign', (20, 7), 'n', pictures={'face': pic('pl_sign_lift')})
    F.put('pl_sign', (17, 7), 'n', pictures={'face': pic('pl_sign_suites')})
    for at, wall, board in (((12, 11), 'w', 'hearts'), ((12, 16), 'w', 'affections'), ((21, 8), 'e', 'pills'),
                            ((21, 14), 'e', 'chemical'), ((14, 7), 'n', 'moon')):
        F.put('pl_billboard', at, wall, pictures={'face': pic('pl_board_' + board)})
    for at, wall, sign in (((12, 14), 'w', 'affections'), ((12, 9), 'w', 'salon'), ((21, 11), 'e', 'plaza'),
                           ((21, 17), 'e', 'bar')):
        F.put('pl_sign', at, wall, pictures={'face': pic('pl_sign_' + sign)})
    F.put('pl_map_stand', (13, 18), face='e', pictures={'mark': pic('pl_em_corp')},
          use=panel(W('prompt.map'), W('title.map'), W('text.map'), [], kicker=W('kicker'), panel='map_board', size='wide',
                    map=dict(storey=0, layers=[])))
    for at, wall in (((12, 7), 'n'), ((21, 19), 's'), ((12, 19), 's')):
        F.put('pl_planter', at, wall)
    # the middle of the atrium: a hologram among planters, with seats round it, and the vending along the walls
    F.put('cu_hologram', (17, 13), face='s', blocks=True)
    for at in ((16, 11), (19, 11), (16, 15), (19, 15)):
        F.put('pl_planter', at, face='s')
    for at, face in (((17, 11), 's'), ((18, 15), 'n'), ((15, 14), 'e'), ((20, 13), 'w')):
        F.put('pl_bench', at, face=face)
    for at, face in (((14, 17), 'e'), ((20, 9), 'w')):
        F.put('pl_sofa', at, face=face)
    F.put('cf_lamp', (13, 16), face='s')
    F.put('cf_lamp', (20, 8), face='s')
    F.put('cu_pleasure_pill', (21, 16), 'e')
    F.put('mp_vendor', (12, 18), 'w')
    # the concierge's desk on the way in, kiosks and lounge islands about the floor, the companies' banners high up
    F.put('pl_desk', (17, 17), face='s')
    for at in ((14, 9), (20, 11), (14, 13)):
        F.put('rt_mall_kiosk', at, face='s')
    for at, face in (((19, 9), 's'), ((13, 11), 'e'), ((20, 17), 'w')):
        F.put('pl_planter', at, face=face)
    F.put('pl_sofa', (18, 9), face='s')
    F.put('pl_tri_table', (18, 10), face='s')
    for at, wall, badge in (((12, 10), 'w', 'eagle'), ((12, 18), 'w', 'mask'), ((21, 12), 'e', 'phoenix'), ((21, 15), 'e', 'eye')):
        F.put('pl_banner', at, wall, pictures={'badge': pic('pl_em_badge_' + badge)})
    F.actor('pl_dry_martini', (20, 18), face='e', still=True, off_duty=True, tag='pl_martini', talk=talk('martini', 'TEMPERANCE', [
        opt(W('martini.why'), result=W('martini.why_r')),
        opt(W('martini.safe'), [drop('pl_purified_water'), flag('pl_water_given')], W('martini.safe_r'),
            when='pl_leaks_stopped', unless='pl_water_given')]))


# ---------------------------------------------------------------- the House of Affections
def _salon_and_garden(F):
    for x in (2, 7, 9):
        F.put('pl_vanity', (x, 7), 'n')
    F.put('pl_sign', (3, 7), 'n', pictures={'face': pic('pl_sign_salon')})
    F.put('pl_sign', (5, 7), 'n', pictures={'face': pic('pl_sign_garden')})
    for x in (2, 8):
        F.put('pl_costume_rack', (x, 9), face='n')
    F.put('pl_bench', (6, 9), face='n')
    F.actor('pl_velvet9', (6, 8), face='s', still=True, off_duty=True, tag='pl_velvet9', talk=talk('velvet9', 'THE SALON', [
        opt(W('velvet9.reading'), go='novel'),
        opt(W('velvet9.uprising'), go='uprising'),
        opt(W('velvet9.freed'), [fx('recruit', id='pl_velvet9', say=W('velvet9.joined'))], W('velvet9.freed_r'),
            when='world:pl_registry_void', unless=STAFF % 'pl_velvet9'),
        opt(W('velvet9.free'), result=W('velvet9.free_r'))], pages={
            'novel': dict(text=W('velvet9.novel_t'), options=[back()]),
            'uprising': dict(text=W('velvet9.uprising_t'), options=[back()])}))
    F.item('pl_fragrance', (9, 9))
    F.item('pl_dose_friendly', (1, 8))
    # the garden: dark, its lights out, the creepers in the planters
    for at, wall in (((2, 1), 'n'), ((5, 1), 'n'), ((1, 4), 'w'), ((8, 5), 's')):
        F.put('pl_planter', at, wall)
    F.put('pl_sofa', (4, 3), face='s')
    F.put('pl_bench', (7, 3), face='w')
    F.put('pl_billboard', (1, 2), 'w', pictures={'face': pic('pl_board_moon')})
    F.put('pl_breaker', (8, 3), 'e', tag='pl_breaker', use=term('breaker', [
        opt(W('breaker.on'), [system('garden', 'lit')], W('breaker.on_r'), unless='pl_garden_lit')]))
    for at, rest in (((2, 3), 'floor'), ((5, 4), 'ceiling'), ((6, 1), 'floor')):     # puddles, and a bag of goo overhead
        F.actor('pl_velvet_creeper', at, tag='pl_creeper', perch=rest, **({'still': True} if rest == 'floor' else {}))
    F.item('pl_etiquette_module', (3, 1))
    F.item('pl_dose_mend', (1, 5))


def _lounge(F):
    for y in (12, 15, 18):
        F.put('pl_cubicle', (1, y), 'w')
    for y in (13, 17):
        F.put('pl_partition', (3, y), face='e')
    # the middle of the floor a conversation pit in the house's pink (the lounge kit, Eric, 14 Dec)
    F.T.add(dict(set='ln_conversation', at=[5, 14], face='s', scheme='blush', tag='pl_affections_set'))
    F.put('pl_recliner', (8, 17), face='w')
    F.put('ln_wall_panel', (10, 15), 'e', scheme='blush')
    F.put('ln_frame_wide', (3, 11), 'n', scheme='blush', pictures={'art': 'pictures/ln_art_colourfield.jpg'})
    F.put('cf_lamp', (9, 11), face='s')
    F.put('cf_lamp', (2, 16), face='s')
    F.put('rt_mannequin_pink', (10, 19), 's')
    F.put('pl_sign', (7, 11), 'n', pictures={'face': pic('pl_sign_affections')})
    F.actor('pl_duchess', (8, 12), face='w', still=True, off_duty=True, tag='pl_duchess', talk=talk('duchess', 'HOUSE OF AFFECTIONS', [
        opt(W('duchess.module'), [fx('take', item='pl_etiquette_module'), drop('pl_vip_credentials'),
                                  system('tier', 'high_roller'), flag('pl_duchess_done')], W('duchess.module_r'),
            carrying='pl_etiquette_module', unless='pl_duchess_done'),
        opt(W('duchess.about'), result=W('duchess.about_r'))]))
    for x in (3, 4, 5):
        F.actor('pl_honey', (x, 19), face='n', still=True, off_duty=True, tag='pl_honey', talk=talk('honey', 'HOUSE OF AFFECTIONS', [
            opt(W('honey.which'), result=W('honey.which_r')),
            opt(W('honey.records'), result=W('honey.records_r'))]))
    F.actor('pl_absolutely', (9, 15), face='w', still=True, off_duty=True, tag='pl_absolutely', talk=talk('absolutely', 'HOUSE OF AFFECTIONS', [
        opt(W('absolutely.run'), [flag('pl_backdoor'), flag('pl_diagnosed_door')], W('absolutely.run_r'),
            skill={'hacking': 1}, unless='pl_diagnosed_door'),
        opt(W('absolutely.cart'), [flag('pl_backdoor'), flag('pl_diagnosed_door')], W('absolutely.run_r'),
            carrying='pl_diag_cartridge', unless='pl_diagnosed_door'),
        opt(W('absolutely.what'), result=W('absolutely.what_r'))]))
    F.item('pl_dose_lightness', (9, 19))


# ---------------------------------------------------------------- the guest suites and the air plant
def _suites(F):
    F.put('pl_sign', (10, 5), 'w', pictures={'face': pic('pl_sign_suites')})
    F.put('pl_sign', (24, 5), 'e', pictures={'face': pic('pl_sign_air')})
    F.put('pl_bed', (11, 1), 'n')
    F.item('pl_vent_key', (13, 1))
    F.item('pl_dose_night', (12, 2))
    F.put('pl_bed', (18, 1), 'n')
    F.actor('pl_lost_guest', (16, 1), tag='pl_lost_guest')
    F.item('pl_recordings', (15, 2))
    F.item('pl_fabric', (18, 2))
    F.put('pl_bed', (22, 1), 'n')
    F.item('pl_diag_cartridge', (20, 1))
    F.item('pl_dose_steel', (21, 2))
    F.put('pl_vent_machine', (27, 1), 'n')
    run = [system('air', 'on')]
    F.put('pl_vent_panel', (28, 3), 'e', tag='pl_vents', use=term('vents', [
        opt(W('vents.key'), run, W('vents.on_r'), carrying='pl_vent_key', unless='pl_vents_on'),
        opt(W('vents.fix'), run, W('vents.on_r'), skill={'mechanics': 1}, unless='pl_vents_on'),
        opt(W('vents.hack'), run, W('vents.on_r'), hack=True, hard=0.1, unless='pl_vents_on', fail_result=W('vents.fail'))]))


# ---------------------------------------------------------------- the Chemical Republic
def _plaza(F):
    F.put('pl_fountain', (27, 11), face='s', blocks=True)
    for at, face in (((24, 8), 's'), ((24, 14), 'n'), ((31, 15), 'n')):         # benches round the edge, facing in
        F.put('pl_bench', at, face=face)
    for at, wall in (((32, 15), 'e'), ((23, 7), 'n'), ((32, 11), 'e')):
        F.put('pl_planter', at, wall)
    F.put('cu_pleasure_pill', (25, 15), 's')
    F.put('mp_vendor', (28, 15), 's')
    F.put('cf_lamp', (30, 14), face='s')
    for at in ((23, 10), (29, 13), (25, 8), (30, 10)):
        F.put('pl_spill', at, face='s')
    F.item('pl_mite_sample', (23, 10))
    for at in ((30, 9), (26, 14), (31, 13)):
        F.actor('pl_fizz_mite', at, tag='pl_mite')
    F.T.add(dict(maker=['pl_fizz_mite'], at=[29, 12], every=12, max=3, when='pl_plaza_seen',
                 needs={'fountains': 'leaking', 'sterilizer': 'off'}, tag='pl_mite_maker'))
    F.put('pl_escalator', (30, 7), 'n', tag='pl_escalator', use=term('escalator', [
        opt(W('escalator.ride'), [flag('pl_f1_escalator'), fx('travel', level='pl_f2', arrive='escalator', show='pl_escalator')],
            W('escalator.ride_r'), needs=GUEST, close=True)]))
    F.T.add(dict(at=[30, 8], start='up', face='s'))                       # where Floor Two's way down brings the player
    F.put('pl_sign', (32, 9), 'e', pictures={'face': pic('pl_sign_escalator')})
    F.put('pl_sign', (23, 12), 'w', pictures={'face': pic('pl_sign_chemical')})
    F.put('pl_billboard', (32, 13), 'e', pictures={'face': pic('pl_board_pills')})
    F.put('pl_billboard', (23, 14), 'w', pictures={'face': pic('pl_board_chemical')})


def _bar(F):
    F.put('pl_bar', (28, 18), face='s', blocks=True)
    # at the far end, tables and a sofa at a panoramic window onto a sea at dusk (the lounge kit, Eric, 14 Dec)
    F.T.add(dict(set='ln_view', at=[31, 19], face='s', scheme='noir', tag='pl_bar_view',
                 pictures={'pano': 'pictures/ln_pano_ocean.jpg'}))
    for x in (27, 28, 29):
        F.put('pl_stool', (x, 19), face='n')
    F.put('pl_sign', (31, 17), 'n', pictures={'face': pic('pl_sign_bar')})
    F.actor('pl_old_fashioned', (28, 17), face='s', still=True, off_duty=True, tag='pl_old_fashioned', talk=talk('oldfashioned', 'THE BAR', [
        opt(W('oldfashioned.honoured'), go='honoured'),
        opt(W('oldfashioned.back'), [flag('pl_staffdoor')], W('oldfashioned.back_r'),
            needs={'tier': ['valued', 'high_roller']}, unless='pl_staffdoor'),
        opt(W('oldfashioned.friendly'), [flag('pl_staffdoor')], W('oldfashioned.back_r'),
            when='pl_friendly_face', unless='pl_staffdoor'),
        opt(W('oldfashioned.fountain'), result=W('oldfashioned.fountain_r'))], pages={
            'honoured': dict(text=W('oldfashioned.honoured_t'), options=[back()])}))
    F.actor('pl_fizzy', (26, 19), face='e', still=True, off_duty=True, tag='pl_fizzy', talk=talk('fizzy', 'THE BAR', [
        opt(W('fizzy.sparkle'), [fx('heal', amount=10)], W('fizzy.sparkle_r'), cost=5),
        opt(W('fizzy.night'), [fx('afflict', kind='pl_night_picnic', secs=20)], W('fizzy.night_r'), cost=8),
        opt(W('fizzy.gossip'), result=W('fizzy.gossip_r')),
        recruit('fizzy', 'pl_fizzy')]))
    F.put('pl_keypad', (31, 20), 's', tag='pl_keypad', use=term('keypad', [
        opt(W('keypad.fix'), [flag('pl_staffdoor')], W('keypad.open_r'), skill={'mechanics': 1}, unless='pl_staffdoor'),
        opt(W('keypad.hack'), [flag('pl_staffdoor')], W('keypad.open_r'), hack=True, hard=0.1, unless='pl_staffdoor',
            fail_result=W('keypad.fail'))]))
    F.item('pl_beverage_mixer', (32, 18))
    for at in ((31, 18), (25, 20)):                                       # somewhere to sit with a drink
        F.put('cf_table_set', at, face='s')
    F.put('cf_booth', (32, 20), 'e')
    F.put('cf_jukebox', (23, 17), 'w')
    F.put('cf_lamp', (30, 20), face='s')


def _pharmacy_and_plumbing(F):
    drained = 'drained:pl_counter'
    shelf = [opt(W('counter.' + k), [fx('dose', item=item)], W('counter.bought'), cost=cost, unless=drained)
             for k, item, cost in (('mend', 'pl_dose_mend', 15), ('courage', 'pl_dose_courage', 15),
                                   ('mystery', 'pl_dose_mystery', 10))]
    F.put('pl_pill_counter', (23, 23), 'w', tag='pl_counter', use=term('counter', shelf))
    F.actor('pl_neon_leech', (23, 23), on='pl_counter', tag='pl_leech')          # clinging by the counter: it drains it
    F.put('pl_sign', (26, 22), 'n', pictures={'face': pic('pl_sign_pharmacy')})
    shop = [opt(W('happy.' + k), [fx('dose', item=item)], W('happy.bought'), cost=cost)
            for k, item, cost in (('mend', 'pl_dose_mend', 25), ('steel', 'pl_dose_steel', 30), ('professor', 'pl_dose_professor', 30),
                                  ('night', 'pl_dose_night', 20), ('wind', 'pl_dose_second_wind', 25),
                                  ('tomorrow', 'pl_dose_tomorrow', 40), ('clean', 'pl_dose_clean', 20))] + [back()]
    F.actor('pl_doctor_happy', (27, 23), face='w', still=True, off_duty=True, tag='pl_happy', talk=talk('happy', 'PHARMACY', [
        opt(W('happy.shop'), go='shop'),
        opt(W('happy.sample'), [fx('take', item='pl_mite_sample'), flag('pl_mites_diagnosed')], W('happy.sample_r'),
            carrying='pl_mite_sample', unless='pl_mites_diagnosed'),
        opt(W('happy.sterilize'), [system('sterilizer', 'on')], W('happy.sterilize_r'),
            when='pl_mites_diagnosed', unless='pl_sterile'),
        opt(W('happy.join'), [fx('recruit', id='pl_doctor_happy', say=W('happy.joined'))], W('happy.join_r'),
            when='pl_sterile', unless=STAFF % 'pl_doctor_happy')], pages={
            'shop': dict(text=W('happy.shop_t'), options=shop)}))
    F.put('pl_valve_panel', (32, 23), 'e', tag='pl_valves', use=term('valves', [
        opt(W('valves.shut'), [system('fountains', 'shut')], W('valves.shut_r'), needs={'fountains': 'leaking'})]))
