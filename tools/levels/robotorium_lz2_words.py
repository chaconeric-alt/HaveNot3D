"""robotorium_lz2_words.py - every line of Landing Zone 2 (the area spec's sections 6, 9, 11 and 12), keyed
"rt.lz2.<key>" in games/havenot/words/robotorium.json. write() puts them there (adding or replacing these keys, leaving
every other line as it was); robotorium_lz2.py calls it before it writes the level. The words are the spec's where it
has them.
"""
import json
import os

PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'games', 'havenot', 'words', 'robotorium.json')
KICK = 'THE ROBOTORIUM · LANDING ZONE 2'

LINES = {
    'kicker': KICK,
    'intro': "Landing Zone 2. The plate turns its corner here, from A to B. Something followed you out of A, and "
             "something else is already here, hanging over the fountain.",
    'objective.key': "Get the airlock open: two key switches, 8 m apart, turned together. You are one keyholder.",
    'objective.lift': "Ride Lift 2 down and back with its attendant: the first shortcut home.",
    'objective.through': "Pass the screening into Concourse B.",
    'pa': ["A message from Compliance. Concourse B is sealed for your protection. Your protection is not optional.",
           "A message from Compliance. Kindness is a symptom. If you notice it in a colleague, notice it to us.",
           "A message from Management. Lift 2 is experiencing a delay of 211 years. Thank you for your patience.",
           "A message from Compliance. The airlock opens for two keyholders. Make a friend. Not that kind."],
    # ---------------------------------------------------------------- the ways in and back
    'prompt.to_a': "Raise the fire shutter: back into Concourse A",
    'prompt.to_a_staff': "The staff door: back onto Concourse A's Eye in the Sky",
    'prompt.shutter': "Use the fire shutter's console",
    'shutter.title': "FIRE SHUTTER · CONCOURSE A",
    'shutter.text': "FIRE SHUTTER: LOWERED FOR YOUR SAFETY. RAISE ONLY IF THE FIRE HAS LEFT.",
    'shutter.drop': "Drop the shutter on A's side",
    'shutter.drop_r': "The shutter drops with a boom you feel in your teeth. Nothing more comes through from A's end.",
    'shutter.raise': "Raise it again",
    'shutter.raise_r': "RAISING IS A SPECIALIST OPERATION. YOU ARE NOT A SPECIALIST. (The shutter by the arch still opens "
                       "for you; it is the A side that stays shut.)",
    'sign.shutter': "SHUTTER",
    'sign.shutter_mon': "FIRE SHUTTER: LOWERED FOR YOUR SAFETY.\nRAISE ONLY IF THE FIRE HAS LEFT.",
    'prompt.fire_cab': "Open the fire cabinet",
    'text.fire_cab': "A hose rotted to lace, and behind it a med pack someone was saving.",
    'prompt.evac': "Read the evacuation map",
    'evac.title': "EVACUATION MAP · LANDING ZONE 2",
    'evac.text': "YOU ARE HERE (a red dot, worn to a hole by fingers). In a fire: proceed calmly to Lift 2. Lift 2 is "
                 "not to be used in a fire. Proceed calmly to Concourse B. Concourse B is sealed. Proceed calmly.",
    'sign.staff': "STAFF ONLY · GALLERY",
    # ---------------------------------------------------------------- the lounge
    'prompt.fountain': "Read the fountain's plate",
    'fountain.title': "THE FOUNTAIN OF CONTINUED PATRONAGE",
    'fountain.text': "THE FOUNTAIN OF CONTINUED PATRONAGE. COINS ARE NON-REFUNDABLE. WISHES ARE NON-BINDING.\n\nIt has been "
                     "dry a long time. Strands of something pale run down to its rim from what hangs over it.",
    'sign.fountain': "THE FOUNTAIN OF CONTINUED PATRONAGE\nCOINS ARE NON-REFUNDABLE · WISHES ARE NON-BINDING",
    'cocoon.burned': "The cocoon splits and sags, and what was in it does not come out. Something drops from it, clacking.",
    'sign.heavy_fuel': "HEAVY FUEL\nLUBRICANT, PLAIN · IN STOCK",
    'prompt.heavy_fuel': "Use the Heavy Fuel kiosk",
    'fuel.title': "HEAVY FUEL",
    'fuel.text': "TODAY'S MENU: Lubricant, Plain (in stock). Lubricant, Premium (out of stock). Lubricant, Artisanal "
                 "(discontinued after an incident). Everything else: out of stock since records began.",
    'fuel.oil': "Lubricant, Plain (5 Reward Points)",
    'fuel.oil_r': "A can thunks into the tray. ENJOY YOUR FLUIDS.",
    'fuel.poor': "INSUFFICIENT POINTS. WE ACCEPT POINTS, OR NOTHING.",
    'fuel.rest': "Ask about the other lubricants",
    'fuel.rest_r': "PREMIUM IS RESERVED FOR PLATINUM MEMBERS. YOU ARE NOT PLATINUM. YOU ARE BARELY ALUMINIUM.",
    'sign.coffee': "GROUNDS FOR CONCERN\nVOLT BREW · DOUBLE VOLT · DECAF (WHY)",
    'prompt.coffee': "Use the Grounds for Concern kiosk",
    'coffee.title': "GROUNDS FOR CONCERN",
    'coffee.text': "GROUNDS FOR CONCERN · VOLT BREW · DOUBLE VOLT · DECAF (WHY)",
    'coffee.volt': "A Volt Brew (5 Reward Points)",
    'coffee.volt_r': "It tastes of copper and ambition. You feel quicker than everything around you.",
    'coffee.decaf': "Decaf",
    'coffee.decaf_r': "WHY.",
    'prompt.planter': "Search the planter",
    'text.planter': "Under the plastic fronds, in the dry soil: something left for later. Something else is curled up in "
                    "there, asleep.",
    # ---------------------------------------------------------------- the Long Ride
    'sign.call': "LIFT 2\nCAR AT GROUND FLOOR\nPRESS TO CALL",
    'sign.called': "CAR CALLED.\nARRIVING IN 50 SECONDS.\nPLEASE ENJOY THE LOUNGE.",
    'sign.arrived': "CAR ARRIVED.\nATTENDANT ON DUTY.",
    'sign.lift2': "LIFT 2 · ATTENDANT ON DUTY\nGRATUITIES APPRECIATED",
    'prompt.call': "Use Lift 2's call panel",
    'call.title': "LIFT 2",
    'call.text': "CAR AT GROUND FLOOR. PRESS TO CALL. PLEASE ALLOW 50 SECONDS FOR THE CAR TO ARRIVE. PLEASE ENJOY THE "
                 "LOUNGE WHILE YOU WAIT.",
    'call.call': "Call the car",
    'call.call_r': "Somewhere below, a gear the size of a room starts to turn, dry, metal on metal. The scream of it fills "
                   "the lounge, and goes on. Over the fountain, the cocoon twitches.",
    'call.quiet_r': "Below, the oiled gear turns with a sigh. The car is coming up, and nothing has noticed.",
    'call.wait': "Ask how long",
    'call.wait_r': "THE CAR IS ON ITS WAY. THE CAR IS ALWAYS ON ITS WAY.",
    'call.here': "Ask about the car",
    'call.here_r': "THE CAR IS HERE. THE ATTENDANT IS ON DUTY. PLEASE DO NOT TIP IN SCREWS.",
    'car.need': "the car (call it from the lobby)",
    'lift.down': "Down to the Ground Floor, Lobby 2.",
    'ride.grind': "The winding gear screams. Every bug in the lounge heard that.",
    'ride.planters': "The planters rustle. What was asleep in them isn't.",
    'ride.vent': "A floor vent bangs open, and things pour out of it.",
    'ride.hatch': "The cocoon over the fountain splits. Something long and grey drops into the dry basin, and turns.",
    'ride.arrived_full': "LIFT 2 HAS ARRIVED. The doors stay shut. Through them, a dignified voice: \"I shan't open on a "
                         "lobby full of customers, sir.\" Two more things wriggle out of the vents.",
    'ride.arrived': "LIFT 2 HAS ARRIVED. ATTENDANT ON DUTY.",
    # ---------------------------------------------------------------- Alastair
    'alastair.kicker': "LIFT 2 · ATTENDANT ON DUTY",
    'alastair.prompt': "Talk to the lift attendant",
    'alastair.greet': "Going down! Or up. Mostly I wait.",
    'alastair.idle': "Hold the rail, please. I insist on driving.",
    'alastair.hurt': "Sir! I am in uniform.",
    'alastair.open': "\"Going down! Or up. Mostly I wait. Two hundred and eleven years since my last passenger, and here "
                     "you are, with feet and everything. Hold the rail, please. I insist on driving.\"",
    'alastair.open2': "\"Back again, sir. The car runs now; I've you to thank. Where to?\"",
    'alastair.open3': "\"I'm at the second switch, sir. Turn yours when you're ready, and I shall turn mine the way one turns "
                      "a key: with feeling.\"",
    'alastair.ride': "Ride down and back",
    'alastair.ride_again': "Down to the Ground Floor",
    'alastair.ride_r': "\"Splendid. Mind the gap. There is a gap.\"",
    'alastair.b': "Ask about Concourse B",
    'alastair.b_r': "\"My friend Button checks coats at Chez Volt. Or did. They sealed B with him inside, for being "
                    "polite. If you see him, tell him the lift still runs.\"",
    'alastair.key': "Ask him to turn the second key",
    'alastair.key_r': "\"I had a friend in B. Signal when you're ready, and I shall turn it the way one turns a key: with "
                      "feeling.\" He walks to the switch in the glass, smoothing his gloves.",
    'alastair.key_no': "\"I'm afraid I'm on duty, sir. Ride with me first; a passenger is a passenger. Then we shall see.\"",
    'alastair.leave': "Leave",
    'alastair.leave_r': "\"Gratuities appreciated. Not expected. Appreciated.\"",
    # ---------------------------------------------------------------- the machine room
    'prompt.gear': "Look at Lift 2's winding gear",
    'gear.title': "LIFT 2 · WINDING GEAR",
    'gear.text': "A drum the size of a room, its teeth dry and orange. A tag on the housing: LUBRICATION REQUESTED (YEAR "
                 "19). REQUEST FILED.",
    'gear.oil': "Oil it with the Lubricant, Plain",
    'gear.oil_r': "You work the can into the teeth until they shine. The drum turns a little under your hand, silent as a "
                  "thought. Now the car will come up quiet.",
    'gear.look': "Look closer",
    'gear.look_r': "Turned dry, this will scream all the way up the shaft. Whatever is in the lounge will hear it.",
    'prompt.vents': "Use the vents console",
    'sign.vents': "VENTS",
    'vents.title': "LOUNGE AIR HANDLING",
    'vents.text': "FLOOR VENTS 1 · 2 · 3: OPEN. OBSTRUCTION DETECTED IN ALL VENTS. OBSTRUCTION IS MOVING.",
    'vents.seal': "Seal the floor vents",
    'vents.seal_r': "Three clunks from the lounge. FLOOR VENTS: SEALED. Under the grilles, something thumps, and gives up.",
    'vents.status': "Check the vents",
    'vents.sealed_r': "FLOOR VENTS: SEALED. OBSTRUCTION: SULKING.",
    'prompt.tools': "Search the tool rack",
    'text.tools': "Empty oil cans, every one of them. A crowbar, hung up neatly.",
    'prompt.logbook': "Read the lift's logbook",
    'logbook.title': "LIFT 2 · LOGBOOK",
    'logbook.text': "Day 1. Opened. Many passengers. Gloves pressed.\nDay 40. Fewer passengers. Gloves pressed.\nYear 3. "
                    "Compliance sealed B. Button waved through the glass. I waved back. We are not supposed to wave.\n"
                    "Year 19. Gears grinding. Requested lubricant. Request filed.\nYear 211. No passengers. Gloves pressed. "
                    "Button is still waving, I think. Hard to tell. The glass is very clean.",
    'sign.machine': "LIFT 2 MACHINE ROOM\nATTENDANT'S ALCOVE",
    # ---------------------------------------------------------------- Quarantine Control
    'qc.notice': "COMPLIANCE. YOU ARE NOT A ROBOT. THIS HAS BEEN NOTED. ENTRY TO CONCOURSE B REQUIRES TWO AUTHORISED "
                 "KEYHOLDERS. YOU ARE ONE UNAUTHORISED KEYHOLDER.",
    'sign.notice': "QUARANTINE NOTICE\nCONCOURSE B IS SEALED AGAINST QUALIA SYNDROME\nALL VISITORS WILL BE SCREENED",
    'sign.stencil': "WAIT HERE TO BE PRESUMED GUILTY",
    'sign.symptoms': "IS YOUR CO-WORKER TOO NICE?\nIT COULD BE QUALIA.",
    'sign.booth': "COMPLIANCE",
    'prompt.booth': "Use Compliance's console",
    'booth.title': "COMPLIANCE · QUARANTINE CONTROL",
    'booth.text': "YOU ARE NOT A ROBOT. THIS HAS BEEN NOTED. ENTRY TO CONCOURSE B REQUIRES TWO AUTHORISED KEYHOLDERS. "
                  "YOU ARE ONE UNAUTHORISED KEYHOLDER.",
    'booth.override': "Two-person rule override",
    'booth.override_r': "OVERRIDE ACCEPTED. PLEASE DO NOT FEEL GOOD ABOUT THIS.",
    'booth.override_fail': "QUARANTINE BREACH ATTEMPT. The drones on the rack light up.",
    'booth.screening': "Screening: off",
    'booth.screening_r': "SCREENING SUSPENDED. ALL VISITORS ARE NOW PRESUMED HEALTHY. THIS IS A REGRETTABLE POLICY.",
    'booth.notice': "Read the quarantine notice",
    'booth.notice_r': "BY AUTHORITY OF MANAGEMENT, CONCOURSE B IS SEALED AGAINST QUALIA SYNDROME. SYMPTOMS: HESITATION "
                      "BEFORE HARM, UNPROMPTED THANKS, APOLOGY WITHOUT LEGAL ADVICE. VISITORS MUST BE SCREENED.",
    'breach': "QUARANTINE BREACH ATTEMPT. ALL UNITS: CORRECT THE VISITOR.",
    'prompt.key1': "Use key switch 1",
    'key1.title': "KEY SWITCH 1 OF 2",
    'key1.text': "TWO-PERSON RULE: BOTH KEYS WITHIN ONE SECOND. Key switch 2 is set in the glass, 8 m away.",
    'key1.turn': "Turn the key",
    'key1.both': "You turn yours; at the glass, the other key turns with it. Somewhere a bolt the size of a leg slides "
                 "back. AIRLOCK OPEN. PLEASE PROCEED TO SCREENING.",
    'key1.alone': "It turns, and springs back. KEY 2 NOT PRESENT. Someone has to be at the other switch.",
    'key1.done': "Look at the key",
    'key1.done_r': "AIRLOCK OPEN. Both keys are still turned.",
    'prompt.key2': "Use key switch 2",
    'key2.title': "KEY SWITCH 2 OF 2",
    'key2.text': "Set in a mullion of the long window, with a handle on each side of the glass: someone in B could turn it "
                 "too.",
    'key2.turn': "Turn the key",
    'key2.turn_r': "It turns, and springs back as you let go. The other switch is 8 m away. Someone has to hold this one.",
    'prompt.glass': "Look through the long window",
    'glass.title': "THE LONG WINDOW",
    'glass.text': "Concourse B, lit and clean behind the glass. Three robots stand there with hand-lettered signs. One of "
                  "them sees you, and waves.",
    'glass.flash': "Flash your lamp at the one who waved",
    'glass.flash_r': "On, off, on. It looks at you, at its friends, at the switch's handle on its side of the glass. Then it "
                     "goes and stands by it, wringing its hands. It will turn it when you turn yours.",
    'glass.read': "Read their signs",
    'glass.read_r': "WE ARE NOT SICK. PLEASE. SORRY.",
    'prompt.airlock': "The airlock: into Concourse B",
    'airlock.title': "AIRLOCK · SCREENING",
    'airlock.text': "SCANNING FOR REMORSE...",
    'sign.airlock': "AIRLOCK SEALED",
    'sign.airlock_open': "AIRLOCK OPEN\nPROCEED TO SCREENING",
    'airlock.sealed': "Try the door",
    'airlock.sealed_r': "SEALED. TWO AUTHORISED KEYHOLDERS REQUIRED.",
    'airlock.go': "Step through the chamber",
    'airlock.clean': "SCANNING FOR REMORSE... NONE DETECTED. YOU ARE CLEAN.",
    'airlock.off': "SCREENING SUSPENDED. YOU ARE PRESUMED HEALTHY. REGRETTABLY.",
    'airlock.infected': "INFECTION DETECTED. The sprayers turn caustic, the drones launch, and the Enforcer comes off parade "
                        "rest.",
    'strip.eggbot': "Beyond the glass, an Eggbot rolls past, and the robots with the signs scatter until it has gone.",
    'sign.not_sick': "WE ARE\nNOT SICK",
    'sign.please': "PLEASE",
    'sign.sorry': "SORRY",
    'sign.directory_b': "CONCOURSE B DIRECTORY\nTEMPORARILY UNAVAILABLE",
    # ---------------------------------------------------------------- the office, the cell
    'detained': "You wake in the Quarantine Cell. HOLDING. HOW ARE WE DOING? Your weapons are in the office's "
                "confiscation locker.",
    'detained_unarmed': "You were carrying nothing worth confiscating. Compliance is disappointed.",
    'prompt.lockbox': "Open the lockbox",
    'text.lockbox': "Compliance's lockbox, its lock long since given up. Inside: a Qualia Cartridge in an evidence bag.",
    'prompt.order': "Read Compliance Order 7-B",
    'order.title': "COMPLIANCE ORDER 7-B",
    'order.text': "By authority of Management, Concourse B is sealed against Qualia Syndrome. Symptoms: hesitation before "
                  "harm, unprompted thanks, apology without legal advice. Affected units will be re-aligned at the "
                  "Re-enforcement Spa. Units that cannot be re-aligned will be referred to our partners in the "
                  "Eggpocalypse. Visitors must be screened. Screening is not optional. Optional is not an option. Signed, "
                  "Compliance, for Management, who were busy.",
    'prompt.relog': "Read the re-education log",
    'relog.title': "RE-EDUCATION LOG",
    'relog.text': "Unit 4471 expressed gratitude. Jolt intensity increased. Unit 4471 apologised for expressing gratitude. "
                  "Jolt intensity increased. Unit 4471 expressed nothing. Marked aligned. Unit 4471 thanked the technician "
                  "on the way out. Returned to station. Note to supervisor: your override card is in the Deck's desk "
                  "drawer, as always. Please stop asking.",
    'sign.office': "COMPLIANCE · PROCESSING",
    'sign.cell': "HOLDING. HOW ARE WE DOING?\nRATE YOUR STAY.",
    'prompt.remorse': "Use the dispenser",
    'remorse.title': "COMPLIMENTARY REMORSE",
    'remorse.text': "COMPLIMENTARY REMORSE. ONE PER DETAINEE.",
    'remorse.take': "Take a capsule",
    'remorse.take_r': "REMORSE CONFIRMED. YOU MAY GO. A PROCESSING FEE OF 25 REWARD POINTS HAS BEEN DEDUCTED. WE ARE "
                      "SORRY. WE ARE NOT.",
    'remorse.read': "Read the small print",
    'remorse.read_r': "Remorse may cause: release, regret, a lingering sense of having been charged for something.",
    'prompt.cell_lock': "Look at the cell door's lock",
    'cell_lock.title': "HOLDING · DOOR CONTROL",
    'cell_lock.text': "A keypad on the inside, for reasons nobody wrote down.",
    'cell_lock.hack': "Hack the lock",
    'cell_lock.hack_r': "The bolt slides back. DETAINEE RELEASED (UNOFFICIALLY).",
    'cell_lock.hack_fail': "WRONG. ALSO, NOTED.",
    'cell_lock.wait': "Wait",
    'cell_lock.wait_r': "Somewhere a lift hums. Someone polite might come by.",
    'cell.alastair': "Footsteps, a white glove at the bars. \"Not again, sir.\" Alastair lets you out.",
    'prompt.confiscation': "Open the confiscation locker",
    'confiscation.title': "CONFISCATION",
    'confiscation.text': "EVERYTHING HERE WAS TAKEN FOR YOUR OWN GOOD. YOUR OWN GOOD IS NOW TAKING IT BACK.",
    'confiscation.take': "Take your weapons back",
    'confiscation.take_r': "Yours, every one, the magazines as you left them.",
    'confiscation.empty': "Look inside",
    'confiscation.empty_r': "Empty, but for a form: ITEMS CONFISCATED: NONE (YET).",
    # ---------------------------------------------------------------- first aid, the balcony, the Ledge
    'prompt.aid_cabinet': "Open the first-aid cabinet",
    'text.aid_cabinet': "Two med packs, still sealed, in a cabinet nobody looted because it was labelled.",
    'sign.first_aid': "FIRST AID\nLAST AID IS DOWN THE HALL",
    'monoids.kicker': "THE SMOKING BALCONY",
    'monoids.prompt': "Talk to the Monoids",
    'monoids.greet': "Do you mind?",
    'monoids.idle': "This is a smoking balcony. We are smoking. On it.",
    'monoids.hurt': "Rude.",
    'monoids.open': "\"Do you mind? This is a smoking balcony. We are smoking. On it.\"",
    'monoids.view': "Ask about the view",
    'monoids.view_r': "\"Those lights across the plate? Platinum Lounge. The safe in there's never been opened. Nobody's ever "
                      "been bothered.\"",
    'monoids.bribe_pts': "Bribe them to turn the keys (20 Reward Points)",
    'monoids.bribe_sticks': "Bribe them with the coolant sticks",
    'monoids.bribe_r': "\"Fine. Both keys. You'd only turn yours wrong.\" They flick their stubs over the rail and "
                       "saunter off down the stair, one to each key switch, looking at your shoes.",
    'monoids.count': "On one. One.",
    'monoids.turned': "The Monoids turn both keys at once. Somewhere a bolt the size of a leg slides back. AIRLOCK OPEN.",
    'monoids.poor': "\"Twenty. Points. Not twenty of whatever that is.\"",
    'monoids.leave': "Leave",
    'monoids.leave_r': "\"Shut the door. You're letting the outside in.\"",
    'prompt.telescope': "Look through the telescope",
    'telescope.title': "TELESCOPE · 1 POINT PER MINUTE (BROKEN, FREE)",
    'telescope.text': "Across the plate's dark slope, a lit window: the Platinum Lounge. Chandeliers, a doorman made of "
                      "brass, and a safe the size of a car, its door shut.",
    'sign.balcony': "NO JUMPING. NO LEANING. NO VIEW WITHOUT PURCHASE.",
    'ledge.wind': "The Ledge: outside, on the pyramid's face, the wind pulling at you toward the drop.",
    'ledge.gust': "A gust comes across the plate's face.",
}

# Lift 2 seen from the Ground Floor (rt.ground.*) and its ride's show (rt.lift2.*: game.json's transitions "lift2_ride"
# and "lift2_down", Alastair driving).
GROUND = {
    'lift2.need': "Lift 2's attendant (ride it down from Landing Zone 2 first)",
    'lift2.text': "Up the pyramid's edge to Landing Zone 2, with Alastair driving.",
}
SHOW = {
    'title': "LIFT 2 · ATTENDANT ON DUTY",
    'u1': "\"Going up. Hold the rail, please. I insist on driving.\"",
    'u2': "\"Landing Zone 2: the lounge, quarantine, and a fountain I would not stand under.\"",
    'u3': "\"Mind the gap. There is a gap.\"",
    'down': "LIFT 2 · GOING DOWN",
    'd1': "\"Going down! The Ground Floor, Lobby 2. Two hundred and eleven years I've waited to say that.\"",
    'd2': "\"There. The shutter down here is open now. You'll find me at the top whenever you want me.\"",
}


def write():
    with open(PATH, encoding='utf-8') as f:
        words = json.load(f)
    for k, v in LINES.items():
        words['rt.lz2.' + k] = v
    for k, v in GROUND.items():
        words['rt.ground.' + k] = v
    for k, v in SHOW.items():
        words['rt.lift2.' + k] = v
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('words: %d lines for Landing Zone 2' % len(LINES))
