"""Gorou's body and clothes, in figure space.

Figure space is head space carried down: the chin is at y 150 and the
soles touch y 546 when he stands. Negative x is the left of the picture,
which is his right side: bare upper arm with a band, long black glove,
hair clip. Positive x is his left side: the teal long sleeve, the black
shoulder armor and the white pompom.
"""
import math
from shapely import affinity
from shapely.geometry import box
from vec import poly, strand, line, ell, U, M, hexc, INK, soften

SKIN = hexc('FFF0E4')
SKIN_SH = hexc('F5D2C0')
TEAL = hexc('2E8C96')
TEAL_LT = hexc('4DB3B5')
TEAL_DK = hexc('1D5E68')
NAVY = hexc('23303A')
BLACK = hexc('2C2729')
BLACK_HI = hexc('4A4246')
GLOVE = hexc('3E3640')
GOLD = hexc('E7C277')
GOLD_DK = hexc('A9803C')
RED = hexc('C23A35')
RED_DK = hexc('8E2724')
WHITE = hexc('FBF8F4')
WHITE_SH = hexc('DDD6CF')
PANTS = hexc('D6D6DA')
PANTS_LO = hexc('8B8C94')
CLOUD = hexc('302C30')
LEGGING = hexc('2A272B')
FUR = hexc('C99350')
FUR_SH = hexc('A06C34')
FUR_TIP = hexc('FFFBF5')
FUR_TIP_SH = hexc('E4D9CB')
GEO = hexc('F2B33D')

LW = 9
LT = 4.5
HAND = 1.15   # hands a little big: steadier and a bit more boyish


# ---------- hands and arms ----------

def hand(kind='rest', x=0, y=0, rot=0, s=1.0):
    """Small mitten hand. Returns geometry in place."""
    if kind == 'fist':
        g = ell(0, 0, 17, 15)
    elif kind == 'open':
        g = U(ell(0, 2, 17, 15), strand([(-4, -6), (-6, -24)], [11, 9], cap=True),
              strand([(6, -6), (8, -22)], [10, 8], cap=True), strand([(-14, 0), (-24, -10)], [9, 8], cap=True))
    elif kind == 'flat':
        g = U(ell(0, 0, 15, 17), strand([(0, -8), (0, -30)], [24, 20], cap=True))
    elif kind == 'point':
        g = U(ell(0, 2, 16, 14), strand([(2, -6), (4, -30)], [10, 8], cap=True))
    elif kind == 'paw':  # a loose curled hand, like a begging puppy
        g = U(ell(0, 0, 17, 14), strand([(-10, 8), (12, 10)], [12, 12], cap=True))
    else:
        g = U(ell(0, 0, 16, 15), strand([(8, 2), (16, 10)], [10, 8], cap=True))
    g = affinity.scale(g, s * HAND, s * HAND, origin=(0, 0))
    g = affinity.rotate(g, rot, origin=(0, 0))
    return affinity.translate(g, x, y)


def draw_hand(c, X, kind, x, y, rot=0, s=1.0):
    g = hand(kind, x, y, rot, s)
    c.part(X.g(g), GLOVE, LW * 0.8)
    c.fill(X.g(ell(x - 5, y - 6, 7, 5).intersection(g)), hexc('6A5F6C'), 0.9)


def bare_arm(c, X, S, E, W, hk='rest', hrot=0, hand_on=True):
    """His right arm: bare shoulder and upper arm, a black band with a teal
    stripe, then a long black glove from the elbow down."""
    up = strand([S, E], [25, 23], cap=True)
    c.part(X.g(up), SKIN, LW)
    dx, dy = E[0] - S[0], E[1] - S[1]
    L = math.hypot(dx, dy) + 1e-9
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    m = (S[0] + dx * 0.55, S[1] + dy * 0.55)
    band = strand([(m[0] - ux * 7, m[1] - uy * 7), (m[0] + ux * 7, m[1] + uy * 7)], [28, 28])
    c.part(X.g(band), BLACK, LT)
    c.fill(X.g(line([(m[0] - nx * 13, m[1] - ny * 13), (m[0] + nx * 13, m[1] + ny * 13)], 3.5, smooth=False)
               .intersection(band)), TEAL_LT)
    fa = strand([E, W], [24, 22], cap=True)
    c.part(X.g(fa), GLOVE, LW)
    c.fill(X.g(strand([E, (E[0] + (W[0] - E[0]) * 0.18, E[1] + (W[1] - E[1]) * 0.18)], [26, 25]).intersection(fa.buffer(2))), GOLD_DK)
    if hand_on:
        draw_hand(c, X, hk, W[0], W[1], hrot)


def sleeve_geom(S, E, W, width=40):
    return strand([S, E, W], [width, width * 1.06, width * 1.18], cap=True)


def teal_arm(c, X, S, E, W, hk='rest', hrot=0, hand_on=True, width=34):
    """His left arm: teal long sleeve with a cloud swirl, black and white cuff."""
    g = sleeve_geom(S, E, W, width)
    c.part(X.g(g), TEAL, LW)
    c.fill(X.g(g.difference(affinity.translate(g, -9, -4))), TEAL_DK, 0.45)
    c.fill(X.g(strand([S, E, W], [width * 0.3, width * 0.3, width * 0.3]).intersection(g.buffer(-4))), TEAL_LT, 0.5)
    mx, my = (S[0] + E[0]) / 2, (S[1] + E[1]) / 2
    sw = ell(mx + 4, my + 4, 10, 8).difference(ell(mx + 7, my + 2, 5, 4))
    c.fill(X.g(sw.intersection(g.buffer(-3))), GOLD_DK, 0.8)
    dx, dy = W[0] - E[0], W[1] - E[1]
    L = math.hypot(dx, dy) + 1e-9
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    for off, col, w in ((-12, NAVY, 6), (-5, WHITE, 5)):
        p = (W[0] + ux * off, W[1] + uy * off)
        c.fill(X.g(line([(p[0] - nx * 30, p[1] - ny * 30), (p[0] + nx * 30, p[1] + ny * 30)], w, smooth=False)
                   .intersection(g.buffer(-1.5))), col)
    if hand_on:
        draw_hand(c, X, hk, W[0] + ux * 10, W[1] + uy * 10, hrot)
    return g


def pauldron(c, X, x=70, y=200, rot=0):
    """Black lacquer armor over his left shoulder, gold rims."""
    T = X @ M.of(x, y, rot)
    g = poly([(-30, -10, 1), (6, -26, 1), (36, -14, 1), (42, 14, 1), (30, 34, 1), (-22, 26, 1)])
    c.part(T.g(g), hexc('35303A'), LW)
    for yy in (2, 18):
        c.fill(T.g(line([(-24, yy + 2), (6, yy - 6), (38, yy + 4)], 5).intersection(g.buffer(-2))), GOLD)
    c.fill(T.g(ell(-4, -12, 14, 6, -15).intersection(g)), hexc('5E5560'))


def pompom(c, X, x=46, y=222, s=0.9):
    T = X @ M.of(x, y, 0, s)
    c.part(T.g(strand([(-4, 8), (-10, 34), (-6, 54)], [7, 7, 0])), RED, LT)
    knot = U(ell(-12, 0, 9, 6, -25), ell(6, 0, 9, 6, 25))
    c.part(T.g(knot), RED, LT)
    puff = U(*[ell(math.cos(a) * 9 + 4, math.sin(a) * 9 - 18, 9, 9) for a in [i * math.pi / 3 for i in range(6)]],
             ell(4, -18, 12, 12))
    c.part(T.g(puff), WHITE, LT)
    c.fill(T.g(ell(0, -24, 5, 4)), hexc('FFFFFF'))
    c.fill(T.g(puff.difference(affinity.translate(puff, -5, -5))), WHITE_SH, 0.8)


# ---------- torso ----------

def torso_geom():
    """Soft pear: sloped shoulders, no waist, the weight sits low."""
    return poly([(-58, 192), (-34, 180), (34, 180), (58, 192), (64, 236), (64, 276), (66, 314, 1), (-66, 314, 1),
                 (-64, 276), (-64, 236)])


def draw_collar(c, X):
    """High black collar with the gold paw medallion and a gold rope bow."""
    col = poly([(-32, 166, 1), (32, 166, 1), (36, 194, 1), (-36, 194, 1)])
    c.part(X.g(col), BLACK, LT)
    c.fill(X.g(line([(-36, 190), (36, 190)], 3.5, smooth=False).intersection(col)), GOLD_DK)
    med = ell(0, 186, 15, 14)
    c.part(X.g(med), GOLD, LT)
    paw = U(ell(0, 190, 6, 5), ell(-6, 181, 2.6, 3), ell(-2, 178, 2.6, 3), ell(3, 178, 2.6, 3), ell(7, 181, 2.6, 3))
    c.fill(X.g(paw), GOLD_DK)
    bow = U(ell(-12, 206, 10, 6, -20).difference(ell(-12, 206, 4, 2, -20)),
            ell(12, 206, 10, 6, 20).difference(ell(12, 206, 4, 2, 20)))
    c.part(X.g(bow), GOLD, LT * 0.8)
    tas = poly([(-6, 208, 1), (6, 208, 1), (9, 238, 1), (-9, 238, 1)])
    c.part(X.g(tas), GOLD, LT * 0.8)
    c.fill(X.g(line([(-8, 230), (8, 230)], 3, smooth=False).intersection(tas)), GOLD_DK)


def draw_torso(c, X, pom=True, braid=True):
    neck = strand([(0, 132), (0, 182)], [44, 48])
    c.part(X.g(neck), SKIN, LW)
    body = torso_geom()
    c.part(X.g(body), SKIN, LW)
    jacket = poly([(-58, 192), (-34, 180), (34, 180), (58, 192), (66, 236), (64, 254, 1), (-64, 254, 1), (-66, 236)])
    jk = jacket.intersection(body)
    c.fill(X.g(jk), TEAL)
    c.fill(X.g(jk.difference(affinity.translate(jk, -10, 0))), TEAL_DK, 0.6)
    trim = jk.intersection(box(-200, 244, 200, 260))
    c.fill(X.g(trim), NAVY)
    c.fill(X.g(line([(-70, 244), (70, 244)], 2.6, smooth=False).intersection(jk)), GOLD)
    c.fill(X.g(line([(-70, 254), (70, 254)], LT, smooth=False).intersection(body.buffer(1))), INK)
    # the black chest plate under the collar
    # the open front of the jacket, a lighter teal lapel on each side
    for sx in (-1, 1):
        lap = poly([(sx * 8, 186), (sx * 34, 184), (sx * 44, 244), (sx * 20, 244)])
        c.fill(X.g(lap.intersection(jk)), TEAL_LT, 0.9)
    c.fill(X.g(poly([(-8, 186), (8, 186), (10, 244), (-10, 244)]).intersection(jk)), hexc('35303A'))
    # tummy shade under the crop, soft and small
    c.fill(X.g(body.intersection(box(-200, 256, 200, 270))), SKIN_SH, 0.8)
    if braid:
        br = strand([(56, 240), (16, 270), (-26, 294), (-56, 304)], [7, 7, 7, 7])
        c.part(X.g(br.intersection(body.buffer(2))), TEAL_LT, 2.6)
        for k in range(7):
            u = 0.08 + k * 0.13
            px, py = 56 - 112 * u, 240 + 64 * u
            c.fill(X.g(line([(px - 3, py - 4), (px + 3, py + 4)], 1.8, smooth=False).intersection(br)), TEAL_DK)
    draw_collar(c, X)
    if pom:
        pompom(c, X)
    draw_belt(c, X)


def draw_belt(c, X):
    sash = poly([(-68, 298, 1), (68, 298, 1), (68, 318, 1), (-68, 318, 1)])
    c.part(X.g(sash), WHITE, LT)
    rope = strand([(-70, 318), (0, 322), (70, 318)], [13, 13, 13])
    c.part(X.g(rope), RED, LT)
    for k in range(9):
        x = -64 + k * 16
        c.fill(X.g(line([(x - 5, 312), (x + 5, 326)], 4.2, smooth=False).intersection(rope)), WHITE)
    buckle = poly([(-14, 304, 1), (14, 304, 1), (14, 330, 1), (-14, 330, 1)])
    c.part(X.g(buckle), GOLD, LT)
    c.fill(X.g(poly([(-7, 310), (7, 310), (7, 324), (-7, 324)])), BLACK)
    # red beads on his left hip, white spacers
    for k in range(6):
        u = k / 5
        x, y = 22 + 48 * u, 330 + 20 * math.sin(math.pi * u)
        c.part(X.g(ell(x, y, 7.5 if k % 3 else 5.5, 7.5 if k % 3 else 5.5)), RED if k % 3 else WHITE, LT * 0.7)


def draw_sash_tails(c, X, sway=0.0):
    """Teal sash ends hanging at his left hip."""
    for x0, ln, w in ((36, 86, 15), (52, 70, 12)):
        g = strand([(x0, 320), (x0 + 4 + sway * 0.4, 320 + ln * 0.5), (x0 + 8 + sway, 320 + ln)], [w, w, w * 0.9], cap=True)
        c.part(X.g(g), TEAL, LT)
        c.fill(X.g(line([(x0 + 8 + sway - w / 2, 320 + ln - 8), (x0 + 8 + sway + w / 2, 320 + ln - 8)], 2.6, smooth=False).intersection(g)), GOLD_DK)


# ---------- pants and legs ----------

def pants_geom(flare=1.0):
    return poly([(-66, 316, 1), (66, 316, 1), (84 + 10 * flare, 366, 1), (80 + 6 * flare, 418, 1), (64, 444, 1),
                 (40, 446, 1), (10, 430, 1), (-10, 430, 1), (-40, 446, 1), (-64, 444, 1), (-80 - 6 * flare, 418, 1),
                 (-84 - 10 * flare, 366, 1)])


def draw_pants(c, X, flare=1.0):
    """Baggy grey trousers, pale at the hip and darker at the knee, with the
    black and gold cloud band at the hem."""
    g = pants_geom(flare)
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, PANTS), (0.55, hexc('B9BAC0')), (1, PANTS_LO)], X.p(0, 318), X.p(0, 446))
    band = g.intersection(box(-300, 410, 300, 460))
    c.fill(X.g(band), CLOUD)
    c.fill(X.g(cloud_line(-90, 90, 428).intersection(band.buffer(-2))), GOLD)
    c.fill(X.g(line([(-120, 410), (120, 410)], 3, smooth=False).intersection(g)), GOLD)
    for x0, x1 in ((0, 0), (-40, -54), (40, 54)):
        c.fill(X.g(line([(x0, 330), (x1, 400)], 3.2, smooth=False).intersection(g.buffer(-3))), hexc('9A9BA2'))
    return g


def cloud_line(x0, x1, y, r=7):
    """A row of little cloud curls, the motif on his hems."""
    pts = []
    n = int((x1 - x0) / (2.2 * r))
    for k in range(n):
        cx = x0 + (k + 0.5) * (x1 - x0) / n
        for j in range(9):
            a = math.pi * (1 + j / 8)
            pts.append((cx + r * math.cos(a), y + r * 0.8 * math.sin(a)))
    return line(pts, 2.6)


def draw_leg(c, X, hip, foot, flip=1, lift=0, rot=0, knee=0):
    """Chibi leg from the hem down: black legging, a teal band, white
    wrapping at the ankle, a black sandal. flip points the toe, rot tips the
    foot, knee bows the shin sideways."""
    hx, hy = hip
    fx, fy = foot
    a = math.radians(rot)
    ax, ay = fx + 36 * math.sin(a), fy - 36 * math.cos(a)
    mid = ((hx + ax) / 2 + knee, (hy + ay) / 2)
    leg = strand([(hx, hy), mid, (ax, ay)], [27, 25, 23], cap=True)
    c.part(X.g(leg), LEGGING, LW)
    c.fill(X.g(leg.difference(affinity.translate(leg, -7 * flip, 0))), BLACK_HI, 0.5)
    T = X @ M.of(fx, fy, rot, 1.04)
    g = poly([(-14, -40), (14, -40), (15, -4), (6 + 18 * flip, 1), (8 + 18 * flip, 12, 1), (-14 + 4 * flip, 12, 1),
              (-15, 0)])
    c.part(T.g(g), LEGGING, LW)
    wrap = g.intersection(box(-40, -26, 40, -6))
    c.fill(T.g(wrap), WHITE)
    for yy in (-20, -12):
        c.fill(T.g(line([(-15, yy - 3), (15, yy + 3)], 2.2, smooth=False).intersection(wrap)), WHITE_SH)
    c.fill(T.g(box(-30, 4, 40, 14).intersection(g)).buffer(0), hexc('5A4A40'))
    c.fill(T.g(line([(-15, -44), (15, -44)], 6, smooth=False)), TEAL)


# ---------- tail ----------
# The tail grows from the small of his back and sweeps out to the right of
# the picture and up. wag turns it around the root, lag bends the tip behind
# (the follow through), fluff puffs it up.

TAIL = [(0, 0), (56, -6), (104, -40), (132, -96), (138, -158), (124, -204)]
TAIL_W = [22, 54, 74, 76, 62, 0]


def tail_geom(root=(30, 318), wag=0.0, lag=0.0, s=1.0, flip=1):
    sp = []
    n = len(TAIL) - 1
    for i, (x, y) in enumerate(TAIL):
        u = i / n
        a = math.radians(wag * (0.5 + 0.5 * u) + lag * u * u)
        X0, Y0 = x * s * flip, y * s
        sp.append((root[0] + X0 * math.cos(a) - Y0 * math.sin(a), root[1] + X0 * math.sin(a) + Y0 * math.cos(a)))
    w = [v * s for v in TAIL_W]
    w[-1] = 5 * s
    core = strand(sp, w, tip=True)
    # fluffy scallops along the outline
    puffs = []
    ring = core.exterior
    L = ring.length
    # a few soft tufts on the outer curve only, like brushed fur
    for u, rr in ((0.30, 13), (0.42, 15), (0.54, 15), (0.66, 13), (0.77, 10)):
        p = ring.interpolate(L * u)
        puffs.append(ell(p.x, p.y, rr * s, rr * s))
    g = soften(U(core, *puffs), 7 * s)
    tipzone = strand(sp[4:], [w[4] * 1.8, 70 * s], cap=True)
    return g, g.intersection(tipzone), sp


def draw_tail(c, X, root=(30, 318), wag=0.0, lag=0.0, s=1.0, flip=1):
    g, tip, sp = tail_geom(root, wag, lag, s, flip)
    c.part(X.g(g), FUR, LW)
    c.fill(X.g(g.difference(affinity.translate(g, -12 * flip, 4))), FUR_SH, 0.8)
    c.fill(X.g(tip), FUR_TIP)
    c.fill(X.g(tip.difference(affinity.translate(tip, -8 * flip, 4))), FUR_TIP_SH, 0.8)
    for a, b in ((1, 2), (2, 3)):
        p, q = sp[a], sp[b]
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        c.fill(X.g(line([p, m, q], 3).intersection(g.buffer(-10))), FUR_SH, 0.7)
    return g


# ---------- poses of the legs ----------

def kneel(c, X):
    """Kneeling on both knees, trousers puffed around them."""
    g = poly([(-80, 316, 1), (80, 316, 1), (112, 372), (122, 410, 1), (40, 420), (0, 414), (-40, 420),
              (-122, 410, 1), (-112, 372)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, PANTS), (0.6, hexc('B9BAC0')), (1, PANTS_LO)], X.p(0, 318), X.p(0, 420))
    band = g.intersection(box(-300, 392, 300, 430))
    c.fill(X.g(band), CLOUD)
    for cx in (-80, 80):
        c.fill(X.g(ell(cx, 404, 12, 7).difference(ell(cx + 4, 402, 7, 4)).intersection(band)), GOLD)
    return g


def sit_floor(c, X, boots=True):
    """Sitting on the floor with the legs folded to the side, puppy style."""
    g = poly([(-80, 316, 1), (80, 316, 1), (124, 360), (150, 400, 1), (120, 424), (40, 420), (-60, 420),
              (-126, 416, 1), (-122, 368)])
    c.ink(X.g(g), LW)
    c.grad(X.g(g), [(0, PANTS), (0.6, hexc('B9BAC0')), (1, PANTS_LO)], X.p(0, 318), X.p(0, 424))
    band = g.intersection(box(-300, 398, 300, 440))
    c.fill(X.g(band), CLOUD)
    for cx in (-90, 0, 90):
        c.fill(X.g(ell(cx, 410, 12, 7).difference(ell(cx + 4, 408, 7, 4)).intersection(band)), GOLD)
    if boots:
        for sx, rot in ((1, -84), (-1, 84)):
            T = X @ M.of(sx * 118, 418, rot)
            b = poly([(-15, -32), (15, -32), (16, -2), (22, 2), (24, 12, 1), (-14, 12, 1), (-15, 0)])
            c.part(T.g(b), WHITE, LW)
            c.fill(T.g(b.intersection(box(-30, 3, 40, 14))), BLACK)
    return g


def hug_knees(c, X):
    """Knees pulled up to the chest, for floating and napping."""
    for sx in (-1, 1):
        T = X @ M.of(sx * 40, 470, 0)
        b = poly([(-17, -40), (17, -40), (18, -4), (6 + 20 * sx, 1), (8 + 20 * sx, 12, 1), (-16 + 4 * sx, 12, 1), (-18, 0)])
        shin = strand([(sx * 44, 300), (sx * 40, 440)], [40, 32], cap=True)
        c.part(X.g(shin), LEGGING, LW)
        c.part(T.g(b), WHITE, LW)
        c.fill(T.g(b.intersection(box(-30, 3, 40, 14))), BLACK)
        c.fill(T.g(line([(-18, -44), (18, -44)], 7, smooth=False)), TEAL)
        knee = poly([(sx * 6, 286), (sx * 40, 262), (sx * 84, 280), (sx * 92, 340), (sx * 72, 380, 1), (sx * 10, 380, 1)])
        c.part(X.g(knee), PANTS, LW)
        c.fill(X.g(knee.intersection(box(-200, 352, 200, 390))), CLOUD)


def draw_vision(c, X, x=0, y=318):
    """Geo Vision: an amber diamond in a gold frame."""
    T = X @ M.of(x, y)
    fr = poly([(0, -20), (16, 0), (0, 20), (-16, 0)])
    c.part(T.g(fr), GOLD, LT)
    c.fill(T.g(poly([(0, -12), (9, 0), (0, 12), (-9, 0)])), GEO)
    c.fill(T.g(poly([(0, -10), (4, -2), (0, 2), (-4, -2)])), hexc('FFF2C8'))
