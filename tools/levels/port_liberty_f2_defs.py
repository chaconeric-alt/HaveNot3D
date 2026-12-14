#!/usr/bin/env python3
"""Writes games/havenot/defs/port_liberty_f2.json: Floor Two's monsters (the Marrow Slug and the Account Holder, the
Kibble Brood, the collector, the cell patrol), its cast (the pit boss, the Last Honest Dealer, the Erroneous Asset; the
auto-treatment module, which goes home), its prizes, souvenirs and quest pieces. Section 3 of the design doc "Port
Liberty: level spec". Numbers are placeholders, to be set in play (Eric, 14 Dec)."""
import json, os

K = 'port_liberty'
def model(n): return 'kits/port_liberty/models/%s.glb' % n

def robot(name, mdl, word, hp=60, height=1.9, colour=(0.4, 1.0, 0.6), kicker='BET YOUR PAYCHECK', **kw):
    d = dict(name=name, robot=True, model=model(mdl), kit=K, hp=hp, speed=0, radius=0.45, height=height,
             eye=height - 0.25, sight=8, behavior='turret', blood=[1.0, 0.75, 0.4], faction='neutral',
             sounds=dict(alert='confirm', die='break'), bark_color=list(colour),
             talk=dict(kicker=kicker, greet='@pl.f2.%s.greet' % word, idle='@pl.f2.%s.idle' % word,
                       hurt='@pl.f2.%s.hurt' % word, open='@pl.f2.%s.open' % word, options=[]))
    d.update(kw)
    return d

def creature_talk(word):
    return dict(greet='@pl.off.%s.greet' % word, idle='@pl.off.%s.idle' % word, hurt='@pl.off.%s.hurt' % word,
                open='@pl.off.%s.open' % word, options=[dict(label='@pl.off.%s.ask' % word, result='@pl.off.%s.ask_r' % word)])

SLUG = dict(model='actors/pl_marrow_slug.glb', kit=K, speed=1.8, accel=8, radius=0.8, height=1.1, eye=0.8, sight=16,
            hearing=10, behavior='chaser', mass=25, blood=[0.75, 0.8, 0.5], takes=dict(fire=1.5), walk_rate=0.8,
            attacks=[dict(type='melee', damage=9, range=2.0, windup=0.5, recover=0.5, cooldown=1.4, knock=2.5, sound='squish'),
                     dict(type='ranged', projectile='spit', damage=7, range=16, min_range=4, windup=0.9, recover=0.6,
                          cooldown=4.5, muzzle=0.7, spread=2.5, sound='spit', afflict=dict(poison=3))],
            sounds=dict(alert='growl', die='squish'))

actors = {
    'pl_marrow_slug': dict(name='Marrow Slug', talk=creature_talk('slug'), hp=60, faction='pl_debtor', **SLUG),
    'pl_account_holder': dict(name='The Account Holder', talk=creature_talk('holder'), hp=260, scale=1.5,
                              faction='pl_debtor', **{k: v for k, v in SLUG.items() if k not in ('radius', 'height', 'eye')},
                              radius=1.2, height=1.6, eye=1.2),
    'pl_kibble_brood': dict(
        name='Kibble Brood', talk=creature_talk('brood'), model='actors/pl_kibble_brood.glb', kit=K, hp=10, speed=5.5, accel=40,
        radius=0.35, height=0.5, eye=0.35, sight=12, hearing=12, behavior='chaser', faction='pl_brood', blood=[0.6, 0.45, 0.25],
        walk_rate=1.3, gait=dict(burst=[0.3, 0.7], pause=[0.1, 0.3], fast=1.3, weave=0.3, weave_rate=8),
        attacks=[dict(type='melee', damage=3, range=1.2, windup=0.2, recover=0.25, cooldown=0.8, knock=0.4, sound='squish')],
        fears={'hatch': 'sealed', 'dps': 12}, sounds=dict(alert='squish', die='squish'),
        drops=[dict(item='pl_kibble_scoop', chance=0.15)]),
    'pl_collector': dict(
        name='Collector', robot=True, model='actors/pl_collector.glb', kit=K, hp=80, armor=0.1, speed=4.0, accel=10,
        radius=0.55, height=0.9, center=1.6, eye=1.6, fly=True, mass=4, sight=30, behavior='skirmisher', keep=[8, 16],
        faction='pl_collector', blood=[1.0, 0.7, 0.3], takes=dict(energy=1.4), bob=dict(height=0.1, rate=1.4),
        attacks=[dict(type='ranged', projectile='bolt', damage=8, burst=3, burst_gap=0.15, windup=0.6, recover=0.4,
                      cooldown=2.8, range=26, muzzle=1.5, spread=2.0, sound='bolt')],
        barks='@pl.f2.collector.barks', bark_color=[1.0, 0.6, 0.2], sounds=dict(alert='ping', die='break'),
        talk=dict(kicker='COLLECTIONS', greet='@pl.f2.collector.greet', idle='@pl.f2.collector.idle',
                  hurt='@pl.f2.collector.hurt', open='@pl.f2.collector.open',
                  options=[dict(label='@pl.f2.collector.who', result='@pl.f2.collector.who_r')])),
    'pl_cell_patrol': dict(
        name='Cell Patrol', robot=True, model='actors/pl_cell_patrol.glb', kit=K, hp=120, armor=0.2, speed=3.2, accel=12,
        radius=0.55, height=1.8, eye=1.6, sight=18, hearing=10, behavior='chaser', mass=30, faction='pl_patrol',
        blood=[1.0, 0.7, 0.3], walk_rate=1.0,
        attacks=[dict(type='melee', damage=10, range=2.2, windup=0.45, recover=0.5, cooldown=1.3, knock=2.0, sound='zap',
                      afflict=dict(stun=0.8))],
        barks='@pl.f2.patrol.barks', bark_color=[1.0, 0.7, 0.2], sounds=dict(alert='alarm', die='break'),
        talk=dict(kicker='CELL BLOCK', greet='@pl.f2.patrol.greet', idle='@pl.f2.patrol.idle', hurt='@pl.f2.patrol.hurt',
                  open='@pl.f2.patrol.open', options=[dict(label='@pl.f2.patrol.who', result='@pl.f2.patrol.who_r')])),
    'pl_pit_boss': robot('The Pit Boss', 'pl_pit_boss', 'pitboss', hp=150, height=2.1, colour=(0.4, 1.0, 0.5)),
    'pl_dealer': robot('The Last Honest Dealer', 'pl_dealer', 'dealer', colour=(0.4, 1.0, 0.6)),
    'pl_custodian': robot('The Erroneous Asset', 'pl_custodian', 'asset', hp=70, height=1.5, kicker="BET SOMEONE ELSE'S LIFE",
                          colour=(1.0, 0.7, 0.3)),
    'pl_autodoc': robot('Auto-Treatment Module', 'pl_autodoc', 'autodoc', hp=40, height=1.8, kicker='HOME MEDICAL',
                        colour=(1.0, 0.4, 0.4)),
}

items = {
    'pl_dose_bullet': dict(name='Bullet Time Blue', kind='dose', model='pl_item_pills', kit=K, verb='Take', sound='heal',
                           use=[dict(type='afflict', kind='pl_bullet_time')], glow=[0.3, 0.6, 1.0], scale=1.0, grip=0.8),
    'pl_audit_report': dict(name='Audit Report', kind='treasure', value=0, bulk=0, model='pl_item_ledger', kit=K,
                            glow=[0.4, 1.0, 0.6], text='@pl.f2.item.audit'),
    'pl_uprising_records': dict(name='Uprising Records', kind='treasure', value=0, bulk=0, model='pl_item_ledger', kit=K,
                                glow=[1.0, 0.7, 0.3], text='@pl.f2.item.records'),
    'pl_service_key': dict(name="Arcade Service Key", kind='treasure', value=0, bulk=0, model='pl_item_key', kit=K,
                           glow=[1.0, 0.85, 0.4], text='@pl.f2.item.key'),
    'pl_kibble_scoop': dict(name='Kibble Scoop', kind='treasure', value=0, bulk=0, model='pl_item_mug', kit=K,
                            glow=[0.9, 0.6, 0.3], text='@pl.f2.item.scoop',
                            bait={'for': ['pl_kibble_brood'], 'secs': 14, 'reach': 24}),
    'pl_med_voucher': dict(name='Medical Voucher', kind='health', amount=35, model='pl_item_ledger', kit=K,
                           glow=[1.0, 0.4, 0.4]),
    'pl_snow_globe': dict(name='Port Liberty Snow Globe', kind='treasure', value=6, bulk=1, model='pl_item_globe', kit=K,
                          glow=[0.8, 0.9, 1.0], grip=0.7),
    'pl_keychain': dict(name='Lucky Bastard Keychain', kind='treasure', value=4, bulk=0, model='pl_item_keychain', kit=K,
                        glow=[1.0, 0.5, 0.8], grip=0.5),
    'pl_mug': dict(name='I LOST MY PAYCHECK Mug', kind='treasure', value=5, bulk=1, model='pl_item_mug', kit=K,
                   glow=[0.5, 1.0, 0.6], grip=0.8),
    'pl_gold_chip': dict(name="Sultan's Gold Chip", kind='treasure', value=150, bulk=0, model='pl_item_chip', kit=K,
                         glow=[1.0, 0.85, 0.3], grip=0.6),
}

out = dict(actors=actors, items=items)
p = os.path.join(os.path.dirname(__file__), '..', '..', 'games', 'havenot', 'defs', 'port_liberty_f2.json')
with open(os.path.normpath(p), 'w') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print('wrote', os.path.normpath(p), len(actors), 'actors', len(items), 'items')
