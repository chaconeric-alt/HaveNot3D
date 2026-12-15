#!/usr/bin/env python3
"""Writes games/havenot/defs/port_liberty_f1.json: Floor One's cast, creatures, doses, quest items and treasure."""
import json, os

K = 'port_liberty'
def model(n): return 'kits/port_liberty/models/%s.glb' % n

def robot(name, mdl, word, hp=60, height=1.9, colour=(1.0, 0.6, 0.8), kicker='PORT LIBERTY', **kw):
    d = dict(name=name, robot=True, model=model(mdl), kit=K, hp=hp, speed=0, radius=0.4, height=height,
             eye=height - 0.25, sight=8, behavior='turret', blood=[1.0, 0.75, 0.85], faction='neutral',
             sounds=dict(alert='confirm', die='break'), bark_color=list(colour),
             talk=dict(kicker=kicker, greet='@pl.f1.%s.greet' % word, idle='@pl.f1.%s.idle' % word,
                       hurt='@pl.f1.%s.hurt' % word, open='@pl.f1.%s.open' % word, options=[]))
    d.update(kw)
    return d

def creature_talk(word):
    return dict(greet='@pl.off.%s.greet' % word, idle='@pl.off.%s.idle' % word, hurt='@pl.off.%s.hurt' % word,
                open='@pl.off.%s.open' % word, options=[dict(label='@pl.off.%s.ask' % word, result='@pl.off.%s.ask_r' % word)])

actors = {
    'pl_lovelace': robot('Lieutenant Lovelace', 'pl_lovelace', 'lovelace', kicker='MORALE OFFICER', colour=(1.0, 0.45, 0.6)),
    'pl_duchess': robot('Duchess', 'pl_duchess', 'duchess', kicker='HOUSE OF AFFECTIONS', colour=(0.85, 0.85, 0.95)),
    'pl_honey': robot('Honey', 'pl_honey', 'honey', kicker='HOUSE OF AFFECTIONS', colour=(1.0, 0.8, 0.35)),
    'pl_velvet9': robot('Velvet-9', 'pl_velvet9', 'velvet9', kicker='THE SALON', colour=(0.75, 0.4, 0.9)),
    'pl_absolutely': robot('Miss Absolutely', 'pl_absolutely', 'absolutely', kicker='HOUSE OF AFFECTIONS', colour=(1.0, 0.5, 0.5)),
    'pl_old_fashioned': robot('Old Fashioned', 'pl_bartender', 'oldfashioned', hp=80, kicker='THE BAR', colour=(1.0, 0.75, 0.35)),
    'pl_fizzy': robot('Fizzy', 'pl_drink_server', 'fizzy', hp=30, height=1.6, kicker='THE BAR', colour=(0.4, 0.85, 1.0),
                      bob=dict(height=0.08, rate=1.6)),
    'pl_dry_martini': robot('Dry Martini', 'pl_martini', 'martini', kicker='TEMPERANCE', colour=(0.8, 0.95, 1.0)),
    'pl_doctor_happy': robot('Doctor Happy', 'pl_pharmabot', 'happy', hp=70, height=2.0, kicker='PHARMACY', colour=(0.4, 0.75, 1.0)),
    # Eric's Tripo model (tools/blender/adopt_fizz_mite.py, 14 Dec): a mite with a pale sac that fizzes (the jelly
    # shader's bubbles, on the sac alone) and glows with the chemical in it.
    'pl_fizz_mite': dict(
        name='Fizz Mite', talk=creature_talk('mite'), model='actors/fizz_mite_tripo.glb', own_materials=True, scale=0.6,
        jelly=dict(amp=0.003, speed=3.0, freq=14.0, glow=[0.35, 0.85, 1.0], glow_energy=0.18, pulse=0.6, wet=0.5,
                   bubbles=14, bubble_size=0.3, bubble_rate=0.9, bubble_light=0.5),
        hp=8, speed=6.5, accel=60,
        radius=0.3, height=0.45, eye=0.3, sight=14, hearing=12, behavior='chaser', blood=[0.35, 0.8, 1.0],
        walk_rate=1.4, bob=dict(height=0.06, rate=7.0),
        gait=dict(burst=[0.25, 0.6], pause=[0.08, 0.25], fast=1.35, weave=0.4, weave_rate=9),
        attacks=[dict(type='melee', damage=3, range=1.3, windup=0.18, recover=0.2, cooldown=0.7, knock=0.5, sound='squish',
                      afflict=dict(poison=1.5))],
        fears={'fountains': 'shut', 'sterilizer': 'on', 'dps': 12},
        sounds=dict(alert='squish', die='squish'), drops=[dict(item='pl_mite_sample', chance=0.25)]),
    # Eric's Tripo model (tools/blender/adopt_velvet_creeper.py, 14 Dec): it drags itself on its arms, bites close and
    # whips further off; at rest a puddle on the floor, or a bag of goo hanging from the ceiling that drops and forms up.
    'pl_velvet_creeper': dict(
        name='Velvet Creeper', talk=creature_talk('creeper'), model='actors/velvet_creeper_tripo.glb', own_materials=True,
        scale=2.0, hp=34, speed=4.0, accel=24, radius=0.55, height=1.2, eye=1.0, sight=4, hearing=5, behavior='chaser',
        blood=[1.0, 0.35, 0.65], walk_rate=1.1,
        attacks=[dict(type='melee', clip='bite', damage=8, range=1.5, windup=0.32, recover=0.45, cooldown=1.2, knock=1.0, sound='squish'),
                 dict(type='melee', damage=6, range=2.4, windup=0.4, recover=0.5, cooldown=1.0, knock=1.5, sound='swing')],
        dormant_clip='puddle', startle_time=1.1, wake_sight=4,
        climb=dict(ceiling=True, walls=False, perch=0.35, chance=0, wake='drop', hang='hang', fall='fall', land='land',
                   land_time=1.2, drop_damage=6, off=0.05),
        jelly=dict(amp=0.005, speed=2.0, freq=12.0, glow=[1.0, 0.35, 0.65], glow_energy=0.3, pulse=0.5, wet=0.7, bubbles=10,
                   bubble_size=0.3, bubble_rate=0.45),
        fears_light=dict(reach=8, **{'for': 1.5}), fears={'garden': 'lit', 'dps': 10},
        sounds=dict(alert='rt_rustle', die='squish'), drops=[dict(item='pl_fabric', chance=0.3)]),
    'pl_lost_guest': dict(
        name='The Lost Guest', talk=creature_talk('guest'), model='actors/pl_lost_guest.glb', kit=K, hp=120, speed=1.4, accel=6,
        radius=0.8, height=1.7, eye=1.4, sight=8, behavior='chaser', mass=20, blood=[0.7, 0.75, 0.5],
        takes=dict(fire=2.0), seals_doors=True,
        attacks=[dict(type='melee', damage=11, range=2.2, windup=0.6, recover=0.6, cooldown=1.6, knock=3.0, sound='swing',
                      afflict=dict(poison=3))],
        fears={'air': 'on', 'dps': 30}, sounds=dict(alert='growl', die='squish')),
}

def dose(name, use, mdl='pl_item_pills', glow=(0.4, 0.75, 1.0)):
    return dict(name=name, kind='dose', model=mdl, kit=K, verb='Take', use=use, glow=list(glow), scale=1.0,
                sound='heal')

def af(kind, **kw):
    return dict(type='afflict', kind=kind, **kw)

items = {
    'pl_dose_mend': dose('Marrow-Mend', [af('pl_marrow_mend')], 'pl_item_pills_pink', (1.0, 0.45, 0.75)),
    'pl_dose_courage': dose('Courage Deluxe', [af('pl_courage')], 'pl_item_pills_gold', (1.0, 0.8, 0.3)),
    'pl_dose_night': dose('Night Picnic', [af('pl_night_picnic')]),
    'pl_dose_lightness': dose('Unbearable Lightness', [af('pl_lightness')], 'pl_item_pills_pink', (1.0, 0.45, 0.75)),
    'pl_dose_professor': dose('Professor Brain', [af('pl_professor')]),
    'pl_dose_second_wind': dose('Second Wind', [af('pl_second_wind')], 'pl_item_pills_gold', (1.0, 0.8, 0.3)),
    'pl_dose_steel': dose('Skin of Steel', [af('pl_skin_of_steel')]),
    'pl_dose_friendly': dose('Friendly Face', [af('pl_friendly_face')], 'pl_item_pills_pink', (1.0, 0.45, 0.75)),
    'pl_dose_tomorrow': dose("Tomorrow's Health", [dict(type='heal', amount=40), af('pl_tomorrow')], 'pl_item_pills_gold', (1.0, 0.8, 0.3)),
    'pl_dose_clean': dose('Clean Slate', [dict(type='clear')]),
    'pl_dose_mystery': dose('Mystery Flavor', [af('', one_of=['pl_marrow_mend', 'pl_courage', 'pl_night_picnic', 'pl_lightness',
                                                         'pl_second_wind', 'pl_skin_of_steel'])], 'pl_item_pills_gold', (1.0, 0.8, 0.3)),
    'pl_mite_sample': dict(name='Fizz Mite Sample', kind='treasure', value=0, bulk=0, model='pl_item_vial', kit=K, glow=[0.35, 0.85, 1.0],
                           text='@pl.f1.item.sample'),
    'pl_etiquette_module': dict(name="Duchess's Etiquette Module", kind='treasure', value=0, bulk=0, model='pl_item_module', kit=K,
                                glow=[0.85, 0.85, 1.0], text='@pl.f1.item.module'),
    'pl_recordings': dict(name="Miss Peaches' Customer Recordings", kind='treasure', value=0, bulk=0, model='pl_item_tape', kit=K,
                          glow=[1.0, 0.6, 0.8], text='@pl.f1.item.recordings'),
    'pl_vent_key': dict(name='Air Plant Key', kind='treasure', value=0, bulk=0, model='rt_chit', kit='robotorium', glow=[0.6, 1.0, 0.8],
                        text='@pl.f1.item.vent_key'),
    'pl_diag_cartridge': dict(name='Diagnostic Cartridge', kind='treasure', value=0, bulk=0, model='pl_item_module', kit=K, glow=[1.0, 0.5, 0.5],
                              text='@pl.f1.item.cartridge'),
    'pl_vip_credentials': dict(name='VIP Credentials', kind='quest', model='item_badge', kit='anomalous', scale=2.2,
                               glow=[1.0, 0.85, 0.3], text='@pl.f1.item.vip'),
    'pl_beverage_mixer': dict(name='Portable Beverage Mixer', kind='treasure', value=40, bulk=1, model='rt_capsule',
                              kit='robotorium', glow=[0.4, 0.8, 1.0]),
    'pl_fabric': dict(name='Self-Cleaning Fabric', kind='treasure', value=15, bulk=1, model='rt_locket', kit='robotorium',
                      glow=[1.0, 0.5, 0.8]),
    'pl_fragrance': dict(name='Fragrance Projector', kind='treasure', value=35, bulk=1, model='rt_capsule', kit='robotorium',
                         glow=[1.0, 0.7, 0.9]),
    'pl_purified_water': dict(name='Purified Water', kind='health', amount=30, model='pl_item_vial', kit=K,
                              glow=[0.8, 0.95, 1.0]),
}

out = dict(actors=actors, items=items)
p = os.path.join(os.path.dirname(__file__), '..', '..', 'games', 'havenot', 'defs', 'port_liberty_f1.json')
with open(os.path.normpath(p), 'w') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print('wrote', os.path.normpath(p), len(actors), 'actors', len(items), 'items')
