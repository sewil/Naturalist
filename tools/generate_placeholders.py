"""Generates the port's own placeholder assets and data.

Naturalist's code is MIT, but its art, sounds and data files are "All Rights Reserved", so this port ships none of
them. This script writes simple stand-ins instead, all original to the port:

- box models (GeckoLib geo files) sized to each animal's hitbox, with every bone the code looks up,
- animations with the names the code plays (a gentle bob for movement, a head dip for eating),
- flat-coloured textures (with stripes or spots for a few animals),
- item and block models, block states and textures,
- sounds.json, which maps each sound event onto a fitting vanilla sound,
- English names, and the loot tables, recipes and tags the code expects.

Drop-in replacements (for example a resource pack with real models) can use the same paths.

Run from the repository root:  python tools/generate_placeholders.py
"""
import json
import os
import re
import struct
import zlib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'src', 'main', 'java', 'com', 'starfish_studios', 'naturalist')
RES = os.path.join(ROOT, 'src', 'main', 'resources')
ASSETS = os.path.join(RES, 'assets', 'naturalist')
DATA = os.path.join(RES, 'data', 'naturalist')


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, (dict, list)):
        content = json.dumps(content, indent=2) + '\n'
    mode = 'wb' if isinstance(content, bytes) else 'w'
    with open(path, mode, **({} if mode == 'wb' else {'encoding': 'utf-8', 'newline': '\n'})) as f:
        f.write(content)


# ---------------------------------------------------------------- PNG

def png(width, height, pixel):
    """pixel(x, y) -> (r, g, b, a)."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(pixel(x, y))

    def chunk(kind, data):
        c = kind + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


def shade(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def noise(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 982451653) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n >> 16) & 0xff) / 255.0


def hex_color(value):
    return ((value >> 16) & 0xff, (value >> 8) & 0xff, value & 0xff)


# ---------------------------------------------------------------- animals

# name: (width, height, shape, body colour, accent colour, pattern)
ANIMALS = {
    'alligator': (1.8, 0.8, 'reptile', 0x4E5B2E, 0xC8C08A, None),
    'bass': (0.7, 0.4, 'fish', 0x6F7A3C, 0xD8D9A0, None),
    'bear': (1.4, 1.7, 'quad', 0x5B3B22, 0x3A2412, None),
    'bird': (0.5, 0.6, 'bird', 0x3C6FA4, 0xE8E8E8, None),
    'boar': (0.9, 0.9, 'quad', 0x5E4432, 0xC9B9A0, None),
    'butterfly': (0.7, 0.6, 'insect', 0xE5852A, 0x222222, 'spots'),
    'caterpillar': (0.4, 0.4, 'worm', 0x6DA33A, 0xEEC800, 'bands'),
    'catfish': (1.0, 0.7, 'fish', 0x6B5A3A, 0xBFB49A, None),
    'deer': (1.3, 1.6, 'quad', 0x9D7451, 0xEFE3CF, 'spots'),
    'dragonfly': (0.9, 0.7, 'insect', 0x2F7DC0, 0xBFE4F5, None),
    'duck': (0.6, 1.0, 'bird', 0x8A6A44, 0x2E6B3A, None),
    'elephant': (2.5, 3.5, 'quad', 0x8E8B86, 0x6E6B66, None),
    'firefly': (0.7, 0.6, 'insect', 0x3A3220, 0xFFE27A, None),
    'giraffe': (1.9, 5.4, 'tall', 0xDAA55F, 0x7A4A20, 'spots'),
    'hippo': (1.8, 1.8, 'quad', 0x7E6F78, 0xC99AA0, None),
    'hyena': (1.1, 1.3, 'quad', 0xB49B6A, 0x4A3B26, 'spots'),
    'lion': (1.5, 1.8, 'quad', 0xD3A256, 0x7A4D1E, None),
    'lizard': (0.8, 0.5, 'reptile', 0x5F8F3A, 0xB59B6A, 'spots'),
    'lizard_tail': (0.7, 0.5, 'worm', 0x5F8F3A, 0xB59B6A, None),
    'moth': (0.7, 0.6, 'insect', 0xB9A98A, 0x6B5A3E, 'spots'),
    'ostrich': (1.0, 2.0, 'tall_bird', 0x2E2A28, 0xE9D9C6, None),
    'rhino': (2.5, 3.0, 'quad', 0x75746F, 0x55544F, None),
    'snail': (0.7, 0.7, 'snail', 0x9C8A6E, 0x7A4E2E, 'bands'),
    'snake': (0.6, 0.7, 'snake', 0x5E7A3A, 0x2E3A1C, 'bands'),
    'termite': (1.0, 0.7, 'insect', 0xD9C79E, 0x8A5A2A, None),
    'tortoise': (1.2, 0.875, 'shell', 0x6E5A3A, 0x8A8F5A, None),
    'vulture': (0.9, 0.5, 'bird', 0x3A3330, 0xD8C8B0, None),
}

# Texture colours for each texture the code asks for (by file name), when they differ from the animal's own.
TEXTURE_COLORS = {
    'baby_alligator': (0x6A7A3E, 0xD8D0A0),
    'bear_angry': (0x6B3A22, 0x3A1412), 'bear_berries': (0x5B3B22, 0xB0263A), 'bear_honey': (0x5B3B22, 0xE8A020),
    'bear_sheared': (0x7A5A40, 0x3A2412), 'bear_sleep': (0x4E321C, 0x2E1C0E),
    'bluejay': (0x2E5DA8, 0xF0F0F0), 'canary': (0xF2D21E, 0xD8A20E), 'cardinal': (0xC0201E, 0x2A1A1A),
    'robin': (0x6E5A4E, 0xD86A2A),
    'blue_morpho': (0x1E7FE0, 0x111111), 'cabbage_white': (0xF2F2EA, 0x333333), 'clouded_yellow': (0xF0D040, 0x553311),
    'domestic_silk': (0xEAE4D4, 0xB8B0A0), 'monarch': (0xE5852A, 0x222222), 'polyphemus': (0xB58A5A, 0x4A3A6A),
    'swallowtail': (0xF0E070, 0x222222),
    'blue': (0x2F7DC0, 0xBFE4F5), 'green': (0x3A9A4A, 0xC0F0C0), 'red': (0xC0302A, 0xF5C0B0),
    'queso': (0xF2D25A, 0xE8A020), 'rubber_ducky': (0xF7DA2A, 0xF08A1A),
    'elephant_dirt': (0x7A6A55, 0x5E5040),
    'firefly_glow_back': (0xFFE27A, 0xFFF2B0), 'firefly_glow_bottom': (0xFFE27A, 0xFFF2B0),
    'firefly_glow_left': (0xFFE27A, 0xFFF2B0), 'firefly_glow_right': (0xFFE27A, 0xFFF2B0),
    'firefly_glow_top': (0xFFE27A, 0xFFF2B0),
    'lion_angry': (0xC98A46, 0x5A2D0E), 'lion_sleep': (0xBE9250, 0x6A4018),
    'lioness': (0xD8B070, 0xB08A50), 'lioness_angry': (0xC8985A, 0x8A6030), 'lioness_sleep': (0xC8A266, 0xA07A48),
    'beardie': (0xC8A060, 0x8A6A3A), 'brown': (0x7A5A3A, 0xB59B6A), 'brown_tail': (0x7A5A3A, 0xB59B6A),
    'green_tail': (0x5F8F3A, 0xB59B6A), 'leopard_gecko': (0xE8C060, 0x3A2A1A), 'pink_tail': (0xE0909A, 0xF5C8C8),
    'coral_snake': (0xC0201E, 0x1A1A1A), 'rattlesnake': (0xB59B6A, 0x5A4228), 'snake_sleep': (0x4E6A2E, 0x2E3A1C),
    'black': (0x2E2A26, 0x5A564E), 'donatello': (0x6E5A3A, 0x7A3A9A), 'leonardo': (0x6E5A3A, 0x2A4AB0),
    'michelangelo': (0x6E5A3A, 0xE0801A), 'raphael': (0x6E5A3A, 0xC0201E),
}

TEXTURE_SIZE = 128


def body_parts(name):
    """Returns the cubes of the body, head and legs, in pixels (1/16 block), centred on x = 0, feet at y = 0."""
    w, h, shape = ANIMALS[name][0], ANIMALS[name][1], ANIMALS[name][2]
    W, H = w * 16, h * 16
    if shape == 'quad':
        leg = H * 0.35
        bw, bh, bl = W * 0.7, H * 0.4, W * 1.25
        head = W * 0.45
        return dict(body=(bw, bh, bl, leg), head=(head, H - head * 0.9, -bl / 2 - head * 0.4), legs=leg, leg_size=max(1.5, W * 0.14))
    if shape == 'tall':  # giraffe: long legs and a neck
        leg = H * 0.42
        bw, bh, bl = W * 0.6, H * 0.18, W * 1.1
        head = W * 0.35
        return dict(body=(bw, bh, bl, leg), neck=(W * 0.22, H - leg - bh - head * 0.5, -bl / 2 + W * 0.15), head=(head, H - head, -bl / 2), legs=leg, leg_size=max(1.5, W * 0.12))
    if shape == 'tall_bird':  # ostrich
        leg = H * 0.45
        bw, bh, bl = W * 0.7, H * 0.25, W * 0.9
        head = W * 0.3
        return dict(body=(bw, bh, bl, leg), neck=(W * 0.15, H - leg - bh - head * 0.6, -bl / 2 + W * 0.1), head=(head, H - head, -bl / 2), legs=leg, leg_size=1.0, two_legs=True)
    if shape == 'bird':
        leg = H * 0.15
        bw, bh, bl = W * 0.7, H * 0.45, W * 1.1
        head = min(W, H) * 0.5
        return dict(body=(bw, bh, bl, leg), head=(head, leg + bh * 0.8, -bl / 2 - head * 0.2), legs=leg, leg_size=1.0, two_legs=True, wings=True)
    if shape == 'insect':
        bw, bh, bl = W * 0.2, H * 0.25, W * 0.6
        head = bw
        return dict(body=(bw, bh, bl, H * 0.3), head=(head, H * 0.3, -bl / 2 - head * 0.5), legs=0, wings=True, wing_span=W * 0.45)
    if shape in ('reptile', 'shell'):
        leg = H * 0.2
        bw, bh, bl = W * 0.6, H * 0.55, W * (1.1 if shape == 'reptile' else 0.9)
        head = min(W * 0.35, H * 0.6)
        return dict(body=(bw, bh, bl, leg), head=(head, leg + bh * 0.2, -bl / 2 - head * 0.6), legs=leg, leg_size=max(1.5, W * 0.12), tail=(shape == 'reptile'))
    if shape == 'fish':
        bw, bh, bl = W * 0.35, H * 0.7, W * 1.2
        return dict(body=(bw, bh, bl, H * 0.15), head=(bh * 0.8, H * 0.2, -bl / 2 - bh * 0.3), legs=0, tail=True)
    if shape == 'snake':
        bw, bh, bl = W * 0.45, H * 0.35, W * 2.2
        return dict(body=(bw, bh, bl, 0), head=(bw * 1.3, 0, -bl / 2 - bw * 0.8), legs=0)
    if shape == 'worm':
        bw, bh, bl = W * 0.45, H * 0.45, W * 1.0
        return dict(body=(bw, bh, bl, 0), head=(bw, 0, -bl / 2 - bw * 0.5), legs=0)
    if shape == 'snail':
        bw, bh, bl = W * 0.35, H * 0.25, W * 0.9
        return dict(body=(bw, bh, bl, 0), shell=(W * 0.5, H * 0.55), head=(bw, 0, -bl / 2 - bw * 0.5), legs=0)
    raise ValueError(shape)


def cube(x0, y0, z0, sx, sy, sz, uv):
    r = lambda v: round(v, 2)
    return {'origin': [r(x0), r(y0), r(z0)], 'size': [r(max(sx, 0.5)), r(max(sy, 0.5)), r(max(sz, 0.5))], 'uv': uv}


def geo_model(name, extra_bones):
    p = body_parts(name)
    bw, bh, bl, by = p['body']
    bones = [{'name': 'root', 'pivot': [0, 0, 0]}]
    body = {'name': 'body', 'parent': 'root', 'pivot': [0, by + bh / 2, 0],
            'cubes': [cube(-bw / 2, by, -bl / 2, bw, bh, bl, [0, 0])]}
    bones.append(body)
    if 'shell' in p:
        sw, sh = p['shell']
        body['cubes'].append(cube(-sw / 2, bh, -sw / 2 + bl * 0.1, sw, sh, sw, [0, 64]))
    if 'neck' in p:
        nw, nh, nz = p['neck']
        bones.append({'name': 'neck', 'parent': 'body', 'pivot': [0, by + bh, nz],
                      'cubes': [cube(-nw / 2, by + bh * 0.8, nz - nw / 2, nw, nh, nw, [96, 64])]})
    hs, hy, hz = p['head']
    bones.append({'name': 'head', 'parent': 'neck' if 'neck' in p else 'body', 'pivot': [0, hy + hs / 2, hz + hs / 2],
                  'cubes': [cube(-hs / 2, hy, hz - hs / 2, hs, hs, hs, [0, 64])]})
    if p.get('legs'):
        ls, lh = p['leg_size'], p['legs']
        spots = [(-1, -1), (1, -1)] if p.get('two_legs') else [(-1, -1), (1, -1), (-1, 1), (1, 1)]
        for i, (sx, sz) in enumerate(spots):
            lx = sx * (bw / 2 - ls / 2)
            lz = 0 if p.get('two_legs') else sz * (bl / 2 - ls)
            bones.append({'name': 'leg%d' % i, 'parent': 'body', 'pivot': [lx, lh, lz],
                          'cubes': [cube(lx - ls / 2, 0, lz - ls / 2, ls, lh, ls, [64, 64])]})
    if p.get('wings'):
        span = p.get('wing_span', bw * 0.9)
        for side, wname in ((-1, 'left_wing'), (1, 'right_wing')):
            x0 = bw / 2 if side > 0 else -bw / 2 - span
            bones.append({'name': wname, 'parent': 'body', 'pivot': [side * bw / 2, by + bh, 0],
                          'cubes': [cube(x0, by + bh - 0.5, -bl / 2 + 0.5, span, 0.5, bl * 0.8, [64, 0])]})
        extra_bones = [b for b in extra_bones if b not in ('left_wing', 'right_wing')]
    if p.get('tail'):
        tl = bl * 0.6
        bones.append({'name': 'tail', 'parent': 'body', 'pivot': [0, by + bh / 2, bl / 2],
                      'cubes': [cube(-bw / 4, by + bh * 0.25, bl / 2, bw / 2, bh / 2, tl, [96, 0])]})
        extra_bones = [b for b in extra_bones if b != 'tail']
    have = {b['name'] for b in bones}
    for extra in extra_bones:
        if extra not in have:
            bones.append({'name': extra, 'parent': 'head' if extra in HEAD_BONES else 'body', 'pivot': [0, hy + hs / 2, hz]})
    return {
        'format_version': '1.12.0',
        'minecraft:geometry': [{
            'description': {'identifier': 'geometry.naturalist.' + name, 'texture_width': TEXTURE_SIZE,
                            'texture_height': TEXTURE_SIZE, 'visible_bounds_width': max(2, ANIMALS[name][0] * 2 + 1),
                            'visible_bounds_height': max(2, ANIMALS[name][1] + 1), 'visible_bounds_offset': [0, ANIMALS[name][1] / 2, 0]},
            'bones': bones,
        }],
    }


HEAD_BONES = {'left_ear', 'right_ear', 'leftEar', 'rightEar', 'left_eye', 'right_eye', 'antlers', 'tusks', 'baby_tusks',
              'big_horn', 'small_horn', 'baby_horn', 'snout', 'botjaw', 'mane', 'trunk4', 'beardie_head'}


def animation(names):
    anims = {}
    for full in names:
        short = full.split('.')[-1]
        once = short in ('bite', 'attack', 'eat', 'peck', 'sniff', 'flip', 'hurt', 'swing', 'water', 'lay_egg', 'dig',
                         'stunned', 'foot', 'charge', 'rattle', 'tongue', 'prey', 'flap', 'retreat', 'hide', 'crack')
        bones = {}
        if short in ('walk', 'run', 'move', 'crawl', 'swim', 'climb', 'fly', 'fly2', 'glide2', 'flop', 'dance'):
            amount = 0.6 if short in ('run', 'flop', 'dance') else 0.3
            bones['body'] = {'position': {'0.0': [0, 0, 0], '0.25': [0, amount, 0], '0.5': [0, 0, 0]}}
            if short in ('fly', 'fly2'):
                bones['left_wing'] = {'rotation': {'0.0': [0, 0, -30], '0.25': [0, 0, 30], '0.5': [0, 0, -30]}}
                bones['right_wing'] = {'rotation': {'0.0': [0, 0, 30], '0.25': [0, 0, -30], '0.5': [0, 0, 30]}}
            length = 0.5
        elif short in ('eat', 'peck', 'sniff', 'bite', 'attack', 'prey', 'swing', 'water', 'charge', 'tongue', 'foot'):
            bones['head'] = {'rotation': {'0.0': [0, 0, 0], '0.3': [25, 0, 0], '0.6': [0, 0, 0]}}
            length = 0.6
        elif short in ('sit', 'sleep', 'hide', 'retreat', 'lay_egg', 'stunned', 'dig'):
            bones['body'] = {'position': {'0.0': [0, -1.5, 0]}}
            length = 1.0
        else:
            length = 1.0
        anims[full] = {'loop': not once, 'animation_length': length, 'bones': bones}
    return {'format_version': '1.8.0', 'animations': anims, 'geckolib_format_version': 2}


def entity_texture(color, accent, pattern, seed):
    color, accent = hex_color(color), hex_color(accent)

    def pixel(x, y):
        base = accent if (y >= 64 and x >= 64) else color   # legs and wings use the accent colour
        if pattern == 'spots' and noise(x // 3, y // 3, seed) > 0.82:
            base = accent
        elif pattern == 'bands' and (y // 4) % 3 == 0:
            base = accent
        elif pattern == 'stripes' and (x // 3) % 2 == 0:
            base = accent
        f = 0.9 + 0.2 * noise(x, y, seed)
        if 64 <= y < 96 and x < 64:  # head a little darker
            f *= 0.88
        return shade(base, f) + (255,)

    return png(TEXTURE_SIZE, TEXTURE_SIZE, pixel)


def item_texture(color, accent, kind, seed):
    color, accent = hex_color(color), hex_color(accent)

    def pixel(x, y):
        cx, cy = x - 7.5, y - 7.5
        if kind == 'round':
            inside = cx * cx + cy * cy < 36
        elif kind == 'long':
            inside = abs(cx - cy) < 3 and abs(cx) < 7
        elif kind == 'flat':
            inside = abs(cy) < 4 and abs(cx) < 7
        else:
            inside = abs(cx) < 6 and abs(cy) < 6
        if not inside:
            return (0, 0, 0, 0)
        base = accent if noise(x, y, seed) > 0.75 else color
        return shade(base, 0.85 + 0.3 * noise(x + 9, y, seed)) + (255,)

    return png(16, 16, pixel)


def block_texture(color, accent, kind, seed):
    color, accent = hex_color(color), hex_color(accent)

    def pixel(x, y):
        if kind == 'cross':  # a plant: a few stems
            if (x % 5 == 2 and y > 2) or (y < 5 and abs(x % 5 - 2) <= 1):
                return shade(accent if y < 5 else color, 0.85 + 0.3 * noise(x, y, seed)) + (255,)
            return (0, 0, 0, 0)
        if kind == 'pad':
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 > 49 or noise(x, y, seed) > 0.85:
                return (0, 0, 0, 0)
        if kind == 'planks' and y % 4 == 0:
            return shade(color, 0.7) + (255,)
        base = accent if noise(x, y, seed) > 0.8 else color
        return shade(base, 0.85 + 0.3 * noise(x + 3, y, seed)) + (255,)

    return png(16, 16, pixel)


# ---------------------------------------------------------------- read the code

def read(path):
    with open(os.path.join(SRC, path), encoding='utf-8') as f:
        return f.read()


def model_files():
    """model java file -> (geo name, animation name, [texture paths])"""
    out = {}
    for f in sorted(os.listdir(os.path.join(SRC, 'client', 'model'))):
        s = read(os.path.join('client', 'model', f))
        geo = re.findall(r'"geo/([a-z_]+)\.geo\.json"', s)
        anim = re.findall(r'"animations/([a-z_]+)\.animation\.json"', s)
        if geo:
            out[f] = (geo[0], anim[0] if anim else None)
    return out


def animation_names():
    """animation file -> set of animation names played by the entities using it"""
    by_entity = {}
    for f in os.listdir(os.path.join(SRC, 'common', 'entity')):
        if f.endswith('.java'):
            s = read(os.path.join('common', 'entity', f))
            by_entity[f[:-5]] = set(re.findall(r'\.(?:loop|playOnce|playAndHold|addAnimation|thenLoop|thenPlay)\("([^"]+)"', s))
    files = {}
    for model, (geo, anim) in model_files().items():
        entity = model[:-len('Model.java')]
        files.setdefault(anim, set()).update(by_entity.get(entity, set()))
    return files


def bone_names():
    names = set()
    for dirpath, _, files in os.walk(os.path.join(SRC, 'client')):
        for f in files:
            with open(os.path.join(dirpath, f), encoding='utf-8') as fh:
                s = fh.read()
            names.update(re.findall(r'getBone\("([^"]+)"\)', s))
            names.update(re.findall(r'getName\(\)\.equals\("([^"]+)"\)', s))
    return sorted(names)


def texture_paths():
    paths = set()
    for dirpath, _, files in os.walk(os.path.join(SRC, 'client')):
        for f in files:
            with open(os.path.join(dirpath, f), encoding='utf-8') as fh:
                paths.update(re.findall(r'"(textures/entity/[^"]+\.png)"', fh.read()))
    return sorted(paths)


def registered(path, pattern):
    return re.findall(pattern, read(path))


# ---------------------------------------------------------------- entities

def generate_entities():
    bones = bone_names()
    for geo in sorted({g for g, _ in model_files().values()}):
        write(os.path.join(ASSETS, 'geo', geo + '.geo.json'), geo_model(geo, bones))
    for anim, names in animation_names().items():
        write(os.path.join(ASSETS, 'animations', anim + '.animation.json'), animation(sorted(names)))

    owner = {}
    for path in texture_paths():
        stem = os.path.splitext(os.path.basename(path))[0]
        folder = path.split('/')[2] if path.count('/') > 2 else stem
        owner[path] = folder
    for i, path in enumerate(texture_paths()):
        stem = os.path.splitext(os.path.basename(path))[0]
        animal = owner[path]
        if animal in ('bluejay', 'canary', 'cardinal', 'robin'):
            animal = 'bird'
        if animal == 'zebra':
            continue
        if stem in TEXTURE_COLORS:
            color, accent = TEXTURE_COLORS[stem]
        else:
            key = animal if animal in ANIMALS else stem.split('_')[0]
            color, accent = ANIMALS.get(key, ANIMALS['bear'])[3:5]
        pattern = ANIMALS.get(animal, (0, 0, 0, 0, 0, None))[5]
        write(os.path.join(ASSETS, path), entity_texture(color, accent, pattern, i))

    # The zebra uses the vanilla chested-horse model (64x64 horse texture layout): stripes fit any layout.
    write(os.path.join(ASSETS, 'textures', 'entity', 'zebra.png'),
          png(64, 64, lambda x, y: (shade((236, 236, 230), 0.95 + 0.1 * noise(x, y)) if (x + y // 3) % 4 < 2 else (30, 30, 32)) + (255,)))


# ---------------------------------------------------------------- items and blocks

ITEM_COLORS = {
    'cattail_fluff': (0xE8E0C8, 0xC8B890, 'round'), 'duck_egg': (0xC8D8C0, 0x9AB0A0, 'round'),
    'cooked_egg': (0xF5F0E0, 0xF2C230, 'round'), 'antler': (0xD8C8A8, 0xA89070, 'long'),
    'glow_goop': (0xE8F070, 0xC0E040, 'round'), 'duck': (0xE8B8A0, 0xD09880, 'square'),
    'cooked_duck': (0xB0703A, 0x8A5028, 'square'), 'venison': (0xC0403A, 0xE8A0A0, 'flat'),
    'cooked_venison': (0x7A4A2A, 0x5A3418, 'flat'), 'lizard_tail': (0x5F8F3A, 0xB59B6A, 'long'),
    'cooked_lizard_tail': (0x8A6A2A, 0x6A4A1A, 'long'), 'bear_fur': (0x5B3B22, 0x3A2412, 'square'),
    'reptile_hide': (0x4E5B2E, 0x8A9A5A, 'square'), 'butterfly': (0xE5852A, 0x222222, 'round'),
    'moth': (0xB9A98A, 0x6B5A3E, 'round'), 'caterpillar': (0x6DA33A, 0xEEC800, 'long'),
    'bug_net': (0xF0F0F0, 0x8A6A44, 'long'), 'snail_bucket': (0x9C9C9C, 0x9C8A6E, 'square'),
    'snail_shell': (0x9C8A6E, 0x7A4E2E, 'round'), 'grub': (0xF0E0C0, 0xC8A880, 'long'),
    'grub_on_a_stick': (0x8A6A44, 0xF0E0C0, 'long'), 'drumstick': (0xE8B8A0, 0xF0F0F0, 'long'),
    'cooked_drumstick': (0xB0703A, 0xF0F0F0, 'long'), 'catfish_bucket': (0x9C9C9C, 0x6B5A3A, 'square'),
    'catfish': (0x6B5A3A, 0xBFB49A, 'flat'), 'cooked_catfish': (0x9A7A4A, 0x6A4A2A, 'flat'),
    'bass_bucket': (0x9C9C9C, 0x6F7A3C, 'square'), 'bass': (0x6F7A3C, 0xD8D9A0, 'flat'),
    'cooked_bass': (0x9A8A4A, 0x6A5A2A, 'flat'),
}

# block: (texture kind, colour, accent, item model kind)
BLOCKS = {
    'chrysalis': ('cross', 0x7A9A4A, 0xD8C060),
    'duckweed': ('pad', 0x4E9A2E, 0x6EBA4E),
    'glow_goop': ('cube', 0xE8F070, 0xC0E040),
    'animal_crate': ('planks', 0xA8844E, 0x7A5A30),
    'cattail': ('cross', 0x5E7A3A, 0x6A4A2A),
    'tortoise_egg': ('cube', 0xE8E0C8, 0xA89A7A),
    'alligator_egg': ('cube', 0xE8E8D8, 0xB0B098),
    'teddy_bear': ('cube', 0x9A6A3A, 0x5A3A1E),
    'ostrich_egg': ('cube', 0xF0E8D8, 0xC8B8A0),
}

EGG_SHAPE = {
    'tortoise_egg': (5, 6), 'alligator_egg': (4, 6), 'ostrich_egg': (6, 8),
}


def generate_items_and_blocks():
    items = registered(os.path.join('core', 'registry', 'NaturalistItems.java'), r'register\w*\("([a-z_]+)"')
    for i, item in enumerate(items):
        path = os.path.join(ASSETS, 'models', 'item', item + '.json')
        if item.endswith('_spawn_egg'):
            write(path, {'parent': 'minecraft:item/template_spawn_egg'})
        elif item in BLOCKS and item not in ('duckweed', 'chrysalis', 'cattail'):
            write(path, {'parent': 'naturalist:block/' + item})
        else:
            write(path, {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'naturalist:item/' + item}})
            color, accent, kind = ITEM_COLORS.get(item, BLOCKS.get(item, (0, 0x888888, 0x666666))[1:3] + ('square',))
            write(os.path.join(ASSETS, 'textures', 'item', item + '.png'), item_texture(color, accent, kind, i))
    # cattail has no item of its own in the registry list (it's placed from its block item)
    for i, (block, (kind, color, accent)) in enumerate(sorted(BLOCKS.items())):
        tex = 'naturalist:block/' + block
        write(os.path.join(ASSETS, 'textures', 'block', block + '.png'), block_texture(color, accent, kind, 100 + i))
        models = os.path.join(ASSETS, 'models', 'block')
        if block == 'cattail':
            write(os.path.join(ASSETS, 'textures', 'block', 'cattail_top.png'), block_texture(color, 0x6A4A2A, 'cross', 200))
            write(os.path.join(models, 'cattail_bottom.json'), {'parent': 'minecraft:block/cross', 'textures': {'cross': tex}})
            write(os.path.join(models, 'cattail_top.json'), {'parent': 'minecraft:block/cross', 'textures': {'cross': tex + '_top'}})
            write(os.path.join(ASSETS, 'blockstates', 'cattail.json'), {'variants': {
                'half=lower': {'model': 'naturalist:block/cattail_bottom'}, 'half=upper': {'model': 'naturalist:block/cattail_top'}}})
            if not os.path.exists(os.path.join(ASSETS, 'models', 'item', 'cattail.json')):
                write(os.path.join(ASSETS, 'models', 'item', 'cattail.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': tex + '_top'}})
            continue
        if kind == 'cross':
            model = {'parent': 'minecraft:block/cross', 'textures': {'cross': tex}}
        elif kind == 'pad':
            model = {'parent': 'minecraft:block/lily_pad', 'textures': {'particle': tex, 'texture': tex}}
        elif block in EGG_SHAPE:
            s, hgt = EGG_SHAPE[block]
            lo = (16 - s) / 2
            model = {'parent': 'minecraft:block/block', 'textures': {'all': tex, 'particle': tex},
                     'elements': [{'from': [lo, 0, lo], 'to': [lo + s, hgt, lo + s], 'faces': {
                         d: {'uv': [0, 0, s, hgt if d not in ('up', 'down') else s], 'texture': '#all'}
                         for d in ('north', 'south', 'east', 'west', 'up', 'down')}}]}
        elif block == 'teddy_bear':
            model = {'parent': 'minecraft:block/block', 'textures': {'all': tex, 'particle': tex},
                     'elements': [
                         {'from': [4, 0, 5], 'to': [12, 7, 11], 'faces': {d: {'texture': '#all'} for d in ('north', 'south', 'east', 'west', 'up', 'down')}},
                         {'from': [5, 7, 5.5], 'to': [11, 12, 10.5], 'faces': {d: {'texture': '#all'} for d in ('north', 'south', 'east', 'west', 'up', 'down')}}]}
        elif block == 'glow_goop':
            model = {'parent': 'minecraft:block/block', 'textures': {'all': tex, 'particle': tex},
                     'elements': [{'from': [3, 0, 3], 'to': [13, 2, 13], 'faces': {d: {'texture': '#all'} for d in ('north', 'south', 'east', 'west', 'up', 'down')}}]}
        else:
            model = {'parent': 'minecraft:block/cube_all', 'textures': {'all': tex}}
        write(os.path.join(models, block + '.json'), model)
        # "" matches every state, so blocks with properties need no list of their own
        write(os.path.join(ASSETS, 'blockstates', block + '.json'), {'variants': {'': {'model': 'naturalist:block/' + block}}})
        if block in ('duckweed', 'chrysalis'):
            write(os.path.join(ASSETS, 'models', 'item', block + '.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': tex}})
    # block items registered with their blocks
    for block in BLOCKS:
        path = os.path.join(ASSETS, 'models', 'item', block + '.json')
        if not os.path.exists(path):
            write(path, {'parent': 'naturalist:block/' + block})


# ---------------------------------------------------------------- sounds

def vanilla_sound(event):
    rules = [
        ('rubber_ducky', 'entity.chicken.ambient'), ('duck_step', 'entity.chicken.step'), ('duck_hurt', 'entity.chicken.hurt'),
        ('duck_death', 'entity.chicken.death'), ('duck', 'entity.chicken.ambient'),
        ('snake_rattle', 'block.note_block.snare'), ('snake', 'entity.cat.hiss'),
        ('snail_crush', 'entity.turtle.egg_crack'), ('snail', 'block.slime_block.step'),
        ('bucket_fill_snail', 'item.bucket.fill'), ('bucket_empty_snail', 'item.bucket.empty'),
        ('bird_fly', 'entity.parrot.fly'), ('bird_eat', 'entity.parrot.eat'), ('bird_hurt', 'entity.parrot.hurt'),
        ('bird_death', 'entity.parrot.death'), ('bird_ambient', 'entity.parrot.ambient'),
        ('firefly_hide', 'entity.bat.takeoff'), ('firefly', 'entity.bat.hurt'),
        ('bear_spit', 'entity.llama.spit'), ('bear_eat', 'entity.generic.eat'), ('bear_sniff', 'entity.fox.sniff'),
        ('bear_sleep', 'entity.fox.sleep'), ('bear_ambient_baby', 'entity.polar_bear.ambient_baby'),
        ('bear_hurt_baby', 'entity.polar_bear.hurt'), ('bear_hurt', 'entity.polar_bear.hurt'),
        ('bear_death', 'entity.polar_bear.death'), ('bear', 'entity.polar_bear.ambient'),
        ('deer_ambient_baby', 'entity.goat.ambient' if False else 'entity.sheep.ambient'), ('deer_hurt', 'entity.sheep.hurt'),
        ('deer', 'entity.horse.breathe'),
        ('rhino_scrape', 'entity.ravager.step'), ('rhino', 'entity.ravager.ambient'),
        ('lion_roar', 'entity.ravager.roar'), ('lion_hurt', 'entity.cat.hurt'), ('lion', 'entity.cat.purr'),
        ('elephant_hurt', 'entity.ravager.hurt'), ('elephant', 'entity.ravager.celebrate'),
        ('zebra_eat', 'entity.horse.eat'), ('zebra_breathe', 'entity.horse.breathe'), ('zebra_angry', 'entity.horse.angry'),
        ('zebra_jump', 'entity.horse.jump'), ('zebra_hurt', 'entity.donkey.hurt'), ('zebra_death', 'entity.donkey.death'),
        ('zebra', 'entity.donkey.ambient'),
        ('vulture_hurt', 'entity.parrot.hurt'), ('vulture_death', 'entity.parrot.death'), ('vulture', 'entity.parrot.ambient'),
        ('giraffe', 'entity.llama.ambient'), ('hippo_hurt', 'entity.hoglin.hurt'), ('hippo', 'entity.hoglin.ambient'),
        ('boar_hurt', 'entity.pig.hurt'), ('boar_death', 'entity.pig.death'), ('boar', 'entity.hoglin.ambient'),
        ('hyena_hurt', 'entity.wolf.hurt'), ('hyena', 'entity.fox.screech'),
        ('ostrich_egg_break', 'entity.turtle.egg_break'), ('ostrich_egg_crack', 'entity.turtle.egg_crack'),
        ('ostrich_egg_hatch', 'entity.turtle.egg_hatch'), ('ostrich_hurt', 'entity.chicken.hurt'),
        ('ostrich_death', 'entity.chicken.death'), ('ostrich', 'entity.chicken.ambient'),
        ('egg_break', 'entity.turtle.egg_break'), ('egg_crack', 'entity.turtle.egg_crack'), ('egg_hatch', 'entity.turtle.egg_hatch'),
        ('alligator_hurt', 'entity.turtle.hurt'), ('alligator_death', 'entity.turtle.death'),
        ('alligator_ambient_baby', 'entity.turtle.ambient_land'), ('alligator', 'entity.ravager.stunned'),
        ('flop', 'entity.cod.flop'), ('dragonfly_loop', 'entity.bee.loop'),
    ]
    for key, sound in rules:
        if key in event:
            return sound
    return 'entity.generic.hurt'


def generate_sounds():
    events = registered(os.path.join('core', 'registry', 'NaturalistSoundEvents.java'), r'registerSoundEvent\("([a-z_.]+)"')
    sounds = {}
    for e in events:
        sounds[e] = {'sounds': [{'name': 'minecraft:' + vanilla_sound(e), 'type': 'event'}]}
    write(os.path.join(ASSETS, 'sounds.json'), sounds)


# ---------------------------------------------------------------- lang

def title(name):
    return ' '.join(w.capitalize() for w in name.split('_'))


def generate_lang():
    lang = {'itemGroup.naturalist.tab': 'Naturalist'}
    entities = registered(os.path.join('core', 'registry', 'NaturalistEntityTypes.java'), r'registerEntityType\("([a-z_]+)"')
    for e in entities:
        lang['entity.naturalist.' + e] = {'bluejay': 'Blue Jay', 'duck_egg': 'Duck Egg'}.get(e, title(e))
    items = registered(os.path.join('core', 'registry', 'NaturalistItems.java'), r'register\w*\("([a-z_]+)"')
    names = {'bug_net': 'Bug Net', 'grub_on_a_stick': 'Grub on a Stick', 'bluejay_spawn_egg': 'Blue Jay Spawn Egg'}
    for i in items:
        lang['item.naturalist.' + i] = names.get(i, title(i))
    for b in BLOCKS:
        lang['block.naturalist.' + b] = title(b)
    for variant in ('monarch', 'swallowtail', 'blue_morpho', 'cabbage_white', 'clouded_yellow', 'domestic_silk', 'polyphemus'):
        lang['tooltip.naturalist.' + variant] = title(variant)
    events = registered(os.path.join('core', 'registry', 'NaturalistSoundEvents.java'), r'registerSoundEvent\("([a-z_.]+)"')
    for e in events:
        lang['subtitles.naturalist.' + e] = title(e.replace('.', '_'))
    for kind, label in (('potion', 'Potion of the Forest Dasher'), ('splash_potion', 'Splash Potion of the Forest Dasher'),
                        ('lingering_potion', 'Lingering Potion of the Forest Dasher'), ('tipped_arrow', 'Arrow of the Forest Dasher')):
        lang['item.minecraft.%s.effect.forest_dasher' % kind] = label
    write(os.path.join(ASSETS, 'lang', 'en_us.json'), lang)


# ---------------------------------------------------------------- data

def loot(entries):
    pools = []
    for item, lo, hi, cooked in entries:
        functions = [{'function': 'minecraft:set_count', 'count': {'min': lo, 'max': hi}}]
        if cooked:
            functions.append({'function': 'minecraft:furnace_smelt', 'conditions': [
                {'condition': 'minecraft:entity_properties', 'predicate': {'flags': {'is_on_fire': True}}, 'entity': 'this'}]})
        functions.append({'function': 'minecraft:looting_enchant', 'count': {'min': 0, 'max': 1}})
        pools.append({'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': item, 'functions': functions}]})
    return {'type': 'minecraft:entity', 'pools': pools}


ENTITY_LOOT = {
    'bear': [('naturalist:bear_fur', 1, 2, False)],
    'deer': [('naturalist:venison', 1, 3, True)],
    'boar': [('minecraft:porkchop', 1, 3, True)],
    'duck': [('naturalist:duck', 1, 1, True), ('minecraft:feather', 0, 2, False)],
    'ostrich': [('naturalist:drumstick', 1, 2, True), ('minecraft:feather', 0, 3, False)],
    'alligator': [('naturalist:reptile_hide', 0, 2, False)],
    'lizard': [('naturalist:reptile_hide', 0, 1, False)],
    'tortoise': [('minecraft:scute', 0, 1, False)],
    'catfish': [('naturalist:catfish', 1, 1, True)],
    'bass': [('naturalist:bass', 1, 1, True)],
    'rhino': [('minecraft:leather', 1, 3, False)],
    'elephant': [('minecraft:leather', 2, 4, False)],
    'giraffe': [('minecraft:leather', 1, 3, False)],
    'hippo': [('minecraft:leather', 1, 3, False)],
    'lion': [('minecraft:leather', 0, 2, False)],
    'hyena': [('minecraft:bone', 0, 2, False)],
    'zebra': [('minecraft:leather', 0, 2, False)],
    'vulture': [('minecraft:feather', 0, 2, False)],
    'bluejay': [('minecraft:feather', 0, 1, False)], 'canary': [('minecraft:feather', 0, 1, False)],
    'cardinal': [('minecraft:feather', 0, 1, False)], 'robin': [('minecraft:feather', 0, 1, False)],
    'snail': [('naturalist:snail_shell', 0, 1, False)],
    'snake': [('minecraft:string', 0, 1, False)], 'coral_snake': [('minecraft:string', 0, 1, False)],
    'rattlesnake': [('minecraft:string', 0, 1, False)],
    'termite': [('naturalist:grub', 0, 1, False)],
}


def cooking(item, cooked):
    out = {}
    for kind, time, exp in (('smelting', 200, 0.35), ('smoking', 100, 0.35), ('campfire_cooking', 600, 0.35)):
        out[f'{cooked}_from_{kind}'] = {'type': 'minecraft:' + kind, 'ingredient': {'item': 'naturalist:' + item},
                                        'result': 'naturalist:' + cooked, 'experience': exp, 'cookingtime': time}
    return out


def generate_data():
    for entity, entries in ENTITY_LOOT.items():
        write(os.path.join(DATA, 'loot_tables', 'entities', entity + '.json'), loot(entries))
    blocks_dropping_self = ['animal_crate', 'teddy_bear', 'chrysalis', 'duckweed']
    for b in blocks_dropping_self:
        write(os.path.join(DATA, 'loot_tables', 'blocks', b + '.json'), {'type': 'minecraft:block', 'pools': [
            {'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'naturalist:' + b}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    write(os.path.join(DATA, 'loot_tables', 'blocks', 'cattail.json'), {'type': 'minecraft:block', 'pools': [
        {'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'naturalist:cattail_fluff'}],
         'conditions': [{'condition': 'minecraft:block_state_property', 'block': 'naturalist:cattail', 'properties': {'half': 'lower'}}],
         'functions': [{'function': 'minecraft:set_count', 'count': {'min': 1, 'max': 2}}]}]})

    recipes = {}
    for raw, cooked in (('venison', 'cooked_venison'), ('duck', 'cooked_duck'), ('drumstick', 'cooked_drumstick'),
                        ('catfish', 'cooked_catfish'), ('bass', 'cooked_bass'), ('lizard_tail', 'cooked_lizard_tail'),
                        ('duck_egg', 'cooked_egg')):
        recipes.update(cooking(raw, cooked))
    recipes['bug_net'] = {'type': 'minecraft:crafting_shaped', 'pattern': [' SS', ' SS', 'T  '],
                          'key': {'S': {'item': 'minecraft:string'}, 'T': {'item': 'minecraft:stick'}}, 'result': {'item': 'naturalist:bug_net'}}
    recipes['animal_crate'] = {'type': 'minecraft:crafting_shaped', 'pattern': ['PPP', 'P P', 'PPP'],
                               'key': {'P': {'tag': 'minecraft:planks'}}, 'result': {'item': 'naturalist:animal_crate'}}
    recipes['teddy_bear'] = {'type': 'minecraft:crafting_shaped', 'pattern': [' F ', 'FWF', ' F '],
                             'key': {'F': {'item': 'naturalist:bear_fur'}, 'W': {'tag': 'minecraft:wool'}}, 'result': {'item': 'naturalist:teddy_bear'}}
    recipes['grub_on_a_stick'] = {'type': 'minecraft:crafting_shaped', 'pattern': ['R ', ' G'],
                                  'key': {'R': {'item': 'minecraft:fishing_rod'}, 'G': {'item': 'naturalist:grub'}}, 'result': {'item': 'naturalist:grub_on_a_stick'}}
    recipes['leather_from_bear_fur'] = {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': 'naturalist:bear_fur'}],
                                        'result': {'item': 'minecraft:leather'}}
    recipes['leather_from_reptile_hide'] = {'type': 'minecraft:crafting_shapeless',
                                            'ingredients': [{'item': 'naturalist:reptile_hide'}, {'item': 'naturalist:reptile_hide'}],
                                            'result': {'item': 'minecraft:leather'}}
    recipes['bone_meal_from_antler'] = {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': 'naturalist:antler'}],
                                        'result': {'item': 'minecraft:bone_meal', 'count': 3}}
    recipes['string_from_cattail_fluff'] = {'type': 'minecraft:crafting_shapeless',
                                            'ingredients': [{'item': 'naturalist:cattail_fluff'}] * 3, 'result': {'item': 'minecraft:string'}}
    for name, recipe in recipes.items():
        write(os.path.join(DATA, 'recipes', name + '.json'), recipe)

    tags = {
        ('blocks', 'moths_attracted_to'): ['minecraft:torch', 'minecraft:wall_torch', 'minecraft:lantern', 'minecraft:soul_lantern',
                                           'minecraft:campfire', 'minecraft:jack_o_lantern', 'minecraft:glowstone', 'minecraft:sea_lantern',
                                           'minecraft:shroomlight', 'minecraft:redstone_lamp'],
        ('blocks', 'fireflies_spawnable_on'): ['minecraft:grass_block', 'minecraft:grass', 'minecraft:tall_grass', 'minecraft:fern',
                                               'minecraft:large_fern', 'minecraft:water', 'minecraft:lily_pad', 'naturalist:duckweed', 'naturalist:cattail'],
        ('blocks', 'dragonflies_spawnable_on'): ['minecraft:grass_block', 'minecraft:water', 'minecraft:sand', 'minecraft:dirt',
                                                 'minecraft:lily_pad', 'naturalist:duckweed', 'naturalist:cattail'],
        ('blocks', 'vultures_spawnable_on'): ['minecraft:grass_block', 'minecraft:sand', 'minecraft:red_sand', 'minecraft:coarse_dirt',
                                              'minecraft:terracotta', '#minecraft:leaves', '#minecraft:logs'],
        ('blocks', 'ducks_spawnable_on'): ['minecraft:grass_block', 'minecraft:water', 'minecraft:sand', 'minecraft:dirt'],
        ('blocks', 'rhino_charge_breakable'): ['#minecraft:leaves', '#minecraft:flowers', 'minecraft:grass', 'minecraft:tall_grass',
                                               'minecraft:fern', 'minecraft:large_fern', 'minecraft:dead_bush', 'minecraft:sweet_berry_bush'],
        ('blocks', 'vulture_perch_blocks'): ['#minecraft:logs', '#minecraft:leaves', 'minecraft:dead_bush'],
        ('blocks', 'cattail_placeable'): ['minecraft:grass_block', 'minecraft:dirt', 'minecraft:coarse_dirt', 'minecraft:podzol',
                                          'minecraft:sand', 'minecraft:clay', 'minecraft:gravel'],
        ('blocks', 'alligator_egg_layable_on'): ['minecraft:grass_block', 'minecraft:dirt', 'minecraft:coarse_dirt', 'minecraft:podzol',
                                                 'minecraft:sand', 'minecraft:clay'],
        ('blocks', 'tortoise_egg_layable_on'): ['minecraft:grass_block', 'minecraft:dirt', 'minecraft:coarse_dirt', 'minecraft:sand',
                                                'minecraft:red_sand', 'minecraft:podzol'],
        ('items', 'hyena_food_items'): ['minecraft:beef', 'minecraft:porkchop', 'minecraft:mutton', 'minecraft:chicken',
                                        'minecraft:rotten_flesh', 'naturalist:venison', 'naturalist:duck', 'naturalist:drumstick'],
        ('items', 'ostrich_food_items'): ['minecraft:wheat_seeds', 'minecraft:melon_seeds', 'minecraft:pumpkin_seeds',
                                          'minecraft:beetroot_seeds', 'naturalist:grub'],
        ('items', 'bear_tempt_items'): ['minecraft:sweet_berries', 'minecraft:honeycomb', 'minecraft:honey_bottle', 'minecraft:salmon',
                                        'minecraft:cod'],
        ('items', 'snake_tempt_items'): ['minecraft:egg', 'naturalist:duck_egg'],
        ('items', 'snake_tame_items'): ['minecraft:egg', 'naturalist:duck_egg'],
        ('items', 'bird_food_items'): ['minecraft:wheat_seeds', 'minecraft:melon_seeds', 'minecraft:pumpkin_seeds',
                                       'minecraft:beetroot_seeds', 'minecraft:sweet_berries'],
        ('items', 'giraffe_food_items'): ['minecraft:hay_block', '#minecraft:leaves'],
        ('items', 'boar_food_items'): ['minecraft:carrot', 'minecraft:potato', 'minecraft:beetroot', 'minecraft:apple'],
        ('items', 'alligator_food_items'): ['minecraft:beef', 'minecraft:porkchop', 'minecraft:chicken', 'minecraft:cod',
                                            'minecraft:salmon', 'naturalist:catfish', 'naturalist:bass'],
        ('items', 'lizard_tempt_items'): ['naturalist:grub', 'minecraft:spider_eye'],
        ('items', 'tortoise_tempt_items'): ['minecraft:melon_slice', 'minecraft:cactus', 'minecraft:kelp', 'minecraft:sweet_berries'],
        ('items', 'duck_food_items'): ['minecraft:wheat_seeds', 'minecraft:bread', 'naturalist:duckweed'],
        ('entity_types', 'ostrich_predators'): ['naturalist:lion', 'naturalist:hyena'],
        ('entity_types', 'bear_hostiles'): ['minecraft:fox', 'minecraft:rabbit', 'naturalist:deer', 'naturalist:boar'],
        ('entity_types', 'snake_hostiles'): ['minecraft:rabbit', 'minecraft:chicken', 'naturalist:bluejay', 'naturalist:canary',
                                             'naturalist:cardinal', 'naturalist:robin', 'naturalist:lizard'],
        ('entity_types', 'deer_predators'): ['minecraft:wolf', 'naturalist:bear', 'naturalist:lion'],
        ('entity_types', 'lion_hostiles'): ['naturalist:zebra', 'naturalist:giraffe', 'naturalist:boar', 'naturalist:deer'],
        ('entity_types', 'vulture_hostiles'): ['minecraft:rabbit', 'naturalist:lizard', 'naturalist:snake'],
        ('entity_types', 'catfish_hostiles'): ['minecraft:cod', 'minecraft:salmon', 'minecraft:tropical_fish', 'naturalist:bass'],
        ('entity_types', 'alligator_hostiles'): ['minecraft:chicken', 'minecraft:rabbit', 'naturalist:duck', 'naturalist:boar',
                                                 'naturalist:catfish', 'naturalist:bass'],
        ('entity_types', 'boar_hostiles'): ['minecraft:rabbit'],
        ('entity_types', 'animal_crate_blacklist'): ['minecraft:ender_dragon', 'minecraft:wither', 'minecraft:player'],
    }
    for (kind, name), values in tags.items():
        write(os.path.join(DATA, 'tags', kind, name + '.json'), {'replace': False, 'values': values})


if __name__ == '__main__':
    generate_entities()
    generate_items_and_blocks()
    generate_sounds()
    generate_lang()
    generate_data()
    print('done')
