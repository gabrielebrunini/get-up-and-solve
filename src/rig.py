"""Parametric mannequin rig.

World units: a standing figure is about 100 units tall, y points up, the floor is y=0.
Angles are absolute directions in degrees: 0 = right, 90 = up, -90 = down.
Side-view figures face right unless flip=True.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
from shapely.geometry import Point, Polygon, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

L = dict(upper=17.5, fore=15, hand=8.6, thigh=24, shin=23, neck=5.5, torso=29)
AY = 4.2                     # ankle joint above the sole
BALL, TOE, HEEL = 6.6, 11.0, -4.0   # shoe landmarks measured from the ankle
SEAT, BACK = 25.0, 53.0      # chair seat and top of the chair back, true to a 100-unit person
WARN = []                    # impossible reaches and joints, filled while drawing and read by poses_check.py
STROKE = 1.25  # points, at final printed size


def d2(a, r=1.0):
    a = math.radians(a)
    return (r * math.cos(a), r * math.sin(a))


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def ang(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def dist(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def capsule(p, q, r1, r2):
    return unary_union([Point(p).buffer(r1, 24), Point(q).buffer(r2, 24)]).convex_hull


def smooth(g, r=1.6):
    return g.buffer(r, 16).buffer(-2 * r, 16).buffer(r, 16) if r else g


def fillet(g, r):
    """Round concave corners only."""
    return g.buffer(r, 16).buffer(-r, 16)


def ik(root, target, l1, l2, bend=1):
    """Two-bone IK. Returns the absolute angles of both bones. bend picks the elbow/knee side."""
    dd = dist(root, target)
    dd = max(min(dd, l1 + l2 - 0.05), abs(l1 - l2) + 0.05)
    base = ang(root, target)
    a = math.degrees(math.acos((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd)))
    a1 = base + bend * a
    k = add(root, d2(a1, l1))
    t = add(root, d2(base, dd))
    return a1, ang(k, t)


@dataclass
class Shape:
    geom: object = None
    fill: str = "#fff"
    stroke: bool = True
    line: object = None  # open path as list of points
    w: float = 1.0       # stroke multiplier
    dash: str = ""
    role: str = ""       # skin, shirt, shorts, shoe or hair; the cover colors figures by role
    far: bool = False
    ink: str = "#000"


@dataclass
class Scene:
    shapes: list = field(default_factory=list)

    def poly(self, g, fill="#fff", stroke=True, w=1.0, role="", far=False, ink="#000"):
        self.shapes.append(Shape(geom=g, fill=fill, stroke=stroke, w=w, role=role, far=far, ink=ink))

    def line(self, pts, w=1.0, dash="", ink="#000", role=""):
        self.shapes.append(Shape(line=pts, w=w, dash=dash, ink=ink, role=role))

    def bounds(self):
        xs, ys = [], []
        for s in self.shapes:
            if s.geom is not None and not s.geom.is_empty:
                b = s.geom.bounds
                xs += [b[0], b[2]]; ys += [b[1], b[3]]
            elif s.line:
                xs += [p[0] for p in s.line]; ys += [p[1] for p in s.line]
        return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------- heads

PROFILE = [(-4.6, 3.2), (-5.2, 7.0), (-3.6, 11.4), (0.6, 13.5), (4.4, 12.6), (6.5, 10.0), (6.75, 8.3), (6.7, 7.5), (8.75, 5.0), (8.1, 4.5), (6.95, 4.25), (7.45, 3.35), (6.95, 2.75), (7.1, 2.2), (6.55, 1.6), (6.9, 0.3), (6.0, -0.9), (4.2, -0.9), (1.2, 0.4), (-1.6, 1.2)]


def soft(pts, n=8, tight=0.42):
    """Closed curve through the points."""
    out = []; m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n; h1 = 2 * t ** 3 - 3 * t * t + 1; h2 = t ** 3 - 2 * t * t + t; h3 = -2 * t ** 3 + 3 * t * t; h4 = t ** 3 - t * t
            out.append(tuple(h1 * p1[k] + h2 * tight * (p2[k] - p0[k]) + h3 * p2[k] + h4 * tight * (p3[k] - p1[k]) for k in (0, 1)))
    return Polygon(out).buffer(0)


def head_side(s, base, tilt, hair, k=1.0):
    """Profile head facing right. base = top of the neck, tilt = head direction (90 upright)."""
    rot = tilt - 90
    c = (1.0, 6.6)
    face = soft(PROFILE)

    def tf(g):
        g = affinity.scale(g, k, k, origin=(0, 0))
        g = affinity.rotate(g, rot, origin=(0, 0))
        return affinity.translate(g, *base)

    big = affinity.translate(affinity.scale(Point(c).buffer(1, 48), 6.9, 7.7), -.4, .1)
    back = Polygon([(-20, -20), (-0.6, -20), (-0.2, 4.6), (0.6, 7.6), (3.4, 10.0), (6.6, 10.9), (20, 14), (20, 40), (-20, 40)])
    cap = big.intersection(back).intersection(box(-20, 3.0, 20, 40))
    h = None
    if hair == "short": h = cap
    elif hair == "bun": h = unary_union([cap, Point(-5.8, 12.6).buffer(3.1, 24)])
    elif hair == "pony":
        # gathered at the back of the skull; the tail leaves the head, then falls and narrows
        spine = [(-4.4, 10.6), (-6.0, 9.2), (-7.1, 6.8), (-7.4, 4.0), (-7.0, 1.2), (-6.3, -1.6), (-5.6, -4.0)]
        radii = [1.95, 1.75, 1.58, 1.42, 1.26, 1.08, 0.78]
        beads = []
        for i in range(len(spine) - 1):
            for t in range(8):
                u = t / 8
                beads.append(Point(spine[i][0] * (1 - u) + spine[i + 1][0] * u, spine[i][1] * (1 - u) + spine[i + 1][1] * u).buffer(radii[i] * (1 - u) + radii[i + 1] * u, 14))
        beads.append(Point(*spine[-1]).buffer(radii[-1], 14))
        h = unary_union([cap, *beads])
    elif hair == "bob":
        h = unary_union([big.intersection(back), Polygon([(-5.8, 7), (-6.9, -0.6), (-0.8, -1.4), (-0.4, 6)]).buffer(0.8, 12)])
    elif hair == "curly":
        h = unary_union([Point(x, y).buffer(r, 20) for x, y, r in [(-5, 5, 2.7), (-6, 8.8, 3), (-4.2, 12.2, 3.1), (-0.4, 14, 3.1), (3.4, 13.6, 2.7), (5.8, 12.0, 1.9)]] + [cap])
    s.poly(tf(face), role="skin")
    if h is not None: s.poly(tf(h), fill="#000", w=0.8, role="hair")
    s.poly(tf(affinity.scale(Point(5.0, 7.0).buffer(0.62, 12), 1, 1.35)), fill="#000", stroke=False, role="eye")
    if hair != "bob":
        s.poly(tf(affinity.scale(Point(-0.3, 6.0).buffer(1, 16), 1.45, 2.0)), w=0.8, role="skin")


def head_front(s, base, tilt, hair, k=1.0):
    rot = tilt - 90
    c = (0, 6.6)
    face = affinity.scale(Point(c).buffer(1, 48), 5.3, 6.9)
    ears = unary_union([affinity.scale(Point(x, 6.2).buffer(1, 16), 1.2, 1.8) for x in (-5.3, 5.3)])

    def tf(g):
        g = affinity.scale(g, k, k, origin=(0, 0))
        g = affinity.rotate(g, rot, origin=(0, 0))
        return affinity.translate(g, *base)

    big = affinity.scale(Point(c).buffer(1, 48), 6.2, 7.7)
    top = Polygon([(-20, 8.2), (-4.9, 8.4), (-3.2, 10.4), (1.2, 11.2), (4.4, 9.4), (4.9, 8.4), (20, 8.2), (20, 40), (-20, 40)])
    parts = [big.intersection(top)]
    behind = None
    if hair == "bun":
        parts.append(Point(0, 15.6).buffer(3.1, 24))
    elif hair == "bob":
        # side panels follow the head and stop at the jaw, so the neck stays open
        left = Polygon([(-4.6, 9.2), (-6.5, 8.6), (-7.6, 6.6), (-7.9, 4.2), (-7.4, 2.2), (-6.2, 1.5), (-5.0, 2.4), (-5.2, 5.0), (-5.0, 7.4)])
        behind = unary_union([left, affinity.scale(left, -1, 1, origin=(0, 0))]).buffer(0.45, 12)
    elif hair == "pony":
        spine = [(4.0, 11.4), (5.8, 9.6), (6.7, 6.8), (6.9, 3.8), (6.5, 0.8), (5.9, -2.0), (5.4, -4.2)]
        radii = [1.75, 1.58, 1.42, 1.28, 1.12, 0.94, 0.7]
        beads = []
        for i in range(len(spine) - 1):
            for t in range(8):
                u = t / 8
                beads.append(Point(spine[i][0] * (1 - u) + spine[i + 1][0] * u, spine[i][1] * (1 - u) + spine[i + 1][1] * u).buffer(radii[i] * (1 - u) + radii[i + 1] * u, 14))
        beads.append(Point(*spine[-1]).buffer(radii[-1], 14))
        behind = unary_union(beads)
    elif hair == "curly":
        parts += [Point(x, y).buffer(r, 20) for x, y, r in [(-6, 7.4, 2.5), (-6, 10.8, 2.9), (-3.4, 13.8, 3), (0.4, 14.8, 3), (4, 13.4, 3), (6.2, 10.6, 2.9), (6, 7.4, 2.5)]]
    if behind is not None:
        s.poly(tf(behind), fill="#000", w=0.8, role="hair")
    s.poly(tf(unary_union([face, ears])), role="skin")
    if hair != "bald":
        s.poly(tf(unary_union(parts)), fill="#000", w=0.8, role="hair")
    for x in (-2.1, 2.1): s.poly(tf(affinity.scale(Point(x, 6.4).buffer(0.62, 12), 1, 1.35)), fill="#000", stroke=False, role="eye")
    s.line([tuple(tf(Point(x, 2.5 + .10 * x * x)).coords[0]) for x in (-1.7, -.85, 0, .85, 1.7)], w=0.8, role="eye")


# ---------------------------------------------------------------- limbs

def lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def hand_geom(wr, a, kind="relaxed", th=1):
    """A hand as long as the face is tall. th=1 puts the thumb on the counterclockwise side of direction a."""
    P = lambda x, y: add(wr, add(d2(a, x), d2(a + 90, y * th)))
    if kind == "grip":      # fingers wrapped around a chair back or a wrist
        return smooth(unary_union([capsule(P(0, 0), P(2.6, 0), 1.9, 2.5), capsule(P(3.2, 0.4), P(3.4, -1.3), 2.5, 2.4), capsule(P(1.6, 1.4), P(4.2, 2.3), 1.1, 0.95)]), 0.35)
    if kind == "flat":      # palm on a wall, floor or mat, seen edge-on
        return smooth(unary_union([capsule(P(0, 0), P(3.2, 0), 1.9, 1.75), capsule(P(3.2, 0), P(7.6, -0.2), 1.75, 1.05), capsule(P(1.4, 0.9), P(4.6, 1.9), 1.05, 0.85)]), 0.3)
    return smooth(unary_union([capsule(P(0, 0), P(3.0, 0), 1.9, 2.2), capsule(P(3.0, 0), P(6.9, 0.7), 2.15, 1.45), capsule(P(1.4, 1.0), P(4.4, 2.5), 1.1, 0.9)]), 0.3)


def taper(p, q, left, right):
    """Limb segment with its own outline on each side; widths are spread evenly from p to q."""
    a = ang(p, q); n = d2(a + 90); m = len(left) - 1
    A = [add(lerp(p, q, i / m), (n[0] * w, n[1] * w)) for i, w in enumerate(left)]; B = [add(lerp(p, q, i / m), (-n[0] * w, -n[1] * w)) for i, w in enumerate(right)]
    def curve(P):
        P = [P[0]] + P + [P[-1]]; o = []
        for i in range(1, len(P) - 2):
            for j in range(8):
                t = j / 8; o.append(tuple(.5 * (2 * P[i][k] + (P[i + 1][k] - P[i - 1][k]) * t + (2 * P[i - 1][k] - 5 * P[i][k] + 4 * P[i + 1][k] - P[i + 2][k]) * t * t + (3 * P[i][k] - P[i - 1][k] - 3 * P[i + 1][k] + P[i + 2][k]) * t ** 3) for k in (0, 1)))
        return o + [P[-1]]
    return unary_union([Polygon(curve(A) + curve(B)[::-1]).buffer(0), Point(p).buffer(min(left[0], right[0]), 24), Point(q).buffer(min(left[-1], right[-1]), 24)])


def arm_geom(sh, a1, a2, hand=None, k1=1.0, k2=1.0, kind="relaxed", th=1):
    el = add(sh, d2(a1, L["upper"] * k1))
    wr = add(el, d2(a2, L["fore"] * k2))
    ha = a2 if hand is None else hand
    g = unary_union([capsule(sh, el, 3.5, 2.6), taper(el, wr, [2.6, 2.8, 2.6, 2.1, 1.8], [2.6, 2.8, 2.6, 2.1, 1.8])])
    if kind != "none": g = unary_union([g, hand_geom(wr, ha, kind, th)])
    return fillet(g, 0.8), el, wr, add(wr, d2(ha, L["hand"]))


def shoe_geom(an, foot, toe=None):
    """Side view. foot = pitch of the shoe; toe = pitch of the part in front of the ball, for a lifted heel."""
    toe = foot if toe is None else toe; r = 0.6
    fx = d2(foot); up = (-fx[1], fx[0])
    P = lambda x, y: (an[0] + fx[0] * x + up[0] * y, an[1] + fx[1] * x + up[1] * y)
    b = P(BALL, -AY + r); tx = d2(toe); tu = (-tx[1], tx[0])
    Q = lambda x, y: (b[0] + tx[0] * x + tu[0] * y, b[1] + tx[1] * x + tu[1] * y)
    n = TOE - BALL - r
    rear = Polygon([P(-2.4, 2.2), P(-3.2, 0.2), P(HEEL + r, -AY + r), P(BALL, -AY + r), P(BALL + .2, -AY + 2.9), P(4.2, -0.4), P(2.5, 2.0)])
    front = Polygon([Q(-.6, 0), Q(n - .4, 0), Q(n, .7), Q(n - .7, 1.7), Q(1.4, 2.7), Q(-.6, 2.7)])
    return fillet(unary_union([rear, front, Point(add(b, d2((foot + toe) / 2 + 90, .3))).buffer(.3)]).buffer(r, 12), .8)


def shoe_front(an, dx=0.0):
    r = 0.7; P = lambda x, y: (an[0] + x, an[1] + y)
    return Polygon([P(-2.0, 1.8), P(-2.9 + dx * .6, -1.6), P(-3.3 + dx, -AY + r), P(3.3 + dx, -AY + r), P(2.9 + dx * .6, -1.6), P(2.0, 1.8)]).buffer(r, 12)


def shoe_block(an):
    """Front shoe with a flat sole and sides square to a vertical shin."""
    g = box(an[0] - 3.2, 0.0, an[0] + 3.2, 5.7).buffer(0.28, 8)
    return g.intersection(box(an[0] - 8, 0.0, an[0] + 8, 8))


def leg_geom(hp, a1, a2, k1=1.0, k2=1.0, side=True):
    """Bare leg from hip to ankle. Side view adds the calf on the back of the shin."""
    kn = add(hp, d2(a1, L["thigh"] * k1)); an = add(kn, d2(a2, L["shin"] * k2))
    f, k = ([3.7, 3.3, 3.0, 2.7, 2.4, 2.1], [3.7, 4.2, 4.3, 3.4, 2.5, 2.1]) if side else ([3.6, 3.7, 3.7, 3.1, 2.5, 2.2],) * 2
    g = unary_union([capsule(hp, kn, 5.6, 3.75), taper(kn, an, f, k)])
    return fillet(g, 1.2), kn, an


def grounded(x, pitch, toe=None, at="ball"):
    """Ankle position that rests a tilted shoe exactly on the floor, with its ball or heel at x."""
    g = shoe_geom((0, 0), pitch, toe); q = BALL if at == "ball" else HEEL + 1.0
    px = d2(pitch, q)[0] - d2(pitch + 90, AY)[0]
    return (x - px, -g.bounds[1])


def flat(x, bend=1): return dict(to=(x, AY), end=0, bend=bend)


def heel_up(x, a, bend=1): return dict(to=grounded(x, -a, 0), end=-a, toe=0, bend=bend)


def heel_strike(x, a, bend=1): return dict(to=grounded(x, a, None, "heel"), end=a, bend=bend)


def cross_line(p, q, t, r1, r2, g=None, bow=0.0):
    """Line across a limb at fraction t."""
    c = lerp(p, q, t); a = ang(p, q); r = r1 + (r2 - r1) * t + 3
    n = d2(a + 90, r); v = d2(a, bow)
    ln = LineString([(c[0] + n[0] * u + v[0] * (1 - u * u), c[1] + n[1] * u + v[1] * (1 - u * u)) for u in [i / 6 - 1 for i in range(13)]])
    if g is not None: ln = ln.intersection(g)
    if ln.is_empty: return None
    if ln.geom_type != "LineString":
        ln = max(getattr(ln, "geoms", [ln]), key=lambda x: x.length)
        if ln.geom_type != "LineString": return None
    return list(ln.coords)


def turn(a): return (a + 180) % 360 - 180


class Side:
    """Side-view figure facing right. Angles or targets may be given for each limb.

    torso  : direction hip->shoulder; curve bends the spine (+ = rounded back, - = arched)
    arm/arm2, leg/leg2 : near and far limb as (a1, a2[, end]) or dict(to=(x,y), bend, end, toe, hand, th)
    """

    def __init__(self, hip=(0, 51), torso=90, curve=0, neck=None, head=None, arm=(-93, -84), arm2=None,
                 leg=(-90, -90, 0), leg2=None, hair="short", sleeve=0.5, shorts=0.58, shoulder_shift=(0, 0), hand="relaxed", hand2=None, crop=False, neck_len=None, neck_w=None):
        self.p = locals(); del self.p["self"]
        self.hip = hip; self.torso, self.curve = torso, curve
        self.mid = add(add(hip, d2(torso, L["torso"] * 0.5)), d2(torso + 90, curve))
        self.top = add(hip, d2(torso, L["torso"]))
        self.sh = add(add(self.top, d2(torso, -2.5)), shoulder_shift)
        na = neck if neck is not None else torso - curve * 2.0
        self.neck_len = L["neck"] if neck_len is None else neck_len
        self.neck_w = (3.4, 2.8) if neck_w is None else neck_w
        self.neck_top = add(self.top, d2(na, self.neck_len))
        self.head = head if head is not None else na
        self.hair = hair

    def _arm(self, spec, kind):
        if isinstance(spec, dict) and "el" in spec:      # elbow points at the viewer: give elbow and wrist directly
            el, wr = spec["el"], spec["wr"]; g = unary_union([capsule(self.sh, el, 3.5, 2.7), taper(el, wr, [2.7, 2.7, 2.3, 1.9], [2.7, 2.7, 2.3, 1.9]), hand_geom(wr, spec["end"], "flat", spec.get("th", 1))])
            return fillet(g, 0.8), el, wr, add(wr, d2(spec["end"], L["hand"]))
        if isinstance(spec, dict):
            if dist(self.sh, spec["to"]) > L["upper"] + L["fore"] + .4: WARN.append(("arm cannot reach", round(dist(self.sh, spec["to"]), 1), spec))
            a1, a2 = ik(self.sh, spec["to"], L["upper"], L["fore"], spec.get("bend", -1)); r = (a1, a2, spec.get("end"), 1, 1); th = spec.get("th", 1); kind = spec.get("hand", kind)
        else: r = (spec[0], spec[1], spec[2] if len(spec) > 2 else None, *(spec[3:5] if len(spec) > 4 else (1.0, 1.0))); th = 1
        if r[3] == 1 and not -8 <= turn(r[1] - r[0]) <= 155: WARN.append(("elbow bends the wrong way", round(turn(r[1] - r[0])), spec))
        return arm_geom(self.sh, *r, kind=kind, th=th)

    def _leg(self, spec):
        toe = None
        if isinstance(spec, dict):
            if dist(self.hip, spec["to"]) > L["thigh"] + L["shin"] + .15: WARN.append(("leg cannot reach", round(dist(self.hip, spec["to"]), 1), spec))
            a1, a2 = ik(self.hip, spec["to"], L["thigh"], L["shin"], spec.get("bend", 1)); ft = spec.get("end", 0); toe = spec.get("toe")
        else: a1, a2 = spec[0], spec[1]; ft = spec[2] if len(spec) > 2 else 0; toe = spec[3] if len(spec) > 3 else None
        if not -150 <= turn(a2 - a1) <= 3: WARN.append(("knee bends the wrong way", round(turn(a2 - a1)), spec))
        g, kn, an = leg_geom(self.hip, a1, a2)
        return g, kn, an, shoe_geom(an, ft, toe)

    def _draw_arm(self, s, spec, far, kind):
        g, el, wr, tip = self._arm(spec, kind)
        s.poly(g, role="skin", far=far)
        t = self.p["sleeve"]; e = lerp(self.sh, el, t)
        s.poly(capsule(self.sh, e, 4.1, 3.7).difference(half(e, ang(self.sh, el))), role="shirt", far=far)
        if not far: s.poly(Point(add(self.sh, d2(self.torso, 1.2))).buffer(3.6, 24), stroke=False, role="shirt")
        return el, wr, tip

    def _draw_leg(self, s, spec, far):
        g, kn, an, shoe = self._leg(spec)
        s.poly(g, role="skin", far=far)
        s.poly(shoe, fill="#000", w=.7, role="shoe", far=far)
        e = lerp(self.hip, kn, self.p["shorts"])
        s.poly(capsule(self.hip, e, 6.2, 4.9).difference(half(e, ang(self.hip, kn))), role="shorts", far=far)
        return kn, an

    def draw(self, s: Scene):
        p = self.p; hip, top = self.hip, self.top
        c = (2 * self.mid[0] - (hip[0] + top[0]) / 2, 2 * self.mid[1] - (hip[1] + top[1]) / 2)
        prof = [6.4, 6.2, 5.7, 5.6, 6.0, 6.5, 6.7, 6.2, 4.6]
        pts = [((1 - t) ** 2 * hip[0] + 2 * t * (1 - t) * c[0] + t * t * top[0], (1 - t) ** 2 * hip[1] + 2 * t * (1 - t) * c[1] + t * t * top[1]) for t in [i / 8 for i in range(9)]]
        chain = lambda a, b, e=0: unary_union([capsule(pts[i], pts[i + 1], prof[i] + e, prof[i + 1] + e) for i in range(a, b)])
        hem = half(lerp(pts[1], pts[2], .3), ang(pts[1], pts[2]) + 180)
        arm2 = p["arm2"] if p["arm2"] is not None else p["arm"]
        if arm2 != "none": self.el2, self.wr2, self.tip2 = self._draw_arm(s, arm2, True, p["hand2"] or p["hand"])
        if p["leg2"] not in (None, "none"): self.kn2, self.an2 = self._draw_leg(s, p["leg2"], True)
        s.poly(capsule(add(top, d2(self.torso, -3)), add(self.neck_top, d2(self.head, 2.5)), *self.neck_w), role="skin")
        if p["leg"] != "none":
            n0 = len(s.shapes); self.kn, self.an = self._draw_leg(s, p["leg"], False)
            sh = s.shapes.pop(); s.poly(unary_union([sh.geom, chain(0, 2)]), role="shorts")
        else: s.poly(chain(0, 2), role="shorts")
        tee = chain(0, 8, .35).difference(hem)
        collar = half(add(top, d2(self.torso, 2.0)), self.torso)
        s.poly(tee.difference(collar), role="shirt")
        head_side(s, self.neck_top, self.head, self.hair)
        if p["arm"] != "none": self.el, self.wr, self.tip = self._draw_arm(s, p["arm"], False, p["hand"])
        hide_shoulder_caps(s, [
            (self.sh, getattr(self, "el2", None), 4.1, True),
            (self.sh, getattr(self, "el", None), 4.1, False),
        ], p["sleeve"])
        return self


def _edge_lines(geom):
    if geom is None or geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [list(geom.coords)] if len(geom.coords) > 1 else []
    out = []
    for part in getattr(geom, "geoms", []):
        out.extend(_edge_lines(part))
    return out


def _sleeve_edges(sleeve, sh, radius, tee=None):
    """Sleeve outline with the round shoulder cap removed.

    The hem stays drawn even when the sleeve hangs over the shirt. Any other
    part of the sleeve outline that falls inside the torso is dropped, so a
    raised sleeve stops at the shoulder instead of running down inside the shirt.
    """
    edges = sleeve.boundary.difference(Point(sh).buffer(radius + 0.18, 24))
    if tee is None or tee.is_empty or edges.is_empty:
        return edges
    far = max(sleeve.exterior.coords, key=lambda p: (p[0] - sh[0]) ** 2 + (p[1] - sh[1]) ** 2)
    hem = edges.intersection(Point(far).buffer(radius * 0.72, 16))
    outer = edges.difference(tee.buffer(0.08))
    return outer.union(hem)


def hide_shoulder_caps(scene, arms, sleeve=0.5):
    """Join shirt and sleeves into one outline so the round shoulder cap is not drawn.

    arms: iterable of (shoulder, elbow or None, sleeve radius, far).
    """
    scene.shapes = [sh for sh in scene.shapes if not (sh.role == "shirt" and sh.fill == "none") and sh.role != "sleeve"]
    shirts = [sh for sh in scene.shapes if sh.role == "shirt" and sh.geom is not None and not sh.geom.is_empty]
    stroked = [sh for sh in shirts if sh.stroke]
    if not stroked:
        return
    tee = max(stroked, key=lambda sh: sh.geom.area)
    garment = unary_union([sh.geom for sh in shirts])
    if garment.is_empty:
        return
    shoulders = [a[0] for a in arms if a[0] is not None]
    tee_at = scene.shapes.index(tee)
    sleeve_recs = []
    for i, sh in enumerate(scene.shapes):
        if sh.role != "shirt" or not sh.stroke or sh.geom is None or sh is tee:
            continue
        if sh.geom.area >= tee.geom.area * 0.6 or not shoulders:
            continue
        shpt = min(shoulders, key=lambda p: sh.geom.distance(Point(p)))
        radius = next((a[2] for a in arms if a[0] == shpt), 4.1)
        sleeve_recs.append((sh.geom, shpt, radius, i > tee_at))
    sleeves = [rec[0] for rec in sleeve_recs]
    sleeve_union = unary_union(sleeves) if sleeves else None

    def is_arm(sh):
        # A bent arm can be well under 150 square units, and it still has to be
        # clipped. The shoulder joint sits inside the arm, not inside the head.
        return (
            sh.role == "skin" and sh.geom is not None and sh.geom.area > 40
            and any(sh.geom.buffer(0.25).contains(Point(p)) for p in shoulders)
        )

    after = scene.shapes[tee_at + 1:]
    out = []
    for sh in scene.shapes[:tee_at]:
        if sh.role == "shirt" and sh.geom is not None:
            if sh.stroke:
                out.append(Shape(geom=sh.geom, stroke=False, role="shirt", far=sh.far))
            continue
        out.append(sh)
    for geom, shpt, radius, in_front in sleeve_recs:
        if in_front:
            continue
        edges = _sleeve_edges(geom, shpt, radius, tee.geom)
        for ln in _edge_lines(edges):
            out.append(Shape(line=ln, w=1.0, role="sleeve"))
    out.append(Shape(geom=garment, role="shirt", far=tee.far))
    scene.shapes = out
    scene.shapes.append(Shape(geom=garment, fill="none", stroke=True, role="shirt", far=tee.far))
    for sh in after:
        if sh.role == "shirt":
            continue
        if is_arm(sh) and sleeve_union is not None:
            rest = sh.geom.difference(sleeve_union.buffer(0.04))
            if not rest.is_empty:
                # Fill the forearm, but do not stroke the cut where the arm meets
                # the sleeve inside the shirt. That cut is the old shoulder cap.
                scene.poly(rest, fill=sh.fill, stroke=False, role="skin", far=sh.far, ink=sh.ink)
                if sh.stroke:
                    hidden = sleeve_union.boundary.buffer(0.2).intersection(tee.geom.buffer(0.15))
                    for ln in _edge_lines(rest.boundary.difference(hidden)):
                        scene.line(ln, w=sh.w, role="skin", ink=sh.ink)
            continue
        scene.shapes.append(sh)
    for geom, shpt, radius, in_front in sleeve_recs:
        if not in_front:
            continue
        for ln in _edge_lines(_sleeve_edges(geom, shpt, radius, tee.geom)):
            scene.line(ln, w=1.0, role="sleeve")


def half(c, a, r=60):
    """Half plane beyond point c in direction a."""
    n, f = d2(a + 90, r), d2(a, r)
    A, B = add(c, n), add(c, (-n[0], -n[1])); return Polygon([A, B, add(B, f), add(A, f)])


class Front:
    """Front-view figure. x>0 is the viewer's right. Limbs: (a1, a2[, end, k1, k2]) with k = foreshortening."""

    def __init__(self, hip=(0, 51), lean=0, armR=(-80, -86), armL=(-100, -94), legR=(-88, -90), legL=(-92, -90),
                 head=None, headstyle="front", hair="short", twist=1.0, tlen=1.0, sleeve=0.5, shorts=0.58, arms_front=True, leg_over=None, shrug=0, hand="relaxed", thR=1, thL=-1, square_shoes=False):
        self.p = locals(); del self.p["self"]
        self.hip = hip

    def draw(self, s: Scene):
        p = self.p; hx, hy = self.hip; tw = p["twist"]
        a = 90 - p["lean"]; ax = d2(a, 1); nx = d2(a - 90, 1)
        # the spine bends sideways: the pelvis stays put and the chest carries the lean
        base = (hx, hy); waist = add(base, (0, 9)); chest = add(waist, d2(a, L["torso"] * p["tlen"] - 9))
        W = lambda c, u, v, axis=True: (c[0] + (nx[0] if axis else 1) * u + (ax[0] if axis else 0) * v, c[1] + (nx[1] if axis else 0) * u + (ax[1] if axis else 1) * v)
        tee = Polygon([W(base, -8.6, .8, False), W(waist, -6.9, 2), W(chest, -8.8 * tw, -8), W(chest, -10.4 * tw, -2.4), W(chest, -8.4 * tw, 0.4), W(chest, -3.4, 2.0),
                       W(chest, 0, .6), W(chest, 3.4, 2.0), W(chest, 8.4 * tw, 0.4), W(chest, 10.4 * tw, -2.4), W(chest, 8.8 * tw, -8), W(waist, 6.9, 2), W(base, 8.6, .8, False)]).buffer(1.0, 12)
        pelvis = Polygon([W(base, -7.9, 5, False), W(base, -8.6, -2, False), W(base, -4, -7, False), W(base, 4, -7, False), W(base, 8.6, -2, False), W(base, 7.9, 5, False)]).buffer(1.0, 12)
        shr = p["shrug"]
        self.shR = W(chest, 9.3 * tw, -2.6 + shr); self.shL = W(chest, -9.3 * tw, -2.6 + shr)
        self.chest = chest; self.neck_top = neck_top = W(chest, 0, 5.4)
        head = p["head"] if p["head"] is not None else a
        self.hpR = (hx + 4.4, hy); self.hpL = (hx - 4.4, hy)

        def leg(spec, hp, sgn, tag):
            if isinstance(spec, dict):
                if dist(hp, spec["to"]) > L["thigh"] + L["shin"] + .15: WARN.append(("leg cannot reach", spec))
                a1, a2 = ik(hp, spec["to"], L["thigh"], L["shin"], spec.get("bend", 1)); spec = (a1, a2, spec.get("dx"))
            k1 = spec[3] if len(spec) > 3 else 1.0; k2 = spec[4] if len(spec) > 4 else 1.0
            g, kn, an = leg_geom(hp, spec[0], spec[1], k1, k2, side=False)
            dx = spec[2] if len(spec) > 2 and spec[2] is not None else sgn * 1.0
            s.poly(g, role="skin")
            s.poly(shoe_block(an) if p["square_shoes"] else shoe_front(an, dx), fill="#000", w=.7, role="shoe")
            e = lerp(hp, kn, p["shorts"] if k1 > .7 else .8)
            s.poly(capsule(hp, e, 5.2, 4.9).difference(half(e, ang(hp, kn))) if k1 > .7 else capsule(hp, e, 5.7, 5.0), role="shorts")
            return kn, an

        def arm(spec, sh, th, blend):
            kind = p["hand"]
            if isinstance(spec, dict):
                if dist(sh, spec["to"]) > L["upper"] + L["fore"] + .4: WARN.append(("arm cannot reach", spec))
                a1, a2 = ik(sh, spec["to"], L["upper"], L["fore"], spec.get("bend", 1)); kind = spec.get("hand", kind)
                r = (a1, a2, spec.get("end"), 1, 1); th = spec.get("th", th)
            else: r = (spec[0], spec[1], spec[2] if len(spec) > 2 else None, spec[3] if len(spec) > 3 else 1.0, spec[4] if len(spec) > 4 else 1.0)
            g, el, wr, tip = arm_geom(sh, *r, kind=kind, th=th)
            s.poly(g, role="skin"); e = lerp(sh, el, p["sleeve"])
            s.poly(capsule(sh, e, 4.0, 3.7).difference(half(e, ang(sh, el))), role="shirt")
            if blend:
                m = add(sh, (-nx[0] * 1.6 * (1 if sh is self.shR else -1), -nx[1] * 1.6 * (1 if sh is self.shR else -1)))
                s.poly(Point(m).buffer(3.3, 24), stroke=False, role="shirt")
            return el, wr, tip

        def arms(which="LR", blend=True):
            if "R" in which: self.elR, self.wrR, self.tipR = arm(p["armR"], self.shR, p["thR"], blend)
            if "L" in which: self.elL, self.wrL, self.tipL = arm(p["armL"], self.shL, p["thL"], blend)

        front = "LR" if p["arms_front"] is True else p["arms_front"] or ""
        arms("".join(q for q in "LR" if q not in front), False)
        s.poly(capsule(W(chest, 0, -2), add(neck_top, d2(head, 2.2)), 3.1, 2.7), role="skin")
        over = p["leg_over"]
        legs = {"R": (p["legR"], self.hpR, 1), "L": (p["legL"], self.hpL, -1)}; pos = {}
        for t in ("L", "R"):
            if t != over and (isinstance(legs[t][0], dict) or legs[t][0][0] != "none"): pos[t] = leg(*legs[t], t)
        s.poly(pelvis, role="shorts")
        if not over: s.line([(hx, hy - 5), (hx, hy - 12.5)], w=0.8, role="seam")
        # hide the hip joint lines so the shorts read as one garment
        for t in ("L", "R"):
            if t in pos:
                hp, kn = legs[t][1], pos[t][0]; e = lerp(hp, kn, .3); s.poly(capsule(hp, e, 4.7, 4.5), stroke=False, role="shorts")
        if not over: s.line([(hx, hy - 4), (hx, hy - 13)], w=0.8, role="seam")
        if over and legs[over][0][0] != "none": pos[over] = leg(*legs[over], over)
        self.pos = pos
        s.poly(tee, role="shirt")
        hs = p["headstyle"]
        if hs == "front": head_front(s, neck_top, head, p["hair"])
        else:
            t = Scene(); head_side(t, (0, 0), 90, p["hair"])
            for sh in t.shapes:
                sx = -1 if hs == "left" else 1
                if sh.geom is not None:
                    g = affinity.rotate(affinity.scale(sh.geom, sx, 1, origin=(0, 0)), head - 90, origin=(0, 0))
                    s.poly(affinity.translate(g, *neck_top), fill=sh.fill, w=sh.w, stroke=sh.stroke, role=sh.role)
        arms(front)
        hide_shoulder_caps(s, [
            (self.shR, getattr(self, "elR", None), 4.0, False),
            (self.shL, getattr(self, "elL", None), 4.0, False),
        ], p["sleeve"])
        return self


# ---------------------------------------------------------------- props and arrows

def floor(s, x0, x1, y=0):
    s.line([(x0, y), (x1, y)], w=1.0)


def wall(s, x, h=118, side=1):
    s.line([(x, 0), (x, h)], w=1.3)
    for i in range(8):
        y = 6 + i * (h - 14) / 7
        s.line([(x, y), (x + side * 4, y + 5)], w=0.8)


def bar(p, q, w): return LineString([p, q]).buffer(w / 2, cap_style=2, join_style=2)


def chair(s, x, facing=1, depth=21):
    """Wooden chair, side view. x = back edge of the seat; facing=1 means the sitter faces right."""
    X = lambda v: x + facing * v
    s.poly(bar((X(depth - 2.2), SEAT - 2), (X(depth - 1.0), 0), 2.6))
    s.poly(bar((X(0.3), 10), (X(depth - 2.4), 10), 1.8))
    s.poly(Polygon([(X(-3.0), 0), (X(-0.4), 0), (X(1.4), SEAT), (X(-2.4), BACK), (X(-5.0), BACK - .6), (X(-1.4), SEAT)]).buffer(.3))
    s.poly(box(min(X(-1.6), X(depth)), SEAT - 3.0, max(X(-1.6), X(depth)), SEAT).buffer(0.6))
    return (X(-3.6), BACK)


def chair_front(s, x, w=27):
    """Chair seen from the front, drawn before the sitter: back posts and slats, seat, legs."""
    for v in (-1, 1): s.poly(box(x + v * (w / 2 - 1.4) - 1.4, SEAT, x + v * (w / 2 - 1.4) + 1.4, BACK).buffer(.3))
    for y in (BACK - 6.5, BACK - 14): s.poly(box(x - w / 2 + 2.8, y, x + w / 2 - 2.8, y + 4).buffer(.2))
    for v in (-1, 1): s.poly(box(x + v * (w / 2 - 1.4) - 1.4, 0, x + v * (w / 2 - 1.4) + 1.4, SEAT - 2))
    s.poly(box(x - w / 2, SEAT - 3.2, x + w / 2, SEAT).buffer(0.6))


COUNTER = 53.0
TABLE = 42.0   # dining-table height, lower than a kitchen counter


def counter(s, x, depth=30):
    """End view of a kitchen counter: worktop, cabinet with a toe kick, tap and sink bowl line."""
    h = COUNTER
    s.poly(Polygon([(x + 2.6, 4.5), (x + 5.4, 4.5), (x + 5.4, 0), (x + depth, 0), (x + depth, h - 3), (x + 2.6, h - 3)]))
    s.poly(box(x + 6.2, 9, x + depth - 4, h - 16).buffer(.4), w=.8)
    s.poly(box(x + 6.2, h - 13, x + depth - 4, h - 6.4).buffer(.4), w=.8)
    s.line([(x + 13, h - 9.6), (x + depth - 11, h - 9.6)], w=1.1)
    s.line([(x + 9.2, 25), (x + 9.2, 32)], w=1.1)
    s.poly(box(x, h - 3, x + depth, h).buffer(.5))
    tap = LineString([(x + 23, h), (x + 23, h + 11)] + [(x + 19 + 4 * math.cos(math.radians(t)), h + 11 + 4 * math.sin(math.radians(t))) for t in range(0, 181, 20)] + [(x + 15, h + 8)])
    s.poly(tap.buffer(1.0, cap_style=2))


def table(s, x, depth=38):
    """Side view of a sturdy table: a flat top and two legs. No cabinet, sink or tap."""
    h = TABLE
    s.poly(box(x, h - 3.4, x + depth, h).buffer(.45))
    s.poly(box(x + 2.4, 0, x + 5.6, h - 3.4).buffer(.3))
    s.poly(box(x + depth - 5.6, 0, x + depth - 2.4, h - 3.4).buffer(.3))
    s.line([(x + 5.6, 8), (x + depth - 5.6, 8)], w=0.9)


def tree(s, x, h=138, k=1.0):
    """A grown tree: about 1.4 times the height of the person beside it."""
    trunk = soft([(x - 7.5, 0), (x - 4.6, 6), (x - 3.9, 30), (x - 4.6, 56), (x - 15, 78), (x - 12, 80), (x - 2, 66), (x - 1, 88), (x + 1.4, 88), (x + 2.2, 64), (x + 13, 79), (x + 15.5, 76), (x + 4.6, 54), (x + 4.0, 30), (x + 5.2, 6), (x + 8.5, 0)], 6, .34).intersection(box(x - 60, 0, x + 60, 200))
    rnd = [(-19, 78, 12), (-26, 92, 12.5), (-19, 108, 13), (-6, 120, 13.5), (9, 121, 13), (21, 109, 13), (27, 94, 12.5), (20, 79, 12), (6, 78, 11), (-7, 79, 11), (0, 100, 24)]
    f = (h - 60) / 74.5
    crown = unary_union([Point(x + a * k, 60 + (b - 60) * f).buffer(r * k, 32) for a, b, r in rnd])
    s.poly(trunk)
    s.line([(x - 1.4, 12), (x - 1.0, 30)], w=.8); s.line([(x + 1.4, 24), (x + 1.2, 44)], w=.8)
    s.poly(crown)
    for a, b in ((-15, 96), (-3, 108), (12, 100), (3, 90), (-19, 84), (17, 86)):
        cx, cy = x + a * k, 60 + (b - 60) * f
        s.line([(cx - 3.4, cy + .8), (cx - 1.7, cy - 1.0), (cx, cy - 1.6), (cx + 1.7, cy - 1.0), (cx + 3.4, cy + .8)], w=.8)


def bush(s, x, r=9):
    s.poly(unary_union([Point(x + a * r, b * r).buffer(c * r, 24) for a, b, c in ((-.9, .45, .55), (-.2, .8, .75), (.7, .5, .6))]).intersection(box(x - 40, 0, x + 40, 60)))


def cloud(s, x, y, r=5):
    s.poly(unary_union([Point(x + a * r, y + b * r).buffer(c * r, 24) for a, b, c in ((-1.3, 0, .8), (-.3, .6, 1), (.9, .25, .85), (1.8, -.1, .6))] + [box(x - 1.3 * r, y - .8 * r, x + 1.8 * r, y)]).intersection(box(x - 40, y - .7 * r, x + 40, y + 60)), w=.9)


def arrow(s, pts, head=3.6, w=1.35, double=False):
    """Smooth arrow through control points (2 = straight, 3 = quadratic)."""
    if len(pts) == 3:
        a, b, c = pts
        P = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in [i / 24 for i in range(25)]]
    else:
        P = list(pts)

    def tip(end, prev):
        an = ang(prev, end)
        b = add(end, d2(an, -head * 1.25))
        n = d2(an + 90, head * 0.62)
        s.poly(Polygon([end, add(b, n), add(b, (-n[0], -n[1]))]), fill="#000", w=0.5)
        return b
    e = tip(P[-1], P[-3] if len(P) > 4 else P[0])
    body = P[:-1] if len(P) > 4 else [P[0]]
    body = [q for q in body if dist(q, P[-1]) > head * 1.2] + [e]
    if double:
        b0 = tip(P[0], P[3] if len(P) > 4 else P[-1])
        body = [b0] + [q for q in body if dist(q, P[0]) > head * 1.2]
    s.line(body, w=w)


def arc_arrow(s, c, r, a0, a1, ry=None, head=3.6, w=1.35):
    ry = ry or r
    n = 30
    P = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    arrow(s, P, head, w)


# ---------------------------------------------------------------- SVG output

def _path(g):
    out = []
    polys = g.geoms if isinstance(g, MultiPolygon) or g.geom_type == "GeometryCollection" else [g]
    for pg in polys:
        if pg.geom_type != "Polygon": continue
        for ring in [pg.exterior] + list(pg.interiors):
            c = list(ring.simplify(0.03).coords)
            out.append("M" + "L".join(f"{x:.2f} {-y:.2f}" for x, y in c[:-1]) + "Z")
    return "".join(out)


def to_svg_group(s: Scene, k: float, tx: float, ty: float):
    """k = points per unit; strokes are emitted in units so that they print at STROKE points."""
    out = [f'<g transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})" stroke="#000" stroke-linecap="round" stroke-linejoin="round">']
    for sh in s.shapes:
        w = max(STROKE * sh.w, 1.0) / k
        col = "" if sh.ink == "#000" else f' stroke="{sh.ink}"'
        if sh.geom is not None:
            out.append(f'<path d="{_path(sh.geom)}" fill="{sh.fill}"' + (f' stroke-width="{w:.3f}"{col}/>' if sh.stroke else ' stroke="none"/>'))
        else:
            pts = "L".join(f"{x:.2f} {-y:.2f}" for x, y in sh.line)
            dash = f' stroke-dasharray="{w * 0.1:.2f} {w * 3:.2f}"' if sh.dash else ""
            out.append(f'<path d="M{pts}" fill="none" stroke-width="{w:.3f}"{dash}{col}/>')
    out.append("</g>")
    return "".join(out)


def strip_svg(scenes, width=351.0, height=150.0, gap=6.0, frame=None, clip=None):
    """Three panels at one shared scale. frame=(x0,y0,x1,y1) in units, or None to fit all scenes."""
    if frame is None:
        bs = [s.bounds() for s in scenes]
        hw = max((b[2] - b[0]) for b in bs)
        y0 = min(b[1] for b in bs); y1 = max(b[3] for b in bs)
        frames = [((b[0] + b[2]) / 2 - hw / 2, y0, (b[0] + b[2]) / 2 + hw / 2, y1) for b in bs]
    elif isinstance(frame, list):
        frames = frame
    else:
        frames = [frame] * len(scenes)
    n = len(scenes)
    pw = (width - gap * (n - 1)) / n
    top = 17.0
    fw = frames[0][2] - frames[0][0]; fh = frames[0][3] - frames[0][1]
    k = min((pw - 4) / fw, (height - top - 4) / fh, 2.3)
    height = min(height, max(top + fh * k + 5, 62))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" width="{width:g}pt" height="{height:g}pt">']
    for i, (s, f) in enumerate(zip(scenes, frames)):
        x = i * (pw + gap)
        cx = (f[0] + f[2]) / 2
        g = to_svg_group(s, k, x + pw / 2 - cx * k, height - 3 + f[1] * k)
        out.append(f'<clipPath id="{clip}{i}"><rect x="{x:.1f}" y="0" width="{pw:.1f}" height="{height - 3:.1f}"/></clipPath><g clip-path="url(#{clip}{i})">{g}</g>' if clip else g)
        out.append(f'<circle cx="{x + 9:.1f}" cy="9.5" r="8.2" fill="#000"/><text x="{x + 9:.1f}" y="13.3" font-family="Nunito Sans" font-weight="800" font-size="11" fill="#fff" text-anchor="middle">{i + 1}</text>')
        if i:
            out.append(f'<path d="M{x - gap / 2:.1f} 22V{height - 6:.1f}" stroke="#000" stroke-width="1" stroke-dasharray="1 4" stroke-linecap="round" fill="none"/>')
    out.append("</svg>")
    return "".join(out), k
