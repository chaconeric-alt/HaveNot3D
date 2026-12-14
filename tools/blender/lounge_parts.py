"""lounge_parts.py - what the lounge kit's pieces share (kit `lounge`, tag ln; Eric, 14 Dec: "more comfortable,
lounge-like high-tech furniture ... arranged to work together", from six concept pictures kept in docs/lounge/): the
materials each piece is made of, by its role, the colour schemes that dress them, and the shapes the curved, fluid
look is made from.

Every piece is made of the same few roles, so one scheme dresses a whole room: a sofa's shell, its seat and its throw
pillows, the wall panels' inlay, the rug, the strips of light and the metal trim all change together (a placement's
"scheme", SPEC 2.3; the kit's `schemes`, written by build_all.py from kit_schemes()).

  ln_shell    the sculpted hard body: a sofa's wrap, a pod chair's shell, a wall panel's face
  ln_frame    the dark mass under and behind it: plinths, pedestals, frames, consoles
  ln_seat     upholstery
  ln_cushion  throw pillows and a second upholstery: the scheme's pop
  ln_accent   painted and fabric insets: a wall panel's inlay, a lamp's body, a rug's band
  ln_trim     metal: rims, rods, legs, frames
  ln_glow     the strips of light, in the scheme's colour
  ln_top      table tops: glass, stone or wood
  ln_rug      the rug
The rest never change: ln_lamp (a lamp's warm shade), ln_screen (a display's blank, under its picture), ln_glass,
ln_leaf, ln_soil.

Shapes: sweep (a cross-section carried along a path, flat in the floor's plane: a curved sofa is its profile swept
round an arc), revolve (a cross-section turned part of the way round the up axis, its height falling off towards the
opening: a pod chair's shell), plate (a slab between two outlines, a frame round a window of any shape), and rbox (a
box rounded on every edge: cushions)."""
import math
import bmesh
from mathutils import Vector
from mz import T, R


from lounge_schemes import SCHEMES, HOUSE, ROLES, FINISH, rgb


def _role(S, role):
    """One role of a scheme as a material."""
    if role == 'trim':
        c, f = S['trim']
        metal, rough = FINISH[f]
        return dict(color=rgb(c), metal=metal, rough=rough)
    if role == 'glow':
        c = rgb(S['glow'])
        return dict(color=c, emit=c, energy=3.2, shader='glow')
    if role == 'top':
        c, rough = S['top']
        return dict(color=rgb(c), metal=0.15, rough=rough)
    rough = {'shell': 0.22, 'frame': 0.35, 'seat': 0.85, 'cushion': 0.9, 'accent': 0.6, 'rug': 1.0}[role]
    metal = {'shell': 0.1, 'frame': 0.3}.get(role, 0.0)
    return dict(color=rgb(S[role]), metal=metal, rough=rough)


def materials():
    """The kit's materials: the roles in the house scheme under their own names, every scheme's as ln_<scheme>_<role>,
    and the ones that never change."""
    out = {}
    for role in ROLES:
        out['ln_' + role] = _role(SCHEMES[HOUSE], role)
    for s, S in SCHEMES.items():
        for role in ROLES:
            out['ln_%s_%s' % (s, role)] = _role(S, role)
    out['ln_lamp'] = dict(color=rgb('#fff0d6'), emit=rgb('#ffe2b0'), energy=2.6, shader='glow', pulse=0.0)
    out['ln_screen'] = dict(color=rgb('#06080b'), metal=0.2, rough=0.15)
    out['ln_glass'] = dict(color=rgb('#a8d8e8'), shader='glass', alpha=0.25)
    out['ln_leaf'] = dict(color=rgb('#3d6e3f'), rough=0.7)
    out['ln_soil'] = dict(color=rgb('#2a2018'), rough=1.0)
    return out


def kit_schemes():
    """The kit's `schemes`: each maps the roles' own materials to that scheme's."""
    return {s: {'ln_' + role: 'ln_%s_%s' % (s, role) for role in ROLES} for s in SCHEMES}


# ------------------------------------------------------------------------------------------------------------ shapes
def _finish(m, faces, mat, smooth):
    """Faces made by hand: outward, in the material, smooth or flat."""
    bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    mi = m._mi(mat)
    for f in faces:
        f.material_index = mi
        f.smooth = smooth
    return faces


def sweep(m, prof, path, mat, smooth=True, closed=False, cap=True):
    """A cross-section carried along a path that lies flat on the floor. prof: [(u, v), ...] round the section, u
    outward (to the left of the way the path goes: the back of a sofa whose path runs left to right seen from the
    front) and v up; path: [(x, y), ...]. A closed path joins its ends (a ring); otherwise each end is capped."""
    pts = [Vector((p[0], p[1], 0.0)) for p in path]
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        if closed:
            d = pts[(i + 1) % n] - pts[(i - 1) % n]
        else:
            d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        d.normalize()
        out = Vector((-d.y, d.x, 0.0))
        rings.append([m.bm.verts.new(m.M @ (p + out * u + Vector((0, 0, v)))) for (u, v) in prof])
    faces = []
    k = len(prof)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(k):
            j = (i + 1) % k
            faces.append(m.bm.faces.new([a[i], a[j], b[j], b[i]]))
    _finish(m, faces, mat, smooth)
    if cap and not closed:
        ends = [m.bm.faces.new(list(reversed(rings[0]))), m.bm.faces.new(rings[-1])]
        _finish(m, ends, mat, False)
        faces += ends
        bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    return faces


def arc(r, a0, a1, n, c=(0.0, 0.0)):
    """Points on a circle round c, from angle a0 to a1 (degrees; 0 straight ahead of the piece, at -Y, and increasing
    towards +X: so an arc from -50 to 50 runs left to right across the front)."""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        out.append((c[0] + r * math.sin(a), c[1] - r * math.cos(a)))
    return out


def revolve(m, prof, a0, a1, seg, mat, low=None, smooth=True, cap=True):
    """A cross-section [(r, z), ...] (closed, round a thick wall) turned about the up axis from angle a0 to a1 (the
    angles of arc()). low(a) -> 0..1 scales the height above prof's lowest point as it goes round: a shell high at
    the back and low at its opening. A full turn (a1 - a0 = 360) joins up."""
    full = abs(a1 - a0) >= 359.9
    z0 = min(z for _, z in prof)
    rings = []
    steps = seg if full else seg + 1
    for i in range(steps):
        a = a0 + (a1 - a0) * i / seg
        s = 1.0 if low is None else low(a)
        ra = math.radians(a)
        ring = []
        for (r, z) in prof:
            zz = z0 + (z - z0) * s
            ring.append(m.bm.verts.new(m.M @ Vector((r * math.sin(ra), -r * math.cos(ra), zz))))
        rings.append(ring)
    k = len(prof)
    faces = []
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if full else [])
    for a, b in pairs:
        for i in range(k):
            j = (i + 1) % k
            faces.append(m.bm.faces.new([a[i], a[j], b[j], b[i]]))
    _finish(m, faces, mat, smooth)
    if cap and not full:
        ends = [m.bm.faces.new(list(reversed(rings[0]))), m.bm.faces.new(rings[-1])]
        _finish(m, ends, mat, False)
        bmesh.ops.recalc_face_normals(m.bm, faces=faces + ends)
    return faces


def lathe(m, prof, mat, seg=24, smooth=True):
    """mz's lathe, its faces turned outward whichever way the profile runs (a lamp's shade drawn top down)."""
    vs = m.lathe(prof, mat=mat, seg=seg, smooth=smooth)
    faces = list({f for v in vs for f in v.link_faces})
    bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    return vs


def polar(poly, n, c=(0.0, 0.0)):
    """n points on an outline (a polygon round c, star-shaped about it), where rays from c at even angles meet it: so
    two outlines sampled alike pair up point for point (plate)."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dy = math.cos(a), math.sin(a)
        best = None
        for j in range(len(poly)):
            p, q = poly[j], poly[(j + 1) % len(poly)]
            ex, ey = q[0] - p[0], q[1] - p[1]
            den = dx * ey - dy * ex
            if abs(den) < 1e-12:
                continue
            wx, wy = p[0] - c[0], p[1] - c[1]
            t = (wx * ey - wy * ex) / den
            s = (wx * dy - wy * dx) / den
            if t > 0 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t < best):
                best = t
        out.append((c[0] + dx * best, c[1] + dy * best))
    return out


def plate(m, outer, inner, y0, y1, mat, n=64, c=(0.0, 0.0), smooth=False):
    """A slab standing up in the wall's plane (x across, z up) between two outlines, from y0 (its face) back to y1: a
    window's surround, a frame round a picture, a wall panel's rim. outer and inner are polygons in (x, z) round c;
    inner=None makes a solid slab of outer."""
    o = polar(outer, n, c)
    faces = []
    if inner is None:
        fr = [m.bm.verts.new(m.M @ Vector((x, y0, z))) for (x, z) in o]
        bk = [m.bm.verts.new(m.M @ Vector((x, y1, z))) for (x, z) in o]
        faces.append(m.bm.faces.new(fr))
        faces.append(m.bm.faces.new(list(reversed(bk))))
        for i in range(n):
            j = (i + 1) % n
            faces.append(m.bm.faces.new([fr[i], fr[j], bk[j], bk[i]]))
        bmesh.ops.recalc_face_normals(m.bm, faces=faces)
        return _finish(m, faces, mat, smooth)
    q = polar(inner, n, c)
    of = [m.bm.verts.new(m.M @ Vector((x, y0, z))) for (x, z) in o]
    ob = [m.bm.verts.new(m.M @ Vector((x, y1, z))) for (x, z) in o]
    inf = [m.bm.verts.new(m.M @ Vector((x, y0, z))) for (x, z) in q]
    ib = [m.bm.verts.new(m.M @ Vector((x, y1, z))) for (x, z) in q]
    for i in range(n):
        j = (i + 1) % n
        faces.append(m.bm.faces.new([of[i], of[j], inf[j], inf[i]]))     # its face
        faces.append(m.bm.faces.new([ob[j], ob[i], ib[i], ib[j]]))       # its back
        faces.append(m.bm.faces.new([of[j], of[i], ob[i], ob[j]]))       # round the outside
        faces.append(m.bm.faces.new([inf[i], inf[j], ib[j], ib[i]]))     # round the opening
    bmesh.ops.recalc_face_normals(m.bm, faces=faces)
    return _finish(m, faces, mat, smooth)


def rbox(m, size, at=(0, 0, 0), rot=(0, 0, 0), mat='ln_seat', r=0.04, seg=2):
    """A box rounded on every edge: a cushion."""
    M = m.M @ T(*at) @ R(*rot)
    from mz import S
    vs = bmesh.ops.create_cube(m.bm, size=1.0, matrix=M @ S(*size))['verts']
    vs = m._bevel(vs, r, seg)
    return m._done(vs, mat, True)


def side(m, pts, x0, x1, mat, bevel=0.0):
    """A shape that reads from the side: the polygon pts, in (y, z) as seen from +X, carried from x0 across to x1 (a
    chair's side panel, a swoop of a leg)."""
    from mathutils import Matrix
    sx = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    m.push(T(x0, 0, 0) @ sx)
    vs = m.prism(pts, x1 - x0, mat=mat, bevel=bevel)
    m.pop()
    return vs


def pillow(m, at, face_deg, tilt=-14, size=0.44, mat='ln_cushion'):
    """A throw pillow: a soft square, set on its edge, facing face_deg (the angles of arc(): 0 faces the front), leaning
    back by tilt degrees."""
    return m.ball(size / 2, at=at, mat=mat, seg=12, scale=(1.0, 0.36, 0.9), rot=(tilt, 0, face_deg))


# --------------------------------------------------------------------------------------------------------- outlines
def soften(pts, r, n=3):
    """A polygon with every corner rounded off (cut back r along each edge, or less on a short one, and curved
    between): a cross-section a smooth sweep can shade without its corners going soft and lumpy."""
    out = []
    k = len(pts)
    for i in range(k):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % k])
        da, db = (a - p), (b - p)
        ra, rb = min(r, da.length * 0.45), min(r, db.length * 0.45)
        p0, p1 = p + da.normalized() * ra, p + db.normalized() * rb
        for j in range(n + 1):
            t = j / n
            q = p0 * (1 - t) ** 2 + p * 2 * t * (1 - t) + p1 * t * t
            out.append((q.x, q.y))
    return out


def curve(pts, n=6):
    """A smooth path through pts (Catmull-Rom, n steps between each two): the line of a chair's side."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n if i < len(p) - 3 else n + 1):
            t = k / n
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            q = 0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
            out.append(tuple(q))
    return out


def rounded_rect(w, h, r, n=6, c=(0.0, 0.0)):
    """A w x h rectangle with corners rounded to r, counter-clockwise, round c."""
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((c[0] + cx + r * math.cos(a), c[1] + cy + r * math.sin(a)))
    return pts


def arch(w, h, n=16, base=0.0):
    """A window's outline: straight sides w apart from base up to where a round top of w across springs, h tall in all,
    counter-clockwise."""
    rr = w / 2
    spring = base + h - rr
    pts = [(w / 2, base)]
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((rr * math.cos(a), spring + rr * math.sin(a)))
    pts.append((-w / 2, base))
    return pts


def vesica(w, h, n=16, c=(0.0, 0.0)):
    """A pointed oval (two arcs meeting top and bottom), w wide and h tall, counter-clockwise round c: the shape of the
    salon's windows and wall panels."""
    # each side is an arc through the top, the bottom and the widest point, its centre across on the other side
    a, b = w / 2, h / 2
    rr = (a * a + b * b) / (2 * a)
    top = math.atan2(b, rr - a)
    pts = []
    for i in range(n):                                  # the right side, bottom to top
        ang = -top + 2 * top * i / n
        pts.append((c[0] - (rr - a) + rr * math.cos(ang), c[1] + rr * math.sin(ang)))
    for i in range(n):                                  # the left side, top to bottom
        ang = math.pi - top + 2 * top * i / n
        pts.append((c[0] + (rr - a) + rr * math.cos(ang), c[1] + rr * math.sin(ang)))
    return pts


def ellipse(w, h, n=32, c=(0.0, 0.0)):
    return [(c[0] + w / 2 * math.cos(2 * math.pi * i / n), c[1] + h / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]


# --------------------------------------------------------------------------------------------------------- the meta
def P(m, name, solid=None, **meta):
    d = dict(type='prop', name=name, **meta)
    if solid:
        d['solid'] = list(solid)
    return dict(objects=[m.to_object()], meta=d)


def LAMP(at, color=(1.0, 0.82, 0.6), energy=0.7, rng=4.5):
    return dict(color=color, energy=energy, range=rng, at=at)
