"""Color version of the figure rig, used on the cover only. Poses are drawn by the same code as the inside of the book."""
from rig import *
from rig import _path
from moves import HY, SH, flat, heel_strike, heel_up, march, stand, walk

INK, CORAL, CREAM, TEAL, WHITE = "#1d1b1a", "#f2603f", "#fbf1df", "#0e5555", "#ffffff"


def paint(s, skin="#c98a63", dark="#a86d49", shirt=CREAM, shirt2="#e6d7bd", shorts=TEAL, shorts2="#0a3f3f", shoe=INK, hairc=INK, prop=INK, phone=INK, screen="#f4e2b8", line=1.15, k=1.0, ink=INK):
    """SVG for a scene in rig units, y down. Shapes are colored by their role; the far side is a shade darker."""
    near = dict(skin=skin, shirt=shirt, shorts=shorts, shoe=shoe, hair=hairc, eye=ink, phone=phone, screen=screen); far = {**near, "skin": dark, "shirt": shirt2, "shorts": shorts2}; out = []
    for sh in s.shapes:
        if sh.geom is not None:
            f = "none" if sh.fill == "none" else (far if sh.far else near).get(sh.role, prop); st = f'stroke="{ink}" stroke-width="{line / k:.3f}" stroke-linejoin="round"' if sh.stroke else 'stroke="none"'
            out.append(f'<path d="{_path(sh.geom)}" fill="{f}" {st}/>')
        else: out.append(f'<path d="M{"L".join(f"{x:.2f} {-y:.2f}" for x, y in sh.line)}" fill="none" stroke="{sh.ink if sh.ink != "#000" else ink}" stroke-width="{line * sh.w / k:.3f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def rrect(w, h, r):
    return box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, 12)


def hold_edge(s, wr, direction, thumb, reach):
    """A hand closed on the side edge of a phone."""
    P = lambda x, y: add(wr, add(d2(direction, x), d2(direction + 90, y * thumb)))
    palm = smooth(unary_union([
        capsule(P(0.0, 0.0), P(1.4, 0.0), 1.4, 1.6),
        capsule(P(1.2, 0.0), P(reach, -0.1), 1.5, 0.9),
        capsule(P(0.6, 0.9), P(2.0, 1.25), 0.58, 0.46),
    ]), 0.18)
    s.poly(palm, role="skin")


def scrolling(hair="bun"):
    """Seated in profile, looking down at a phone seen from the side."""
    s = Scene(); chair(s, -9)
    fig = Side(hip=(0, SH), torso=74, curve=1.3, neck=48, head=28, leg=flat(19.5), leg2=flat(22),
               arm=dict(to=(21.4, 34.8), bend=-1, end=12, hand="none"),
               arm2=dict(to=(26.6, 36.0), bend=-1, end=172, hand="none"), hair=hair).draw(s)
    hold_edge(s, fig.wr2, 172, -1, 2.9)
    edge = affinity.translate(affinity.rotate(rrect(1.25, 10.8, 0.56), -35, origin=(0, 0)), 24.8, 38.0)
    s.poly(edge, stroke=False, role="phone")
    hold_edge(s, fig.wr, 12, 1, 3.8)
    return s


def spaced(scenes, left, right, k):
    """Origins that leave the same gap between each figure, from the left edge to the right edge."""
    bounds = [sc.bounds() for sc in scenes]
    widths = [(b[2] - b[0]) * k for b in bounds]
    gap = (right - left - sum(widths)) / (len(scenes) - 1)
    xs, cursor = [], left
    for b, w in zip(bounds, widths):
        xs.append(cursor - b[0] * k)
        cursor += w + gap
    return xs


def rising(hair="bob"):
    s = Scene(); chair(s, -9); Side(hip=(1.5, 37), torso=54, neck=62, head=76, leg=flat(15.5), leg2=flat(18), arm=(-8, 2), hair=hair).draw(s); return s


def reaching(hair="short"):
    s = Scene(); Side(hip=(0, HY), torso=91, neck=92, head=98, arm=(84, 88), arm2=(76, 84), hair=hair, **stand()).draw(s); return s


def walking(hair="curly"):
    s = Scene(); walk(s, 0, 16, 87, 32, 50, hair); return s
