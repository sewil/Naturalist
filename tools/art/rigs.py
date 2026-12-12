"""Animation builders shared by similar animals."""
from core import Anim, wave, hold, bump, const

LEGS = ('leg_fl', 'leg_fr', 'leg_bl', 'leg_br')


def legs4(model, parent, x, z_front, z_back, w, h, mat, front_h=None, d=None):
    """Four legs as bones leg_fl/leg_fr/leg_bl/leg_br pivoting at the hip: centred at x = -x/+x, with their
    front faces at z_front (front legs) and z_back (back legs), w wide, d deep (default w) and h tall."""
    d = d or w
    for name, sx, z0 in (('leg_fl', -1, z_front), ('leg_fr', 1, z_front), ('leg_bl', -1, z_back), ('leg_br', 1, z_back)):
        lh = front_h if (front_h and name.startswith('leg_f')) else h
        b = model.bone(name, parent, (sx * x, lh, z0 + d / 2))
        b.box(sx * x - w / 2, 0, z0, w, lh, d, mat)


def walk(length=1.0, amp=25, head=None, tail=None, body=None, bob=0.3, head_amp=3):
    a = Anim(length)
    a.rot('leg_fl', x=wave(amp)).rot('leg_br', x=wave(amp)).rot('leg_fr', x=wave(-amp)).rot('leg_bl', x=wave(-amp))
    if body:
        a.pos(body, y=wave(bob, 0.25, 2))
    if head:
        a.rot(head, x=wave(head_amp, 0, 2))
    if tail:
        a.rot(tail, y=wave(8, 0.1))
    return a


def gallop(length=0.6, amp=40, head=None, tail=None, body='body', pitch=5, bob=1.0):
    a = Anim(length)
    a.rot('leg_fl', x=wave(amp)).rot('leg_fr', x=wave(amp, 0.08))
    a.rot('leg_bl', x=wave(-amp, 0.5)).rot('leg_br', x=wave(-amp, 0.58))
    a.rot(body, x=wave(pitch, 0.25)).pos(body, y=wave(bob, 0.0, 1))
    if head:
        a.rot(head, x=wave(-pitch * 1.2, 0.25))
    if tail:
        a.rot(tail, x=wave(-12, 0.3))
    return a


def idle(length=4.0, head=None, tail=None, ears=(), breath='body'):
    a = Anim(length)
    if breath:
        a.pos(breath, y=wave(0.15, 0, 1))
    if head:
        a.rot(head, y=wave(6, 0.0), x=wave(2, 0.25, 2))
    if tail:
        a.rot(tail, y=wave(10, 0.0, 2))
    for k, ear in enumerate(ears):
        a.rot(ear, z=lambda t, s=(1 if k else -1): s * (12 * bump(1, 0.55, 0.65)(t)))
    return a


def sit(back_fold=60, body_tilt=-25, drop=4, head=None, tail=None, length=2.0):
    a = Anim(length)
    a.pos('body', y=const(-drop)).rot('body', x=const(body_tilt))
    a.rot('leg_bl', x=const(-back_fold - body_tilt)).rot('leg_br', x=const(-back_fold - body_tilt))
    a.rot('leg_fl', x=const(-body_tilt)).rot('leg_fr', x=const(-body_tilt))
    if head:
        a.rot(head, x=const(-body_tilt * 0.6))
    if tail:
        a.rot(tail, y=wave(6, 0, 1))
    return a


def lie(drop, head=None, head_x=15, tail=None, length=3.0, fold=80):
    a = Anim(length)
    a.pos('body', y=const(-drop))
    a.pos('body', y=wave(0.25, 0, 1))
    a.rot('leg_fl', x=const(-fold)).rot('leg_fr', x=const(-fold))
    a.rot('leg_bl', x=const(fold)).rot('leg_br', x=const(fold))
    if head:
        a.rot(head, x=const(head_x))
    return a


def eat(head, down=45, length=2.0, neck=None, neck_down=0, chew=4):
    a = Anim(length)
    if neck:
        a.rot(neck, x=hold(neck_down, 0.15, 0.85))
    a.rot(head, x=lambda t: hold(down, 0.15, 0.85)(t) + chew * bump(1, 0.25, 0.85)(t) * (1 if int(t * 16) % 2 else -1))
    return a
