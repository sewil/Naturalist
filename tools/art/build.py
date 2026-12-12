"""Writes the port's art: entity models, animations and textures, item and block models and textures.

All of it is drawn by this code (see mammals.py, reptiles.py, small.py, sprites.py); none of it comes from upstream.
Checks it against the code: every bone a model class looks up, every animation an entity plays, and every
texture a renderer uses must exist.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import mammals  # noqa: E402
import reptiles  # noqa: E402
import small  # noqa: E402
import sprites as sp  # noqa: E402
from core import animation_file, Image  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'src', 'main', 'java', 'com', 'starfish_studios', 'naturalist')
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'naturalist')

ANIMALS = mammals.ANIMALS + reptiles.ANIMALS + small.ANIMALS
# Animation files shared between models (the moth plays the butterfly's).
SHARED_ANIMATIONS = {'moth': 'butterfly'}


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, Image):
        content = content.png()
    if isinstance(content, (dict, list)):
        content = json.dumps(content, indent=2) + '\n'
    with open(path, 'wb' if isinstance(content, bytes) else 'w', **({} if isinstance(content, bytes) else {'encoding': 'utf-8', 'newline': '\n'})) as f:
        f.write(content)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


# ---------------------------------------------------------------- what the code needs


def code_requirements():
    """model name -> (bones looked up, animation file); animation file -> names played; texture paths used."""
    models = {}
    for f in sorted(os.listdir(os.path.join(SRC, 'client', 'model'))):
        s = read(os.path.join(SRC, 'client', 'model', f))
        geo = re.findall(r'"geo/([a-z_]+)\.geo\.json"', s)
        anim = re.findall(r'"animations/([a-z_]+)\.animation\.json"', s)
        if geo:
            models[geo[0]] = (set(re.findall(r'getBone\("([^"]+)"\)', s)), anim[0] if anim else None, f[:-len('Model.java')])
    played = {}
    for geo, (_, anim, entity) in models.items():
        path = os.path.join(SRC, 'common', 'entity', entity + '.java')
        if os.path.exists(path):
            names = set(re.findall(r'\.(?:loop|playOnce|playAndHold|addAnimation|thenLoop|thenPlay)\("([^"]+)"', read(path)))
            played.setdefault(anim, set()).update(names)
    textures = set()
    for dirpath, _, files in os.walk(os.path.join(SRC, 'client')):
        for f in files:
            textures.update(re.findall(r'"(textures/entity/[^"]+\.png)"', read(os.path.join(dirpath, f))))
    return models, played, textures


# ---------------------------------------------------------------- entities


def build_entities():
    models, played, needed_textures = code_requirements()
    written_textures = set()
    problems = []
    for fn in ANIMALS:
        model, textures, anims = fn()
        model.pack()
        write(os.path.join(ASSETS, 'geo', model.name + '.geo.json'), model.geo())
        for path, skin in textures.items():
            write(os.path.join(ASSETS, path), model.paint(skin))
            written_textures.add(path)
        anim_file = SHARED_ANIMATIONS.get(model.name, model.name)
        if anim_file == model.name:
            write(os.path.join(ASSETS, 'animations', anim_file + '.animation.json'), animation_file(anims))
            missing = played.get(anim_file, set()) - set(anims)
            if missing:
                problems.append('%s: animations the code plays are missing: %s' % (anim_file, sorted(missing)))
        bones = {b.name for b in model.bones}
        if model.name in models:
            missing = models[model.name][0] - bones
            if missing:
                problems.append('%s: bones the model class looks up are missing: %s' % (model.name, sorted(missing)))
        for a in anims.values():
            for bone in a.tracks:
                if bone not in bones:
                    problems.append('%s: an animation moves the unknown bone %s' % (model.name, bone))
    write(os.path.join(ASSETS, 'textures', 'entity', 'zebra.png'), sp.zebra())
    written_textures.add('textures/entity/zebra.png')
    for geo in models:
        if not os.path.exists(os.path.join(ASSETS, 'geo', geo + '.geo.json')):
            problems.append('no model for ' + geo)
    for path in sorted(needed_textures - written_textures):
        problems.append('texture used by the code but not drawn: ' + path)
    return problems


# ---------------------------------------------------------------- items


def item_sprites():
    return {
        'cattail_fluff': sp.cattail_fluff(),
        'duck_egg': sp.egg_item(0xC8D8C0, 0x9AB0A0),
        'cooked_egg': sp.fried_egg(),
        'antler': sp.antler(),
        'glow_goop': sp.glow_goop(),
        'duck': sp.whole_bird(0xE8B8A0),
        'cooked_duck': sp.whole_bird(0xB0703A, True),
        'venison': sp.steak(0xB83A34, 0xF0D0C8),
        'cooked_venison': sp.steak(0x7A4A2A, 0xA87050, True),
        'lizard_tail': sp.tail_item(0x5E9A3A),
        'cooked_lizard_tail': sp.tail_item(0x9A6A2A, True),
        'bear_fur': sp.pelt(0x6B4428, 0x4E301B),
        'reptile_hide': sp.pelt(0x4E5B2E, 0x8A9A5A, 'scales'),
        'caterpillar': sp.caterpillar_item(),
        'bug_net': sp.bug_net(),
        'snail_bucket': sp.bucket((0x3A6AC0, 0x8A5A30)),
        'snail_shell': sp.snail_shell(),
        'grub': sp.grub(),
        'grub_on_a_stick': sp.grub_on_a_stick(),
        'drumstick': sp.drumstick(0xE8B8A0),
        'cooked_drumstick': sp.drumstick(0xB0703A, True),
        'catfish_bucket': sp.bucket((0x3A6AC0, 0x5A5040)),
        'catfish': sp.fish_item(0x5A5040, 0xC8C0A8, 0x3E3628, whiskers=True),
        'cooked_catfish': sp.fish_item(0x9A6A3A, 0xC89A6A, 0x6A4A2A, whiskers=True),
        'bass_bucket': sp.bucket((0x3A6AC0, 0x6F7A3C)),
        'bass': sp.fish_item(0x6F7A3C, 0xE8E8D0, 0x5A6430, stripe=0x3E4420),
        'cooked_bass': sp.fish_item(0xA0783A, 0xC8A06A, 0x7A5A2A),
        'chrysalis': sp.chrysalis_item(),
        'duckweed': sp.duckweed_item(),
        'cattail': sp.cattail_item(),
        'tortoise_egg': sp.egg_item(0xEDE6D4, 0xC8BCA0),
        'alligator_egg': sp.egg_item(0xF0EEE4),
        'ostrich_egg': sp.egg_item(0xF2E8D4, 0xDCCCB0, big=True),
    }


BUTTERFLIES = [('cabbage_white', 0xF2F2EA, 0x333333), ('monarch', 0xE5852A, 0x1A1410), ('clouded_yellow', 0xF0C830, 0x3A2A14),
               ('swallowtail', 0xF0E070, 0x1A1614), ('blue_morpho', 0x1E7FE0, 0x101014)]
MOTHS = [('polyphemus', 0xB58A5A, 0xE6C43C), ('domestic_silk', 0xEAE4D4, 0xC4BCA8)]


def build_items():
    items = re.findall(r'register\w*\("([a-z_]+)"', read(os.path.join(SRC, 'core', 'registry', 'NaturalistItems.java')))
    items += ['cattail', 'tortoise_egg', 'alligator_egg', 'teddy_bear', 'ostrich_egg']
    models = os.path.join(ASSETS, 'models', 'item')
    textures = os.path.join(ASSETS, 'textures', 'item')
    sprites = item_sprites()
    problems = []
    generated = lambda tex: {'parent': 'minecraft:item/generated', 'textures': {'layer0': tex}}
    for item in items:
        path = os.path.join(models, item + '.json')
        if item.endswith('_spawn_egg'):
            write(path, {'parent': 'minecraft:item/template_spawn_egg'})
        elif item in ('animal_crate', 'teddy_bear'):
            write(path, {'parent': 'naturalist:block/' + item})
        elif item in ('butterfly', 'moth'):
            variants = BUTTERFLIES if item == 'butterfly' else MOTHS
            step = 1.0 / 5 if item == 'butterfly' else 1.0 / 2
            overrides = []
            for k, (vname, wing, accent) in enumerate(variants):
                name = '%s_%s' % (item, vname)
                write(os.path.join(textures, name + '.png'), sp.butterfly_item(wing, accent))
                write(os.path.join(models, name + '.json'), generated('naturalist:item/' + name))
                if k:
                    overrides.append({'predicate': {'variant': round(k * step, 4)}, 'model': 'naturalist:item/' + name})
            base = generated('naturalist:item/%s_%s' % (item, variants[0][0]))
            base['overrides'] = overrides
            write(path, base)
        elif item in sprites:
            write(os.path.join(textures, item + '.png'), sprites[item])
            write(path, generated('naturalist:item/' + item))
        else:
            problems.append('no sprite for item ' + item)
    return problems


# ---------------------------------------------------------------- blocks


def element(frm, to, tex, uv=None):
    faces = {}
    for d in ('north', 'south', 'east', 'west', 'up', 'down'):
        face = {'texture': tex}
        if uv:
            face['uv'] = uv
        faces[d] = face
    return {'from': list(frm), 'to': list(to), 'faces': faces}


def block_model(textures, elements, parent='minecraft:block/block'):
    return {'parent': parent, 'textures': textures, 'elements': elements}


EGGS = {
    'tortoise_egg': ((4, 5, 4), [(6, 5), (2, 9), (10, 10), (9, 2)], 0xEDE6D4, 0xC8BCA0),
    'alligator_egg': ((4, 4, 6), [(6, 4), (1, 9), (10, 9), (11, 1)], 0xF0EEE4, 0xD8D4C4),
    'ostrich_egg': ((6, 7, 6), [(5, 5), (0, 10), (10, 10), (10, 0)], 0xF2E8D4, 0xDCCCB0),
}


def build_blocks():
    bs = os.path.join(ASSETS, 'blockstates')
    bm = os.path.join(ASSETS, 'models', 'block')
    bt = os.path.join(ASSETS, 'textures', 'block')

    # animal crate
    write(os.path.join(bt, 'animal_crate_side.png'), sp.planks_crate())
    write(os.path.join(bt, 'animal_crate_top.png'), sp.planks_crate(top=True))
    write(os.path.join(bm, 'animal_crate.json'), {'parent': 'minecraft:block/cube_bottom_top', 'textures': {
        'side': 'naturalist:block/animal_crate_side', 'top': 'naturalist:block/animal_crate_top', 'bottom': 'naturalist:block/animal_crate_top'}})
    write(os.path.join(bs, 'animal_crate.json'), {'variants': {'': {'model': 'naturalist:block/animal_crate'}}})

    # cattail (two blocks tall)
    write(os.path.join(bt, 'cattail_bottom.png'), sp.cattail_block(False))
    write(os.path.join(bt, 'cattail_top.png'), sp.cattail_block(True))
    for half in ('bottom', 'top'):
        write(os.path.join(bm, 'cattail_%s.json' % half), {'parent': 'minecraft:block/cross', 'textures': {'cross': 'naturalist:block/cattail_' + half}})
    write(os.path.join(bs, 'cattail.json'), {'variants': {'half=lower': {'model': 'naturalist:block/cattail_bottom'},
                                                          'half=upper': {'model': 'naturalist:block/cattail_top'}}})

    # duckweed
    write(os.path.join(bt, 'duckweed.png'), sp.duckweed_block())
    write(os.path.join(bm, 'duckweed.json'), {'parent': 'minecraft:block/thin_block', 'textures': {
        'particle': 'naturalist:block/duckweed', 'texture': 'naturalist:block/duckweed'}, 'elements': [
        {'from': [0, 0.25, 0], 'to': [16, 0.25, 16], 'faces': {'up': {'uv': [16, 16, 0, 0], 'texture': '#texture'},
                                                            'down': {'uv': [16, 0, 0, 16], 'texture': '#texture'}}}]})
    write(os.path.join(bs, 'duckweed.json'), {'variants': {'': [{'model': 'naturalist:block/duckweed', 'y': y} for y in (0, 90, 180, 270)]}})

    # glow goop: 1 to 3 layers
    write(os.path.join(bt, 'glow_goop.png'), sp.solid(0xD0E848, 0xF0FF90, 0.2, 5))
    variants = {}
    for goop in (1, 2, 3):
        name = 'glow_goop_%d' % goop
        elems = [element((3, 0, 3), (13, goop, 13), '#goop')]
        if goop > 1:
            elems.append(element((5, goop, 5), (11, goop + 1, 11), '#goop'))
        write(os.path.join(bm, name + '.json'), block_model({'goop': 'naturalist:block/glow_goop', 'particle': 'naturalist:block/glow_goop'}, elems))
        variants['goop=%d' % goop] = {'model': 'naturalist:block/' + name}
    write(os.path.join(bs, 'glow_goop.json'), {'variants': variants})

    # chrysalis: hangs on the side of a log, grows with age
    write(os.path.join(bt, 'chrysalis.png'), sp.solid(0x7A9A4A, 0xE0C050, 0.06, 6))
    write(os.path.join(bt, 'chrysalis_ripe.png'), sp.solid(0x4A5A3A, 0xD88A2A, 0.25, 7))
    sizes = [(4, 5), (6, 7), (8, 9), (8, 9)]
    variants = {}
    for age, (w, h) in enumerate(sizes):
        name = 'chrysalis_%d' % age
        lo = (16 - w) / 2
        tex = 'naturalist:block/' + ('chrysalis_ripe' if age == 3 else 'chrysalis')
        elems = [element((lo, 12 - h, 1), (lo + w, 12, 1 + w), '#pod'),
                 element((7.5, 12, 1), (8.5, 14, 2), '#silk')]
        write(os.path.join(bm, name + '.json'), block_model({'pod': tex, 'silk': 'minecraft:block/white_wool', 'particle': tex}, elems))
        for facing, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            v = {'model': 'naturalist:block/' + name}
            if y:
                v['y'] = y
            variants['age=%d,facing=%s' % (age, facing)] = v
    write(os.path.join(bs, 'chrysalis.json'), {'variants': variants})

    # eggs, like turtle eggs: 1 to 4 eggs, cracking as they hatch
    for egg, ((w, h, d), spots, col, accent) in EGGS.items():
        variants = {}
        for hatch in (0, 1, 2):
            tex = 'naturalist:block/%s%s' % (egg, ('', '_slightly_cracked', '_very_cracked')[hatch])
            write(os.path.join(ASSETS, 'textures', tex.split(':')[1] + '.png'), sp.egg_block(col, accent, hatch))
            for eggs in (1, 2, 3, 4):
                name = '%s_%d_%d' % (egg, eggs, hatch)
                elems = []
                for (x, z) in spots[:eggs]:
                    x, z = min(x, 16 - w), min(z, 16 - d)
                    elems.append(element((x, 0, z), (x + w, h, z + d), '#egg'))
                write(os.path.join(bm, name + '.json'), block_model({'egg': tex, 'particle': tex}, elems))
                variants['eggs=%d,hatch=%d' % (eggs, hatch)] = [{'model': 'naturalist:block/' + name, 'y': y} for y in (0, 90, 180, 270)]
        write(os.path.join(bs, egg + '.json'), {'variants': variants})

    # teddy bear, facing the player who placed it
    write(os.path.join(bt, 'teddy_bear.png'), sp.teddy_texture())
    fur, light = 'naturalist:block/teddy_bear', 'naturalist:block/teddy_bear_muzzle'
    write(os.path.join(bt, 'teddy_bear_muzzle.png'), sp.solid(0xE0C090, 0xD0B080, 0.1, 8))
    face = sp.solid(0xA0703C, 0x8A5E30, 0.15, 9)
    for (x, y) in ((5, 5), (10, 5)):
        face.put(x, y, 0x141010)
        face.put(x, y + 1, 0x141010)
    write(os.path.join(bt, 'teddy_bear_face.png'), face)
    elems = [
        element((5, 0, 6), (11, 7, 11), '#fur'),
        element((5.5, 7, 5.5), (10.5, 12, 10.5), '#fur'),
        element((7, 8, 4.5), (9, 10, 5.5), '#muzzle'),
        element((5, 11.5, 7), (6.5, 13, 8), '#fur'),
        element((9.5, 11.5, 7), (11, 13, 8), '#fur'),
        element((3.5, 3, 7), (5, 7, 9), '#fur'),
        element((11, 3, 7), (12.5, 7, 9), '#fur'),
        element((5, 0, 3.5), (7.5, 2.5, 7), '#fur'),
        element((8.5, 0, 3.5), (11, 2.5, 7), '#fur'),
    ]
    elems[1]['faces']['north'] = {'texture': '#face', 'uv': [3, 3, 13, 13]}
    for e in elems:
        if e['faces']['north']['texture'] == '#muzzle':
            break
    model = block_model({'fur': fur, 'muzzle': light, 'face': 'naturalist:block/teddy_bear_face', 'particle': fur}, elems)
    model['display'] = {'gui': {'rotation': [30, 225, 0], 'translation': [0, 1, 0], 'scale': [0.9, 0.9, 0.9]}}
    write(os.path.join(bm, 'teddy_bear.json'), model)
    write(os.path.join(bs, 'teddy_bear.json'), {'variants': {
        'facing=north': {'model': 'naturalist:block/teddy_bear'}, 'facing=east': {'model': 'naturalist:block/teddy_bear', 'y': 90},
        'facing=south': {'model': 'naturalist:block/teddy_bear', 'y': 180}, 'facing=west': {'model': 'naturalist:block/teddy_bear', 'y': 270}}})
    return []


def clean():
    """Removes generated art from earlier runs, so renamed files don't linger."""
    import shutil
    for sub in ('geo', 'animations', 'textures', 'blockstates', 'models'):
        shutil.rmtree(os.path.join(ASSETS, sub), ignore_errors=True)


def main():
    clean()
    problems = build_entities() + build_items() + build_blocks()
    for p in problems:
        print('PROBLEM:', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
