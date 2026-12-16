"""adopt_gamma.py - the Gamma Chatterpillar of Landing Zone 2 (the design doc's tab "4-5 Landing Zone 2 and Concourse B:
area spec", section 14: "the Chatterpillar's model at twice the size, darker plates; its own clips, plus a 1 s rear
before the spit"). The Chatterpillar's adoption (adopt_chatterpillar.py) run again into actors/rt_gamma.glb, its map
darkened and warmed toward old brass, and one clip more:
  - `rear` (1.0 s): the neck straightens up and back as far as it goes, the blades flung wide, and at 0.85 s it snaps
    forward and down to spit (the def's spit has a windup of 1.0 s and names this clip), settling by 1.0 s.
Its size is the def's `scale`.
    python3 adopt_gamma.py
"""
import os
import math
from PIL import Image, ImageEnhance
import adopt_chatterpillar as C
import chatterpillar_clips as CC

OUT = os.path.join(C.ROOT, 'actors', 'rt_gamma.glb')


def rear():
    L = 1.0

    def pose(t):
        if t < 0.7:                                  # drawn up and back
            u = math.sin(0.5 * math.pi * t / 0.7)
            rise, head, arms = 26 * u, 10 * u, CC.blend_arms('rest', 'spread', u)
        elif t < 0.85:                               # held, trembling
            u = (t - 0.7) / 0.15
            rise, head, arms = 26 + 2 * math.sin(40 * t), 10, CC.blend_arms('spread', 'up', u)
        else:                                        # the spit: forward and down
            u = min(1.0, (t - 0.85) / 0.08)
            rise, head, arms = 26 - 40 * u, 10 - 25 * u, CC.blend_arms('up', 'cut', u)
        turns = CC.body(0.0, amp=0.03, lam=1.4, rise=rise, head_up=head)
        return CC.full(turns, CC.leg_keys(t, L, 1, 3, 2), CC.arms_keys(arms), CC.ant_keys(t, 0.4, 20 * (t < 0.85)))
    return L, CC.clip(L, 30, pose)


def more(a):
    L, keys = rear()
    a.clip('rear', L, keys)


def darker(pic):
    """Darker plates, warmed toward old brass: an older, harder animal."""
    pic = ImageEnhance.Brightness(pic).enhance(0.62)
    pic = ImageEnhance.Contrast(pic).enhance(1.15)
    r, g, b = pic.split()
    return Image.merge('RGB', (r.point(lambda v: min(255, int(v * 1.08))), g, b.point(lambda v: int(v * 0.85))))


if __name__ == '__main__':
    os.makedirs('/tmp/chp', exist_ok=True)
    C.build([], out=OUT, more=more, change=darker)
    print('adopted the Gamma Chatterpillar:', OUT)
