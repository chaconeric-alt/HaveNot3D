"""adopt_eggbots.py - the Eggbot's kinds in Concourse B (the design doc's tab "4-5 Landing Zone 2 and Concourse B: area
spec", section 14), each the Tripo Eggbot (adopt_eggbot.py: its source, its bones, its clips) thinned further, its
colour map recoloured and made smaller, and parts of its own added on its bones:
  - the Overseer (rt_overseer.glb): crimson plates, a black visor band round its eye with a red slit lit in it, a ray
    emitter on its crown; and two clips of its own, `ray` (it braces and the emitter tips down at you) and `slam`;
  - the Princess (rt_egg_princess.glb): pink plates, a gold tiara, gems set round her middle; and `preen`;
  - the Decanted (rt_decanted.glb): the white shell cracked across the front, an old robot's thin arms pushed out
    through the seam, its eye turned blue and a blue streak of light weeping down from it.
    python3 adopt_eggbots.py [overseer|princess|decanted ...] [preview]
The parts wear the Robotorium kit's materials (their defs say "kit": "robotorium"); the egg keeps its own map, which
the kit does not know. Each kind is thinned to 10% of the source (about 5,500 triangles: the Overseer is seen at three
times a man's height, the others among a crowd) and its maps to 1,024 px; the normal map is left off.
"""
import math
import os
import sys
import bpy
import numpy as np
from PIL import Image
from mz import Mesh, T, R
import adopt
import adopt_eggbot as E
from actors_robotorium_b import mats

ROOT = E.ROOT
Z3 = (0, 0, 0)
EYE = (0.0, -0.222, 0.465)                          # the middle of its yellow eye (measured from the colour map)


class Shell:
    """The egg's skin as the adopted mesh has it, measured once, so parts sit on it: how far out it is at a height and
    a bearing (0 degrees is +X, -90 the front), and where its front is at x across and z up."""

    def __init__(self, a):
        m = a.meshes[0]
        mw = m.matrix_world
        self.p = np.array([tuple(mw @ v.co) for v in m.data.vertices])

    def r(self, z, deg, dz=0.025):
        s = self.p[np.abs(self.p[:, 2] - z) < dz]
        ang = np.degrees(np.arctan2(s[:, 1], s[:, 0]))
        k = np.hypot(s[:, 0], s[:, 1])[np.abs((ang - deg + 180) % 360 - 180) < 9]
        return float(k.max()) if len(k) else 0.15

    def at(self, deg, z, out=0.0):
        r = self.r(z, deg) + out
        return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), z)

    def front(self, x, z, out=0.0):
        s = self.p[(np.abs(self.p[:, 0] - x) < 0.015) & (np.abs(self.p[:, 2] - z) < 0.015) & (self.p[:, 1] < 0)]
        return (x, (float(s[:, 1].min()) if len(s) else -0.2) - out, z)


def band(m, sh, z, h, out, mat, back=0.26):
    """A band round the egg at height z, h tall, `out` proud of its skin all round (kept under `back` behind, where the
    aerials' mount stands out)."""
    n = 24
    pts = []
    for k in range(n):
        deg = -180 + 360.0 * k / n
        r = min(sh.r(z, deg) + out, back) if 30 < deg < 150 else sh.r(z, deg) + out
        pts.append((r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))))
    for k in range(n):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % n]
        m.panel([(x0, y0, z - h / 2), (x0, y0, z + h / 2), (x1, y1, z + h / 2), (x1, y1, z - h / 2)][::-1], 0.012, mat=mat)


def bind(a, m):
    """The parts in m (each on one of the Eggbot's bones, m.bone) made a mesh that the adopted skeleton moves."""
    ob = m.to_object()
    ob.parent = a.ob
    ob.matrix_parent_inverse = a.ob.matrix_world.inverted()
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = a.ob
    a.meshes.append(ob)


def no_normal_map(a):
    """The normal map is left off: at 1,024 px and this size it adds nothing a player would see."""
    for mat in a.meshes[0].data.materials:
        nt = mat.node_tree
        for n in list(nt.nodes):
            if n.type == 'NORMAL_MAP':
                for link in n.inputs['Color'].links:
                    nt.nodes.remove(link.from_node)
                nt.nodes.remove(n)


def recolour(plates, eye=None):
    """A change for adopt.plain_jpegs: every map to 1,024 px; on the colour map, the off-white plates in `plates`
    (keeping their shading) and the yellow eye in `eye`."""
    def change(pic, name):
        pic = pic.resize((1024, 1024), Image.LANCZOS)
        if 'basecolor' not in name:
            return pic
        a = np.asarray(pic).astype(np.float32) / 255.0
        hi, lo = a.max(2), a.min(2)
        sat = (hi - lo) / (hi + 1e-4)
        lum = a.mean(2, keepdims=True)
        if plates is not None:
            w = (np.clip((hi - 0.45) / 0.25, 0, 1) * np.clip((0.28 - sat) / 0.14, 0, 1))[..., None]
            a = a * (1 - w) + np.clip(lum * np.array(plates) * 1.3, 0, 1) * w
        if eye is not None:
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            w = (np.clip((r - 0.55) / 0.2, 0, 1) * np.clip((g - 0.45) / 0.2, 0, 1) * np.clip((0.4 - b) / 0.2, 0, 1))[..., None]
            a = a * (1 - w) + np.clip(lum * np.array(eye) * 1.6, 0, 1) * w
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return change


# ---------------------------------------------------------------- the Overseer
def overseer(a):
    sh = Shell(a)
    m = Mesh('overseer_parts')
    m.bone = 'belly'
    band(m, sh, EYE[2], 0.1, 0.014, 'rt_lacquer')                                       # the visor band, over the eye
    x, y, z = sh.front(0, EYE[2], 0.02)
    m.box((0.15, 0.01, 0.022), at=(x, y, z), mat='glow_red')                            # its slit, lit
    m.bone = 'crown'
    x, y, z = 0.0, -0.02, 0.61
    m.cyl(0.045, 0.04, at=(x, y, z), mat='rt_lacquer', seg=10)                          # the ray emitter
    m.cyl(0.016, 0.12, at=(x, y - 0.05, z + 0.04), rot=(60, 0, 0), mat='trim', seg=8)
    m.ball(0.024, at=(x, y - 0.1, z + 0.07), mat='glow_red', seg=8)
    for s in (-1, 1):
        m.box((0.012, 0.05, 0.03), at=(x + s * 0.035, y - 0.02, z + 0.02), rot=(60, 0, 0), mat='rt_red')
    bind(a, m)
    E.give_clips(a)
    a.clip('ray', 1.2, {'crown': [(0, Z3), (0.4, (0, 12, 0)), (0.6, (0, 14, 0)), (0.9, (0, 9, 0)), (1.2, Z3)],
                        'belly': [(0, Z3), (0.4, (0, -6, 0)), (0.6, (0, 3, 0)), (1.2, Z3)],
                        'base': [(0, Z3, Z3), (0.6, Z3, (0.02, 0, 0)), (1.2, Z3, Z3)]})
    a.clip('slam', 0.9, {'base': [(0, Z3, Z3), (0.3, Z3, (0, 0, 0.12)), (0.42, Z3, (0, 0, -0.01)), (0.5, Z3, (0, 0, 0.01)), (0.9, Z3, Z3)],
                         'belly': [(0, Z3), (0.3, (0, -8, 0)), (0.42, (0, 12, 0)), (0.6, (0, -3, 0)), (0.9, Z3)],
                         'crown': [(0, Z3), (0.42, (0, 8, 0)), (0.9, Z3)]})
    return (0.62, 0.05, 0.06), (1.0, 0.12, 0.06)


# ---------------------------------------------------------------- the Princess
def princess(a):
    sh = Shell(a)
    m = Mesh('princess_parts')
    m.bone = 'crown'
    m.push(T(0, -0.005, 0.585) @ R(-10, 0, 0))
    m.ring(0.078, 0.008, mat='gold', seg=14, tseg=4)                                   # the tiara
    for k in range(7):
        ang = math.radians(-90 + (k - 3) * 25)
        h = 0.06 if k == 3 else 0.035
        m.cyl(0.012, h, at=(0.078 * math.cos(ang), 0.078 * math.sin(ang), h / 2), r2=0.002, mat='gold', seg=4)
    m.ball(0.02, at=(0, -0.078, 0.07), mat='rt_glow_pk', seg=8)
    m.pop()
    m.bone = 'belly'
    for k in range(7):                                                                 # the gems round her middle
        deg = -150 + 20 * k
        px, py, pz = sh.at(deg, 0.4, 0.006)
        m.ring(0.018, 0.005, at=(px, py, pz), rot=(90, 0, deg + 90), mat='gold', seg=8, tseg=3)
        m.ball(0.015, at=sh.at(deg, 0.4, 0.014), mat=('rt_glow_pk', 'glow_cyan', 'rt_glow_pk', 'gold')[k % 4], seg=6)
    bind(a, m)
    E.give_clips(a)
    a.clip('preen', 2.0, {'crown': [(0, Z3), (0.5, (14, 0, 18)), (1.0, (-10, 0, -14)), (1.5, (8, 0, 10)), (2.0, Z3)],
                          'belly': [(0, Z3), (0.5, (0, 0, -10)), (1.0, (0, 0, 12)), (2.0, Z3)]})
    return (1.0, 0.42, 0.72), None


# ---------------------------------------------------------------- the Decanted
def decanted(a):
    sh = Shell(a)
    m = Mesh('decanted_parts')
    for i, (x0, z0, x1, z1) in enumerate(((-0.1, 0.57, -0.07, 0.54), (-0.07, 0.54, -0.09, 0.5), (-0.09, 0.5, -0.07, 0.44),
                                          (-0.07, 0.44, 0.0, 0.4), (0.0, 0.4, 0.08, 0.38), (-0.07, 0.54, 0.01, 0.57))):
        m.bone = 'crown' if z0 > 0.56 else 'belly'                                      # the crack across its front
        p0, p1 = sh.front(x0, z0, 0.004), sh.front(x1, z1, 0.004)
        mid = tuple((u + v) / 2 for u, v in zip(p0, p1))
        L = math.dist(p0, p1)
        m.box((L, 0.008, 0.012), at=mid, rot=(0, -math.degrees(math.atan2(z1 - z0, x1 - x0)), 0), mat='rt_lacquer')
    m.bone = 'belly'
    x, y, z = sh.front(0.035, 0.39, 0.006)
    m.box((0.012, 0.008, 0.06), at=(x, y, z), rot=(0, -8, 0), mat='glow_cyan')          # the light, weeping
    for s in (-1, 1):                                                                  # an old robot's arms, out of the seam
        n = 'limb_%s' % ('l' if s > 0 else 'r')
        sh, el, ha = (s * 0.16, -0.12, 0.36), (s * 0.3, -0.2, 0.3), (s * 0.24, -0.34, 0.06)
        a.split_off(n, 'belly', lambda p: False, sh, ha)
        m.bone = n
        m.tube([sh, el, ha], 0.011, mat='rt_steel', seg=5)
        m.ball(0.018, at=el, mat='trim', seg=6)
        for k in (-1, 0, 1):
            m.tube([ha, (ha[0] + k * 0.025, ha[1] - 0.04, ha[2] - 0.03)], 0.005, mat='trim', seg=4)
    bind(a, m)
    # (the skeleton's own axes: +X is toward the eye, +Y the egg's left; a turn about Y swings an arm back and forth)
    limbs = lambda amp, rate, lean: (lambda L: {'limb_l': E.cyc(L, 8, lambda p: (6 * E.sn(p * rate, 0.2), lean + amp * E.sn(p * rate), 0)),
                                                'limb_r': E.cyc(L, 8, lambda p: (-6 * E.sn(p * rate, 0.3), lean + amp * E.sn(p * rate, 0.5), 0))})
    jab = lambda L: {'limb_l': [(0, Z3), (0.3, (0, 35, 0)), (0.42, (0, -40, 0)), (L, Z3)],
                     'limb_r': [(0, Z3), (0.32, (0, 30, 0)), (0.45, (0, -35, 0)), (L, Z3)]}
    limp = lambda L: {'limb_l': [(0, Z3), (L, (40, 30, 0))], 'limb_r': [(0, Z3), (L, (-45, 25, 0))]}
    E.give_clips(a, {'idle-loop': limbs(8, 2, 0), 'walk-loop': limbs(25, 1, -10), 'watch-loop': limbs(4, 3, 5),
                     'attack': jab, 'die': limp, 'hurt': limbs(20, 1, 0), 'startle': limbs(30, 1, -20)})
    return None, (0.3, 0.62, 1.0)


KINDS = {'overseer': ('rt_overseer', overseer), 'princess': ('rt_egg_princess', princess), 'decanted': ('rt_decanted', decanted)}


def make(kind, look=False):
    out, fn = KINDS[kind]
    mats()
    a = E.adopted(0.1)
    no_normal_map(a)
    plates, eye = fn(a)
    if look:
        os.makedirs('/tmp/look', exist_ok=True)
        for nm, t in (('idle-loop', 0.5), ('walk-loop', 0.12), ('attack', 0.4), ('die', 1.3)) + tuple((c, 0.4) for c in ('ray', 'slam', 'preen') if c in a.names):
            a.preview('/tmp/look/%s_%s.png' % (out, nm.replace('-loop', '')), nm, t, (0.9, -1.9, 1.0), (0, 0, 0.45), res=(320, 320))
    path = os.path.join(ROOT, 'actors', out + '.glb')
    a.export(path)
    adopt.plain_jpegs(path, change=recolour(plates, eye), named=True)
    print('adopted %s: %d triangles, clips %s' % (out, sum(len(p.vertices) - 2 for o in a.meshes for p in o.data.polygons), a.names))


if __name__ == '__main__':
    args = sys.argv[1:]
    for k in [k for k in args if k in KINDS] or list(KINDS):
        make(k, 'preview' in args)
