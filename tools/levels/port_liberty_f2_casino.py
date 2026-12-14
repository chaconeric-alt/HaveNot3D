"""port_liberty_f2_casino.py - what stands in Floor Two's green and gold (port_liberty_f2.py lays the rooms): the
escalator head, Bet Your Paycheck (the slot row, Payday Plus, Mother Fortune, the card tables and the Last Honest
Dealer, the roulette, the Wheel of Misfortune, the Auditing Machine, the cashier's cage, the pit boss and the cameras),
the prize arcade's claw machines, the High Rollers' Lounge and the security node. Every line of text is a key into
games/havenot/words/port_liberty_f2.json (W('x') is "@pl.f2.x"); the machines' panels are
port_liberty_f2_machines.py."""
import port_liberty_kit as K
from port_liberty_kit import msg, flag, fx, opt, panel, read, system, drop, pic
import port_liberty_f2_machines as M

GUEST = {'tier': ['guest', 'valued', 'high_roller']}
HIGH = {'tier': 'high_roller'}
WATCHED = {'status': 'watched'}


def W(key):
    return K.W(key, 'f2')


def term(key, options=(), **kw):
    """A terminal of Floor Two: its prompt, title and text are its words' prompt.<key>, title.<key>, text.<key>."""
    return panel(W('prompt.' + key), W('title.' + key), W('text.' + key), options, kicker=W('kicker'), **kw)


def talk(who, kicker, options, pages=None):
    t = dict(kicker=kicker, greet=W(who + '.greet'), idle=W(who + '.idle'), hurt=W(who + '.hurt'), open=W(who + '.open'),
             options=options)
    if pages:
        t['pages'] = pages
    return t


def camera(F, at, wall, reach=22):
    """A camera that marks a guest who has not yet wagered: a loiterer, a Person of Interest. It looks only while the
    cameras are watching and the guest is Clear; once they have played, it lets them be."""
    F.put('pl_camera_cluster', at, wall, watch=dict(range=reach, cone=110, eye=3.0, again=10, do=[system('status', 'watched')],
                                                   needs={'status': 'clear', 'cams': 'watching'}, unless=['pl_played']))


def place(F):
    _escalator_head(F)
    _slot_row(F)
    _banks(F)
    _floor(F)
    _walls(F)
    _arcade(F)
    _lounge(F)
    _node(F)


# ---------------------------------------------------------------- the escalator head
def _escalator_head(F):
    F.T.add(dict(at=[22, 24], start=True, face='n'))
    F.T.add(dict(at=[23, 24], start='escalator', face='n'))             # where Floor One's guest escalator brings the player
    F.put('pl_escalator', (22, 26), 's', use=dict(type='effects', prompt=W('prompt.down'), sound='door_heavy',
          effects=[fx('travel', level='pl_f1', arrive='up', show='pl_arcade')]))
    F.put('pl_sign', (24, 26), 's', pictures={'face': pic('pl_sign_floor1')})
    F.put('pl_map_stand', (20, 23), face='e', pictures={'mark': pic('pl_em_corp')},
          use=panel(W('prompt.map'), W('title.map'), W('text.map'), [], kicker=W('kicker'), panel='map_board', size='wide',
                    map=dict(storey=0, layers=[])))
    for at, wall in (((20, 26), 's'), ((25, 26), 's'), ((25, 21), 'e')):
        F.put('pl_planter', at, wall)
    F.put('pl_bench', (25, 24), 'e')
    F.put('pl_sign', (21, 21), 'n', pictures={'face': pic('pl_sign_paycheck')})
    F.put('pl_billboard', (20, 21), 'w', pictures={'face': pic('pl_board_paycheck')})


# ---------------------------------------------------------------- Bet Your Paycheck
def _slot_row(F):
    """The slot row along the north wall: Lucky Bastard, Planetary Riches, Double Trouble; the Millionaire Maker by the
    lounge's door, its jackpot lit."""
    for at, mid, use in (((15, 7), 'lucky', M.lucky_bastard()), ((16, 7), 'planets', M.planetary()),
                         ((17, 7), 'double', M.double_trouble())):
        F.put('pl_slot_cabinet', at, 'n', tag='pl_slot_' + mid, use=use,
              pictures={'face': pic('pl_face_' + mid), 'marquee': pic('pl_mq_' + mid)})
    F.put('pl_deco_cabinet', (21, 7), 'n', tag='pl_slot_millionaire', use=M.millionaire(),
          pictures={'face': pic('pl_face_millionaire'), 'jackpot': pic('pl_jackpot')})
    F.put('pl_badge_reader', (18, 7), 'n', tag='pl_vip_reader', use=term('vip', [
        opt(W('vip.show'), [flag('pl_vip_door')], W('vip.show_r'), needs=HIGH, unless='pl_vip_door')]))
    F.put('pl_sign', (20, 7), 'n', pictures={'face': pic('pl_sign_vip')})
    camera(F, (23, 7), 'n')


ROW = [('row1', 'mystical', 'planets', ['planet', 'star', 'cherry']), ('row2', 'military', 'millionaire', ['seven', 'bar', 'star']),
       ('row3', 'flirtatious', 'double', ['heart', 'cherry', 'diamond'])]


def _banks(F):
    """Two banks of slot cabinets standing out on the floor, one facing the north wall's row, one facing the roulette;
    gaps left in line with the lounge's door and the escalator. Each plays: three machines' odds and voices in turn."""
    for k, (at, face) in enumerate((((19, 9), 's'), ((20, 9), 's'), ((22, 9), 's'), ((23, 9), 's'),
                                    ((20, 17), 'n'), ((21, 17), 'n'), ((23, 17), 'n'))):
        mid, voice, pics, symbols = ROW[k % 3]
        F.put('pl_slot_cabinet', at, face=face, tag='pl_bank_%d' % k, use=M.row_slot(mid, voice, symbols),
              pictures={'face': pic('pl_face_' + pics), 'marquee': pic('pl_mq_' + pics)})


def _floor(F):
    """The middle of the floor: three card tables (the Last Honest Dealer at one), the roulette, stools round them."""
    F.put('pl_card_table', (17, 11), face='s', blocks=True)
    F.actor('pl_dealer', (17, 10), face='s', still=True, off_duty=True, tag='pl_dealer', talk=talk('dealer', 'THE CARD TABLE', [
        opt(W('dealer.play'), go='q1', unless='pl_dealer_won'),
        opt(W('dealer.about'), result=W('dealer.about_r'))], pages={
            'q1': dict(text=W('dealer.q1'), options=[
                opt(W('dealer.left'), [flag('pl_played')], W('dealer.wrong'), cost=5),
                opt(W('dealer.middle'), [flag('pl_played'), flag('pl_dealer_won'), fx('credits', amount=40)], W('dealer.right'),
                    cost=5, once=True),
                opt(W('dealer.right_card'), [flag('pl_played')], W('dealer.wrong'), cost=5),
                opt(W('m.back'), go='start')])}))
    F.put('pl_card_table', (21, 11), face='s', blocks=True)
    for x in (16, 18, 20, 22):
        F.put('pl_stool', (x, 12), face='n')
    F.put('pl_card_table', (16, 15), face='n', blocks=True)
    for x in (15, 17):
        F.put('pl_stool', (x, 14), face='s')
    F.put('pl_roulette', (19, 15), face='s', blocks=True)
    for x in (18, 20):
        F.put('pl_stool', (x, 16), face='n')
    for at in ((15, 13), (23, 13), (24, 17)):
        F.put('pl_planter', at, face='s')


def _walls(F):
    """Round the walls: Payday Plus and Mother Fortune on the west, the pit boss by the west exit; the security node's
    keypad, the Wheel of Misfortune and the Auditing Machine on the east; the cashier's cage on the south."""
    F.put('pl_payroll_kiosk', (14, 9), 'w', tag='pl_payday', pictures={'screen': pic('pl_screen_payroll'), 'top': pic('pl_em_corp')},
          use=dict(type='terminal', prompt=W('prompt.payday'), kicker=W('kicker'), title=W('title.payday'), text='@pl.voice.honest.greet',
                   options=[opt(W('payday.cash'), [fx('take', item='pl_payroll_card'), fx('credits', amount=25), flag('pl_played')],
                                W('payday.cash_r'), carrying='pl_payroll_card'),
                            opt(W('payday.points'), [fx('credits', amount=5), flag('pl_played')], W('payday.points_r'), points=10)]))
    F.put('pl_oracle', (14, 12), 'w', tag='pl_fortune', pictures={'marquee': pic('pl_mq_fortune')},
          use=dict(type='terminal', prompt=W('prompt.fortune'), kicker=W('kicker'), title=W('title.fortune'),
                   text='@pl.voice.mystical.greet', options=[
                       opt(W('fortune.token'), [flag('pl_played')], cost=5, results=[W('fortune.c%d' % k) for k in range(1, 8)]),
                       opt(W('m.leave'), close=True)]))
    F.put('pl_sign', (14, 14), 'w', pictures={'face': pic('pl_sign_others')})
    F.actor('pl_pit_boss', (14, 16), face='e', still=True, off_duty=True, tag='pl_pit_boss',
            on_death=[flag('pl_pit_pass'), fx('open', tag='pl_pit_door')], talk=talk('pitboss', 'THE PIT', [
                opt(W('pitboss.through'), [flag('pl_pit_pass')], W('pitboss.through_r'), needs={'status': 'clear'},
                    missing=W('pitboss.not_clear'), unless='pl_pit_pass'),
                opt(W('pitboss.played'), [system('status', 'clear'), flag('pl_pit_pass')], W('pitboss.played_r'),
                    when='pl_played', needs=WATCHED, unless='pl_pit_pass'),
                opt(W('pitboss.problem'), result=W('pitboss.problem_r')),
                opt(W('pitboss.scene'), [fx('anger', tag='pl_pit_boss')], W('pitboss.scene_r'), unless='pl_pit_pass', close=True)]))
    F.put('pl_keypad', (25, 9), 'e', tag='pl_node_keypad', use=term('nodepad', [
        opt(W('nodepad.fix'), [flag('pl_node_door')], W('nodepad.open_r'), skill={'mechanics': 2}, unless='pl_node_door'),
        opt(W('nodepad.hack'), [flag('pl_node_door')], W('nodepad.open_r'), hack=True, hard=0.15, unless='pl_node_door',
            fail_result=W('nodepad.fail')),
        opt(W('nodepad.staff'), [flag('pl_node_door')], W('nodepad.open_r'), needs={'staff': ['employee', 'management']},
            unless='pl_node_door')]))
    F.put('pl_wheel', (25, 11), 'e', tag='pl_wheel', pictures={'wheel': pic('pl_wheel_face')},
          use=dict(type='terminal', prompt=W('prompt.wheel'), kicker=W('kicker'), title=W('title.wheel'),
                   text='@pl.voice.desperate.greet', options=[
                       opt(W('wheel.spin'), [flag('pl_played')], W('wheel.nothing'), cost=5, odds=[
                           dict(p=0.3, name=W('wheel.reward'), pays='25 cr', effects=[fx('credits', amount=25)], result=W('wheel.reward_r')),
                           dict(p=0.3, name=W('wheel.prank'), pays=W('wheel.prank_pays'), effects=[msg(W('wheel.prank_msg'))],
                                result=W('wheel.prank_r')),
                           dict(p=0.25, name=W('wheel.debuff'), pays=W('wheel.debuff_pays'), effects=[fx('afflict', kind='pl_winded', secs=15)],
                                result=W('wheel.debuff_r'))]),
                       opt(W('m.leave'), close=True)]))
    F.put('terminal_wall', (25, 17), 'e', tag='pl_auditor', use=term('auditor', [
        opt(W('auditor.start'), go='q1', unless='pl_audited')], pages={
            'q1': dict(text=W('auditor.q1'), options=[
                opt(W('auditor.q1a'), result=W('auditor.wrong')), opt(W('auditor.q1b'), go='q2'),
                opt(W('auditor.q1c'), result=W('auditor.wrong')), opt(W('m.back'), go='start')]),
            'q2': dict(text=W('auditor.q2'), options=[
                opt(W('auditor.q2a'), result=W('auditor.wrong')), opt(W('auditor.q2b'), result=W('auditor.wrong')),
                opt(W('auditor.q2c'), [flag('pl_audited'), drop('pl_audit_report'), fx('credits', amount=30)], W('auditor.done'),
                    once=True),
                opt(W('m.back'), go='start')])}))
    F.put('pl_cashier_cage', (19, 19), 's', tag='pl_cashier', use=term('cashier', [
        opt(W('cashier.dispute'), [system('status', 'clear')], W('cashier.dispute_r'), cost=25, needs=WATCHED),
        opt(W('cashier.audit'), [system('status', 'clear'), K.tally('debt', to=0)], W('cashier.audit_r'),
            carrying='pl_audit_report', needs={'status': ['watched', 'delinquent']}),
        opt(W('cashier.pay'), [K.tally('debt', add=-20)], W('cashier.pay_r'), cost=20, tally={'debt': [1, None]}),
        opt(W('cashier.balance'), result=W('cashier.balance_r'))]))
    F.put('pl_sign', (20, 19), 's', pictures={'face': pic('pl_sign_cashier')})
    F.put('pl_sign', (25, 15), 'e', pictures={'face': pic('pl_sign_life')})
    F.put('pl_sign', (15, 19), 's', pictures={'face': pic('pl_sign_prizes')})
    camera(F, (25, 10), 'e')
    F.item('pl_payroll_card', (24, 18))


# ---------------------------------------------------------------- the prize arcade
def _arcade(F):
    goods = {'doctorclaw': ['health', 'pl_dose_mend', 'pl_dose_bullet', 'pl_purified_water', 'pl_dose_tomorrow', 'pl_med_voucher'],
             'quartermaster': ['handgun_extended', 'cells', 'bullets', 'shells', 'grenade', 'bandolier'],
             'everybody': ['pl_snow_globe', 'pl_keychain', 'pl_mug', 'pl_keychain', 'pl_gold_chip', 'pl_mug']}
    for at, wall, mid, voice in (((15, 21), 'n', 'doctorclaw', 'insulting'), ((17, 21), 'n', 'quartermaster', 'military'),
                                 ((14, 24), 'w', 'everybody', 'flirtatious')):
        F.put('pl_claw_cabinet', at, wall, tag='pl_claw_' + mid, holds=goods[mid], use=M.claw_machine(mid, voice),
              pictures={'marquee': pic('pl_mq_' + mid)})
    F.put('pl_sign', (18, 24), 'e', pictures={'face': pic('pl_sign_prizes')})
    F.put('pl_bench', (17, 26), 's')
    F.put('pl_planter', (14, 26), 's')


# ---------------------------------------------------------------- the High Rollers' Lounge
def _lounge(F):
    F.T.add(dict(at=[17, 3], start='lounge', face='s'))                 # where the VIP elevator brings a High Roller
    F.put('pl_vip_lift', (16, 1), 'n', use=term('viplift', [
        opt(W('viplift.down'), [fx('travel', level='pl_concourse', arrive='vip', show='pl_arcade')], W('viplift.down_r'), close=True)]))
    F.put('pl_sign', (17, 1), 'n', pictures={'face': pic('pl_sign_vip')})
    F.put('pl_deco_cabinet', (22, 1), 'n', tag='pl_almighty', pictures={'face': pic('pl_face_lucky'), 'jackpot': pic('pl_mq_everybody')},
          use=term('almighty', [
              opt(W('almighty.first'), [fx('credits', amount=60)], W('almighty.first_r'), needs=HIGH, once=True),
              opt(W('almighty.second'), [drop('pl_dose_bullet', 'pl_dose_steel')], W('almighty.second_r'),
                  carrying='pl_service_key', once=True),
              opt(W('almighty.third'), [drop('pl_gold_chip')], W('almighty.third_r'), hack=True, hard=0.2, once=True,
                  fail_result=W('almighty.fail'))]))
    # a conversation pit in crimson and gold under its halo, a window onto the city (the lounge kit, Eric, 14 Dec)
    F.T.add(dict(set='ln_conversation', at=[19, 2], face='s', scheme='crimson', tag='pl_vip_set'))
    F.put('ln_window', (24, 3), 'e', scheme='crimson', pictures={'view': 'pictures/ln_view_city.jpg'})
    F.put('ln_frame_art', (18, 1), 'n', scheme='crimson', pictures={'art': 'pictures/ln_art_maze.jpg'})
    for at, wall in (((15, 5), 's'), ((24, 5), 's'), ((24, 1), 'n')):
        F.put('pl_planter', at, wall)
    F.put('pl_velvet_rope', (20, 5), face='s')
    F.put('cf_lamp', (23, 4), face='s')
    F.put('pl_vanity', (15, 3), 'w')


# ---------------------------------------------------------------- the security node
def _node(F):
    reset = [system('cams', 'reset'), system('status', 'clear')]
    F.put('pl_node_rack', (29, 8), 'e', tag='pl_node', use=term('node', [
        opt(W('node.reset'), reset, W('node.reset_r'), hack=True, hard=0.15, unless='pl_cams_reset', fail_result=W('node.fail')),
        opt(W('node.fix'), reset, W('node.reset_r'), skill={'mechanics': 2}, unless='pl_cams_reset'),
        opt(W('node.staff'), reset, W('node.reset_r'), needs={'staff': ['employee', 'management']}, unless='pl_cams_reset')]))
    F.item('pl_service_key', (28, 10))
    F.put('pl_sign', (27, 7), 'n', pictures={'face': pic('pl_sign_security')})
