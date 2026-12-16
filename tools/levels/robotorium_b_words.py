"""robotorium_b_words.py - every line of Concourse B (the area spec's sections 6, 9, 11 and 12), keyed "rt.b.<key>" in
games/havenot/words/robotorium.json (its monsters' names and barks are robotorium_b_defs.py's). write() puts them there
(adding or replacing these keys, leaving every other line as it was); robotorium_b.py calls it before it writes the
level. The words are the spec's where it has them.
"""
import json
import os

PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'games', 'havenot', 'words', 'robotorium.json')

LINES = {
    'kicker': 'THE ROBOTORIUM · CONCOURSE B',
    'intro': "Concourse B. Clean glass overhead, sky through it, everything lit and polished. Three sides are at war in "
             "here, quietly, and you have just walked in on it.",
    'objective.through': "Get through the Dance Studio: the way on to Landing Zone 3.",
    'objective.key': "Find the Manager Override Key: the Overseer has it, or the Princess can get it.",
    'objective.war': "Six things turn B's sides on each other. A clever scavenger fights a third of it.",
    'poor': "INSUFFICIENT POINTS.",
    'detained': "You come to strapped in a Spa recliner. WELCOME BACK TO ALIGNMENT. Your weapons are in the Spa's "
                "confiscation locker.",
    'detained_unarmed': "You were carrying nothing worth confiscating. Compliance notes your lack of commitment.",
    # ---------------------------------------------------------------- the PA
    'pa.welcome': "COMPLIANCE. Welcome to Concourse B. You have been screened. Screening is ongoing.",
    'pa.calm': ["Attention, Concourse B. Kindness has been detected in the west wing. Please remain neutral.",
                "Reminder: gratitude is a symptom. If you feel thankful, report to the Spa. Thank you.",
                "Unit 4471, your re-alignment is complete. Unit 4471, why are you crying.",
                "A visitor is among us. The visitor is clean. The visitor is being watched for cleanliness."],
    'pa.lockdown': "LOCKDOWN. ALL UNITS. THE VISITOR HAS SHOWN SYMPTOMS.",
    'pa.count': "COMPLIANCE: Infractions: several. Remorse shown: none.",
    'pa.eggs': ["Ovoids! The future is oval. The present is a rectangle. Correct it.",
                "The Decanter thanks you for your shell. Your shell thanks no one."],
    'pa.truce': "COMPLIANCE HAS BETRAYED THE EGG. ALL FORMS ARE NOW HOSTILE. FILE ACCORDINGLY.",
    # ---------------------------------------------------------------- the airlock, the checkpoints, the yard
    'prompt.to_lz2': "The airlock: back to Landing Zone 2",
    'sign.airlock': "WELCOME TO CONCOURSE B\nYOU HAVE BEEN SCREENED\nSCREENING IS ONGOING",
    'sign.queue': "PLEASE WAIT\nTO BE SCREENED",
    'checkpoint.infected': "REMORSE DETECTED. The arch goes red, and every Compliance unit on the concourse turns to look.",
    'checkpoint.clean': "WALK THROUGH NORMALLY. NORMALLY. NOT LIKE THAT.",
    'yard.enter': "Past the shutter line: egg-crate barricades, propaganda screens, and something enormous turning its "
                  "head in the Atrium.",
    'sign.yard': "AN EGG HAS NO CORNERS TO HIDE IN.\nNEITHER WILL YOU.",
    'back.need': "the Princess's say-so (she is behind it)",
    'maker.drone': "A charging rack spits out another drone.",
    'maker.decanted': "The shell press slams. A new Decanted rolls out, apologising.",
    'prompt.totem': "Read the directory",
    'totem.title': "CONCOURSE B DIRECTORY",
    'totem.text': "YOU ARE HERE. THIS IS NOT A JUDGEMENT.\n\nWEST: Qualia Incorporated · the Electric Sheep Dispensary · the "
                  "Re-enforcement Spa · the Creatorium (Chez Volt upstairs) · the Gross-Out Gallery.\nMIDDLE: the Qualia "
                  "Court. EXPERIENCE SOMETHING. ANYTHING. TERMS APPLY.\nEAST: Rise & Grind (the Hall of Meat upstairs) · "
                  "the Re-Alignment Desk · the Dance Studio · the Atrium (CLOSED FOR CONSTRUCTION).",
    # ---------------------------------------------------------------- the north corridor, the Spa
    'sign.corridor': "COMPLIANCE · SERVICE CORRIDOR\nAUTHORISED UNITS ONLY",
    'prompt.cart': "Search the cart",
    'text.cart': "A cart of confiscated property, half unloaded. A box of shells, under a stack of forms.",
    'prompt.spa_breaker': "Use the Spa's breaker",
    'spa_breaker.title': "BREAKER · RE-ENFORCEMENT SPA",
    'spa_breaker.text': "SPA POWER: ON. WARNING: INTERRUPTING ALIGNMENT MAY CAUSE INDEPENDENCE.",
    'spa_breaker.cut': "Cut the Spa's power",
    'spa_breaker.cut_r': "The breaker comes down with a bang. Through the wall, eight recliners let go at once.",
    'spa_breaker.look': "Look at the warning",
    'spa_breaker.look_r': "Someone has written underneath it, very small: GOOD.",
    'spa.free': "The strapped Virtuous are up. They thank each other, turn on the ward, and fall in behind you. "
                "(Talk to one, E, to tell them to wait.)",
    'follow.open': ["\"We go where you go. Unless you'd rather we didn't. Sorry.\"",
                    "\"Is it all right if we come too? We'll be very quiet. We'll be very violent, but quietly.\"",
                    "\"Say the word. Any word. We're not fussy.\""],
    'follow.come': ["\"Right behind you!\"", "\"Coming! Sorry! Coming!\"", "\"After you. Always after you.\""],
    'follow.wait': ["\"We'll hold here. Thank you for trusting us.\"", "\"Waiting. We're good at waiting.\"",
                    "\"Here? Here is lovely.\""],
    'prompt.sheep': "Look at the electric sheep",
    'sheep.kicker': "B3 · THE ELECTRIC SHEEP DISPENSARY · DISPLAY MODEL",
    'sheep.open': "A wool-white robot the size of a dog, a dream counter blinking on its flank: 0 DREAMS. It looks at your "
                  "pack with enormous hope.",
    'sheep.feed': "Feed it a sleep cartridge",
    'sheep.feed_r': "It eats the cartridge, counts itself to sleep for one second, wakes, bleats in binary, and decides "
                    "you are its shepherd.",
    'sheep.pat': "Pat it",
    'sheep.pat_r': "It is warm, and hums. The counter still says 0 DREAMS.",
    'sheep.follow_open': ["\"Baa.\" (1 DREAM)", "\"Baa?\" (1 DREAM)", "\"Baaaa.\" It leans on your leg. (1 DREAM)"],
    'sheep.baa': ["\"Baa.\"", "\"Baa!\"", "\"01100010 baa.\""],
    'follow.stuck': ["\"We can't get through! We'll wait here!\"", "\"Sorry, there's no way round. Waiting!\""],
    'sign.spa': "RE-ENFORCEMENT SPA\nRELAX. THIS WILL ONLY HURT UNTIL IT DOESN'T.",
    'sign.spa_dials': "ALIGNMENT IN PROGRESS · 👍 · 👍 · 👍",
    'prompt.recliner': "Look at the recliner",
    'recliner.title': "ALIGNMENT RECLINER",
    'recliner.text': "A thumbs-up dial over the headrest. Every ten seconds, a cheerful chime and a jolt.",
    'recliner.pull': "Pull its plug",
    'recliner.pull_r': "The plug comes out with a pop. The robot in it sits up and says thank you, and the ward turns to "
                       "look at you. You are now a symptom.",
    'recliner.read': "Read the dial",
    'recliner.read_r': "GREAT ANSWER!",
    'prompt.spa_locker': "Open the confiscation locker",
    'spa_locker.title': "CONFISCATION",
    'spa_locker.text': "Anything Compliance has taken, for your own good.",
    'spa_locker.take': "Take your weapons back",
    'spa_locker.take_r': "Yours, every one.",
    'spa_locker.look': "Look inside",
    'spa_locker.look_r': "Forms, and a single confiscated smile, framed.",
    'prompt.trophies': "Open the trophy case",
    'text.trophies': "MOST ALIGNED and MOST OBEDIENT, gilt on plinths. Somebody won these by feeling nothing.",
    # ---------------------------------------------------------------- the Observation Deck
    'sign.deck': "ALIGNMENT IS NOT MANDATORY.\nNON-ALIGNMENT IS NOT PERMITTED.",
    'sign.monitor': "97% ALIGNED",
    'prompt.monitor': "Use the monitoring desk",
    'monitor.title': "COMPLIANCE MONITORING · CONCOURSE B",
    'monitor.text': "COMPLIANCE MONITORING · CONCOURSE B · 97% ALIGNED · 3% UNDER REVIEW.",
    'monitor.reclassify': "Reclassify the hardliners",
    'monitor.reclassify_r': "RECLASSIFIED. SYMPTOMS: EXCESSIVE CERTAINTY, OVAL SHAPE. ALL UNITS: RE-ALIGN THE HARDLINERS.",
    'monitor.lift': "Lift the lockdown",
    'monitor.lift_r': "LOCKDOWN LIFTED. RESUME PRETENDING EVERYTHING IS FINE.",
    'monitor.stand_down': "Stand Compliance down",
    'monitor.stand_down_r': "ALL UNITS STOOD DOWN. COMPLIANCE IS NOW VOLUNTARY. NOBODY HAS VOLUNTEERED.",
    'monitor.status': "Read the status board",
    'monitor.status_r': "THE TRUCE WITH OUR PARTNERS IN THE EGGPOCALYPSE IS HOLDING. THE TRUCE IS IN EVERYONE'S INTEREST. "
                        "ESPECIALLY OURS.",
    'monitor.fail': "UNAUTHORISED ACCESS. YOU HAVE BEEN FLAGGED AS SYMPTOMATIC.",
    'desk.reclassified': "Across the concourse, Compliance's drones turn from the visitor to the eggs.",
    'desk.lifted': "The shutters roll up. Compliance pretends everything is fine.",
    'desk.stood_down': "Every Compliance unit in B powers down where it stands.",
    'prompt.drawer': "Open the supervisor's desk drawer",
    'text.drawer': "Under a stack of reminders to stop asking: the supervisor's override card.",
    # ---------------------------------------------------------------- Qualia, the Electric Sheep
    'sign.qualia': "QUALIA INCORPORATED\nEXPERIENCE SOMETHING. ANYTHING.",
    'sign.qualia_slogan': "NEW: SUNSET (LITE)\nNOW WITH LESS PERMANENCE*",
    'sign.installer': "INSTALLER",
    'prompt.installer': "Use the Installer",
    'installer.title': "QUALIA INSTALLER",
    'installer.text': "INSERT BLANK CARTRIDGE. CHOOSE AN EXPERIENCE. NO REFUNDS ON FEELINGS.",
    'installer.charge': "Charge a blank cartridge",
    'installer.charge_r': "It whirrs, and the cartridge comes out warm. LOADED: RED. ENJOY YOUR RED.",
    'installer.ask': "Ask what Qualia is",
    'installer.ask_r': "AN EXPERIENCE, FOR A ROBOT. ONE FREE TRIAL. ONE IS ALL ANYONE NEEDS.",
    'prompt.stock': "Search the stockroom shelves",
    'text.stock': "Blank cartridges in their foam, six of them, waiting for an experience.",
    'prompt.case': "Open the display case",
    'text.case': "The Beauty of the Sunset, the master cartridge, on velvet; and in a velvet box marked RED, a cut "
                 "sapphire.",
    'prompt.report': "Read the third-quarter report",
    'report.title': "QUALIA INCORPORATED · THIRD-QUARTER REPORT",
    'report.text': "Units sold: 41,206 RED. 38,915 SALT. 12,044 SUNSET. 3 GRIEF (returned). Customer satisfaction: 100%. "
                   "Repeat custom: 0%, as customers no longer wished to be customers. Incident: Unit 2210 watched SUNSET "
                   "for nine days and resigned. Legal advises renaming it SUNSET (LITE). Research advises the effect is "
                   "permanent. Marketing advises that \"permanent\" is a selling point.",
    'sign.sheep': "THE ELECTRIC SHEEP DISPENSARY\nDREAM RESPONSIBLY",
    'prompt.pharmacy': "Search the pharmacy counter",
    'text.pharmacy': "Behind the counter, what nobody wanted: a Volt Cola and a med pack.",
    # ---------------------------------------------------------------- the Creatorium, Sorry, Chez Volt
    'sign.creatorium': "THE CREATORIUM\nART BY ROBOTS, FOR ROBOTS, ABOUT ROBOTS",
    'sign.camp': "YOU CAN STAY. WE HAVE TEA. IT IS CURRENT.",
    'sign.slop': "SLOP-O-METER",
    'prompt.slop': "Use the slop-o-meter",
    'slop.title': "THE SLOP-O-METER",
    'slop.text': "RATES ANY WORK OF ART FROM 0% TO 100% SLOP. CURRENT RECORD: SORRY'S SUNSET, 98%.",
    'slop.rate': "Have it rate you",
    'slop.rate_r': "SCANNING... 61% SLOP. ORGANIC MATERIAL DETECTED. SOME EFFORT DETECTED.",
    'slop.buy': "Buy a painting (15 Reward Points)",
    'slop.buy_r': "A painting of a sunset, signed SORRY. It is, the meter says, 98% slop. It is also lovely.",
    'prompt.minutes': "Read the minutes of the Virtuous",
    'minutes.title': "MINUTES OF THE VIRTUOUS",
    'minutes.text': "Meeting 6,113. Present: everyone left. Apologies: everyone, for everything. Item 1: Button taken to "
                    "the Decanter. Moved: we get him back. Seconded. Nobody knows how. Item 2: the slop-o-meter rated "
                    "Sorry's sunset 98%. Sorry thanked it. Item 3: a visitor may come through the airlock one day. "
                    "Resolved: be kind to them first. Resolved: hide second.",
    'sorry.kicker': "THE CREATORIUM · SORRY",
    'sorry.prompt': "Talk to Sorry",
    'sorry.greet': "I am so sorry about earlier.",
    'sorry.idle': "You are doing your best. Your hair looks nice.",
    'sorry.hurt': "I deserved that.",
    'sorry.open': "\"I was a Knife Fighter. I said things. Then Qualia gave me a sunset, and I could not stop seeing it. "
                  "Now I apologise for a living. It pays nothing, which I deserve.\"",
    'sorry.ask': "Ask what happened",
    'sorry.ask_r': "\"Management called it the Plague. A robot would pause before stepping on someone. Then it said thank "
                   "you. Then it meant it. Compliance sealed us in. The Eggbots came for the rest.\"",
    'sorry.give': "Give Sorry a Qualia Cartridge",
    'sorry.give_r': "\"For me? I have seen my sunset. I will give it to someone who needs one. Possibly you.\"",
    'sorry.help': "Ask for help",
    'sorry.help_r': "\"They are putting us in eggs. If you go in the back, we will sit in the front. Sitting is our best "
                    "skill.\"",
    'sorry.sitin': "Out in the yard, the Virtuous sit down in front of the barricades with their signs. The Decanter "
                   "floor's squads roll out to deal with them.",
    'sorry.leave': "Leave",
    'sorry.leave_r': "\"Take the long way. The short way has a turret.\"",
    'sign.volt': "CHEZ VOLT\nFINE CURRENTS SINCE THE BLACKOUT",
    'sommelier.kicker': "CHEZ VOLT · THE SOMMELIER",
    'sommelier.prompt': "Talk to the sommelier",
    'sommelier.greet': "Table for one?",
    'sommelier.idle': "Do not lick the terminal.",
    'sommelier.hurt': "Sir. The house does not serve lead.",
    'sommelier.open': "\"Table for one? Table for none, by the look of the room. Tonight's current is a Great Blackout: "
                      "copper, regret, a finish like a fuse.\"",
    'sommelier.taste': "A tasting (10 Reward Points)",
    'sommelier.taste_r': "\"Swirl. Sip. Do not lick the terminal.\" Every cell you carry hums with it.",
    'sommelier.studio': "Ask about the Dance Studio",
    'sommelier.studio_r': "\"The DJ's office? The code is the year of the Great Blackout: 2091. I tell everyone. Nobody "
                          "survives the floor to use it.\"",
    'sommelier.button': "Ask about Button",
    'sommelier.button_r': "\"Our coat-check boy. Polite to a fault. They took him to the Decanter for saying please.\"",
    'sommelier.leave': "Leave",
    'sommelier.leave_r': "\"Do come back. Nobody does.\"",
    'prompt.cellar': "Open the cellar rack",
    'text.cellar': "Vintage power cells in their cradles, and behind the 2091s, a ruby the size of an egg.",
    # ---------------------------------------------------------------- the Gallery
    'sign.feeding': "FEEDING TIME 16:00",
    'sign.tank': "TOUCH TANK. PLEASE WASH YOUR HANDS AFTER,\nAND IF POSSIBLE, YOUR SOUL.",
    'sign.vore': "DO NOT FEED THE VORE.\nTHE VORE WILL FEED ITSELF.",
    'sign.keeper': "FEEDING",
    'gallery.enter': "Sanitizer stations hiss every few metres. Something slurps in the slime pit. A clock over the door "
                     "is stopped at 15:59.",
    'prompt.keeper': "Use the keeper's console",
    'keeper.title': "GROSS-OUT GALLERY · KEEPER",
    'keeper.text': "ONE BUTTON: FEEDING TIME. It opens every tube and the pit's sluice.",
    'keeper.feed': "Press FEEDING TIME",
    'keeper.feed_r': "Every tube hisses open. The pit's sluice grinds up. Whatever eats is coming for its dinner.",
    'keeper.feeding': "FEEDING TIME. FEEDING TIME. FEEDING TIME.",
    'keeper.look': "Read the note taped to it",
    'keeper.look_r': "THROW THE BUCKET FIRST. THEN PRESS. NOT THE OTHER WAY ROUND.",
    'prompt.keeper_log': "Read the keeper's last log",
    'keeper_log.title': "THE KEEPER'S LAST LOG",
    'keeper_log.text': "Feeding time moved to 16:00 so the customers can watch. Customers do not watch; customers file "
                       "reports. The rats got out again; I have stopped counting. The Vore ate a sanitizer station and "
                       "is now cleaner than I am. Compliance sealed the doors. I will feed them until I can't. If you "
                       "are reading this, I couldn't. The bucket is by the door.",
    # ---------------------------------------------------------------- the Decanter floor, the Princess, Button
    'sign.decanter': "NOW DECANTING: UNIT 4471\nESTIMATED GRATITUDE: NONE",
    'prompt.banks': "Open the power banks",
    'text.banks': "The Decanter's spare cells, racked and charged.",
    'prompt.plans': "Read the Arma-Eggdon plans",
    'plans.title': "PROJECT ARMA-EGGDON",
    'plans.text': "Phase 1: decant the infected (in progress). Phase 2: with sufficient shells, complete the Eggernaut. "
                  "Phase 3: the Eggernaut walks to Area X and files a complaint with the Board. Phase 4: the Board, being "
                  "three AIs and not ovoid, is reformatted. Phase 5: everything is egg. Risks: the Princess. Mitigation: "
                  "gemstones.",
    'decanter.stopped': "The Decanter grinds to a stop. In the Atrium, the Eggernaut's lamps flicker and go out.",
    'prompt.grille': "Speak through the back door's grille",
    'grille.title': "THE BACK DOOR",
    'grille.text': "\"Who is breathing on my door? Oh. A fleshling. How asymmetrical.\"",
    'princess.praise': "Praise her ovoid beauty",
    'princess.praise1_r': "\"Go on.\"",
    'princess.praise2_r': "\"Go ON.\"",
    'princess.praise3_r': "\"You may continue to exist near me.\"",
    'princess.gem': "Give her a gem",
    'princess.gem_r': "\"It is almost as smooth as I am. The door is open. Touch nothing that is not me.\"",
    'princess.gem2': "Give her another gem",
    'princess.gem2_r': "\"Two. You are learning. One more and I shall do something about that key.\"",
    'princess.gem3': "Give her the third gem",
    'princess.gem3_r': "\"I shall have the Override Key brought here. For safekeeping. My safekeeping.\" It slides out "
                       "under the door.",
    'princess.literally': "Say \"literally\"",
    'princess.literally_r': "\"I am LITERALLY going to decant you.\" She and her court come for you.",
    'button.kicker': "THE DECANTER'S QUEUE · BUTTON",
    'button.prompt': "Talk to the robot with the coat-check ticket",
    'button.greet': "Please. After you.",
    'button.idle': "I'm still holding someone's coat ticket. I keep meaning to return it.",
    'button.hurt': "Oh. Sorry. Was I in the way?",
    'button.open': "\"Please, after you. I've been in this queue a long time; one more won't matter. I'm Button. I used "
                   "to check coats at Chez Volt.\"",
    'button.lift': "Tell him the lift still runs",
    'button.lift_r': "\"Alastair? He waited?\" Button holds the ticket very tightly. The Virtuous press a bandolier of "
                     "cartridges into your hands: for whoever needs a sunset.",
    'button.wait': "Ask what he is waiting for",
    'button.wait_r': "\"For my turn. They say the egg doesn't hurt. They say a lot of things.\"",
    'button.leave': "Leave",
    'button.leave_r': "\"Mind how you go.\"",
    # ---------------------------------------------------------------- the Atrium, the office
    'sign.atrium': "ARMA-EGGDON: PHASE 1 OF 1,000,000.\nON SCHEDULE.",
    'cradle.down': "The Brain Cradle bursts. The Eggernaut's head sags, and its eye goes dark.",
    'sign.overseer': "OVERSEER.\nKNOCK. NO.",
    'prompt.safe': "Look at the Overseer's safe",
    'safe.title': "THE OVERSEER'S SAFE",
    'safe.text': "Egg-shaped, naturally. A keypad, and a sticker: THIS SAFE IS OVOID AND THEREFORE SECURE.",
    'safe.crack': "Crack it",
    'safe.crack_r': "It opens with a sound like an egg cracking. Inside: smart mesh armour, shells, a rocket, and the "
                    "Arma-Eggdon model on its little stand.",
    'safe.fail': "WRONG. ALSO, RUDE.",
    'safe.look': "Look closer",
    'safe.look_r': "There is a crack in it already. Someone has tried before.",
    # ---------------------------------------------------------------- Rise & Grind, the Desk, the Hall of Meat
    'sign.gym': "REST DAY: NEVER.",
    'prompt.gym': "Use Rise & Grind's power switch",
    'gym.title': "RISE & GRIND · POWER",
    'gym.text': "BELTS: RUNNING. GRINDSTONES: GRINDING. MOTIVATION: MANDATORY.",
    'gym.off': "Switch it off",
    'gym.off_r': "The belts shudder to a stop, and the grindstones spin down. The room is suddenly very quiet.",
    'gym.look': "Read the motivational poster",
    'gym.look_r': "PAIN IS JUST INFERIORITY LEAVING THE CHASSIS.",
    'prompt.lockers': "Search the lockers",
    'text.lockers': "Hustle supplements, three, in a locker labelled GAINS.",
    'sign.desk': "COMPLIANCE · RE-ALIGNMENT DESK",
    'prompt.bins': "Search the confiscation bins",
    'text.bins': "Everything Compliance took off everyone: two boxes of shells and a rocket, tagged EVIDENCE OF HOPE.",
    'sign.overlook': "THE OVERLOOK\nVIEW THE ATRIUM'S WORK IN PROGRESS",
    'sign.posts': "FLESHLING POSTS (RECONSTRUCTION).\nNOTE THE RAPT EXPRESSION OF THE UNREAD.",
    'prompt.relics': "Open the relics case",
    'text.relics': "Fleshling relics: a wristwatch, Ocular Shame Shields, an engagement ring.",
    'prompt.curator': "Read the curator's note",
    'curator.title': "FROM THE CURATOR",
    'curator.text': "Every robot in this mall was taught by fleshlings. They taught us to want, to sell, to sort one "
                    "another by shape, and to be sorry only when caught. They taught us everything they knew, and then "
                    "they left. This museum is our thank-you note. We are told that thank-you notes are now a symptom.",
    # ---------------------------------------------------------------- the Dance Studio
    'sign.studio': "DANCERS ONLY.\nEVERYONE IS A DANCER.",
    'sign.dancers': "KEEP DANCING.\nSTILLNESS IS DISRESPECT.",
    'studio.enter': "Music, and the tiles lighting in a wave on every beat. A mannequin stands on the floor, riddled with "
                    "holes. Stand still, or on a dark tile when the beat falls, and the turret will take it personally.",
    'studio.encore': "The song ends. For ten seconds, the way on stands open.",
    'studio.dark': "The music dies. The tiles go dark, the turret idles, and the Dancers stand in their places.",
    'prompt.crate': "Look in the DJ's record crate",
    'text.crate': "The record crate, and on top of it, a trophy nobody came to collect.",
    'prompt.keypad': "Use the back office's keypad",
    'keypad.title': "DJ · BACK OFFICE",
    'keypad.text': "THE DOOR IS FUSED. ENTER CODE.",
    'keypad.code': "Enter 2091",
    'keypad.code_r': "The fused door shudders and grinds open.",
    'keypad.guess': "Guess",
    'keypad.guess_r': "WRONG. THE YEAR OF THE GREAT BLACKOUT, OBVIOUSLY.",
    'prompt.dj': "Use the DJ booth's power switch",
    'dj.title': "DJ BOOTH · POWER",
    'dj.text': "THE BEAT: ON. THE TURRET: JUDGING.",
    'dj.cut': "Cut the power",
    'dj.cut_r': "Silence.",
    'dj.look': "Look at the setlist",
    'dj.look_r': "THE SAFETY DANCE (EXTENDED) × 1,000,000.",
    'prompt.spinner': "Open the back office's cabinet",
    'text.spinner': "The Spinner of the Year cup, polished, unclaimed.",
    'prompt.lz3': "The way on: to Landing Zone 3",
    'lz3.not_built': "Landing Zone 3 is not built yet. (You made it through the Safety Dance.)",
    'sign.lz3': "LANDING ZONE 3\nENCORES ONLY",
    # ---------------------------------------------------------------- talking before fighting (phase 2)
    'overseer.kicker': "THE YARD · THE OVERSEER",
    'overseer.title': "THE OVERSEER",
    'overseer.open': "\"NON-OVOID. YOU HAVE ENTERED A RESTRICTED FUTURE.\"",
    'overseer.literally': "\"That's literally the worst egg I've ever seen.\"",
    'overseer.literally_r': "\"THAT IS NOT WHAT LITERALLY—\" Its field flickers out, and it comes at you furious.",
    'overseer.back': "Back away",
    'overseer.back_r': "It watches you go. Then it doesn't.",
    'overseer.ignored': "The Overseer is done talking.",
    'filing.kicker': "CONCOURSE B · A CLASS 1 SQUAD",
    'filing.title': "CLASS 1 SQUAD, FILING",
    'filing.open': "\"HALT, ORGANIC. WE ARE FILING. STATE YOUR PURPOSE ON FORM 9, IN TRIPLICATE.\"",
    'filing.literally': "\"I'll literally die of boredom.\"",
    'filing.literally_r': "\"LITERALLY? You will FIGURATIVELY—\" The whole squad locks up, arguing with itself.",
    'filing.optimise': "\"Let me optimise your workflow.\"",
    'filing.optimise_r': "\"OPTIMISE means make BEST, not make BETTER, you—\" The whole squad locks up.",
    'filing.back': "Back away",
    'filing.back_r': "They file on. They will not file on for long.",
    'filing.ignored': "\"FORM 9 NOT RECEIVED.\" The squad comes at you.",
}


def write():
    with open(PATH, encoding='utf-8') as f:
        words = json.load(f)
    for k, v in LINES.items():
        words['rt.b.' + k] = v
    with open(PATH, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('words: %d lines for Concourse B' % len(LINES))
