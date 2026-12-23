"""The sixteen poses, drawn fresh for every frame.

Each pose has an act and a draw. The act says what the body does at time t
(0 to 1 around the loop). The draw paints it into three layers (back, figure,
top) through V, which maps cell pixels to output pixels.

A Rig turns the act into transforms for the pelvis, the chest and the head,
so a standing pose can take contrapposto. The tail, the ears, the side locks
and the sash trail behind on damped springs. The springs are solved over the
whole loop at once, so the last frame flows into the first.

Gorou cannot hide what he feels: his tail wags whenever he is happy, even
when he is pretending to be cross. Every pose leans on that.
"""
import math
import numpy as np
from vec import Canvas, M, ell, line, strand, poly, U, hexc, curve
import head as H
import body as B
import props as P

TAU = 2 * math.pi
S = 0.31          # figure units to cell pixels
SOLE = 524        # figure y of the soles when standing
FOOT = 512        # figure y of the foot origin when standing
GROUND = 292      # cell y of the floor
SH_R = (-54, 202)  # his right shoulder: bare, a black band, the long glove
SH_L = (56, 202)   # his left shoulder: teal sleeve under the black armor
ROOT = (24, 332)   # where the tail leaves his back, pelvis space
REST_R = ((-80, 252), (-78, 296))
REST_L = ((82, 254), (80, 296))

# frames in one loop, 50 ms each
FRAMES = dict(normal=72, help=64, working=80, busy=80, precision=72, text=64, handwriting=80,
              unavailable=72, vertical=48, horizontal=56, diagonal1=72, diagonal2=60, move=60,
              alternate=68, link=72, extra=80)
# the moment of each loop that the still sheet shows
KEY = dict(normal=0.50, help=0.62, working=0.24, busy=0.30, precision=0.45, text=0.06, handwriting=0.30,
           unavailable=0.36, vertical=0.25, horizontal=0.25, diagonal1=0.82, diagonal2=0.40, move=0.40,
           alternate=0.62, link=0.40, extra=0.30)


# ---------------------------------------------------------------- timing

def sm(x, a=0.0, b=1.0):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def back(x, s=1.7):
    x = x - 1
    return 1 + (s + 1) * x ** 3 + s * x * x


def wrap(d):
    return (d + 0.5) % 1 - 0.5


def bump(t, c, w):
    d = abs(wrap(t - c)) / w
    return 0.0 if d >= 1 else (math.cos(math.pi * d) + 1) / 2


def hold(t, a, b, c, d):
    """Rises from a to b, stays, falls from c to d."""
    return sm(t, a, b) * (1 - sm(t, c, d))


def wave(t, k=1, o=0.0):
    return math.sin(TAU * (k * t + o))


def lilt(t, k=1, o=0.0):
    """A sway that lingers at both ends, the way a person sways."""
    x = TAU * (k * t + o)
    return math.sin(x + 0.32 * math.sin(2 * x))


def breath(t, k=1):
    """Slow in, quicker out: inhale takes 56 percent of the cycle."""
    t = (t * k) % 1
    if t < 0.56:
        return math.sin(math.pi * (t / 0.56 - 0.5))
    return math.sin(math.pi * (0.5 - (t - 0.56) / 0.44))


def blink(t, *cs, w=0.035):
    """Lid closes fast, rests a moment, opens a little slower."""
    v = 0.0
    for c in cs:
        d = wrap(t - c)
        if d < 0:
            v = max(v, 1 - sm(-d, w * 0.25, w * 0.8))
        else:
            v = max(v, 1 - sm(d, w * 0.5, w * 1.6))
    return v


def kick(t, t0, amp, T, hz=2.4, zeta=0.22):
    """A ring that dies away: a tap on a spring at t0."""
    dt = ((t - t0) % 1) * T
    w = TAU * hz
    return amp * math.exp(-zeta * w * dt) * math.sin(w * dt)


def lerp(a, b, u):
    return a + (b - a) * u


def mix(p, q, u):
    return tuple(a + (b - a) * u for a, b in zip(p, q))


def wagging(t, k, amp, o=0.0):
    """A tail wag: the root swings and the tip follows a beat later, further."""
    x = TAU * (k * t + o)
    w = amp * math.sin(x)
    tip = 1.35 * amp * math.sin(x - 1.0)
    return dict(wag=w, lag=tip - w)


# ---------------------------------------------------------------- rig

class Rig:
    """Pelvis, chest and head transforms for one frame, in figure space.

    hip tips the pelvis around the hip joint line, chest bends the torso at the
    belt, head tilts around the chin. br is the breath, -1 to 1.
    """

    def __init__(self, X, hip=0.0, px=0.0, py=0.0, chest=0.0, head=0.0, hdx=0.0, hdy=0.0, br=0.0):
        self.X = X
        self.P = M.of(px, py) @ M.about(0, 330, hip)
        self.C = self.P @ M.about(0, 322, chest) @ M.about(0, 322, 0, 1 + 0.006 * br, 1 + 0.014 * br)
        self.H = self.C @ M.of(hdx, 150 + hdy) @ M.of(0, 0, head) @ M.of(0, -150)
        self.XP = X @ self.P
        self.XC = X @ self.C
        self.HX = X @ self.H

    def hip(self, x, y=412):
        return self.P.p(x, y)

    def chest_from_head(self, x, y):
        """A head space point, given in chest space: for hands on the face."""
        return (self.C.inv() @ self.H).p(x, y)

    def chest_from_pelvis(self, x, y):
        return (self.C.inv() @ self.P).p(x, y)


def merge(ex, ph):
    ex = dict(ex)
    for key in ('lag', 'sway'):
        ex[key] = ex.get(key, 0.0) + ph.get(key, 0.0)
    for key in ('ear_l', 'ear_r'):
        ex[key] = ex.get(key, 0.0) + ph.get('ear', 0.0)
    return ex


def faded(c, alpha, fn, *a, **k):
    if alpha <= 0.01:
        return
    if alpha < 0.99:
        with c.fade(alpha):
            fn(c, *a, **k)
    else:
        fn(c, *a, **k)


def tail(c, R, ex, root=ROOT, s=1.0, flip=1, rot=0.0):
    B.draw_tail(c, R.XP, root, wag=ex.get('wag', 0.0) + rot, lag=ex.get('lag', 0.0), s=s * ex.get('puff', 1.0),
                flip=flip)


def head_back(c, R, ex):
    H.draw_back(c, R.HX @ M.of(-6 * ex.get('turn', 0), 0))


def head_front(c, R, ex):
    H.draw_ears(c, R.HX, ex)
    H.draw_face(c, R.HX, ex)
    H.draw_front(c, R.HX @ M.of(9 * ex.get('turn', 0), 0), ex)


def legs(c, R, left=None, right=None):
    """left and right are dicts: at (foot, figure space), flip, rot, knee."""
    left = left or dict(at=(-28, FOOT))
    right = right or dict(at=(28, FOOT))
    for x, d in ((-26, left), (26, right)):
        B.draw_leg(c, R.X, R.hip(x), d['at'], d.get('flip', 1 if x > 0 else -1), rot=d.get('rot', 0),
                   knee=d.get('knee', 0))


def arm_r(c, R, E, W, hk='rest', hrot=20, **k):
    B.bare_arm(c, R.XC, SH_R, E, W, hk=hk, hrot=hrot, **k)


def arm_l(c, R, E, W, hk='rest', hrot=-20, armor=True, **k):
    B.teal_arm(c, R.XC, SH_L, E, W, hk=hk, hrot=hrot, **k)
    if armor:
        B.pauldron(c, R.XC)


def body(c, R, ex, ph, lower='stand', feet=(None, None), tail_on=True, pom=True, under=None, trot=0.0):
    """Everything from the tail to the belt, back to front."""
    if tail_on:
        tail(c, R, ex, rot=trot)
    if under:
        under(c)
    head_back(c, R, ex)
    if lower == 'stand':
        legs(c, R, *feet)
        B.draw_pants(c, R.XP)
    elif lower == 'kneel':
        B.kneel(c, R.XP)
    elif lower == 'sit':
        B.sit_floor(c, R.XP)
    B.draw_sash_tails(c, R.XP, sway=40 * ph.get('swing', 0.0))
    B.draw_torso(c, R.XC, pom=pom)


def cell(R, V, frame, x, y):
    """A point in one of the rig frames, in cell pixels."""
    return (V.inv() @ frame).p(x, y)


def sniff(c, X, x, y, k, side=-1):
    """Three tiny puffs by his nose, in head space."""
    for i in range(3):
        u = (k + i / 3) % 1
        a = math.sin(math.pi * u)
        if a < 0.1:
            continue
        px = x + side * (10 + 26 * u)
        py = y - 6 + (i - 1) * 12
        c.fill(X.g(line([(px, py - 5), (px + side * 6, py), (px, py + 5)], 3.2)), hexc('9FB8C2'), a * 0.9)


# ---------------------------------------------------------------- 1 normal
# General Gorou reporting! He snaps a salute with a big fanged grin, chest
# out, and his tail picks up speed the prouder he gets. One ear flicks.

def act_normal(t):
    T = FRAMES['normal'] * 0.05
    up = hold(t, 0.22, 0.31, 0.72, 0.82)
    snap = kick(t, 0.30, 1.0, T, hz=2.6, zeta=0.3) * (t > 0.26)
    ex = dict(eyes='wide' if up > 0.5 else 'soft', sparkle=up > 0.6, mouth='grin' if up > 0.5 else 'fang',
              blush=0.5 + 0.3 * up, blink=blink(t, 0.08, 0.92, w=0.03), look=(0, -3 * up))
    ex.update(wagging(t, 6, 9 + 13 * up))
    flick = kick(t, 0.56, 26, T, hz=3.2, zeta=0.24)
    ex['ear_l'] = -8 * up + flick
    ex['ear_r'] = -8 * up
    rig = dict(hip=-2.5 + 0.6 * lilt(t, 1), px=4 + 1.4 * lilt(t, 1, 0.1), chest=3.0 - 2.4 * up + 1.0 * lilt(t, 1),
               head=-2.5 + 3.5 * up + 1.4 * lilt(t, 1, -0.08) + 2 * snap, hdy=-5 * up, br=breath(t))
    return dict(rig=rig, ex=ex, up=up)


def draw_normal(L, V, t, a, ph):
    X = V @ M.of(262, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    up = a['up']
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT), rot=-4), dict(at=(28, FOOT - 2), rot=6)))
    # left hand to the hip when he stands proud
    k = ease(up)
    arm_l(f, R, mix(REST_L[0], (110, 250), k), mix(REST_L[1], (72, 302), k), hk='fist' if k > 0.5 else 'rest')
    sal = R.chest_from_head(-150, 92)
    E = mix(REST_R[0], (-128, 182), k)
    W = mix(REST_R[1], sal, k)
    if k < 0.5:
        arm_r(f, R, E, W)
    head_front(f, R, ex)
    if k >= 0.5:
        arm_r(f, R, E, W, hk='flat', hrot=lerp(60, -16, k))
    s = bump(t, 0.33, 0.06)
    if s > 0:
        x, y = cell(R, V, R.XC, *sal)
        P.draw_sparkle(L.t, V, x - 12, y - 18, 7 * s)
        P.draw_sparkle(L.t, V, x - 20, y - 2, 4 * s)


# ---------------------------------------------------------------- 2 help
# A puppy head tilt. One ear perks, the other flops, a finger at his lip.
# Every time the question mark bounces he tilts the other way.

def act_help(t):
    T = FRAMES['help'] * 0.05
    k1 = back(seg(t, 0.40, 0.48), 2.2)
    k2 = back(seg(t, 0.90, 0.98), 2.2)
    tilt = -1 + 2 * k1 - 2 * k2
    ex = dict(eyes='wide', look=(8 * tilt, -2), blush=0.6, mouth='o' if abs(tilt) < 0.8 else 'w',
              blink=blink(t, 0.22, 0.70, w=0.03))
    ex.update(wagging(t, 3, 7))
    ex['ear_l'] = 14 + 20 * tilt
    ex['ear_r'] = 14 - 20 * tilt
    ex['fold_l'] = 0.5 * max(0, tilt)
    ex['fold_r'] = 0.5 * max(0, -tilt)
    rig = dict(hip=1.6 * tilt, px=-2 * tilt, chest=-1.5 * tilt + 0.6 * lilt(t, 2), head=15 * tilt,
               hdx=8 * tilt, br=breath(t, 2))
    return dict(rig=rig, ex=ex)


def draw_help(L, V, t, a, ph):
    X = V @ M.of(266, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT)), dict(at=(30, FOOT), rot=4)))
    arm_l(f, R, (90, 250), (52, 264), hk='paw', hrot=-30)
    head_front(f, R, ex)
    lip = R.chest_from_head(-28, 136)
    arm_r(f, R, (-96, 236), lip, hk='point', hrot=12)


# ---------------------------------------------------------------- 3 working
# Sweets! He rarely gets them. Three bites of dango, chewed with his eyes
# shut in bliss, and the tail goes faster with every bite.

BITES = (0.16, 0.40, 0.64)


def act_working(t):
    T = FRAMES['working'] * 0.05
    near = max(hold(t, c - 0.08, c - 0.02, c + 0.01, c + 0.06) for c in BITES)
    chew = max(hold(t, c + 0.01, c + 0.03, c + 0.15, c + 0.19) for c in BITES)
    bites = sum(1 for c in BITES if t > c)
    done = hold(t, 0.72, 0.76, 0.90, 0.95)
    ex = dict(eyes='happy' if chew > 0.5 or done > 0.5 else ('open' if near > 0.3 else 'soft'),
              mouth='open' if near > 0.6 else ('w' if chew > 0.5 and wave(t, 10) > 0 else 'smile'),
              blush=0.6 + 0.4 * max(chew, done), lines=chew > 0.5 or done > 0.5, look=(-10 * near, 4 * near),
              blink=blink(t, 0.08, w=0.03))
    joy = max(chew, done)
    ex.update(wagging(t, 8, 8 + 10 * joy + 2 * bites))
    ex['ear_l'] = 10 + 22 * joy + kick(t, 0.17, 10, T) + kick(t, 0.41, 10, T) + kick(t, 0.65, 10, T)
    ex['ear_r'] = 10 + 22 * joy
    ex['fold_l'] = ex['fold_r'] = 0.5 * joy
    wig = done * wave(t, 6)
    rig = dict(hip=0.8 * wave(t, 1), chest=-2 * near + 3 * wig + 1.2 * chew * wave(t, 10),
               head=-6 * near + 4 * wig + 2 * chew * wave(t, 5), hdy=3 * near, br=breath(t, 2))
    return dict(rig=rig, ex=ex, near=near, bites=bites, done=done, chew=chew)


def draw_working(L, V, t, a, ph):
    X = V @ M.of(266, GROUND - 430 * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, lower='sit')
    arm_l(f, R, (88, 262), (58, 330), hk='paw', hrot=-10)
    head_front(f, R, ex)
    bites, near = a['bites'], a['near']
    k = min(bites, 2)
    r, rot = 1.9, 34
    th = math.radians(rot)
    ly = (-44 + 26 * k) * r
    mouth = R.chest_from_head(6, 112)
    at_mouth = (mouth[0] + ly * math.sin(th), mouth[1] - ly * math.cos(th))
    rest = (-70, 270)
    W = mix(rest, at_mouth, ease(near))
    lift = a['done']
    W = (W[0] - 10 * lift, W[1] - 14 * lift)
    arm_r(f, R, (-104, 256), (W[0] - 8, W[1] + 10), hk='fist', hrot=40)
    P.draw_dango(f, R.XC, W[0], W[1], r, rot - 30 * lift + 8 * lift * wave(t, 6), bites=bites if t < 0.97 else 0)
    j = max(a['chew'], lift)
    if j > 0.05:
        for i, (dx, dy, s0) in enumerate(((-150, -40, 9), (150, -10, 7), (130, -150, 6))):
            u = (t * 3 + i / 3) % 1
            x, y = cell(R, V, R.HX, dx, dy - 40 * u)
            P.draw_sparkle(L.t, V, x, y, s0 * j * math.sin(math.pi * u), rot=90 * u)
    if lift > 0.3:
        x, y = cell(R, V, R.HX, 150, -120)
        u = seg(t, 0.74, 0.92)
        P.draw_heart(L.t, V, x + 6 * wave(t, 2), y - 24 * u, 9 * lift, 10, alpha=1 - sm(u, 0.7, 1))
    s = bump(t, 0.0, 0.04)
    if s > 0:
        x, y = cell(R, V, R.XC, W[0], W[1] - 40)
        P.draw_sparkle(L.t, V, x, y, 8 * s)


# ---------------------------------------------------------------- 4 busy
# Too warm in the sun. He hugs his own tail like a pillow and dozes off,
# jerks awake ("I'm on guard!"), and drifts off again.

def act_busy(t):
    T = FRAMES['busy'] * 0.05
    if t < 0.47:
        d = 0.3 + 0.7 * sm(t, 0.0, 0.46)
    elif t < 0.62:
        d = 1 - back(seg(t, 0.47, 0.53), 1.4)
        d = max(d, -0.25)
    else:
        d = 0.3 * sm(t, 0.62, 1.0)
    awake = hold(t, 0.48, 0.50, 0.58, 0.63)
    ex = dict(eyes='sleepy' if awake > 0.5 else 'sleep', mouth='o' if awake > 0.5 else 'w',
              blush=0.7, look=(6, 0))
    ex.update(wagging(t, 2, 3 + 3 * awake))
    tw = kick(t, 0.82, 18, T, hz=3.4, zeta=0.25)
    ex['ear_l'] = 34 * (1 - awake) - 14 * awake
    ex['ear_r'] = 34 * (1 - awake) - 14 * awake + tw
    ex['fold_l'] = ex['fold_r'] = 0.7 * (1 - awake)
    b = breath(t, 2)
    rig = dict(chest=-2 - 2 * d, head=-6 - 12 * d, hdx=-6 * d, hdy=8 * d, br=1.6 * b)
    return dict(rig=rig, ex=ex, awake=awake, d=d)


def draw_busy(L, V, t, a, ph):
    X = V @ M.of(262, GROUND - 430 * S - 12, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, lower='sit', tail_on=False)
    arm_r(f, R, (-84, 262), (-44, 306), hk='paw', hrot=30)
    B.draw_tail(f, R.XP, (70, 384), wag=8 + ex['wag'] * 0.5, lag=ex['lag'] * 0.5, s=1.15, flip=-1)
    arm_l(f, R, (90, 264), (24, 290), hk='paw', hrot=-50)
    head_front(f, R, ex)
    if a['awake'] < 0.5:
        for i in range(3):
            u = (t * 2 + i / 3) % 1
            x, y = cell(R, V, R.HX, 150 + 40 * u, -120 - 90 * u)
            P.draw_z(L.t, V, x + 5 * math.sin(TAU * u), y, 5 + 4 * u, alpha=math.sin(math.pi * u))
    else:
        x, y = cell(R, V, R.HX, 160, -170)
        P.draw_bang(L.t, V, x, y, 0.32 * a['awake'])


# ---------------------------------------------------------------- 5 precision
# Bow up, ears forward, one eye shut. He draws, holds his breath, looses,
# and the arrow lands right in the crosshair. Then the tail goes wild.

AIM = (138.4, 57.9)


def act_precision(t):
    T = FRAMES['precision'] * 0.05
    pull = ease(seg(t, 0.12, 0.40)) * (1 - sm(t, 0.48, 0.50))
    focus = hold(t, 0.10, 0.20, 0.48, 0.54)
    win = hold(t, 0.55, 0.60, 0.84, 0.92)
    ex = dict(eyes=('sharp', 'squeeze') if focus > 0.5 else ('happy' if win > 0.5 else 'soft'),
              mouth='tiny' if focus > 0.5 else ('grin' if win > 0.5 else 'fang'), turn=-0.45 * (1 - win * 0.6),
              look=(-14, -6) if focus > 0.5 else (-6, 0), blush=0.5 + 0.4 * win,
              blink=blink(t, 0.04, w=0.03))
    ex.update(wagging(t, 9, 4 + 18 * win))
    ex['ear_l'] = -16 * focus + kick(t, 0.49, 14, T)
    ex['ear_r'] = -16 * focus + kick(t, 0.49, 14, T)
    tremble = 0.6 * wave(t, 18) * hold(t, 0.38, 0.40, 0.46, 0.48)
    hop = math.sin(math.pi * seg(t, 0.56, 0.66))
    rig = dict(hip=-2, px=-4, py=-5 * hop, chest=-3 + 2 * focus + tremble, head=-4 - 3 * focus + 6 * win * wave(t, 3),
               br=breath(t) * (1 - focus))
    return dict(rig=rig, ex=ex, pull=pull, focus=focus, win=win, hop=hop)


def draw_precision(L, V, t, a, ph):
    X = V @ M.of(276, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    hop = a['hop']
    body(f, R, ex, ph, feet=(dict(at=(-40, FOOT - 10 * hop), rot=-8), dict(at=(30, FOOT - 10 * hop), rot=4)))
    bowup = sm(t, 0.0, 0.10) * (1 - sm(t, 0.86, 0.96))
    bow = mix((-96, 270), (-150, 192), bowup)
    arm_r(f, R, mix((-90, 250), (-104, 196), bowup), bow, hk='fist', hrot=-90)
    pull = a['pull']
    nock = P.draw_bow(f, R.XC, bow[0], bow[1], 1.3, 180 + 70 * (1 - bowup), pull=pull * 1.9)
    loaded = t < 0.48 or t > 0.92
    if loaded and bowup > 0.6:
        P.draw_arrow(f, R.XC, nock[0], nock[1], 1.15, 180)
    draw = mix((60, 262), nock, sm(t, 0.04, 0.12) * bowup)
    arm_l(f, R, (92, 236), draw, hk='fist', hrot=60)
    head_front(f, R, ex)
    # the arrow in flight, then the hit
    if 0.48 <= t < 0.54:
        u = seg(t, 0.48, 0.53)
        x0, y0 = cell(R, V, R.XC, nock[0] - 160, nock[1])
        x, y = lerp(x0, AIM[0], ease(u)), lerp(y0, AIM[1], ease(u))
        ang = math.degrees(math.atan2(AIM[1] - y0, AIM[0] - x0))
        P.draw_arrow(L.t, V, x - 44 * math.cos(math.radians(ang)), y - 44 * math.sin(math.radians(ang)), 0.31, ang,
                     glow=0.6)
    h = hold(t, 0.52, 0.54, 0.60, 0.68)
    if h > 0:
        for i in range(6):
            an = TAU * i / 6 + 0.3
            r0 = 10 + 12 * seg(t, 0.52, 0.66)
            P.draw_sparkle(L.t, V, AIM[0] + r0 * math.cos(an), AIM[1] + r0 * math.sin(an), 4.5 * h, col=hexc('F6C477'))
    if a['win'] > 0.5:
        x, y = cell(R, V, R.HX, 150, -140)
        P.draw_sparkle(L.t, V, x, y, 7 * a['win'], rot=40 * t)


# ---------------------------------------------------------------- 6 text
# Reading battle plans. His eyes follow the lines, and each time the cursor
# blinks he gives a firm little nod: understood, General.

def act_text(t):
    T = FRAMES['text'] * 0.05
    nod = max(bump(t, 0.0, 0.07), bump(t, 0.5, 0.07))
    line_u = (t * 2) % 1
    scan = -12 + 24 * sm(line_u, 0.1, 0.85)
    ex = dict(eyes='happy' if nod > 0.6 else 'calm', look=(scan, 12), mouth='fang' if nod > 0.6 else 'tiny',
              blush=0.5 + 0.2 * nod, blink=blink(t, 0.30, 0.78, w=0.03))
    ex.update(wagging(t, 2, 6 + 4 * nod))
    ex['ear_l'] = 6 - 12 * nod + 6 * wave(t, 1)
    ex['ear_r'] = 6 - 12 * nod - 6 * wave(t, 1)
    rig = dict(hip=-1.6, px=3, chest=1.0 * lilt(t, 1) + 2 * nod, head=4 + 5 * nod + 1.0 * lilt(t, 2), hdy=4 * nod,
               br=breath(t, 2))
    return dict(rig=rig, ex=ex, nod=nod)


def draw_text(L, V, t, a, ph):
    X = V @ M.of(264, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph)
    arm_r(f, R, (-96, 250), (-90, 266), hand_on=False)
    arm_l(f, R, (100, 250), (90, 266), hand_on=False)
    head_front(f, R, ex)
    P.draw_scroll(f, R.XC, 0, 262 - 2 * a['nod'], 1.25, 2 * a['nod'], open_=1.0)
    B.draw_hand(f, R.XC, 'fist', -92, 266, 20)
    B.draw_hand(f, R.XC, 'fist', 92, 266, -20)


# ---------------------------------------------------------------- 7 handwriting
# Tongue out, very serious, he writes an order. Then the official seal:
# his own paw, slapped down in gold. He shows it off, then turns the page.

PW, PH = 150, 108


def act_handwriting(t):
    T = FRAMES['handwriting'] * 0.05
    write = hold(t, 0.06, 0.09, 0.50, 0.53)
    lines = seg(t, 0.08, 0.50)
    show = hold(t, 0.66, 0.72, 0.86, 0.92)
    slap = bump(t, 0.62, 0.03)
    ex = dict(eyes='calm' if write > 0.5 else ('wide' if show > 0.5 else 'soft'), sparkle=show > 0.5,
              mouth='blep' if write > 0.5 else ('grin' if show > 0.5 else 'fang'),
              look=(-8 + 10 * lines, 10) if write > 0.5 else (0, 0), blush=0.55 + 0.3 * show,
              blink=blink(t, 0.58, 0.96, w=0.03))
    ex.update(wagging(t, 8, 5 + 15 * show))
    ex['ear_l'] = -10 * write - 10 * show + kick(t, 0.62, 16, T)
    ex['ear_r'] = -10 * write - 10 * show + kick(t, 0.62, 16, T)
    rig = dict(chest=2 * write + 2 * slap - 2 * show, head=6 * write - 4 * show + 1.2 * write * wave(t, 6),
               hdy=4 * write - 4 * show, br=breath(t, 2))
    return dict(rig=rig, ex=ex, write=write, lines=lines, show=show, slap=slap)


def draw_handwriting(L, V, t, a, ph):
    X = V @ M.of(266, GROUND - 432 * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, lower='kneel')
    show = a['show']
    flip = seg(t, 0.92, 1.0)
    sx = abs(math.cos(math.pi * flip))
    px, py = 4, 272 - 64 * ease(show)
    arm_l(f, R, (94, 250), (px + PW / 2 - 6, py + 6), hand_on=False)
    head_front(f, R, ex)
    T = R.XC @ M.of(px, py, -4 + 6 * show) @ M.of(0, 0, 0, max(sx, 0.04), 1 - 0.06 * a['slap'])
    blank = flip > 0.5
    P.draw_paper(f, T, 0, 0, PW, PH, lines=0 if blank else a['lines'], stamp=0 if blank else sm(t, 0.61, 0.63),
                 squash=a['slap'])
    B.draw_hand(f, R.XC, 'fist', px + PW / 2 - 6, py + 6, -30)
    tip = P.paper_pen(PW, PH, a['lines'])
    if a['write'] > 0.02 or t < 0.56:
        k = a['write']
        tx, ty = mix((-80, 300), (px + tip[0], py + tip[1]), k)
        wob = 4 * k * wave(t, 16)
        bx, by = tx - 4, ty - 27
        arm_r(f, R, (-96, 252), (bx - 4 + wob, by - 20), hk='fist', hrot=60)
        P.draw_brush(f, R.XC, bx + wob, by, 0.8, 8, ink=1.0)
    else:
        up = hold(t, 0.55, 0.59, 0.61, 0.62)
        down = mix((-60, 210), (px + PW / 2 - 34, py + PH / 2 - 30), sm(t, 0.595, 0.615))
        W = mix((-80, 296), down, max(up, hold(t, 0.56, 0.60, 0.64, 0.68)))
        arm_r(f, R, (-100, 248), W, hk='flat' if t < 0.66 else 'rest', hrot=-10)
    if show > 0.4:
        for i, (dx, dy) in enumerate(((-150, -150), (150, -170))):
            x, y = cell(R, V, R.HX, dx, dy)
            P.draw_sparkle(L.t, V, x, y, 6 * show * (0.7 + 0.3 * wave(t, 4, i / 2)), rot=30 * i)


# ---------------------------------------------------------------- 8 unavailable
# "No ear rubbing!" Arms crossed in a big X, ears pinned back, a pout, a firm
# shake of the head. His tail did not get the message and keeps wagging.
# He notices, and goes red.

def act_unavailable(t):
    T = FRAMES['unavailable'] * 0.05
    sh = hold(t, 0.08, 0.12, 0.44, 0.50)
    shake = sh * math.sin(TAU * 6 * t)
    see = hold(t, 0.58, 0.64, 0.86, 0.94)
    ex = dict(eyes=('squeeze' if see < 0.5 else 'open'), mouth='pout' if see < 0.5 else 'wavy', blush=0.85 + 0.15 * see,
              turn=0.5 * see, look=(18, 4) if see > 0.5 else (0, 0), sweat=(150, -10) if see > 0.5 else False,
              lines=see > 0.5)
    ex.update(wagging(t, 9, 12 + 8 * see))
    ex['ear_l'] = 42 + 6 * shake
    ex['ear_r'] = 42 - 6 * shake
    ex['fold_l'] = ex['fold_r'] = 0.3
    rig = dict(hip=1.0 * lilt(t, 2), chest=1.5 * shake, head=10 * shake + 7 * see, hdx=4 * shake, br=breath(t, 2))
    return dict(rig=rig, ex=ex, shake=shake, see=see)


def draw_unavailable(L, V, t, a, ph):
    X = V @ M.of(272, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT)), dict(at=(30, FOOT))))
    head_front(f, R, ex)
    arm_l(f, R, (92, 268), (-52, 196), hk='flat', hrot=-45)
    arm_r(f, R, (-90, 268), (54, 196), hk='flat', hrot=45)


# ---------------------------------------------------------------- 9 vertical
# Boing, boing. Two happy hops with his paws up like a begging puppy. The
# ears fly up on the way down and flop on landing.

def hop(t, k=2, air=0.72):
    u = (t * k) % 1
    if u < air:
        x = u / air
        return 4 * x * (1 - x), 0.0
    x = (u - air) / (1 - air)
    return 0.0, math.sin(math.pi * x)


def act_vertical(t):
    h, sq = hop(t)
    ex = dict(eyes='happy' if h > 0.25 else 'wide', sparkle=h <= 0.25, mouth='grin', blush=0.75)
    ex.update(wagging(t, 6, 18))
    ex['ear_l'] = 4 - 16 * h + 26 * sq
    ex['ear_r'] = 4 - 16 * h + 26 * sq
    rig = dict(chest=-2 * h, head=-3 * h + 4 * sq, hdy=10 * sq - 4 * h, py=14 * sq, br=0)
    return dict(rig=rig, ex=ex, h=h, sq=sq)


def draw_vertical(L, V, t, a, ph):
    h, sq = a['h'], a['sq']
    X = V @ M.of(234, 156 - 40 * h, 0, 0.225) @ M.about(0, SOLE, 0, 1 + 0.08 * sq - 0.03 * h, 1 - 0.10 * sq + 0.05 * h)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    fr = 18 * h
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT - fr), rot=-10 * h), dict(at=(30, FOOT - fr), rot=10 * h)))
    arm_r(f, R, (-88, 236), (-40, 228 - 10 * h), hk='paw', hrot=20)
    arm_l(f, R, (90, 236), (42, 228 - 10 * h), hk='paw', hrot=-20)
    head_front(f, R, ex)


# ---------------------------------------------------------------- 10 horizontal
# Sniff sniff. Something smells good to the left, then to the right. His
# nose leads, the ear on that side pricks up, the tail swishes behind.

def act_horizontal(t):
    T = FRAMES['horizontal'] * 0.05
    side = -1 + 2 * ease(seg(t, 0.44, 0.56)) - 2 * ease(seg(t, 0.94, 1.0)) + 2 * ease(seg(t, -0.06, 0.0) if t > 0.9 else 0)
    side = max(-1.0, min(1.0, side))
    ex = dict(eyes='calm', mouth='w', blush=0.6, turn=0.8 * side, look=(16 * side, 2),
              blink=blink(t, 0.50, 0.99, w=0.03))
    ex.update(wagging(t, 4, 10))
    ex['ear_l'] = 22 - 26 * max(0, -side)
    ex['ear_r'] = 22 - 26 * max(0, side)
    sn = 0.6 * wave(t, 8)
    rig = dict(hip=-2 * side, px=8 * side, chest=4 * side, head=8 * side + sn, hdx=10 * side, br=breath(t, 2))
    return dict(rig=rig, ex=ex, side=side)


def draw_horizontal(L, V, t, a, ph):
    X = V @ M.of(236, GROUND - 16 - SOLE * 0.28, 0, 0.28)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    s = a['side']
    st = 6 * abs(math.sin(TAU * 4 * t))
    body(f, R, ex, ph, feet=(dict(at=(-30 + 8 * s, FOOT - st * (s < 0)), rot=4 * s),
                             dict(at=(30 + 8 * s, FOOT - st * (s > 0)), rot=4 * s)))
    arm_r(f, R, (-84, 240), (-30, 236), hk='paw', hrot=20)
    arm_l(f, R, (86, 240), (32, 236), hk='paw', hrot=-20)
    head_front(f, R, ex)
    if abs(s) > 0.8:
        sniff(L.t, R.HX, 26 * s + 40 * s, 104, (t * 4) % 1, side=1 if s > 0 else -1)


# ---------------------------------------------------------------- 11 diagonal1
# Dig dig dig! Sand flies over his shoulder, and at the bottom of the hole
# a pink sango pearl. He holds it up to the light, beaming.

FIND = 0.66


def act_diagonal1(t):
    T = FRAMES['diagonal1'] * 0.05
    dig = 1 - sm(t, FIND - 0.04, FIND)
    dig = max(dig, sm(t, 0.96, 1.0))
    found = hold(t, FIND + 0.02, FIND + 0.07, 0.92, 0.97)
    ex = dict(eyes='wide' if found > 0.3 else 'sharp', sparkle=found > 0.3, mouth='grin' if found > 0.3 else 'blep',
              blush=0.6 + 0.3 * found, look=(0, 14 * dig) if found < 0.3 else (0, -6))
    ex.update(wagging(t, 9, 8 + 14 * found))
    ex['ear_l'] = -6 * dig - 12 * found + kick(t, FIND, 18, T)
    ex['ear_r'] = -6 * dig - 12 * found + kick(t, FIND, 18, T)
    d = dig * wave(t, 8)
    rig = dict(chest=3 * d, head=8 * dig + 2 * d - 4 * found, hdy=10 * dig - 6 * found, br=0)
    return dict(rig=rig, ex=ex, dig=dig, found=found)


def draw_diagonal1(L, V, t, a, ph):
    X = V @ M.of(244, GROUND - 22 - 432 * 0.29, 0, 0.29)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, lower='kneel')
    pile = 1.0 - 0.25 * seg(t, 0.0, FIND) + 0.25 * sm(t, 0.92, 1.0)
    P.draw_mound(f, R.X, 0, 438, 1.6, pile * 2.4)
    dig, found = a['dig'], a['found']
    for side, fn, sh in ((-1, arm_r, 0.0), (1, arm_l, 0.5)):
        u = (t * 8 + sh) % 1
        scoop = math.sin(math.pi * u)
        W = (side * (30 + 16 * scoop), 330 - 40 * scoop)
        held = (side * 26, 214)
        W = mix(W, held, found)
        E = (side * 92, 262 - 20 * found)
        fn(f, R, E, W, hk='paw' if found < 0.5 else 'open', hrot=-side * 20)
    head_front(f, R, ex)
    if found > 0.02:
        x, y = cell(R, V, R.XC, 0, 200)
        P.draw_pearl(L.t, V, x, y, 0.5 + 0.05 * found, glow=found * (0.7 + 0.3 * wave(t, 6)))
        for i in range(4):
            an = TAU * (i / 4 + t)
            P.draw_sparkle(L.t, V, x + 20 * math.cos(an), y + 20 * math.sin(an) - 4, 4.5 * found)
    pop = hold(t, FIND - 0.02, FIND, FIND + 0.02, FIND + 0.05)
    if pop > 0:
        x, y = cell(R, V, R.X, 0, 380)
        P.draw_pearl(L.t, V, x, y - 10 * pop, 0.5, glow=pop)
    # sand thrown over the shoulder to the top left
    if dig > 0.05:
        for i in range(6):
            u = (t * 4 + i / 6) % 1
            x0, y0 = cell(R, V, R.X, (-1) ** i * 30, 360)
            x = lerp(x0, 120 + 8 * (i % 3), u)
            y = lerp(y0, 50 + 6 * (i % 2), u) - 60 * math.sin(math.pi * u)
            al = math.sin(math.pi * u) * dig
            faded(L.t, al, P.draw_dirt, V, x, y, 0.32 + 0.06 * (i % 3), 120 * u)


# ---------------------------------------------------------------- 12 diagonal2
# The big morning stretch: one paw to the sky, one to the ground, a huge
# fanged yawn, tail straight up. Then the full dog shake, ears flapping.

def act_diagonal2(t):
    T = FRAMES['diagonal2'] * 0.05
    k = hold(t, 0.10, 0.30, 0.52, 0.62)
    yawn = hold(t, 0.24, 0.30, 0.48, 0.54)
    shk = hold(t, 0.64, 0.66, 0.78, 0.84)
    sh = shk * math.sin(TAU * 14 * t)
    ex = dict(eyes='closed' if yawn > 0.5 else ('squeeze' if shk > 0.5 else ('happy' if t > 0.84 else 'soft')),
              mouth='yawn' if yawn > 0.5 else ('wavy' if shk > 0.5 else 'smile'), blush=0.6 + 0.2 * k,
              sway=10 * sh, tear=yawn > 0.6, blink=blink(t, 0.04, w=0.03))
    wg = wagging(t, 6, 10 * (1 - k))
    ex['wag'] = wg['wag'] - 30 * k + 14 * sh
    ex['lag'] = wg['lag'] - 10 * k
    ex['ear_l'] = 36 * k + 30 * sh
    ex['ear_r'] = 36 * k - 30 * sh
    rig = dict(hip=-2 * k, chest=7 * k + 2 * sh, head=-6 * k - 6 * yawn + 12 * sh, hdy=-8 * k, py=-18 * k,
               br=breath(t) * (1 - k))
    return dict(rig=rig, ex=ex, k=k, sh=sh)


def draw_diagonal2(L, V, t, a, ph):
    X = V @ M.of(234, GROUND - 22 - SOLE * 0.28, 0, 0.28)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    k = ease(a['k'])
    toe = 16 * k
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT - toe), rot=-6 * k), dict(at=(30, FOOT - toe), rot=6 * k)))
    arm_r(f, R, mix(REST_R[0], (-100, 246), k), mix(REST_R[1], (-142, 286), k), hk='open' if k > 0.5 else 'rest',
          hrot=lerp(20, -140, k))
    up = (mix(REST_L[0], (124, 150), k), mix(REST_L[1], (190, 86), k))
    if k < 0.4:
        arm_l(f, R, *up, hrot=-20)
    head_front(f, R, ex)
    if k >= 0.4:
        arm_l(f, R, *up, hk='open', hrot=lerp(-20, 40, k))
    if abs(a['sh']) > 0.2:
        for i in range(4):
            an = TAU * (i / 4 + 0.12)
            x, y = cell(R, V, R.HX, 200 * math.cos(an), -60 + 160 * math.sin(an))
            faded(L.t, abs(a['sh']), P.draw_drop, V, x, y, 0.35)


# ---------------------------------------------------------------- 13 move
# Inuzaka All-Round Defense! He plants his war banner with a thump, Geo
# crystals spring up and circle around him, and he stands guard.

PLANT = 0.11


def act_move(t):
    T = FRAMES['move'] * 0.05
    lift = bump(t, 0.03, 0.08)
    thump = kick(t, PLANT, 1.0, T, hz=2.2, zeta=0.3) * (t >= PLANT or t < 0.0)
    ex = dict(eyes='sharp' if lift < 0.3 else 'wide', mouth='grin', blush=0.6, look=(4, 0),
              blink=blink(t, 0.5, w=0.03))
    ex.update(wagging(t, 6, 12))
    ex['ear_l'] = -10 + 18 * thump
    ex['ear_r'] = -10 + 18 * thump
    rig = dict(hip=-2, px=-2, chest=-2 + 3 * thump, head=-3 + 4 * thump, hdy=6 * thump, py=6 * thump, br=breath(t, 2))
    return dict(rig=rig, ex=ex, lift=lift, thump=thump)


def draw_move(L, V, t, a, ph):
    X = V @ M.of(214, 156 - SOLE * 0.24 + 112, 0, 0.24)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    lift = a['lift']
    burst = sm(t, PLANT, PLANT + 0.12)
    rad = (150 + 40 * (1 - burst)) * burst + 1
    # crystals behind him
    for i in range(4):
        an = TAU * (t + i / 4)
        if math.sin(an) < 0:
            P.draw_geo(L.b, X, 20 + rad * 1.3 * math.cos(an), 380 + 50 * math.sin(an), 1.4, 12 * math.cos(an))
    P.draw_banner(f, X, 158, SOLE + 4 - 40 * lift, 2.0, 4, wave=TAU * 2 * t, unfurl=1.0)
    body(f, R, ex, ph, feet=(dict(at=(-34, FOOT)), dict(at=(34, FOOT))))
    arm_r(f, R, (-104, 250), (-72, 302), hk='fist', hrot=30)
    pole = R.chest_from_pelvis(*(R.P.inv() @ M.of(0, 0)).p(158, 270 - 40 * lift))
    arm_l(f, R, (106, 236), pole, hk='fist', hrot=-90)
    head_front(f, R, ex)
    for i in range(4):
        an = TAU * (t + i / 4)
        if math.sin(an) >= 0:
            P.draw_geo(L.t, X, 20 + rad * 1.3 * math.cos(an), 380 + 50 * math.sin(an), 1.4, 12 * math.cos(an))
    ring = seg(t, PLANT, PLANT + 0.16)
    if 0 < ring < 1:
        with L.b.fade(1 - ring):
            g = ell(150, SOLE, 40 + 160 * ring, 10 + 36 * ring).difference(ell(150, SOLE, 30 + 150 * ring, 6 + 30 * ring))
            L.b.fill(X.g(g), hexc('F2B33D'))


# ---------------------------------------------------------------- 14 alternate
# Catch! A temari ball comes sailing in. He hops, catches it in both paws,
# hugs it with his whole face, and lobs it back for another go.

CATCH = 0.47
START = (100, 34)


def act_alternate(t):
    T = FRAMES['alternate'] * 0.05
    watch = hold(t, 0.18, 0.24, CATCH, CATCH + 0.02)
    have = hold(t, CATCH, CATCH + 0.01, 0.86, 0.88)
    hug = hold(t, 0.52, 0.56, 0.78, 0.82)
    jump = math.sin(math.pi * seg(t, 0.40, 0.52))
    ex = dict(eyes='happy' if hug > 0.5 else ('wide' if watch > 0.2 else 'soft'), sparkle=watch > 0.3,
              mouth='w' if hug > 0.5 else ('open' if watch > 0.3 else 'fang'), blush=0.6 + 0.35 * hug,
              look=(-14 * watch, -12 * watch), lines=hug > 0.5, blink=blink(t, 0.06, w=0.03))
    ex.update(wagging(t, 8, 8 + 16 * have))
    ex['ear_l'] = -6 * watch + 20 * hug + kick(t, CATCH, 16, T)
    ex['ear_r'] = -6 * watch + 20 * hug + kick(t, CATCH, 16, T)
    ex['fold_l'] = ex['fold_r'] = 0.5 * hug
    toss = hold(t, 0.84, 0.88, 0.90, 0.94)
    rig = dict(hip=-1, py=-9 * jump, chest=-2 * watch + 3 * hug * wave(t, 4) - 3 * toss,
               head=-6 * watch + 5 * hug * wave(t, 4) - 6 * toss, hdy=-4 * watch + 4 * hug, br=breath(t))
    return dict(rig=rig, ex=ex, watch=watch, have=have, hug=hug, jump=jump, toss=toss)


def draw_alternate(L, V, t, a, ph):
    X = V @ M.of(272, GROUND + 3 - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    j = a['jump']
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT - 10 * j), rot=-6 * j), dict(at=(30, FOOT - 10 * j), rot=6 * j)))
    reach = max(a['watch'], a['have'])
    hug, toss = a['hug'], a['toss']
    ball = (0, 222 - 8 * hug - 30 * toss)
    lr = mix(REST_R[1], (ball[0] - 50, ball[1] + 20), reach)
    ll = mix(REST_L[1], (ball[0] + 50, ball[1] + 20), reach)
    arm_r(f, R, mix(REST_R[0], (-96, 236), reach), lr, hk='open' if reach > 0.5 else 'rest', hrot=lerp(20, 60, reach))
    arm_l(f, R, mix(REST_L[0], (98, 236), reach), ll, hk='open' if reach > 0.5 else 'rest', hrot=lerp(-20, -60, reach))
    head_front(f, R, ex)
    if a['have'] > 0.5:
        P.draw_ball(f, R.XC, ball[0], ball[1], 1.7, 40 * t)
        B.draw_hand(f, R.XC, 'paw', lr[0], lr[1], 70)
        B.draw_hand(f, R.XC, 'paw', ll[0], ll[1], -70)
    hand = cell(R, V, R.XC, *ball)
    if 0.20 <= t < CATCH:
        u = seg(t, 0.20, CATCH)
        x = lerp(START[0], hand[0], u)
        y = lerp(START[1], hand[1], u) - 50 * math.sin(math.pi * u)
        faded(L.t, sm(u, 0, 0.15), P.draw_ball, V, x, y, 0.53, 400 * u)
    elif t >= 0.90:
        u = seg(t, 0.90, 0.99)
        x = lerp(hand[0], START[0], u)
        y = lerp(hand[1], START[1], u) - 50 * math.sin(math.pi * u)
        faded(L.t, 1 - sm(u, 0.7, 1), P.draw_ball, V, x, y, 0.53, -400 * u)
    if a['hug'] > 0.5:
        x, y = cell(R, V, R.HX, -150, -140)
        u = seg(t, 0.54, 0.80)
        P.draw_heart(L.t, V, x, y - 20 * u, 8, -12, alpha=1 - sm(u, 0.7, 1))


# ---------------------------------------------------------------- 15 link
# Someone from the army sneaks a head pat, for luck. He melts. Then he
# remembers he is a general, crosses his arms and pouts, "no ear rubbing",
# while his tail wags harder than ever.

def act_link(t):
    T = FRAMES['link'] * 0.05
    rub = hold(t, 0.18, 0.24, 0.56, 0.62)
    hmph = hold(t, 0.66, 0.70, 0.90, 0.97)
    r = rub * math.sin(TAU * 5 * t)
    ex = dict(eyes='happy' if rub > 0.4 else ('flat' if hmph > 0.5 else 'soft'),
              mouth='w' if rub > 0.4 else ('pout' if hmph > 0.5 else 'fang'),
              blush=0.6 + 0.4 * max(rub, hmph), lines=rub > 0.4 or hmph > 0.5, turn=0.55 * hmph,
              blink=blink(t, 0.08, w=0.03))
    ex.update(wagging(t, 10, 8 + 14 * rub + 12 * hmph))
    ex['ear_l'] = 48 * rub + 30 * hmph + 8 * r
    ex['ear_r'] = 48 * rub + 30 * hmph - 8 * r
    ex['fold_l'] = ex['fold_r'] = 0.6 * rub
    rig = dict(hip=1.5 * hmph, chest=2 * r - 2 * hmph, head=7 * r - 3 * rub + 8 * hmph, hdy=8 * rub, hdx=3 * r,
               br=breath(t))
    return dict(rig=rig, ex=ex, rub=rub, hmph=hmph, love=rub, r=r)


def draw_link(L, V, t, a, ph):
    X = V @ M.of(256, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT)), dict(at=(30, FOOT))))
    k = ease(a['hmph'])
    if k > 0.3:
        arm_r(f, R, (-80, 262), (36, 254), hk='fist', hrot=0, hand_on=False)
        arm_l(f, R, (84, 260), (-34, 246), hk='fist', hrot=-90)
    else:
        arm_r(f, R, *REST_R, hk='paw' if a['rub'] > 0.4 else 'rest')
        arm_l(f, R, *REST_L, hk='paw' if a['rub'] > 0.4 else 'rest')
    head_front(f, R, ex)
    come = sm(t, 0.08, 0.20) * (1 - sm(t, 0.60, 0.70))
    if come > 0.01:
        Hm = R.HX if a['rub'] > 0.1 else X
        y = -226 - 40 * (1 - come)
        faded(L.t, come, P.draw_pat_hand, Hm, 30 * a['r'] + 10, y, 1.15, 8 * a['r'], fingers=a['rub'] * (0.5 + 0.5 * wave(t, 5)))
    if a['rub'] > 0.3:
        for i in range(3):
            u = (t * 2.5 + i / 3) % 1
            x, y = cell(R, V, R.HX, (-1) ** i * (170 + 20 * u), -40 - 120 * u)
            P.draw_heart(L.t, V, x, y, 7 * a['rub'] * math.sin(math.pi * u) + 0.1, 12 * (-1) ** i)


# ---------------------------------------------------------------- 16 extra
# Rain. He holds his umbrella over his precious tail and lets his own head
# get soaked. A tiny sneeze, a sniffle, and the tail stays perfectly dry.

DROPS = [(118, 0.00), (138, 0.55), (162, 0.20), (186, 0.75), (206, 0.40), (228, 0.90), (250, 0.10), (272, 0.62),
         (296, 0.33), (318, 0.85), (340, 0.05), (360, 0.48)]
SNEEZE = 0.60


def act_extra(t):
    T = FRAMES['extra'] * 0.05
    pre = hold(t, 0.50, 0.58, SNEEZE, SNEEZE + 0.01)
    sn = hold(t, SNEEZE, SNEEZE + 0.005, SNEEZE + 0.05, SNEEZE + 0.08)
    after = hold(t, SNEEZE + 0.08, SNEEZE + 0.10, 0.84, 0.90)
    ex = dict(eyes='squeeze' if pre > 0.5 else ('closed' if sn > 0.5 else 'soft'),
              mouth='o' if pre > 0.5 else ('open' if sn > 0.5 else 'wavy'), look=(-6, -14) if pre + sn < 0.5 else (0, 0),
              blush=0.7 + 0.2 * after, tear=after > 0.5, blink=blink(t, 0.20, 0.94, w=0.03))
    ex.update(wagging(t, 4, 8))
    ex['ear_l'] = 40 - 50 * sn + kick(t, SNEEZE, 20, T) * (t > SNEEZE)
    ex['ear_r'] = 40 - 50 * sn + kick(t, SNEEZE, 20, T) * (t > SNEEZE)
    ex['fold_l'] = ex['fold_r'] = 0.6 * (1 - sn)
    ex['puff'] = 1 + 0.12 * sn
    rig = dict(hip=-1, chest=-3 * pre + 5 * sn, head=-8 * pre + 12 * sn, hdy=-4 * pre + 8 * sn, br=breath(t))
    return dict(rig=rig, ex=ex, sn=sn, after=after)


def draw_extra(L, V, t, a, ph):
    X = V @ M.of(222, GROUND - SOLE * S, 0, S)
    R = Rig(X, **a['rig'])
    f = L.f
    ex = merge(a['ex'], ph)
    grip = (140, 272)
    top = (282, 46)
    r = 1.8
    th = math.degrees(math.atan2(top[0] - grip[0], grip[1] - top[1]))
    hl = 80 * r
    cx = grip[0] + hl * math.sin(math.radians(th))
    cy = grip[1] - hl * math.cos(math.radians(th))
    sway = 2 * wave(t, 1)
    box_ = {}

    def brolly(c):
        box_['can'] = P.draw_umbrella(c, R.XC, cx, cy, r, th + sway, spin=TAU * t)

    body(f, R, ex, ph, feet=(dict(at=(-30, FOOT)), dict(at=(28, FOOT))), under=brolly, trot=26)
    nose = R.chest_from_head(-20, 108)
    rubn = a['after']
    arm_r(f, R, mix((-84, 256), (-104, 210), rubn), mix((-40, 270), nose, rubn), hk='paw', hrot=30)
    arm_l(f, R, (112, 234), grip, hk='fist', hrot=-20)
    head_front(f, R, ex)
    # the rain, cut off under the umbrella
    from shapely import affinity
    ca, sa = math.cos(math.radians(th + sway)) * r, math.sin(math.radians(th + sway)) * r
    cg = affinity.affine_transform(box_['can'], [ca, -sa, sa, ca, cx, cy])
    Vi = V.inv() @ R.XC
    xs = [Vi.p(x, y) for x, y in cg.exterior.coords]
    lo, hi = min(p[0] for p in xs), max(p[0] for p in xs)
    under_y = max(p[1] for p in xs)
    for i, (x, o) in enumerate(DROPS):
        u = (t * 4 + o) % 1
        y = 36 + 230 * u
        if lo - 2 < x - 6 * u < hi + 2 and y > under_y - 40:
            continue
        al = sm(u, 0, 0.1) * (1 - sm(u, 0.9, 1))
        faded(L.t, al, P.draw_drop, V, x - 6 * u, y, 0.36)
    for i in range(2):
        u = (t * 4 + i * 0.5) % 1
        x, y = cell(R, V, R.HX, -80 + 100 * i, -200)
        P.draw_splash(L.t, V, x, y, u, 0.4)
    if a['sn'] > 0.3:
        x, y = cell(R, V, R.HX, -40, 120)
        for i in range(3):
            P.draw_sparkle(L.t, V, x - 10 - 8 * i, y - 4 + 8 * (i - 1), 3.5, col=hexc('FFFFFF'))


ACTS = {n: globals()['act_' + n] for n in FRAMES}
DRAWS = {n: globals()['draw_' + n] for n in FRAMES}
_SPR = {}


def _resp(drive, T, hz, zeta):
    """Periodic steady state of a damped spring pushed by drive (one loop)."""
    n = len(drive)
    f = np.fft.rfftfreq(n, T / n)
    w, w0 = TAU * f, TAU * hz
    return np.fft.irfft(np.fft.rfft(drive) / (w0 * w0 - w * w + 2j * zeta * w0 * w), n)


def _acc(x, T):
    n = len(x)
    f = np.fft.rfftfreq(n, T / n)
    return np.fft.irfft(np.fft.rfft(x) * -(TAU * f) ** 2, n)


def springs(name):
    if name in _SPR:
        return _SPR[name]
    n = 240
    T = FRAMES[name] * 0.05
    hx, hy, th, px = [], [], [], []
    for i in range(n):
        a = ACTS[name](i / n)
        R = Rig(M.of(0, 0), **a['rig'])
        x, y = R.HX.p(0, -40)
        hx.append(x)
        hy.append(y)
        th.append(math.degrees(math.atan2(R.HX.m[1, 0], R.HX.m[0, 0])))
        px.append(R.XP.p(*ROOT)[0])
    hx, hy, th, px = (np.array(v) for v in (hx, hy, th, px))
    ax, ay, aa, ap = _acc(hx, T), _acc(hy, T), _acc(th, T), _acc(px, T)
    lag = -2.4 * 57.3 / 160 * _resp(ap, T, 1.6, 0.4)
    w_s = TAU * 1.9
    sway = 1.6 * 57.3 / 150 * _resp(ax, T, 1.9, 0.5) - 0.6 * _resp(aa + w_s * w_s * 0.25 * th, T, 1.9, 0.5)
    ear = -2.0 * 57.3 / 120 * _resp(ay, T, 2.6, 0.3) - 0.5 * _resp(aa, T, 2.6, 0.3)
    swing = -2.4 * _resp(ap, T, 1.5, 0.4) / 86

    def soft(v, lim):
        return lim * np.tanh(v / lim)

    _SPR[name] = dict(lag=soft(lag, 16), sway=soft(sway, 8), ear=soft(ear, 24), swing=soft(swing, 0.35))
    return _SPR[name]


def phys(name, t):
    s = springs(name)
    n = len(s['lag'])
    u = (t % 1) * n
    i = int(u)
    k = u - i
    return {key: float(v[i % n] * (1 - k) + v[(i + 1) % n] * k) for key, v in s.items()}


# ---------------------------------------------------------------- entry

class Layers:
    def __init__(self, w, h, ss=2):
        self.b = Canvas(w, h, ss)
        self.f = Canvas(w, h, ss)
        self.t = Canvas(w, h, ss)


def render(name, L, V, t, outline=2.6):
    """Paint pose `name` at time t into layers L through V."""
    a = ACTS[name](t % 1)
    DRAWS[name](L, V, t % 1, a, phys(name, t))
    if outline:
        L.f.outline(outline)
    return a
