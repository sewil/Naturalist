"""16x16 item and block textures, drawn with simple shapes, and the zebra's texture (vanilla donkey layout)."""
import math

from core import Image, rgb, mix, shade, hash01, vnoise


class Canvas(Image):
    def __init__(self, w=16, h=16):
        super().__init__(w, h)

    def put(self, x, y, c, noise=0.0, seed=0):
        x, y = int(x), int(y)
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        c = rgb(c) if isinstance(c, int) else tuple(c[:3])
        if noise:
            c = shade(c, 1 + noise * (2 * hash01(x, y, seed) - 1))
        self.set(x, y, c + (255,))

    def ellipse(self, cx, cy, rx, ry, c, noise=0.06, angle=0.0, seed=0):
        ca, sa = math.cos(angle), math.sin(angle)
        for y in range(self.height):
            for x in range(self.width):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u, v = dx * ca + dy * sa, -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                    self.put(x, y, c(x, y) if callable(c) else c, noise, seed)

    def line(self, x0, y0, x1, y1, c, width=1, noise=0.05):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for dx in range(width):
                for dy in range(width):
                    self.put(x + dx - width // 2, y + dy - width // 2, c, noise)

    def rect(self, x0, y0, x1, y1, c, noise=0.05):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c(x, y) if callable(c) else c, noise)

    def outline(self, f=0.62, inner=True):
        """Darkens the shape's edge texels, the way item sprites have a darker rim."""
        src = [row[:] for row in self.px]
        for y in range(self.height):
            for x in range(self.width):
                if src[y][x][3] == 0:
                    continue
                edge = any(not (0 <= x + dx < self.width and 0 <= y + dy < self.height) or src[y + dy][x + dx][3] == 0
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if edge:
                    self.px[y][x] = shade(src[y][x], f) + (255,)
        return self

    def highlight(self, f=1.18):
        """Lightens the texels on the shape's upper-left edge."""
        src = [row[:] for row in self.px]
        for y in range(self.height):
            for x in range(self.width):
                if src[y][x][3] and (x == 0 or y == 0 or src[y - 1][x][3] == 0 or src[y][x - 1][3] == 0):
                    self.px[y][x] = shade(src[y][x], f) + (255,)
        return self


# ---------------------------------------------------------------- food


def steak(raw, fat, cooked=False, seed=1):
    c = Canvas()
    c.ellipse(8, 8.5, 6.5, 4.6, raw, 0.07, angle=-0.5, seed=seed)
    for k in range(5):
        x, y = 4 + k * 2, 11 - k * 1.3
        c.put(x, y, fat)
        c.put(x + 1, y, fat)
    if cooked:
        for y in range(16):
            for x in range(16):
                if c.px[y][x][3] and (x + y) % 5 == 0:
                    c.put(x, y, shade(c.px[y][x], 0.7))
    return c.outline().highlight()


def whole_bird(skin, cooked=False):
    c = Canvas()
    c.ellipse(8.5, 7.5, 5.5, 4.5, skin, 0.06)
    c.ellipse(4.5, 11.5, 2.2, 1.8, skin, 0.06)
    c.ellipse(11.5, 11.5, 2.2, 1.8, skin, 0.06)
    c.put(3, 13, 0xF0ECE4)
    c.put(12, 13, 0xF0ECE4)
    if cooked:
        c.ellipse(9, 6, 2, 1.2, shade(rgb(skin), 1.2), 0)
    return c.outline().highlight()


def drumstick(meat, cooked=False):
    c = Canvas()
    c.line(3, 13, 7, 9, 0xF0ECE4, 2, 0.03)
    c.put(2, 14, 0xF0ECE4)
    c.put(1, 13, 0xF0ECE4)
    c.put(3, 15, 0xF0ECE4)
    c.ellipse(10, 6, 4.6, 4, meat, 0.07, angle=-0.7)
    if cooked:
        c.ellipse(11, 5, 1.6, 1, shade(rgb(meat), 1.25), 0)
    return c.outline().highlight()


def tail_item(col, cooked=False):
    c = Canvas()
    for k in range(12):
        t = k / 11
        x = 3 + t * 10
        y = 12 - math.sin(t * math.pi * 0.9) * 7 + t * 2
        r = 2.2 - t * 1.7
        c.ellipse(x, y, max(0.6, r), max(0.6, r), col, 0.08)
    if not cooked:
        for y in range(16):
            for x in range(16):
                if c.px[y][x][3] and (x * 3 + y) % 7 == 0:
                    c.put(x, y, shade(rgb(col), 0.75))
    return c.outline().highlight()


def fish_item(body, belly, fin, whiskers=False, stripe=None):
    c = Canvas()
    c.ellipse(7, 8, 6, 3.6, lambda x, y: belly if y > 9 else body, 0.06)
    for k in range(4):
        c.line(12 + k * 0.3, 8 - k, 12 + k * 0.3, 8 + k, fin, 1, 0.05)
    c.line(5, 4, 9, 4, fin, 1, 0.05)
    if stripe:
        c.line(3, 8, 11, 8, stripe, 1, 0.1)
    c.outline()
    c.put(3, 7, 0x141010)
    if whiskers:
        c.line(1, 9, 0, 12, 0x2A241C, 1, 0)
        c.line(2, 9, 2, 12, 0x2A241C, 1, 0)
    return c


def egg_item(col, spots=None, big=False):
    c = Canvas()
    if big:
        c.ellipse(8, 8.5, 5, 6.2, col, 0.04)
    else:
        c.ellipse(8, 9, 3.8, 4.8, col, 0.04)
    if spots:
        for y in range(16):
            for x in range(16):
                if c.px[y][x][3] and hash01(x, y, 3) > 0.82:
                    c.put(x, y, spots)
    return c.outline(0.75).highlight(1.1)


def fried_egg():
    c = Canvas()
    c.ellipse(8, 8.5, 6.5, 5.2, 0xF5F2E8, 0.03, angle=0.3)
    c.ellipse(8.5, 8, 2.6, 2.4, 0xF2C230, 0.06)
    c.outline(0.8)
    c.put(7, 7, 0xFFF0A0)
    return c


# ---------------------------------------------------------------- materials


def antler():
    c = Canvas()
    col = 0xD8C8A8
    c.line(3, 14, 9, 4, col, 2, 0.06)
    c.line(9, 4, 13, 2, col, 1, 0.06)
    c.line(9, 4, 9, 1, col, 1, 0.06)
    c.line(6, 9, 11, 8, col, 1, 0.06)
    c.line(11, 8, 13, 6, col, 1, 0.06)
    c.line(5, 11, 2, 8, col, 1, 0.06)
    return c.outline(0.7).highlight()


def pelt(col, accent, pattern='fur'):
    c = Canvas()
    c.rect(4, 3, 11, 12, col, 0.08)
    for (x, y) in ((2, 2), (12, 2), (2, 12), (12, 12)):
        c.rect(x, y, x + 1, y + 1, col, 0.08)
    c.rect(6, 13, 9, 14, col, 0.08)
    c.rect(6, 1, 9, 2, col, 0.08)
    for y in range(16):
        for x in range(16):
            if not c.px[y][x][3]:
                continue
            if pattern == 'fur' and hash01(x, y // 2, 7) > 0.7:
                c.put(x, y, accent)
            if pattern == 'scales' and (x + y) % 3 == 0:
                c.put(x, y, accent)
    return c.outline().highlight()


def snail_shell():
    c = Canvas()
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - 8, y + 0.5 - 8.5
            d = math.sqrt(dx * dx + dy * dy)
            if d < 6.3:
                ang = math.atan2(dy, dx)
                ring = (d + ang / (2 * math.pi) * 2.4) % 2.4
                c.put(x, y, 0xD8B888 if ring < 0.9 else 0x8A5A30, 0.05)
    return c.outline().highlight()


def grub(col=0xF0E0C0):
    c = Canvas()
    for k in range(9):
        a = math.pi * (0.15 + k * 0.17)
        c.ellipse(8 + math.cos(a) * 4, 8 + math.sin(a) * 4, 2.2, 2.2, col if k % 2 else shade(rgb(col), 0.88), 0.03)
    c.ellipse(8 + math.cos(math.pi * 0.15) * 4, 8 + math.sin(math.pi * 0.15) * 4, 1.8, 1.8, 0xC88A4A, 0.03)
    return c.outline(0.7)


def cattail_fluff():
    c = Canvas()
    for (x, y, r) in ((6, 9, 3.6), (10, 8, 3.4), (8, 5.5, 3.0), (9, 11, 2.6)):
        c.ellipse(x, y, r, r, 0xF0EAD8, 0.05)
    for (x, y) in ((5, 8), (9, 6), (11, 10), (7, 11)):
        c.put(x, y, 0x8A6A44)
    return c.outline(0.82)


def glow_goop():
    c = Canvas()
    c.ellipse(8, 10, 6, 4, 0xC8E040, 0.06)
    c.ellipse(7, 6.5, 3.5, 3, 0xD8F060, 0.05)
    c.outline(0.7)
    c.put(6, 5, 0xFFFFC0)
    c.put(5, 9, 0xF8FFA0)
    return c


# ---------------------------------------------------------------- tools and creatures


def bug_net():
    c = Canvas()
    c.line(1, 15, 7, 9, 0x8A6A44, 2, 0.05)
    for y in range(16):
        for x in range(16):
            d = math.sqrt((x + 0.5 - 10.5) ** 2 + (y + 0.5 - 5.5) ** 2)
            if d < 4.6:
                c.put(x, y, 0xF0F0EA if (x + y) % 2 else 0xD8D8D0)
            elif d < 5.6:
                c.put(x, y, 0x5A5A5A, 0.05)
    return c


def grub_on_a_stick():
    c = Canvas()
    c.line(1, 15, 12, 4, 0x8A6A44, 2, 0.05)
    c.line(13, 3, 14, 9, 0xE8E8E0, 1, 0)
    g = grub()
    for y in range(16):
        for x in range(16):
            p = g.px[y][x]
            if p[3]:
                nx, ny = 10 + (x - 8) // 2, 10 + (y - 8) // 2
                if 0 <= nx < 16 and 0 <= ny < 16:
                    c.put(nx, ny, p)
    return c


def butterfly_item(wing, accent, body=0x221C18):
    c = Canvas()
    for sx in (-1, 1):
        c.ellipse(8 + sx * 3.6, 6, 3.4, 3.8, wing, 0.05)
        c.ellipse(8 + sx * 2.8, 11, 2.6, 2.8, wing, 0.05)
    c.outline(0.55)
    for y in range(16):
        for x in range(16):
            if c.px[y][x][3] and hash01(x, y, 5) > 0.8:
                c.put(x, y, accent)
    c.line(8, 4, 8, 13, body, 1, 0)
    c.line(7.5, 4, 7.5, 13, body, 1, 0)
    c.put(6, 2, body)
    c.put(9, 2, body)
    return c


def caterpillar_item():
    c = Canvas()
    cols = [0xF2EEE6, 0x141414, 0xE8C820, 0x141414]
    for k in range(7):
        c.ellipse(3 + k * 1.7, 10 - math.sin(k / 6 * math.pi) * 3, 1.9, 1.9, cols[k % 4], 0.03)
    c.ellipse(14, 10, 1.6, 1.6, 0x141414, 0)
    return c


def bucket(contents):
    c = Canvas()
    metal = 0xA8A8A8
    for y in range(4, 15):
        half = 5.5 - (y - 4) * 0.18
        for x in range(16):
            if abs(x + 0.5 - 8) <= half:
                c.put(x, y, metal, 0.04)
    c.outline(0.6)
    for x in range(3, 13):
        c.put(x, 4, 0x6A6A6A)
    for x in range(4, 12):
        c.put(x, 5, contents[0])
        c.put(x, 6, contents[1] if (x % 3) else contents[0])
    c.line(3, 4, 3, 2, 0x6A6A6A, 1, 0)
    c.line(12, 4, 12, 2, 0x6A6A6A, 1, 0)
    c.line(4, 1, 11, 1, 0x6A6A6A, 1, 0)
    return c


def chrysalis_item():
    c = Canvas()
    c.line(8, 1, 8, 3, 0xD8D0C0, 1, 0)
    c.ellipse(8, 9, 3.4, 5.6, 0x7A9A4A, 0.06)
    c.outline(0.65)
    for (x, y) in ((6, 7), (9, 6), (7, 11), (10, 10)):
        c.put(x, y, 0xE0C050)
    return c


def duckweed_item():
    c = Canvas()
    for k in range(9):
        x, y = 3 + hash01(k, 1) * 10, 3 + hash01(k, 2) * 10
        c.ellipse(x, y, 1.6, 1.3, 0x4E9A2E if k % 2 else 0x6EBA4E, 0.05)
    return c.outline(0.7)


def cattail_item():
    c = Canvas()
    c.line(7, 15, 7, 2, 0x5E7A3A, 1, 0.05)
    c.line(10, 15, 11, 4, 0x6E8A44, 1, 0.05)
    c.rect(6, 3, 8, 8, 0x6A4A2A, 0.08)
    c.line(4, 15, 3, 7, 0x6E8A44, 1, 0.05)
    return c.outline(0.75)


# ---------------------------------------------------------------- blocks


def planks_crate(top=False):
    c = Canvas()
    for y in range(16):
        for x in range(16):
            wood = 0xA8844E if (y // 4) % 2 == 0 else 0x9A7846
            if top:
                wood = 0xA8844E if (x // 4) % 2 == 0 else 0x9A7846
            edge = x in (0, 15) or y in (0, 15)
            gap = (not top and y % 4 == 3) or (top and x % 4 == 3)
            c.put(x, y, 0x6A4A26 if edge else (0x5A3E20 if gap else wood), 0.06)
    for k in range(16):
        if not top:
            c.put(k, k, 0x7A5A30)
            c.put(k, 15 - k, 0x7A5A30)
    return c


def cattail_block(top):
    c = Canvas()
    for x, h, col in ((3, 16, 0x6E8A44), (7, 14, 0x5E7A3A), (11, 15, 0x6E8A44), (13, 10, 0x7A9A4A)):
        if top:
            for y in range(16 - (h - 6), 16):
                c.put(x, y, col, 0.06)
        else:
            for y in range(16 - h, 16):
                c.put(x, y, col, 0.06)
    if top:
        for x in (3, 7, 11):
            for y in range(4, 10):
                c.put(x - 1 if x != 7 else x, y, 0x6A4A2A, 0.08)
                c.put(x, y, 0x5E3E22, 0.08)
            c.put(x, 2, 0x8AA060)
            c.put(x, 3, 0x8AA060)
    else:
        for y in range(4, 16):
            c.put(1 + (y // 6), y, 0x7A9A4A, 0.05)
            c.put(14 - (y // 6), y, 0x7A9A4A, 0.05)
    return c


def duckweed_block():
    c = Canvas()
    for k in range(30):
        x, y = int(hash01(k, 11) * 16), int(hash01(k, 12) * 16)
        c.put(x, y, 0x5E9A3A, 0.1)
        if hash01(k, 13) > 0.4:
            c.put(x + 1, y, 0x6EAA44, 0.1)
        if hash01(k, 14) > 0.5:
            c.put(x, y + 1, 0x4E8A2E, 0.1)
    return c


def solid(col, accent, density=0.15, seed=0):
    c = Canvas()
    for y in range(16):
        for x in range(16):
            c.put(x, y, accent if hash01(x, y, seed) < density else col, 0.06, seed)
    return c


def egg_block(col, spots, cracks=0):
    c = solid(col, spots, 0.12, 4)
    for k in range(cracks * 6):
        x, y = int(hash01(k, 21) * 16), int(hash01(k, 22) * 16)
        c.put(x, y, 0x4A4034)
    return c


def teddy_texture():
    c = Canvas()
    for y in range(16):
        for x in range(16):
            c.put(x, y, 0xA0703C, 0.1, 3)
    c.rect(5, 9, 10, 13, 0xE0C090)
    return c


# ---------------------------------------------------------------- zebra (vanilla donkey texture layout, 64x64)


def zebra():
    img = Image(64, 64)
    white = (236, 236, 230)
    black = (30, 30, 32)

    def put(x, y, c):
        img.set(x, y, shade(c, 0.95 + 0.1 * hash01(x, y, 9)) + (255,))

    def stripe(v, period=4):
        w = vnoise(v * 0.7, 0, 0, 2, 3)
        return (v + w * 1.5) % period < 1.6

    # body (0, 32), 10 x 10 x 22: top (22..32, 32..54), bottom (32..42, 32..54), sides and ends below
    for y in range(32, 64):
        for x in range(0, 64):
            if y < 54:
                if 22 <= x < 32:          # top: stripes across the back
                    put(x, y, black if stripe(y - 32 + abs(x - 27) * 0.4) else white)
                elif 32 <= x < 42:        # belly
                    put(x, y, white)
                elif x < 22 or x >= 42:
                    continue
            else:
                col = x
                if x < 22:                # right side: vertical stripes
                    put(x, y, black if stripe(col + (y - 54) * 0.3) else white)
                elif x < 32:              # chest
                    put(x, y, black if stripe(y - 54, 3) else white)
                elif x < 54:              # left side
                    put(x, y, black if stripe(53 - col + (y - 54) * 0.3) else white)
                else:                     # rump
                    put(x, y, black if stripe(abs(x - 59) * 1.3 + (y - 54), 4) else white)
    # neck (0, 35), 4 x 12 x 7
    for y in range(35, 54):
        for x in range(0, 22):
            put(x, y, black if stripe(y, 3.5) else white)
    # head (0, 13), 6 x 5 x 7, and muzzle (0, 25), 4 x 5 x 5
    for y in range(13, 25):
        for x in range(0, 26):
            put(x, y, black if stripe(x * 0.5 + y, 3) else white)
    for y in range(25, 35):
        for x in range(0, 18):
            put(x, y, (40, 38, 38))
    for (x, y) in ((5, 21), (14, 21)):
        put(x, y, (10, 10, 10))
    # donkey ears (0, 12), 2 x 7 x 1
    for y in range(12, 20):
        for x in range(0, 6):
            put(x, y, black if y < 14 else white)
    # mane (56, 36), 2 x 16 x 2
    for y in range(36, 54):
        for x in range(56, 64):
            put(x, y, black if (y + x // 2) % 3 else white)
    # legs (48, 21), 4 x 11 x 4
    for y in range(21, 36):
        for x in range(48, 64):
            put(x, y, (24, 24, 24) if y >= 34 else (black if stripe(y, 3) else white))
    # tail (42, 36), 3 x 14 x 4
    for y in range(36, 54):
        for x in range(42, 56):
            put(x, y, black if y > 47 else (black if stripe(y, 3) else white))
    # chests (26, 21), 8 x 8 x 3
    for y in range(21, 32):
        for x in range(26, 48):
            put(x, y, (110, 78, 42) if (x + y) % 6 else (80, 56, 30))
    # saddle and halter (26, 0), (32, 2), (1, 1), (19, 0)
    for y in range(0, 21):
        for x in range(26, 64):
            if img.px[y][x][3] == 0:
                put(x, y, (106, 64, 36) if y % 5 else (60, 36, 20))
    for y in range(1, 12):
        for x in range(1, 25):
            if img.px[y][x][3] == 0:
                put(x, y, (70, 44, 26))
    for y in range(0, 7):
        for x in range(19, 31):
            if img.px[y][x][3] == 0:
                put(x, y, (70, 44, 26))
    return img
