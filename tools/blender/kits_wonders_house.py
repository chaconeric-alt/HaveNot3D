"""kits_wonders_house.py - the Wonders kit's indoors: each house's great orb, its furniture, the theatre and its stage set,
the telescope, the kitchen they both came from, the caches, and the things to find (the two halves of a friendship
heart, letters, a rosette, a pie, a cup).

A piece stands on the floor centred on its cell and faces -Y, its back to +Y; one with mount "wall" has its back on the
wall at y = 0. An item stands round its own middle.
"""
import math
import random
from mz import Mesh, T, R, S
import kits_wonders as W
from kits_wonders_court import done, lamp


# ---------------------------------------------------------------- the orbs
def orb(house):
    """The heart of the house: a captive sun four metres across in turning gold hoops, or a captive moon, silver tides
    ringing it. Each was made a little bigger than the other."""
    p = W.PAL[house]
    q = 1.6                                      # (all of it, times this: a hall three storeys high round it)
    b = Mesh('base')
    b.push(S(q))
    b.lathe([(1.5, 0), (1.5, 0.25), (1.15, 0.4), (0.5, 0.7), (0.35, 1.3), (0.7, 1.7), (0.8, 1.8)], mat=p['metal'], seg=20)
    b.ring(1.35, 0.06, at=(0, 0, 0.3), mat=p['glow'], seg=28, tseg=5)
    core = Mesh('core')
    core.push(S(q))
    core.ball(1.35, mat=p['glow'], seg=24)
    if house == 'moon':
        for x, y, z, r in ((0.6, -1.1, 0.5, 0.3), (-0.5, -1.2, -0.3, 0.2), (0.9, 0.9, 0.3, 0.28), (-1.0, 0.6, 0.6, 0.25), (0.1, 1.2, -0.6, 0.3)):
            core.ball(r, at=(x, y, z), mat=p['wall2'], seg=9, scale=(0.8, 0.8, 0.8))
    objs = [b.to_object(), core.to_object(origin=(0, 0, 0))]
    objs[1].location = (0, 0, 3.6 * q)
    spin = {'core': 8}
    for k, (r, tilt, deg) in enumerate(((1.85, 62, 34), (2.15, -48, -22))):
        h = Mesh('hoop%d' % k)
        h.push(S(q) @ R(tilt, 0, k * 40))
        h.ring(r, 0.07, mat=p['metal'], seg=36, tseg=6)
        for j in range(4 if house == 'sun' else 8):
            a = 2 * math.pi * j / (4 if house == 'sun' else 8)
            h.ball(0.17 if house == 'sun' else 0.1, at=(r * math.cos(a), r * math.sin(a), 0), mat=p['wall2'] if house == 'sun' else 'wd_glow_star', seg=8)
        h.pop()
        o = h.to_object(origin=(0, 0, 0))
        o.location = (0, 0, 3.6 * q)
        o.name = 'hoop%d' % k
        spin['hoop%d' % k] = deg
        objs.append(o)
    objs[1].name = 'core'
    return dict(objects=objs, meta=dict(type='prop', name='The Captive Sun' if house == 'sun' else 'The Captive Moon', solid=(3.9, 8.0, 3.9),
                                        spin=spin, light=dict(at=(0, 0, 3.6 * q), energy=2.6, range=24, color=p['light'], pulse=0.1)))


# ---------------------------------------------------------------- what the houses kept
def armchair(house):
    """The chair on the balcony: the only worn thing in the house, its seat sat through, its arms rubbed pale, a rug left
    over the back. It faces the neighbour's."""
    p = W.PAL[house]
    m = Mesh('wd_armchair_' + house)
    m.box((0.9, 0.85, 0.3), at=(0, 0, 0.3), mat=p['cloth'], bevel=0.05)
    m.box((0.62, 0.62, 0.08), at=(0, -0.08, 0.43), mat='wd_oak2', bevel=0.03)
    m.box((0.95, 0.22, 1.0), at=(0, 0.38, 0.75), rot=(-8, 0, 0), mat=p['cloth'], bevel=0.07)
    for s in (-1, 1):
        m.box((0.18, 0.85, 0.32), at=(s * 0.45, 0, 0.55), mat=p['cloth'], bevel=0.05)
        m.box((0.13, 0.5, 0.02), at=(s * 0.45, -0.12, 0.715), mat='wd_paper')
        for y in (-0.34, 0.34):
            m.cyl(0.04, 0.16, at=(s * 0.36, y, 0.08), mat=p['metal'], seg=7)
    m.box((0.7, 0.05, 0.6), at=(0.05, 0.27, 1.0), rot=(-8, 6, 0), mat='wd_check')
    return done(m, 'Worn Armchair', (1.0, 1.0, 1.0))


def tea_table(house):
    """A small table by the chair: a pot, and two cups. One of them has never been used."""
    p = W.PAL[house]
    m = Mesh('wd_tea_table_' + house)
    m.cyl(0.36, 0.04, at=(0, 0, 0.62), mat=p['wood'], seg=18)
    m.cyl(0.04, 0.6, at=(0, 0, 0.3), mat=p['metal'], seg=8)
    m.cyl(0.2, 0.03, at=(0, 0, 0.02), mat=p['metal'], seg=14)
    m.ball(0.1, at=(0, 0.12, 0.74), mat='wd_porcelain', seg=10)
    m.tube([(0.08, 0.12, 0.72), (0.18, 0.12, 0.8)], 0.018, mat='wd_porcelain', seg=6)
    for s, mat in ((-1, 'wd_crust'), (1, 'wd_porcelain')):
        m.cyl(0.07, 0.01, at=(s * 0.17, -0.1, 0.646), mat='wd_porcelain', seg=12)
        m.cyl(0.035, 0.07, at=(s * 0.17, -0.1, 0.685), r2=0.05, mat='wd_porcelain', seg=12)
        m.cyl(0.044, 0.006, at=(s * 0.17, -0.1, 0.72), mat=mat, seg=10)
    return done(m, 'Tea For Two', (0.7, 0.8, 0.7))


def telescope():
    """The Observatory's telescope: eight metres of silver on a wheel, a stool screwed to its mount. It is not pointed at the
    sky: it is level, and points at the house across the way."""
    m = Mesh('wd_telescope')
    m.push(S(1.7))
    m.cyl(1.0, 0.2, at=(0, 0, 0.1), mat='wd_teal', seg=20)
    m.ring(1.0, 0.05, at=(0, 0, 0.2), mat='wd_silver', seg=24, tseg=5)
    for s in (-1, 1):
        m.tube([(s * 0.55, 0, 0.2), (s * 0.36, 0, 1.5)], 0.08, mat='wd_silver', seg=8)
    m.cyl(0.34, 2.6, at=(0, -0.9, 1.55), rot=(90, 0, 0), mat='wd_indigo', seg=16)
    m.cyl(0.24, 1.4, at=(0, 1.0, 1.55), rot=(90, 0, 0), mat='wd_silver', seg=14)
    m.cyl(0.1, 0.5, at=(0, 1.9, 1.55), rot=(90, 0, 0), mat='wd_silver', seg=10)
    for y in (-2.2, -0.9, 0.35):
        m.ring(0.35, 0.05, at=(0, y, 1.55), rot=(90, 0, 0), mat='wd_silver', seg=18, tseg=5)
    m.cyl(0.29, 0.02, at=(0, -2.21, 1.55), rot=(90, 0, 0), mat='wd_glow_moon', seg=16)
    m.cyl(0.2, 0.08, at=(0, 2.1, 0.85), mat='wd_velvet_moon', seg=12)
    m.cyl(0.04, 0.8, at=(0, 2.1, 0.4), mat='wd_silver', seg=7)
    return done(m, 'Telescope', (2.6, 3.2, 3.8), light=lamp((0, -4.1, 2.7), 0.8, 5, (0.5, 0.7, 1.0)))


def seat_row():
    """Three theatre seats in red and gilt, tipped up."""
    m = Mesh('wd_seat_row')
    for k in (-1, 0, 1):
        x = k * 0.8
        m.box((0.68, 0.14, 0.75), at=(x, 0.18, 0.85), rot=(-8, 0, 0), mat='wd_velvet_sun', bevel=0.05)
        m.box((0.62, 0.5, 0.1), at=(x, -0.06, 0.48), mat='wd_velvet_sun', bevel=0.03)
        m.cyl(0.2, 0.05, at=(x, 0.24, 1.24), rot=(82, 0, 0), mat='wd_gold', seg=12)
    for k in range(4):
        m.box((0.07, 0.55, 0.62), at=(-1.2 + k * 0.8, 0, 0.36), mat='wd_gold', bevel=0.02)
    return done(m, 'Theatre Seats', (2.5, 1.0, 0.7))


def seat_kept():
    """One seat in the middle of the front row, silver among the gold, a ribbon across its arms. Nobody has ever sat in it."""
    m = Mesh('wd_seat_kept')
    m.box((0.75, 0.15, 0.95), at=(0, 0.2, 0.98), rot=(-8, 0, 0), mat='wd_velvet_moon', bevel=0.05)
    m.box((0.68, 0.55, 0.12), at=(0, -0.06, 0.5), mat='wd_velvet_moon', bevel=0.03)
    for s in (-1, 1):
        m.box((0.08, 0.6, 0.72), at=(s * 0.42, 0, 0.38), mat='wd_silver', bevel=0.02)
    m.push(T(0.08, 0.16, 1.62))
    W.crescent(m, 0, 0, 0.17, 0, 'wd_glow_moon', full=0.45)
    m.pop()
    m.tube([(-0.42, -0.2, 0.78), (0, -0.28, 0.68), (0.42, -0.2, 0.78)], 0.025, mat='wd_check', seg=5)
    m.ball(0.07, at=(0, -0.3, 0.68), mat='wd_check', seg=7)
    return done(m, 'Reserved Seat', (0.9, 1.1, 0.7), light=lamp((0, -0.5, 1.4), 0.8, 3.5, (0.55, 0.72, 1.0)))


def stage_set():
    """The scenery: a painted kitchen, twice life size and rather flat. A duck-egg door with two keyholes, a window with a
    painted view of an apple tree, a table, two chairs. It has been acted in front of so often the paint has gone from
    one spot on the boards, in front of the left-hand chair."""
    m = Mesh('wd_stage_set')
    m.box((7.6, 0.08, 3.5), at=(0, 0, 1.75), mat='wd_plaster')
    m.box((7.6, 0.1, 1.05), at=(0, -0.01, 0.52), mat='wd_duck')
    m.box((1.5, 0.12, 2.6), at=(-2.6, -0.02, 1.3), mat='wd_oak')
    m.box((1.3, 0.14, 2.45), at=(-2.6, -0.03, 1.23), mat='wd_teal')
    for x, mat in ((-2.2, 'wd_gold'), (-2.05, 'wd_silver')):
        m.box((0.1, 0.16, 0.18), at=(x, -0.035, 1.25), mat=mat)
    m.box((1.9, 0.12, 1.5), at=(2.0, -0.02, 2.0), mat='wd_oak')
    m.box((1.7, 0.14, 1.3), at=(2.0, -0.03, 2.0), mat='wd_petal_w')
    m.box((0.12, 0.15, 0.6), at=(2.0, -0.035, 1.7), mat='wd_bark')
    m.cyl(0.45, 0.15, at=(2.0, -0.035, 2.2), rot=(90, 0, 0), mat='wd_blossom', seg=14)
    m.box((1.7, 0.16, 0.05), at=(2.0, -0.04, 2.0), mat='wd_oak')
    for s in (-1, 1):                                                                   # braces behind
        m.box((0.08, 1.0, 0.08), at=(s * 3, 0.5, 0.9), rot=(-55, 0, 0), mat='wd_oak2')
    return done(m, 'Painted Kitchen', (7.6, 3.5, 0.4), cells=[2, 1])


def lever():
    """The prompter's lever: brass, a red ball, its quadrant marked with a closed curtain and an open one."""
    m = Mesh('base')
    m.box((0.7, 0.5, 0.9), at=(0, 0, 0.45), mat='wd_honey', bevel=0.03)
    m.cyl(0.32, 0.12, at=(0, 0, 0.92), rot=(0, 90, 0), mat='wd_gold', seg=18)
    h = Mesh('handle')
    h.cyl(0.035, 0.9, at=(0, 0, 0.45), mat='wd_gold', seg=8)
    h.ball(0.1, at=(0, 0, 0.92), mat='wd_check', seg=10)
    objs = [m.to_object(), h.to_object(origin=(0, 0, 0))]
    objs[1].location = (0, 0, 0.95)
    objs[1].rotation_euler = (math.radians(35), 0, 0)
    objs[1].name = 'handle'
    return dict(objects=objs, meta=dict(type='prop', name='Curtain Lever', solid=(0.7, 1.2, 0.5), time=0.6,
                                        parts={'handle': dict(rot_axis=(1, 0, 0), rot_deg=-70)}))


def bed(house):
    """A bed the size of a room, canopied. Slept in on one side."""
    p = W.PAL[house]
    m = Mesh('wd_bed_' + house)
    m.box((2.8, 2.7, 0.4), at=(0, 0, 0.32), mat=p['wood'], bevel=0.04)
    m.box((2.6, 2.5, 0.28), at=(0, 0, 0.64), mat=p['cloth'], bevel=0.08)
    m.box((2.62, 0.9, 0.1), at=(0, 0.6, 0.78), mat='wd_white', bevel=0.03)
    for s in (-1, 1):
        m.box((0.9, 0.5, 0.2), at=(s * 0.65, 0.95, 0.9), mat='wd_white', bevel=0.08)
    m.box((0.9, 1.0, 0.03), at=(-0.65, 0.2, 0.795), mat='wd_paper')
    m.box((2.9, 0.15, 2.0), at=(0, 1.35, 1.1), mat=p['wall2'], bevel=0.05)
    for x in (-1.35, 1.35):
        for y in (-1.25, 1.3):
            m.cyl(0.06, 3.0, at=(x, y, 1.6), mat=p['metal'], seg=8)
    m.box((2.95, 2.8, 0.18), at=(0, 0.02, 3.1), mat=p['metal'], bevel=0.04)
    m.box((2.7, 2.55, 0.05), at=(0, 0.02, 3.0), mat=p['cloth'])
    return done(m, 'Enormous Bed', (2.9, 1.0, 2.8))


def valet(house):
    """A stand by the door, everything on it ready to go: a good coat brushed, a bow tie, polished shoes together under it, and
    a small parcel tied up in the other house's colour."""
    p = W.PAL[house]
    o = W.PAL['moon' if house == 'sun' else 'sun']
    m = Mesh('wd_valet_' + house)
    m.cyl(0.03, 1.5, at=(0, 0.1, 0.75), mat=p['metal'], seg=8)
    m.cyl(0.25, 0.04, at=(0, 0.1, 0.02), mat=p['metal'], seg=14)
    m.tube([(-0.27, 0.1, 1.38), (0, 0.1, 1.5), (0.27, 0.1, 1.38)], 0.03, mat=p['wood'], seg=6)
    m.box((0.6, 0.18, 0.75), at=(0, 0.1, 1.05), mat=p['cloth'], bevel=0.06)
    m.box((0.04, 0.02, 0.7), at=(0, 0.0, 1.05), mat=p['metal'])
    m.box((0.16, 0.05, 0.07), at=(0, -0.01, 1.4), mat=p['metal'], bevel=0.01)
    for s in (-1, 1):
        m.box((0.1, 0.28, 0.08), at=(s * 0.08, -0.25, 0.05), mat='wd_ink', bevel=0.03)
    m.box((0.5, 0.35, 0.5), at=(0.62, 0, 0.25), mat=p['wood'], bevel=0.02)
    m.box((0.28, 0.28, 0.22), at=(0.62, 0, 0.61), mat=o['metal'], bevel=0.01)
    for a in (0, 90):
        m.box((0.05, 0.29, 0.225), at=(0.62, 0, 0.612), rot=(0, 0, a), mat=o['cloth'])
    for s in (-1, 1):
        m.ball(0.06, at=(0.62 + s * 0.06, 0, 0.75), mat=o['cloth'], seg=7, scale=(1.3, 0.6, 0.8))
    return done(m, 'Dressed To Go Out', (1.3, 1.5, 0.6))


def awards():
    """The Sun house's awards, on the wall: rosettes and cups in tiers. They are all the same award."""
    m = Mesh('wd_awards')
    m.box((3.2, 0.06, 2.0), at=(0, -0.03, 2.0), mat='wd_honey', bevel=0.02)
    for j in range(3):
        m.box((3.1, 0.24, 0.05), at=(0, -0.14, 1.2 + j * 0.62), mat='wd_gold')
        for k in range(8):
            x = -1.35 + k * 0.385
            if (j + k) % 2:
                m.lathe([(0.07, 0), (0.03, 0.05), (0.03, 0.12), (0.1, 0.2), (0.12, 0.34)], at=(x, -0.14, 1.23 + j * 0.62), mat='wd_gold', seg=9)
            else:
                m.cyl(0.13, 0.03, at=(x, -0.09, 1.55 + j * 0.62), rot=(90, 0, 0), mat='wd_check', seg=10)
                m.cyl(0.07, 0.04, at=(x, -0.1, 1.55 + j * 0.62), rot=(90, 0, 0), mat='wd_petal_y', seg=8)
    return done(m, 'Best Garden, Every Year', (3.2, 3.1, 0.3), mount='wall')


def drafts():
    """A writing desk under a landslide of paper: more of it on the floor than on the desk, a pen standing in the ink."""
    m = Mesh('wd_drafts')
    m.box((1.7, 0.8, 0.07), at=(0, 0, 0.78), mat='wd_ebony', bevel=0.01)
    for x in (-0.7, 0.7):
        m.box((0.32, 0.7, 0.75), at=(x, 0, 0.38), mat='wd_ebony', bevel=0.02)
        m.box((0.2, 0.02, 0.03), at=(x, -0.36, 0.55), mat='wd_silver')
    rnd = random.Random(4)
    for k in range(6):
        m.box((0.24, 0.33, 0.05 + 0.03 * k), at=(-0.6 + k * 0.22, rnd.uniform(-0.1, 0.15), 0.84 + 0.015 * k), rot=(0, 0, rnd.uniform(-25, 25)), mat='wd_paper')
    m.cyl(0.05, 0.08, at=(0.68, -0.15, 0.86), mat='wd_ink', seg=10)
    m.tube([(0.68, -0.15, 0.9), (0.78, -0.12, 1.15)], 0.012, mat='wd_petal_w', seg=5)
    for k in range(34):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.75, 1.7)
        m.ball(rnd.uniform(0.06, 0.11), at=(r * math.cos(a), r * math.sin(a), 0.06), mat='wd_paper', seg=5)
    return done(m, 'Writing Desk', (1.7, 1.0, 0.8))


def paper_drift():
    m = Mesh('wd_paper_drift')
    rnd = random.Random(8)
    for k in range(46):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 1.0) ** 0.6 * 1.1
        m.ball(rnd.uniform(0.07, 0.13), at=(r * math.cos(a), r * math.sin(a), 0.06 + (1.1 - r) * rnd.uniform(0, 0.55)), mat='wd_paper', seg=5)
    return done(m, 'Drift of Crumpled Letters', (1.6, 0.35, 1.6))


# ---------------------------------------------------------------- the kitchen
def clock():
    """A round kitchen clock, stopped at two minutes to seven. (Every clock in both houses is this one, gilded.)"""
    m = Mesh('wd_clock')
    m.cyl(0.42, 0.08, at=(0, -0.04, 2.7), rot=(90, 0, 0), mat='wd_oak', seg=24)
    m.cyl(0.36, 0.02, at=(0, -0.09, 2.7), rot=(90, 0, 0), mat='wd_porcelain', seg=24)
    for k in range(12):
        a = math.pi * k / 6
        m.box((0.02, 0.01, 0.06), at=(0.31 * math.sin(a), -0.104, 2.7 + 0.31 * math.cos(a)), rot=(0, math.degrees(a), 0), mat='wd_ink')
    for deg, ln, w in ((209, 0.19, 0.03), (348, 0.28, 0.02)):
        a = math.radians(deg)
        m.box((w, 0.012, ln), at=(ln / 2 * math.sin(a), -0.11, 2.7 + ln / 2 * math.cos(a)), rot=(0, deg, 0), mat='wd_ink')
    return done(m, 'Stopped Clock', (0.9, 3.1, 0.12), mount='wall')


def table_for_two():
    """The table, laid for two on a checked cloth: two plates, one gold-rimmed and one silver, two glasses, a pie with two
    slices cut and not served, a candle burned right down. A place card at each."""
    m = Mesh('wd_table_two')
    m.cyl(0.85, 0.05, at=(0, 0, 0.75), mat='wd_oak', seg=22)
    m.cyl(0.9, 0.015, at=(0, 0, 0.785), mat='wd_check', seg=22)
    m.cyl(0.62, 0.012, at=(0, 0, 0.796), mat='wd_white', seg=22)
    m.cyl(0.07, 0.72, at=(0, 0, 0.37), mat='wd_oak2', seg=10)
    for k in range(3):
        a = 2 * math.pi * k / 3
        m.tube([(0, 0, 0.25), (0.45 * math.cos(a), 0.45 * math.sin(a), 0.03)], 0.045, mat='wd_oak2', seg=6)
    for s, mat in ((-1, 'wd_gold'), (1, 'wd_silver')):
        m.cyl(0.16, 0.015, at=(s * 0.58, 0, 0.812), mat=mat, seg=18)
        m.cyl(0.14, 0.02, at=(s * 0.58, 0, 0.816), mat='wd_porcelain', seg=18)
        m.lathe([(0.04, 0), (0.008, 0.02), (0.008, 0.09), (0.045, 0.13), (0.04, 0.22)], at=(s * 0.45, 0.28, 0.805), mat='glass', seg=10)
        m.box((0.02, 0.2, 0.01), at=(s * 0.58, -0.22, 0.81), rot=(0, 0, 90), mat='wd_silver')
        m.box((0.015, 0.12, 0.08), at=(s * 0.37, -0.12, 0.84), rot=(0, s * 14, 0), mat='wd_paper')
    m.cyl(0.2, 0.05, at=(0, 0.12, 0.825), r2=0.23, mat='wd_porcelain', seg=18)
    m.cyl(0.21, 0.04, at=(0, 0.12, 0.86), mat='wd_crust', seg=18)
    for a in (70, 110):
        m.prism([(0, 0), (0.24, -0.09), (0.24, 0.09)], 0.045, at=(0, 0.12, 0.87), rot=(0, 0, a - 180), mat='wd_blossom')
    m.cyl(0.07, 0.02, at=(0, -0.22, 0.81), mat='wd_porcelain', seg=12)
    m.cyl(0.03, 0.03, at=(0, -0.22, 0.83), mat='wd_petal_w', seg=8)
    return done(m, 'A Table Laid For Two', (1.6, 0.9, 1.6))


def kitchen_chair(house):
    p = W.PAL[house]
    m = Mesh('wd_kitchen_chair_' + house)
    m.box((0.46, 0.44, 0.05), at=(0, 0, 0.46), mat='wd_oak', bevel=0.01)
    m.cyl(0.2, 0.06, at=(0, 0, 0.51), mat=p['cloth'], seg=12)
    for x in (-0.19, 0.19):
        for y in (-0.18, 0.18):
            m.cyl(0.022, 0.46, at=(x, y, 0.23), mat='wd_oak2', seg=6)
        m.cyl(0.022, 0.55, at=(x, 0.2, 0.74), mat='wd_oak2', seg=6)
    for k in range(3):
        m.box((0.38, 0.025, 0.07), at=(0, 0.2, 0.68 + k * 0.14), mat='wd_oak')
    return done(m, 'Kitchen Chair', (0.5, 1.0, 0.5))


def range_stove():
    """The range: black iron, a kettle on it, two aprons on the rail, a window's worth of copper pans over."""
    m = Mesh('wd_range')
    m.box((1.7, 0.75, 0.9), at=(0, 0, 0.45), mat='wd_iron', bevel=0.03)
    for x in (-0.42, 0.42):
        m.box((0.68, 0.04, 0.5), at=(x, -0.38, 0.45), mat='wd_ink', bevel=0.02)
        m.box((0.3, 0.02, 0.12), at=(x, -0.405, 0.5), mat='wd_flame')
    m.cyl(0.025, 1.6, at=(0, -0.45, 0.82), rot=(0, 90, 0), mat='wd_pale', seg=8)
    for x, mat in ((-0.55, 'wd_apricot'), (0.55, 'wd_lilac')):
        m.box((0.36, 0.03, 0.55), at=(x, -0.47, 0.55), mat=mat, bevel=0.01)
    m.ball(0.17, at=(0.4, 0.05, 1.02), mat='wd_duck', seg=12, scale=(1, 1, 0.8))
    m.tube([(0.24, 0.05, 1.12), (0.4, 0.05, 1.32), (0.56, 0.05, 1.12)], 0.015, mat='wd_oak', seg=5)
    m.cyl(0.13, 2.9, at=(-0.55, 0.2, 2.35), mat='wd_iron', seg=10)
    for k in range(4):
        m.cyl(0.13 - 0.015 * k, 0.09, at=(0.0 + k * 0.28, 0.25, 1.95), rot=(90, 0, 0), mat='wd_crust', seg=12)
    return done(m, 'Kitchen Range', (1.7, 1.2, 0.85), light=lamp((0, -0.8, 0.6), 1.0, 4, (1.0, 0.6, 0.3)))


# ---------------------------------------------------------------- caches
def chest(house):
    """A blanket chest in the house's colours, its lid hinged at the back: where the houses keep what they keep."""
    p = W.PAL[house]
    m = Mesh('base')
    m.box((1.3, 0.75, 0.6), at=(0, 0, 0.36), mat=p['dado'], bevel=0.03)
    for x in (-0.45, 0.45):
        m.box((0.1, 0.79, 0.62), at=(x, 0, 0.36), mat=p['metal'])
        for y in (-0.28, 0.28):
            m.ball(0.08, at=(x, y, 0.06), mat=p['metal'], seg=7)
    m.box((1.1, 0.6, 0.02), at=(0, 0, 0.66), mat=p['cloth'])
    lid = Mesh('lid')
    lid.cyl(0.38, 1.3, at=(0, 0, 0.68), rot=(0, 90, 0), mat=p['dado'], seg=16)
    for x in (-0.45, 0.45):
        lid.cyl(0.4, 0.1, at=(x, 0, 0.68), rot=(0, 90, 0), mat=p['metal'], seg=16)
    lid.box((0.2, 0.06, 0.24), at=(0, -0.39, 0.72), mat=p['glow'], bevel=0.02)
    return dict(objects=[m.to_object(), lid.to_object(origin=(0, 0.36, 0.68))],
                meta=dict(type='prop', name='Blanket Chest', solid=(1.35, 1.05, 0.85), time=0.5, parts={'lid': dict(rot_axis=(1, 0, 0), rot_deg=-95)}))


# ---------------------------------------------------------------- things to find
def item(m):
    return dict(objects=[m.to_object()], meta=dict(type='item'))


def heart_half(house):
    """Half of a friendship heart on a broken-off chain, its edge a zigzag that fits only the other: gold, stamped BE FRI, or
    silver, ST ENDS (the letters as bars, too small to read: the item's name says them)."""
    p = W.PAL[house]
    s = -1 if house == 'sun' else 1
    m = Mesh('item_wd_heart_' + house)
    edge = [(0, -0.2), (0.035, -0.12), (-0.035, -0.05), (0.035, 0.02), (-0.035, 0.09)]
    curve = [(0.05, 0.15), (0.12, 0.19), (0.19, 0.15), (0.215, 0.07), (0.17, -0.03), (0.08, -0.13)]
    pts = [(x * s, z) for x, z in curve][::-1] + [(x, z) for x, z in edge]
    if s > 0:
        pts = pts[::1]
    m.prism(pts, 0.04, at=(0, 0.02, 0), rot=(90, 0, 0), mat=p['metal'])
    for k in range(3 if house == 'sun' else 4):
        m.box((0.022, 0.05, 0.05), at=(s * (0.06 + k * 0.035), 0, 0.03 - k * 0.004), mat='wd_ink')
    m.ring(0.03, 0.008, at=(s * 0.12, 0, 0.215), rot=(90, 0, 0), mat=p['metal'], seg=12, tseg=5)
    for k in range(5):
        m.ring(0.016, 0.005, at=(s * (0.12 + 0.02 * k), 0, 0.25 + k * 0.024), rot=(90, 0, 50 * k), mat=p['metal'], seg=8, tseg=4)
    return item(m)


def letter():
    m = Mesh('item_wd_letter')
    m.box((0.3, 0.012, 0.2), at=(0, 0, 0), mat='wd_paper')
    m.prism([(-0.15, 0.1), (0, -0.015), (0.15, 0.1)], 0.012, at=(0, -0.005, 0), rot=(90, 0, 0), mat='wd_petal_w')
    m.cyl(0.03, 0.012, at=(0, -0.02, 0.0), rot=(90, 0, 0), mat='wd_silver', seg=10)
    return item(m)


def rosette():
    m = Mesh('item_wd_rosette')
    for k in range(12):
        a = math.pi * k / 6
        m.ball(0.045, at=(0.1 * math.cos(a), 0, 0.05 + 0.1 * math.sin(a)), mat='wd_check', seg=6, scale=(1, 0.4, 1))
    m.cyl(0.075, 0.03, at=(0, -0.015, 0.05), rot=(90, 0, 0), mat='wd_gold', seg=14)
    for s in (-1, 1):
        m.box((0.05, 0.01, 0.18), at=(s * 0.04, 0.01, -0.12), rot=(0, s * -14, 0), mat='wd_check')
    return item(m)


def pie():
    m = Mesh('item_wd_pie')
    m.cyl(0.13, 0.06, at=(0, 0, -0.02), r2=0.17, mat='wd_porcelain', seg=16)
    m.cyl(0.155, 0.03, at=(0, 0, 0.025), mat='wd_crust', seg=16)
    for a in (0, 90):
        for x in (-0.07, 0, 0.07):
            m.push(R(0, 0, a))
            m.box((0.025, 0.27, 0.012), at=(x, 0, 0.045), mat='wd_apricot')
            m.pop()
    return item(m)


def cup():
    m = Mesh('item_wd_cup')
    m.cyl(0.12, 0.015, at=(0, 0, -0.07), mat='wd_porcelain', seg=16)
    m.lathe([(0.04, -0.06), (0.07, -0.02), (0.085, 0.06), (0.075, 0.06), (0.05, -0.02)], mat='wd_porcelain', seg=14)
    m.ring(0.035, 0.01, at=(0.1, 0, 0.01), rot=(90, 0, 0), mat='wd_gold', seg=12, tseg=5)
    m.ring(0.081, 0.006, at=(0, 0, 0.055), mat='wd_silver', seg=16, tseg=4)
    return item(m)


PROPS = {'wd_telescope': telescope, 'wd_seat_row': seat_row, 'wd_seat_kept': seat_kept, 'wd_stage_set': stage_set, 'wd_lever': lever,
         'wd_awards': awards, 'wd_drafts': drafts, 'wd_paper_drift': paper_drift, 'wd_clock': clock, 'wd_table_two': table_for_two,
         'wd_range': range_stove, 'item_wd_letter': letter, 'item_wd_rosette': rosette, 'item_wd_pie': pie, 'item_wd_cup': cup}
for _h in ('sun', 'moon'):
    PROPS.update({'wd_orb_' + _h: lambda h=_h: orb(h), 'wd_armchair_' + _h: lambda h=_h: armchair(h), 'wd_tea_table_' + _h: lambda h=_h: tea_table(h),
                  'wd_bed_' + _h: lambda h=_h: bed(h), 'wd_valet_' + _h: lambda h=_h: valet(h), 'wd_chest_' + _h: lambda h=_h: chest(h),
                  'wd_kitchen_chair_' + _h: lambda h=_h: kitchen_chair(h), 'item_wd_heart_' + _h: lambda h=_h: heart_half(h)})
