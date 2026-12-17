"""eggbot_treads_parts.py - the simple Eggbot's mesh taken apart for its rig (adopt_eggbot_treads.py).

Eric's Tripo game asset (16 Dec, actors/source/eggbot_simple/) is one mesh of 26 loose parts: the egg, the eye, two
tread pods, six wheel hubs, three aerials, a utility belt and its tools, a box on the back. Its axes: the eye faces -Y,
+X is its left, +Z up, 1 unit tall (aerials included; the egg is 0.63). Here:
  - every loose part is sorted by where it is (parts): the eye, the pods and their plates, each hub, each aerial,
    the rest the hull;
  - the egg is cut across at CUT, inside the utility belt's band so the seam is hidden, its seam split, so all of it
    above (the eye, and the mount on its back with the box and the aerials) turns on its own like a turret without
    dragging the bottom half's faces with it (cut_egg); the belt and its tools stay with the hull, a turret ring;
  - each pod gets a belt of its own (belt): a band laid just outside the pod's own tread, all the way round its rounded
    triangle, as a mesh of its own, so the engine can roll a pattern along it (engine/shaders/tread.gdshader). Its UV
    runs along the belt in links (one link of the pattern to a unit), the right way round: along the top, toward the
    front; across it from 0 to 1.
"""
import bmesh, bpy, math
from mathutils import Vector

CUT = 0.18                         # where the egg is cut: inside the belt's band (0.149 to 0.235), below the back mount
AXIS_Y = -0.03                     # the egg's upright axis (x 0)
LINK = 0.028                       # roughly how long one link of the tread is (the pattern's repeat), model units
OUT = 0.0035                       # how far outside the pod's own tread the belt lies


def loose_parts(bm):
    """The mesh's loose parts: lists of BMVerts, largest first."""
    bm.verts.ensure_lookup_table()
    seen, parts = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, comp = [v], []
        seen.add(v.index)
        while stack:
            x = stack.pop()
            comp.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen:
                    seen.add(o.index)
                    stack.append(o)
        parts.append(comp)
    parts.sort(key=lambda c: -len(c))
    return parts


def _box(part):
    xs = [v.co.x for v in part]
    ys = [v.co.y for v in part]
    zs = [v.co.z for v in part]
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def sort_part(part, egg):
    """The bone a loose part follows wholly, or 'egg' (cut in two later), or 'mast_c' / 'mast_l' / 'mast_r' (an aerial,
    bent along its height later)."""
    if part is egg:
        return 'egg'
    (x0, x1), (y0, y1), (z0, z1) = _box(part)
    cx = (x0 + x1) / 2
    if y1 < -0.14 and z0 > 0.4:
        return 'turret'                                    # the eye
    if z1 > 0.75:
        return 'mast_c' if abs(cx) < 0.04 else ('mast_l' if cx > 0 else 'mast_r')
    if y0 > 0.15 and z1 > 0.3 and abs(cx) < 0.15:
        return 'turret'                                    # the box on the back, and its handle: on the turret's mount
    side = 'l' if cx > 0 else 'r'
    if abs(cx) > 0.3 and 0.08 < (y1 - y0) < 0.11 and 0.08 < (z1 - z0) < 0.11:
        return 'wheel_%s%d' % (side, wheel_of((y0 + y1) / 2, (z0 + z1) / 2))
    if abs(cx) > 0.25 or (abs(cx) > 0.2 and len(part) > 300):
        return 'pod_' + side                               # the pod and the plates on its face
    return 'root'


WHEELS = ((-0.101, 0.085), (0.1695, 0.085), (0.0395, 0.2505))      # front, rear, top: their middles (y, z)


def wheel_of(y, z):
    best = min(range(3), key=lambda i: (WHEELS[i][0] - y) ** 2 + (WHEELS[i][1] - z) ** 2)
    return best + 1


def cut_egg(bm, egg):
    """Cut the egg across at CUT and split the seam. Returns the egg's vertices above it (the turret's) and below.
    The egg's faces are marked before the cut (a face layer; the halves a cut face is split into keep the mark)."""
    mark = bm.faces.layers.int.get('egg') or bm.faces.layers.int.new('egg')
    eggv = set(egg)
    faces = [f for f in bm.faces if any(v in eggv for v in f.verts)]
    for f in faces:
        f[mark] = 1
    geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, CUT), plane_no=(0, 0, 1), dist=1e-5)
    seam = [e for e in bm.edges if all(abs(v.co.z - CUT) < 1e-4 for v in e.verts) and any(f[mark] for f in e.link_faces)]
    bmesh.ops.split_edges(bm, edges=seam)
    top, low = set(), set()
    for f in bm.faces:
        if f[mark]:
            (top if f.calc_center_median().z > CUT else low).update(f.verts)
    return top, low


# ---------------------------------------------------------------- the belts
def _hull(pts):
    """2D convex hull, counter-clockwise (in (y, z): along the top it runs toward -y, the front)."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _resample(poly, n):
    """n points evenly round a closed polygon, then smoothed: the belt's path."""
    segs = [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens)
    out = []
    for k in range(n):
        d = total * k / n
        for (a, b), l in zip(segs, lens):
            if d <= l or (a, b) == segs[-1]:
                t = d / l if l > 0 else 0
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                break
            d -= l
    for _ in range(3):                                   # round the corners a little, as a belt goes round a wheel
        out = [((out[i - 1][0] + 2 * out[i][0] + out[(i + 1) % n][0]) / 4, (out[i - 1][1] + 2 * out[i][1] + out[(i + 1) % n][1]) / 4) for i in range(n)]
    return out


def belt(pod, side, mat, n=96):
    """The belt round one pod (its loose part): returns (the object, the link length used, the belt's middle x)."""
    pts = [(v.co.y, v.co.z) for v in pod]
    hull = _hull(pts)
    path = _resample(hull, n)
    edge = [v for v in pod if _near_outline(v.co.y, v.co.z, hull, 0.008)]
    xs = [abs(v.co.x) for v in edge]
    x0, x1 = min(xs) - 0.002, max(xs) + 0.002
    sign = 1 if side == 'l' else -1
    nrm = []
    for i in range(n):                                   # outward normals of a counter-clockwise loop
        a, b = path[i - 1], path[(i + 1) % n]
        t = (b[0] - a[0], b[1] - a[1])
        l = math.hypot(*t) or 1.0
        nrm.append((t[1] / l, -t[0] / l))
    outer = [(p[0] + q[0] * OUT, p[1] + q[1] * OUT) for p, q in zip(path, nrm)]
    inner = [(p[0] - q[0] * 0.012, p[1] - q[1] * 0.012) for p, q in zip(path, nrm)]
    lengths = [0.0]
    for i in range(1, n + 1):
        lengths.append(lengths[-1] + math.dist(outer[i - 1], outer[i % n]))
    total = lengths[-1]
    links = max(1, round(total / LINK))
    link = total / links
    m = bpy.data.meshes.new('belt_' + side)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    rows = [(outer, x0, 0.0), (outer, x1, 1.0)]          # the face of the belt, across its width
    sides = [((inner, x0, -0.08), (outer, x0, 0.0)), ((outer, x1, 1.0), (inner, x1, 1.08))]      # its two edges
    for (pa, xa, va), (pb, xb, vb) in [tuple(rows)] + sides:
        for i in range(n):
            j = i + 1
            ji = j % n
            vs = [bm.verts.new((sign * xa, pa[i][0], pa[i][1])), bm.verts.new((sign * xa, pa[ji][0], pa[ji][1])),
                  bm.verts.new((sign * xb, pb[ji][0], pb[ji][1])), bm.verts.new((sign * xb, pb[i][0], pb[i][1]))]
            f = bm.faces.new(vs if sign > 0 else list(reversed(vs)))
            us = [(lengths[i] / link, va), (lengths[j] / link, va), (lengths[j] / link, vb), (lengths[i] / link, vb)]
            if sign < 0:
                us = list(reversed(us))
            for lp, u in zip(f.loops, us):
                lp[uv].uv = u
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(m)
    bm.free()
    m.materials.append(mat)
    ob = bpy.data.objects.new('belt_' + side, m)
    bpy.context.scene.collection.objects.link(ob)
    return ob, link, (x0 + x1) / 2


def _near_outline(y, z, hull, tol):
    for i in range(len(hull)):
        a, b = hull[i], hull[(i + 1) % len(hull)]
        ab = (b[0] - a[0], b[1] - a[1])
        l2 = ab[0] ** 2 + ab[1] ** 2 or 1e-9
        t = max(0.0, min(1.0, ((y - a[0]) * ab[0] + (z - a[1]) * ab[1]) / l2))
        if math.hypot(y - a[0] - ab[0] * t, z - a[1] - ab[1] * t) < tol:
            return True
    return False
