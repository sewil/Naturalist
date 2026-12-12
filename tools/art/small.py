"""Birds, insects and fish: bird, duck, vulture, ostrich, butterfly, moth, dragonfly, firefly, termite, catfish, bass."""
import math

from core import Model, Anim, wave, hold, bump, const, rgb, mix, shade
from paints import (flat, fur, scales, under, over, spots, stripes, bands, mark, side_eye, front_eyes, front_rows,
                    face_is, front_tip, low, high, both, either)
import rigs

EYE = 0x16110D
WHITE = 0xF0ECE4


def wings_folded(a, amp=0):
    return a


def flap(a, wing_out=80, amp=35, freq=1, left='left_wing', right='right_wing'):
    """Spreads folded wings (which hang at the body's sides) and flaps them."""
    a.rot(left, z=wave(amp, 0, freq, -wing_out)).rot(right, z=wave(-amp, 0, freq, wing_out))
    return a


# ---------------------------------------------------------------- songbirds

def bird():
    m = Model('bird')
    body = m.bone('body', 'root', (0, 3.5, 0), (-20, 0, 0))
    body.box(-2, 2, -3, 4, 4, 6, 'body')
    head = m.bone('head', body, (0, 6, -2.5), (20, 0, 0))
    head.box(-1.5, 5, -4, 3, 3, 3, 'head')
    head.box(-0.5, 6, -5.5, 1, 1, 2, 'beak')
    head.box(-0.5, 8, -2, 1, 1, 2, 'crest')
    for name, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(name, body, (sx * 2, 5.5, -2))
        w.box(2 if sx > 0 else -3, 2.5, -2.5, 1, 3, 6, 'wing')
    tail = m.bone('tail', body, (0, 3, 3), (-10, 0, 0))
    tail.box(-1.5, 3, 3, 3, 0, 4, 'tail')
    for name, sx in (('leg_l', -1), ('leg_r', 1)):
        leg = m.bone(name, 'root', (sx, 2, 0))
        leg.box(sx - 0.5, 0, -0.5, 1, 2, 1, 'leg')

    def skin(back, belly, wing, tail_c, head_c, beak, crest=None, mask=None, breast=None, bars=None):
        def body_p(x):
            if breast and (x.face == 'front' or (x.face in ('left', 'right', 'bottom') and x.lz < 2.5)) and x.ly < 3:
                return flat(breast)(x)
            return under(fur(back, streak=0), fur(belly, streak=0), 0.4)(x)
        head_feats = [(side_eye(1, 1), EYE)]
        if mask:
            head_feats.insert(0, (lambda x: (x.face == 'front' and x.from_top >= 1) or (x.side and x.from_front < 1 and x.from_top >= 1), mask))
        wing_p = fur(wing, streak=0)
        if bars:
            wing_p = mark(wing_p, (lambda x: x.side and x.lz > 2 and int(x.p[2] + 10) % 2 == 0 and x.ly < 2.5, flat(bars)))
        return {
            'body': body_p,
            'head': mark(under(fur(head_c, streak=0), fur(belly if not mask else head_c, streak=0), 0.25), *head_feats),
            'beak': flat(beak),
            'crest': fur(crest or head_c, streak=0),
            'wing': mark(wing_p, (low(1), fur(shade(rgb(wing), 0.75), streak=0))),
            'tail': stripes(flat(tail_c), bars, period=3, width=1, axis=lambda p: p[2], wobble=0) if bars else flat(tail_c),
            'leg': flat(0x3A3230),
        }

    textures = {
        'textures/entity/bluejay.png': skin(0x3A6EC0, 0xE8E8E4, 0x3A6EC0, 0x3462B0, 0x4A7ACA, 0x1E1E1E, crest=0x4A7ACA,
                                            bars=0x101820, breast=None, mask=None),
        'textures/entity/canary.png': skin(0xF2D21E, 0xF8E46A, 0xD8B416, 0xD0A812, 0xF6DA30, 0xE8B890),
        'textures/entity/cardinal.png': skin(0xC0201E, 0xD03A30, 0xA81C1A, 0x981816, 0xD02622, 0xE86A20, crest=0xD02622, mask=0x161010),
        'textures/entity/robin.png': skin(0x6E5A4E, 0xE8E0D8, 0x5E4C42, 0x4A3C34, 0x3A3230, 0xE0B020, breast=0xD86A2A),
    }
    fly = flap(Anim(0.3), 80, 40).rot('leg_l', x=const(60)).rot('leg_r', x=const(60)).rot('body', x=const(10))
    anims = {
        'bird.fly': fly,
        'bird.peck': Anim(1.0).rot('head', x=lambda t: 45 * bump(1, 0.1, 0.3)(t) + 45 * bump(1, 0.45, 0.65)(t)).rot('tail', x=bump(-15, 0.1, 0.65)),
        'bird.sit': Anim(2.0).pos('body', y=const(-1.5)).rot('head', y=wave(15, 0, 1)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- duck

def duck():
    m = Model('duck')
    body = m.bone('body', 'root', (0, 5, 0))
    body.box(-3, 2, -4, 6, 5, 9, 'body')
    body.box(-2, 5, 5, 4, 2, 2, 'tail')
    head = m.bone('head', body, (0, 8, -3))
    head.box(-1.5, 6, -5, 3, 5, 3, 'neck')
    head.box(-2, 10, -6, 4, 4, 4, 'head')
    head.box(-1.5, 11, -9, 3, 1, 3, 'bill')
    for name, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(name, body, (sx * 3, 7, -3))
        w.box(3 if sx > 0 else -4, 3, -3, 1, 4, 7, 'wing')
    for name, sx in (('leg_l', -1), ('leg_r', 1)):
        leg = m.bone(name, 'root', (sx * 1.5, 2, 0.5))
        leg.box(sx * 1.5 - 0.5, 0, 0, 1, 2, 1, 'leg')
        leg.box(sx * 1.5 - 1, 0, -1, 2, 0, 2, 'leg')

    def skin(body_c, belly, chest, head_c, collar, wing, spec, bill, tail_c):
        def body_p(x):
            if chest and (x.face == 'front' or (x.face in ('left', 'right') and x.lz < 2)) and x.ly > 1.5:
                return fur(chest, streak=0)(x)
            return under(fur(body_c, streak=0, var=0.04), fur(belly, streak=0), 0.3)(x)
        neck_p = mark(fur(head_c, streak=0), (lambda x: x.ly < 1 and collar is not None, collar or 0))
        return {
            'body': body_p,
            'tail': fur(tail_c, streak=0),
            'neck': neck_p,
            'head': mark(fur(head_c, streak=0), (side_eye(1, 1), EYE)),
            'bill': mark(flat(bill), (lambda x: x.face == 'top' and x.lz < 1 and x.from_mid < 1, shade(rgb(bill), 0.6))),
            'wing': mark(fur(wing, streak=0), (lambda x: x.side and 1 <= x.ly < 2 and x.lz > 3 and spec, spec or 0)),
            'leg': flat(0xE08A2A),
        }

    textures = {
        'textures/entity/duck/duck.png': skin(0xB8B8B0, 0xD0D0C8, 0x7A4A2E, 0x2E6B3A, 0xF0F0F0, 0x8A8070, 0x3A5AC8, 0xD8C040, 0x2A2A2A),
        'textures/entity/duck/queso.png': skin(0xF2EEE0, 0xF8F6EE, None, 0xF4F0E4, None, 0xE8E4D8, None, 0xF0A030, 0xE8E4D8),
        'textures/entity/duck/rubber_ducky.png': skin(0xF7DA2A, 0xF7DA2A, None, 0xF7DA2A, None, 0xEFCC1E, None, 0xF08A1A, 0xF7DA2A),
    }
    walk = Anim(0.6).rot('leg_l', x=wave(30)).rot('leg_r', x=wave(-30)).rot('body', z=wave(5)).rot('head', x=wave(4, 0, 2))
    swim = Anim(0.8).rot('leg_l', x=wave(40)).rot('leg_r', x=wave(-40)).rot('body', z=wave(2))
    anims = {
        'walk': walk,
        'swim': swim,
        'idle': Anim(3.0).rot('head', y=wave(15, 0, 1), x=bump(10, 0.6, 0.75)).rot('body', y=const(0)),
        'flap': flap(Anim(0.4), 75, 35, 2),
        'hurt': Anim(0.4, loop=False).rot('body', z=wave(10, 0, 2)).rot('head', x=bump(-20, 0, 1)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- vulture

def vulture():
    m = Model('vulture')
    body = m.bone('body', 'root', (0, 5, 0))
    body.box(-3, 2, -5, 6, 6, 10, 'body')
    body.box(-3.5, 7, -6, 7, 2, 3, 'ruff')
    head = m.bone('head', body, (0, 8, -5))
    head.box(-1, 8, -7, 2, 3, 2, 'neck')
    head.box(-1.5, 10, -9, 3, 3, 4, 'head')
    head.box(-1, 10, -11, 2, 2, 2, 'beak')
    for name, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(name, body, (sx * 3, 8, 0))
        w.box(3 if sx > 0 else -4, 1.5, -4, 1, 7, 12, 'wing')
    tail = m.bone('tail', body, (0, 3, 5), (-10, 0, 0))
    tail.box(-2, 3, 5, 4, 0, 5, 'tail')
    for name, sx in (('leg_l', -1), ('leg_r', 1)):
        leg = m.bone(name, 'root', (sx * 1.5, 2, 0))
        leg.box(sx * 1.5 - 0.5, 0, -0.5, 1, 2, 1, 'leg')

    dark = 0x3A3330
    textures = {'textures/entity/vulture.png': {
        'body': fur(dark, streak=0.08),
        'ruff': fur(0xE2D6C0, streak=0.1),
        'neck': flat(0xC07868),
        'head': mark(flat(0xC87A6A, 0.06), (side_eye(1, 1), EYE)),
        'beak': mark(flat(0x9A9488), (front_tip(1), flat(0x2A2624))),
        'wing': mark(fur(dark, streak=0.08), (lambda x: x.ly < 3, fur(0x6A5E58, streak=0.1)),
                     (lambda x: x.side and int(x.p[2]) % 3 == 0 and x.ly < 3, fur(0x2A2422, streak=0))),
        'tail': fur(0x2E2826, streak=0),
        'leg': flat(0x9A9690),
    }}
    tuck = lambda a: a.rot('leg_l', x=const(70)).rot('leg_r', x=const(70))
    anims = {
        'fly': tuck(flap(Anim(0.8), 85, 30)),
        'fly2': tuck(flap(Anim(1.4), 85, 20)),
        'glide2': tuck(Anim(2.0).rot('left_wing', z=wave(4, 0, 1, -90)).rot('right_wing', z=wave(-4, 0, 1, 90)).rot('body', z=wave(4))),
        'vulture.idle': Anim(4.0).rot('head', y=wave(20, 0, 1), x=bump(15, 0.5, 0.8)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- ostrich

def ostrich():
    m = Model('ostrich')
    body = m.bone('body', 'root', (0, 20, 0))
    body.box(-5, 15, -6, 10, 9, 13, 'body')
    body.box(-3, 19, 7, 6, 5, 3, 'plume')
    for name, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(name, body, (sx * 5, 23, -3))
        w.box(5 if sx > 0 else -6, 17, -3, 1, 6, 9, 'wing')
    neck = m.bone('neck', body, (0, 22, -5), (8, 0, 0))
    neck.box(-1.5, 22, -7, 3, 13, 3, 'neck')
    head = m.bone('head', neck, (0, 34, -5.5), (-8, 0, 0))
    head.box(-2, 34, -8, 4, 3, 4, 'head')
    head.box(-1, 34, -11, 2, 1, 3, 'beak')
    for name, sx in (('leg_l', -1), ('leg_r', 1)):
        leg = m.bone(name, body, (sx * 2.5, 16, 0))
        leg.box(sx * 2.5 - 1.5, 11, -1.5, 3, 5, 3, 'thigh')
        leg.box(sx * 2.5 - 1, 0, -1, 2, 11, 2, 'shin')
        leg.box(sx * 2.5 - 1, 0, -4, 2, 1, 3, 'shin')
    saddle = m.bone('saddle', body, (0, 24, 0))
    saddle.box(-4, 24, -4, 8, 1, 8, 'saddle')
    saddle.box(-3, 25, 2, 6, 2, 2, 'saddle')
    m.preview_hidden.append('saddle')

    textures = {'textures/entity/ostrich.png': {
        'body': fur(0x24201E, streak=0.12, var=0.1),
        'plume': fur(0xEEE6DA, streak=0.1),
        'wing': mark(fur(0x2A2522, streak=0.1), (lambda x: x.ly < 2.5 or x.lz > 6.5, fur(0xEEE6DA, streak=0.1))),
        'neck': spots(flat(0xC8A8A0, 0.05), 0xA88880, scale=1.0, thresh=0.8),
        'head': mark(flat(0xC8A8A0, 0.05), (side_eye(0, 1, 2, 2), EYE)),
        'beak': flat(0xD8C088),
        'thigh': flat(0xD8A8A0, 0.06),
        'shin': scales(0xB89890, light=0.05),
        'saddle': mark(flat(0x6A4024), (lambda x: x.face == 'top' and (x.i in (0, x.fw - 1)), flat(0xC09030))),
    }}
    legs = lambda amp: (lambda a: a.rot('leg_l', x=wave(amp)).rot('leg_r', x=wave(-amp)))
    walk = legs(28)(Anim(1.0)).rot('neck', x=wave(4, 0, 2)).pos('body', y=wave(0.4, 0.25, 2))
    run = legs(50)(Anim(0.45)).rot('neck', x=wave(6, 0, 2, 15)).pos('body', y=wave(1, 0.25, 2))
    dance = flap(Anim(1.0), 60, 30, 2).rot('neck', z=wave(15, 0, 1)).pos('body', y=wave(1, 0, 2))
    lay = Anim(2.0).pos('body', y=const(-8)).rot('leg_l', x=const(80)).rot('leg_r', x=const(80)).rot('neck', x=const(10))
    anims = {
        'walk': walk,
        'run': run,
        'idle': Anim(4.0).rot('neck', x=wave(3, 0, 1), z=wave(4, 0.2, 1)).rot('head', y=wave(20, 0.3, 1)),
        'dance': dance,
        'lay_egg': lay,
    }
    return m, textures, anims


# ---------------------------------------------------------------- butterflies and moths

def wing_shape(dx, dz, span, kind):
    """Whether a wing texel (dx outwards from the body, dz along the body, front negative) is inside the wing."""
    if kind == 'moth':
        fore = (dx / span) ** 2 + ((dz + 1.5) / 4.0) ** 2 < 1
        hind = (dx / (span * 0.75)) ** 2 + ((dz - 2.5) / 3.0) ** 2 < 1
        return fore or hind
    fore = (dx / span) ** 2 + ((dz + 1.5) / 3.6) ** 2 < 1 and dz < 1.5
    hind = (dx / (span * 0.7)) ** 2 + ((dz - 1.8) / 2.8) ** 2 < 1
    return fore or hind


def insect(name, span, depth, kind):
    m = Model(name)
    body = m.bone('body', 'root', (0, 2, 0))
    if kind == 'moth':
        body.box(-1.5, 1, -3, 3, 2, 6, 'body')
        body.box(-1.5, 1, -5, 3, 2, 2, 'head')
    else:
        body.box(-1, 1, -3, 2, 2, 6, 'body')
        body.box(-1, 1, -5, 2, 2, 2, 'head')
    body.box(-1.5, 3, -5, 1, 3, 0, 'antenna')
    body.box(0.5, 3, -5, 1, 3, 0, 'antenna')
    half = (3 if kind == 'moth' else 2) / 2
    for wname, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(wname, body, (sx * half, 2.5, 0))
        w.box(half if sx > 0 else -half - span, 2.5, -depth / 2, span, 0, depth, 'wing')
    return m, half


def wing_paint(span, half, kind, pattern):
    def f(x):
        dx = abs(x.p[0]) - half
        dz = x.p[2]
        if not wing_shape(dx, dz, span, kind):
            return None
        return pattern(dx, dz, x)
    return f


def butterfly():
    span, depth = 8, 10
    m, half = insect('butterfly', span, depth, 'butterfly')

    def edge(dx, dz):
        return not wing_shape(dx + 1, dz, span, 'butterfly') or not wing_shape(dx, dz + (1 if dz > 0 else -1), span, 'butterfly')

    def pattern(fn):
        return lambda dx, dz, x: shade(fn(dx, dz, x), 0.95 + 0.1 * ((int(dx) * 7 + int(dz) * 3) % 3) / 2)

    def monarch(dx, dz, x):
        if edge(dx, dz):
            return (240, 236, 228) if (int(dx) + int(dz)) % 2 == 0 and dx > 2 else (20, 18, 16)
        if int(dx) % 3 == 0 or (dz > 0 and int(dz) % 3 == 0 and dx > 1):
            return (30, 22, 16)
        return rgb(0xE5852A)

    def cabbage_white(dx, dz, x):
        if dz < -2 and dx > span - 3:
            return (34, 34, 34)
        if 3 <= dx < 4 and -3 <= dz < -2:
            return (40, 40, 40)
        return rgb(0xF2F2EA)

    def clouded_yellow(dx, dz, x):
        if edge(dx, dz):
            return (60, 40, 20)
        if 3 <= dx < 4 and -2 <= dz < -1:
            return (30, 20, 10)
        return rgb(0xF0C830)

    def swallowtail(dx, dz, x):
        if edge(dx, dz):
            return (20, 18, 16)
        if dz > 2 and 2 <= dx < 4 and (int(dx) + int(dz)) % 2 == 0:
            return (60, 110, 220)
        if int(dz) % 3 == 0 and dz < 1:
            return (24, 22, 20)
        return rgb(0xF0E070)

    def blue_morpho(dx, dz, x):
        if edge(dx, dz) or dx > span - 2.5:
            return (240, 236, 228) if (int(dx) + int(dz)) % 3 == 0 else (16, 16, 20)
        return mix(rgb(0x1E7FE0), rgb(0x30B0F8), min(1, dx / span))

    common = {'body': fur(0x221C18, streak=0), 'head': mark(fur(0x221C18, streak=0), (side_eye(0, 0), 0x0A0808)),
              'antenna': flat(0x1A1614)}
    textures = {}
    for vname, fn in (('monarch', monarch), ('cabbage_white', cabbage_white), ('clouded_yellow', clouded_yellow),
                      ('swallowtail', swallowtail), ('blue_morpho', blue_morpho)):
        textures['textures/entity/butterfly/%s.png' % vname] = dict(common, wing=wing_paint(span, half, 'butterfly', pattern(fn)))
    fly = Anim(0.4).rot('left_wing', z=wave(55, 0, 1, -20)).rot('right_wing', z=wave(-55, 0, 1, 20)).pos('body', y=wave(0.5, 0.25))
    return m, textures, {'butterfly.fly': fly}


def moth():
    span, depth = 8, 12
    m, half = insect('moth', span, depth, 'moth')

    def polyphemus(dx, dz, x):
        if (dx - 4) ** 2 + (dz - 3) ** 2 < 2.3:
            return (230, 196, 60) if (dx - 4) ** 2 + (dz - 3) ** 2 > 0.6 else (30, 26, 40)
        if (dx - 4) ** 2 + (dz + 2) ** 2 < 0.8:
            return (230, 200, 120)
        if abs(dx - (span - 2.5)) < 0.6:
            return (220, 170, 170)
        return shade(rgb(0xB58A5A), 0.92 + 0.12 * ((int(dx) + int(dz)) % 2))

    def domestic_silk(dx, dz, x):
        if abs(dz + 1) < 0.6 and dx > 1:
            return (196, 188, 168)
        return shade(rgb(0xEAE4D4), 0.95 + 0.08 * ((int(dx) * 3 + int(dz)) % 2))

    textures = {
        'textures/entity/butterfly/polyphemus.png': {
            'body': fur(0x9A6E44, streak=0.1), 'head': mark(fur(0x9A6E44), (side_eye(0, 0), 0x0A0808)),
            'antenna': flat(0xC8A060), 'wing': wing_paint(span, half, 'moth', polyphemus)},
        'textures/entity/butterfly/domestic_silk.png': {
            'body': fur(0xF2EEE2, streak=0.1), 'head': mark(fur(0xF2EEE2), (side_eye(0, 0), 0x1A1614)),
            'antenna': flat(0x8A7A60), 'wing': wing_paint(span, half, 'moth', domestic_silk)},
    }
    fly = Anim(0.4).rot('left_wing', z=wave(55, 0, 1, -20)).rot('right_wing', z=wave(-55, 0, 1, 20))
    return m, textures, {'butterfly.fly': fly}


# ---------------------------------------------------------------- dragonfly

def dragonfly():
    m = Model('dragonfly')
    body = m.bone('body', 'root', (0, 3, 0))
    body.box(-1, 2, -2, 2, 2, 3, 'thorax')
    body.box(-1.5, 2, -4, 3, 2, 2, 'head')
    body.box(-0.5, 2.5, 1, 1, 1, 10, 'tail')
    for wname, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(wname, body, (sx, 4, 0))
        x0 = 1 if sx > 0 else -10
        w.box(x0, 4, -2, 9, 0, 2, 'wing')
        w.box(x0, 4, 0, 9, 0, 2, 'wing')
    for leg_x in (-1, 0.5):
        body.box(leg_x, 0, -1.5, 0.5 if False else 1, 2, 0, 'legs')

    def wing(x):
        dx = abs(x.p[0]) - 1
        if dx > 8.5 and x.lz in (0.5,) and False:
            return None
        if x.lz < 1 and dx > 7:
            return (60, 70, 80)
        if int(dx) % 3 == 0:
            return (150, 170, 190)
        return (214, 230, 240)

    textures = {}
    for vname, col, light in (('blue', 0x2F7DC0, 0x7CC0F0), ('green', 0x3A9A4A, 0x9AD88A), ('red', 0xC0302A, 0xF07A60)):
        textures['textures/entity/dragonfly/%s.png' % vname] = {
            'thorax': flat(col, 0.05),
            'head': mark(flat(light), (lambda x: x.side or x.face == 'front', flat(shade(rgb(col), 0.7)))),
            'tail': stripes(flat(col), 0x141414, period=2, width=0.5, axis=lambda p: p[2], wobble=0),
            'wing': wing,
            'legs': flat(0x1A1A1A),
        }
    fly = Anim(0.15).rot('left_wing', z=wave(25, 0, 1, -5)).rot('right_wing', z=wave(-25, 0, 1, 5))
    return m, textures, {'dragonfly.fly': fly}


# ---------------------------------------------------------------- firefly

def firefly():
    m = Model('firefly')
    body = m.bone('body', 'root', (0, 2, 0))
    body.box(-1, 2, -4, 2, 2, 2, 'head')
    body.box(-1.5, 2, -2, 3, 2, 3, 'thorax')
    body.box(-1, 1.5, 1, 2, 2, 3, 'lantern')
    for wname, sx in (('left_wing', -1), ('right_wing', 1)):
        w = m.bone(wname, body, (sx * 0.5, 4, -2))
        w.box(0 if sx > 0 else -2, 4, -2, 2, 1, 6, 'wing')
    body.box(-1.5, 4, -4, 1, 2, 0, 'antenna')
    body.box(0.5, 4, -4, 1, 2, 0, 'antenna')
    textures = {'textures/entity/firefly/firefly.png': {
        'head': mark(flat(0x1E1A16), (side_eye(0, 0, 1, 1), 0x0A0808)),
        'thorax': mark(flat(0x2E2620), (face_is('top'), flat(0xD8682A))),
        'lantern': mark(flat(0xD8D080), (face_is('top'), flat(0x3A3220))),
        'wing': mark(flat(0x3A3220, 0.08), (lambda x: x.face == 'top' and x.lx < 0.6, flat(0xC8A048))),
        'antenna': flat(0x1A1614),
    }}
    glow = (248, 240, 112)
    for face, fname in (('top', 'top'), ('back', 'back'), ('bottom', 'bottom'), ('left', 'left'), ('right', 'right')):
        textures['textures/entity/firefly/firefly_glow_%s.png' % fname] = {
            'lantern': (lambda f: lambda x: glow if x.face == f and not (f == 'top') else (glow if f == 'top' and x.face == 'top' and x.lz > 2 else None))(face)}
    fly = Anim(0.2).rot('left_wing', z=wave(30, 0, 1, -30)).rot('right_wing', z=wave(-30, 0, 1, 30)).pos('body', y=wave(0.3, 0, 1))
    return m, textures, {'firefly.fly': fly}


# ---------------------------------------------------------------- termite

def termite():
    m = Model('termite')
    body = m.bone('body', 'root', (0, 4, 0))
    body.box(-2, 3, -3, 4, 3, 4, 'thorax')
    body.box(-3, 2, 1, 6, 5, 9, 'abdomen')
    head = m.bone('head', body, (0, 5, -3))
    head.box(-2.5, 3, -8, 5, 4, 5, 'head')
    head.box(-2, 3, -11, 1, 1, 3, 'mandible')
    head.box(1, 3, -11, 1, 1, 3, 'mandible')
    head.box(-2.5, 7, -8, 1, 0, 4, 'antenna')
    head.box(1.5, 7, -8, 1, 0, 4, 'antenna')
    names = []
    for side, sx in (('l', -1), ('r', 1)):
        for k, z in enumerate((-2.5, -1, 0.5)):
            name = 'leg_%s%d' % (side, k + 1)
            names.append(name)
            leg = m.bone(name, body, (sx * 2, 4.5, z), (0, (k - 1) * 25 * sx, -sx * 35))
            leg.box(2 if sx > 0 else -7, 4, z - 0.5, 5, 1, 1, 'leg')
    textures = {'textures/entity/termite.png': {
        'thorax': flat(0xC88A4A),
        'abdomen': stripes(flat(0xE8DCC0, 0.04), 0xC8B898, period=2, width=0.5, axis=lambda p: p[2], wobble=0),
        'head': mark(flat(0xB86A2A, 0.05), (side_eye(1, 1), 0x2A1A10)),
        'mandible': flat(0x3A2010),
        'antenna': flat(0x9A5A2A),
        'leg': flat(0xC89060),
    }}
    walk = Anim(0.5)
    for name in names:
        group = (name[-1] in '13') == (name[4] == 'l')
        walk.rot(name, y=wave(20 if group else -20))
    anims = {
        'walk': walk,
        'idle': Anim(3.0).rot('head', y=wave(10, 0, 1), x=wave(4, 0.3, 2)),
    }
    return m, textures, anims


# ---------------------------------------------------------------- fish

def fish(name, body_wh, length, head_len, top, belly, extra):
    m = Model(name)
    w, h = body_wh
    body = m.bone('body', 'root', (0, h / 2 + 1, 0))
    body.box(-w / 2, 1, -length / 2, w, h, length, 'body')
    body.box(-w / 2 - (1 if name == 'catfish' else 0), 1, -length / 2 - head_len, w + (2 if name == 'catfish' else 0),
             h - (2 if name == 'catfish' else 1), head_len, 'head')
    body.box(0, 1 + h, -2, 0, 3, 5, 'fin')
    tail = m.bone('tail', body, (0, h / 2 + 1, length / 2))
    tail.box(-w / 4 - 0.5, 1 + h / 4, length / 2, w / 2 + 1, h / 2, 4, 'body')
    tail.box(0, 1 + h / 2 - 3.5, length / 2 + 4, 0, 7, 4, 'fin')
    return m


def catfish():
    m = fish('catfish', (6, 5), 10, 6, 0x5A5040, 0xC8C0A8, None)
    head = m.bone('whiskers', 'body', (0, 3, -11))
    head.box(-7, 2, -11, 3, 0, 3, 'whisker')
    head.box(4, 2, -11, 3, 0, 3, 'whisker')
    textures = {'textures/entity/catfish.png': {
        'body': spots(under(flat(0x5A5040, 0.06), flat(0xC8C0A8), 0.3), 0x3E3628, scale=1.3, thresh=0.72),
        'head': mark(under(flat(0x5A5040, 0.06), flat(0xC8C0A8), 0.3), (side_eye(1, 1), EYE), (front_rows(2, 1), 0x2A241C)),
        'fin': lambda x: None if (x.side and (x.ly + x.lz) % 3 < 0.6) else (74, 66, 52),
        'whisker': lambda x: (40, 34, 26) if (x.lx + x.lz) % 2 < 1 else None,
    }}
    return m, textures, swim_anims('catfish')


def bass():
    m = fish('bass', (4, 6), 9, 3, 0x6F7A3C, 0xE8E8D0, None)
    m['body'].box(-2, 1, -8, 4, 1, 1, 'jaw')
    textures = {'textures/entity/bass.png': {
        'body': mark(under(scales(0x6F7A3C, light=0.06), flat(0xE8E8D0), 0.35),
                     (lambda x: x.side and 2.5 < x.ly < 4 and int(x.p[2] + 20) % 3 != 0, flat(0x3E4420))),
        'head': mark(under(scales(0x6F7A3C), flat(0xE8E8D0), 0.35), (side_eye(1, 1), 0x8A2A10), (front_rows(3, 1), 0x2A2A1A)),
        'jaw': flat(0xD8D8C0),
        'fin': lambda x: None if (x.side and x.from_top == 0 and int(x.lz) % 2) else (90, 100, 50),
    }}
    return m, textures, swim_anims('bass')


def swim_anims(name):
    swim = Anim(1.0).rot('tail', y=wave(25)).rot('body', y=wave(5, 0.5))
    flop = Anim(0.5).rot('body', z=const(90)).rot('tail', y=wave(35, 0, 2)).pos('body', y=bump(2, 0, 0.5))
    return {name + '.swim': swim, name + '.flop': flop}


ANIMALS = [bird, duck, vulture, ostrich, butterfly, moth, dragonfly, firefly, termite, catfish, bass]
