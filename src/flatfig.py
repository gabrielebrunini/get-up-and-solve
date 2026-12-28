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


def scrolling(hair="bun"):
    """Slumped over a phone in a chair. Both hands hold the phone, and the eyes look at the lit screen."""
    s = Scene(); chair(s, -9)
    # hands close on the phone; the phone is drawn over them so the screen stays clear
    cx, cy, tilt = 27.4, 41.6, 22
    body = affinity.translate(affinity.rotate(box(-2.7, -6.4, 2.7, 6.4).buffer(1.0, 8), tilt, origin=(0, 0)), cx, cy)
    glass = affinity.translate(affinity.rotate(box(-1.7, -4.8, 1.7, 4.9).buffer(.25, 6), tilt, origin=(0, 0)), cx, cy)
    f = Side(hip=(0, SH), torso=82, curve=2.6, neck=68, head=52, leg=flat(19.5), leg2=flat(22),
             arm=dict(to=(24.8, 38.0), bend=-1, end=55, hand="grip"),
             arm2=dict(to=(30.4, 40.2), bend=-1, end=130, hand="grip"), hair=hair)
    f.draw(s)
    s.poly(body, role="phone")
    s.poly(glass, stroke=False, role="screen")
    rot = math.radians(f.head - 90)
    eye = (f.neck_top[0] + 5.0 * math.cos(rot) - 7.0 * math.sin(rot), f.neck_top[1] + 5.0 * math.sin(rot) + 7.0 * math.cos(rot))
    gaze = add(eye, (1.8, -1.2))
    # field of view from the eye to the top and bottom of the screen
    s.line([gaze, (cx - 2.2, cy + 5.0)], w=1.05)
    s.line([gaze, (cx - 1.4, cy + 1.0)], w=1.05)
    # light leaving the display, toward the face
    s.line([(cx - 4.4, cy + 6.4), (cx - 8.6, cy + 9.2)], w=1.15)
    s.line([(cx - 5.0, cy + 3.6), (cx - 9.4, cy + 4.4)], w=1.15)
    s.line([(cx - 4.6, cy + 0.8), (cx - 8.8, cy - 0.8)], w=1.15)
    return s


def rising(hair="bob"):
    s = Scene(); chair(s, -9); Side(hip=(1.5, 37), torso=54, neck=62, head=76, leg=flat(15.5), leg2=flat(18), arm=(-8, 2), hair=hair).draw(s); return s


def reaching(hair="short"):
    s = Scene(); Side(hip=(0, HY), torso=91, neck=92, head=98, arm=(84, 88), arm2=(76, 84), hair=hair, **stand()).draw(s); return s


def walking(hair="curly"):
    s = Scene(); walk(s, 0, 16, 87, 32, 50, hair); return s
