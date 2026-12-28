"""Color version of the figure rig, used on the cover only. Poses are drawn by the same code as the inside of the book."""
import math
from rig import *
from rig import _path
from moves import HY, SH, flat, heel_strike, heel_up, march, stand, walk

INK, CORAL, CREAM, TEAL, WHITE = "#1d1b1a", "#f2603f", "#fbf1df", "#0e5555", "#ffffff"


def paint(s, skin="#c98a63", dark="#a86d49", shirt=CREAM, shirt2="#e6d7bd", shorts=TEAL, shorts2="#0a3f3f", shoe=INK, hairc=INK, prop=INK, phone=INK, screen="#f4e2b8", line=1.15, k=1.0, ink=INK):
    """SVG for a scene in rig units, y down. Shapes are colored by their role; the far side is a shade darker."""
    near = dict(skin=skin, shirt=shirt, shorts=shorts, shoe=shoe, hair=hairc, eye=ink, phone=phone, screen=screen); far = {**near, "skin": dark, "shirt": shirt2, "shorts": shorts2}; out = []
    for sh in s.shapes:
        if sh.geom is not None:
            f = (far if sh.far else near).get(sh.role, prop); st = f'stroke="{ink}" stroke-width="{line / k:.3f}" stroke-linejoin="round"' if sh.stroke else 'stroke="none"'
            out.append(f'<path d="{_path(sh.geom)}" fill="{f}" {st}/>')
        else: out.append(f'<path d="M{"L".join(f"{x:.2f} {-y:.2f}" for x, y in sh.line)}" fill="none" stroke="{sh.ink if sh.ink != "#000" else ink}" stroke-width="{line * sh.w / k:.3f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def rrect(w, h, r):
    return box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, 12)


def hold_phone(s, wr, direction, thumb):
    """A hand closed on the edge of a phone: palm, fingers, and a short thumb."""
    P = lambda x, y: add(wr, add(d2(direction, x), d2(direction + 90, y * thumb)))
    palm = smooth(unary_union([
        capsule(P(0.0, 0.0), P(2.2, 0.1), 1.55, 1.9),
        capsule(P(2.0, 0.15), P(4.4, 0.0), 1.85, 1.25),
        capsule(P(1.3, 1.15), P(3.6, 1.9), 0.85, 0.7),
    ]), 0.28)
    s.poly(palm, role="skin")


def scrolling(hair="bun"):
    """Slumped over a phone in a chair. Both hands hold the phone, and the head is tipped toward the screen."""
    s = Scene(); chair(s, -9)
    cx, cy, tilt = 26.4, 39.6, 12
    body = affinity.translate(affinity.rotate(rrect(7.8, 15.6, 1.45), tilt, origin=(0, 0)), cx, cy)
    glass = affinity.translate(affinity.rotate(rrect(6.0, 12.6, 0.8), tilt, origin=(0, 0)), cx, cy)
    Side(hip=(0, SH), torso=76, curve=2.0, neck=52, head=32, leg=flat(19.5), leg2=flat(22),
         arm=dict(to=(23.4, 34.8), bend=-1, end=6, hand="none"),
         arm2=dict(to=(29.2, 37.8), bend=-1, end=168, hand="none"), hair=hair).draw(s)
    s.poly(body, role="phone")
    s.poly(glass, stroke=False, role="screen")
    a = math.radians(tilt)
    top = (cx - math.sin(a) * 5.2, cy + math.cos(a) * 5.2)
    s.line([(top[0] - 1.05 * math.cos(a), top[1] - 1.05 * math.sin(a)), (top[0] + 1.05 * math.cos(a), top[1] + 1.05 * math.sin(a))], w=1.05)
    hold_phone(s, (22.6, 34.2), 8, 1)
    hold_phone(s, (29.6, 37.4), 175, -1)
    return s


def rising(hair="bob"):
    s = Scene(); chair(s, -9); Side(hip=(1.5, 37), torso=54, neck=62, head=76, leg=flat(15.5), leg2=flat(18), arm=(-8, 2), hair=hair).draw(s); return s


def reaching(hair="short"):
    s = Scene(); Side(hip=(0, HY), torso=91, neck=92, head=98, arm=(84, 88), arm2=(76, 84), hair=hair, **stand()).draw(s); return s


def walking(hair="curly"):
    s = Scene(); walk(s, 0, 16, 87, 32, 50, hair); return s
