"""robotorium_showcase_cards.py - where the cards are in each showcase picture (robotorium_showcases.py): drawn by hand,
in the cropped picture's pixels (window_cards.shapes). Depth is metres behind the glass; the back wall is 1.4."""

# the painted arch's top corners, painted out of the picture before it is cut
HEADS_FRAME = [('poly', [(0, 0), (92, 0), (56, 24), (28, 52), (10, 92), (0, 104)]),
               ('poly', [(952, 0), (860, 0), (896, 24), (924, 52), (942, 92), (952, 104)])]

# the wire spheres and crystals hanging either side of the ring, in front of the wall
HEADS_FAR = [('circle', 240, 215, 46), ('circle', 716, 188, 42), ('circle', 328, 222, 20), ('circle', 278, 262, 13),
             ('circle', 650, 218, 15), ('circle', 676, 248, 20)]          # (the two low ones are behind its frame: in it)

HEADS = {
    'far': dict(depth=1.12, see={'light': 70}, shapes=HEADS_FAR),
    # the ring hung with faces: the gantry with its glyphs, the frame, the faces, the cables, its round base
    'ring': dict(depth=0.9, see={'light': 70, 'holes': 400}, shapes=[
        ('poly', [(250, 0), (710, 0), (722, 150), (738, 330), (705, 470), (672, 540), (672, 612), (288, 612),
                  (288, 540), (255, 470), (222, 330), (238, 150)])],
        solid=[('poly', [(262, 30), (700, 30), (716, 100), (708, 140), (640, 150), (322, 150), (252, 140), (244, 100)]),
               ('poly', [(292, 548), (668, 548), (672, 610), (288, 610)])], minus=HEADS_FAR),
    # the back consoles: the valves, the reel-to-reel decks, the small monitors; the teal bases at the edges
    'left_back': dict(depth=0.74, shapes=[
        ('poly', [(18, 182), (114, 182), (114, 254), (150, 254), (154, 263), (234, 262), (236, 400), (0, 400),
                  (0, 254), (18, 254)]),
        ('box', 0, 395, 92, 700)]),
    'right_back': dict(depth=0.74, shapes=[
        ('poly', [(838, 182), (920, 182), (922, 254), (952, 254), (952, 400), (718, 400), (716, 324), (744, 322),
                  (744, 262), (802, 262), (806, 254), (838, 254)]),
        ('box', 868, 395, 952, 700)]),
    # the front consoles: the cream desks with their cables, the teal cabinets and their monitors
    'left_front': dict(depth=0.55, shapes=[
        ('poly', [(8, 392), (160, 388), (168, 398), (268, 398), (270, 488), (298, 532), (300, 602), (252, 614),
                  (222, 640), (212, 692), (90, 694), (40, 664), (18, 604), (8, 520)])]),
    'right_front': dict(depth=0.55, shapes=[
        ('poly', [(688, 398), (788, 398), (792, 386), (938, 386), (946, 450), (946, 560), (936, 652), (872, 664),
                  (792, 642), (746, 614), (656, 606), (654, 534), (684, 488)])]),
    # the stepped plinth and the floor along the front
    'floor': dict(depth=0.38, shapes=[
        ('poly', [(168, 614), (288, 606), (672, 606), (792, 614), (800, 664), (952, 664), (952, 714), (0, 714),
                  (0, 696), (168, 664)])]),
}

HELIX = {
    # the consoles built into the walls either side of the niche, their tops and their cream desks
    'left': dict(depth=1.0, shapes=[('poly', [(0, 40), (386, 40), (393, 62), (393, 748), (380, 762), (0, 762)])]),
    'right': dict(depth=1.0, shapes=[('poly', [(764, 44), (1152, 44), (1152, 762), (772, 762), (760, 744), (760, 66)])]),
    # the glowing cables from the column to the consoles' sides
    'cables': dict(depth=0.86, see={'light': 128, 'holes': 60}, shapes=[
        ('poly', [(388, 290), (448, 290), (448, 720), (388, 720)]),
        ('poly', [(708, 290), (772, 290), (772, 700), (708, 700)])]),
    # the column: the drum of glyphs, the glass with its strands, the pipes, its base
    'column': dict(depth=0.72, shapes=[
        ('poly', [(372, 26), (786, 26), (786, 200), (750, 214), (748, 240), (720, 252), (718, 642), (760, 662),
                  (770, 704), (764, 760), (744, 792), (410, 792), (390, 762), (384, 704), (396, 662), (440, 642),
                  (440, 252), (410, 240), (406, 214), (372, 200)])]),
    # the floor along the front, and the step the column stands on
    'floor': dict(depth=0.4, shapes=[
        ('poly', [(0, 752), (290, 752), (300, 796), (850, 796), (862, 752), (1152, 752), (1152, 864), (0, 864)])]),
}

# crystals, rings and coins floating over the fountain
FLOATERS = [('circle', 429, 118, 27), ('circle', 400, 162, 33), ('circle', 370, 220, 22), ('circle', 368, 277, 28),
            ('circle', 432, 291, 14), ('circle', 475, 362, 23), ('circle', 589, 110, 23), ('circle', 640, 140, 26),
            ('circle', 612, 178, 20), ('circle', 664, 196, 22), ('circle', 670, 268, 32), ('circle', 596, 291, 19),
            ('circle', 557, 366, 24)]

FOUNTAIN = {
    # the stacks either side of it, behind the bars: monitors, coils, panels, the cream pedestals with their valves
    'left_in': dict(depth=1.0, shapes=[('poly', [(204, 42), (302, 42), (312, 250), (312, 338), (382, 338),
                                                  (384, 600), (212, 600), (204, 340)])]),
    'right_in': dict(depth=1.0, shapes=[('poly', [(718, 42), (818, 42), (828, 250), (830, 600), (648, 600),
                                                   (648, 338), (716, 338)])]),
    # the fountain: its source in the ceiling, its bowls, its water and mist, its pipes
    'fountain': dict(depth=0.82, see={'light': 85, 'holes': 300}, minus=FLOATERS, shapes=[
        ('poly', [(425, 0), (595, 0), (590, 45), (568, 60), (572, 120), (616, 134), (618, 160), (652, 205),
                  (650, 250), (692, 298), (696, 346), (642, 360), (612, 376), (614, 430), (746, 438), (744, 500),
                  (670, 502), (666, 592), (368, 594), (366, 508), (444, 500), (288, 498), (286, 436), (410, 428),
                  (410, 372), (380, 356), (336, 352), (336, 298), (390, 250), (388, 210), (438, 170), (440, 130),
                  (458, 120), (454, 60), (430, 45)])]),
    'floaters': dict(depth=0.62, see={'diff': 24}, shapes=FLOATERS),
    # the consoles at the front corners: reel-to-reel decks on the left, monitors and cassette decks on the right
    'left_out': dict(depth=0.6, shapes=[('poly', [(44, 88), (186, 94), (182, 236), (168, 280), (208, 284),
                                                   (234, 492), (40, 494), (40, 280), (48, 236)])]),
    'right_out': dict(depth=0.6, shapes=[('poly', [(848, 92), (976, 96), (970, 234), (968, 286), (992, 290),
                                                    (994, 498), (800, 498), (806, 290), (862, 286), (854, 234)])]),
    # the cream ledges along the front, the mixing desks on them, the floor
    'front': dict(depth=0.4, shapes=[
        ('poly', [(0, 482), (238, 482), (242, 494), (292, 498), (300, 560), (368, 596), (666, 596), (736, 560),
                  (742, 494), (790, 488), (1032, 484), (1032, 624), (0, 624)])]),
}

CARDS = {'heads': HEADS, 'helix': HELIX, 'fountain': FOUNTAIN}
FRAMES = {'heads': HEADS_FRAME}
