"""Small things Gorou holds, eats, waves around or gets rained on."""
import math
from shapely import affinity
from shapely.geometry import box
from vec import poly, strand, line, ell, U, M, hexc, INK, soften
import body as B

AMBER = hexc('CA7A2C')
HONEY = hexc('F6C477')
PINK = hexc('F48A97')
PINK_DK = hexc('D9586C')
WIND = hexc('BFE6EE')
WIND_HI = hexc('FFFFFF')
WOOD = hexc('B8834F')
WOOD_DK = hexc('7E5631')
PAPER = hexc('FFF7E8')
PAPER_SH = hexc('EADFC8')
DANGO = (hexc('F7A9B8'), hexc('FFF8EE'), hexc('A8D37E'))
TEAL = hexc('2E8C96')
TEAL_LT = hexc('6CC7C3')
TEAL_DK = hexc('1D5E68')
GOLD = hexc('E7C277')
GOLD_DK = hexc('A9803C')
RED = hexc('C23A35')
GEO = hexc('F2B33D')
GEO_HI = hexc('FFE9A8')
GEO_DK = hexc('B97817')
DIRT = hexc('A97C55')
DIRT_DK = hexc('7A5638')
PEARL = hexc('F9E3EC')
RAIN = hexc('9FD8EE')
SKIN = hexc('FFF0E4')
NAVY = hexc('2C3A5C')

LW = 9
LT = 4.5



def heart(x, y, r, rot=0):
    g = poly([(0, 0.95, 1), (-0.95, -0.05), (-0.85, -0.6), (-0.45, -0.85), (0, -0.5, 1),
              (0.45, -0.85), (0.85, -0.6), (0.95, -0.05)])
    g = affinity.scale(g, r, r, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def draw_heart(c, X, x, y, r, rot=0, alpha=1.0):
    g = heart(x, y, r, rot)
    c.ink(X.g(g), LT * 1.1)
    c.fill(X.g(g), PINK, alpha)
    c.fill(X.g(ell(x - r * 0.42, y - r * 0.42, r * 0.2, r * 0.14, -30)), hexc('FFFFFF'), 0.9 * alpha)


def draw_note(c, X, x, y, r, rot=0, pair=False):
    T = X @ M.of(x, y, rot, r / 30)
    if pair:
        g = U(ell(-16, 22, 11, 8, -20), ell(16, 16, 11, 8, -20),
              strand([(-7, 20), (-7, -24)], [5, 5]), strand([(25, 14), (25, -30)], [5, 5]),
              poly([(-9, -28, 1), (27, -34, 1), (27, -22, 1), (-9, -16, 1)]))
    else:
        g = U(ell(0, 18, 12, 9, -20), strand([(9, 15), (9, -28)], [5, 5]),
              strand([(9, -28), (20, -18), (22, -6)], [8, 5, 2]))
    c.ink(T.g(g), LT)
    c.fill(T.g(g), AMBER)


def draw_z(c, X, x, y, r, alpha=1.0):
    T = X @ M.of(x, y, -8, r / 20)
    g = line([(-12, -14), (12, -14), (-12, 14), (12, 14)], 7, smooth=False)
    c.ink(T.g(g), LT * 0.8)
    c.fill(T.g(g), HONEY, alpha)


def draw_sparkle(c, X, x, y, r, col=hexc('FFE7A8'), rot=0):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.3
        a = math.pi / 4 * k + math.radians(rot)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    g = poly(pts)
    c.ink(X.g(g), LT * 0.8)
    c.fill(X.g(g), col)


def draw_sweat(c, X, x, y, r=1.0):
    T = X @ M.of(x, y, 0, r)
    d = poly([(0, -26, 1), (12, -2), (13, 8), (0, 16), (-13, 8), (-12, -2)])
    c.part(T.g(d), hexc('CDEFFB'), 3.6)
    c.fill(T.g(ell(-4, 4, 3.5, 5)), hexc('FFFFFF'))


def wind(c, X, pts, w=10, alpha=1.0):
    """A soft stroke of wind, no outline: mint with a white core."""
    c.fill(X.g(strand(pts, [w * 0.2, w, w * 0.8, 0])), WIND, alpha)
    c.fill(X.g(strand(pts, [0, w * 0.4, w * 0.3, 0])), WIND_HI, alpha)


def swirl(c, X, x, y, r, turns=1.4, rot=0, w=9, alpha=1.0):
    pts = []
    n = 14
    for k in range(n):
        u = k / (n - 1)
        a = math.radians(rot) + u * turns * 2 * math.pi
        rr = r * (1 - 0.65 * u)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    wind(c, X, pts, w, alpha)



def draw_bubble(c, X, x, y, r, alpha=1.0):
    for k, (dx, dy, rr) in enumerate(((-r * 1.15, r * 1.25, r * 0.16), (-r * 0.85, r * 0.95, r * 0.26))):
        c.part(X.g(ell(x + dx, y + dy, rr)), hexc('FFFFFF'), LT * 0.8)
    g = U(ell(x, y, r, r * 0.8), ell(x - r * 0.55, y + r * 0.15, r * 0.55), ell(x + r * 0.6, y + r * 0.12, r * 0.55),
          ell(x, y - r * 0.55, r * 0.6))
    c.part(X.g(g), hexc('FFFFFF'), LT * 1.1)
    return g



def draw_bang(c, X, x, y, r=1.0, rot=0):
    """The little "!" that pops over his head."""
    T = X @ M.of(x, y, rot, r)
    g = U(poly([(-6, -26, 1), (6, -26, 1), (3, 6), (-3, 6)]), ell(0, 18, 6, 6))
    c.ink(T.g(g), LT)
    c.fill(T.g(g), AMBER)


def draw_paw(c, X, x, y, r=1.0, rot=0, col=None, alpha=1.0, ink=True):
    """A paw print: a big pad and four toe beans."""
    T = X @ M.of(x, y, rot, r)
    g = U(poly([(-14, 8, 1), (0, -2, 1), (14, 8, 1), (10, 18, 1), (0, 16, 1), (-10, 18, 1)]),
          ell(-17, -8, 5.5, 7, -20), ell(-6, -17, 5.5, 7, -6), ell(6, -17, 5.5, 7, 6), ell(17, -8, 5.5, 7, 20))
    if ink:
        c.ink(T.g(g), LT * 0.8)
    c.fill(T.g(g), col or AMBER, alpha)


def draw_dango(c, X, x, y, r=1.0, rot=0, bites=0):
    """Three-colour dango on a stick: pink, white, green. bites eats from the top."""
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, 40), (0, -62)], [5, 4], cap=True)), WOOD, LT * 0.8)
    for k, col in enumerate(DANGO):
        if k < bites:
            continue
        cy = -44 + k * 26
        g = ell(0, cy, 15, 13)
        if k == bites and bites > 0:
            g = g.difference(ell(-8, cy - 14, 9, 9))
        c.part(T.g(g), col, LT)
        c.fill(T.g(ell(-5, cy - 5, 4, 3)), hexc('FFFFFF'), 0.85)


def draw_bow(c, X, x, y, r=1.0, rot=0, pull=0.0):
    """His bow, held upright: a lacquered limb with gold tips. pull draws the
    string back to the left (the archer's side)."""
    T = X @ M.of(x, y, rot, r)
    limb = strand([(6, -100), (22, -60), (26, 0), (22, 60), (6, 100)], [6, 9, 11, 9, 6], cap=True)
    c.part(T.g(limb), hexc('2C2729'), LT)
    c.fill(T.g(strand([(22, -60), (26, 0), (22, 60)], [3, 3, 3]).intersection(limb)), TEAL_LT)
    for sy in (-1, 1):
        c.part(T.g(ell(6, 100 * sy, 6, 6)), GOLD, LT * 0.7)
    c.part(T.g(poly([(18, -14, 1), (32, -14, 1), (32, 14, 1), (18, 14, 1)])), RED, LT * 0.7)
    nx = 6 - 46 * pull
    c.fill(T.g(line([(6, -100), (nx, 0), (6, 100)], 2.6, smooth=False)), hexc('F6EFE4'))
    return M.of(x, y, rot, r).p(nx, 0)


def draw_arrow(c, X, x, y, r=1.0, rot=0, glow=0.0):
    """An arrow pointing along +x, the nock at the origin."""
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, 0), (120, 0)], [4.5, 4.5], cap=True)), WOOD, LT * 0.7)
    head = poly([(120, -8), (140, 0), (120, 8), (124, 0)])
    c.part(T.g(head), GEO if glow else hexc('D9D9DE'), LT * 0.7)
    for s in (-1, 1):
        c.part(T.g(poly([(4, 0), (24, 0), (16, 11 * s), (0, 11 * s)])), PAPER, LT * 0.7)
    if glow:
        c.fill(T.g(ell(138, 0, 16 * glow, 16 * glow)), GEO_HI, 0.5 * glow)


def draw_scroll(c, X, x, y, r=1.0, rot=0, open_=1.0, marks=1.0):
    """A tactics scroll, rolled at both ends, open between them."""
    T = X @ M.of(x, y, rot, r)
    w = 18 + 54 * open_
    sheet = poly([(-w, -34), (w, -34), (w, 34), (-w, 34)])
    c.part(T.g(sheet), PAPER, LT)
    if open_ > 0.4:
        k = min(1, (open_ - 0.4) / 0.6) * marks
        for i, yy in enumerate((-18, -4, 10, 22)):
            ln = (w - 26) * min(1, max(0, k * 4 - i))
            if ln > 2:
                c.fill(T.g(line([(-w + 14, yy), (-w + 14 + ln * 1.6, yy)], 3.2, smooth=False)), INK, 0.8)
        c.fill(T.g(ell(w - 22, -14, 9 * k + 0.1, 9 * k + 0.1)), RED, 0.85)
    for sx in (-1, 1):
        roll = poly([(sx * w - 8, -42, 1), (sx * w + 8, -42, 1), (sx * w + 8, 42, 1), (sx * w - 8, 42, 1)])
        c.part(T.g(roll), PAPER_SH, LT)
        for sy in (-1, 1):
            c.part(T.g(ell(sx * w, 46 * sy, 6, 5)), TEAL, LT * 0.7)


def draw_brush(c, X, x, y, r=1.0, rot=0, ink=1.0):
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, -70), (0, 6)], [9, 9], cap=True)), TEAL, LT * 0.8)
    c.fill(T.g(line([(-5, -50), (5, -50)], 3, smooth=False)), GOLD)
    tip = poly([(-7, 6), (7, 6), (6, 18, 1), (0, 34), (-6, 18, 1)])
    c.part(T.g(tip), PAPER, LT * 0.8)
    if ink > 0:
        c.fill(T.g(tip.intersection(box(-20, 16, 20, 40))), INK, ink)


def paper_strokes(w, h):
    return [[(-w / 2 + 16, -h / 2 + 22), (-w / 2 + 34, -h / 2 + 18), (-w / 2 + 40, -h / 2 + 38)],
            [(-w / 2 + 18, -h / 2 + 52), (-w / 2 + 44, -h / 2 + 48), (-w / 2 + 50, -h / 2 + 66)],
            [(-w / 2 + 64, -h / 2 + 22), (-w / 2 + 70, -h / 2 + 64)],
            [(-w / 2 + 58, -h / 2 + 40), (-w / 2 + 86, -h / 2 + 38)]]


def paper_pen(w, h, lines):
    """Where the brush tip is on the sheet when lines (0 to 1) of it are written."""
    st = paper_strokes(w, h)
    n = min(max(lines, 0), 0.999) * len(st)
    i = int(n)
    k = n - i
    s = st[i]
    u = k * (len(s) - 1)
    j = min(int(u), len(s) - 2)
    f = u - j
    a, b = s[j], s[j + 1]
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def draw_paper(c, X, x, y, w=150, h=96, rot=0, lines=1.0, stamp=0.0, squash=0.0):
    """A sheet on the floor with brush strokes and, at the end, a gold paw stamp."""
    T = X @ M.of(x, y, rot)
    g = poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
    c.part(T.g(g), hexc('FFFFFF'), LT)
    c.fill(T.g(box(-w / 2, h / 2 - 12, w / 2, h / 2)), hexc('DCE6EE'))
    c.fill(T.g(box(-w / 2, -h / 2, w / 2, -h / 2 + 12)), RED, 0.85)
    strokes = paper_strokes(w, h)
    n = lines * len(strokes)
    for i, s in enumerate(strokes):
        k = min(1, max(0, n - i))
        if k > 0.05:
            m = max(2, int(round(k * len(s))))
            pts = s[:m]
            if k < 1 and m >= 2:
                a, b = s[m - 2], s[min(m - 1, len(s) - 1)]
                pts = s[:m - 1] + [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)]
            c.fill(T.g(line(pts, 7)), INK)
    if stamp > 0:
        sq = 1 + 0.25 * squash
        draw_paw(c, T, w / 2 - 34, h / 2 - 30, 1.0 * stamp * sq, -12, col=AMBER, ink=False)
    return g


def draw_umbrella(c, X, x, y, r=1.0, rot=0, spin=0.0):
    """A small teal wagasa, its paper ribs shown as darker spokes."""
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, -60), (0, 96)], [6, 6], cap=True)), WOOD, LT * 0.8)
    c.part(T.g(strand([(0, 82), (0, 104), (-12, 112)], [9, 9, 9], cap=True)), RED, LT * 0.8)
    can = poly([(-112, -18, 1), (-80, -60, 1), (0, -86, 1), (80, -60, 1), (112, -18, 1), (84, -24), (56, -14), (28, -22),
                (0, -12), (-28, -22), (-56, -14), (-84, -24)])
    c.part(T.g(can), TEAL, LT)
    for k in range(-3, 4):
        ox = k * 30 + 10 * math.sin(spin)
        c.fill(T.g(line([(0, -84), (ox, -18)], 2.6, smooth=False).intersection(can.buffer(-2))), TEAL_DK, 0.8)
    c.fill(T.g(strand([(-80, -56), (0, -80), (80, -56)], [10, 10, 10]).intersection(can.buffer(-3))), TEAL_LT, 0.8)
    draw_paw(c, T, 0, -50, 0.75, 0, col=GOLD, ink=False)
    c.part(T.g(ell(0, -88, 6, 6)), GOLD, LT * 0.7)
    return can


def draw_drop(c, X, x, y, r=1.0, alpha=1.0):
    T = X @ M.of(x, y, 0, r)
    d = poly([(0, -14, 1), (6, -2), (7, 4), (0, 9), (-7, 4), (-6, -2)])
    c.ink(T.g(d), LT * 0.6)
    c.fill(T.g(d), RAIN, alpha)


def draw_splash(c, X, x, y, k, r=1.0):
    if k <= 0 or k >= 1:
        return
    T = X @ M.of(x, y, 0, r)
    for s in (-1, 1):
        p = (s * (8 + 18 * k), -12 * math.sin(math.pi * k))
        c.fill(T.g(ell(p[0], p[1], 3.5 * (1 - k) + 1, 3.5 * (1 - k) + 1)), RAIN)


def draw_ball(c, X, x, y, r=1.0, rot=0):
    """A temari ball: red with white and gold stitched bands."""
    T = X @ M.of(x, y, rot, r)
    g = ell(0, 0, 26, 26)
    c.part(T.g(g), RED, LT)
    for a in (0, 60, 120):
        band = affinity.rotate(ell(0, 0, 26, 8), a, origin=(0, 0)).difference(
            affinity.rotate(ell(0, 0, 26, 4), a, origin=(0, 0)))
        c.fill(T.g(band.intersection(g.buffer(-2))), PAPER)
    c.fill(T.g(ell(0, 0, 6, 6)), GOLD)
    c.fill(T.g(ell(-9, -10, 6, 4, -30)), hexc('FFFFFF'), 0.7)


def draw_banner(c, X, x, y, r=1.0, rot=0, wave=0.0, unfurl=1.0):
    """His war banner: a tall pole, a teal flag with a gold paw, a gold finial.
    The origin is the foot of the pole."""
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, 0), (0, -330)], [10, 9], cap=True)), hexc('2C2729'), LT)
    c.part(T.g(poly([(-9, -330), (0, -356, 1), (9, -330)])), GOLD, LT * 0.8)
    if unfurl <= 0.02:
        return
    L = 130 * unfurl
    top, bot = -322, -322 + 170
    pts_t = [(4 + L * u, top + 9 * math.sin(math.pi * 2 * u + wave) * u) for u in (0, 0.25, 0.5, 0.75, 1)]
    pts_b = [(4 + L * u, bot + 9 * math.sin(math.pi * 2 * u + wave + 0.6) * u - 26 * u) for u in (1, 0.75, 0.5, 0.25, 0)]
    flag = poly([(px, py, 1) for px, py in pts_t] + [(px, py, 1) for px, py in pts_b])
    c.part(T.g(flag), TEAL, LT)
    c.fill(T.g(flag.intersection(box(-10, top - 20, 30, bot + 20))), TEAL_DK, 0.7)
    cx = 4 + L * 0.55
    cy = (top + bot) / 2 - 8 + 6 * math.sin(wave + 1)
    c.part(T.g(ell(cx, cy, 34 * unfurl, 34 * unfurl)), PAPER, LT * 0.8)
    draw_paw(c, T, cx, cy + 2, 1.2 * unfurl, 0, col=GOLD_DK, ink=False)


def draw_geo(c, X, x, y, r=1.0, rot=0, alpha=1.0):
    """A small Geo crystal: an amber gem with a bright facet."""
    T = X @ M.of(x, y, rot, r)
    g = poly([(0, -22), (13, -6), (8, 20), (-8, 20), (-13, -6)])
    c.ink(T.g(g), LT * 0.8)
    c.fill(T.g(g), GEO, alpha)
    c.fill(T.g(poly([(0, -22), (13, -6), (0, -2)])), GEO_HI, alpha)
    c.fill(T.g(poly([(-13, -6), (0, -2), (-8, 20)])), GEO_DK, 0.6 * alpha)


def draw_dirt(c, X, x, y, r=1.0, rot=0):
    T = X @ M.of(x, y, rot, r)
    g = poly([(-12, -4, 1), (-4, -12, 1), (10, -9, 1), (13, 4, 1), (2, 12, 1), (-10, 9, 1)])
    c.part(T.g(g), DIRT, LT * 0.7)


def draw_mound(c, X, x, y, w=1.0, h=1.0):
    T = X @ M.of(x, y, 0, w, h)
    g = poly([(-70, 0), (-50, -20, 1), (-10, -34, 1), (30, -28, 1), (64, -10, 1), (74, 0)])
    c.part(T.g(g), DIRT, LT)
    for px, py in ((-30, -14), (8, -22), (40, -10)):
        c.fill(T.g(ell(px, py, 5, 3)), DIRT_DK, 0.7)


def draw_pearl(c, X, x, y, r=1.0, glow=0.0):
    """A sango pearl, the pink pearl of Watatsumi."""
    T = X @ M.of(x, y, 0, r)
    if glow > 0:
        c.fill(T.g(ell(0, 0, 34, 34)), hexc('FFF1F6'), 0.6 * glow)
    c.part(T.g(ell(0, 0, 18, 18)), PEARL, LT)
    c.fill(T.g(ell(4, 5, 13, 12).difference(ell(0, 0, 14, 14))), hexc('F3B8CC'), 0.8)
    c.fill(T.g(ell(-6, -6, 5, 4, -30)), hexc('FFFFFF'))


def draw_pat_hand(c, X, x, y, r=1.0, rot=0, fingers=0.0):
    """A soldier's hand reaching in from above for a head pat: navy cuff,
    a soft open hand, fingers that curl a little as it rubs."""
    T = X @ M.of(x, y, rot, r)
    c.part(T.g(strand([(0, -78), (0, -40)], [46, 44], cap=True)), NAVY, LW)
    c.fill(T.g(line([(-24, -52), (24, -52)], 6, smooth=False)), GOLD)
    k = fingers
    palm = U(ell(0, 0, 30, 26),
             *[strand([(fx, 0), (fx * 1.15, 28 - 6 * k * (1 if i % 2 else 0.6))], [14, 12], cap=True)
               for i, fx in enumerate((-20, -7, 7, 20))],
             strand([(-26, -6), (-42, 6)], [13, 11], cap=True))
    c.part(T.g(palm), SKIN, LW * 0.8)
    for fx in (-13, 0, 13):
        c.fill(T.g(line([(fx, 14), (fx * 1.1, 24)], 2.4).intersection(palm.buffer(-2))), hexc('F2C9B6'))
