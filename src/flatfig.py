"""Color version of the figure rig, used on the cover only. Poses are drawn by the same code as the inside of the book."""
from rig import *
from rig import _path
from moves import HY, SH, flat, heel_strike, heel_up, march, stand, walk

INK, CORAL, CREAM, TEAL, WHITE = "#1d1b1a", "#f2603f", "#fbf1df", "#0e5555", "#ffffff"


def paint(s, skin="#c98a63", dark="#a86d49", shirt=CREAM, shirt2="#e6d7bd", shorts=TEAL, shorts2="#0a3f3f", shoe=INK, hairc=INK, prop=INK, line=1.15, k=1.0, ink=INK):
    """SVG for a scene in rig units, y down. Shapes are colored by their role; the far side is a shade darker."""
    near = dict(skin=skin, shirt=shirt, shorts=shorts, shoe=shoe, hair=hairc, eye=ink); far = {**near, "skin": dark, "shirt": shirt2, "shorts": shorts2}; out = []
    for sh in s.shapes:
        if sh.geom is not None:
            f = (far if sh.far else near).get(sh.role, prop); st = f'stroke="{ink}" stroke-width="{line / k:.3f}" stroke-linejoin="round"' if sh.stroke else 'stroke="none"'
            out.append(f'<path d="{_path(sh.geom)}" fill="{f}" {st}/>')
        else: out.append(f'<path d="M{"L".join(f"{x:.2f} {-y:.2f}" for x, y in sh.line)}" fill="none" stroke="{sh.ink if sh.ink != "#000" else ink}" stroke-width="{line * sh.w / k:.3f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def scrolling(hair="bun"):
    """Slumped over a phone in a chair."""
    s = Scene(); chair(s, -9); f = Side(hip=(0, SH), torso=80, curve=3.4, neck=62, head=52, leg=flat(19.5), leg2=flat(22), arm=(-66, 30, 48), arm2=(-60, 32, 48), hair=hair, hand="grip")
    f.draw(s); w = add(f.wr, d2(44, 5.6)); s.poly(affinity.translate(affinity.rotate(box(-1.5, -5.6, 1.5, 7.4).buffer(.6), 24, origin=(0, 0)), *w), role="shoe"); return s


def rising(hair="bob"):
    s = Scene(); chair(s, -9); Side(hip=(1.5, 37), torso=54, neck=62, head=76, leg=flat(15.5), leg2=flat(18), arm=(-8, 2), hair=hair).draw(s); return s


def reaching(hair="short"):
    s = Scene(); Side(hip=(0, HY), torso=91, neck=92, head=98, arm=(84, 88), arm2=(76, 84), hair=hair, **stand()).draw(s); return s


def walking(hair="curly"):
    s = Scene(); walk(s, 0, 16, 87, 32, 50, hair); return s
