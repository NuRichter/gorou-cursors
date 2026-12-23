"""Gorou's head, drawn in head space.

Head space: the face spans x -150..150, the chin sits at y 150, the eyes
at y 46. His hair clip is on his right side, which is the left of the
picture (negative x) when he faces us. The big white lock falls from the
crown to between his eyes, and a thin white strand frames his left cheek.
His dog ears sit high on the head and move on their own.
"""
import math
from shapely import affinity
from shapely.geometry import box
from vec import poly, strand, line, ell, U, M, hexc, INK, soften

HAIR = hexc('C99350')
HAIR_HI = hexc('E8C17E')
HAIR_SH = hexc('A06C34')
HAIR_BK = hexc('8E5D2C')
SNOW = hexc('FFFBF5')
SNOW_SH = hexc('E4D9CB')
EAR_IN = hexc('F6B9B4')
SKIN = hexc('FFF0E4')
SKIN_SH = hexc('F7D5C4')
BLUSH = hexc('FF9A92')
LINER = hexc('E0565E')
EYE = [(0, hexc('0A4752')), (0.35, hexc('10858F')), (0.72, hexc('29C2BE')), (1, hexc('9AF2E6'))]
PUPIL = hexc('073239')
WHITE = hexc('FFFFFF')
MOUTH = hexc('A33A36')
TONGUE = hexc('F48C88')
SWEAT = hexc('CDEFFB')
GOLD = hexc('E7C277')
GOLD_DK = hexc('A9803C')
RIBBON = hexc('2A2327')

EYE_Y = 46  # eyes sit below the middle of the head, which reads younger
LW = 9      # silhouette line in head space
LT = 4.5    # inner lines
TIP = 3.6   # hair ends are small and round: spiky, never needle sharp

FACE = [(-150, -60), (-149, 30), (-138, 88), (-104, 128), (-52, 150), (0, 156), (52, 150),
        (104, 128), (138, 88), (149, 30), (150, -60), (118, -150), (0, -175), (-118, -150)]

# Short spiky hair behind the face: the points stick out at the nape and the sides.
BACK = [(0, -204), (108, -188), (170, -128), (196, -46), (214, -6, 1), (192, 22), (204, 70, 1), (176, 84),
        (186, 132, 1), (150, 118), (130, 150, 1), (104, 100), (-104, 100), (-130, 150, 1), (-150, 118),
        (-186, 132, 1), (-176, 84), (-204, 70, 1), (-192, 22), (-214, -6, 1), (-196, -46), (-170, -128),
        (-108, -188)]

CAP = [(-186, -60), (-184, -132), (-134, -194), (-46, -218), (46, -218), (134, -194),
       (184, -132), (186, -60), (150, -84), (0, -104), (-150, -84)]

# back to front. each lock: spine, widths. Messy, fanned, tips flicked outward.
BEHIND = [
    ([(-164, -90), (-200, -50), (-226, -24)], [46, 26, 0]),
    ([(164, -86), (198, -44), (224, -20)], [46, 26, 0]),
    ([(118, -182), (160, -190), (192, -172)], [38, 18, 0]),
    ([(-120, -180), (-160, -186), (-190, -166)], [36, 17, 0]),
]
LOCKS = [
    ([(-96, -128), (-120, -70), (-142, -26), (-168, -2)], [60, 44, 22, 0]),
    ([(92, -128), (118, -72), (140, -30), (166, -8)], [60, 44, 22, 0]),
    ([(-56, -132), (-70, -62), (-90, -14), (-116, 16)], [64, 48, 24, 0]),
    ([(56, -126), (70, -64), (86, -18), (108, 6)], [58, 44, 22, 0]),
    ([(-20, -124), (-26, -64), (-30, -16), (-24, 22)], [52, 40, 20, 0]),
    # long side locks to the jaw, the right one carries the clip
    ([(-138, -104), (-160, -30), (-166, 50), (-156, 116), (-140, 150)], [58, 52, 38, 18, 0]),
    ([(140, -104), (160, -30), (164, 48), (154, 110), (138, 140)], [56, 50, 36, 16, 0]),
]
# the big white lock, crown to the bridge of the nose
SNOW_LOCK = ([(-8, -216), (14, -154), (36, -96), (44, -36), (30, 22)], [52, 70, 58, 34, 0])
SNOW_SPLIT = ([(-14, -206), (-22, -150), (-18, -96), (-6, -58)], [30, 30, 16, 0])
SNOW_SIDE = ([(118, -84), (142, -20), (148, 52), (136, 112), (116, 148)], [18, 17, 13, 7, 0])
# the spiky crown
CROWN = [
    ([(-10, -206), (-26, -246), (-50, -270)], [40, 26, 0]),
    ([(8, -210), (20, -256), (44, -284)], [42, 28, 0]),
    ([(30, -200), (64, -232), (96, -240)], [34, 20, 0]),
    ([(-36, -198), (-70, -222), (-98, -226)], [32, 18, 0]),
]


def hs(spine, widths):
    """A lock of hair with a small round end."""
    w = list(widths)
    if w[-1] == 0:
        w[-1] = TIP
    return strand(spine, w, tip=True)


def bend(spine, root, swing, curl=0.0):
    """Rotate a spine around root, more toward the tip: hair that trails."""
    out = []
    n = len(spine) - 1
    for i, (x, y) in enumerate(spine):
        u = i / n if n else 1
        a = math.radians(swing * (0.35 + 0.65 * u) + curl * u * u)
        dx, dy = x - root[0], y - root[1]
        out.append((root[0] + dx * math.cos(a) - dy * math.sin(a), root[1] + dx * math.sin(a) + dy * math.cos(a)))
    return out


# ---------- ears ----------
# Each ear turns around its base. rot 0 stands up and a little out, positive
# rot lays it back and out (shy, sulky), negative rot pricks it forward. fold
# bends the tip over (relaxed, happy).
EAR_BASE = {-1: (-104, -176), 1: (104, -176)}


def ear_shapes(side, rot=0.0, fold=0.0):
    bx, by = EAR_BASE[side]
    s = side
    tip = (bx + 46 * s, by - 150)
    outer = poly([(bx - 52 * s, by + 26), (bx - 44 * s, by - 46), (bx - 6 * s, by - 112), tip,
                  (bx + 62 * s, by - 96), (bx + 74 * s, by - 34), (bx + 64 * s, by + 30)])
    outer = soften(outer, 7)
    inner = poly([(bx - 30 * s, by + 8), (bx - 24 * s, by - 42), (bx + 6 * s, by - 96), (bx + 40 * s, by - 124),
                  (bx + 50 * s, by - 78), (bx + 52 * s, by - 24), (bx + 40 * s, by + 14)])
    inner = soften(inner, 5)
    # white fur at the front of the ear, in soft spikes
    fur = poly([(bx - 36 * s, by + 18), (bx - 30 * s, by - 20), (bx - 12 * s, by - 26), (bx - 20 * s, by - 52),
                (bx + 4 * s, by - 50), (bx - 2 * s, by - 82), (bx + 20 * s, by - 70), (bx + 26 * s, by - 100),
                (bx + 38 * s, by - 72), (bx + 52 * s, by - 60), (bx + 46 * s, by - 26), (bx + 58 * s, by - 4),
                (bx + 46 * s, by + 18)])
    fur = soften(fur, 3)
    shapes = [outer, inner, fur]
    if fold > 0:
        # a relaxed ear: a little shorter and rounder at the tip
        shapes = [affinity.scale(g, 1.0 + 0.06 * fold, 1.0 - 0.22 * fold, origin=(bx, by + 20)) for g in shapes]
    a = rot * s
    return [affinity.rotate(g, a, origin=(bx, by + 10)) for g in shapes]


def draw_ear(c, X, side, rot=0.0, fold=0.0):
    sh = ear_shapes(side, rot, fold)
    outer, inner, fur = sh[0], sh[1], sh[2]
    c.part(X.g(outer), HAIR, LW)
    c.fill(X.g(outer.difference(affinity.translate(outer, -10 * side, 6))), HAIR_SH, 0.8)
    c.fill(X.g(inner), EAR_IN)
    c.fill(X.g(fur.intersection(outer.buffer(-3))), SNOW)
    c.fill(X.g(line([(EAR_BASE[side][0] + 14 * side, EAR_BASE[side][1] - 4),
                     (EAR_BASE[side][0] + 22 * side, EAR_BASE[side][1] - 50)], 3).intersection(fur)), SNOW_SH)


# ---------- eyes ----------

def eye_shapes(cx, cy, side, kind, look=(0, 0)):
    """Returns the parts of one eye. side -1 is picture left."""
    lid = kind if isinstance(kind, (int, float)) else LIDS[kind]
    o = side  # outer corner direction
    top = [(cx - 40 * o, cy + lid + 8), (cx - 10 * o, cy + lid - 2), (cx + 22 * o, cy + lid + 1),
           (cx + 42 * o, cy + lid + 7)]
    white = poly([(cx - 40 * o, cy + lid + 8), (cx - 10 * o, cy + lid - 2), (cx + 22 * o, cy + lid + 1),
                  (cx + 42 * o, cy + lid + 7), (cx + 38 * o, cy + 26), (cx + 22 * o, cy + 44),
                  (cx, cy + 48), (cx - 22 * o, cy + 44), (cx - 37 * o, cy + 24)])
    ix, iy = cx + look[0], cy + 6 + look[1]
    iris = ell(ix, iy, 31, 43).intersection(white)
    pupil = ell(ix, iy - 2, 12, 18).intersection(white)
    lidsh = white.intersection(box(cx - 60, cy - 80, cx + 60, cy + lid + 20))
    hi1 = ell(ix - 11 * o + 1, iy - 14, 11, 14).intersection(white.buffer(-2))
    hi2 = ell(ix + 12 * o, iy + 20, 6, 6).intersection(white.buffer(-2))
    hi3 = ell(ix + 14 * o, iy - 20, 3.5, 3.5).intersection(white.buffer(-2))
    lash = line(top, 10)
    flick = line([(cx + 38 * o, cy + lid + 7), (cx + 52 * o, cy + lid + 1), (cx + 60 * o, cy + lid - 8)], 7)
    low = line([(cx - 20 * o, cy + 47), (cx + 4 * o, cy + 49), (cx + 22 * o, cy + 44)], 3.2)
    # the red liner under the outer half, his signature
    liner = strand([(cx + 2 * o, cy + 52), (cx + 26 * o, cy + 46), (cx + 46 * o, cy + 30)], [3, 9, 2])
    return dict(white=white, iris=iris, pupil=pupil, lidsh=lidsh, hi=[hi1, hi2, hi3],
                lash=U(lash, flick), low=low, liner=liner, irisbox=(ix, iy))


LIDS = {'open': -30, 'soft': -22, 'calm': -12, 'wide': -42, 'sleepy': -2, 'sharp': -16}


def lid_of(kind, shut):
    """Blink: lower the lid of an open eye kind. shut 0 is open, 1 is closed."""
    if shut <= 0.02 or kind not in LIDS:
        return kind
    if shut >= 0.72:
        return 'closed'
    return LIDS[kind] + (16 - LIDS[kind]) * shut / 0.72


def star(x, y, r, k=0.28):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * k
        a = math.pi / 4 * i - math.pi / 2
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 1))
    return poly(pts)


def draw_eye(c, X, cx, cy, side, kind, look=(0, 0), sparkle=False):
    X = X @ M.about(cx, cy, 0, 1.12)   # big eyes, more than a quarter of the head
    o = side
    if kind in ('closed', 'sleep'):
        dy = 10 if kind == 'closed' else 18
        pts = [(cx - 34 * o, cy + dy), (cx - 4 * o, cy + dy + 15), (cx + 30 * o, cy + dy + 4)]
        c.fill(X.g(line(pts, 9)), INK)
        c.fill(X.g(line([(cx + 26 * o, cy + dy + 6), (cx + 42 * o, cy + dy + 2), (cx + 48 * o, cy + dy - 6)], 6)), INK)
        c.fill(X.g(strand([(cx + 4 * o, cy + dy + 22), (cx + 28 * o, cy + dy + 14), (cx + 44 * o, cy + dy + 2)],
                          [2, 7, 2])), LINER, 0.8)
        return
    if kind == 'happy':
        pts = [(cx - 32 * o, cy + 24), (cx - 2 * o, cy + 2), (cx + 32 * o, cy + 22)]
        c.fill(X.g(line(pts, 10)), INK)
        return
    if kind == 'squeeze':
        pts = [(cx - 30 * o, cy + 2), (cx + 18 * o, cy + 16), (cx - 30 * o, cy + 32)]
        c.fill(X.g(line(pts, 9, smooth=False)), INK)
        return
    if kind == 'flat':  # unimpressed little lines
        c.fill(X.g(line([(cx - 30 * o, cy + 14), (cx + 32 * o, cy + 10)], 9)), INK)
        return
    e = eye_shapes(cx, cy, side, kind, look)
    c.fill(X.g(e['liner']), LINER, 0.75)
    c.fill(X.g(e['white']), WHITE)
    ix, iy = e['irisbox']
    c.grad(X.g(e['iris']), EYE, X.p(ix, iy - 43), X.p(ix, iy + 43))
    c.fill(X.g(e['pupil']), PUPIL, 0.85)
    c.fill(X.g(e['lidsh']), hexc('0A4752'), 0.35)
    c.fill(X.g(e['iris'].boundary.buffer(1.6)).intersection(X.g(e['white'])), hexc('0A4752'), 0.8)
    for h in e['hi']:
        c.fill(X.g(h), WHITE)
    if sparkle:
        c.fill(X.g(star(ix + 10 * side, iy - 2, 11)), WHITE)
        c.fill(X.g(star(ix - 12 * side, iy + 18, 6)), WHITE)
    c.fill(X.g(e['lash']), INK)
    c.fill(X.g(e['low']), INK)


def draw_brow(c, X, cx, side, kind):
    """Little brows peek under the fringe only when they matter."""
    o = side
    y = EYE_Y - 44
    if kind == 'worry':
        pts = [(cx - 26 * o, y - 2), (cx + 22 * o, y + 8)]
    elif kind == 'cross':
        pts = [(cx - 26 * o, y + 10), (cx + 22 * o, y - 2)]
    else:
        return
    c.fill(X.g(line(pts, 6)), HAIR_SH)


# ---------- mouth ----------

def fang(x, y, s=1.0):
    return poly([(x - 5 * s, y), (x + 5 * s, y), (x + 0.5 * s, y + 9 * s, 1)])


def draw_mouth(c, X, kind, x=0, y=110):
    if kind == 'smile':
        c.fill(X.g(line([(x - 12, y - 2), (x, y + 4), (x + 12, y - 2)], 4.5)), INK)
    elif kind == 'fang':  # closed smile, one little fang peeking
        c.fill(X.g(line([(x - 14, y - 3), (x, y + 4), (x + 14, y - 3)], 4.5)), INK)
        c.part(X.g(fang(x - 7, y + 2, 0.9)), WHITE, 2.6)
    elif kind == 'w':  # the dog mouth, :3
        c.fill(X.g(line([(x - 15, y - 3), (x - 7, y + 5), (x, y - 1), (x + 7, y + 5), (x + 15, y - 3)], 4.2)), INK)
    elif kind == 'tiny':
        c.fill(X.g(line([(x - 6, y + 1), (x + 6, y + 1)], 4)), INK)
    elif kind == 'pout':
        c.fill(X.g(line([(x - 10, y + 4), (x - 3, y - 1), (x + 4, y + 2), (x + 11, y - 1)], 4.2)), INK)
    elif kind == 'o':
        c.part(X.g(ell(x, y + 2, 7, 9)), MOUTH, 3.2)
    elif kind in ('grin', 'bark'):
        if kind == 'grin':  # the big toothy grin from his splash art, softened
            g = poly([(x - 24, y - 6, 1), (x + 24, y - 6, 1), (x + 15, y + 10), (x, y + 16), (x - 15, y + 10)])
        else:
            g = poly([(x - 13, y - 6, 1), (x + 13, y - 6, 1), (x + 11, y + 12), (x, y + 18), (x - 11, y + 12)])
        c.part(X.g(g), MOUTH, 3.4)
        c.fill(X.g(ell(x, y + 14, 11, 6).intersection(g)), TONGUE)
        for fx in ((-14, 14) if kind == 'grin' else (-7, 7)):
            c.fill(X.g(fang(x + fx, y - 6, 1.1).intersection(g.buffer(1))), WHITE)
    elif kind == 'open':
        g = poly([(x - 15, y - 4, 1), (x + 15, y - 4, 1), (x + 9, y + 10), (x, y + 13), (x - 9, y + 10)])
        c.part(X.g(g), MOUTH, 3.4)
        c.fill(X.g(ell(x, y + 10, 8, 5).intersection(g)), TONGUE)
    elif kind == 'blep':  # tongue out in concentration
        c.fill(X.g(line([(x - 11, y - 2), (x, y + 3), (x + 11, y - 2)], 4.2)), INK)
        c.part(X.g(poly([(x - 1, y + 2, 1), (x + 13, y + 2, 1), (x + 12, y + 14, 1), (x + 2, y + 15, 1)])), TONGUE, 2.8)
    elif kind == 'wavy':
        c.fill(X.g(line([(x - 16, y + 2), (x - 8, y - 3), (x, y + 2), (x + 8, y - 3), (x + 16, y + 2)], 4)), INK)
    elif kind == 'yawn':
        g = ell(x, y + 6, 15, 19)
        c.part(X.g(g), MOUTH, 3.4)
        c.fill(X.g(ell(x, y + 18, 10, 6).intersection(g)), TONGUE)
        for fx in (-8, 8):
            c.fill(X.g(fang(x + fx, y - 12, 0.9).intersection(g.buffer(1))), WHITE)


# ---------- hair ----------

def back_geom():
    return soften(poly(BACK), 6)


def draw_back(c, X):
    g = back_geom()
    c.part(X.g(g), HAIR_BK, LW)


def face_geom():
    return poly(FACE)


def locks(sway=0.0):
    """Front locks. The long side locks trail with sway."""
    out = []
    for i, (s, w) in enumerate(LOCKS):
        if i >= 5:
            s = bend(s, s[0], sway * (1 if i == 5 else 1.1))
        out.append((s, w))
    return out


def snow(sway=0.0):
    s, w = SNOW_LOCK
    s1, w1 = SNOW_SPLIT
    s2, w2 = SNOW_SIDE
    main = U(hs(bend(s, s[1], sway * 0.4), w), hs(bend(s1, s1[1], sway * 0.3), w1))
    return main, hs(bend(s2, s2[0], sway * 1.1), w2)


def crown(rot=0.0, s=1.0):
    g = U(*[hs(sp, w) for sp, w in CROWN])
    if s != 1.0:
        g = affinity.scale(g, s, s, origin=(0, -200))
    if rot:
        g = affinity.rotate(g, rot, origin=(0, -204))
    return g


def front_geom(sway=0.0):
    a, b = snow(sway)
    return U(poly(CAP), *[hs(s, w) for s, w in BEHIND + locks(sway)], a, b)


def draw_face(c, X, ex):
    face = face_geom()
    c.part(X.g(face), SKIN, LW)
    fr = front_geom(sway=ex.get('sway', 0.0))
    sh = affinity.translate(fr, 4, 16).intersection(face)
    c.fill(X.g(sh), SKIN_SH)
    look = ex.get('look', (0, 0))
    kind = ex.get('eyes', 'soft')
    kinds = kind if isinstance(kind, tuple) else (kind, kind)
    tx = ex.get('turn', 0) * 26
    shut = ex.get('blink', 0)
    kinds = tuple(lid_of(k, shut) for k in kinds)
    b = ex.get('blush', 0.55)
    if b:
        for sx in (-1, 1):
            c.fill(X.g(ell(94 * sx + tx * 0.8, 96, 32, 15).intersection(face)), BLUSH, b)
    draw_eye(c, X, -66 + tx, EYE_Y, -1, kinds[0], look, ex.get('sparkle', False))
    draw_eye(c, X, 66 + tx, EYE_Y, 1, kinds[1], look, ex.get('sparkle', False))
    if ex.get('lines'):
        for sx in (-1, 1):
            for k in range(3):
                x = 82 * sx + (k - 1) * 15 + tx * 0.8
                c.fill(X.g(line([(x + 5, 88), (x - 5, 104)], 3.4)), hexc('E26A63'))
    draw_mouth(c, X, ex.get('mouth', 'fang'), x=tx)
    if ex.get('sweat'):
        x, y = ex['sweat'] if isinstance(ex['sweat'], tuple) else (152, -6)
        d = poly([(x, y - 26, 1), (x + 12, y - 2), (x + 13, y + 8), (x, y + 16), (x - 13, y + 8), (x - 12, y - 2)])
        c.part(X.g(d), SWEAT, 3.6)
        c.fill(X.g(ell(x - 4, y + 4, 3.5, 5)), WHITE)
    if ex.get('tear'):
        for sx in (-1, 1):
            x = 66 * sx + tx + 30 * sx
            d = poly([(x, EYE_Y + 40, 1), (x + 9, EYE_Y + 60), (x, EYE_Y + 70, 1), (x - 9, EYE_Y + 60)])
            c.part(X.g(d), SWEAT, 3)


def _lock(c, X, g, fill, shade, zone_y=-74):
    edge = g.boundary.buffer(LT / 2).intersection(box(-400, zone_y, 400, 400))
    c.fill(X.g(edge), INK)
    c.fill(X.g(g), fill)
    sh = g.difference(affinity.translate(g, -11, -3)).intersection(box(-400, zone_y + 14, 400, 400))
    c.fill(X.g(sh.buffer(-1)), shade, 0.9)


def draw_clip(c, X, x=-150, y=-50, rot=0.0, sway=0.0):
    """His hair clip: a gold looped knot and a black ribbon with a gold bead."""
    T = X @ M.of(x, y, -20 + rot)
    rib = strand([(0, 6), (-4 + sway * 0.6, 50), (-2 + sway * 1.2, 92)], [12, 11, 9], cap=True)
    c.part(T.g(rib), RIBBON, LT)
    c.part(T.g(ell(-2 + sway * 1.2, 100, 6, 9)), GOLD, LT * 0.8)
    knot = U(ell(-14, -8, 13, 10, 25).difference(ell(-14, -8, 6, 4, 25)),
             ell(14, -8, 13, 10, -25).difference(ell(14, -8, 6, 4, -25)),
             ell(0, 4, 8, 8))
    c.part(T.g(knot), GOLD, LT)
    c.fill(T.g(ell(-16, -12, 4, 2.5, 25)), hexc('FFF2C8'))


def draw_front(c, X, ex):
    sway = ex.get('sway', 0.0)
    g = front_geom(sway=sway)
    c.ink(X.g(g), LW)
    for s, w in BEHIND:
        c.fill(X.g(hs(s, w)), HAIR)
    c.fill(X.g(poly(CAP)), HAIR)
    for s, w in locks(sway):
        _lock(c, X, hs(s, w), HAIR, HAIR_SH)
    a, b = snow(sway)
    _lock(c, X, b, SNOW, SNOW_SH, zone_y=-120)
    _lock(c, X, a, SNOW, SNOW_SH, zone_y=-200)
    hi = strand([(-124, -150), (-44, -186), (40, -186), (124, -150)], [6, 15, 15, 6]).intersection(g).difference(a)
    c.fill(X.g(hi), HAIR_HI, 0.9)
    draw_clip(c, X, sway=sway)
    cr = crown(ex.get('crown_rot', 0.0), ex.get('crown_s', 1.0))
    c.part(X.g(cr), HAIR, LW * 0.8)
    c.fill(X.g(cr.difference(affinity.translate(cr, -8, 4))), HAIR_SH, 0.7)


def draw_ears(c, X, ex):
    tr = ex.get('turn', 0)
    E = X @ M.of(4 * tr, 0)
    draw_ear(c, E, -1, ex.get('ear_l', 0.0), ex.get('fold_l', 0.0))
    draw_ear(c, E, 1, ex.get('ear_r', 0.0), ex.get('fold_r', 0.0))


def draw_head(c, X, ex=None, back=True):
    ex = ex or {}
    tx = ex.get('turn', 0)
    if back:
        draw_back(c, X @ M.of(-tx * 6, 0))
    draw_ears(c, X, ex)
    draw_face(c, X, ex)
    draw_front(c, X @ M.of(tx * 9, 0), ex)
