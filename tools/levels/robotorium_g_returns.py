"""robotorium_g_returns.py - the Ground Floor's Returns Cage (Eric's playtesters, 14 Dec): a bank of nine small lockers on
its south wall, each a door of its own with a signal lamp up and right of it (green: something in it, free to open;
red: something in it, locked; dark: empty), and the returns console on its north wall that says, locker by locker,
what is in it, why it came back and what it is worth now, and releases a locked one for a restocking fee. Three
treasures, three worthless things returned for bleak reasons, three that should not be opened: twelve Receipt Worms,
a furious Desktop Defender and cans of arsenic pentafluoride sold as air freshener. Two banks beside it stand shut and
dark, out of service. Called by robotorium_g_things.lobbies; its words are words/robotorium.json's `ret.*`.
"""
import math
from robotorium_kit import W, msg, flag, fx, opt, panel

BANK = (32, 20)                  # the bank, against the cage's south wall, facing north into it
FACE = 'n'
COLS = (-0.49, 0.0, 0.49)        # its compartments, across it (kits_robotorium_ground2.py) ...
ROWS = (0.66, 0.99, 1.32)        # ... and up it
FEE = 10                         # the restocking fee, in Reward Points
GAS = dict(radius=4.5, time=20, damage=20, kind='poison', color=[0.72, 0.95, 0.22])   # a gas mask keeps it out

# locker number (1 top left .. 9 bottom right, as the console reads them): what it holds, and how it is locked
LOCKERS = {
    1: dict(key='boombox', loot=['rt_boombox'], locked=True),
    2: dict(key='rock', loot=['rt_ret_rock']),
    3: dict(key='worms', worms=12),
    4: dict(key='mug', loot=['rt_ret_mug']),
    5: dict(key='gyro', loot=['rt_ret_gyro'], locked=True),
    6: dict(key='freshener', gas=True),
    7: dict(key='defender', actor='defender', locked=True),
    8: dict(key='spine', loot=['rt_spine']),
    9: dict(key='coupon', loot=['rt_ret_coupon']),
}


def _yaw(face):
    return {'s': 0.0, 'n': math.pi, 'e': math.pi / 2, 'w': -math.pi / 2}[face]


def _on_bank(base, lx, ly, lz):
    """A point of the bank (its model's x across, y up, z out of its face) as an offset in the level, from the bank's
    own offset `base` (it is put against its wall)."""
    a = _yaw(FACE)
    x = lx * math.cos(a) + lz * math.sin(a)
    z = -lx * math.sin(a) + lz * math.cos(a)
    return [round(base[0] + x, 3), round(ly, 3), round(base[2] + z, 3)]


def _use(n, d):
    """Locker n's door: what opening it does (a locker: SPEC 4.4's `locker`), its lamp put out as it empties."""
    u = dict(type='locker', prompt=W('ret.prompt'), text=W('ret.%s_out' % d['key']),
             effects=[fx('hide', tag='ret_lamp_%d' % n), fx('hide', tag='ret_green_%d' % n)])
    if not d.get('actor'):                           # (a locker says its text only when something comes out of it)
        u['effects'].append(msg(W('ret.%s_out' % d['key']), 'bad' if d.get('gas') else 'warn' if d.get('worms') else 'info'))
    if d.get('loot'):
        u['loot'] = [dict(item=i) for i in d['loot']]
    if d.get('actor'):
        u['actor'] = d['actor']
    if d.get('worms'):
        u['effects'].append(fx('spawn', tag='returns_floor', actor='rt_worm', count=d['worms']))
    if d.get('gas'):
        u['effects'].append(fx('cloud', **GAS))
    if d.get('locked'):
        u.update(when='rt_ret_%d' % n, locked_prompt=W('ret.locked_prompt'), locked=W('ret.locked'))
    return u


def place(F):
    bank = F.put('rt_return_bank', BANK, 's', tag='returns_bank')
    base = bank['offset']
    for n, d in LOCKERS.items():
        c, r = (n - 1) % 3, 2 - (n - 1) // 3
        F.put('rt_return_door_%d' % (r + 1), BANK, None, face=FACE, offset=_on_bank(base, COLS[c], 0.0, 0.0),
              screen=str(n), tag='ret_door_%d' % n, use=_use(n, d))
        lamp = _on_bank(base, COLS[c] + 0.245, ROWS[r] + 0.165, 0.26)
        green = dict(face=FACE, offset=lamp, tag='ret_lamp_%d' % n)
        if d.get('locked'):
            F.put('rt_signal_r', BANK, None, face=FACE, offset=lamp, tag='ret_lamp_%d' % n)
            F.put('rt_signal_g', BANK, None, hidden=True, **dict(green, tag='ret_green_%d' % n))
        else:
            F.put('rt_signal_g', BANK, None, **green)
    F.put('rt_return_bank_shut', (31, 20), 's')
    F.put_on_face('rt_return_bank_shut', (33, 19))                     # along the pyramid's face
    F.tag('returns_floor', (31, 19), (32, 19), (31, 18), (32, 18), (33, 19))
    _console(F)


def _console(F):
    """The returns console: the nine lockers, why each came back and what it is worth; release a locked one for the
    restocking fee (its red lamp out, its green on: the green one is placed hidden and shown)."""
    rel = []
    for n, d in LOCKERS.items():
        if d.get('locked'):
            rel.append(opt(W('ret.release_%d' % n), [flag('rt_ret_%d' % n), fx('hide', tag='ret_lamp_%d' % n),
                                                     fx('show', tag='ret_green_%d' % n)],
                           W('ret.released'), points=FEE, missing=W('ret.no_points'), once=True))
    rel.append(opt(W('ret.policy'), result=W('ret.policy_r')))
    F.put('terminal_desk', (31, 18), 'n', tag='returns_console', screen=W('ret.screen'),
          use=panel(W('ret.console_prompt'), W('ret.title'), W('ret.text'), rel, kicker=W('ret.kicker')))
