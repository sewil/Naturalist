"""A small toolkit for blocky entity art: models built from boxes (GeckoLib/Bedrock geometry with box UV),
textures painted per box face, animations sampled from functions, and a software renderer for previews.

Coordinates are model pixels (16 per block), y up, the animal's front towards -z (Blockbench's "north").
"""
import math
import struct
import zlib

# ---------------------------------------------------------------- colours and noise


def rgb(value):
    """0xRRGGBB -> (r, g, b)."""
    return ((value >> 16) & 0xff, (value >> 8) & 0xff, value & 0xff)


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def shade(c, f):
    return tuple(max(0, min(255, int(round(x * f)))) for x in c[:3])


def hash01(*values):
    n = 0x9E3779B9
    for v in values:
        n = (n ^ (int(v) & 0xffffffff)) * 0x85EBCA6B & 0xffffffff
        n = (n ^ (n >> 13)) * 0xC2B2AE35 & 0xffffffff
        n ^= n >> 16
    return n / 0xffffffff


def vnoise(x, y, z, scale=1.0, seed=0):
    """Smooth value noise in [0, 1]."""
    x, y, z = x / scale, y / scale, z / scale
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    xf, yf, zf = x - xi, y - yi, z - zi
    s = lambda t: t * t * (3 - 2 * t)
    u, v, w = s(xf), s(yf), s(zf)
    total = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                weight = (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
                total += weight * hash01(xi + dx, yi + dy, zi + dz, seed)
    return total


# ---------------------------------------------------------------- PNG


def encode_png(width, height, pixels):
    """pixels: list of rows of (r, g, b, a)."""
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for p in row:
            raw.extend(p)

    def chunk(kind, data):
        c = kind + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))


class Image:
    def __init__(self, width, height, fill=(0, 0, 0, 0)):
        self.width, self.height = width, height
        self.px = [[fill] * width for _ in range(height)]

    def set(self, x, y, c):
        if 0 <= x < self.width and 0 <= y < self.height:
            if len(c) == 3:
                c = tuple(c) + (255,)
            self.px[y][x] = c

    def get(self, x, y):
        return self.px[y][x]

    def png(self):
        return encode_png(self.width, self.height, self.px)

    def paste(self, other, ox, oy):
        for y in range(other.height):
            for x in range(other.width):
                c = other.px[y][x]
                if c[3]:
                    self.set(ox + x, oy + y, c)


# ---------------------------------------------------------------- geometry

FACES = ('top', 'bottom', 'front', 'back', 'right', 'left')  # right = +x side, left = -x side (in file space)


class Cube:
    def __init__(self, bone, origin, size, mat):
        self.bone, self.origin, self.size, self.mat = bone, tuple(origin), tuple(int(s) for s in size), mat
        self.uv = None

    def region(self):
        w, h, d = self.size
        return 2 * d + 2 * w, d + h

    def faces(self):
        """(face, (u, v) of its texture rectangle, (fw, fh), corner(i, j) -> 3D point, normal)."""
        x0, y0, z0 = self.origin
        w, h, d = self.size
        u, v = self.uv
        return [
            ('top', (u + d, v), (w, d), lambda i, j: (x0 + w - i, y0 + h, z0 + d - j), (0, 1, 0)),
            ('bottom', (u + d + w, v), (w, d), lambda i, j: (x0 + w - i, y0, z0 + j), (0, -1, 0)),
            ('front', (u + d, v + d), (w, h), lambda i, j: (x0 + w - i, y0 + h - j, z0), (0, 0, -1)),
            ('back', (u + 2 * d + w, v + d), (w, h), lambda i, j: (x0 + i, y0 + h - j, z0 + d), (0, 0, 1)),
            ('right', (u, v + d), (d, h), lambda i, j: (x0 + w, y0 + h - j, z0 + d - i), (1, 0, 0)),
            ('left', (u + d + w, v + d), (d, h), lambda i, j: (x0, y0 + h - j, z0 + i), (-1, 0, 0)),
        ]


class Bone:
    def __init__(self, model, name, parent, pivot, rotation=(0, 0, 0)):
        self.model, self.name, self.parent = model, name, parent
        self.pivot, self.rotation = tuple(pivot), tuple(rotation)
        self.cubes = []

    def box(self, x, y, z, w, h, d, mat):
        """A box from (x, y, z) (its low corner) with size (w, h, d), painted with material `mat`."""
        c = Cube(self, (x, y, z), (w, h, d), mat)
        self.cubes.append(c)
        return c

    def cbox(self, cx, y, z, w, h, d, mat):
        """A box centred on x = cx."""
        return self.box(cx - w / 2, y, z, w, h, d, mat)


class Model:
    def __init__(self, name):
        self.name = name
        self.bones = []
        self.by_name = {}
        self.bone('root', None, (0, 0, 0))
        self.tex_w = self.tex_h = None
        # how the game shows an adult by default, for previews: bones the code hides, and bone scales it sets
        self.preview_hidden = []
        self.preview_scale = {}

    def bone(self, name, parent, pivot, rotation=(0, 0, 0)):
        if name in self.by_name:
            raise ValueError('duplicate bone ' + name)
        if isinstance(parent, str):
            parent = self.by_name[parent]
        b = Bone(self, name, parent, pivot, rotation)
        self.bones.append(b)
        self.by_name[name] = b
        return b

    def __getitem__(self, name):
        return self.by_name[name]

    def cubes(self):
        return [c for b in self.bones for c in b.cubes]

    # -- texture layout

    def pack(self):
        cubes = sorted(self.cubes(), key=lambda c: (-c.region()[1], -c.region()[0]))
        widest = max(c.region()[0] for c in cubes)
        best = None
        for width in (16, 32, 64, 128, 256, 512):
            if width < widest:
                continue
            x = y = shelf = 0
            spots = []
            for c in cubes:
                rw, rh = c.region()
                if x + rw > width:
                    x, y, shelf = 0, y + shelf, 0
                spots.append((c, (x, y)))
                x += rw
                shelf = max(shelf, rh)
            height = 16
            while height < y + shelf:
                height *= 2
            score = max(width, height) * 4 + width + height
            if best is None or score < best[0]:
                best = (score, width, height, spots)
        _, self.tex_w, self.tex_h, spots = best
        for c, uv in spots:
            c.uv = uv

    def geo(self):
        if self.tex_w is None:
            self.pack()
        bones = []
        for b in self.bones:
            entry = {'name': b.name, 'pivot': [r(v) for v in b.pivot]}
            if b.parent:
                entry['parent'] = b.parent.name
            if any(b.rotation):
                entry['rotation'] = [r(v) for v in b.rotation]
            if b.cubes:
                entry['cubes'] = [{'origin': [r(v) for v in c.origin], 'size': list(c.size), 'uv': list(c.uv)} for c in b.cubes]
            bones.append(entry)
        lo, hi = self.bounds()
        width = max(hi[0] - lo[0], hi[2] - lo[2]) / 16 + 1
        return {'format_version': '1.12.0', 'minecraft:geometry': [{
            'description': {'identifier': 'geometry.naturalist.' + self.name, 'texture_width': self.tex_w,
                            'texture_height': self.tex_h, 'visible_bounds_width': r(width),
                            'visible_bounds_height': r((hi[1] - lo[1]) / 16 + 1), 'visible_bounds_offset': [0, r(hi[1] / 32), 0]},
            'bones': bones}]}

    def bounds(self):
        pts = [corner for c in self.cubes() for corner in box_corners(c)]
        return ([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)])

    # -- painting

    def paint(self, skin, base=None):
        """skin: material -> paint(ctx) giving (r, g, b[, a]) or None (transparent). Materials missing from
        the skin are left transparent (for overlay layers)."""
        if self.tex_w is None:
            self.pack()
        img = base or Image(self.tex_w, self.tex_h)
        for c in self.cubes():
            fn = skin.get(c.mat)
            if fn is None:
                continue
            for face, (u, v), (fw, fh), corner, normal in c.faces():
                for j in range(fh):
                    for i in range(fw):
                        p = corner(i + 0.5, j + 0.5)
                        col = fn(Ctx(c, face, p, normal, i, j, fw, fh))
                        if col is not None:
                            img.set(u + i, v + j, col)
        return img


def r(v):
    v = round(v, 3)
    return int(v) if v == int(v) else v


def box_corners(c):
    x0, y0, z0 = c.origin
    w, h, d = c.size
    return [(x0 + a * w, y0 + b * h, z0 + e * d) for a in (0, 1) for b in (0, 1) for e in (0, 1)]


class Ctx:
    """What a paint function knows about a texel."""
    __slots__ = ('cube', 'face', 'p', 'n', 'i', 'j', 'fw', 'fh', 'lx', 'ly', 'lz', 'w', 'h', 'd')

    def __init__(self, cube, face, p, n, i, j, fw, fh):
        self.cube, self.face, self.p, self.n, self.i, self.j, self.fw, self.fh = cube, face, p, n, i, j, fw, fh
        x0, y0, z0 = cube.origin
        self.w, self.h, self.d = cube.size
        # texel position inside the box: lx from the left (-x) side, ly from the bottom, lz from the front
        self.lx, self.ly, self.lz = p[0] - x0, p[1] - y0, p[2] - z0

    @property
    def side(self):
        return self.face in ('left', 'right')

    @property
    def from_top(self):
        return int(self.h - self.ly)

    @property
    def from_front(self):
        return int(self.lz)

    @property
    def from_mid(self):
        """Distance in texels from the box's centre line (x), 0 for the two middle texels of even widths."""
        return abs(self.lx - self.w / 2) - 0.5


# ---------------------------------------------------------------- animation


class Anim:
    def __init__(self, length, loop=True, steps=None):
        self.length, self.loop = length, loop
        self.steps = steps or max(4, min(24, int(round(length * 16))))
        self.tracks = {}

    def rot(self, bone, x=None, y=None, z=None):
        self._add(bone, 'rotation', (x, y, z))
        return self

    def pos(self, bone, x=None, y=None, z=None):
        self._add(bone, 'position', (x, y, z))
        return self

    def _add(self, bone, channel, fns):
        cur = self.tracks.setdefault(bone, {}).setdefault(channel, [None, None, None])
        for k, f in enumerate(fns):
            if f is None:
                continue
            if not callable(f):
                f = const(f)
            if cur[k] is None:
                cur[k] = f
            else:
                prev = cur[k]
                cur[k] = (lambda a, b: lambda t: a(t) + b(t))(prev, f)

    def sample(self, t):
        """Pose at phase t in [0, 1]: bone -> {'rotation': (x, y, z), 'position': (x, y, z)}."""
        out = {}
        for bone, chans in self.tracks.items():
            out[bone] = {ch: tuple((f(t) if f else 0.0) for f in fns) for ch, fns in chans.items()}
        return out

    def json(self):
        bones = {}
        for bone, chans in self.tracks.items():
            entry = {}
            for ch, fns in chans.items():
                frames = {}
                for s in range(self.steps + 1):
                    t = s / self.steps
                    frames[fmt_time(t * self.length)] = [r(round((f(t) if f else 0.0), 2)) for f in fns]
                entry[ch] = frames
            bones[bone] = entry
        out = {'animation_length': r(self.length), 'bones': bones}
        if self.loop:
            out['loop'] = True
        return out


def fmt_time(t):
    return ('%.4f' % t).rstrip('0').rstrip('.') if t else '0.0'


def const(v):
    return lambda t: v


def wave(amp, phase=0.0, freq=1, offset=0.0):
    """A loop-safe sine: amp * sin(2pi (freq t + phase)) + offset."""
    return lambda t: offset + amp * math.sin(2 * math.pi * (freq * t + phase))


def bump(amp, start=0.0, end=1.0):
    """0 outside [start, end], a smooth hump of height amp inside."""
    def f(t):
        if t <= start or t >= end:
            return 0.0
        return amp * math.sin(math.pi * (t - start) / (end - start))
    return f


def hold(amp, rise=0.15, fall=0.85):
    """Ramps from 0 to amp, holds, and returns to 0 (for one-shot poses)."""
    def f(t):
        if t < rise:
            return amp * smooth(t / rise)
        if t > fall:
            return amp * smooth((1 - t) / (1 - fall))
        return amp
    return f


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def animation_file(anims):
    return {'format_version': '1.8.0', 'animations': {k: a.json() for k, a in anims.items()},
            'geckolib_format_version': 2}


# ---------------------------------------------------------------- preview renderer


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def translate(x, y, z):
    return [[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]


def rot_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]


def rot_y(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]]


def rot_z(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def apply(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def bone_matrices(model, pose=None, hidden=()):
    """World matrix per bone, as GeckoLib poses them (up to a mirror in x, which keeps symmetric models alike):
    a file rotation of +x tips the front down, as with Bedrock's head pitch."""
    pose = pose or {}
    mats = {}
    for b in model.bones:
        parent = mats[b.parent.name] if b.parent else translate(0, 0, 0)
        p = pose.get(b.name, {})
        rx, ry, rz = (a + c for a, c in zip(b.rotation, p.get('rotation', (0, 0, 0))))
        px, py, pz = p.get('position', (0, 0, 0))
        m = mat_mul(parent, translate(px, py, pz))
        m = mat_mul(m, translate(*b.pivot))
        m = mat_mul(m, rot_z(-rz))
        m = mat_mul(m, rot_y(ry))
        m = mat_mul(m, rot_x(-rx))
        sx, sy, sz = p.get('scale', model.preview_scale.get(b.name, (1, 1, 1)))
        m = mat_mul(m, [[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]])
        m = mat_mul(m, translate(*[-v for v in b.pivot]))
        mats[b.name] = m
    return mats


def render(model, texture, yaw=35, pitch=25, scale=4, pose=None, hidden=(), size=None, light=(0.4, 0.8, -0.45)):
    """Orthographic render of the model; yaw turns the model, pitch tilts the view down."""
    mats = bone_matrices(model, pose)
    view = mat_mul(rot_x(-pitch), rot_y(yaw))  # the viewer looks at the front (from -z), from above
    hidden_set = set(hidden) | set(model.preview_hidden)

    def is_hidden(b):
        while b:
            if b.name in hidden_set:
                return True
            b = b.parent
        return False

    quads = []
    for c in model.cubes():
        if is_hidden(c.bone):
            continue
        m = mat_mul(view, mats[c.bone.name])
        for face, (u, v), (fw, fh), corner, normal in c.faces():
            if fw == 0 or fh == 0:
                continue
            o = apply(m, corner(0, 0))
            a = apply(m, corner(1, 0))
            b = apply(m, corner(0, 1))
            e1 = tuple(a[k] - o[k] for k in range(3))
            e2 = tuple(b[k] - o[k] for k in range(3))
            n = cross(e1, e2)
            ln = math.sqrt(sum(x * x for x in n)) or 1
            quads.append((o, e1, e2, (u, v), (fw, fh), tuple(x / ln for x in n)))
    pts = []
    for o, e1, e2, _, (fw, fh), _ in quads:
        for i, j in ((0, 0), (fw, 0), (0, fh), (fw, fh)):
            pts.append((o[0] + e1[0] * i + e2[0] * j, o[1] + e1[1] * i + e2[1] * j))
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    W = size[0] if size else int((maxx - minx) * scale) + 8
    H = size[1] if size else int((maxy - miny) * scale) + 8
    ox = W / 2 - (minx + maxx) / 2 * scale
    oy = H / 2 + (miny + maxy) / 2 * scale
    img = Image(W, H)
    zbuf = [[1e9] * W for _ in range(H)]
    lx, ly, lz = light
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    for o, e1, e2, (u, v), (fw, fh), n in quads:
        s0 = (ox + o[0] * scale, oy - o[1] * scale)
        a = (e1[0] * scale, -e1[1] * scale)
        b = (e2[0] * scale, -e2[1] * scale)
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-6:
            continue
        corners = [(s0[0] + a[0] * i + b[0] * j, s0[1] + a[1] * i + b[1] * j) for i, j in ((0, 0), (fw, 0), (0, fh), (fw, fh))]
        x_lo, x_hi = int(max(0, min(p[0] for p in corners))), int(min(W - 1, max(p[0] for p in corners) + 1))
        y_lo, y_hi = int(max(0, min(p[1] for p in corners))), int(min(H - 1, max(p[1] for p in corners) + 1))
        light_f = 0.55 + 0.45 * abs(n[0] * lx + n[1] * ly + n[2] * lz) / ll
        for sy in range(y_lo, y_hi + 1):
            for sx in range(x_lo, x_hi + 1):
                dx, dy = sx + 0.5 - s0[0], sy + 0.5 - s0[1]
                i = (dx * b[1] - dy * b[0]) / det
                j = (a[0] * dy - a[1] * dx) / det
                if not (0 <= i < fw and 0 <= j < fh):
                    continue
                depth = o[2] + e1[2] * i + e2[2] * j
                if depth >= zbuf[sy][sx]:
                    continue
                col = texture.get(u + int(i), v + int(j))
                if col[3] < 128:
                    continue
                zbuf[sy][sx] = depth
                img.set(sx, sy, shade(col, light_f) + (255,))
    return img


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def sheet(images, columns, bg=(70, 90, 110, 255), pad=6, labels=None):
    cw = max(i.width for i in images) + pad
    ch = max(i.height for i in images) + pad
    rows = (len(images) + columns - 1) // columns
    out = Image(cw * columns + pad, ch * rows + pad, bg)
    for k, im in enumerate(images):
        out.paste(im, pad + (k % columns) * cw, pad + (k // columns) * ch)
    return out


def upscale(img, f):
    out = Image(img.width * f, img.height * f)
    for y in range(img.height):
        for x in range(img.width):
            c = img.px[y][x]
            for yy in range(f):
                for xx in range(f):
                    out.px[y * f + yy][x * f + xx] = c
    return out
