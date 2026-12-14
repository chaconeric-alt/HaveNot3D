"""port_liberty_gate_things.py - what stands in Port Liberty's Gate (port_liberty_gate.py): the facade's marquee,
billboards and banners, the payroll kiosks, the valet, the crab pile and the culvert's grate outside; the weapons
check, the badge reader, the scanner arch, the security booth and the turrets in the concourse; Miss Peaches, the map
board, the Armed Guest hatch, lost property, the Grand Arcade doors and the VIP lift in reception; and the culvert's
leeches and the dead mercenary in it. Every panel's words are keys into games/havenot/words/port_liberty.json.
"""
from port_liberty_kit import (W, msg, flag, fx, opt, read, terminal, system, tally, drop, pic, OK_STATUS)

BOARDS = [((4, 13), 'affections'), ((6, 13), 'chemical'), ((8, 13), 'bar'), ((12, 13), 'paycheck'),
          ((14, 13), 'cards'), ((16, 13), 'life'), ((18, 13), 'others')]
STOW = 'stowed:front'
GUEST = {'tier': ['guest', 'valued', 'high_roller']}                  # registered: the Grand Arcade is open to them


def place(F):
    _forecourt(F)
    _concourse(F)
    _reception(F)
    _culvert(F)


# ---------------------------------------------------------------- outside
def _forecourt(F):
    F.T.add(dict(at=[10, 19], start=True, face='n'))
    F.put('pl_marquee', (10, 13), face='s', pictures={'sign': pic('pl_marquee')})
    for at, name in BOARDS:
        F.put('pl_billboard', at, 'n', pictures={'face': pic('pl_board_' + name)})
    for at, wall, badge in (((3, 15), 'w', 'eagle'), ((3, 17), 'w', 'mask'), ((18, 15), 'e', 'phoenix'), ((18, 17), 'e', 'eye')):
        F.put('pl_banner', at, wall, pictures={'badge': pic('pl_em_badge_' + badge)})
    for x in (4, 6):                                                    # two dead payroll kiosks, one that works
        F.put('pl_payroll_kiosk', (x, 13), 'n', broken=True, pictures={'screen': pic('pl_screen_dead'), 'top': pic('pl_em_coin')},
              use=read(W('prompt.kiosk_dead'), W('title.kiosk_dead'), W('text.kiosk_dead')))
    F.put('pl_payroll_kiosk', (5, 13), 'n', tag='pl_kiosk', pictures={'screen': pic('pl_screen_payroll'), 'top': pic('pl_em_coin_green')},
          use=terminal('kiosk', 'kiosk', W('text.kiosk'), [
              opt(W('kiosk.cash'), [fx('take', item='pl_payroll_card'), fx('credits', amount=25)], W('kiosk.cash_r'),
                  carrying='pl_payroll_card', missing=W('kiosk.no_card')),
              opt(W('kiosk.reissue'), [drop('pl_faction_id'), flag('pl_id_reissued')], W('kiosk.reissue_r'),
                  carrying='pl_payroll_card', missing=W('kiosk.no_card'), unless='pl_id_reissued'),
              opt(W('kiosk.balance'), result=W('kiosk.balance_r'))]))
    F.put('pl_camera_cluster', (11, 13), 'n', watch=dict(range=16, cone=110, eye=3.0, do=[msg(W('welcome'))], again=60))
    F.put('pl_camera_cluster', (17, 13), 'n')                           # (most are inert)
    F.put('pl_camera_cluster', (3, 19), 'w')
    for at in ((7, 17), (13, 17)):
        F.put('pl_lamp_post', at, face='s')
    F.put('pl_shuttle_post', (10, 20), 's', use=dict(type='effects', prompt=W('prompt.post'), sound='door_heavy',
          effects=[fx('end', title=W('post.title'), text=W('post.text'))]))
    # the valet and the vehicle gate, east
    F.put('pl_valet_stand', (17, 14), 'e')
    F.actor('pl_valet', (16, 14), face='e', still=True, off_duty=True, tag='pl_valet', talk=dict(kicker='VALET', greet=W('valet.greet'), idle=W('valet.idle'),
            hurt=W('valet.hurt'), open=W('valet.open'), options=[
                opt(W('valet.ticket'), [fx('take', item='pl_valet_ticket'), flag('pl_valet_done'),
                                        drop('pl_glove_box', 'pl_payroll_card', delay=5.0)], W('valet.ticket_r'),
                    carrying='pl_valet_ticket', unless='pl_valet_done'),
                opt(W('valet.where'), result=W('valet.where_r'))]))
    F.put('pl_barrier', (17, 18), face='w')
    for at in ((16, 19), (18, 19), (16, 17)):
        F.put('pl_bollard', at, face='s')
    F.put('bk_crates', (14, 19), 's')
    F.put('bk_crates', (5, 20), 's')
    # the crab pile, west, and what the crabs have hoarded by it
    F.put('pl_trash_pile', (3, 16), 'w', tag='pl_crab_nest')
    F.item('pl_tokens', (4, 16))
    F.item('pl_tokens', (4, 15))
    F.item('pl_payroll_card', (4, 17))
    for at in ((5, 16), (6, 17), (5, 18)):
        F.actor('pl_credit_crab', at)
    F.item('pl_payroll_card', (8, 16))                                  # dropped in the litter
    F.item('pl_tokens', (12, 18))
    # the culvert's grate, and its hasp
    F.put('pl_hasp', (3, 19), 'w', tag='pl_hasp', use=terminal('pry', 'pry', W('text.pry'), [
        opt(W('pry.skill'), [flag('pl_grate_open')], W('pry_r'), skill={'mechanics': 1}, unless='pl_grate_open', close=True),
        opt(W('pry.tool'), [flag('pl_grate_open')], W('pry_r'), carrying=['aa_crowbar', 'rt_multitool'], unless='pl_grate_open',
            close=True)]))


# ---------------------------------------------------------------- the checkpoint
def _concourse(F):
    F.put('pl_check_counter', (5, 9), 'n', tag='pl_check', use=terminal('check', 'check', W('text.check'), [
        opt(W('check.stow'), [fx('stow', locker='front', empty=W('check.empty'))], W('check.stow_r'), unless=STOW),
        opt(W('check.back'), [fx('unstow', locker='front')], W('check.back_r'), when=STOW)]))
    F.put('pl_sign', (7, 9), 'n', pictures={'face': pic('pl_sign_check')})
    F.put('pl_badge_reader', (9, 10), 'n', tag='pl_reader', use=terminal('reader', 'reader', W('text.reader'), [
        opt(W('reader.id'), [flag('pl_gate_open'), flag('pl_screened'), flag('pl_armed_ok')], W('reader.id_r'),
            carrying='pl_faction_id', needs=OK_STATUS, unless='pl_gate_open'),
        opt(W('reader.guest'), [flag('pl_gate_open'), flag('pl_screened')], W('reader.guest_r'), when=STOW, needs=OK_STATUS,
            unless='pl_gate_open'),
        opt(W('reader.guest'), result=W('reader.guest_no'), unless=[STOW, 'pl_gate_open'])]))
    F.put('arch_security', (10, 9), face='n', tag='pl_arch', walk=dict(
        need='armed', once=False, cooldown=4.0, unless='pl_armed_ok', color=[1.0, 0.25, 0.6], sound='alarm',
        effects=[system('status', 'trespasser')], idle_text=W('arch.idle')))
    F.put('bk_console', (14, 9), 'n', screen='STATUS', tag='pl_booth', use=terminal('booth', 'booth', W('text.booth'), [
        opt(W('booth.reset'), [system('status', 'clear')], W('booth.reset_r'), hack=True, hard=0.15,
            needs={'status': ['watched', 'trespasser']}, fail_result=W('booth.reset_fail')),
        opt(W('booth.footage'), result=W('booth.footage_r')),
        opt(W('booth.key'), [drop('pl_lost_key'), flag('pl_lost_key_taken')], W('booth.key_r'), unless='pl_lost_key_taken')]))
    F.put('pl_sign', (16, 9), 'n', pictures={'face': pic('pl_sign_security')})
    for at in ((8, 10), (12, 11)):                                      # the checkpoint's turrets: they mind only a Trespasser
        F.actor('turret', at, faction='pl_security', tag='pl_turrets')
    F.put('pl_camera_cluster', (5, 11), 's')
    F.put('pl_camera_cluster', (15, 11), 's')


# ---------------------------------------------------------------- reception
def _reception(F):
    peaches = dict(kicker='RECEPTION', greet=W('peaches.greet'), idle=W('peaches.idle'), hurt=W('peaches.hurt'),
                   open=W('peaches.open'), options=[
        opt(W('peaches.register'), [system('tier', 'guest'), system('status', 'clear'), flag('pl_registered'),
                                    fx('points', amount=5), drop('pl_guest_card')], W('peaches.register_r'),
            unless=['pl_registered', 'pl_valued'], needs=OK_STATUS),
        opt(W('peaches.show_id'), [system('tier', 'valued'), system('status', 'clear'), flag('pl_registered'), flag('pl_valued'),
                                   fx('points', amount=10)], W('peaches.show_id_r'),
            carrying='pl_faction_id', unless='pl_valued', needs=OK_STATUS),
        opt(W('peaches.comp'), [drop('health'), flag('pl_comp_used')], W('peaches.comp_r'), when='pl_valued', unless='pl_comp_used'),
        opt(W('peaches.recordings'), [fx('take', item='pl_recordings'), fx('afflict', kind='pl_high_spirits'),
                                      flag('pl_recordings_back')], W('peaches.recordings_r'),
            carrying='pl_recordings', unless='pl_recordings_back'),
        opt(W('peaches.join'), [fx('recruit', id='pl_miss_peaches', say=W('peaches.joined'))], W('peaches.join_r'),
            when='pl_recordings_back', unless='world:staff:pl_miss_peaches'),
        opt(W('peaches.status'), go='status'),
        opt(W('peaches.about'), go='about'),
        opt(W('peaches.her'), go='her')],
        pages={name: dict(text=W('peaches.%s_t' % name), options=[opt(W('peaches.back'), go='start')])
               for name in ('status', 'about', 'her')})
    F.put('pl_desk', (12, 4), face='s')
    F.actor('pl_miss_peaches', (12, 3), face='s', still=True, off_duty=True, tag='pl_peaches', talk=peaches)
    F.put('pl_map_stand', (8, 6), face='e', pictures={'mark': pic('pl_em_corp')},
          use=terminal('map', 'map', W('text.map'), [], panel='map_board', size='wide', map=dict(storey=0, layers=[])))
    F.T.add(dict(at=[12, 2], start='arcade', face='s'))                # where Floor One's way down brings the player
    F.put('pl_arcade_doors', (12, 1), 'n', use=terminal('arcade', 'arcade', W('text.arcade'), [
        opt(W('arcade.up'), [fx('travel', level='pl_f1', arrive='arcade', show='pl_arcade')], needs=GUEST),
        opt(W('arcade.knock'), result=W('arcade.knock_r'))]))
    F.put('pl_vip_lift', (15, 1), 'n', use=terminal('vip', 'vip', W('text.vip'), [
        opt(W('vip.up'), [fx('travel', level='pl_f2', arrive='lounge', show='pl_escalator')], W('vip.up_r'),
            needs={'tier': 'high_roller'}, close=True)]))
    F.T.add(dict(at=[15, 2], start='vip', face='s'))                   # where the VIP elevator brings a High Roller down
    F.put('pl_sign', (16, 1), 'n', pictures={'face': pic('pl_sign_vip')})
    F.put('pl_sign', (9, 1), 'n', pictures={'face': pic('pl_sign_arcade')})
    F.put('pl_sign', (8, 7), 's', pictures={'face': pic('pl_sign_reception')})
    F.put('pl_hatch', (5, 7), 's', tag='pl_hatch', use=terminal('hatch', 'hatch', W('text.hatch'), [
        opt(W('hatch.take'), [fx('unstow', locker='front')], W('hatch.take_r'), when=STOW)]))
    F.put('pl_lost_cage', (17, 3), 'e', use=terminal('lost', 'lost', W('text.lost'), [
        opt(W('lost.browse'), [drop('pl_effects'), flag('pl_lost_browsed')], W('lost.browse_r'), unless='pl_lost_browsed')]))
    F.put('pl_sign', (17, 5), 'e', pictures={'face': pic('pl_sign_lost')})
    opened = [drop('pl_faction_id', 'pl_valet_ticket', 'pl_moon_lamp'), flag('pl_luggage_open')]
    F.put('pl_luggage', (16, 6), face='w', tag='pl_luggage', use=terminal('luggage', 'luggage', W('text.luggage'), [
        opt(W('luggage.pick'), opened, W('luggage_r'), skill={'mechanics': 1}, unless='pl_luggage_open'),
        opt(W('luggage.hack'), opened, W('luggage_r'), hack=True, hard=0.1, unless='pl_luggage_open',
            fail_result=W('luggage.fail')),
        opt(W('luggage.key'), opened, W('luggage_r'), carrying='pl_lost_key', unless='pl_luggage_open')]))
    _lounge(F)
    for at, wall in (((6, 7), 's'), ((14, 7), 's')):                    # the cameras that mind the unregistered
        F.put('pl_camera_cluster', at, wall, watch=dict(range=28, cone=130, eye=3.0, again=12,
              do=[system('status', 'watched')], unless=['pl_registered', 'pl_screened', 'pl_trespassed']))


def _lounge(F):
    """The lounge off reception, as a small lounge is laid out (the lounge kit, in its violet scheme; Eric, 14 Dec):
    seats against its walls with pictures over them, a table in the middle with room to walk round it, a lamp in the
    corner, a window onto somewhere else."""
    sc = dict(scheme='neon')
    F.put('ln_sofa', (5, 1), 'n', **sc)
    F.put('ln_frame_wide', (5, 1), 'n', pictures={'art': 'pictures/ln_art_horizon.jpg'}, **sc)
    F.put('ln_chair_lounge', (4, 2), 'w', **sc)
    F.put('ln_frame_art', (4, 2), 'w', pictures={'art': 'pictures/ln_art_orbits.jpg'}, **sc)
    F.put('ln_porthole', (4, 3), 'w', pictures={'view': 'pictures/ln_view_city.jpg'}, **sc)
    F.put('ln_chair_egg', (4, 4), 'w', **sc)
    F.put('ln_table_end', (4, 1), 'w', offset=[-1.2, 0, -1.2], **sc)
    F.put('ln_table_round', (5, 2), face='s', offset=[2.0, 0, 2.0], tag='pl_lounge_table', **sc)
    F.put('ln_planter', (7, 1), 'n', **sc)


# ---------------------------------------------------------------- the culvert
def _culvert(F):
    F.put('an_body', (1, 11), face='s')
    F.item('pl_payroll_card', (1, 11))
    F.item('pl_tokens', (1, 12))
    for at in ((1, 13), (1, 16)):
        F.actor('pl_neon_leech', at)
