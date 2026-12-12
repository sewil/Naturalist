"""Paint functions for texels: each takes a core.Ctx and returns a colour (r, g, b[, a]) or None (transparent)."""
import math

from core import rgb, mix, shade, hash01, vnoise


def _c(c):
    return rgb(c) if isinstance(c, int) else tuple(c)


def flat(c, var=0.05, seed=0):
    c = _c(c)
    return lambda x: shade(c, 1 + var * (2 * hash01(x.p[0] * 2, x.p[1] * 2, x.p[2] * 2, seed) - 1))


def fur(c, var=0.06, streak=0.06, low=0.12, top=0.06, seed=1):
    """Fur: texel noise, short vertical streaks, a little darker towards the bottom of each box, lighter on top."""
    c = _c(c)

    def f(x):
        n = var * (2 * hash01(x.p[0] * 2, x.p[1] * 2, x.p[2] * 2, seed) - 1)
        s = streak * (2 * hash01(x.p[0] * 2, int(x.p[1] / 2), x.p[2] * 2, seed + 7) - 1)
        g = 1.0
        if x.face == 'top':
            g += top
        elif x.face == 'bottom':
            g -= low
        elif x.h > 2:
            g -= low * (1 - x.ly / x.h) * 0.8
        return shade(c, g + n + s)
    return f


def scales(c, var=0.05, seed=3, light=0.12):
    """Reptile scales: a checker of slightly lighter and darker texels with bumps."""
    c = _c(c)

    def f(x):
        a, b, d = int(math.floor(x.p[0])), int(math.floor(x.p[1])), int(math.floor(x.p[2]))
        k = (a + b + d) % 2
        n = var * (2 * hash01(a, b, d, seed) - 1)
        bumps = light if hash01(a // 2, b // 2, d // 2, seed + 5) > 0.78 and k == 0 else 0
        return shade(c, 1 + n + (0.04 if k else -0.03) + bumps)
    return f


def under(top, under_paint, frac=0.3, faces=('bottom',)):
    """Uses under_paint on the bottom face and the lowest part of the side faces (a belly or chin)."""
    def f(x):
        if x.face in faces or (x.face in ('left', 'right', 'front', 'back') and x.ly < frac * x.h):
            return under_paint(x)
        return top(x)
    return f


def over(top_paint, base, frac=0.3):
    """Uses top_paint on the top face and the upper part of the sides (a darker back)."""
    def f(x):
        if x.face == 'top' or (x.face in ('left', 'right', 'front', 'back') and x.ly > (1 - frac) * x.h):
            return top_paint(x)
        return base(x)
    return f


def spots(base, col, scale=2.5, thresh=0.72, seed=11, faces=None):
    col = _c(col)

    def f(x):
        if (faces is None or x.face in faces) and vnoise(x.p[0], x.p[1], x.p[2], scale, seed) > thresh:
            return shade(col, 0.95 + 0.1 * hash01(*x.p, seed))
        return base(x)
    return f


def stripes(base, col, period=4, width=2, axis=lambda p: p[2], wobble=1.5, seed=13):
    col = _c(col)

    def f(x):
        v = axis(x.p) + wobble * (vnoise(x.p[0], x.p[1], x.p[2], 3, seed) - 0.5) * 2
        if (v % period) < width:
            return shade(col, 0.95 + 0.1 * hash01(*x.p, seed))
        return base(x)
    return f


def patches(base, line, cell=5.0, width=0.9, seed=17):
    """Giraffe-like patches: cells of `base` colour separated by lines of `line` colour (a 3D Voronoi)."""
    line = _c(line)

    def f(x):
        px, py, pz = x.p
        cx, cy, cz = math.floor(px / cell), math.floor(py / cell), math.floor(pz / cell)
        d = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    gx, gy, gz = cx + i, cy + j, cz + k
                    fx = (gx + hash01(gx, gy, gz, seed)) * cell
                    fy = (gy + hash01(gx, gy, gz, seed + 1)) * cell
                    fz = (gz + hash01(gx, gy, gz, seed + 2)) * cell
                    d.append(math.sqrt((px - fx) ** 2 + (py - fy) ** 2 + (pz - fz) ** 2))
        d.sort()
        if d[1] - d[0] < width:
            return shade(line, 0.95 + 0.1 * hash01(*x.p, seed))
        return base(x)
    return f


def bands(base, cols, period=3, axis=lambda p: p[2]):
    """Repeating colour bands along an axis (cols: list of (colour or paint, width))."""
    total = sum(w for _, w in cols)
    paints = [(c if callable(c) else flat(c), w) for c, w in cols]

    def f(x):
        v = axis(x.p) % total
        for p, w in paints:
            if v < w:
                return p(x)
            v -= w
        return base(x)
    return f


def mark(base, *features):
    """Draws features over base: each feature is (test(ctx) -> bool, paint or colour)."""
    feats = [(t, c if callable(c) else flat(c, 0.03)) for t, c in features]

    def f(x):
        for test, paint in feats:
            if test(x):
                return paint(x)
        return base(x)
    return f


def transparent(_):
    return None


# ---------------------------------------------------------------- feature tests


def side_eye(from_top, from_front, w=1, h=1):
    """A texel block on the left and right faces, counted from the top and front edges."""
    return lambda x: x.side and from_top <= x.from_top < from_top + h and from_front <= x.from_front < from_front + w


def front_eyes(from_top, from_mid, w=1, h=1):
    """Two texel blocks on the front face, symmetric about the middle."""
    return lambda x: x.face == 'front' and from_top <= x.from_top < from_top + h and from_mid <= x.from_mid < from_mid + w


def front_rows(from_top, h=1, max_mid=99):
    return lambda x: x.face == 'front' and from_top <= x.from_top < from_top + h and x.from_mid < max_mid


def face_is(*faces):
    return lambda x: x.face in faces


def front_tip(depth=1):
    """The front face and the first `depth` texels of every other face."""
    return lambda x: x.face == 'front' or (x.face != 'back' and x.from_front < depth)


def low(rows):
    """The lowest `rows` texels of the side faces, and the bottom."""
    return lambda x: x.face == 'bottom' or (x.face != 'top' and x.ly < rows)


def high(rows):
    return lambda x: x.face == 'top' or (x.face != 'bottom' and x.ly > x.h - rows)


def both(*tests):
    return lambda x: all(t(x) for t in tests)


def either(*tests):
    return lambda x: any(t(x) for t in tests)
