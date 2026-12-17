"""robotorium_lz2_talk.py - what Landing Zone 2's people and panels say and do (the area spec's section 9, "Systems and
talk panels", and section 6's four encounters): the ways back to Concourse A, the call panel and the Long Ride, Alastair
the Lift Attendant, the machine room's winding gear and vents console, Quarantine Control's booth and its two key
switches, the airlock and its screening, the balcony's Monoids, the Virtuous at the glass, the Quarantine Cell's way
out and the confiscation locker. Every line is a key into words/robotorium.json (W(key, 'lz2') is "@rt.lz2.<key>";
robotorium_lz2_words.py holds them).
"""
from robotorium_kit import W, msg, flag, fx, opt, panel, read

KICK = W('kicker', 'lz2')
HELPERS = ['rt_lz2_k2_alastair', 'rt_lz2_k2_monoid', 'rt_lz2_k2_virtuous']      # whoever stands at key switch 2
SCREEN_OFF = 'rt_lz2_screen_off'                                                 # the booth's hack: screening suspended


def w(key):
    return W(key, 'lz2')


def term(prompt, title, options, **kw):
    return panel(w('prompt.' + prompt), w(title + '.title'), w(title + '.text'), options, kicker=KICK, **kw)


def reading(prompt, key):
    return read(w('prompt.' + prompt), w(key + '.title'), w(key + '.text'), kicker=KICK)


# ---------------------------------------------------------------- the ways back
def back_to_a():
    """The fire shutter, from this side: back into Concourse A's East Arcade."""
    return dict(type='effects', prompt=w('prompt.to_a'), sound='door_heavy',
                effects=[fx('travel', level='robotorium_a', arrive='lz2')])


def staff_back():
    """The staff door at the end of the corridor: back onto A's Eye in the Sky."""
    return dict(type='effects', prompt=w('prompt.to_a_staff'), sound='door_heavy',
                effects=[fx('travel', level='robotorium_a', arrive='lz2_staff')])


def shutter_console():
    return term('shutter', 'shutter', [
        opt(w('shutter.drop'), [flag('rt_lz2_shutter_down'), fx('sound', id='door_heavy')], w('shutter.drop_r'),
            unless='rt_lz2_shutter_down'),
        opt(w('shutter.raise'), result=w('shutter.raise_r'), when='rt_lz2_shutter_down')])


# ---------------------------------------------------------------- Lift 2: the call, the Long Ride, Alastair
CALL = [flag('rt_lz2_called'), fx('system', system='lz2_lift', to='on'), fx('sign', tag='call_sign', text=w('sign.called'))]


def call_panel():
    """Lift Lobby 2's call panel. Called loud, the gear grinds for 50 s and the lounge wakes (the level's triggers);
    oiled first, it comes up quiet; once Lift 2 is powered for good, the car is simply there."""
    return term('call', 'call', [
        opt(w('call.call'), [flag('rt_lz2_loud')] + CALL, w('call.call_r'),          # (loud first: the quiet way's
                                                                                   # trigger reads it as called is set)
            unless=['rt_lz2_called', 'rt_lz2_oiled', 'world:rt_lift2'], close=True),
        opt(w('call.call'), CALL, w('call.quiet_r'), when='rt_lz2_oiled',
            unless=['rt_lz2_called', 'world:rt_lift2'], close=True),
        opt(w('call.wait'), result=w('call.wait_r'), when='rt_lz2_called', unless='rt_lz2_car'),
        opt(w('call.here'), result=w('call.here_r'), when='rt_lz2_car')])


RIDE = [flag('world:rt_lift2'), flag('rt_lz2_rode'),
        fx('travel', level='robotorium_ground', arrive='lift2', show='lift2_down')]


def alastair():
    """Alastair, in his car once it has come up: the ride down and back, Button, and the second key."""
    return {"kicker": w('alastair.kicker'), "reach": 4, "prompt": w('alastair.prompt'), "greet": w('alastair.greet'),
            "idle": w('alastair.idle'), "hurt": w('alastair.hurt'), "open": [w('alastair.open')],
            "options": [
                opt(w('alastair.ride'), RIDE, w('alastair.ride_r'), unless='world:rt_lift2', close=True),
                opt(w('alastair.ride_again'), [fx('travel', level='robotorium_ground', arrive='lift2', show='lift2_down')],
                    w('alastair.ride_r'), when='world:rt_lift2', close=True),
                opt(w('alastair.b'), result=w('alastair.b_r')),
                opt(w('alastair.key'), [flag('rt_lz2_k2_alastair'), fx('park', tag='alastair', at='key2_spot')],
                    w('alastair.key_r'), when='world:rt_lift2', unless=['rt_lz2_k2_alastair', 'rt_lz2_open'], close=True),
                opt(w('alastair.key'), result=w('alastair.key_no'), unless=['world:rt_lift2', 'rt_lz2_open']),
                opt(w('alastair.leave'), result=w('alastair.leave_r'), close=True)],
            "after": [{"when": "world:rt_lift2", "open": [w('alastair.open2')]},
                      {"when": "rt_lz2_k2_alastair", "open": [w('alastair.open3')]}]}


def winding_gear():
    """Lift 2's winding gear: dry for 211 years. Oiled with Lubricant, Plain, the car comes up without a sound."""
    return term('gear', 'gear', [
        opt(w('gear.oil'), [fx('take', item='rt_oil_plain'), flag('rt_lz2_oiled'), fx('sound', id='rt_chime')],
            w('gear.oil_r'), carrying='rt_oil_plain', unless=['rt_lz2_oiled', 'rt_lz2_called', 'world:rt_lift2']),
        opt(w('gear.look'), result=w('gear.look_r'))])


def vents_console():
    """The machine room's console: the lounge's three floor vents sealed, so the Long Ride's bursts never come."""
    return term('vents', 'vents', [
        opt(w('vents.seal'), [fx('system', system='lz2_vents', to='shut'), flag('rt_lz2_vents_sealed')],
            w('vents.seal_r'), unless='rt_lz2_vents_sealed'),
        opt(w('vents.status'), result=w('vents.sealed_r'), when='rt_lz2_vents_sealed')])


# ---------------------------------------------------------------- Heavy Fuel, Grounds for Concern
def heavy_fuel():
    return term('heavy_fuel', 'fuel', [
        opt(w('fuel.oil'), [fx('drop', items=['rt_oil_plain'])], w('fuel.oil_r'), points=5,
            missing=w('fuel.poor')),
        opt(w('fuel.rest'), result=w('fuel.rest_r'))])


def coffee():
    return term('coffee', 'coffee', [
        opt(w('coffee.volt'), [fx('afflict', kind='rt_volt_brew'), fx('sound', id='heal')], w('coffee.volt_r'), points=5,
            missing=w('fuel.poor')),
        opt(w('coffee.decaf'), result=w('coffee.decaf_r'))])


# ---------------------------------------------------------------- Quarantine Control
BREACH = [fx('war', side='compliance', on='player'), fx('wake', tag='qc_drones'), flag('rt_lz2_breach'),
          fx('message', text=w('breach'), kind='broadcast', sound='alarm')]
OPEN = [flag('rt_lz2_open'), fx('system', system='lz2_quarantine', to='on'), fx('sound', id='door_heavy'),
        fx('sign', tag='airlock_sign', text=w('sign.airlock_open'))]
KEYS = [fx('open', tag='key1'), fx('open', tag='key2')]                          # both keys seen turned, and staying so


def key_switch_1():
    """Key switch 1, in the booth. It opens the airlock only with someone at key switch 2 turning theirs."""
    return term('key1', 'key1', [
        opt(w('key1.turn'), KEYS + OPEN, w('key1.both'), when=HELPERS, unless='rt_lz2_open', close=True),
        opt(w('key1.turn'), result=w('key1.alone'), unless=HELPERS + ['rt_lz2_open']),
        opt(w('key1.done'), result=w('key1.done_r'), when='rt_lz2_open')])


def key_switch_2():
    """Key switch 2, set in the glass 8 m from the first: the player cannot hold it and turn the other."""
    return term('key2', 'key2', [opt(w('key2.turn'), result=w('key2.turn_r'))])


def booth():
    """Compliance's console in the booth: the two-person rule's override, and the screening switch."""
    return term('booth', 'booth', [
        opt(w('booth.override'), OPEN, w('booth.override_r'), hack=True, hard=0.15, unless='rt_lz2_open',
            fail=BREACH, fail_result=w('booth.override_fail')),
        opt(w('booth.screening'), [fx('system', system='lz2_screening', to='off'), flag(SCREEN_OFF)],
            w('booth.screening_r'), hack=True, hard=0.15, unless=SCREEN_OFF, fail=BREACH,
            fail_result=w('booth.override_fail')),
        opt(w('booth.notice'), result=w('booth.notice_r'))])


INFECTED = [fx('hurt', amount=24, kind='acid'), fx('cloud', radius=3.0, time=3.0, damage=8, kind='acid',
                                                    color=[0.7, 1.0, 0.3], ignore='robots'),
            flag('rt_lz2_infected'), fx('message', text=w('airlock.infected'), kind='warn', sound='alarm')] + BREACH[:3]
THROUGH = [flag('rt_lz2_clean'), fx('travel', level='robotorium_b', arrive='airlock')]


def airlock():
    """The airlock's inner door, through the decontamination chamber: clean, into Concourse B; carrying a Qualia
    Cartridge with the screening on, caustic spray and Compliance after you."""
    return term('airlock', 'airlock', [
        opt(w('airlock.sealed'), result=w('airlock.sealed_r'), unless='rt_lz2_open'),
        opt(w('airlock.go'), [msg(w('airlock.clean'), 'good')] + THROUGH, w('airlock.clean'), when='rt_lz2_open',
            unless=SCREEN_OFF, without=['rt_qualia'], close=True),
        opt(w('airlock.go'), [msg(w('airlock.off'), 'info')] + THROUGH, w('airlock.off'),
            when={'all': ['rt_lz2_open', SCREEN_OFF]}, close=True),
        opt(w('airlock.go'), INFECTED, w('airlock.infected'), when='rt_lz2_open', unless=SCREEN_OFF,
            close=True, **{'with': ['rt_qualia']})])


def window_signal():
    """The long window: the Virtuous beyond it. Flash the lamp at one, and it goes to key switch 2 on its side."""
    return term('glass', 'glass', [
        opt(w('glass.flash'), [flag('rt_lz2_k2_virtuous'), fx('park', tag='virtuous_sorry', at='key2_far')],
            w('glass.flash_r'), unless=['rt_lz2_k2_virtuous', 'rt_lz2_open'], close=True),
        opt(w('glass.read'), result=w('glass.read_r'))])


# ---------------------------------------------------------------- the smoking balcony
def key_turners():
    """The Monoids, bribed: they split up, one to each key switch (the tag `key_spots`: the switches' cells, in the
    smokers' order), stand in front of it, and when both are there turn both keys together (ParkErrand; Eric, 16 Dec:
    "they should split up, move to the two keys and go through an animation that makes it clear they're turning the
    keys"). The keys turn as their hands do, 1.3 s into the clip; the airlock opens with the bolt a beat later."""
    later = lambda efs, t: [dict(e, delay=t) for e in efs]
    return fx('park', tag='smoker', at='key_spots', face=['key1', 'key2'], stand=0.85, clip='turnkey',
              say=w('monoids.count'), then=later(KEYS, 1.3) + later(OPEN + [flag('rt_lz2_k2_monoid'),
                                                                     msg(w('monoids.turned'), 'good')], 1.7))


def monoids():
    return {"kicker": w('monoids.kicker'), "reach": 5, "prompt": w('monoids.prompt'), "greet": w('monoids.greet'),
            "idle": w('monoids.idle'), "hurt": w('monoids.hurt'), "open": [w('monoids.open')],
            "options": [
                opt(w('monoids.view'), result=w('monoids.view_r')),
                opt(w('monoids.bribe_pts'), [flag('rt_lz2_bribed'), key_turners()],
                    w('monoids.bribe_r'), points=20, missing=w('monoids.poor'), unless=['rt_lz2_bribed', 'rt_lz2_open'],
                    close=True),
                opt(w('monoids.bribe_sticks'), [fx('take', item='rt_coolant'), flag('rt_lz2_bribed'), key_turners()],
                    w('monoids.bribe_r'), carrying='rt_coolant', unless=['rt_lz2_bribed', 'rt_lz2_open'], close=True),
                opt(w('monoids.leave'), result=w('monoids.leave_r'), close=True)]}


# ---------------------------------------------------------------- captured: the Quarantine Cell
FREED = [fx('open', tag='cell_door'), flag('rt_lz2_released')]


def dispenser():
    return term('remorse', 'remorse', [
        opt(w('remorse.take'), [fx('points', amount=-25)] + FREED, w('remorse.take_r'), close=True),
        opt(w('remorse.read'), result=w('remorse.read_r'))])


def cell_lock():
    return term('cell_lock', 'cell_lock', [
        opt(w('cell_lock.hack'), FREED, w('cell_lock.hack_r'), hack=True, hard=0.1,
            fail_result=w('cell_lock.hack_fail'), close=True),
        opt(w('cell_lock.wait'), result=w('cell_lock.wait_r'))])


def confiscation():
    return term('confiscation', 'confiscation', [
        opt(w('confiscation.take'), [fx('unstow', locker='confiscation')], w('confiscation.take_r'),
            when='stowed:confiscation'),
        opt(w('confiscation.empty'), result=w('confiscation.empty_r'), unless='stowed:confiscation')])
