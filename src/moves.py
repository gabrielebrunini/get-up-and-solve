"""Three-panel pose definitions for every movement snack. One function per day."""
from rig import *

HY = 50.3    # hip height, standing, straight legs
AY = 3.3     # ankle height, foot flat
SH = 26.8    # hip height when seated on a 21-unit seat
HAIR = ["short", "bun", "curly", "pony", "bald", "bob"]


def new():
    return Scene()


def seated(s, hair, **k):
    ch = chair(s, -9)
    d = dict(hip=(0, SH), leg=(-1, -90, 0), leg2=dict(to=(20.5, AY + 0.2), bend=1), hair=hair)
    d.update(k)
    f = Side(**d).draw(s)
    return f, ch


# --- week 1 -----------------------------------------------------------------

def d1():
    hair = "short"; out = []
    s = new(); Side(hip=(0, 50), arm=(-92, -84), arm2="none", leg="none", neck=62, head=92, hair=hair).draw(s); out.append(s)
    s = new(); f = Side(hip=(0, 50), arm=(-92, -84), arm2="none", leg="none", neck=99, head=87, hair=hair).draw(s)
    arrow(s, [(19, 91.5), (10.5, 91.5)]); out.append(s)
    s = new(); Side(hip=(0, 50), arm=(-100, -86), arm2="none", leg="none", neck=93, head=90, hair=hair, shoulder_shift=(-2.2, 2.0)).draw(s)
    arc_arrow(s, (-3, 77), 12.5, 118, 262); out.append(s)
    return out, (-19, 47, 21, 103)


def door(s, x0=-27, x1=27, h=112):
    for x, sd in ((x0, -1), (x1, 1)):
        s.poly(box(min(x, x + sd * 5), 0, max(x, x + sd * 5), h))
    s.poly(box(x0 - 5, h, x1 + 5, h + 5))


def d2_():
    hair = "bun"; out = []
    s = new(); door(s); Front(hip=(0, HY), hair=hair).draw(s); out.append(s)
    up = dict(armR=(-8, 86, 90), armL=(188, 94, 90))
    s = new(); door(s); Front(hip=(0, HY), hair=hair, **up).draw(s); arrow(s, [(17.5, 48), (20.5, 60)]) ; arrow(s, [(-17.5, 48), (-20.5, 60)]); out.append(s)
    s = new(); door(s); Front(hip=(0, HY - 1.6), hair=hair, legR=(-86, -89, 0.5, 1.04, 1.06), legL=(-94, -92, None, 0.94, 0.9), **up).draw(s)
    arrow(s, [(20, 22), (20, 6)]); out.append(s)
    return out, (-35, -4, 35, 118)


def d3():
    hair = "curly"; out = []
    s = new(); seated(s, hair, torso=91, curve=0, arm=dict(to=(20, 33), bend=-1, end=-10)); floor(s, -16, 36); out.append(s)
    s = new(); seated(s, hair, torso=84, curve=-4.6, neck=92, head=104, arm=dict(to=(19, 33), bend=-1, end=-10)); floor(s, -16, 36)
    arrow(s, [(15, 44), (21, 53), (20, 63)]); out.append(s)
    s = new(); seated(s, hair, torso=95, curve=5.2, neck=62, head=48, arm=dict(to=(21, 33), bend=-1, end=-10)); floor(s, -16, 36)
    arrow(s, [(-13, 42), (-20, 50), (-17, 62)]); out.append(s)
    return out, (-23, -2, 37, 80)


def hand_open(s, wr, a, spread=1.0, flip=1):
    """A larger, readable open hand (palm plus five fingers), in profile/three-quarter view."""
    palm = capsule(wr, add(wr, d2(a, 4.6)), 2.0, 3.2)
    pc = add(wr, d2(a, 4.6))
    fs = [palm]
    for off, ln in ((-34, 6.6), (-12, 7.9), (10, 8.0), (32, 7.0)):
        fa = a + off * spread
        b = add(pc, d2(a + off * 1.6, 1.6))
        fs.append(capsule(b, add(b, d2(fa, ln)), 1.05, 0.85))
    b = add(wr, d2(a + 60 * flip, 2.2))
    fs.append(capsule(b, add(b, d2(a + 68 * flip * max(spread, .6), 6.6)), 1.15, 0.9))
    g = unary_union(fs)
    s.poly(fillet(g, 0.35), w=0.9)


def fist(s, wr, a):
    c = add(wr, d2(a, 3.4))
    g = unary_union([capsule(wr, c, 2.0, 2.9), Point(add(c, d2(a, 1.0))).buffer(3.2, 24)])
    s.poly(g, w=0.9)
    for off in (-1.4, 0.4, 2.2):
        b = add(c, d2(a, 1.6)); n = d2(a + 90, off)
        s.line([add(b, n), add(add(b, n), d2(a, 2.2))], w=0.8)
    th = capsule(add(add(c, d2(a + 90, 2.2)), d2(a, -1.0)), add(add(c, d2(a + 90, 3.0)), d2(a, 2.6)), 1.1, 1.0)
    s.poly(th, w=0.8)


def d4():
    hair = "bob"; out = []
    base = dict(hip=(0, 50), leg="none", hair=hair, neck=88)
    s = new(); f = Side(arm=(-18, 2), arm2="none", **base).draw(s); fist(s, f.wr, 4); out.append(s)
    s = new(); f = Side(arm=(-18, 2), arm2="none", **base).draw(s); hand_open(s, f.wr, 4, 1.25); arc_arrow(s, add(f.wr, (3.5, 0)), 16, 34, 64); arc_arrow(s, add(f.wr, (3.5, 0)), 16, -30, -60); out.append(s)
    s = new(); sh = Side(**base).sh
    el = add(sh, d2(-16, 16.5)); wr = add(el, d2(-6, 14.5)); tip = add(wr, d2(100, 9.5))
    a1, a2 = ik(sh, add(tip, (-3.6, 0.2)), 16.5, 14.5, -1)
    Side(arm=(-16, -6, 100), arm2=(a1, a2, 6), **base).draw(s)
    s.shapes.pop(); s.shapes.pop()
    g, *_ = arm_geom(sh, -16, -6, 100)
    g = fillet(unary_union([g, capsule(wr, tip, 2.2, 1.7)]), 1.0)
    s.poly(g); s.line(cross_line(sh, el, .55, 3.5, 2.7, g), w=.8)
    arrow(s, [(47, 80), (43, 90), (33.5, 91)]); out.append(s)
    return out, (-10, 47, 50, 104)


def chair_facing_away(s, x):
    """Chair whose back is nearest to the figure (seat points away to the right)."""
    return chair(s, x, facing=1)


def d5():
    hair = "pony"; out = []
    # chair close enough that a standing arm can rest on the back
    s = new(); t = chair_facing_away(s, 16); Side(hip=(0, HY), arm=dict(to=(13.6, 46.2), bend=-1, end=-20), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -34, 40); out.append(s)
    s = new(); chair_facing_away(s, 24); Side(hip=(-14, HY - 1.2), torso=48, neck=44, head=44, arm=dict(to=(21.6, 46.2), bend=-1, end=-16), leg=dict(to=(-17, AY)), leg2=dict(to=(-13, AY)), hair=hair).draw(s); floor(s, -34, 48)
    arrow(s, [(-14, 14), (-27, 14)]); out.append(s)
    s = new(); chair_facing_away(s, 24); Side(hip=(-35, HY - 1.2), torso=5, neck=0, head=-4, arm=dict(to=(21.6, 46.4), bend=-1, end=-8), leg=dict(to=(-33, AY)), leg2=dict(to=(-30, AY)), hair=hair).draw(s); floor(s, -48, 46)
    arrow(s, [(-36, 66), (-50, 66)]); out.append(s)
    return out, (-51, -2, 46, 104)


def walk(s, x, stride=17, lean=88, swing=26, bend=22, hair="short", lift=4, **k):
    """Walking pose: near leg forward (heel strike), far leg pushing off, opposite arms."""
    hip = (x, HY - stride * 0.13 - 0.5)
    return Side(hip=hip, torso=lean, leg=dict(to=(x + stride * 0.95, AY + 0.7), end=14, bend=1), leg2=dict(to=(x - stride * 1.05, AY + lift), end=-32, bend=1),
                arm=(-90 - swing, -90 - swing + bend), arm2=(-90 + swing, -90 + swing + bend), hair=hair, **k).draw(s)


def d6():
    hair = "short"; out = []
    s = new(); walk(s, 0, 13, 90, 16, 14, hair); floor(s, -26, 28); out.append(s)
    s = new(); walk(s, 0, 18, 88, 30, 34, hair); floor(s, -26, 28); arrow(s, [(18, 92), (31, 92)]); out.append(s)
    s = new(); walk(s, 0, 12, 91, 14, 12, hair, head=96); floor(s, -26, 28)
    tree(s, 27); out.append(s)
    return out, (-29, -2, 38, 104)


def tree(s, x, k=1.0):
    s.poly(box(x - 1.3 * k, 0, x + 1.3 * k, 26 * k))
    s.poly(unary_union([Point(x, 36 * k).buffer(10 * k, 32), Point(x - 6 * k, 30 * k).buffer(7 * k, 32), Point(x + 6 * k, 30 * k).buffer(7 * k, 32)]))


def d7():
    hair = "curly"; out = []
    s = new(); Side(hip=(0, HY), arm=(-100, -86), leg2=(-90, -90, 0), neck=93, head=90, hair=hair, shoulder_shift=(-2.0, 1.8)).draw(s); arc_arrow(s, (-3, 77), 12.5, 118, 262); floor(s, -20, 20); out.append(s)
    s = new(); Side(hip=(0, HY), torso=91, curve=-2.4, neck=93, head=98, arm=dict(to=(-13.5, 53.5), bend=-1, end=-120), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -20, 20); arrow(s, [(11, 66), (17, 70), (17, 79)]); out.append(s)
    s = new(); chair(s, 18, facing=1); Side(hip=(-41, HY - 1.2), torso=5, neck=0, head=-4, arm=dict(to=(15.6, 46.4), bend=-1, end=-8), leg=dict(to=(-39, AY)), leg2=dict(to=(-36, AY)), hair=hair).draw(s); floor(s, -54, 40); arrow(s, [(-42, 66), (-56, 66)]); out.append(s)
    return out, [(-48, -2, 48, 104), (-48, -2, 48, 104), (-56, -2, 40, 104)]


# --- week 2 -----------------------------------------------------------------

def d8():
    hair = "bun"; out = []
    # one hand stays on the chair back in every panel
    s = new(); chair(s, 16, facing=1); Side(hip=(0, HY), leg2=(-90, -90, 0), arm=dict(to=(13.6, 46.2), bend=-1, end=-20), arm2=(-92, -86), hair=hair).draw(s); floor(s, -34, 40); out.append(s)
    pose = dict(leg2=dict(to=(8.5, AY), end=0), leg=dict(to=(-24, 7.6), end=-42), arm=dict(to=(15.6, 46.2), bend=-1, end=-16), hair=hair)
    s = new(); chair(s, 18, facing=1); Side(hip=(-2, 45), torso=86, arm2=(-92, -84), **pose).draw(s); floor(s, -34, 42)
    arrow(s, [(-8, -5), (-26, -5)]); out.append(s)
    s = new(); chair(s, 18, facing=1); Side(hip=(-0.5, 43.6), torso=92, arm2=dict(to=(4.5, 48), bend=-1, end=-20), **pose).draw(s); floor(s, -34, 42)
    arc_arrow(s, (-2, 45), 14, 200, 262); out.append(s)
    return out, (-36, -8, 44, 102)


def mat(s, x0, x1):
    s.poly(box(x0, -1.8, x1, 0).buffer(0.3))


def d9():
    hair = "short"; out = []
    def lie(s, hip, torso, neck, arrow_=None):
        # lying on the back, head at left, feet at right
        f = Side(hip=hip, torso=torso, neck=neck, head=178, arm=dict(to=(6, 2.6), bend=1, end=0), arm2="none", leg=dict(to=(29, AY), bend=1, end=0), leg2=dict(to=(32, AY), bend=1, end=0), hair=hair)
        f.draw(s); return f
    s = new(); mat(s, -46, 44); lie(s, (0, 6.6), 180, 178); out.append(s)
    s = new(); mat(s, -46, 44); lie(s, (0, 13.5), 194, 172); arrow(s, [(-2, 27), (-2, 38)]); out.append(s)
    s = new(); mat(s, -46, 44); lie(s, (1, 22.0), 207, 168); s.line([(-24, 18), (30, 38.5)], w=1.0, dash="1 3"); out.append(s)
    return out, (-49, -4, 46, 45)


def d10():
    hair = "bob"; out = []
    hands = lambda f: dict(to=add(f.neck_top, (-4.5, 5)), bend=1, end=150)
    def pose(s, torso, curve, neck, head):
        kw = dict(torso=torso, curve=curve, neck=neck, head=head)
        t = Side(hip=(0, SH), **kw)
        h = add(t.neck_top, d2(head + 62, 7.4))
        return seated(s, hair, arm=dict(to=h, bend=-1, end=head + 75), arm2="none", **kw)
    s = new(); pose(s, 91, 0, 91, 90); floor(s, -18, 34); out.append(s)
    s = new(); pose(s, 104, -3.2, 116, 116); floor(s, -18, 34); arc_arrow(s, (-2, 58), 30, 74, 104); out.append(s)
    s = new(); pose(s, 88, 1.4, 84, 82); floor(s, -18, 34); arc_arrow(s, (-2, 58), 32, 104, 74); out.append(s)
    return out, (-26, -2, 36, 93)


def d11():
    hair = "pony"; out = []
    # hands and knees, head to the right
    down = (-90, -90, 0, .88, .88); kneel = (-90, 180, 180)
    def quad(s, arm=down, arm2=(-86, -90, 0, .88, .88), leg=kneel, leg2=(-87, 180, 180)):
        return Side(hip=(-15, 28.6), torso=3, neck=2, head=-2, arm=arm, arm2=arm2, leg=leg, leg2=leg2, hair=hair).draw(s)
    s = new(); mat(s, -50, 44); quad(s); out.append(s)
    s = new(); mat(s, -50, 44); quad(s, leg2=(181, 180, 230)); arrow(s, [(-50, 13), (-50, 22)]); out.append(s)
    s = new(); mat(s, -50, 44); quad(s, leg2=(181, 180, 230), arm=(4, 3, 3)); arrow(s, [(40, 14), (40, 23)]); out.append(s)
    return out, (-66, -4, 50, 46)


def d12():
    hair = "bun"; out = []
    base = dict(hip=(0, HY), hair=hair)
    s = new(); Front(**base).draw(s); out.append(s)
    s = new(); Front(headstyle="left", **base).draw(s); arc_arrow(s, (0, 100), 13, 60, 130, ry=5); out.append(s)
    s = new(); Front(headstyle="right", **base).draw(s); arc_arrow(s, (0, 100), 13, 120, 50, ry=5); out.append(s)
    return out, (-21, 46, 21, 109)


def d13():
    hair = "curly"; out = []
    s = new(); walk(s, 0, 13, 90, 16, 14, hair); floor(s, -28, 30); out.append(s)
    s = new(); walk(s, 0, 20, 85, 38, 78, hair, lift=6); floor(s, -28, 30)
    for y in (58, 68, 78): s.line([(-36, y), (-26, y)], w=1.1)
    out.append(s)
    s = new(); walk(s, 0, 13, 90, 16, 14, hair); floor(s, -28, 30); out.append(s)
    return out, (-37, -2, 34, 104)


def d14():
    hair = "bald"; out = []
    s = new(); chair(s, 18, facing=1); Side(hip=(-4, 43.8), torso=91, leg2=dict(to=(8.5, AY)), leg=dict(to=(-26, 7.6), end=-42), arm=dict(to=(15.6, 46.2), bend=-1, end=-16), arm2=(-92, -84), hair=hair).draw(s); floor(s, -38, 42); arc_arrow(s, (-5, 45), 14, 200, 262); out.append(s)
    kw = dict(torso=104, curve=-3.2, neck=116, head=116); t = Side(hip=(0, SH), **kw); h = add(t.neck_top, d2(178, 7.4))
    s = new(); seated(s, hair, arm=dict(to=h, bend=-1, end=191), arm2="none", **kw); floor(s, -34, 48); arc_arrow(s, (-2, 58), 30, 74, 104); out.append(s)
    s = new(); march(s, 0, hair, reach=False); floor(s, -34, 40); out.append(s)
    return out, (-39, -3, 44, 102)


# --- week 3 -----------------------------------------------------------------

def march(s, x, hair, reach=True, far=False):
    """March on the spot. far=True lifts the far leg instead of the near one."""
    up, dn = (4, -92, -8), (-90, -90, 0)
    if reach:
        hi, lo = (84, 88), (-94, -84)
    else:
        hi, lo = (-62, 8), (-118, -60)
    return Side(hip=(x, HY), torso=90, leg=dn if far else up, leg2=up if far else dn, arm=hi if far else lo, arm2=lo if far else hi, hair=hair).draw(s)


def march_front(s, hair, right=True):
    """Front view. right=True lifts the viewer's right knee and the opposite arm."""
    stand = (-88, -90)
    knee_r = (28, -78, 0.4, 0.62, 0.95)
    knee_l = (152, -102, -0.4, 0.62, 0.95)
    down_r, down_l = (-78, -84), (-102, -96)
    up_r, up_l = (78, 92), (102, 88)
    if right:
        Front(hip=(0, HY), hair=hair, legR=knee_r, legL=stand, leg_over="R", armR=down_r, armL=up_l).draw(s)
    else:
        Front(hip=(0, HY), hair=hair, legL=knee_l, legR=stand, leg_over="L", armL=down_l, armR=up_r).draw(s)


def d15():
    hair = "short"; out = []
    s = new(); Front(hip=(0, HY), hair=hair).draw(s); floor(s, -22, 22); out.append(s)
    s = new(); march_front(s, hair, right=True); floor(s, -22, 22); arrow(s, [(16, 28), (16, 42)]); out.append(s)
    s = new(); march_front(s, hair, right=False); floor(s, -22, 22); arrow(s, [(-16, 28), (-16, 42)]); out.append(s)
    return out, (-28, -2, 28, 112)


def d16():
    hair = "pony"; out = []
    hold = dict(to=(13.6, 46.2), bend=-1, end=-20)
    s = new(); chair(s, 16, facing=1); Side(hip=(0, HY), leg2=(-90, -90, 0), arm=(-92, -86), arm2=hold, hair=hair).draw(s); floor(s, -26, 40); out.append(s)
    lift = (-66, -128, -36)
    s = new(); chair(s, 16, facing=1); Side(hip=(0, HY), leg=lift, leg2=(-90, -90, 0), arm=(-92, -86), arm2=hold, hair=hair).draw(s); floor(s, -26, 40); arrow(s, [(-16, 5), (-16, 17)]); out.append(s)
    # fingertips still touch the chair; the harder hover is not this step
    s = new(); chair(s, 16, facing=1); Side(hip=(0, HY), leg=lift, leg2=(-90, -90, 0), arm=(-92, -86), arm2=dict(to=(13.2, 46.6), bend=-1, end=-8), hair=hair).draw(s); floor(s, -26, 40); out.append(s)
    return out, (-24, -2, 40, 103)


def d17():
    hair = "bald"; out = []
    wx = 38
    def pose(s, tilt, hx):
        # one straight line from ankles to head
        ank = (-13, AY + 1.0)
        hip = add(ank, d2(tilt, 46.6))
        t = tilt
        Side(hip=hip, torso=t, neck=t, head=t, arm=dict(to=(wx - 3.2, 72), bend=-1, end=84), leg=(t + 180, t + 180, -8), leg2=(t + 180, t + 180, -8), hair=hair).draw(s)
        wall(s, wx, 112); floor(s, -26, wx)
    s = new(); pose(s, 80, 0); out.append(s)
    s = new(); pose(s, 70.5, 0); arrow(s, [(-8, 88), (3, 85)]); out.append(s)
    s = new(); pose(s, 80, 0); arrow(s, [(-1, 100), (-12, 102)]); out.append(s)
    return out, (-27, -2, 43, 113)


def d18():
    hair = "bob"; out = []
    s = new(); seated(s, hair, torso=80, arm=dict(to=(22, 40), bend=-1, end=10), leg=dict(to=(19, AY)), leg2=dict(to=(16, AY))); floor(s, -16, 42); out.append(s)
    s = new(); chair(s, -9); Side(hip=(3.5, 35), torso=56, neck=62, head=72, leg=dict(to=(20, AY), bend=1), leg2=dict(to=(17, AY), bend=1), arm=(-6, 4), hair=hair).draw(s); floor(s, -16, 42); arrow(s, [(-10, 50), (-8, 64)]); out.append(s)
    s = new(); chair(s, -9); Side(hip=(17.5, HY), torso=90, leg=(-90, -90, 0), leg2=(-93, -90, 0), arm=(-92, -86), hair=hair).draw(s); floor(s, -16, 42); arrow(s, [(1, 72), (1, 88)]); out.append(s)
    return out, (-17, -2, 43, 103)


def d19():
    hair = "bun"; out = []
    def lie(s, leg, leg2, arm=(90, 90, 90), arm2=(86, 88, 90)):
        Side(hip=(0, 6.6), torso=180, neck=178, head=178, arm=arm, arm2=arm2, leg=leg, leg2=leg2, hair=hair).draw(s)
    s = new(); mat(s, -48, 52); lie(s, (90, 0, 78), (86, 2, 78)); out.append(s)
    s = new(); mat(s, -48, 52); lie(s, (62, -46, 10), (90, 0, 78)); arrow(s, [(36, 32), (43, 24), (43, 13)]); out.append(s)
    s = new(); mat(s, -48, 52); lie(s, (90, 0, 78), (62, -46, 10)); arrow(s, [(40, 14), (43, 26), (37, 38)]); out.append(s)
    return out, (-50, -4, 53, 45)


def d20():
    hair = "short"; out = []
    hold = dict(to=(13.6, 46.2), bend=-1, end=-20)
    s = new(); chair(s, 16, facing=1); Side(hip=(0, HY), leg2=(-90, -90, 0), arm=hold, hair=hair).draw(s); floor(s, -20, 40); out.append(s)
    s = new(); chair(s, 13, facing=1)
    Side(hip=(0.4, HY + 1.5), leg=(-90, -90, -38), leg2=(-90, -90, -38), arm=dict(to=(10.6, 48.4), bend=-1, end=-40), hair=hair).draw(s); floor(s, -20, 36); arrow(s, [(-12, 4), (-12, 12)]); out.append(s)
    s = new(); chair(s, 16, facing=1); f = Side(hip=(0, HY), leg=(-52, -108, 0), leg2=(-90, -90, 0), arm=(-92, -86), arm2=hold, hair=hair).draw(s); floor(s, -20, 40)
    arc_arrow(s, add(f.an, (7.5, -0.5)), 6.8, -75, 130, head=3.0); out.append(s)
    return out, (-18, -4, 40, 110)


def d21():
    hair = "bob"; out = []
    s = new(); march_front(s, hair, right=True); floor(s, -22, 22); arrow(s, [(16, 28), (16, 42)]); out.append(s)
    s = new(); wx = 38; t = 72; ank = (-13, AY + 1); hip = add(ank, d2(t, 46.6))
    Side(hip=hip, torso=t, neck=t, head=t, arm=dict(to=(wx - 3.2, 72), bend=-1, end=84), leg=(t + 180, t + 180, -8), leg2=(t + 180, t + 180, -8), hair=hair).draw(s); wall(s, wx, 112); floor(s, -26, wx); arrow(s, [(-8, 90), (3, 87)]); out.append(s)
    s = new(); chair(s, -9); Side(hip=(3.5, 35), torso=56, neck=62, head=72, leg=dict(to=(20, AY), bend=1), leg2=dict(to=(17, AY), bend=1), arm=(-6, 4), hair=hair).draw(s); floor(s, -16, 42); arrow(s, [(-10, 50), (-8, 64)]); out.append(s)
    return out, None


# --- week 4 -----------------------------------------------------------------

def d22():
    hair = "curly"; out = []
    cx = 26
    H = 42; hand = (cx + 3, H + 2.6)
    s = new(); counter(s, cx, H); Side(hip=(2, HY), arm=dict(to=hand, bend=-1, end=0), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -34, 48); out.append(s)
    def plank(s, tilt, arm):
        sh = (hand[0] - 30.6 * math.cos(math.radians(arm)), hand[1] - 30.6 * math.sin(math.radians(arm)))
        hip = add(sh, d2(tilt + 180, L["torso"] - 2.5))
        ft = -38 if tilt < 72 else -20
        Side(hip=hip, torso=tilt, neck=tilt, head=tilt + 2, arm=dict(to=hand, bend=-1, end=0), leg=(tilt + 180, tilt + 180, ft), leg2=(tilt + 180, tilt + 180, ft), hair=hair).draw(s)
    s = new(); counter(s, cx, H); plank(s, 76.5, -72); floor(s, -34, 48); arrow(s, [(-10, 16), (-23, 16)]); out.append(s)
    s = new(); counter(s, cx, H); plank(s, 65, -64); floor(s, -34, 48); s.line([(-26, 14), (3, 77)], dash="1"); out.append(s)
    return out, (-36, -2, 50, 104)


def d23():
    hair = "pony"; out = []
    s = new(); Front(hip=(0, HY), hair=hair, armR=(-62, 78), armL=(242, 102)).draw(s); floor(s, -22, 22); out.append(s)
    # front view: viewer's right knee lifts to meet the opposite hand
    kneeR = dict(legR=(35, -88, 0.0, 0.42, 0.95), leg_over="R"); kneeL = dict(legL=(145, -92, 0.0, 0.42, 0.95), leg_over="L")
    s = new(); Front(hip=(0, HY), hair=hair, twist=0.95, armL=dict(to=(11, 63), bend=1, end=0), armR=(-40, 78), **kneeR).draw(s); floor(s, -22, 22); arrow(s, [(23, 40), (23, 54)]); out.append(s)
    s = new(); Front(hip=(0, HY), hair=hair, twist=0.95, armR=dict(to=(-11, 63), bend=-1, end=180), armL=(220, 102), **kneeL).draw(s); floor(s, -22, 22); arrow(s, [(-23, 40), (-23, 54)]); out.append(s)
    return out, (-29, -2, 29, 104)


def d24():
    hair = "bun"; out = []
    legs = dict(legR=(-84, -90), legL=(-96, -90))
    s = new(); Front(hip=(0, HY), hair=hair, armR=(82, 92), armL=(-104, -94), **legs).draw(s); floor(s, -26, 26); arrow(s, [(24, 86), (24, 104)]); out.append(s)
    s = new(); Front(hip=(2, HY), hair=hair, lean=-19, armR=(98, 122), armL=(-108, -96), **legs).draw(s); floor(s, -26, 26); arc_arrow(s, (4, 74), 37, 62, 92); out.append(s)
    s = new(); f = Front(hip=(0, HY), hair=hair, twist=0.8, headstyle="left", armR=dict(to=(-5.5, 68), bend=-1, end=165), armL=dict(to=(5.5, 65), bend=1, end=15), **legs).draw(s); floor(s, -26, 26); arc_arrow(s, (0, 58), 21, -20, -160, ry=6) ; out.append(s)
    return out, (-32, -2, 30, 121)


def d25():
    hair = "bald"; out = []
    # chair beside the figure, on the far side, so it never hides the legs
    def pose(s, hip, torso=90):
        chair(s, 18, facing=1)
        Side(hip=hip, torso=torso, leg2=dict(to=(12, AY), bend=1), leg=dict(to=(-22, 7.8), end=-44, bend=1), arm=dict(to=(15.6, 46.2), bend=-1, end=-16), arm2=(-92, -86), hair=hair).draw(s); floor(s, -34, 42)
    s = new(); pose(s, (-3, 47)); out.append(s)
    s = new(); pose(s, (-2, 33)); arrow(s, [(-19, 62), (-19, 46)]); out.append(s)
    s = new(); pose(s, (-3, 47)); arrow(s, [(-19, 50), (-19, 66)]); out.append(s)
    return out, (-34, -2, 44, 100)


def d26():
    hair = "bob"; out = []
    s = new(); Front(hip=(3, HY), hair=hair, armR=dict(to=(12.2, 57), bend=1, end=200), armL=dict(to=(-6.2, 57), bend=-1, end=-20), legR=(-90, -94), legL=(-98, -92)).draw(s); floor(s, -22, 22); arc_arrow(s, (1, 41), 19, 195, 350, ry=6); out.append(s)
    # seated figure-4, front view: thighs foreshortened toward the viewer
    def fig4(s, tlen):
        chair_front(s, 1)
        Front(hip=(0, 27.5), hair=hair, tlen=tlen, armR=dict(to=(8.5, 36), bend=1, end=-150), armL=dict(to=(-17, 32), bend=-1, end=-70), legR=(-50, -90, 0.6, 0.30, 0.82), legL=(184, 6, "-62", 0.62, 1.1), leg_over="L", head=90).draw(s)
    s = new(); fig4(s, 1.0); floor(s, -26, 26); out.append(s)
    s = new(); fig4(s, 0.84); floor(s, -26, 26); arrow(s, [(24, 78), (24, 64)]); out.append(s)
    return out, (-30, -2, 30, 102)


def d27():
    hair = "curly"; out = []
    s = new(); Side(hip=(0, HY), torso=91, arm=(84, 90), arm2=(80, 88), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -30, 32); arrow(s, [(-13, 96), (-13, 112)]); out.append(s)
    s = new(); Side(hip=(-9, HY - 3), torso=22, neck=20, head=26, arm=dict(to=(9, 29), bend=1, end=-70), leg=dict(to=(0, AY), bend=1), leg2=dict(to=(-2, AY), bend=1), hair=hair).draw(s); floor(s, -30, 40); arrow(s, [(-12, 66), (-24, 60)]); out.append(s)
    s = new(); Side(hip=(0, HY), torso=91, curve=-1.2, neck=92, head=94, arm=(-112, -106), arm2=(-70, -64), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -30, 32); arrow(s, [(18, 62), (24, 76), (18, 90)]); out.append(s)
    return out, (-31, -2, 40, 121)


def d28():
    hair = "short"; out = []
    s = new(); chair(s, -9); Side(hip=(3.5, 35), torso=56, neck=62, head=72, leg=dict(to=(20, AY), bend=1), leg2=dict(to=(17, AY), bend=1), arm=(-6, 4), hair=hair).draw(s); floor(s, -16, 42); arrow(s, [(-10, 50), (-8, 64)]); out.append(s)
    s = new(); chair(s, 13, facing=1); Side(hip=(0.4, HY + 1.5), leg=(-90, -90, -38), leg2=(-90, -90, -38), arm=dict(to=(10.6, 48.4), bend=-1, end=-40), hair=hair).draw(s); floor(s, -20, 36); arrow(s, [(-12, 4), (-12, 12)]); out.append(s)
    s = new(); Front(hip=(2, HY), hair=hair, lean=-19, armR=(98, 122), armL=(-108, -96), legR=(-84, -90), legL=(-96, -90)).draw(s); floor(s, -26, 26); arc_arrow(s, (4, 74), 37, 62, 92); out.append(s)
    return out, None


def d29():
    hair = "pony"; out = []
    s = new(); Side(hip=(0, HY), torso=91, curve=-2.4, neck=93, head=98, arm=dict(to=(-13.5, 53.5), bend=-1, end=-120), leg2=(-90, -90, 0), hair=hair).draw(s); floor(s, -20, 20); arrow(s, [(11, 66), (17, 70), (17, 79)]); out.append(s)
    s = new(); wx = 30; t = 72; ank = (-21, AY + 1); hip = add(ank, d2(t, 46.6))
    Side(hip=hip, torso=t, neck=t, head=t, arm=dict(to=(wx - 3.2, 72), bend=-1, end=84), leg=(t + 180, t + 180, -8), leg2=(t + 180, t + 180, -8), hair=hair).draw(s); wall(s, wx, 108); floor(s, -34, wx); arrow(s, [(-18, 74), (-7, 71)]); out.append(s)
    s = new(); walk(s, 0, 18, 88, 30, 34, hair); floor(s, -26, 28); arrow(s, [(18, 92), (31, 92)]); out.append(s)
    return out, None


def d30():
    hair = "bun"; out = []
    s = new(); walk(s, 0, 14, 90, 18, 14, hair); floor(s, -26, 32); out.append(s)
    s = new(); walk(s, 0, 17, 90, 26, 24, hair, head=97); floor(s, -26, 32); tree(s, 27); out.append(s)
    s = new(); Front(hip=(0, HY), hair=hair, armR=(52, 74), armL=(128, 106), legR=(-86, -90), legL=(-94, -90)).draw(s); floor(s, -26, 32)
    for a in (40, 65, 90, 115, 140):
        p = add((0, 98), d2(a, 26)); s.line([p, add(p, d2(a, 6))], w=1.1) if a in (65, 90, 115) else None
    out.append(s)
    return out, (-29, -2, 38, 131)


ALL = {1: d1, 2: d2_, 3: d3, 4: d4, 5: d5, 6: d6, 7: d7, 8: d8, 9: d9, 10: d10, 11: d11, 12: d12, 13: d13, 14: d14, 15: d15, 16: d16, 17: d17, 18: d18, 19: d19, 20: d20,
       21: d21, 22: d22, 23: d23, 24: d24, 25: d25, 26: d26, 27: d27, 28: d28, 29: d29, 30: d30}


def panel_svg(day, width=351, height=150):
    scenes, frame = ALL[day]()
    return strip_svg(scenes, width, height, frame=frame)[0]


if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "illustrations"
    os.makedirs(out, exist_ok=True)
    for d in ALL:
        open(f"{out}/day{d:02d}.svg", "w").write(panel_svg(d))
