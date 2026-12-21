"""look_actors.py - pictures of a code-built actor in the poses of its clips, to check a model without the game.
    python3 look_actors.py rt_enforcer                    idle, walk, attack and die at their middles
    python3 look_actors.py rt_enforcer baton:0.25 die:1.2 those moments
Writes /tmp/look/<actor>.png: the poses side by side, seen from the front three-quarters, framed on the model's size.
The actor is built as build_all.py builds it (its module registered in actors.ACTORS) and is not written out."""
import math
import os
import sys
import bpy
from mathutils import Vector, Quaternion
import mz
import importlib
import actors

OUT = '/tmp/look'
for mod, table in (('actors2', 'ACTORS2'), ('actors_robotorium', 'ACTORS_ROBOTORIUM'), ('actors_robotorium_b', 'ACTORS_ROBOTORIUM_B'),
                   ('actors_robotorium_folk', 'ACTORS_ROBOTORIUM_FOLK'), ('actors_robotorium_eggs', 'ACTORS_ROBOTORIUM_EGGS'),
                   ('actors_robotorium_gallery', 'ACTORS_ROBOTORIUM_GALLERY'), ('actors_wonders', 'ACTORS_WONDERS')):
    try:
        actors.ACTORS.update(getattr(importlib.import_module(mod), table))
    except ImportError as e:                         # (a module not written yet)
        print('skipped', mod, e)


def pose(arm, clip, t):
    ad = arm.animation_data
    for tr in ad.nla_tracks:
        tr.mute = True
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    ad.action = bpy.data.actions[clip]
    try:
        ad.action_slot = ad.action.slots[0]
    except Exception:
        pass
    bpy.context.scene.frame_set(int(round(t * bpy.context.scene.render.fps)))
    bpy.context.view_layer.update()


def main(name, shots):
    mz.reset()
    ob, r = actors.ACTORS[name]()
    arm = r.ob
    ext = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector([min(v[i] for v in ext) for i in range(3)])
    hi = Vector([max(v[i] for v in ext) for i in range(3)])
    mid, size = (lo + hi) / 2, max((hi - lo).length, 0.4)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print('%s: %d triangles, %.2f x %.2f x %.2f m, clips %s' % (name, tris, hi.x - lo.x, hi.y - lo.y, hi.z - lo.z,
                                                                  sorted(a.name for a in bpy.data.actions)))
    os.makedirs(OUT, exist_ok=True)
    look = mid + Vector((0.55, -1.0, 0.35)).normalized() * size * 1.35
    files = []
    for clip, t in shots:
        if clip not in bpy.data.actions:
            print('  no clip', clip)
            continue
        pose(arm, clip, t)
        f = os.path.join(OUT, '%s_%s_%03d.png' % (name, clip.replace('-loop', ''), int(t * 100)))
        mz.preview(f, tuple(look), tuple(mid), (360, 360), 10)
        files.append(f)
    from PIL import Image
    pics = [Image.open(f) for f in files]
    sheet = Image.new('RGB', (360 * len(pics), 360))
    for i, p in enumerate(pics):
        sheet.paste(p, (360 * i, 0))
    sheet.save(os.path.join(OUT, name + '.png'))
    print('wrote', os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    nm = args[0]
    want = [(a.split(':')[0], float(a.split(':')[1])) for a in args[1:]] or \
        [('idle-loop', 0.5), ('walk-loop', 0.2), ('attack', 0.38), ('die', 5.0)]
    main(nm, want)
