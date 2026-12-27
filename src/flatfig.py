"""Flat-color version of the figure rig, used on the cover only."""
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from rig import L, Side, Front, Scene, _path, add, arm_geom, capsule, d2, fillet, head_side, leg_geom, ang, dist

INK, CORAL, CREAM, TEAL, WHITE = "#1d1b1a", "#f2603f", "#fbf1df", "#0e5555", "#ffffff"


def part(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def path(g, fill, extra=""): return f'<path d="{_path(g)}" fill="{fill}" {extra}/>'


def side(skin="#c98a63", dark="#a86d49", shirt=CREAM, shirt2="#e6d7bd", shorts=TEAL, shorts2="#0a3f3f", shoe=INK, hairc=INK, **k):
    """Returns SVG for one side-view figure in rig units, y down."""
    f = Side(**k); f.draw(Scene()); p = f.p; out = []
    c = (2 * f.mid[0] - (f.hip[0] + f.top[0]) / 2, 2 * f.mid[1] - (f.hip[1] + f.top[1]) / 2)
    pts = [((1 - t) ** 2 * f.hip[0] + 2 * t * (1 - t) * c[0] + t * t * f.top[0], (1 - t) ** 2 * f.hip[1] + 2 * t * (1 - t) * c[1] + t * t * f.top[1]) for t in [i / 8 for i in range(9)]]
    prof = [6.3, 6.1, 5.8, 5.8, 6.1, 6.5, 6.6, 6.2, 5.0]
    chain = lambda a, b, e=0: unary_union([capsule(pts[i], pts[i + 1], prof[i] + e, prof[i + 1] + e) for i in range(a, b)])
    tee = chain(1, 8, .3); tee = tee.buffer(0)

    def leg(spec, sk, sh, so):
        if isinstance(spec, dict):
            from rig import ik
            a1, a2 = ik(f.hip, spec["to"], L["thigh"], L["shin"], spec.get("bend", 1)); ft = spec.get("end", 0)
        else: a1, a2, ft = spec[0], spec[1], spec[2] if len(spec) > 2 else 0
        g, kn, an = leg_geom(f.hip, a1, a2, ft); r = path(g, sk)
        fx = d2(ft, 1); up = (-fx[1], fx[0])
        if up[1] < 0 and abs(fx[0]) > .2: up = (-up[0], -up[1])
        P = lambda x, y: (an[0] + fx[0] * x + up[0] * y, an[1] + fx[1] * x + up[1] * y)
        from shapely.geometry import Polygon
        r += path(Polygon([P(-3.2, 2.6), P(-3.8, -2.9), P(9.6, -2.9), P(9.8, -1.2), P(6, .8), P(2.8, 2.8)]).buffer(.8), so)
        return r + path(capsule(f.hip, part(f.hip, kn, .62), 6.2, 5.6), sh)

    def arm(spec, sk, sl):
        g, el, wr, tip = f._arm(spec); return path(g, sk) + path(capsule(f.sh, part(f.sh, el, .6), 4.5, 4.1), sl)
    if p["arm2"] not in ("none",): out.append(arm(p["arm2"] or p["arm"], dark, shirt2))
    if p["leg2"]: out.append(leg(p["leg2"], dark, shorts2, shoe))
    out.append(path(capsule(add(f.top, d2(f.torso, -3)), add(f.neck_top, d2(f.head, 2.5)), 3.4, 2.7), skin))
    out.append(leg(p["leg"], skin, shorts, shoe))
    out.append(path(chain(0, 2), shorts)); out.append(path(tee, shirt))
    s = Scene(); head_side(s, f.neck_top, f.head, f.hair)
    out.append(path(s.shapes[0].geom, skin))
    if len(s.shapes) > 1 and s.shapes[1].geom is not None: out.append(path(s.shapes[1].geom, hairc))
    if p["arm"] != "none": out.append(arm(p["arm"], skin, shirt2 if p["arm"] and False else shirt))
    return "".join(out)
