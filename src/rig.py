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

L = dict(upper=16.5, fore=14.5, hand=5.5, thigh=24, shin=23, foot=11.5, neck=5.5, torso=29)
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


@dataclass
class Scene:
    shapes: list = field(default_factory=list)

    def poly(self, g, fill="#fff", stroke=True, w=1.0):
        self.shapes.append(Shape(geom=g, fill=fill, stroke=stroke, w=w))

    def line(self, pts, w=1.0, dash=""):
        self.shapes.append(Shape(line=pts, w=w, dash=dash))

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

def head_side(s, base, tilt, hair, k=1.0):
    """Profile head facing right. base = top of the neck, tilt = head direction (90 upright)."""
    rot = tilt - 90
    c = (1.0, 6.6)
    skull = affinity.scale(Point(c).buffer(1, 48), 6.0, 6.9)
    nose = Polygon([(6.3, 8.0), (8.6, 5.3), (6.0, 4.6)]).buffer(0.5, 8)
    chin = capsule((2.0, 1.6), (4.6, 1.4), 1.5, 1.3)
    face = fillet(unary_union([skull, nose, chin]), 1.4)

    def tf(g):
        g = affinity.scale(g, k, k, origin=(0, 0))
        g = affinity.rotate(g, rot, origin=(0, 0))
        return affinity.translate(g, *base)

    big = affinity.scale(Point(c).buffer(1, 48), 6.9, 7.7)
    back = Polygon([(-20, -20), (-0.6, -20), (-0.2, 5.0), (1.3, 7.6), (3.6, 10.0), (6.2, 11.2), (20, 14), (20, 40), (-20, 40)])
    h = None
    if hair == "short":
        h = big.intersection(back).intersection(box(-20, 3.6, 20, 40))
    elif hair == "bun":
        h = unary_union([big.intersection(back).intersection(box(-20, 3.8, 20, 40)), Point(-5.8, 12.4).buffer(3.1, 24)])
    elif hair == "pony":
        tail = Polygon([(-4.5, 11), (-9.0, 9.6), (-11.2, 4.0), (-10.0, -2.0), (-8.6, 2.4), (-5.4, 6.4)]).buffer(0.9, 12)
        h = unary_union([big.intersection(back).intersection(box(-20, 3.8, 20, 40)), tail])
    elif hair == "bob":
        h = unary_union([big.intersection(back), Polygon([(-5.8, 7), (-6.9, -0.6), (-0.4, -1.4), (-0.2, 6)]).buffer(0.8, 12)])
    elif hair == "curly":
        blobs = [Point(x, y).buffer(r, 20) for x, y, r in [(-5, 5, 2.9), (-6, 8.8, 3), (-4.2, 12.2, 3.1), (-0.4, 14, 3.1), (3.6, 13.6, 2.7), (6, 11.8, 2.0)]]
        h = unary_union(blobs + [big.intersection(back).intersection(box(-20, 3.8, 20, 40))])
    s.poly(tf(face))
    if h is not None:
        s.poly(tf(h), fill="#000", w=0.8)
    if hair == "bald":
        ear = [(-1.2 + 1.5 * math.cos(t), 6.0 + 1.9 * math.sin(t)) for t in [math.radians(a) for a in range(-150, 111, 20)]]
        s.line([tuple(affinity.translate(affinity.rotate(affinity.scale(Point(p), k, k, origin=(0, 0)), rot, origin=(0, 0)), *base).coords[0]) for p in ear], w=0.9)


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
        behind = Polygon([(-6.4, 9), (-7.4, -0.4), (7.4, -0.4), (6.4, 9)]).buffer(0.8, 12)
    elif hair == "pony":
        behind = Polygon([(4, 10), (8.6, 8.4), (9.6, 0.5), (7.4, 0.0), (6, 6)]).buffer(0.8, 12)
    elif hair == "curly":
        parts += [Point(x, y).buffer(r, 20) for x, y, r in [(-6, 7.4, 2.5), (-6, 10.8, 2.9), (-3.4, 13.8, 3), (0.4, 14.8, 3), (4, 13.4, 3), (6.2, 10.6, 2.9), (6, 7.4, 2.5)]]
    if behind is not None:
        s.poly(tf(behind), fill="#000", w=0.8)
    s.poly(tf(unary_union([face, ears])))
    if hair != "bald":
        s.poly(tf(unary_union(parts)), fill="#000", w=0.8)


# ---------------------------------------------------------------- limbs

def arm_geom(sh, a1, a2, hand, k1=1.0, k2=1.0, scale=1.0):
    el = add(sh, d2(a1, L["upper"] * k1))
    wr = add(el, d2(a2, L["fore"] * k2))
    ha = a2 if hand is None else hand
    tip = add(wr, d2(ha, L["hand"] - 1.6))
    g = unary_union([capsule(sh, el, 3.5, 2.7), capsule(el, wr, 2.7, 1.9), capsule(wr, tip, 2.1, 1.7)])
    return fillet(g, 1.2), el, wr, tip


def leg_geom(hp, a1, a2, foot, k1=1.0, k2=1.0, side=True, front_dir=0):
    kn = add(hp, d2(a1, L["thigh"] * k1))
    an = add(kn, d2(a2, L["shin"] * k2))
    parts = [capsule(hp, kn, 5.4, 3.9), capsule(kn, an, 3.9, 2.4)]
    if side:
        fx = d2(foot, 1); up = (-fx[1], fx[0])
        if up[1] < 0 and abs(fx[0]) > 0.2:
            up = (-up[0], -up[1])
        P = lambda x, y: (an[0] + fx[0] * x + up[0] * y, an[1] + fx[1] * x + up[1] * y)
        shoe = Polygon([P(-3.0, 1.6), P(-3.4, -2.6), P(8.4, -2.6), P(8.6, -1.4), P(5.4, 0.4), P(2.4, 1.8)]).buffer(0.7, 10)
    else:
        P = lambda x, y: (an[0] + x, an[1] + y)
        dx = front_dir
        shoe = Polygon([P(-2.3, 1.5), P(-3.0 + dx, -3.6), P(3.0 + dx, -3.6), P(2.3, 1.5)]).buffer(0.9, 10)
    return fillet(unary_union(parts + [shoe]), 1.5), kn, an


def cross_line(p, q, t, r1, r2, g=None, bow=0.0):
    """Hem line across a limb at fraction t."""
    c = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    a = ang(p, q)
    r = r1 + (r2 - r1) * t + 3
    n = d2(a + 90, r); v = d2(a, bow)
    pts = [(c[0] + n[0] * u + v[0] * (1 - u * u), c[1] + n[1] * u + v[1] * (1 - u * u)) for u in [i / 6 - 1 for i in range(13)]]
    ln = LineString(pts)
    if g is not None:
        ln = ln.intersection(g)
    if ln.is_empty:
        return None
    if ln.geom_type != "LineString":
        ln = max(getattr(ln, "geoms", [ln]), key=lambda x: x.length)
        if ln.geom_type != "LineString":
            return None
    return list(ln.coords)


class Side:
    """Side-view figure. Angles or targets may be given for each limb.

    torso  : direction hip->shoulder; curve bends the spine (+ = rounded back, - = arched)
    arm/arm2, leg/leg2 : near and far limb as (a1, a2[, end]) or dict(to=(x,y), bend=±1, end=angle)
    """

    def __init__(self, hip=(0, 50), torso=90, curve=0, neck=None, head=None, arm=(-88, -84), arm2=None,
                 leg=(-90, -90, 0), leg2=None, hair="short", sleeve=0.55, shorts=0.62, bust=False, shoulder_shift=(0, 0), order="normal"):
        self.p = locals(); del self.p["self"]
        self.hip = hip
        self.torso, self.curve = torso, curve
        mid = add(hip, d2(torso, L["torso"] * 0.5))
        n = d2(torso + 90, curve)
        self.mid = add(mid, n)
        self.top = add(hip, d2(torso, L["torso"]))
        self.sh = add(add(self.top, d2(torso, -2.5)), shoulder_shift)
        na = neck if neck is not None else torso - curve * 2.0
        self.neck_top = add(self.top, d2(na, L["neck"]))
        self.head = head if head is not None else na
        self.hair = hair

    def _arm(self, spec):
        if isinstance(spec, dict):
            a1, a2 = ik(self.sh, spec["to"], L["upper"], L["fore"], spec.get("bend", -1))
            return arm_geom(self.sh, a1, a2, spec.get("end"))
        return arm_geom(self.sh, spec[0], spec[1], spec[2] if len(spec) > 2 else None, *(spec[3:5] if len(spec) > 4 else (1.0, 1.0)))

    def _leg(self, spec):
        if isinstance(spec, dict):
            a1, a2 = ik(self.hip, spec["to"], L["thigh"], L["shin"], spec.get("bend", 1))
            return leg_geom(self.hip, a1, a2, spec.get("end", 0))
        return leg_geom(self.hip, spec[0], spec[1], spec[2] if len(spec) > 2 else 0)

    def draw(self, s: Scene):
        p = self.p
        arm2 = p["arm2"] if p["arm2"] is not None else p["arm"]
        leg2 = p["leg2"]
        # spine as a chain of discs along a quadratic curve
        c = (2 * self.mid[0] - (self.hip[0] + self.top[0]) / 2, 2 * self.mid[1] - (self.hip[1] + self.top[1]) / 2)
        discs = []
        prof = [6.3, 6.1, 5.6, 5.5, 5.9, 6.4, 6.6, 6.2, 5.0]
        for i, r in enumerate(prof):
            t = i / (len(prof) - 1)
            x = (1 - t) ** 2 * self.hip[0] + 2 * t * (1 - t) * c[0] + t * t * self.top[0]
            y = (1 - t) ** 2 * self.hip[1] + 2 * t * (1 - t) * c[1] + t * t * self.top[1]
            discs.append(((x, y), r))
        torso = unary_union([capsule(discs[i][0], discs[i + 1][0], discs[i][1], discs[i + 1][1]) for i in range(len(discs) - 1)])
        torso = torso.intersection(LineString([d[0] for d in discs]).buffer(30, cap_style=1))
        neck = capsule(add(self.top, d2(self.torso, -3)), add(self.neck_top, d2(self.head, 2.5)), 3.4, 2.7)
        if arm2 != "none":
            g, el, wr, tip = self._arm(arm2)
            s.poly(g)
            cl = cross_line(self.sh, el, p["sleeve"], 3.5, 2.7, g)
            if cl: s.line(cl, w=0.8)
            self.wr2 = wr; self.tip2 = tip
        if leg2 is not None and leg2 != "none":
            g, kn, an = self._leg(leg2)
            s.poly(g)
            cl = cross_line(self.hip, kn, p["shorts"], 5.4, 3.9, g)
            if cl: s.line(cl, w=0.8)
            self.kn2, self.an2 = kn, an
        parts = [torso, neck]
        kn = None
        if p["leg"] != "none":
            lg, kn, an = self._leg(p["leg"])
            parts.append(lg); self.kn, self.an = kn, an
        body = fillet(unary_union(parts), 1.6)
        if p["order"] == "arm_behind":
            pass
        s.poly(body)
        if kn is not None:
            cl = cross_line(self.hip, kn, p["shorts"], 5.4, 3.9, lg)
            if cl: s.line(cl, w=0.8)
        w0, w1 = discs[1][0], discs[2][0]
        cl = cross_line(w0, w1, 0.6, 7, 7, torso)
        if cl: s.line(cl, w=0.8)
        head_side(s, self.neck_top, self.head, self.hair)
        if p["arm"] != "none":
            g, el, wr, tip = self._arm(p["arm"])
            s.poly(g)
            cl = cross_line(self.sh, el, p["sleeve"], 3.5, 2.7, g)
            if cl: s.line(cl, w=0.8)
            self.el, self.wr, self.tip = el, wr, tip
        return self


class Front:
    """Front-view figure. x>0 is the viewer's right. Limbs: (a1, a2[, end, k1, k2]) with k = foreshortening."""

    def __init__(self, hip=(0, 50), lean=0, armR=(-80, -86), armL=(-100, -94), legR=(-88, -90), legL=(-92, -90),
                 head=None, headstyle="front", hair="short", twist=1.0, tlen=1.0, sleeve=0.55, shorts=0.62, arms_front=True, leg_over=None, shift=0, shrug=0):
        self.p = locals(); del self.p["self"]
        self.hip = hip

    def draw(self, s: Scene):
        p = self.p; hx, hy = self.hip; tw = p["twist"]
        a = 90 - p["lean"]
        ax = d2(a, 1); nx = d2(a - 90, 1)
        # the spine bends sideways: the pelvis stays put and the chest carries the lean
        base = (hx, hy)
        waist = add(base, (0, 9))
        chest = add(waist, d2(a, L["torso"] * p["tlen"] - 9))
        W = lambda c, u, v, axis=True: (c[0] + (nx[0] if axis else 1) * u + (ax[0] if axis else 0) * v, c[1] + (nx[1] if axis else 0) * u + (ax[1] if axis else 1) * v)
        torso = Polygon([W(base, -8.2, -3, False), W(base, -8.4, 3, False), W(waist, -6.7, 2), W(chest, -9.0 * tw, -8), W(chest, -10.6 * tw, -2.4), W(chest, -8.8 * tw, 0.2),
                         W(chest, -3.0, 1.8), W(chest, 3.0, 1.8), W(chest, 8.8 * tw, 0.2), W(chest, 10.6 * tw, -2.4), W(chest, 9.0 * tw, -8), W(waist, 6.7, 2), W(base, 8.4, 3, False), W(base, 8.2, -3, False)])
        torso = torso.buffer(1.0, 12)
        shr = p["shrug"]
        self.shR = W(chest, 9.2 * tw, -2.4 + shr); self.shL = W(chest, -9.2 * tw, -2.4 + shr)
        neck_top = W(chest, 0, 5.4)
        self.neck_top = neck_top
        head = p["head"] if p["head"] is not None else a
        neck = capsule(W(chest, 0, -2), add(neck_top, d2(head, 2.2)), 3.0, 2.6)
        self.hpR = (hx + 4.7, hy); self.hpL = (hx - 4.7, hy)

        def leg(spec, hp, sgn):
            k1 = spec[3] if len(spec) > 3 else 1.0; k2 = spec[4] if len(spec) > 4 else 1.0
            if len(spec) > 2 and isinstance(spec[2], str):
                return leg_geom(hp, spec[0], spec[1], float(spec[2]), k1, k2, side=True)
            fd = spec[2] if len(spec) > 2 and spec[2] is not None else sgn * 0.8
            return leg_geom(hp, spec[0], spec[1], 0, k1, k2, side=False, front_dir=fd)

        def arm(spec, sh):
            if isinstance(spec, dict):
                a1, a2 = ik(sh, spec["to"], L["upper"], L["fore"], spec.get("bend", 1))
                return arm_geom(sh, a1, a2, spec.get("end"))
            return arm_geom(sh, spec[0], spec[1], spec[2] if len(spec) > 2 else None, spec[3] if len(spec) > 3 else 1.0, spec[4] if len(spec) > 4 else 1.0)

        over = p["leg_over"]
        gR, knR, anR = leg(p["legR"], self.hpR, 1)
        gL, knL, anL = leg(p["legL"], self.hpL, -1)
        self.knR, self.knL, self.anR, self.anL = knR, knL, anR, anL
        body_parts = [torso, neck]
        if over != "R": body_parts.append(gR)
        if over != "L": body_parts.append(gL)
        aR = arm(p["armR"], self.shR); aL = arm(p["armL"], self.shL)
        self.wrR, self.wrL, self.tipR, self.tipL, self.elR, self.elL = aR[2], aL[2], aR[3], aL[3], aR[1], aL[1]

        def draw_arms():
            for (g, el, wr, tip), sh in ((aR, self.shR), (aL, self.shL)):
                s.poly(g)
                cl = cross_line(sh, el, p["sleeve"], 3.5, 2.7, g)
                if cl: s.line(cl, w=0.8)

        if not p["arms_front"]:
            draw_arms()
        s.poly(fillet(unary_union(body_parts), 1.0))
        for hp, kn, g, tag in ((self.hpR, knR, gR, "R"), (self.hpL, knL, gL, "L")):
            if over == tag: continue
            cl = cross_line(hp, kn, p["shorts"], 5.4, 3.9, g)
            if cl: s.line(cl, w=0.8)
        # seam where the thighs touch, and the shirt hem
        if not over:
            s.line([(hx, hy + 1.5), (hx, hy - 13)], w=0.8)
        s.line([W(base, -9.0, 4.2, False), W(base, 0, 3.4, False), W(base, 9.0, 4.2, False)], w=0.8)
        if over:
            g, hp, kn = (gR, self.hpR, knR) if over == "R" else (gL, self.hpL, knL)
            s.poly(g)
            cl = cross_line(hp, kn, p["shorts"], 5.4, 3.9, g)
            if cl and p.get("over_hem", True) and (p["legR"] if over == "R" else p["legL"])[3] > 0.6: s.line(cl, w=0.8)
        hs = p["headstyle"]
        if hs == "front":
            head_front(s, neck_top, head, p["hair"])
        else:
            t = Scene(); head_side(t, (0, 0), 90, p["hair"])
            for sh in t.shapes:
                sx = -1 if hs == "left" else 1
                if sh.geom is not None:
                    g = affinity.rotate(affinity.scale(sh.geom, sx, 1, origin=(0, 0)), head - 90, origin=(0, 0))
                    s.poly(affinity.translate(g, *neck_top), fill=sh.fill, w=sh.w)
        if p["arms_front"]:
            draw_arms()
        return self


# ---------------------------------------------------------------- props and arrows

def floor(s, x0, x1, y=0):
    s.line([(x0, y), (x1, y)], w=1.0)


def wall(s, x, h=118, side=1):
    s.line([(x, 0), (x, h)], w=1.3)
    for i in range(8):
        y = 6 + i * (h - 14) / 7
        s.line([(x, y), (x + side * 4, y + 5)], w=0.8)


def chair(s, x, seat=21, back=24, facing=1, depth=19):
    """Side view. x = the back edge of the seat; facing=1 means the sitter faces right."""
    f = facing
    X = lambda v: x + f * v
    s.poly(Polygon([(X(0), seat), (X(depth), seat), (X(depth), seat - 2.6), (X(0), seat - 2.6)]).buffer(0.4))
    s.line([(X(1.2), seat - 3), (X(-1.2), 0)], w=1.2)
    s.line([(X(depth - 1.2), seat - 3), (X(depth + 0.6), 0)], w=1.2)
    s.poly(Polygon([(X(-0.4), seat), (X(-3.2), seat + back), (X(-0.8), seat + back + 0.4), (X(2.0), seat)]).buffer(0.4))
    return (X(-2.0), seat + back)


def chair_front(s, x, seat=21, back=24, w=22):
    s.poly(box(x - w / 2, seat - 2, x + w / 2, seat + back).buffer(1.0))
    s.line([(x - w / 2 + 1, seat - 2), (x - w / 2 - 0.5, 0)], w=1.2)
    s.line([(x + w / 2 - 1, seat - 2), (x + w / 2 + 0.5, 0)], w=1.2)


def seat_front(s, x, seat=21, w=24):
    s.poly(box(x - w / 2, seat - 2.6, x + w / 2, seat).buffer(0.6))


def counter(s, x, h=48, depth=22):
    s.poly(box(x, h - 3.2, x + depth, h).buffer(0.4))
    s.line([(x + 3, h - 3.5), (x + 3, 0)], w=1.2)
    s.line([(x + 3, h - 12), (x + depth, h - 12)], w=0.8)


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
        if sh.geom is not None:
            out.append(f'<path d="{_path(sh.geom)}" fill="{sh.fill}" stroke-width="{w:.3f}"/>')
        else:
            pts = "L".join(f"{x:.2f} {-y:.2f}" for x, y in sh.line)
            dash = f' stroke-dasharray="{w * 0.1:.2f} {w * 3:.2f}"' if sh.dash else ""
            out.append(f'<path d="M{pts}" fill="none" stroke-width="{w:.3f}"{dash}/>')
    out.append("</g>")
    return "".join(out)


def strip_svg(scenes, width=351.0, height=150.0, gap=6.0, frame=None, labels=None):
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
    k = min((pw - 4) / fw, (height - top - 4) / fh, 1.75)
    height = min(height, max(top + fh * k + 5, 62))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" width="{width:g}pt" height="{height:g}pt">']
    for i, (s, f) in enumerate(zip(scenes, frames)):
        x = i * (pw + gap)
        cx = (f[0] + f[2]) / 2
        out.append(to_svg_group(s, k, x + pw / 2 - cx * k, height - 3 + f[1] * k))
        out.append(f'<circle cx="{x + 9:.1f}" cy="9.5" r="8.2" fill="#000"/><text x="{x + 9:.1f}" y="13.3" font-family="Nunito Sans" font-weight="800" font-size="11" fill="#fff" text-anchor="middle">{i + 1}</text>')
        if i:
            out.append(f'<path d="M{x - gap / 2:.1f} 22V{height - 6:.1f}" stroke="#000" stroke-width="1" stroke-dasharray="1 4" stroke-linecap="round" fill="none"/>')
    out.append("</svg>")
    return "".join(out), k
