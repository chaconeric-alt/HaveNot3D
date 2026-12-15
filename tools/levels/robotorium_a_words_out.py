"""robotorium_a_words_out.py - Concourse A's lines for its playtest round (Eric's playtesters, 14 Dec): the fights from
behind, the locked back doors, the windows onto the Wasteland, the Shuttle Pad, the look down into Area X. Keyed
"rt.a.<key>" like the rest (robotorium_a_words.write() writes them with its own).
"""

LINES = {
    # the first leg, deep asleep (robotorium_a_quiet.py; Eric, 15 Dec)
    'quiet.roused': "The shot rings down the arcade, and the concourse answers: overhead, on every ceiling, a thousand "
                    "small legs start to move. Somewhere a demo pod chimes.",
    # the fights from behind (robotorium_a_ambush.py)
    'ambush.pods_w1': "Behind you, a chime, and a pleasant voice: DEMO MODE ACTIVATED. The display pods are opening.",
    'ambush.pods_w2': "Another chime behind you. Two more demo units, eager to show you what they can do.",
    'ambush.pods_e1': "DEMO MODE ACTIVATED, behind you. This one is Mall Watch's model, and it is armed.",
    'ambush.pods_e2': "The last pods chime open at your back. NEW MODEL. ASK STAFF. There is no staff.",
    'vent.roaches': "A grille clangs open behind you, and the floor starts to boil.",
    'vent.typing': "Under the floor behind you: typing. Then the bell at the end of the line.",
    # the back doors (robotorium_a_backtrack.py)
    'back.locked': "Locked from the other side. There is a push bar, on the back of house's side.",
    'back.bar_a1': "You knock the push bar down: Custodial Supply's back door swings open onto its shop.",
    'back.bar_a5': "The push bar drops: the back door into Coolant Sticks & Tagger Guns opens.",
    'back.bar_a6': "The push bar drops: the Distressed Chassis Boutique's back door opens.",
    'sign.push_bar': "PUSH BAR\nSTAFF SIDE ONLY",
    'prompt.unopened': "Open the delivery",
    'text.unopened': "SIGNATURE REQUIRED, on every side. Nobody signed. Inside, in a lot of packing, the thing nobody "
                     "signed for.",
    # the windows and the Shuttle Pad (robotorium_a_outside.py)
    'window.rim': "Through the glass: the Wasteland, a long way down, in colours it should not have. Nothing moves "
                  "out there but the light.",
    'window.overlook': "The Overlook's glass, three storeys of it. Out past the Ledge: mesas, spires, a sun in stripes, "
                       "and nothing else for ever.",
    'sign.pad': "SHUTTLE PAD\nNO RAIL BEYOND THIS POINT\nWIND WARNING IN EFFECT",
    'pad.need': "SHUTTLE PAD · STAFF BADGE REQUIRED. WIND WARNING IN EFFECT.",
    'pad.first': "Out on the pad the wind takes your breath. No rail anywhere. The desert is a hundred and sixty "
                 "metres down.",
    'pad.gust': "The wind picks up across the pad. Brace yourself.",
    'fall': "You went over the edge of the plate. It is a long way down to the Wasteland, and you saw all of it.",
    'prompt.shuttle': "Search the shuttle",
    'text.shuttle': "COURTESY SHUTTLE · ROBOTORIUM TO ANYWHERE (ANYWHERE NOT INCLUDED). The cargo bay is open. The pilot's "
                    "seat is empty, and so is the jump seat, and so is the sky.",
    # Area X (robotorium_a_area_x.py)
    'x.glimpse': "Through the glass the floor drops away into the dark: Area X. Far down, a column of light, turning. "
                 "Figures stand round it facing in. None of them moves. Then one of them does.",
    'x.glimpse_office': "The Footfall Office's glass looks down into Area X. Something below is pacing, slowly, right "
                        "under your feet. Every footfall counter in the office reads zero.",
}
