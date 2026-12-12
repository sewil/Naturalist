"""Reptiles and the snail: alligator, lizard, lizard tail, tortoise, snake, snail, caterpillar."""
import math

from core import Model, Anim, wave, hold, bump, const, rgb, mix
from paints import (flat, fur, scales, under, over, spots, stripes, patches, bands, mark, side_eye, front_eyes, front_rows,
                    face_is, front_tip, low, high, both, either)
import rigs

EYE = 0x16110D
WHITE = 0xF0ECE4


# ---------------------------------------------------------------- alligator

def alligator():
    m = Model('alligator')
    body = m.bone('body', 'root', (0, 6, 0))
    body.box(-6, 3, -10, 12, 6, 20, 'skin')
    body.box(-3, 9, -9, 6, 1, 18, 'ridge')
    rigs.legs4(m, body, 7, -9, 6, 3, 5, 'leg')
    head = m.bone('head', body, (0, 6, -10))
    head.box(-5, 3, -17, 10, 5, 7, 'head')
    head.box(-4, 8, -15, 2, 1, 2, 'eye')
    head.box(2, 8, -15, 2, 1, 2, 'eye')
    head.box(-3.5, 5, -27, 7, 3, 10, 'snout')
    jaw = m.bone('jaw', head, (0, 5, -17))
    jaw.box(-3.5, 3, -27, 7, 2, 10, 'jaw')
    tail = m.bone('tail', body, (0, 6, 10))
    tail.box(-4, 3, 10, 8, 5, 10, 'skin')
    tail.box(-2, 8, 10, 4, 1, 10, 'ridge')
    tail2 = m.bone('tail2', tail, (0, 5.5, 20))
    tail2.box(-2.5, 3.5, 20, 5, 4, 10, 'skin')
    tail2.box(-0.5, 7.5, 20, 1, 1, 10, 'ridge')
    tail3 = m.bone('tail3', tail2, (0, 5, 30))
    tail3.box(-1.5, 3.5, 30, 3, 3, 9, 'skin')

    def skin(top, belly, band=None):
        base = under(scales(top), flat(belly, 0.04), 0.25)
        if band:
            base = stripes(base, band, period=6, width=2, axis=lambda p: p[2], wobble=0.5)
        teeth = lambda x: x.side and ((x.cube.mat == 'snout' and x.ly < 1) or (x.cube.mat == 'jaw' and x.ly > 1)) and x.i % 2 == 0
        return {
            'skin': base,
            'ridge': scales(top, light=0.2),
            'leg': scales(top),
            'head': base,
            'eye': mark(flat(0xD8B020), (lambda x: x.face in ('right', 'left', 'front') and x.i == 1 and x.j == 0, EYE)),
            'snout': mark(scales(top), (teeth, WHITE), (lambda x: x.face == 'top' and x.lz < 2 and x.from_mid in (1, 1.5, 2), 0x2A2A1A)),
            'jaw': mark(under(scales(top), flat(belly), 0.5), (teeth, WHITE)),
        }

    textures = {
        'textures/entity/alligator.png': skin(0x4A5A2E, 0xC8C08A),
        'textures/entity/baby_alligator.png': skin(0x5E7036, 0xD8D0A0, band=0xC8B848),
    }
    tail_wave = lambda a, amp: a.rot('tail', y=wave(amp, 0)).rot('tail2', y=wave(amp, 0.15)).rot('tail3', y=wave(amp, 0.3))
    swim = Anim(1.2)
    for leg in rigs.LEGS:
        swim.rot(leg, x=const(70))
    tail_wave(swim, 20)
    anims = {
        'walk': tail_wave(rigs.walk(1.1, 30, head='head', body=None).rot('body', y=wave(5)), 10),
        'swim': swim,
        'idle': tail_wave(Anim(4.0).rot('jaw', x=bump(15, 0.5, 0.8)), 6),
        'bite': Anim(0.6, loop=False).rot('jaw', x=lambda t: 45 * bump(1, 0.0, 0.7)(t)).rot('head', x=lambda t: -20 * bump(1, 0.0, 0.7)(t)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- lizard

def lizard():
    m = Model('lizard')
    body = m.bone('body', 'root', (0, 3, 0))
    body.box(-2.5, 1, -5, 5, 3, 10, 'skin')
    rigs.legs4(m, body, 3.5, -4, 2, 2, 2, 'leg')
    head = m.bone('head', body, (0, 2.5, -5))
    head.box(-2.5, 1, -9, 5, 3, 4, 'head')
    head.box(-1.5, 1, -11, 3, 2, 2, 'snout')
    tail = m.bone('tail', body, (0, 2.5, 5))
    tail.box(-1.5, 1, 5, 3, 2, 6, 'tail')
    tip = m.bone('tail_tip', tail, (0, 2, 11))
    tip.box(-1, 1, 11, 2, 1, 6, 'tail')
    for name in ('basilisk_body', 'basilisk_tail', 'beardie_head', 'beardie_body', 'gecko'):
        m.bone(name, body, (0, 2, 0))

    def skin(top, belly, pattern=None, tail_rings=None, beard=None):
        base = scales(top, light=0.06)
        if pattern == 'spots':
            base = spots(base, 0x2A2418, scale=1.2, thresh=0.72)
        elif pattern == 'stripes':
            base = stripes(base, 0xD8C090, period=3, width=1, axis=lambda p: abs(p[0]) * 3, wobble=0)
        body_p = under(base, flat(belly), 0.3)
        tail_p = body_p if not tail_rings else stripes(body_p, tail_rings, period=3, width=1, axis=lambda p: p[2], wobble=0)
        head_p = mark(body_p, (side_eye(0, 1), EYE))
        if beard:
            head_p = mark(head_p, (lambda x: (x.face == 'bottom' or (x.side and x.ly < 1)) and (x.i + x.j) % 2 == 0, beard))
        return {'skin': body_p, 'head': head_p, 'snout': mark(body_p, (front_rows(0, 1, 0.5), 0x2A2418)),
                'leg': scales(top), 'tail': tail_p}

    textures = {
        'textures/entity/lizard/green.png': skin(0x5E9A3A, 0xC8D890, 'spots'),
        'textures/entity/lizard/brown.png': skin(0x7A5A3A, 0xC8B080, 'stripes'),
        'textures/entity/lizard/beardie.png': skin(0xC8A060, 0xE8D0A0, 'spots', beard=0x6A4A28),
        'textures/entity/lizard/leopard_gecko.png': skin(0xE8C060, 0xF2E8D0, 'spots', tail_rings=0xF2EEE6),
    }
    anims = {
        'walk': rigs.walk(0.5, 35, head='head').rot('body', y=wave(6)).rot('tail', y=wave(15, 0.2)).rot('tail_tip', y=wave(15, 0.35)),
        'sit': Anim(3.0).rot('head', x=wave(4, 0, 1, -8)).rot('tail', y=wave(5)).rot('tail_tip', y=wave(8, 0.2)),
    }
    return m, textures, anims


def lizard_tail():
    m = Model('lizard_tail')
    tail = m.bone('tail', 'root', (0, 1, -3))
    tail.box(-1.5, 0, -3, 3, 2, 6, 'tail')
    tip = m.bone('tail_tip', tail, (0, 1, 3))
    tip.box(-1, 0, 3, 2, 1, 6, 'tail')
    textures = {
        'textures/entity/lizard/green_tail.png': {'tail': under(scales(0x5E9A3A), flat(0xC8D890), 0.3)},
        'textures/entity/lizard/brown_tail.png': {'tail': under(scales(0x7A5A3A), flat(0xC8B080), 0.3)},
        'textures/entity/lizard/pink_tail.png': {'tail': stripes(scales(0xE0909A), 0xF5C8C8, period=3, width=1, axis=lambda p: p[2], wobble=0)},
    }
    anims = {'lizard_tail.flip': Anim(0.5).rot('tail', y=wave(35, 0, 2)).rot('tail_tip', y=wave(45, 0.2, 2)).pos('tail', y=bump(1.5, 0, 0.5))}
    return m, textures, anims


# ---------------------------------------------------------------- tortoise

def tortoise():
    m = Model('tortoise')
    body = m.bone('body', 'root', (0, 6, 0))
    body.box(-8, 3, -9, 16, 6, 18, 'shell')
    body.box(-6, 9, -7, 12, 3, 14, 'shell_top')
    body.box(-7, 2, -8, 14, 1, 16, 'plastron')
    rigs.legs4(m, body, 5.5, -8, 5, 4, 4, 'leg')
    head = m.bone('head', body, (0, 5, -9))
    head.box(-2.5, 3, -15, 5, 5, 7, 'head')
    tail = m.bone('tail', body, (0, 4, 9))
    tail.box(-1, 3, 9, 2, 2, 2, 'leg')

    def skin(shell, line, centre=None):
        line_c = rgb(line)
        centre_c = rgb(centre) if centre else None
        base = flat(shell, 0.06)

        def plates(x):
            # scutes: a brick-like grid of plates with a lighter middle
            px, py, pz = x.p
            u = px if x.face in ('top', 'bottom', 'front', 'back') else pz
            v = pz if x.face in ('top', 'bottom') else py
            row = math.floor(v / 4)
            uu = (u + (2 if row % 2 else 0)) % 4
            vv = v % 4
            if uu < 1 or vv < 1:
                return line_c
            if centre_c and 1.5 < uu < 3.5 and 1.5 < vv < 3.5:
                return mix(centre_c, base(x), 0.4)
            return base(x)
        return {
            'shell': mark(plates, (low(1), flat(line))),
            'shell_top': plates,
            'plastron': flat(0xC8B88A),
            'leg': scales(0x8A8466, light=0.1),
            'head': mark(scales(0x8A8466, light=0.06), (side_eye(1, 2), EYE), (front_rows(3, 1, 1.5), 0x3A3626)),
        }

    def mask(color):
        def head(x):
            if x.face in ('front', 'left', 'right', 'back') and x.from_top in (1, 2) or (x.face == 'top' and x.lz < 1):
                if x.side and x.from_top == 1 and x.from_front == 2:
                    return (240, 236, 228)
                return color
            return None
        return {'head': head}

    textures = {
        'textures/entity/tortoise/green.png': skin(0x5E6A3A, 0x3A4022, 0xA0A060),
        'textures/entity/tortoise/brown.png': skin(0x7A5A36, 0x4A3420, 0xB08A50),
        'textures/entity/tortoise/black.png': skin(0x2E2A26, 0x1A1816, 0xD8C060),
        'textures/entity/tortoise/donatello.png': mask((122, 58, 154)),
        'textures/entity/tortoise/leonardo.png': mask((42, 74, 176)),
        'textures/entity/tortoise/michelangelo.png': mask((224, 128, 26)),
        'textures/entity/tortoise/raphael.png': mask((192, 32, 30)),
    }
    hide = Anim(1.0).pos('head', z=const(6)).pos('body', y=const(-2))
    for leg in rigs.LEGS:
        hide.pos(leg, y=const(2.5))
    sit = Anim(2.0).pos('body', y=const(-2)).rot('head', x=wave(3, 0, 1))
    dig = Anim(0.8).rot('leg_fl', x=wave(-35)).rot('leg_fr', x=wave(-35, 0.5)).rot('head', x=const(12))
    anims = {
        'tortoise.walk': rigs.walk(1.8, 18, head='head', body='body', head_amp=4),
        'tortoise.hide': hide,
        'tortoise.sit': sit,
        'tortoise.dig': dig,
        'tortoise.hurt': Anim(0.5, loop=False).rot('body', z=wave(6, 0, 2)).pos('head', z=bump(3, 0, 1)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- snake

def snake():
    m = Model('snake')
    body = m.bone('body', 'root', (0, 1.5, 0))
    body.box(-1.5, 0, -4, 3, 3, 8, 'skin')
    head = m.bone('head', body, (0, 1.5, -4))
    head.box(-2, 0, -9, 4, 3, 5, 'head')
    tongue = m.bone('tongue', head, (0, 1, -9))
    tongue.box(-1, 0.5, -11, 2, 0, 3, 'tongue')
    tail = m.bone('tail', body, (0, 1.5, 4))
    tail.box(-1.5, 0, 4, 3, 3, 8, 'skin')
    tail2 = m.bone('tail2', tail, (0, 1.5, 12))
    tail2.box(-1.5, 0, 12, 3, 3, 8, 'skin')
    tail3 = m.bone('tail3', tail2, (0, 1, 20))
    tail3.box(-1, 0, 20, 2, 2, 8, 'skin')
    tail4 = m.bone('tail4', tail3, (0, 1, 28))
    tail4.box(-1, 0, 28, 2, 2, 3, 'rattle')

    def skin(top, belly, pattern):
        if pattern == 'diamonds':
            base = mark(scales(top), (lambda x: x.face in ('top', 'left', 'right') and
                                      abs(((x.p[2] + 40) % 6) - 3) + abs(x.p[0]) < 2.2, flat(0x4A3420)))
        elif pattern == 'coral':
            base = bands(None, [(0xC0201E, 3), (0x141414, 1), (0xE8C830, 1), (0x141414, 1)], axis=lambda p: p[2] + 40)
        else:
            base = mark(scales(top), (lambda x: x.face in ('top',) and int(x.p[2] + 40) % 4 < 2 and abs(x.p[0]) < 1, flat(0x2E3A1C)))
        body_p = under(base, flat(belly), 0.2)
        return {
            'skin': body_p,
            'head': mark(base, (side_eye(1, 1), 0xD8B020), (lambda x: x.side and x.from_top == 1 and x.from_front == 1 and x.face, EYE),
                         (front_rows(2, 1, 1.5), 0x2A2418)),
            'tongue': flat(0xC02040),
            'rattle': stripes(flat(0xD8C8A8), 0x9A8A6A, period=1, width=0.5, axis=lambda p: p[2] * 2, wobble=0),
        }

    textures = {
        'textures/entity/snake/snake.png': skin(0x5E7A3A, 0xD8D8A0, 'plain'),
        'textures/entity/snake/coral_snake.png': skin(0xC0201E, 0xE8C830, 'coral'),
        'textures/entity/snake/rattlesnake.png': skin(0xB59B6A, 0xE8D8B0, 'diamonds'),
        # drawn over any snake while it sleeps: closed eyes
        'textures/entity/snake/snake_sleep.png': {'head': lambda x: (0x2A, 0x2A, 0x22) if x.side and x.from_top == 1 and x.from_front <= 2 else None},
    }
    m.preview_hidden.append('tail4')
    segs = ('body', 'tail', 'tail2', 'tail3')
    move = Anim(1.2).rot('head', y=wave(-12, 0))
    for k, s in enumerate(segs):
        move.rot(s, y=wave(25 if k else 15, 0.12 * k))
    climb = Anim(1.2).rot('body', x=const(-50)).rot('head', x=const(40))
    for k, s in enumerate(segs[1:]):
        climb.rot(s, y=wave(15, 0.12 * k))
    coil = Anim(3.0).rot('head', y=const(-40), x=const(5))
    for k, s in enumerate(segs[1:]):
        coil.rot(s, y=const(-75))
    coil.pos('body', y=wave(0.1, 0, 1))
    anims = {
        'snake.move': move,
        'snake.climb': climb,
        'snake.attack': Anim(0.5, loop=False).pos('body', z=lambda t: -5 * bump(1, 0.1, 0.7)(t)).rot('head', x=bump(-25, 0.0, 0.6)),
        'snake.rattle': Anim(0.5).rot('tail3', x=const(-45)).rot('tail4', y=wave(25, 0, 4)).rot('head', x=const(-15)),
        'snake.sleep': coil,
        'snake.tongue': Anim(0.5, loop=False).pos('tongue', z=bump(-2, 0, 1)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- snail

def snail():
    m = Model('snail')
    body = m.bone('body', 'root', (0, 1.5, 0))
    body.box(-2, 0, -7, 4, 3, 12, 'body')
    body.box(-2, 3, -7, 4, 2, 3, 'body')
    for name, sx in (('left_eye', -1), ('right_eye', 1)):
        eye = m.bone(name, body, (sx * 1.5, 5, -6))
        eye.box(sx * 1.5 - 0.5, 5, -6.5, 1, 4, 1, 'stalk')
    shell = m.bone('shell', body, (0, 3, 1))
    shell.box(-2.5, 3, -3, 5, 8, 8, 'shell')

    def shell_p(x):
        base = (138, 90, 48)
        if x.side:
            cy, cz = 7, 1
            d = math.sqrt((x.p[1] - cy) ** 2 + (x.p[2] - cz) ** 2)
            ang = math.atan2(x.p[1] - cy, x.p[2] - cz)
            ring = (d + ang / (2 * math.pi) * 2.5) % 2.5
            return (216, 184, 136) if ring < 0.9 else flat(base)(x)
        return stripes(flat(base), (216, 184, 136), period=2.5, width=0.9, axis=lambda p: p[1] + p[2], wobble=0)(x)

    textures = {'textures/entity/snail.png': {
        'body': spots(flat(0xA89A86, 0.08), 0x8A7C68, scale=1.2, thresh=0.7),
        'stalk': mark(flat(0xA89A86), (high(1), flat(0x2A2420))),
        'shell': shell_p,
    }}
    retreat = Anim(1.0).pos('left_eye', y=const(-4)).pos('right_eye', y=const(-4)).pos('body', y=const(0))
    anims = {
        'crawl': Anim(2.0).pos('shell', z=wave(0.5)).rot('left_eye', z=wave(-8, 0, 1)).rot('right_eye', z=wave(8, 0.3, 1)),
        'climb': Anim(2.0).pos('shell', z=wave(0.5)).rot('left_eye', x=wave(10, 0, 1)).rot('right_eye', x=wave(10, 0.3, 1)),
        'idle': Anim(4.0).rot('left_eye', z=wave(-10, 0, 1), x=wave(6, 0.2)).rot('right_eye', z=wave(10, 0.4, 1), x=wave(6, 0.5)),
        'retreat': retreat,
    }
    return m, textures, anims


# ---------------------------------------------------------------- caterpillar

def caterpillar():
    m = Model('caterpillar')
    prev = 'root'
    names = ['head', 'seg1', 'seg2', 'seg3', 'seg4', 'seg5']
    for k, name in enumerate(names):
        z0 = -6 + 2 * k
        b = m.bone(name, prev if k else 'root', (0, 1.5, z0 + (0 if k else 2)))
        b.box(-1.5, 0, z0, 3, 3, 2, 'head' if k == 0 else 'seg')
        prev = name
    m['head'].box(-1.5, 3, -6, 1, 2, 0, 'feeler')
    m['head'].box(0.5, 3, -6, 1, 2, 0, 'feeler')
    seg = bands(None, [(0xF2EEE6, 1), (0x141414, 1), (0xE8C820, 1), (0x141414, 1)], axis=lambda p: p[2] + 40.5)
    textures = {'textures/entity/caterpillar.png': {
        'head': mark(bands(None, [(0x141414, 1), (0xE8C820, 0.5)], axis=lambda p: p[0] + 10), (front_eyes(1, 0.5), 0x0A0A0A)),
        'seg': mark(seg, (face_is('bottom'), flat(0x2A2A20))),
        'feeler': flat(0x141414),
    }}
    crawl = Anim(1.0)
    for k, name in enumerate(names[1:]):
        crawl.pos(name, y=lambda t, k=k: max(0.0, math.sin(2 * math.pi * (t - k * 0.15))) * 0.8)
    anims = {
        'crawl': crawl,
        'idle': Anim(3.0).rot('head', y=wave(12), x=wave(6, 0.2, 1)),
    }
    return m, textures, anims


ANIMALS = [alligator, lizard, lizard_tail, tortoise, snake, snail, caterpillar]
