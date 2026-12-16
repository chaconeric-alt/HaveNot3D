"""robotorium_b_talk.py - what Concourse B's people and panels say and do (the area spec's section 9, "Systems and talk
panels", and section 6's encounters): the airlock back, the checkpoints' scan, Compliance's lockdown, the six levers
(the monitoring desk's RECLASSIFY, the Spa's breaker and plugs, the Gallery's FEEDING TIME, a Qualia Cartridge for
Sorry, the Decanter, the Princess at the back door's grille), the Installer, the sommelier, Button, the DJ's back
office, Rise & Grind's switch, the safes and the way on. Every line is a key into words/robotorium.json (W(key, 'b') is
"@rt.b.<key>"; robotorium_b_words.py holds them).
"""
from robotorium_kit import W, msg, flag, fx, opt, panel, read

KICK = W('kicker', 'b')
COMPLIANCE_TAGS = ['spa_ward', 'spa_enforcer', 'deck_drones', 'checkpoint', 'desk_ward', 'promenade_drones']


def w(key):
    return W(key, 'b')


def term(prompt, title, options, **kw):
    return panel(w('prompt.' + prompt), w(title + '.title'), w(title + '.text'), options, kicker=KICK, **kw)


def reading(prompt, key):
    return read(w('prompt.' + prompt), w(key + '.title'), w(key + '.text'), kicker=KICK)


def cache(key, loot, **kw):
    return dict(type='cache', prompt=w('prompt.' + key), text=w('text.' + key), loot=[dict(item=i) for i in loot], **kw)


# ---------------------------------------------------------------- the ways back and on
def back_to_lz2():
    return dict(type='effects', prompt=w('prompt.to_lz2'), sound='door_heavy',
                effects=[fx('travel', level='robotorium_lz2', arrive='b')])


def way_on():
    """Landing Zone 3 is not built: the way on says so, and the Safety Dance is passed."""
    return dict(type='effects', prompt=w('prompt.lz3'), sound='door_heavy',
                effects=[flag('rt_b_studio_through'), msg(w('lz3.not_built'), 'warn')])


# ---------------------------------------------------------------- infected: the checkpoints, a plug pulled
INFECTED = [flag('rt_b_infected'), fx('war', side='compliance', on='player'), flag('rt_b_lockdown')]


def checkpoint_walk():
    """A checkpoint arch's scan: a Qualia Cartridge in the pack is infection."""
    return {"need": "", "with": ["rt_qualia"], "once": False, "cooldown": 6.0, "charges": -1, "sound": "alarm",
            "color": [1.0, 0.25, 0.4], "effects": INFECTED + [msg(w('checkpoint.infected'), 'warn')],
            "idle_text": w('checkpoint.clean')}


# ---------------------------------------------------------------- the Spa
FOLLOW = {"keep": 3.5, "leash": 16, "lost": 2.0,             # the freed Virtuous follow the player (ActorFollow)
          "says": {k: w('follow.' + k) for k in ('open', 'come', 'wait', 'stuck')}}
FREE_SPA = [fx('turn', tag='spa_virtuous', to='freed'), fx('wake', tag='spa_virtuous'),
            fx('follow', tag='spa_virtuous', **FOLLOW), flag('rt_b_spa_free'), msg(w('spa.free'), 'good')]


def spa_breaker():
    return term('spa_breaker', 'spa_breaker', [
        opt(w('spa_breaker.cut'), [fx('system', system='b_spa', to='off')] + FREE_SPA, w('spa_breaker.cut_r'),
            unless='rt_b_spa_free', close=True),
        opt(w('spa_breaker.look'), result=w('spa_breaker.look_r'))])


def recliner():
    return term('recliner', 'recliner', [
        opt(w('recliner.pull'), INFECTED + FREE_SPA, w('recliner.pull_r'), unless='rt_b_spa_free', close=True),
        opt(w('recliner.read'), result=w('recliner.read_r'))])


def spa_locker():
    return term('spa_locker', 'spa_locker', [
        opt(w('spa_locker.take'), [fx('unstow', locker='b_confiscation')], w('spa_locker.take_r'),
            when='stowed:b_confiscation'),
        opt(w('spa_locker.look'), result=w('spa_locker.look_r'), unless='stowed:b_confiscation')])


# ---------------------------------------------------------------- the Observation Deck's monitoring desk
TRUCE = [flag('rt_b_truce_broken'), msg(w('desk.reclassified'), 'good')]
CALM = [flag('rt_b_calm'), fx('peace', side='compliance', on='player'), msg(w('desk.lifted'), 'good')]
STAND_DOWN = [flag('rt_b_stood_down'), msg(w('desk.stood_down'), 'good')] + \
             [fx('pacify', tag=t) for t in COMPLIANCE_TAGS] + CALM[:2]


def monitoring_desk():
    return term('monitor', 'monitor', [
        opt(w('monitor.reclassify'), TRUCE, w('monitor.reclassify_r'), hack=True, hard=0.1,
            unless=['rt_b_truce_broken', 'rt_b_code_card'], fail=INFECTED, fail_result=w('monitor.fail')),
        opt(w('monitor.reclassify'), TRUCE, w('monitor.reclassify_r'), when='rt_b_code_card',
            unless='rt_b_truce_broken'),
        opt(w('monitor.lift'), CALM, w('monitor.lift_r'), hack=True, hard=0.1, when='rt_b_lockdown',
            unless=['rt_b_calm', 'rt_b_code_card'], fail=INFECTED, fail_result=w('monitor.fail')),
        opt(w('monitor.lift'), CALM, w('monitor.lift_r'), when={'all': ['rt_b_lockdown', 'rt_b_code_card']},
            unless='rt_b_calm'),
        opt(w('monitor.stand_down'), STAND_DOWN, w('monitor.stand_down_r'),
            when={'all': ['rt_b_code_card', 'rt_b_decanter']}, unless='rt_b_stood_down'),
        opt(w('monitor.status'), result=w('monitor.status_r'))])


# ---------------------------------------------------------------- the Gallery
def keeper_console():
    return term('keeper', 'keeper', [
        opt(w('keeper.feed'), [fx('wake', tag='exhibits'), fx('hide', tag='tubes_shut'),
                               flag('rt_b_feeding'), fx('message', text=w('keeper.feeding'), kind='broadcast',
                                                        sound='alarm')],
            w('keeper.feed_r'), unless='rt_b_feeding', close=True),
        opt(w('keeper.look'), result=w('keeper.look_r'))])


# ---------------------------------------------------------------- the Creatorium: Sorry, the slop-o-meter
def sorry():
    return {"kicker": w('sorry.kicker'), "reach": 4, "prompt": w('sorry.prompt'), "greet": w('sorry.greet'),
            "idle": w('sorry.idle'), "hurt": w('sorry.hurt'), "open": [w('sorry.open')],
            "options": [
                opt(w('sorry.ask'), result=w('sorry.ask_r')),
                opt(w('sorry.give'), [fx('take', item='rt_qualia'), flag('rt_b_sorry_qualia')], w('sorry.give_r'),
                    carrying='rt_qualia', unless='rt_b_sorry_qualia'),
                opt(w('sorry.help'), [flag('rt_b_sitin'), fx('park', tag='decanter_squad', at='yard_sitin'),
                                      fx('message', text=w('sorry.sitin'), kind='broadcast')],
                    w('sorry.help_r'), when='rt_b_sorry_qualia', unless='rt_b_sitin', close=True),
                opt(w('sorry.leave'), result=w('sorry.leave_r'), close=True)]}


def slop_o_meter():
    return term('slop', 'slop', [
        opt(w('slop.rate'), result=w('slop.rate_r')),
        opt(w('slop.buy'), [fx('drop', items=['ch_trophy_cup'])], w('slop.buy_r'), points=15, missing=w('poor'),
            once=True)])


# ---------------------------------------------------------------- Qualia Incorporated's Installer
def installer():
    return term('installer', 'installer', [
        opt(w('installer.charge'), [fx('take', item='rt_qualia_blank'), fx('drop', items=['rt_qualia'])],
            w('installer.charge_r'), carrying='rt_qualia_blank'),
        opt(w('installer.ask'), result=w('installer.ask_r'))])


# ---------------------------------------------------------------- Chez Volt
def sommelier():
    return {"kicker": w('sommelier.kicker'), "reach": 4, "prompt": w('sommelier.prompt'), "greet": w('sommelier.greet'),
            "idle": w('sommelier.idle'), "hurt": w('sommelier.hurt'), "open": [w('sommelier.open')],
            "options": [
                opt(w('sommelier.taste'), [fx('ammo', amount=0.5), fx('sound', id='heal')], w('sommelier.taste_r'),
                    points=10, missing=w('poor')),
                opt(w('sommelier.studio'), [flag('rt_b_code')], w('sommelier.studio_r')),
                opt(w('sommelier.button'), result=w('sommelier.button_r')),
                opt(w('sommelier.leave'), result=w('sommelier.leave_r'), close=True)]}


# ---------------------------------------------------------------- the Decanter's queue, the Princess
def button():
    return {"kicker": w('button.kicker'), "reach": 4, "prompt": w('button.prompt'), "greet": w('button.greet'),
            "idle": w('button.idle'), "hurt": w('button.hurt'), "open": [w('button.open')],
            "options": [
                opt(w('button.lift'), [flag('rt_b_button'), flag('world:rt_b_button'),
                                       fx('drop', items=['rt_qualia'] * 6)],
                    w('button.lift_r'), when='rt_b_decanter', unless='rt_b_button'),
                opt(w('button.wait'), result=w('button.wait_r'), unless='rt_b_decanter'),
                opt(w('button.leave'), result=w('button.leave_r'), close=True)]}


PRINCESS_FIGHT = [flag('rt_b_princess_crossed'), fx('anger', tag='princess'), fx('wake', tag='decanter_squad'),
                  msg(w('princess.literally_r'), 'warn')]


def princess_grille():
    """The Princess, through the back door's grille: flattered three times and given a gem, she opens it; two gems more,
    and the Manager Override Key comes her way, and yours."""
    return term('grille', 'grille', [
        opt(w('princess.praise'), [flag('rt_b_praise1')], w('princess.praise1_r'), unless='rt_b_praise1'),
        opt(w('princess.praise'), [flag('rt_b_praise2')], w('princess.praise2_r'), when='rt_b_praise1',
            unless='rt_b_praise2'),
        opt(w('princess.praise'), [flag('rt_b_praise3')], w('princess.praise3_r'), when='rt_b_praise2',
            unless='rt_b_praise3'),
        opt(w('princess.gem'), [fx('take', item='rt_gem'), flag('rt_b_back_open'), fx('sound', id='door_heavy')],
            w('princess.gem_r'), when='rt_b_praise3', carrying='rt_gem', unless='rt_b_back_open'),
        opt(w('princess.gem2'), [fx('take', item='rt_gem'), flag('rt_b_gem2')], w('princess.gem2_r'),
            when='rt_b_back_open', carrying='rt_gem', unless='rt_b_gem2'),
        opt(w('princess.gem3'), [fx('take', item='rt_gem'), flag('rt_b_gem3'), fx('drop', items=['rt_manager_key'])],
            w('princess.gem3_r'), when='rt_b_gem2', carrying='rt_gem', unless='rt_b_gem3'),
        opt(w('princess.literally'), PRINCESS_FIGHT, w('princess.literally_r'), unless='rt_b_princess_crossed',
            close=True)])


# ---------------------------------------------------------------- the Dance Studio, Rise & Grind
def dj_keypad():
    return term('keypad', 'keypad', [
        opt(w('keypad.code'), [fx('open', tag='dj_office')], w('keypad.code_r'), when='rt_b_code', once=True),
        opt(w('keypad.guess'), result=w('keypad.guess_r'), unless='rt_b_code')])


def dj_switch():
    return term('dj', 'dj', [
        opt(w('dj.cut'), [flag('rt_b_studio_dark')], w('dj.cut_r'), unless='rt_b_studio_dark', close=True),
        opt(w('dj.look'), result=w('dj.look_r'))])


def gym_switch():
    return term('gym', 'gym', [
        opt(w('gym.off'), [flag('rt_b_gym_off')], w('gym.off_r'), unless='rt_b_gym_off'),
        opt(w('gym.look'), result=w('gym.look_r'))])


def overseer_safe():
    return term('safe', 'safe', [
        opt(w('safe.crack'), [fx('drop', items=['mesh_armor', 'shells', 'rockets', 'statuette'])], w('safe.crack_r'),
            hack=True, hard=0.15, once=True, fail_result=w('safe.fail')),
        opt(w('safe.look'), result=w('safe.look_r'))])


# ---------------------------------------------------------------- talking before fighting
def overseer_hail():
    """The Overseer across the barricade: taunted ("literally"), it comes on furious, its field down for 6 s."""
    return {"group": "overseer", "reach": 14, "wait": 6,
            "talk": {"kicker": w('overseer.kicker'), "title": w('overseer.title'), "open": [w('overseer.open')],
                     "options": [opt(w('overseer.literally'), [fx('field', tag='overseer', down=6),
                                                                fx('hail', group='overseer', to='fight'),
                                                                msg(w('overseer.literally_r'), 'warn')],
                                     w('overseer.literally_r'), close=True),
                                 opt(w('overseer.back'), [fx('hail', group='overseer', to='fight')],
                                     w('overseer.back_r'), close=True)]},
            "ignored": [msg(w('overseer.ignored'), 'warn')]}


def filing_hail(tag):
    """A Class 1 squad at its filing: one of two words it cannot bear stuns it 4 s; else it files on, then fights."""
    stun = [fx('daze', tag=tag, secs=4), fx('hail', group=tag, to='fight')]
    return {"group": tag, "reach": 10, "wait": 8,
            "talk": {"kicker": w('filing.kicker'), "title": w('filing.title'), "open": [w('filing.open')],
                     "options": [opt(w('filing.literally'), stun, w('filing.literally_r'), close=True),
                                 opt(w('filing.optimise'), stun, w('filing.optimise_r'), close=True),
                                 opt(w('filing.back'), [fx('hail', group=tag, to='fight')], w('filing.back_r'),
                                     close=True)]},
            "ignored": [msg(w('filing.ignored'), 'warn')]}


# ---------------------------------------------------------------- the Dispensary's sheep
def sheep_talk(tag):
    """An electric sheep: fed a sleep cartridge, it follows the player (it has no attacks: it only follows)."""
    return {"kicker": w('sheep.kicker'), "open": [w('sheep.open')], "prompt": w('prompt.sheep'),
            "options": [{"label": w('sheep.feed'), "with": ["rt_sleep_cart"], "result": w('sheep.feed_r'), "close": True,
                         "effects": [fx('take', item='rt_sleep_cart'),
                                     fx('follow', tag=tag, keep=2.0, leash=8,
                                        says={"open": w('sheep.follow_open'), "come": w('sheep.baa'),
                                              "wait": w('sheep.baa'), "stuck": w('sheep.baa')})]},
                        {"label": w('sheep.pat'), "result": w('sheep.pat_r')}]}
