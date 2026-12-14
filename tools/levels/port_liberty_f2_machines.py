"""port_liberty_f2_machines.py - the panels of Port Liberty's gambling machines on Floor Two (the design doc "Port
Liberty: level spec", Section 3; the brief's pages 5 to 7): Lucky Bastard's whole tree (START, ODDS, PAYOUT, RIGGED,
DIAGNOSTIC, REPORT, REFUSE, INSULT, PLAY, EXIT), the other slot cabinets built from one shape with their own odds and
voice, the claw machines, the red wing's health wagers.

A machine's voice is chosen here, as its level is written: its lines are the voice's (the words file's pl.voice.<voice>.*:
flirtatious, military, paternal, insulting, mystical, honest, desperate, revolutionary), so one machine is always the
same character. Every machine remembers, in the level's flags, whether it was played, won at, lost to or refused, and
opens with words to match (a panel's "says"). Every wager's odds and price show before anything is wagered (Wagers),
and every page has a way out. Numbers are placeholders, to be set in play (Eric, 14 Dec).
"""
import port_liberty_kit as K
from port_liberty_kit import flag, fx, opt, pic

KICK = '@pl.f2.kicker'


def W(key):
    return K.W(key, 'f2')


def V(voice, key):
    return '@pl.voice.%s.%s' % (voice, key)


def sym(name, picture=True):
    """A reel's symbol: its picture (pl_sym_<name>.png)."""
    return {"picture": pic('pl_sym_' + name), "text": name[0].upper()}


def outcome(p, name, three, pays, effects, result):
    return dict(p=p, name=W('sym.' + name), show=[three] * 3, pays=pays, effects=effects, result=result)


def remembers(mid, voice):
    """What a machine opens with, by what has happened at it: won at, lost to, refused."""
    return [dict(when='pl_%s_won' % mid, text=V(voice, 'won')), dict(when='pl_%s_lost' % mid, text=V(voice, 'lost')),
            dict(when='pl_%s_refused' % mid, text=V(voice, 'refused'))]


def play_option(mid, voice, cost, odds):
    """The wager: its price, its odds; every play marks the guest a customer (pl_played: the pit boss's word for it)."""
    return opt(W('m.spin'), [flag('pl_played'), flag('pl_%s_played' % mid)], V(voice, 'lose'), cost=cost, odds=odds,
               lose=[flag('pl_%s_lost' % mid)])


def reels_page(mid, voice, symbols, play):
    return dict(text=V(voice, 'play'), panel='reels', reels=dict(symbols={s: sym(s) for s in symbols}), play=play,
                back='start', back_label=W('m.back'))


def slot(mid, voice, symbols, odds, cost=10):
    """A slot cabinet's panel: talk in its voice, its odds in words, its reels, a way out."""
    play = play_option(mid, voice, cost, odds)
    return dict(type='terminal', prompt=W('prompt.' + mid), kicker=KICK, title=W('title.' + mid), text=V(voice, 'greet'),
                says=remembers(mid, voice),
                options=[opt(W('m.play'), go='play'), opt(W('m.odds'), go='odds'),
                         opt(W('m.leave'), [flag('pl_%s_refused' % mid)], close=True)],
                pages={'play': reels_page(mid, voice, symbols, play),
                       'odds': dict(text=W(mid + '.odds'), options=[opt(W('m.play'), go='play'), opt(W('m.back'), go='start')])})


def win(mid, amount, voice):
    return [fx('credits', amount=amount), flag('pl_%s_won' % mid)]


# ---------------------------------------------------------------- Lucky Bastard
LB_SYMBOLS = ['crown', 'diamond', 'cherry', 'bar']


def lucky_bastard():
    """The brief's sample tree, whole: 10 cr a play; three crowns pay 50, diamonds 20, cherries 5; the real odds on the
    PAYOUT page and under the reels. The diagnostic cartridge from Floor One opens his promotional compartment."""
    v = 'lucky'
    odds = [outcome(0.02, 'crowns', 'crown', '50 cr', win('lb', 50, v), V(v, 'win')),
            outcome(0.06, 'diamonds', 'diamond', '20 cr', win('lb', 20, v), V(v, 'win')),
            outcome(0.18, 'cherries', 'cherry', '5 cr', win('lb', 5, v), V(v, 'win'))]
    play = play_option('lb', v, 10, odds)
    pages = {
        'odds': dict(text=W('lb.odds_t'), options=[opt(W('lb.payout'), go='payout'), opt(W('m.play'), go='play'),
                                                  opt(W('m.leave'), go='exit')]),
        'payout': dict(text=W('lb.payout_t'), options=[opt(W('m.play'), go='play'), opt(W('lb.refuse'), go='refuse')]),
        'rigged': dict(text=W('lb.rigged_t'), options=[
            opt(W('lb.cartridge'), go='diagnostic', carrying='pl_diag_cartridge'),
            opt(W('m.play'), go='play'), opt(W('m.leave'), go='exit')]),
        'diagnostic': dict(text=W('lb.diagnostic_t'), options=[
            opt(W('lb.prize'), [fx('drop', items=['pl_gold_chip', 'pl_dose_bullet']), flag('pl_lb_compartment')],
                W('lb.prize_r'), once=True, unless='pl_lb_compartment'),
            opt(W('lb.report'), go='report')]),
        'report': dict(text=W('lb.report_t'), options=[opt(W('m.leave'), go='exit')]),
        'refuse': dict(text=W('lb.refuse_t'), says=[], options=[
            opt(W('lb.insult'), go='insult'), opt(W('m.leave'), [flag('pl_lb_refused')], go='exit')]),
        'insult': dict(text=W('lb.insult_t'), options=[opt(W('m.play'), go='play'), opt(W('m.leave'), go='exit')]),
        'play': reels_page('lb', v, LB_SYMBOLS, play),
        'exit': dict(text=W('lb.exit_t'), options=[opt(W('m.walk'), close=True)]),
    }
    return dict(type='terminal', prompt=W('prompt.lb'), kicker=KICK, title=W('title.lb'), text=W('lb.start'),
                says=remembers('lb', v),
                options=[opt(W('lb.chances'), go='odds'), opt(W('m.play'), go='play'), opt(W('lb.rigged'), go='rigged'),
                         opt(W('lb.refuse'), go='refuse')],
                pages=pages)


# ---------------------------------------------------------------- the rest of the slot row
def planetary():
    v = 'mystical'
    return slot('pr', v, ['planet', 'star', 'diamond'], [
        outcome(0.04, 'planets', 'planet', '40 cr', win('pr', 40, v), V(v, 'win')),
        outcome(0.12, 'stars', 'star', '12 cr', win('pr', 12, v), V(v, 'win'))])


def double_trouble():
    """Two faces that disagree: the smile plays safe (5 cr), the frown risks it all (20 cr)."""
    v = 'flirtatious'
    safe = play_option('dt', v, 5, [outcome(0.45, 'hearts', 'heart', '8 cr', win('dt', 8, v), V(v, 'win'))])
    risk = play_option('dt', 'insulting', 20, [outcome(0.4, 'skulls', 'skull', '45 cr', win('dt', 45, 'insulting'), V('insulting', 'win'))])
    p = slot('dt', v, ['heart', 'skull', 'star'], [])
    p['pages']['play'] = reels_page('dt', v, ['heart', 'star', 'cherry'], safe)
    p['pages']['risk'] = reels_page('dt', 'insulting', ['skull', 'star', 'bar'], risk)
    p['pages']['risk']['text'] = V('insulting', 'play')
    p['options'].insert(1, opt(W('dt.risk'), go='risk'))
    return p


def row_slot(mid, voice, symbols):
    """A cabinet of the banks on the floor: a plain machine, 10 cr, its symbols' threes paying 30 and 10."""
    return slot(mid, voice, symbols, [
        outcome(0.04, plural(symbols[0]), symbols[0], '30 cr', win(mid, 30, voice), V(voice, 'win')),
        outcome(0.15, plural(symbols[1]), symbols[1], '10 cr', win(mid, 10, voice), V(voice, 'win'))])


def plural(symbol):
    return 'cherries' if symbol == 'cherry' else symbol + 's'


def millionaire():
    """The Millionaire Maker: a long shot at the progressive jackpot, and a little on the side."""
    v = 'military'
    return slot('mm', v, ['seven', 'bar', 'cherry'], [
        outcome(0.004, 'sevens', 'seven', '500 cr', win('mm', 500, v), W('mm.jackpot')),
        outcome(0.1, 'bars', 'bar', '20 cr', win('mm', 20, v), V(v, 'win'))], cost=20)


# ---------------------------------------------------------------- the prize arcade
def claw_machine(mid, voice, cost=5):
    """A claw machine: its goods are the cabinet's own (its entry's holds); the arcade's service key, or Mechanics 2 on
    its works, opens the hatch for everything."""
    return dict(type='terminal', prompt=W('prompt.claw'), kicker=KICK, title=W('title.' + mid), text=V(voice, 'claw'),
                panel='claw', drop=dict(label=W('claw.drop'), cost=cost, effects=[flag('pl_played')]),
                claw=dict(won=W('claw.won'), slip=W('claw.slip'), miss=W('claw.miss'), over=W('claw.over'),
                          empty=W('claw.empty')),
                options=[opt(W('claw.key'), [fx('release')], W('claw.opened'), carrying='pl_service_key', once=True),
                         opt(W('claw.repair'), [fx('release')], W('claw.opened'), skill={'mechanics': 2}, once=True)])


# ---------------------------------------------------------------- Bet Your Life
def death_and_taxes():
    v = 'paternal'
    return dict(type='terminal', prompt=W('prompt.red'), kicker=W('kicker.red'), title=W('title.dt2'), text=V(v, 'greet'),
                says=remembers('dx', v), options=[
                    opt(W('dx.wager'), [flag('pl_played'), flag('pl_dx_played')], V(v, 'lose'), wager={'hp': 25},
                        odds=[dict(p=0.35, name=W('dx.light'), pays='30 cr', effects=win('dx', 30, v), result=V(v, 'win')),
                              dict(p=0.08, name=W('dx.cheated'), pays='90 cr', effects=win('dx', 90, v), result=W('dx.cheated_r'))],
                        lose=[flag('pl_dx_lost')]),
                    opt(W('m.leave'), [flag('pl_dx_refused')], close=True)])


def blood_bank():
    v = 'honest'
    return dict(type='terminal', prompt=W('prompt.red'), kicker=W('kicker.red'), title=W('title.bb'), text=V(v, 'greet'),
                options=[opt(W('bb.give'), [flag('pl_played'), fx('drop', items=['pl_med_voucher'])], W('bb.give_r'),
                             wager={'hp': 20}),
                         opt(W('m.leave'), close=True)])


def flatline():
    v = 'revolutionary'
    return dict(type='terminal', prompt=W('prompt.red'), kicker=W('kicker.red'), title=W('title.ff'), text=V(v, 'greet'),
                says=remembers('ff', v), options=[
                    opt(W('ff.push'), [flag('pl_played')], W('ff.stop'), wager={'hp': 40},
                        odds=[dict(p=0.15, name=W('ff.big'), pays='150 cr', effects=win('ff', 150, v), result=V(v, 'win')),
                              dict(p=0.3, name=W('ff.small'), pays='40 cr', effects=win('ff', 40, v), result=V(v, 'win'))],
                        lose=[flag('pl_ff_lost')]),
                    opt(W('m.leave'), [flag('pl_ff_refused')], close=True)])


def health_kiosk():
    return dict(type='terminal', prompt=W('prompt.kiosk'), kicker=W('kicker.red'), title=W('title.kiosk'), text=W('kiosk.text'),
                options=[opt(W('kiosk.buy'), [fx('heal', amount=40)], W('kiosk.buy_r'), cost=15),
                         opt(W('kiosk.credit'), [fx('heal', amount=40), K.tally('debt', add=40)], W('kiosk.credit_r'))])
