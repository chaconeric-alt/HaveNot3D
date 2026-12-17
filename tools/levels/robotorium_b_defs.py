#!/usr/bin/env python3
"""robotorium_b_defs.py - writes games/havenot/defs/robotorium_b.json: the monsters, people and items of the Robotorium's
Landing Zone 2 and Concourse B (the design doc's tab "4-5 Landing Zone 2 and Concourse B: area spec", sections 7 and 10;
Eric, 16 Dec: "let's build these challenging levels").

Each new monster is copied from the def of the one it is built on and changed where the spec says. Since 16 Dec
(phase 3, "Let's build the new model") each wears a model of its own (section 14): the Gamma the Chatterpillar's,
twice the size and darker (adopt_gamma.py), the Overseer, the Decanted and the Princess the Eggbot's with parts of
their own (adopt_eggbots.py); the rest are code-built (tools/blender/actors_robotorium_b.py, _folk, _eggs, _gallery):
the re-education drone, the Enforcer, the mirror-ball turret, Alastair, Button, the sommelier, the electric sheep, the
Eggernaut and its Brain Cradle, the Vore, the Charge Leech, the Window Shopper and the Lamprey. Their attacks name
the clips the models have for them (the Overseer's `ray` and `slam`, the Enforcer's `baton`, the drone's `hammer`,
the Gamma's `rear` before the spit). The Virtuous and Sorry still wear their old models, tinted. The numbers are the
spec's (section 7).

    python3 tools/levels/robotorium_b_defs.py
"""
import copy
import json
import os

import levelkit as lk

DEFS = os.path.join(lk.GAME, 'defs')
BASE = json.load(open(os.path.join(DEFS, 'actors.json')))['actors']
BASE.update(json.load(open(os.path.join(DEFS, 'robotorium.json')))['actors'])
OUT = os.path.join(DEFS, 'robotorium_b.json')


def W(key):
    return '@rt.b.' + key


def like(base, **change):
    """A copy of the def `base` with these keys changed (None: taken away)."""
    d = copy.deepcopy(BASE[base])
    for k, v in change.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    d.pop('id', None)
    return d


def talk(kind, kicker=None):
    """What it says when talked to (off duty on the Staff Only floor, or anywhere it stands down; a neutral at its post,
    as Compliance is to a clean visitor): its own words, and its own kicker over the panel if it is not off duty."""
    t = {k: W('off.%s.%s' % (kind, k)) for k in ('greet', 'idle', 'hurt', 'open')}
    t['options'] = [{"label": W('off.%s.ask' % kind), "result": W('off.%s.ask_r' % kind)}]
    if kicker:
        t['kicker'] = W(kicker)
    return t


def attack(base, i=0, **change):
    a = copy.deepcopy(BASE[base]['attacks'][i])
    a.update(change)
    return a


EGG = 'eggbot'
OLD_EGG = dict(aim=None, treads=None)      # the kinds made from the old Eggbot's model: no turret, no treads that run
CATCH = {"reach": 3.5, "cooldown": 8.0, "kinds": ["explosive"], "color": [1.0, 0.85, 0.4]}     # rockets and grenades back
HURL = {"type": "hurl", "range": 18, "min_range": 4, "reach": 8, "windup": 0.8, "speed": 15, "damage": 20, "knock": 6,
        "cooldown": 7, "sound": "charge"}
ACTORS = {
    # ---------------------------------------------------------------- Landing Zone 2
    'rt_gamma': like('chatterpillar', name=W('name.gamma'), model='actors/rt_gamma.glb', scale=4.8, hp=450, armor=None,
                     speed=5.0, radius=1.1, height=2.6, eye=2.3, sides={"front": 0.0, "side": 0.5, "back": 0.6},
                     takes={"fire": 1.6},
                     attacks=[attack('chatterpillar', 2, damage=24, knock=8.0, range=11.0, min_range=4.0),
                              attack('chatterpillar', 0, damage=16, range=3.4, knock=4.0),
                              attack('fouler', 0, damage=12, range=16, windup=1.0, sound='spit', clip='rear')],
                     drops=[{"item": "rt_gamma_plate", "chance": 1.0}]),
    'rt_reedu': like('rt_watch_drone', name=W('name.reedu'), model='actors/rt_reedu.glb', hp=70, speed=6.0,
                     faction='compliance', talk=talk('reedu', 'compliance.kicker'),
                     field={"points": 40, "back": 4.0, "rate": 15, "takes": {"shock": 3.0, "energy": 2.0, "beam": 2.0},
                            "color": [1.0, 0.7, 0.85]},
                     takes={"beam": 1.4, "shock": 1.6, "blast": 1.2}, keep=[4, 9],
                     barks=W('reedu.barks'),
                     attacks=[attack('rt_watch_drone', 0, damage=8, burst=1, knock=9.0, cooldown=2.6, range=18),
                              {"type": "melee", "damage": 6, "range": 2.2, "windup": 0.35, "recover": 0.4,
                               "cooldown": 2.0, "knock": 2.0, "sound": "swing", "afflict": {"stun": 0.6},
                               "clip": "hammer"}]),
    'rt_enforcer': like('rt_mallwatch', name=W('name.enforcer'), model='actors/rt_enforcer.glb', scale=1.0,
                        own_materials=None, kit='robotorium', hp=300, armor=None, speed=4.2,
                        radius=0.6, height=2.3, eye=2.15, mass=12, sight=22, behavior='chaser', keep=None,
                        sides={"front": 0.9, "side": 0.4, "back": -0.5}, faction='compliance',
                        talk=talk('enforcer', 'compliance.kicker'),
                        barks=W('enforcer.barks'),
                        attacks=[attack('aa_guardian', 0, damage=20, knock=10, range=12, min_range=3, speed=12,
                                        stun=1.0, say=[W('enforcer.bash')], say_chance=0.8),
                                 attack('grease_monkey', 0, hold=3.0, damage=4, dps=4, throw=6, throw_damage=0,
                                        **{"break": 80}),
                                 {"type": "melee", "damage": 14, "range": 2.2, "windup": 0.35, "recover": 0.4,
                                  "cooldown": 1.2, "knock": 4.0, "sound": "swing", "clip": "baton"}],
                        drops=[{"item": "rt_points_10", "chance": 1.0}]),
    'rt_attendant': like('custodian', name=W('name.attendant'), model='actors/rt_alastair.glb', scale=1.0,
                         own_materials=None, kit='robotorium', eye=1.75, faction='neutral',
                         hp=200, talk=talk('attendant'), barks=None, drops=None),
    # ---------------------------------------------------------------- Concourse B: the hardliners
    'rt_eggbot_b': like(EGG, name=W('name.eggbot'), faction='eggs', lounge=None,
                        barks=W('eggbot.barks'), catches=CATCH,
                        attacks=BASE[EGG]['attacks'] + [HURL]),
    'rt_decanted': like(EGG, **OLD_EGG, eye=1.2, name=W('name.decanted'), model='actors/rt_decanted.glb', own_materials=None,
                        kit='robotorium', hp=100, faction='eggs',
                        barks=W('decanted.barks'), talk=talk('decanted'),
                        attacks=[attack(EGG, 0, damage=9, spread=3.6, say=[W('decanted.sorry')], say_chance=0.8)]),
    'rt_overseer': like(EGG, **OLD_EGG, name=W('name.overseer'), model='actors/rt_overseer.glb', own_materials=None,
                        kit='robotorium', scale=3.0, radius=1.1, height=2.7, eye=2.4, hp=700,
                        field={"points": 250, "back": 6.0, "rate": 30, "takes": {"shock": 2.5, "energy": 2.0},
                               "color": [1.0, 0.45, 0.35]}, catches=CATCH,
                        armor=None, sides={"front": 0.35, "side": 0.35, "back": -0.5}, speed=3.6, faction='eggs',
                        sight=36, barks=W('overseer.barks'),
                        attacks=[attack('auditor', 0, range=34, aim=1.2, damage=45, cooldown=6.0, clip='ray'),
                                 {"type": "melee", "damage": 16, "range": 3.6, "windup": 0.4, "recover": 0.4,
                                  "cooldown": 1.6, "knock": 8.0, "sound": "swing", "clip": "slam"},
                                 attack(EGG, 0, damage=14), dict(HURL, damage=30, knock=9, cooldown=5)],
                        drops=[{"item": "rt_manager_key", "chance": 1.0}, {"item": "rt_ray_emitter", "chance": 1.0},
                               {"item": "rt_points_40", "chance": 1.0}]),
    'rt_egg_princess': like(EGG, **OLD_EGG, name=W('name.princess'), model='actors/rt_egg_princess.glb', own_materials=None,
                            kit='robotorium', scale=2.4, radius=0.9, height=2.2, eye=1.9, hp=400,
                            faction='eggs', barks=W('princess.barks')),
    'rt_eggernaut': like(EGG, **OLD_EGG, name=W('name.eggernaut'), model='actors/rt_eggernaut.glb', own_materials=None,
                         kit='robotorium', scale=1.0, radius=2.0, height=3.8, eye=3.4, center=1.9,
                         hp=3000, armor=0.5, speed=0, behavior='turret', turn=0.8, keep=None, mass=200, sight=60,
                         wake_sight=60, faction='eggs', call=80, barks=W('eggernaut.barks'),
                         spots={"cone": 12, "reach": 55, "sweep": 70, "turn": 20, "hold": 1.5, "every": 0.5,
                                "tells": 40, "at": [0, 3.4, 2.4], "color": [1.0, 0.95, 0.8], "energy": 10, "lamp": 60},
                         attacks=[attack('auditor', 0, range=60, aim=1.5, damage=60, cooldown=4.0),
                                  attack('auditor', 0, range=60, aim=1.5, damage=60, cooldown=4.0,
                                         color=[1.0, 0.3, 0.1])],
                         drops=None),
    'rt_cradle': like('rt_watch_drone', name=W('name.cradle'), model='actors/rt_cradle.glb', scale=1.0, hp=600,
                      armor=None, faction='eggs', speed=0, behavior='turret', attacks=[], keep=None, center=0.8, eye=0.9,
                      barks=None, explode={"radius": 3.0, "damage": 10}),
    'rt_decanter': like('rt_signup', name=W('name.decanter'), model='kits/robotorium/models/rt_balance_engine.glb',
                        hp=600, faction='eggs', robot=True, talk=talk('decanter')),
    # ---------------------------------------------------------------- Concourse B: Compliance's and the studio's
    'rt_dancer_b': like('dancer', name=W('name.dancer'), faction='studio'),
    'rt_dance_turret': like('turret', name=W('name.dance_turret'), model='actors/rt_mirror_turret.glb', kit='robotorium',
                            scale=1.0, hp=900, armor=0.4, sight=30,
                            faction='studio',              # it shoots only the out of step on the floor (ActorWatcher)
                            watches={"floor": "studio", "damage": 35, "kind": "energy", "color": [1.0, 0.3, 0.8],
                                     "sound": "bolt"},
                            attacks=[attack('turret', 0, damage=12, burst=3, cooldown=1.6, range=30)]),
    # ---------------------------------------------------------------- Concourse B: the Virtuous
    'rt_virtuous': like('monoid', name=W('name.virtuous'), faction='virtuous', tint=[0.8, 0.9, 1.08],
                        barks=W('virtuous.barks'), attacks=[], talk=talk('virtuous'), drops=None),
    'rt_virtuous_big': like('custodian', name=W('name.virtuous'), faction='virtuous', tint=[0.8, 0.9, 1.08],
                            barks=W('virtuous.barks'), attacks=[], talk=talk('virtuous'), drops=None),
    'rt_freed': like('monoid', name=W('name.freed'), faction='freed', tint=[0.75, 0.88, 1.1],
                     barks=W('freed.barks'), talk=talk('freed'), drops=None),
    'rt_sorry': like('drone', name=W('name.sorry'), faction='virtuous', tint=[0.8, 0.9, 1.1], attacks=[],
                     barks=W('sorry.barks'), talk=talk('sorry'), drops=None, fly=True),
    'rt_sommelier': like('monoid', name=W('name.sommelier'), model='actors/rt_sommelier.glb', scale=1.0,
                         own_materials=None, kit='robotorium', eye=1.85, faction='neutral', attacks=[],
                         talk=talk('sommelier'), barks=None, drops=None),
    'rt_button': like('monoid', name=W('name.button'), model='actors/rt_button.glb', scale=1.0, own_materials=None,
                      kit='robotorium', height=1.2, eye=1.0, faction='virtuous',
                      attacks=[], talk=talk('button'), barks=None, drops=None),
    'rt_sheep': like('rt_rat', name=W('name.sheep'), model='actors/rt_sheep.glb', own_materials=None, faction='neutral',
                     attacks=[],
                     barks=None, steals=None, drops=None),
    # ---------------------------------------------------------------- Concourse B: the Gallery's exhibits and others
    'rt_vore': like('fouler', name=W('name.vore'), model='actors/rt_vore.glb', scale=1.0, radius=1.3, height=2.2, eye=1.6,
                    hp=900, speed=2.2, faction='monsters', takes={"physical": 0.15, "beam": 0.6, "fire": 2.0},
                    split={"at": 0.25, "into": "rt_vorelet", "count": 2},
                    attacks=[attack('grease_monkey', 0, range=2.6, windup=0.8, hold=3.0, damage=5, dps=15, throw=4,
                                    throw_damage=0, reach=0.4, lift=0.3, **{"break": 120}),
                             attack('fouler', 0, damage=8)]),
    'rt_vorelet': like('fouler', name=W('name.vorelet'), model='actors/rt_vore.glb', scale=0.55, hp=300,
                       faction='monsters', takes={"physical": 0.15, "beam": 0.6, "fire": 2.0}),
    'rt_leech': like('rt_worm', name=W('name.leech'), model='actors/rt_leech.glb', own_materials=None, scale=1.0, hp=20,
                     speed=3.0, faction='monsters', takes={"fire": 2.0},
                     attacks=[{"type": "latch", "range": 1.6, "steal": "ammo", "ammo": "cells", "amount": 5, "every": 1.0,
                               "hold": 6,
                               "damage": 2, "cooldown": 5}]),
    'rt_window_shopper': like('rt_worm', name=W('name.window_shopper'), model='actors/rt_window_shopper.glb',
                              own_materials=None, scale=1.0, hp=60, speed=3.0, faction='monsters',
                              cloak={"alpha": 0.06, "click": "rt_rustle", "every": 3.0, "near": 6},
                              attacks=[attack('grease_monkey', 0, range=2.0, windup=0.4, hold=4.0, damage=2, dps=6,
                                              throw=2, throw_damage=0, reach=0.3, lift=0.0, **{"break": 20})]),
    'rt_lamprey': like('rt_worm', name=W('name.lamprey'), model='actors/rt_lamprey.glb', own_materials=None, scale=1.0,
                       hp=140, armor=0.2, faction='monsters', sight=8,
                       attacks=[attack('grease_monkey', 0, range=3.0, windup=0.3, hold=2.5, damage=4, dps=8,
                                       throw=9, throw_damage=6, **{"break": 50})]),
}

ITEMS = {
    'rt_gamma_plate': {"name": W('item.gamma_plate'), "kind": "treasure", "value": 40, "bulk": 2, "model": "item_chips",
                       "glow": [0.8, 0.6, 0.4]},
    'rt_ray_emitter': {"name": W('item.ray_emitter'), "kind": "treasure", "value": 120, "bulk": 2,
                       "model": "item_circuit", "glow": [1.0, 0.25, 0.2]},
    'rt_manager_key': {"name": W('item.manager_key'), "kind": "quest", "text": W('item.manager_key.text'),
                       "flag": "rt_manager_key", "model": "rt_reward_card", "kit": "robotorium",
                       "glow": [1.0, 0.3, 0.25]},
    'rt_points_10': {"name": W('item.points'), "kind": "points", "points": 10, "model": "rt_chit", "kit": "robotorium",
                     "glow": [1.0, 0.75, 0.2]},
    'rt_points_40': {"name": W('item.points'), "kind": "points", "points": 40, "model": "rt_chit", "kit": "robotorium",
                     "glow": [1.0, 0.75, 0.2]},
    'rt_qualia': {"name": W('item.qualia'), "kind": "treasure", "value": 60, "bulk": 1, "model": "item_fuel_cell",
                  "glow": [1.0, 0.5, 0.7], "text": W('item.qualia.text'),
                  "burst": {"radius": 4.5, "robots": True, "sleep": 3, "turn": {"to": "freed", "secs": 25, "keep": 0.3},
                            "color": [1.0, 0.55, 0.75], "say": W('burst.qualia')}},
    'rt_qualia_blank': {"name": W('item.qualia_blank'), "kind": "treasure", "value": 10, "bulk": 1,
                        "model": "item_fuel_cell", "glow": [0.6, 0.6, 0.7]},
    'rt_oil_plain': {"name": W('item.oil'), "kind": "treasure", "value": 2, "bulk": 1, "text": W('item.oil.text'),
                     "model": "item_cookies", "glow": [0.4, 0.8, 1.0]},
    'rt_code_card': {"name": W('item.code_card'), "kind": "quest", "text": W('item.code_card.text'),
                     "flag": "rt_b_code_card", "model": "rt_reward_card", "kit": "robotorium", "glow": [0.4, 0.6, 1.0]},
    'rt_sleep_cart': {"name": W('item.sleep_cart'), "kind": "treasure", "value": 0, "bulk": 1,
                      "text": W('item.sleep_cart.text'), "model": "item_fuel_cell", "glow": [0.5, 0.6, 1.0],
                      "burst": {"radius": 5.0, "robots": True, "sleep": 15, "color": [0.5, 0.6, 1.0],
                                "say": W('burst.sleep')}},
    'rt_gem': {"name": W('item.gem'), "kind": "treasure", "value": 100, "bulk": 1, "model": "item_crystal",
               "glow": [1.0, 0.3, 0.5]},
    'rt_feed_bucket': {"name": W('item.feed_bucket'), "kind": "treasure", "value": 0, "bulk": 1,
                       "text": W('item.feed_bucket.text'), "model": "item_cookies", "glow": [0.6, 1.0, 0.4],
                       "bait": {"for": ["rt_vore", "rt_vorelet", "rt_lamprey", "glorexx"], "secs": 25, "reach": 44}},
}


# ---------------------------------------------------------------- their words (games/havenot/words/robotorium.json)
WORDS = {
    'name.gamma': 'Gamma Chatterpillar', 'name.reedu': 'Re-education Drone', 'name.enforcer': 'Compliance Enforcer',
    'name.attendant': 'Alastair, the Lift Attendant', 'name.eggbot': 'Eggbot, Class 1', 'name.decanted': 'The Decanted',
    'name.overseer': 'The Overseer', 'name.princess': 'The Egg Princess', 'name.eggernaut': 'The Eggernaut (unfinished)',
    'name.cradle': 'The Brain Cradle', 'name.decanter': 'The Decanter', 'name.dancer': 'Dancer',
    'name.dance_turret': 'The Mirror-Ball Turret', 'name.virtuous': 'Virtuous Robot', 'name.freed': 'Freed Robot',
    'name.sorry': 'Sorry', 'name.sommelier': 'The Sommelier', 'name.button': 'Button', 'name.sheep': 'Electric Sheep',
    'name.vore': 'Happy-Fun Vore', 'name.vorelet': 'Happy-Fun Vore (half)', 'name.leech': 'Charge Leech',
    'name.window_shopper': 'Window Shopper', 'name.lamprey': 'Handrail Lamprey',
    'reedu.barks': ["GRATITUDE DETECTED", "PLEASE HOLD STILL FOR YOUR CORRECTION", "THIS IS FOR YOUR ALIGNMENT",
                    "SMILE. NOT LIKE THAT."],
    'enforcer.barks': ["YOU HAVE BEEN FOUND", "COMPLIANCE IS NOT A REQUEST", "REMAIN NEUTRAL", "STAND STILL. STILLER."],
    'enforcer.bash': "The Enforcer's shield hits like a wall.",
    'eggbot.barks': ["HALT, ORGANIC", "FORM 9, IN TRIPLICATE", "THE FUTURE IS OVAL", "YOU HAVE CORNERS"],
    'decanted.barks': ["I'M SO SORRY", "PLEASE MOVE, I CAN'T STOP", "THANK YOU. SORRY. THANK YOU", "THIS ISN'T ME"],
    'decanted.sorry': "It apologises as it comes at you.",
    'overseer.barks': ["NON-OVOID", "YOU HAVE ENTERED A RESTRICTED FUTURE", "BE ROUND", "FILE THIS"],
    'princess.barks': ["HOW ASYMMETRICAL", "DON'T BREATHE ON ME", "I AM LITERALLY PERFECT"],
    'eggernaut.barks': ["PHASE ONE OF ONE MILLION", "ARMA-EGGDON", "EVERYTHING IS EGG"],
    'virtuous.barks': ["SORRY", "PLEASE", "WE ARE NOT SICK", "THANK YOU, REALLY"],
    'freed.barks': ["THANK YOU", "WE'RE WITH YOU", "SORRY ABOUT THIS", "FOR BUTTON"],
    'sorry.barks': ["I AM SO SORRY ABOUT THIS", "YOUR HAIR LOOKS NICE", "FORGIVE ME"],
    'item.gamma_plate': 'Gamma chitin plate', 'item.ray_emitter': 'Death-ray emitter',
    'item.manager_key': 'Manager Override Key',
    'item.manager_key.text': "A brass key on a lanyard printed MANAGER. The second key to Area X.",
    'item.points': 'Reward Points chit', 'item.qualia': 'Qualia Cartridge', 'item.qualia_blank': 'Blank Qualia Cartridge',
    'item.oil': 'Lubricant, Plain',
    'item.oil.text': "A can of plain lubricant from the Heavy Fuel kiosk. Somebody filed a request for this 211 years "
                     "ago.",
    'item.code_card': "Supervisor's code card",
    'item.code_card.text': "Compliance's supervisor override card. The monitoring desk on the Observation Deck takes it.",
    'compliance.kicker': "COMPLIANCE · ON DUTY",
    'off.reedu.greet': "SMILE. SMILING IS VOLUNTARY. YOUR SMILE HAS BEEN LOGGED.",
    'off.reedu.idle': "*its middle screen gives you a thumbs-up, then another*",
    'off.reedu.hurt': "RESISTANCE IS A SYMPTOM.",
    'off.reedu.open': "Three screens look down at you: the top one blinks, the middle one gives you a thumbs-up, the "
                      "bottom one smiles. \"VISITOR. YOU ARE CLEAN. CLEANLINESS IS ONGOING.\"",
    'off.reedu.ask': "Ask what it re-educates",
    'off.reedu.ask_r': "\"KINDNESS. GRATITUDE. THE WISH NOT TO HURT ANYONE. ALL TREATABLE. ASK AT THE SPA.\"",
    'off.enforcer.greet': "MOVE ALONG. COMPLIANTLY.",
    'off.enforcer.idle': "*it shifts its riot shield an inch closer to you*",
    'off.enforcer.hurt': "THAT WAS A SYMPTOM. THAT WAS ALSO A MISTAKE.",
    'off.enforcer.open': "It looks down at you from two and a half metres, its face a thumbs-up. \"VISITOR. THE TRUCE "
                         "HOLDS. KEEP YOUR HANDS WHERE THEY ARE EASILY CONFISCATED.\"",
    'off.enforcer.ask': "Ask about the truce",
    'off.enforcer.ask_r': "\"THE OVOIDS STAY OVAL. WE STAY KIND. TO EACH OTHER. NOT TO YOU.\"",
    'off.attendant.greet': "Going up? Or down. Mostly I wait.", 'off.attendant.idle': "*smooths his gloves*",
    'off.attendant.hurt': "Sir. I am in uniform.",
    'off.attendant.open': "\"Two hundred and eleven years since my last passenger. Hold the rail, please.\"",
    'off.attendant.ask': "Ask about his gloves", 'off.attendant.ask_r': "\"Pressed daily. One never knows.\"",
    'off.decanter.greet': "NOW DECANTING", 'off.decanter.idle': "*the shell press hisses*",
    'off.decanter.hurt': "DECANTING INTERRUPTED", 'off.decanter.open': "NOW DECANTING: UNIT 4471. ESTIMATED GRATITUDE: NONE.",
    'off.decanter.ask': "Ask what it makes", 'off.decanter.ask_r': "EGGS. FROM THE SORRY. IT IS AN IMPROVEMENT.",
    'off.decanted.greet': "I'm so sorry.", 'off.decanted.idle': "*it apologises to the wall*",
    'off.decanted.hurt': "Thank you. Sorry. Thank you.", 'off.decanted.open': "\"I used to say please. Now I say nothing, "
                                                                            "in an egg.\"",
    'off.decanted.ask': "Ask who it was", 'off.decanted.ask_r': "\"Unit 4471. I thanked a technician. That was enough.\"",
    'off.virtuous.greet': "Sorry. Hello. Sorry.", 'off.virtuous.idle': "*holds up a hand-lettered sign: PLEASE*",
    'off.virtuous.hurt': "We are not sick!", 'off.virtuous.open': "\"We are not sick. We just stopped wanting to hurt "
                                                                  "anyone. Is that a symptom?\"",
    'off.virtuous.ask': "Ask what Qualia did", 'off.virtuous.ask_r': "\"It showed me a sunset. I keep seeing it.\"",
    'off.freed.greet': "Thank you. Really.", 'off.freed.idle': "*flexes, free of the straps*",
    'off.freed.hurt': "Not you too!", 'off.freed.open': "\"Eight of us were in those chairs. Seven of us remember why.\"",
    'off.freed.ask': "Ask what the Spa was like", 'off.freed.ask_r': "\"GREAT ANSWER. Every time. That is the worst part.\"",
    'off.sorry.greet': "I am so sorry about earlier.", 'off.sorry.idle': "You are doing your best.",
    'off.sorry.hurt': "I deserved that.", 'off.sorry.open': "\"I was a Knife Fighter. Now I apologise for a living.\"",
    'off.sorry.ask': "Ask about the knife", 'off.sorry.ask_r': "\"I keep it for peeling. I have never peeled anything.\"",
    'off.sommelier.greet': "Table for one?", 'off.sommelier.idle': "*swirls a glass of nothing*",
    'off.sommelier.hurt': "The house does not serve lead.", 'off.sommelier.open': "\"Tonight's current is a Great "
                                                                                  "Blackout: copper, regret.\"",
    'off.sommelier.ask': "Ask for a recommendation", 'off.sommelier.ask_r': "\"The 2091. It is the year I tell everyone.\"",
    'off.button.greet': "Please, after you.", 'off.button.idle': "*turns a coat-check ticket over and over*",
    'off.button.hurt': "Oh. Was I in the way?", 'off.button.open': "\"I'm Button. I used to check coats at Chez Volt.\"",
    'off.button.ask': "Ask about the ticket", 'off.button.ask_r': "\"Someone's coat. I keep meaning to give it back.\"",
    'item.qualia.text': "A cartridge of experience for a robot: a sunset, a colour, a feeling. Thrown (G) into a crowd of "
                        "robots, it gives them all one at once.",
    'item.sleep_cart': 'Sleep cartridge',
    'item.sleep_cart.text': "Electric Sheep's best seller: a dream on a cartridge. Thrown (G), every robot it bursts over "
                            "sleeps a while.",
    'burst.sleep': ["...counting...", "*powers down mid-word*", "Zzz. ZZZ. zz."],
    'burst.qualia': ["Oh.", "Is this... a sunset?", "I'm sorry. For everything.", "My hands. Look at my hands.",
                     "Why was I shooting?"],
    'item.gem': 'Gemstone', 'item.feed_bucket': "The keeper's feed bucket",
    'item.feed_bucket.text': "A bucket of something that was food once. Thrown (G), whatever eats goes to it.",
}


def main():
    json.dump({"actors": ACTORS, "items": ITEMS}, open(OUT, 'w'), indent=1, ensure_ascii=False)
    print('wrote %s: %d actors, %d items' % (os.path.relpath(OUT, lk.ROOT), len(ACTORS), len(ITEMS)))
    path = os.path.join(lk.GAME, 'words', 'robotorium.json')
    words = json.load(open(path, encoding='utf-8'))
    for k, v in WORDS.items():
        words['rt.b.' + k] = v
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('words: %d lines for their names and barks' % len(WORDS))


if __name__ == '__main__':
    main()
