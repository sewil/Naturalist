"""Generates the port's own assets and data.

Naturalist's code is MIT, but its art, sounds and data files are "All Rights Reserved", so this port ships none of
them. Everything here is original to the port:

- art (tools/art/build.py): box models for GeckoLib with the bones the code looks up, animations with the names the
  code plays, painted textures, and item and block models and textures,
- sounds.json, which points each sound event at our own sounds (built by tools/sounds/build.py from public-domain
  recordings) or, where there are none, at a fitting vanilla sound,
- English names, and the loot tables, recipes and tags the code expects.

Run from the repository root:  python tools/generate_assets.py
Previews of the animals:        python tools/art/preview.py <output folder> mammals reptiles small
"""
import json
import os
import re
import sys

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


# ---------------------------------------------------------------- read the code

def read(path):
    with open(os.path.join(SRC, path), encoding='utf-8') as f:
        return f.read()


def registered(path, pattern):
    return re.findall(pattern, read(path))


BLOCKS = ['chrysalis', 'duckweed', 'glow_goop', 'animal_crate', 'cattail', 'tortoise_egg', 'alligator_egg', 'teddy_bear',
          'ostrich_egg']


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
    # Each event is registered as naturalist:<name> but plays as naturalist:<location> (e.g. snake_hiss and
    # entity.snake.hiss), so sounds.json lists it under both.
    pairs = registered(os.path.join('core', 'registry', 'NaturalistSoundEvents.java'),
                       r'registerSoundEvent\("([a-z_.]+)".*?MOD_ID, "([a-z_.]+)"')
    sounds = {}
    own = os.path.join(ASSETS, 'sounds')
    for name, location in pairs:
        folder = os.path.join(own, name)
        if os.path.isdir(folder):   # our own sounds, from tools/sounds/build.py
            files = sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.ogg'))
            plays = [f'naturalist:{name}/{f}' for f in files]
        else:
            plays = [{'name': 'minecraft:' + vanilla_sound(name), 'type': 'event'}]
        entry = {'sounds': plays, 'subtitle': 'subtitles.naturalist.' + name}
        sounds[name] = entry
        sounds[location] = entry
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
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art'))
    import build
    if build.main():
        sys.exit('The art does not match the code (see above).')
    generate_sounds()
    generate_lang()
    generate_data()
    print('done')
