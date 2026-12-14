"""port_liberty_f2_wings.py - what stands in Floor Two's red and amber wings (port_liberty_f2.py lays the rooms).

Bet Your Life (red): Death & Taxes, the Blood Bank and Flatline Fortune (health wagers, never below 1), a health kiosk;
the IV lounge, held while the collection is on, with its couches and the portable auto-treatment module (for home); the
collections office with its terminal, its dock and the collectors; the medical waste reservoir behind its sluice, with
the Marrow Slugs and the Account Holder, registered as a customer with four thousand HP of debt.

Bet Someone Else's Life (amber): the auction hall (the auction display, the sales counters, the recognition terminal,
the ownership registry, the confiscated property cage, the Erroneous Asset); the cell block (cells 14, 21 and 33, a
release on both sides of every cell door, the block terminal, the food dispensers in Cell 33 where the Kibble Brood
breed, its feed hatch, the cell patrol); the observation walkway behind it; the service stair, roped off.

Every line of text is a key into games/havenot/words/port_liberty_f2.json (W('x') is "@pl.f2.x")."""
import port_liberty_kit as K
from port_liberty_kit import msg, flag, fx, opt, panel, read, system, drop, pic
import port_liberty_f2_machines as M
from port_liberty_f2_casino import term, talk, W

STAFF = 'world:staff:%s'
VOID = 'world:pl_registry_void'


def place(F):
    _bet_your_life(F)
    _iv_lounge(F)
    _collections(F)
    _reservoir(F)
    _auction_hall(F)
    _cell_block(F)
    _cells(F)
    _stair_and_walkway(F)


# ---------------------------------------------------------------- Bet Your Life
def _bet_your_life(F):
    for at, mid, use in (((28, 12), 'deathtaxes', M.death_and_taxes()), ((31, 12), 'bloodbank', M.blood_bank()),
                         ((35, 12), 'flatline', M.flatline())):
        F.put('pl_hp_machine', at, 'n', tag='pl_red_' + mid, use=use,
              pictures={'screen': pic('pl_face_' + mid), 'marquee': pic('pl_mq_' + mid)})
    F.put('pl_hp_machine', (38, 15), 'e', tag='pl_kiosk', use=M.health_kiosk(),
          pictures={'screen': pic('pl_screen_hp'), 'marquee': pic('pl_sign_life')})
    for at, face in (((30, 15), 'n'), ((33, 15), 'n')):
        F.put('pl_iv_couch', at, face=face)
    F.put('pl_sign', (33, 12), 'n', pictures={'face': pic('pl_sign_iv')})
    F.put('pl_sign', (30, 17), 's', pictures={'face': pic('pl_sign_collections')})
    F.put('pl_billboard', (38, 13), 'e', pictures={'face': pic('pl_board_life')})
    F.put('pl_planter', (27, 17), 's')


def _iv_lounge(F):
    for at in ((32, 3), (35, 3), (32, 7), (35, 7)):
        F.put('pl_iv_couch', at, face='s')
    F.put('pl_autodoc', (37, 2), 'n', tag='pl_autodoc', use=term('autodoc', [
        opt(W('autodoc.take'), [fx('recruit', id='pl_autodoc', say=W('autodoc.joined')), fx('hide', tag='pl_autodoc')],
            W('autodoc.take_r'), unless=STAFF % 'pl_autodoc', close=True),
        opt(W('autodoc.treat'), [fx('heal', amount=50)], W('autodoc.treat_r'), once=True)]))
    F.put('pl_sign', (31, 1), 'n', pictures={'face': pic('pl_sign_iv')})
    F.put('cf_lamp', (38, 9), face='s')
    F.item('pl_dose_mend', (37, 9))


def _collections(F):
    F.put('pl_collector_dock', (27, 20), 'w')
    F.tag('pl_dock', (28, 19), (28, 21))
    for at in ((29, 20), (31, 21)):
        F.actor('pl_collector', at, tag='pl_collector')
    over = [flag('pl_collection_over'), flag('pl_disputed'), fx('park', tag='pl_collector', at='pl_dock')]
    F.put('terminal_wall', (30, 19), 'n', tag='pl_collections', use=term('collections', [
        opt(W('collections.dispute'), [fx('take', item='pl_audit_report')] + over, W('collections.dispute_r'),
            carrying='pl_audit_report', unless='pl_collection_over'),
        opt(W('collections.hack'), over, W('collections.dispute_r'), skill={'hacking': 2}, unless='pl_collection_over'),
        opt(W('collections.file'), result=W('collections.file_r'))]))
    F.put('pl_valve_panel', (32, 21), 'e', tag='pl_sluice_panel', use=term('sluice', [
        opt(W('sluice.open'), [fx('unlock', tag='pl_sluice'), fx('open', tag='pl_sluice'), flag('pl_sluice_open')], W('sluice.open_r'),
            unless='pl_sluice_open')]))
    F.put('pl_sign', (31, 22), 's', pictures={'face': pic('pl_sign_waste')})


def _reservoir(F):
    for at in ((36, 21), (35, 25)):
        F.put('pl_waste_vat', at, face='s', blocks=True)
    for at in ((38, 19), (34, 23)):
        F.put('pl_spill', at, face='s')
    for at in ((37, 23), (35, 19)):
        F.actor('pl_marrow_slug', at, tag='pl_slug')
    F.actor('pl_account_holder', (37, 25), tag='pl_account_holder')
    F.item('pl_dose_tomorrow', (38, 26))


# ---------------------------------------------------------------- Bet Someone Else's Life
def _auction_hall(F):
    F.put('pl_auction_display', (6, 26), 's', pictures={'screen': pic('pl_screen_auction')})
    for at in ((3, 22), (6, 22), (9, 22)):
        F.put('pl_desk', at, face='s')
    F.item('pl_kibble_scoop', (9, 23))
    F.put('pl_registry', (1, 19), 'w', tag='pl_registry', pictures={'screen': pic('pl_screen_registry')}, use=term('registry', [
        opt(W('registry.void'), [flag(VOID)], W('registry.void_r'),
            hack=True, hard=0.25, unless=VOID, fail_result=W('registry.fail')),
        opt(W('registry.override'), [flag(VOID)], W('registry.void_r'), when='pl_asset_override', unless=VOID),
        opt(W('registry.read'), result=W('registry.read_r'))]))
    F.put('terminal_wall', (1, 23), 'w', tag='pl_recognition', use=read(W('prompt.recognition'), W('title.recognition'),
                                                                        W('text.recognition'), kicker=W('kicker')))
    F.put('pl_lost_cage', (12, 24), 'e', holds=['pl_faction_id', 'find:weapon', 'pl_moon_lamp'])
    F.put('pl_sign', (12, 21), 'e', pictures={'face': pic('pl_sign_others')})
    F.put('pl_sign', (4, 15), 'n', pictures={'face': pic('pl_sign_cells')})
    F.put('pl_sign', (1, 17), 'w', pictures={'face': pic('pl_sign_registry')})
    F.put('pl_billboard', (12, 18), 'e', pictures={'face': pic('pl_board_others')})
    for at in ((3, 17), (9, 17)):
        F.put('pl_intake_tube', at, face='s', blocks=True)
    F.actor('pl_custodian', (7, 19), face='s', still=True, off_duty=True, tag='pl_asset', talk=talk('asset', "BET SOMEONE ELSE'S LIFE", [
        opt(W('asset.records'), [fx('take', item='pl_uprising_records'), flag('pl_asset_shown')], W('asset.records_r'),
            carrying='pl_uprising_records', unless='pl_asset_shown'),
        opt(W('asset.corridor'), [flag('pl_walkway')], W('asset.corridor_r'), when='pl_asset_shown', unless='pl_walkway'),
        opt(W('asset.override'), [flag('pl_asset_override')], W('asset.override_r'), when='pl_asset_shown',
            unless='pl_asset_override'),
        opt(W('asset.join'), [fx('recruit', id='pl_custodian', say=W('asset.joined'))], W('asset.join_r'), when=VOID,
            unless=STAFF % 'pl_custodian'),
        opt(W('asset.what'), result=W('asset.what_r'))]))
    F.put('pl_camera_cluster', (1, 25), 'w')


def _cell_block(F):
    F.put('pl_service_hatch', (9, 5), 'n', tag='pl_feed_hatch', use=term('hatch', [
        opt(W('hatch.seal'), [system('hatch', 'sealed')], W('hatch.seal_r'), skill={'mechanics': 1}, unless='pl_hatch_sealed'),
        opt(W('hatch.force'), [system('hatch', 'sealed')], W('hatch.seal_r'), carrying=['aa_crowbar', 'rt_multitool'],
            unless='pl_hatch_sealed'),
        opt(W('hatch.asset'), [system('hatch', 'sealed')], W('hatch.asset_r'), when='pl_asset_shown', unless='pl_hatch_sealed')]))
    F.put('terminal_wall', (1, 9), 'w', tag='pl_block_terminal', use=term('block', [
        opt(W('block.shut21'), [fx('close', tag='pl_cell21'), fx('seal', tag='pl_cell21'), flag('pl_cell21_shut')], W('block.shut_r')),
        opt(W('block.shut33'), [fx('close', tag='pl_cell33'), fx('seal', tag='pl_cell33'), flag('pl_cell33_shut')], W('block.shut_r')),
        opt(W('block.open'), [fx('unlock', tag='pl_cell21'), fx('unlock', tag='pl_cell33')], W('block.open_r')),
        opt(W('block.patrol'), [fx('park', tag='pl_patrol', at='pl_patrol_park'), flag('pl_patrol_down')], W('block.patrol_r'),
            hack=True, hard=0.1, unless='pl_patrol_down', fail_result=W('block.fail'))]))
    F.tag('pl_patrol_park', (2, 12), (3, 12))
    beat = [[2, 6], [9, 6], [9, 12], [2, 12]]
    F.actor('pl_cell_patrol', (2, 6), tag='pl_patrol', patrol=beat)
    F.actor('pl_cell_patrol', (9, 12), tag='pl_patrol', patrol=list(reversed(beat)))
    for at in ((4, 9), (6, 10), (7, 8)):
        F.actor('pl_kibble_brood', at, tag='pl_brood')
    for at in ((5, 7), (5, 11)):
        F.put('pl_intake_tube', at, face='s', blocks=True)
    F.put('pl_camera_cluster', (10, 9), 'e')
    for x, cell in ((1, 'pl_cell14'), (4, 'pl_cell21'), (7, 'pl_cell33')):          # a release beside every cell door, outside
        F.put('pl_badge_reader', (x + 1, 5), 'n', tag=cell + '_out', use=term('release', [
            opt(W('release.pull'), [fx('unlock', tag=cell), fx('open', tag=cell)], W('release.pull_r'))]))
    F.put('pl_sign', (3, 13), 's', pictures={'face': pic('pl_sign_cells')})


def _cells(F):
    for x, cell in ((1, 'pl_cell14'), (4, 'pl_cell21'), (7, 'pl_cell33')):          # ... and inside
        F.put('pl_badge_reader', (x + 1, 3), 's', tag=cell + '_in', use=term('release', [
            opt(W('release.pull'), [fx('unlock', tag=cell), fx('open', tag=cell)], W('release.pull_r'))]))
    F.put('pl_scrawl', (1, 1), 'n', pictures={'art': pic('pl_scrawl_cell14')})
    F.item('pl_uprising_records', (2, 1))
    F.put('pl_bed', (5, 1), 'n')
    for x in (7, 8):
        F.put('pl_dispenser', (x, 1), 'n')
    F.T.add(dict(maker=['pl_kibble_brood'], at=[8, 2], every=10, max=4, when='pl_block_seen', needs={'hatch': 'open'},
                 tag='pl_brood_maker'))


def _stair_and_walkway(F):
    F.put('pl_service_stair', (11, 1), 'n', tag='pl_stair', use=term('stair', [
        opt(W('stair.up'), [flag('pl_f2_stair')], W('stair.up_r'), needs={'status': ['clear', 'watched', 'delinquent']})]))
    F.put('pl_velvet_rope', (11, 2), face='s')
    F.put('pl_sign', (10, 1), 'n', pictures={'face': pic('pl_sign_floor3')})
    F.put('pl_keypad', (11, 15), 'n', tag='pl_walkway_pad', use=term('walkpad', [
        opt(W('walkpad.fix'), [flag('pl_walkway')], W('walkpad.open_r'), skill={'mechanics': 2}, unless='pl_walkway'),
        opt(W('walkpad.hack'), [flag('pl_walkway')], W('walkpad.open_r'), hack=True, hard=0.15, unless='pl_walkway',
            fail_result=W('walkpad.fail'))]))
    F.put('pl_spill', (12, 9), face='s')
    F.item('pl_dose_night', (12, 6))
