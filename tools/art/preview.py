"""Renders contact sheets of the animals: python tools/art/preview.py <out dir> [module ...]"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import render, sheet, Image  # noqa: E402

POSES = ('walk', 'sit', 'sleep', 'eat', 'fly', 'swim', 'attack')


def preview(fn, scale):
    model, textures, anims = fn()
    model.pack()
    images = []
    first = None
    for path, skin in textures.items():
        tex = model.paint(skin)
        if first is None:
            first = tex
            images.append(render(model, tex, yaw=-35, pitch=22, scale=scale))
            images.append(render(model, tex, yaw=90, pitch=0, scale=scale))
            images.append(render(model, tex, yaw=180 + 30, pitch=20, scale=scale))
            for name, anim in anims.items():
                short = name.split('.')[-1]
                if any(short.startswith(p) for p in POSES):
                    images.append(render(model, tex, yaw=90, pitch=5, scale=scale, pose=anim.sample(0.3 if anim.loop else 0.5)))
        elif len(textures) > 1 and not path.endswith(('_sheared.png',)) and 'glow' not in path:
            images.append(render(model, tex, yaw=-35, pitch=22, scale=scale))
    return images, first


def main():
    out = sys.argv[1]
    mods = sys.argv[2:] or ['mammals']
    os.makedirs(out, exist_ok=True)
    overview = []
    for modname in mods:
        mod = importlib.import_module(modname)
        for fn in mod.ANIMALS:
            m = fn()[0]
            lo, hi = m.bounds()
            span = max(hi[1] - lo[1], hi[2] - lo[2], hi[0] - lo[0])
            scale = max(2, int(160 / span))
            images, tex = preview(fn, scale)
            s = sheet(images, 4)
            with open(os.path.join(out, fn.__name__ + '.png'), 'wb') as f:
                f.write(s.png())
            overview.append(images[0])
            overview.append(images[1])
            print(fn.__name__, 'texture %dx%d' % (tex.width, tex.height))
    with open(os.path.join(out, 'overview.png'), 'wb') as f:
        f.write(sheet(overview, 6).png())


if __name__ == '__main__':
    main()
