"""Large animals: bear, deer, boar, lion, hyena, rhino, elephant, giraffe, hippo."""
from core import Model, Anim, wave, hold, bump, const, rgb
from paints import (flat, fur, scales, under, over, spots, stripes, patches, mark, side_eye, front_eyes, front_rows,
                    face_is, front_tip, low, high, both, either)
import rigs

EYE = 0x16110D
WHITE = 0xF0ECE4


def claws(base, rows=1, color=0x2A221C):
    """Dark claws or hooves: the lowest rows of a leg."""
    return mark(base, (low(rows), fur(color, streak=0)))


def toes(base, color=0xD8CFBF):
    """Light toenails on the front of the foot, every other column."""
    return mark(base, (lambda x: x.face == 'front' and x.from_top == x.h - 1 and x.i % 2 == 0, flat(color)))


# ---------------------------------------------------------------- bear

def bear():
    m = Model('bear')
    body = m.bone('body', 'root', (0, 18, 0))
    body.box(-7, 11, -11, 14, 14, 23, 'fur')
    body.box(-6, 25, -10, 12, 3, 9, 'fur')
    rigs.legs4(m, body, 4.5, -10, 6, 5, 12, 'leg')
    head = m.bone('head', body, (0, 21, -11))
    head.box(-5, 15, -18, 10, 9, 8, 'head')
    head.box(-5, 24, -14, 3, 3, 1, 'ear')
    head.box(2, 24, -14, 3, 3, 1, 'ear')
    snout = m.bone('snout', head, (0, 17, -18))
    snout.box(-3, 15, -22, 6, 4, 4, 'snout')
    tail = m.bone('tail', body, (0, 23, 12))
    tail.box(-2, 20, 12, 4, 4, 2, 'fur')

    def skin(coat, muzzle, legs, eyes='open', mouth=None):
        eye_test = front_eyes(3, 3) if eyes != 'closed' else both(front_eyes(3, 2, 2), lambda x: True)
        eye_col = {'open': EYE, 'angry': 0xB02818, 'closed': 0x2A1A10}[eyes]
        head_feats = [(eye_test, eye_col)]
        if eyes == 'angry':
            head_feats.append((front_eyes(2, 2, 3), 0x24160C))
        snout_feats = [(front_rows(0, 2, 1), 0x1A1210), (both(front_rows(3, 1, 1)), 0x4A3020)]
        if mouth:
            snout_feats += mouth
        return {
            'fur': fur(coat),
            'head': mark(fur(coat), *head_feats),
            'ear': mark(fur(coat), (face_is('front'), fur(muzzle))),
            'snout': mark(under(fur(muzzle), fur(muzzle * 0 + muzzle, low=0.2), 0.3), *snout_feats),
            'leg': claws(fur(legs), 1, 0x2A1A10),
        }

    coat, muzzle, legs = 0x6B4428, 0xA0805A, 0x55341E
    berries = [(lambda x: x.face in ('front', 'bottom', 'left', 'right') and x.ly < 2 and (x.i + x.j) % 3 != 0, 0x7A1A3A)]
    honey = [(lambda x: x.face in ('front', 'bottom', 'left', 'right') and x.ly < 2 + (x.i % 3 == 0), 0xE0A020)]
    teeth = [(lambda x: x.face == 'front' and x.from_top == 3 and x.i % 2 == 0, WHITE)]
    textures = {
        'textures/entity/bear/bear.png': skin(coat, muzzle, legs),
        'textures/entity/bear/bear_angry.png': skin(0x6E4026, muzzle, legs, 'angry', teeth),
        'textures/entity/bear/bear_sleep.png': skin(coat, muzzle, legs, 'closed'),
        'textures/entity/bear/bear_berries.png': skin(coat, muzzle, legs, 'open', berries),
        'textures/entity/bear/bear_honey.png': skin(coat, muzzle, legs, 'open', honey),
        # the sheared layer draws over the body only: short, lighter fur
        'textures/entity/bear/bear_sheared.png': {'fur': fur(0x8E6A4A, streak=0.02, var=0.04)},
    }
    anims = {
        'walk': rigs.walk(1.3, 22, head='head', tail='tail', body='body'),
        'run': rigs.gallop(0.65, 40, head='head', tail='tail'),
        'idle': rigs.idle(4.0, head='head', tail='tail'),
        'sit': rigs.sit(70, -35, 5, head='head'),
        'sleep': rigs.lie(10, head='head', head_x=18),
        'eat': rigs.eat('head', 40, 2.0),
        'sniff': Anim(2.0).rot('head', x=lambda t: -15 + 3 * (1 if int(t * 20) % 2 else 0)),
        'attack': Anim(1.0, loop=False).rot('body', x=bump(-35, 0, 0.9)).pos('body', y=bump(2, 0, 0.9))
        .rot('leg_fl', x=bump(-60, 0.1, 0.8)).rot('leg_fr', x=bump(-80, 0.2, 0.9)).rot('head', x=bump(20, 0.0, 0.9)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- deer

def deer():
    m = Model('deer')
    body = m.bone('body', 'root', (0, 17, 0))
    body.box(-4, 13, -9, 8, 9, 17, 'coat')
    rigs.legs4(m, body, 2.5, -8, 4, 3, 14, 'leg')
    neck = m.bone('neck', body, (0, 20, -7), (20, 0, 0))
    neck.box(-2, 18, -9, 4, 10, 4, 'neck')
    head = m.bone('head', neck, (0, 27, -7), (-20, 0, 0))
    head.cbox(0, 25, -12, 5, 5, 6, 'head')
    head.cbox(0, 25, -15, 3, 3, 3, 'muzzle')
    head.box(-5, 28, -8, 3, 2, 1, 'ear')
    head.box(2, 28, -8, 3, 2, 1, 'ear')
    antlers = m.bone('antlers', head, (0, 30, -8))
    for sx in (-1, 1):
        antlers.cbox(sx * 1.5, 30, -9, 1, 6, 1, 'antler')
        antlers.cbox(sx * 3, 33, -9, 2, 1, 1, 'antler')
        antlers.cbox(sx * 3.5, 34, -9, 1, 4, 1, 'antler')
        antlers.cbox(sx * 1.5, 34, -11, 1, 1, 2, 'antler')
        antlers.cbox(sx * 2, 36, -9, 1, 3, 1, 'antler')
    tail = m.bone('tail', body, (0, 22, 8), (-25, 0, 0))
    tail.box(-1.5, 18, 8, 3, 4, 1, 'tail')

    coat, cream = 0xA06C3E, 0xEADCC2
    coat_p = spots(under(fur(coat), fur(cream), 0.12), 0xE8D8BC, scale=1.6, thresh=0.86, faces=('top', 'left', 'right'))
    textures = {'textures/entity/deer.png': {
        'coat': coat_p,
        'neck': mark(fur(coat), (face_is('front', 'bottom'), fur(cream))),
        'head': mark(fur(coat), (side_eye(1, 1, 1), EYE), (low(1), fur(cream))),
        'muzzle': mark(fur(0x8A5A34), (front_rows(0, 1, 1), 0x1C1410), (low(1), fur(cream))),
        'ear': mark(fur(coat), (face_is('front'), fur(0xD8B898))),
        'antler': mark(flat(0xC9B48E), (high(1), flat(0xE8DCC0))),
        'leg': claws(fur(0x8E5E36), 2, 0x2A201A),
        'tail': mark(fur(coat), (face_is('back', 'bottom'), fur(WHITE))),
    }}
    anims = {
        'walk': rigs.walk(1.0, 22, head='neck', tail='tail', body='body'),
        'run': rigs.gallop(0.5, 42, head='neck', tail='tail', pitch=6),
        'idle': rigs.idle(3.0, head='head', tail='tail', ears=()),
        'eat': rigs.eat('head', 20, 2.5, neck='neck', neck_down=75),
    }
    return m, textures, anims


# ---------------------------------------------------------------- boar

def boar():
    m = Model('boar')
    body = m.bone('body', 'root', (0, 9, 0))
    body.box(-4.5, 5, -8, 9, 9, 15, 'coat')
    body.box(-1.5, 14, -7, 3, 2, 10, 'mane')
    rigs.legs4(m, body, 3, -7, 3, 3, 6, 'leg')
    head = m.bone('head', body, (0, 11, -8))
    head.box(-3.5, 6, -13, 7, 7, 6, 'head')
    head.box(-2, 6, -15, 4, 3, 2, 'snout')
    head.box(-3, 8, -14, 1, 2, 1, 'tusk')
    head.box(2, 8, -14, 1, 2, 1, 'tusk')
    head.box(-4, 13, -9, 2, 3, 1, 'ear')
    head.box(2, 13, -9, 2, 3, 1, 'ear')
    tail = m.bone('tail', body, (0, 13, 7))
    tail.box(-0.5, 9, 7, 1, 4, 1, 'mane')

    coat = 0x5C4634
    textures = {'textures/entity/boar.png': {
        'coat': stripes(fur(coat, streak=0.1), 0x4A382A, period=3, width=1, axis=lambda p: p[0] * 1.7 + p[2] * 0.3, wobble=1),
        'mane': fur(0x2E241C, streak=0.15),
        'head': mark(fur(coat), (side_eye(2, 1), EYE)),
        'snout': mark(flat(0x9A7C6C), (front_eyes(1, 0), 0x3A2A24)),
        'tusk': flat(0xE8E0CC),
        'ear': fur(0x463428),
        'leg': claws(fur(0x4A382A), 1, 0x1E1814),
    }}
    anims = {
        'boar.walk': rigs.walk(0.8, 25, head='head', tail='tail', body='body'),
        'boar.run': rigs.gallop(0.4, 40, head='head', tail='tail'),
        'boar.idle': Anim(3.0).rot('head', x=lambda t: 18 * hold(1, 0.2, 0.7)(t) + 3 * wave(1, 0, 6)(t) * hold(1, 0.2, 0.7)(t))
        .rot('tail', y=wave(15, 0, 3)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- lion

def lion():
    m = Model('lion')
    body = m.bone('body', 'root', (0, 17, 0))
    body.box(-5.5, 12, -11, 11, 11, 22, 'coat')
    rigs.legs4(m, body, 3.5, -10, 6, 4, 13, 'leg')
    head = m.bone('head', body, (0, 21, -11))
    head.box(-4.5, 17, -18, 9, 8, 8, 'head')
    head.box(-2.5, 17, -21, 5, 4, 3, 'muzzle')
    head.box(-4, 25, -14, 2, 2, 1, 'ear')
    head.box(2, 25, -14, 2, 2, 1, 'ear')
    mane = m.bone('mane', head, (0, 21, -11))
    mane.box(-7.5, 13, -14, 15, 15, 7, 'mane')
    mane.box(-5.5, 9, -12, 11, 5, 5, 'mane')
    tail = m.bone('tail', body, (0, 22, 11), (-40, 0, 0))
    tail.box(-1, 21, 11, 2, 2, 14, 'coat')
    tail.box(-1.5, 20.5, 25, 3, 3, 3, 'tuft')

    def skin(coat, belly, mane_col, eyes='open'):
        eye_feats = {
            'open': [(both(front_eyes(3, 2), lambda x: True), 0xC89A28), (front_eyes(3, 1), EYE)],
            'angry': [(front_eyes(2, 1, 3), 0x3A2410), (front_eyes(3, 2), 0xD8401C), (front_eyes(3, 1), EYE)],
            'closed': [(front_eyes(3, 1, 2), 0x4A3018)],
        }[eyes]
        muzzle_feats = [(front_rows(0, 1, 1), 0x5A3628), (both(front_rows(2, 1, 0.5)), 0x6A4A38)]
        if eyes == 'angry':
            muzzle_feats.append((lambda x: x.face == 'front' and x.from_top == 3 and x.i % 2 == 0, WHITE))
        return {
            'coat': under(fur(coat), fur(belly), 0.25),
            'head': mark(fur(coat), *eye_feats),
            'muzzle': mark(fur(0xEAD9B6), *muzzle_feats),
            'ear': mark(fur(coat), (face_is('front'), fur(0x6A4424))),
            'mane': fur(mane_col, streak=0.14, var=0.08),
            'tuft': fur(0x4A2C16, streak=0.1),
            'leg': fur(coat),
        }

    lion_coat, lioness = 0xC99552, 0xD3A766
    textures = {
        'textures/entity/lion.png': skin(lion_coat, 0xE3C48E, 0x7A4A1E),
        'textures/entity/lion_angry.png': skin(lion_coat, 0xE3C48E, 0x6E3E18, 'angry'),
        'textures/entity/lion_sleep.png': skin(lion_coat, 0xE3C48E, 0x7A4A1E, 'closed'),
        'textures/entity/lioness.png': skin(lioness, 0xEACFA0, lioness),
        'textures/entity/lioness_angry.png': skin(lioness, 0xEACFA0, lioness, 'angry'),
        'textures/entity/lioness_sleep.png': skin(lioness, 0xEACFA0, lioness, 'closed'),
    }
    prey = rigs.walk(2.2, 12, head='head', tail='tail')
    prey.pos('body', y=const(-4)).rot('head', x=const(8)).rot('tail', x=const(15))
    anims = {
        'walk': rigs.walk(1.1, 24, head='head', tail='tail', body='body'),
        'run': rigs.gallop(0.5, 45, head='head', tail='tail'),
        'idle': rigs.idle(4.0, head='head', tail='tail'),
        'prey': prey,
        'attack': Anim(0.8, loop=False).rot('body', x=bump(-30, 0, 0.9)).pos('body', y=bump(3, 0, 0.9))
        .rot('leg_fl', x=bump(-70, 0.1, 0.8)).rot('leg_fr', x=bump(-70, 0.1, 0.8)).rot('head', x=bump(25, 0.1, 0.9)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- hyena

def hyena():
    m = Model('hyena')
    body = m.bone('body', 'root', (0, 14, 0))
    body.box(-4, 10, -8, 8, 8, 15, 'coat')
    body.box(-4, 18, -8, 8, 2, 6, 'coat')
    body.box(-1, 18, -9, 2, 4, 9, 'mane')
    rigs.legs4(m, body, 2.5, -7, 3, 3, 11, 'leg', front_h=12)
    head = m.bone('head', body, (0, 18, -8))
    head.box(-3.5, 15, -13, 7, 6, 6, 'head')
    head.box(-2, 15, -16, 4, 3, 3, 'muzzle')
    right = m.bone('rightEar', head, (2.5, 21, -10))
    right.box(1.5, 21, -10, 3, 3, 1, 'ear')
    left = m.bone('leftEar', head, (-2.5, 21, -10))
    left.box(-4.5, 21, -10, 3, 3, 1, 'ear')
    tail = m.bone('tail', body, (0, 17, 7), (-20, 0, 0))
    tail.box(-1, 9, 7, 2, 8, 2, 'tail')

    coat = 0xB8A06E
    textures = {'textures/entity/hyena.png': {
        'coat': spots(under(fur(coat), fur(0xD2C09A), 0.25), 0x4E3B26, scale=1.4, thresh=0.74),
        'mane': fur(0x3A2C1E, streak=0.15),
        'head': mark(spots(fur(coat), 0x4E3B26, scale=1.4, thresh=0.8), (side_eye(2, 1), EYE)),
        'muzzle': mark(fur(0x3E3024), (front_rows(0, 1, 1), 0x141010)),
        'ear': mark(fur(0x8A7450), (face_is('front'), fur(0x3A2C1E))),
        'leg': spots(claws(fur(coat), 1, 0x2A2018), 0x4E3B26, scale=1.4, thresh=0.76),
        'tail': mark(fur(coat), (low(3), fur(0x2A2018, streak=0.15))),
    }}
    anims = {
        'walk': rigs.walk(0.9, 24, head='head', tail='tail', body='body'),
        'run': rigs.gallop(0.45, 40, head='head', tail='tail'),
        'idle': rigs.idle(3.5, head='head', tail='tail', ears=('leftEar', 'rightEar')),
        'sit': rigs.sit(65, -30, 4, head='head'),
    }
    return m, textures, anims


# ---------------------------------------------------------------- rhino

def rhino():
    m = Model('rhino')
    body = m.bone('body', 'root', (0, 27, 0))
    body.box(-11, 16, -18, 22, 20, 36, 'skin')
    body.box(-9, 36, -16, 18, 3, 12, 'skin')
    rigs.legs4(m, body, 7, -16, 8, 8, 18, 'leg')
    # The code scales an adult's head by 1.75, so it is modelled small.
    head = m.bone('head', body, (0, 28, -18))
    head.box(-3.5, 23, -27, 7, 6, 9, 'head')
    big = m.bone('big_horn', head, (0, 29, -25))
    big.box(-1, 29, -26, 2, 4, 2, 'horn')
    big.box(-0.5, 33, -25.5, 1, 1, 1, 'horn')
    small = m.bone('small_horn', head, (0, 29, -21))
    small.box(-1, 29, -22, 2, 2, 2, 'horn')
    baby = m.bone('baby_horn', head, (0, 29, -25))
    baby.box(-0.5, 29, -25.5, 1, 1, 1, 'horn')
    for name, sx in (('left_ear', -1), ('right_ear', 1)):
        ear = m.bone(name, head, (sx * 3, 29, -18.5))
        ear.box(sx * 3 - 1, 29, -19, 2, 3, 1, 'ear')
    tail = m.bone('tail', body, (0, 32, 18))
    tail.box(-1, 24, 18, 2, 8, 1, 'tail')
    m.preview_scale['head'] = (1.75, 1.75, 1.75)
    m.preview_hidden.append('baby_horn')

    grey = 0x7E7C76
    folds = lambda base: stripes(base, 0x74726C, period=11, width=1, axis=lambda p: p[2], wobble=0.8)
    textures = {'textures/entity/rhino.png': {
        'skin': folds(under(scales(grey, light=0.05), flat(0x8E8C86), 0.2)),
        'head': mark(scales(grey, light=0.05), (side_eye(2, 5), EYE), (front_eyes(4, 1), 0x3A3834)),
        'horn': mark(flat(0xB2A890), (high(1), flat(0xD6CEB6))),
        'ear': mark(flat(grey), (face_is('front'), flat(0x9A8E88))),
        'leg': toes(stripes(scales(0x75736D, light=0.04), 0x6A6863, period=5, width=1, axis=lambda p: p[1], wobble=0.6)),
        'tail': mark(flat(grey), (low(2), flat(0x3A3834))),
    }}
    stunned = Anim(1.0).rot('head', y=wave(15, 0, 2), x=const(15)).pos('body', y=const(-1))
    anims = {
        'walk': rigs.walk(1.4, 18, head='head', tail='tail', body='body'),
        'idle': rigs.idle(4.0, head='head', tail='tail', ears=('left_ear', 'right_ear')),
        'charge': (lambda a: a.rot('head', x=const(25)))(rigs.gallop(0.5, 42, tail='tail')),
        'attack': Anim(0.8, loop=False).rot('head', x=lambda t: 25 * hold(1, 0.1, 0.4)(t) - 45 * bump(1, 0.35, 0.8)(t)),
        'foot': Anim(1.0).rot('leg_fr', x=lambda t: 30 * bump(1, 0.0, 0.5)(t) - 10 * bump(1, 0.5, 1.0)(t)).rot('head', x=const(20)),
        'stunned': stunned,
    }
    return m, textures, anims


# ---------------------------------------------------------------- elephant

def elephant():
    m = Model('elephant')
    body = m.bone('body', 'root', (0, 34, 0))
    body.box(-13, 22, -18, 26, 24, 36, 'skin')
    rigs.legs4(m, body, 7.5, -16, 7, 9, 24, 'leg')
    head = m.bone('head', body, (0, 42, -18))
    head.box(-9, 30, -29, 18, 18, 12, 'head')
    head.box(-7, 48, -27, 14, 4, 9, 'skin')
    t1 = m.bone('trunk1', head, (0, 33, -29))
    t1.box(-3.5, 24, -31, 7, 9, 6, 'trunk')
    t2 = m.bone('trunk2', t1, (0, 24, -28))
    t2.box(-3, 15, -30.5, 6, 9, 5, 'trunk')
    t3 = m.bone('trunk3', t2, (0, 15, -28), (-10, 0, 0))
    t3.box(-2.5, 7, -30, 5, 8, 4, 'trunk')
    t4 = m.bone('trunk4', t3, (0, 7, -28), (-25, 0, 0))
    t4.box(-2, 2, -30, 4, 5, 4, 'trunk_tip')
    tusks = m.bone('tusks', head, (0, 31, -29), (-25, 0, 0))
    tusks.box(-6, 30, -37, 2, 2, 9, 'tusk')
    tusks.box(4, 30, -37, 2, 2, 9, 'tusk')
    baby_tusks = m.bone('baby_tusks', head, (0, 31, -29))
    baby_tusks.box(-5, 30, -32, 1, 1, 3, 'tusk')
    baby_tusks.box(4, 30, -32, 1, 1, 3, 'tusk')
    for name, sx in (('left_ear', -1), ('right_ear', 1)):
        ear = m.bone(name, head, (sx * 9, 44, -24), (0, sx * 35, 0))
        ear.box(9 if sx > 0 else -10, 28, -25, 1, 20, 14, 'ear')
    tail = m.bone('tail', body, (0, 44, 18))
    tail.box(-1, 30, 18, 2, 14, 2, 'tail')
    m.preview_hidden += ['chests', 'saddle', 'baby_tusks']
    chests = m.bone('chests', body, (0, 36, 0))
    chests.box(-17, 30, -4, 4, 9, 10, 'chest')
    chests.box(13, 30, -4, 4, 9, 10, 'chest')
    saddle = m.bone('saddle', body, (0, 46, 0))
    saddle.box(-10, 46, -12, 20, 1, 18, 'blanket')
    saddle.box(-6, 47, -6, 12, 2, 10, 'saddle')
    saddle.box(-6, 49, 2, 12, 3, 2, 'saddle')

    def skin(grey, dirt=False):
        base = scales(grey, light=0.04)
        if dirt:
            base = spots(base, 0x7A6248, scale=3, thresh=0.62)
        return {
            'skin': stripes(under(base, flat(shade_hex(grey, 1.08)), 0.15), shade_hex(grey, 0.9), period=9, width=1,
                            axis=lambda p: p[2] + p[1] * 0.3, wobble=0.6),
            'head': mark(base, (side_eye(6, 3, 1, 2), EYE), (side_eye(5, 3, 1, 1), shade_hex(grey, 0.7))),
            'trunk': stripes(base, shade_hex(grey, 0.78), period=2, width=1, axis=lambda p: p[1], wobble=0),
            'trunk_tip': mark(stripes(base, shade_hex(grey, 0.78), period=2, width=1, axis=lambda p: p[1], wobble=0),
                              (face_is('bottom'), flat(0x5A4A48))),
            'ear': mark(base, (lambda x: x.side and (x.p[0] > 0) == (x.face == 'left'), flat(0xB99090))),
            'tusk': mark(flat(0xEDE6D0), (front_tip(1), flat(0xFFFAEA))),
            'leg': toes(stripes(base, shade_hex(grey, 0.9), period=6, width=1, axis=lambda p: p[1], wobble=0.6)),
            'tail': mark(flat(grey), (low(3), fur(0x2A2624))),
            'chest': mark(flat(0x8A6236), (lambda x: x.ly in (0.5, 8.5) or x.lz in (0.5, 9.5), flat(0x5A3E20)),
                          (lambda x: x.side and x.ly == 5.5 and 4 <= x.lz <= 6, flat(0xC0C0C0))),
            'blanket': mark(flat(0xA02A2A), (lambda x: x.from_front == 0 or x.lz > 17 or abs(x.lx - 10) > 9, flat(0xE0B030))),
            'saddle': flat(0x6A4024),
        }

    textures = {
        'textures/entity/elephant.png': skin(0x8E8A86),
        'textures/entity/elephant_dirt.png': skin(0x8E8A86, dirt=True),
    }
    trunk_idle = lambda a: a.rot('trunk2', x=wave(5, 0, 1)).rot('trunk3', x=wave(8, 0.1, 1)).rot('trunk4', x=wave(10, 0.2, 1))
    anims = {
        'walk': trunk_idle(rigs.walk(1.6, 15, head='head', tail='tail', body='body')),
        'run': trunk_idle(rigs.walk(0.9, 26, head='head', tail='tail', body='body', bob=0.8)),
        'idle': trunk_idle(rigs.idle(4.0, head='head', tail='tail')
                           .rot('left_ear', y=wave(-10, 0, 2)).rot('right_ear', y=wave(10, 0, 2))),
        'elephant.swing': Anim(1.0, loop=False).rot('trunk1', x=lambda t: -30 * bump(1, 0, 0.45)(t) + 25 * bump(1, 0.45, 1)(t))
        .rot('trunk2', x=lambda t: -20 * bump(1, 0, 0.5)(t)).rot('head', x=bump(-10, 0, 1)),
        'elephant.water': Anim(2.0, loop=False).rot('trunk1', x=hold(-75, 0.2, 0.85)).rot('trunk2', x=hold(-35, 0.2, 0.85))
        .rot('trunk3', x=hold(-30, 0.2, 0.85)).rot('head', x=hold(-15, 0.2, 0.85)),
    }
    return m, textures, anims


def shade_hex(c, f):
    r, g, b = rgb(c)
    return (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))


# ---------------------------------------------------------------- giraffe

def giraffe():
    m = Model('giraffe')
    body = m.bone('body', 'root', (0, 52, 0))
    body.box(-7, 44, -13, 14, 16, 26, 'coat')
    body.box(-6, 60, -13, 12, 3, 10, 'coat')
    rigs.legs4(m, body, 4, -12, 7, 5, 46, 'leg', front_h=48)
    neck = m.bone('neck', body, (0, 58, -9), (22, 0, 0))
    neck.box(-3, 56, -12, 6, 30, 7, 'neck')
    neck.box(-1, 58, -5, 2, 28, 1, 'mane')
    head = m.bone('head', neck, (0, 85, -9), (-22, 0, 0))
    head.box(-3, 83, -16, 6, 6, 11, 'head')
    head.box(-2, 83, -20, 4, 4, 4, 'muzzle')
    head.box(-2.5, 89, -9, 1, 3, 1, 'ossicone')
    head.box(1.5, 89, -9, 1, 3, 1, 'ossicone')
    head.box(-6, 87, -8, 3, 1, 2, 'ear')
    head.box(3, 87, -8, 3, 1, 2, 'ear')
    tail = m.bone('tail', body, (0, 58, 13))
    tail.box(-1, 40, 13, 2, 18, 2, 'tail')

    patch, line, cream = 0xA2622C, 0xEEDDBA, 0xEFE2C8
    coat = patches(fur(patch, streak=0.02), line, cell=6.0, width=0.55)
    textures = {'textures/entity/giraffe.png': {
        'coat': under(coat, fur(cream), 0.15),
        'neck': coat,
        'mane': fur(0x6A3A18, streak=0.12),
        'head': mark(patches(fur(0xC07A38), line, cell=4.0, width=0.5), (side_eye(2, 3, 1), EYE), (side_eye(1, 3, 1), 0x3A2410)),
        'muzzle': mark(fur(0xE2CFAE), (front_rows(1, 1, 1), 0x3A2A20)),
        'ossicone': mark(fur(0xB07A40), (high(1), fur(0x2A1C14))),
        'ear': fur(0xC88E52),
        'leg': claws(lambda x: (patches(fur(patch, streak=0.02), line, 4.5, 0.55)(x) if x.p[1] > 26 else fur(cream)(x)), 2, 0x3A2A1E),
        'tail': mark(fur(0xC07A38), (low(5), fur(0x2A1C14, streak=0.2))),
    }}
    anims = {
        'giraffe.walk': rigs.walk(1.7, 16, head='neck', tail='tail', body='body', head_amp=4),
        'giraffe.run': rigs.gallop(0.8, 30, head='neck', tail='tail', pitch=4),
        'giraffe.idle': rigs.idle(5.0, head='neck', tail='tail').rot('head', y=wave(10, 0.3)),
        'giraffe.eat': Anim(3.0).rot('neck', x=hold(-12, 0.2, 0.8)).rot('head', x=lambda t: hold(-25, 0.2, 0.8)(t)
                                                                           + 4 * bump(1, 0.3, 0.8)(t) * (1 if int(t * 18) % 2 else -1)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- hippo

def hippo():
    m = Model('hippo')
    body = m.bone('body', 'root', (0, 15, 0))
    body.box(-10, 7, -15, 20, 17, 30, 'skin')
    rigs.legs4(m, body, 6, -13, 7, 6, 8, 'leg')
    head = m.bone('head', body, (0, 18, -15))
    head.box(-7.5, 16, -31, 15, 8, 16, 'head')
    head.box(-5.5, 24, -21, 3, 2, 3, 'eye')
    head.box(2.5, 24, -21, 3, 2, 3, 'eye')
    head.box(-5, 24, -17, 2, 2, 1, 'ear')
    head.box(3, 24, -17, 2, 2, 1, 'ear')
    head.box(-4, 24, -31, 3, 1, 3, 'nostril')
    head.box(1, 24, -31, 3, 1, 3, 'nostril')
    jaw = m.bone('botjaw', head, (0, 16, -16))
    jaw.box(-7, 11, -30.5, 14, 5, 15, 'jaw')
    jaw.box(-6, 16, -30, 1, 2, 1, 'tooth')
    jaw.box(5, 16, -30, 1, 2, 1, 'tooth')
    tail = m.bone('tail', body, (0, 20, 15))
    tail.box(-1, 16, 15, 2, 4, 1, 'skin')

    top, belly, mouth = 0x7D6A72, 0xC99A9E, 0xB0505A
    textures = {'textures/entity/hippo.png': {
        'skin': under(flat(top, 0.06), flat(belly, 0.05), 0.3),
        'head': mark(under(flat(top, 0.06), flat(belly), 0.4), (face_is('bottom'), flat(mouth))),
        'eye': mark(flat(top), (lambda x: x.face == 'front' and x.from_top == 0 and x.i == 1, EYE)),
        'ear': flat(0x6A5860),
        'nostril': mark(flat(top), (lambda x: x.face == 'top' and x.i == 1 and x.j == 1, 0x2A2024)),
        'jaw': mark(flat(belly, 0.05), (face_is('top'), flat(mouth))),
        'tooth': flat(0xEDE6D0),
        'leg': toes(flat(0x6E5C64, 0.06), 0xD2C2B8),
    }}
    anims = {
        'hippo.walk': rigs.walk(1.2, 20, head='head', tail='tail', body='body'),
        'hippo.idle': rigs.idle(4.0, head='head', tail='tail').rot('botjaw', x=bump(8, 0.6, 0.75)),
        'hippo.bite': Anim(0.8, loop=False).rot('botjaw', x=lambda t: 40 * hold(1, 0.2, 0.6)(t)).rot('head', x=lambda t: -25 * hold(1, 0.2, 0.6)(t)),
    }
    return m, textures, anims


ANIMALS = [bear, deer, boar, lion, hyena, rhino, elephant, giraffe, hippo]
