"""kits_port_liberty_cast.py - Port Liberty's Floor One cast (Section 2 of the design doc "Port Liberty: level spec"),
as actors' models: the companion chassis in its finishes (Lieutenant Lovelace, Duchess, the Honeys, Velvet-9, Miss
Absolutely, Dry Martini), Old Fashioned the brass bartender, Fizzy the floating drink server, Doctor Happy the pharmacy
robot; Floor Two's pit boss, the card dealer and the Erroneous Asset, a battered custodial robot. Its materials
(MATS) are the creatures' too: they are rigged monsters, actors_port_liberty.py. The companions are conversation, morale and cosmetics only (Eric, 14 Dec): dressed for a hotel lobby. Part of
the Port Liberty kit.

An actor's model stands on the floor (z = 0) and faces -Y.
"""
import math
from mz import Mesh

MATS = {
    'pl_silver':  dict(color=(0.78, 0.8, 0.84), metal=0.9, rough=0.2),
    'pl_black':   dict(color=(0.04, 0.04, 0.05), metal=0.3, rough=0.25),
    'pl_honey':   dict(color=(0.95, 0.68, 0.22), metal=0.3, rough=0.3),
    'pl_violet':  dict(color=(0.45, 0.22, 0.62), metal=0.1, rough=0.35),
    'pl_coral':   dict(color=(0.95, 0.42, 0.38), metal=0.05, rough=0.3),
    'pl_teal':    dict(color=(0.2, 0.62, 0.62), metal=0.1, rough=0.35),
    'pl_sac':     dict(color=(0.45, 0.85, 1.0), metal=0.0, rough=0.1, alpha=0.5, shader='glass'),
    'pl_tendril': dict(color=(0.72, 0.12, 0.38), metal=0.0, rough=0.9, shader='flesh'),
    'pl_fungus':  dict(color=(0.72, 0.7, 0.55), metal=0.0, rough=0.7, shader='flesh'),
    'pl_spore':   dict(color=(0.75, 0.85, 0.4), emit=(0.6, 0.8, 0.3), energy=1.5, shader='glow'),
}


def _done(m, name):
    return dict(objects=[m.to_object()], meta=dict(type='prop', name=name))


# ---------------------------------------------------------------- the companion chassis
def companion(model, name, body, accent, face='pl_cream', head=None, held=None):
    """A companion robot of the House of Affections: a slender porcelain figure on a hover column, a skirt-shaped
    base, folded arms, a painted face; its finish (`body`, `accent`) and what sits on its head (`head`) and in its
    hands (`held`) say who it is."""
    m = Mesh(model)
    m.cyl(0.3, 0.08, at=(0, 0, 0.04), mat='pl_dark', seg=16)
    m.cyl(0.18, 0.78, at=(0, 0, 0.47), r2=0.3, mat=body, seg=16)                            # the column
    m.ball(0.25, at=(0, 0, 1.1), mat=body, seg=14, scale=(1.0, 0.75, 1.1))                   # the bodice
    m.box((0.36, 0.02, 0.05), at=(0, -0.19, 0.92), mat=accent)                               # a sash
    m.cyl(0.07, 0.12, at=(0, 0, 1.4), mat=face, seg=10)
    m.ball(0.19, at=(0, 0, 1.6), mat=face, seg=16, scale=(0.9, 0.95, 1.05))                 # the head
    for x in (-0.065, 0.065):
        m.ball(0.028, at=(x, -0.17, 1.62), mat='pl_dark', seg=8)
    m.box((0.06, 0.01, 0.014), at=(0, -0.18, 1.52), mat=accent)
    for s in (-1, 1):
        m.tube([(s * 0.25, 0, 1.26), (s * 0.29, -0.08, 1.04), (s * 0.08, -0.21, 0.97)], 0.042, mat=body, seg=8)
    m.ball(0.055, at=(0, -0.21, 0.97), mat=face, seg=8)
    if head:
        head(m, accent)
    if held:
        held(m, accent)
    return _done(m, name)


def cap(m, accent):
    """A peaked officer's cap and epaulettes: Lieutenant Lovelace."""
    m.cyl(0.19, 0.12, at=(0, 0.01, 1.8), mat='pl_dark', seg=14)
    m.box((0.3, 0.16, 0.02), at=(0, -0.14, 1.75), rot=(-10, 0, 0), mat='pl_black')
    m.box((0.12, 0.012, 0.05), at=(0, -0.18, 1.83), mat='pl_gilt')
    for s in (-1, 1):
        m.box((0.14, 0.12, 0.03), at=(s * 0.22, 0, 1.33), mat='pl_gilt')


def tiara(m, accent):
    """A high silver collar and a tiara: Duchess."""
    m.cyl(0.14, 0.18, at=(0, 0.03, 1.46), r2=0.2, mat='pl_black', seg=14)
    for k in range(5):
        a = math.radians(-60 + k * 30)
        m.prism([(-0.02, 0), (0.02, 0), (0, 0.08 + 0.03 * (k == 2))], 0.01,
                at=(0.16 * math.sin(a), -0.16 * math.cos(a) + 0.02, 1.76), rot=(90, 0, math.degrees(a)), mat='pl_silver')


def bob(m, accent):
    """A glossy bob of hair: the Honeys."""
    m.ball(0.22, at=(0, 0.04, 1.66), mat=accent, seg=14, scale=(1.0, 0.95, 0.85))


def glasses(m, accent):
    """Reading glasses and a bun: Velvet-9."""
    m.ball(0.12, at=(0, 0.1, 1.78), mat=accent, seg=10)
    for x in (-0.065, 0.065):
        m.ring(0.04, 0.007, at=(x, -0.18, 1.62), rot=(90, 0, 0), mat='pl_gilt', seg=12, tseg=3)


def book(m, accent):
    """An old novel held open."""
    m.box((0.22, 0.03, 0.15), at=(-0.04, -0.26, 1.0), rot=(30, 0, 10), mat='pl_velvet')
    m.box((0.2, 0.01, 0.14), at=(-0.04, -0.28, 1.01), rot=(30, 0, 10), mat='pl_cream')


def cracked(m, accent):
    """A cracked face plate and one eye gone red, sparking: Miss Absolutely."""
    m.box((0.01, 0.01, 0.16), at=(0.04, -0.185, 1.62), rot=(0, 0, 25), mat='pl_dark')
    m.ball(0.032, at=(0.065, -0.172, 1.62), mat='glow_red', seg=8)
    m.ball(0.2, at=(0, 0.03, 1.7), mat=accent, seg=12, scale=(1.05, 0.95, 0.7))


def placard(m, accent):
    """A picket sign on a stick, its slogan a single glass of water crossed through: Dry Martini."""
    m.cyl(0.02, 1.4, at=(0.3, -0.18, 1.2), mat='pl_wood', seg=6)
    m.box((0.55, 0.03, 0.4), at=(0.3, -0.2, 1.95), mat='pl_cream')
    m.cyl(0.07, 0.16, at=(0.3, -0.22, 1.95), mat='pl_teal', seg=8)
    m.box((0.4, 0.01, 0.03), at=(0.3, -0.23, 1.95), rot=(0, 35, 0), mat='glow_red')


# ---------------------------------------------------------------- the bar and the pharmacy
def bartender():
    """Old Fashioned, the bartender: a brass barrel of a robot with four arms, a waxed moustache, a bow tie, a cocktail
    shaker in one hand. Stands behind the bar."""
    m = Mesh('pl_bartender')
    m.cyl(0.32, 0.1, at=(0, 0, 0.05), mat='pl_dark', seg=16)
    m.cyl(0.12, 0.5, at=(0, 0, 0.35), mat='pl_steel', seg=10)
    m.cyl(0.38, 0.9, at=(0, 0, 1.05), mat='pl_brass', seg=18)                               # the barrel
    for z in (0.7, 1.4):
        m.ring(0.385, 0.025, at=(0, 0, z), mat='pl_steel', seg=18, tseg=4)
    m.ball(0.24, at=(0, 0, 1.75), mat='pl_brass', seg=14)                                    # the head
    for x in (-0.08, 0.08):
        m.ball(0.04, at=(x, -0.2, 1.8), mat='glow_amber', seg=8)
    m.tube([(-0.16, -0.22, 1.66), (0.0, -0.24, 1.7), (0.16, -0.22, 1.66)], 0.022, mat='pl_dark', seg=5)   # moustache
    m.prism([(-0.08, -0.04), (0.08, -0.04), (0.08, 0.04), (-0.08, 0.04)], 0.03, at=(0, -0.36, 1.48), rot=(90, 0, 0), mat='pl_velvet')
    for s, z in ((-1, 1.35), (1, 1.35), (-1, 1.0), (1, 1.0)):
        m.tube([(s * 0.36, 0, z), (s * 0.52, -0.12, z - 0.12), (s * 0.4, -0.3, z - 0.2)], 0.04, mat='pl_steel', seg=6)
    m.cyl(0.06, 0.22, at=(0.4, -0.3, 1.3), mat='pl_silver', seg=10)
    return _done(m, 'Old Fashioned')


def drink_server():
    """Fizzy, the floating drink server: a blue glass globe of bubbling soda with a tray ring round it and a row of
    taps, hovering at shoulder height."""
    m = Mesh('pl_drink_server')
    m.ball(0.34, at=(0, 0, 1.3), mat='pl_sac', seg=16)
    m.ball(0.22, at=(0, 0, 1.28), mat='pl_neon_blue', seg=12)
    m.ring(0.46, 0.04, at=(0, 0, 1.1), mat='pl_silver', seg=20, tseg=5)
    m.cyl(0.46, 0.02, at=(0, 0, 1.08), mat='pl_silver', seg=20)
    for k in range(4):
        a = math.radians(-60 + k * 40)
        m.cyl(0.02, 0.12, at=(0.4 * math.sin(a), -0.4 * math.cos(a), 1.16), mat='pl_gilt', seg=6)
    m.cyl(0.08, 0.2, at=(0, 0, 0.9), r2=0.02, mat='pl_silver', seg=10)                     # its jet
    for k in range(5):
        m.ball(0.03, at=(0.1 - k * 0.05, -0.1, 1.5 + k * 0.05), mat='pl_cream', seg=6)
    return _done(m, 'Fizzy')


def pharmabot():
    """Doctor Happy, the pharmacy robot: a tall white cabinet of a body full of little drawers, a round screen face
    with a smile on it, a blue cross on the chest and long careful arms."""
    m = Mesh('pl_pharmabot')
    m.box((0.6, 0.45, 1.3), at=(0, 0, 0.75), mat='pl_cream', bevel=0.06)
    for i in range(3):
        for j in range(4):
            m.box((0.14, 0.02, 0.1), at=(-0.17 + i * 0.17, -0.23, 0.35 + j * 0.15), mat='pl_blue')
    m.box((0.2, 0.02, 0.06), at=(0, -0.235, 1.15), mat='pl_neon_blue')
    m.box((0.06, 0.02, 0.2), at=(0, -0.235, 1.15), mat='pl_neon_blue')
    m.cyl(0.06, 0.15, at=(0, 0, 1.47), mat='pl_steel', seg=8)
    m.cyl(0.24, 0.12, at=(0, 0, 1.72), rot=(90, 0, 0), mat='pl_cream', seg=20)            # the head, a round screen
    m.cyl(0.2, 0.02, at=(0, -0.065, 1.72), rot=(90, 0, 0), mat='screen', seg=20)
    m.tube([(-0.1, -0.08, 1.67), (0, -0.08, 1.62), (0.1, -0.08, 1.67)], 0.012, mat='pl_neon_blue', seg=4)
    for x in (-0.07, 0.07):
        m.ball(0.02, at=(x, -0.08, 1.77), mat='pl_neon_blue', seg=6)
    for s in (-1, 1):
        m.tube([(s * 0.32, 0, 1.3), (s * 0.4, -0.15, 1.0), (s * 0.25, -0.35, 0.95)], 0.035, mat='pl_steel', seg=6)
    return _done(m, 'Doctor Happy')


# ---------------------------------------------------------------- Floor Two
def visor(m, accent):
    """A dealer's green eyeshade and sleeve garters: the card dealers."""
    m.cyl(0.2, 0.05, at=(0, 0.0, 1.74), mat='pl_dark', seg=14)
    m.box((0.32, 0.16, 0.015), at=(0, -0.16, 1.72), rot=(-15, 0, 0), mat='pl_emerald')
    for s in (-1, 1):
        m.ring(0.05, 0.012, at=(s * 0.27, -0.05, 1.15), rot=(0, 90, 0), mat='pl_gilt', seg=10, tseg=3)


def cards(m, accent):
    """A fan of cards held up."""
    for k in range(4):
        m.box((0.07, 0.005, 0.1), at=(-0.03 + k * 0.02, -0.27, 1.02), rot=(10, 0, -20 + k * 13), mat='pl_ivory')


def pit_boss():
    """The pit boss: a broad black robot in a tailored shell, a gold tie pin, a green visor slot for eyes and arms
    folded over a barrel chest. He decides who goes on past the casino floor."""
    m = Mesh('pl_pit_boss')
    m.cyl(0.35, 0.1, at=(0, 0, 0.05), mat='pl_dark', seg=16)
    for x in (-0.16, 0.16):
        m.cyl(0.09, 0.75, at=(x, 0, 0.45), mat='pl_black', seg=10)
    m.box((0.75, 0.45, 0.8), at=(0, 0, 1.25), mat='pl_black', bevel=0.12)
    m.box((0.06, 0.02, 0.4), at=(0, -0.23, 1.3), mat='pl_emerald')
    m.ball(0.03, at=(0, -0.25, 1.35), mat='pl_gilt', seg=6)
    m.box((0.36, 0.34, 0.32), at=(0, 0, 1.85), mat='pl_black', bevel=0.08)
    m.box((0.28, 0.02, 0.05), at=(0, -0.175, 1.88), mat='pl_neon_green')
    for s in (-1, 1):
        m.tube([(s * 0.4, 0, 1.5), (s * 0.45, -0.18, 1.2), (-s * 0.15, -0.3, 1.15)], 0.07, mat='pl_black', seg=8)
    return _done(m, 'The Pit Boss')


def custodian():
    """The Erroneous Asset: a battered custodial robot, a dented box on treads, one eye lamp out, a mop arm and a
    bucket, the welfare office's stencil half scraped off its chest."""
    m = Mesh('pl_custodian')
    for x in (-0.25, 0.25):
        m.box((0.16, 0.7, 0.22), at=(x, 0, 0.12), mat='pl_dark', bevel=0.06)
    m.box((0.6, 0.5, 0.75), at=(0, 0, 0.65), mat='pl_gray', bevel=0.05)
    m.box((0.3, 0.02, 0.15), at=(0.05, -0.26, 0.75), mat='hazard')
    m.box((0.05, 0.02, 0.2), at=(-0.15, -0.26, 0.55), rot=(0, 30, 0), mat='pl_dark')              # a dent's crease
    m.box((0.4, 0.35, 0.3), at=(0, 0.02, 1.2), mat='pl_gray', bevel=0.06)
    m.ball(0.05, at=(-0.1, -0.18, 1.22), mat='glow_amber', seg=8)
    m.ball(0.05, at=(0.1, -0.18, 1.22), mat='pl_dark', seg=8)
    m.tube([(0.32, 0, 0.9), (0.45, -0.2, 0.7), (0.4, -0.35, 0.3), (0.35, -0.4, 0.05)], 0.03, mat='pl_steel', seg=6)
    m.box((0.3, 0.08, 0.06), at=(0.35, -0.42, 0.04), mat='pl_fabric')
    m.cyl(0.14, 0.25, at=(-0.45, -0.2, 0.13), r2=0.17, mat='pl_amber', seg=12)
    return _done(m, 'The Erroneous Asset')


PROPS = {
    'pl_lovelace': lambda: companion('pl_lovelace', 'Lieutenant Lovelace', 'pl_pink', 'pl_gilt', head=cap),
    'pl_duchess': lambda: companion('pl_duchess', 'Duchess', 'pl_silver', 'pl_black', face='pl_cream', head=tiara),
    'pl_honey': lambda: companion('pl_honey', 'Honey', 'pl_honey', 'pl_brass', head=bob),
    'pl_velvet9': lambda: companion('pl_velvet9', 'Velvet-9', 'pl_violet', 'pl_dark', head=glasses, held=book),
    'pl_absolutely': lambda: companion('pl_absolutely', 'Miss Absolutely', 'pl_coral', 'pl_pink', head=cracked),
    'pl_martini': lambda: companion('pl_martini', 'Dry Martini', 'pl_cream', 'pl_teal', held=placard),
    'pl_bartender': bartender, 'pl_drink_server': drink_server, 'pl_pharmabot': pharmabot,
    'pl_dealer': lambda: companion('pl_dealer', 'The Last Honest Dealer', 'pl_emerald', 'pl_gilt', head=visor, held=cards),
    'pl_pit_boss': pit_boss, 'pl_custodian': custodian,
}
