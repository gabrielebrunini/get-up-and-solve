"""Three-panel pose definitions for every movement break. One function per day.

Contact rules: shoes rest on y=0 through flat(), heel_up() and heel_strike(); hands are aimed at the chair,
wall or counter they hold; lying figures keep shoulders and head on the mat. poses_check.py tests all of it.
"""
from puzzles import spline
from rig import *

HY = AY + 46.9   # hip height, standing, legs just short of locked
SH = SEAT + 5.4  # hip height when seated


def new(): return Scene()


def stand(x=0.0): return dict(leg=flat(x), leg2=flat(x + .8))


def seated(s, hair, x=-9, **k):
    chair(s, x)
    d = dict(hip=(x + 9, SH), leg=flat(x + 28.5), leg2=flat(x + 31), hair=hair); d.update(k)
    return Side(**d).draw(s)


GRIP = lambda c: (c - 5.4, BACK + 1.4)     # wrist position for a hand resting on the back of chair(s, c)
def hold(c, **k): return dict(to=GRIP(c), bend=-1, end=-12, hand="grip", **k)


def lower_back(f): return dict(to=(f.hip[0] - 7.0, f.hip[1] + 9.5), bend=-1, end=-62)


def roll_arrow(s, c=(0, 77)): arc_arrow(s, (c[0] - 4.5, c[1] + 0.5), 13.0, 88, 250)


# --- week 1 -----------------------------------------------------------------

def d1():
    hair = "short"; out = []; b = dict(hip=(0, HY), arm=(-94, -84), arm2="none", leg="none", hair=hair)
    s = new(); Side(neck=66, head=92, **b).draw(s); s.line([(17, 92.5), (32, 92.5)], w=1.1, dash="1"); out.append(s)
    s = new(); Side(neck=100, head=87, **b).draw(s); arrow(s, [(23, 86), (11, 86)]); out.append(s)
    s = new(); Side(neck=92, head=90, shoulder_shift=(-1.2, 1.6), **b).draw(s); roll_arrow(s); out.append(s)
    return out, (-24, 47, 34, 107)


def door(s, x0=-31, x1=31, h=116):
    for x, sd in ((x0, -1), (x1, 1)): s.poly(box(min(x, x + sd * 5), 0, max(x, x + sd * 5), h))
    s.poly(box(x0 - 5, h, x1 + 5, h + 5))


def d2_():
    hair = "bun"; out = []
    s = new(); door(s); Front(hip=(0, HY), hair=hair).draw(s); floor(s, -40, 40); out.append(s)
    s = new(); door(s); Front(hip=(0, HY), hair=hair, hand="flat", armR=(-4, 84, 88), armL=(184, 96, 92)).draw(s); floor(s, -40, 40); out.append(s)
    # same doorway and arms as figure 2; the right leg and foot step forward
    drop = 12.0; foot_x = 7.4; hp = (4.4, HY)
    ankle = (foot_x, AY - drop)
    scale = (dist(hp, ankle) + 0.35) / (L["thigh"] + L["shin"])
    a1, a2 = ik(hp, ankle, L["thigh"] * scale, L["shin"] * scale, bend=1)
    s = new(); door(s); floor(s, -40, 40)
    Front(hip=(0, HY), hair=hair, hand="flat", armR=(-4, 84, 88), armL=(184, 96, 92), legR=(a1, a2, 1.5, scale, scale), legL=(-92, -90)).draw(s)
    s.shapes = [sh for sh in s.shapes if not (sh.role == "shoe" and sh.geom.bounds[0] > 0)]
    kn = add(hp, d2(a1, L["thigh"] * scale)); an = add(kn, d2(a2, L["shin"] * scale))
    shoe = affinity.scale(shoe_front(an, 1.5), 1.30, 1.30, origin=an)
    shoe = affinity.translate(shoe, 0, -drop - shoe.bounds[1])
    s.poly(shoe, fill="#000", w=.7, role="shoe")
    arrow(s, [(17.4, 8.0), (17.4, shoe.bounds[1] + 4.2)]); out.append(s)
    return out, (-34, shoe.bounds[1] - 3.2, 36, 122)


def d3():
    hair = "curly"; out = []
    neck = dict(neck_len=3.3, neck_w=(2.45, 2.15))
    s = new(); seated(s, hair, torso=90, neck=90, head=90, arm=dict(to=(16, 37.6), bend=-1, end=-8), **neck); floor(s, -20, 42); out.append(s)
    s = new(); seated(s, hair, torso=88, curve=-3.4, neck=96, head=100, arm=dict(to=(15, 37.6), bend=-1, end=-8), **neck); floor(s, -20, 42)
    arrow(s, [(17, 52), (23, 60), (22, 70)]); out.append(s)
    s = new(); seated(s, hair, torso=88, curve=4.0, neck=82, head=66, arm=dict(to=(17, 37.6), bend=-1, end=-8), **neck); floor(s, -20, 42)
    arrow(s, [(-17, 52), (-22, 60), (-19, 70)]); out.append(s)
    return out, (-25, -2, 43, 86)


def placed(wr, a, origin, k, thumb_left=False):
    """Map points measured on a reference picture (pixels, y down) into the drawing, k units to a pixel.

    origin is the reference pixel that lands on wr. With thumb_left the picture is an upright hand that is turned
    to point along direction a; otherwise it is used as it stands.
    """
    ox, oy = origin
    if thumb_left:
        return lambda pts: [add(wr, add(d2(a, (oy - y) * k), d2(a + 90, (ox - x) * k))) for x, y in pts]
    return lambda pts: [add(wr, ((x - ox) * k, (oy - y) * k)) for x, y in pts]


def arm_with_hand(s, sh, a1, a2, hand, torso, k=1.0, behind=False):
    """Arm and hand as one outline, so no line crosses the wrist. k shortens an arm that angles toward the viewer."""
    g, el, *_ = arm_geom(sh, a1, a2, kind="none", k1=k, k2=k)
    sleeved_arm(s, fillet(unary_union([g, hand]), .5), sh, el, .5, 4.1, torso, behind=behind)


def strokes(s, H, *lines, w=.8):
    for pts in lines: s.line(spline(H(pts), n=8), w=w)


# the left arm of Day 4: turned slightly toward the viewer, which keeps the hands large on the page
HELD = (-12, -2)
HELD_K = .84


def fist(s, sh, torso):
    wr = arm_geom(sh, *HELD, kind="none", k1=HELD_K, k2=HELD_K)[2]; a = HELD[1]
    H = lambda pts: [add(wr, add(d2(a, (x - 120) * .0088), d2(a + 90, (567 - y) * .0088))) for x, y in pts]
    outline = [(-50, 420), (50, 412), (105, 385), (160, 332), (225, 265), (300, 196), (370, 122), (420, 97), (480, 94), (580, 104), (660, 118), (708, 142), (738, 190), (736, 250), (785, 272), (818, 305), (830, 355), (820, 405), (792, 432),
               (822, 465), (831, 515), (820, 558), (795, 586), (762, 602), (790, 640), (795, 690), (770, 728), (716, 756), (724, 800), (712, 848), (680, 880), (640, 892), (540, 886), (420, 880), (300, 862), (200, 830), (110, 752), (50, 720), (-50, 714)]
    arm_with_hand(s, sh, *HELD, soft(H(outline), n=6, tight=.3), torso, k=HELD_K, behind=True)
    strokes(s, H, [(560, 190), (545, 240), (550, 300), (567, 355), (597, 405), (635, 442), (675, 461), (710, 450), (720, 410), (724, 320), (736, 250)],
            [(548, 272), (510, 312), (497, 365), (502, 425), (610, 430)], [(723, 433), (795, 434)],
            [(502, 425), (474, 455), (468, 510), (480, 550), (505, 564), (640, 584), (762, 602)],
            [(490, 565), (462, 595), (455, 645), (466, 685), (492, 708), (600, 733), (716, 756)],
            [(488, 710), (463, 738), (458, 785), (472, 825), (510, 850), (590, 884)], [(345, 570), (405, 556), (462, 528)], w=.6)


def open_hand(s, sh, torso):
    """Natural open hand: smooth palm and wrist, with four relaxed fingers set slightly lower."""
    wr = arm_geom(sh, *HELD, kind="none", k1=HELD_K, k2=HELD_K)[2]
    a = HELD[1]
    k = .94
    P = lambda x, y: add(wr, add(d2(a, x * k), d2(a + 90, y * k)))

    # A single quiet palm contour: no scallops or bumps along the wrist/lower palm.
    palm = soft([P(*q) for q in [
        (-1.45, 1.35), (-.95, 1.95), (.55, 2.15), (2.15, 2.05),
        (3.75, 1.72), (5.15, 1.05), (5.55, .05), (5.35, -.95),
        (4.35, -1.72), (2.55, -2.02), (.65, -1.98),
        (-.85, -1.65), (-1.45, -1.15)
    ]], tight=.32)

    # Finger roots sit lower on the palm; rounded tips and gentle splay keep
    # the outline organic rather than looking like separate attached tubes.
    fingers = []
    for bx, by, tilt, length, r0, r1 in (
        (3.00, .62, 25, 5.55, .72, .56),
        (3.12, -.02, 11, 5.95, .74, .58),
        (2.92, -.66, -5, 5.62, .72, .56),
        (2.38, -1.22, -22, 4.95, .68, .52),
    ):
        q = P(bx, by)
        fingers.append(capsule(q, add(q, d2(a + tilt, length)), r0, r1))

    # Thumb stays broad at its base and curves outward naturally.
    q = P(.72, 1.28)
    m = add(q, d2(a + 58, 2.55))
    thumb = unary_union([
        capsule(q, m, 1.16, .84),
        capsule(m, add(m, d2(a + 43, 1.82)), .84, .66)
    ])

    hand = fillet(unary_union([palm, thumb, *fingers]), .28)
    arm_with_hand(s, sh, *HELD, hand, torso, k=HELD_K, behind=True)
    return wr

def d4():
    hair = "bob"; out = []
    b = dict(hip=(0, HY), hair=hair, neck=88, head=90, **stand())
    sh = Side(**b).sh; torso = Side(arm="none", arm2="none", **b).draw(new()).tee
    left = add(sh, (1.2, -2.0))

    # the left arm reaches forward behind the body; the right arm rests at the side
    for hand in (fist, open_hand):
        s = new(); wr = hand(s, left, torso)
        Side(arm=(-94, -86), arm2="none", **b).draw(s); out.append(s)
    for dy in (1, -1):
        arrow(out[1], [add(wr, (6.4, dy * 6.0)), add(wr, (9.6, dy * 10.6))], head=2.8)

    # the right hand takes the left fingers and draws them back
    s = new(); wr = arm_geom(left, *HELD, kind="none", k1=HELD_K, k2=HELD_K)[2]
    H = placed(wr, 0, (835, 385), .042)
    stretched = soft(H([(800, 357), (842, 350), (852, 300), (857, 240), (861, 190), (864, 148), (874, 126), (892, 121), (906, 137), (906, 178), (903, 210), (918, 204), (931, 216), (932, 250), (927, 300), (933, 348), (920, 386), (892, 409), (850, 415), (800, 416)]), n=6, tight=.25)
    arm_with_hand(s, left, *HELD, stretched, torso, k=HELD_K, behind=True)
    strokes(s, H, [(906, 214), (912, 290), (905, 366)], w=.6)
    Side(arm="none", arm2="none", **b).draw(s)
    w2 = H([(728, 236)])[0]; reach = dist(sh, w2); k = min(1.0, (reach + .5) / (L["upper"] + L["fore"]))
    a1, a2 = ik(sh, w2, L["upper"] * k, L["fore"] * k, -1)
    helper = soft(H([(712, 212), (744, 190), (770, 148), (802, 115), (840, 92), (872, 87), (900, 101), (918, 130), (922, 156), (908, 168), (893, 160), (897, 180), (884, 194), (846, 198), (824, 212), (802, 240), (778, 261), (748, 268), (714, 262)]), n=6, tight=.25)
    arm_with_hand(s, sh, a1, a2, helper, torso, k=k)
    strokes(s, H, [(792, 190), (826, 170), (860, 162), (894, 161)], [(806, 150), (838, 126), (868, 117), (895, 124), (910, 142)], w=.6)
    arrow(s, H([(975, 350), (1040, 200), (940, 62)]), head=2.8); out.append(s)
    return out, (-7.3, 39, 39.8, 99)


def long_stretch(s, x, hair):
    """Hips far behind, hands on the chair at x, back long and level."""
    chair(s, x); hx = x - 5.4 - 31.6 - 26.3
    Side(hip=(hx, 49.6), torso=4, neck=-24, head=-15, arm=hold(x), leg=flat(hx + 5), leg2=flat(hx + 7), hair=hair).draw(s); floor(s, hx - 13, x + 26)
    arrow(s, [(hx + 2, 66), (hx - 13, 66)]); return hx


def d5():
    hair = "pony"; out = []
    s = new(); chair(s, 17); Side(hip=(0, HY), arm=hold(17), hair=hair, **stand()).draw(s); floor(s, -16, 44); out.append(s)
    s = new(); chair(s, 33); Side(hip=(-12, 49.8), torso=52, neck=48, head=48, arm=hold(33), leg=flat(-13), leg2=flat(-12.2), hair=hair).draw(s); floor(s, -28, 58); arrow(s, [(-22, 5), (-35, 5)]); out.append(s)
    s = new(); hx = long_stretch(s, 24, hair); out.append(s)
    return out, [(-38, -2, 66, 107), (-37, -2, 67, 107), (hx - 14, -2, hx + 90, 107)]


def walk(s, x, stride=15, lean=88, swing=26, bend=22, hair="short", push=34, **k):
    """Near leg reaches forward onto its heel, far leg pushes off its toes, arms swing opposite."""
    r = grounded(0, 16, None, "heel")[1]; h = min(r + (47 ** 2 - (stride + 1.0) ** 2) ** .5, 50.4) - .5
    return Side(hip=(x, h), torso=lean, leg=heel_strike(x + stride - 1, 16), leg2=heel_up(x - stride + 5, push), arm=(-90 - swing, -90 - swing + bend), arm2=(-90 + swing, -90 + swing + bend), hair=hair, **k).draw(s)


def table_phone(s, x, edge):
    """A table that runs on past the left edge of the drawing, so only its right end and one leg show."""
    s.poly(box(edge, 32.6, x + 9.4, 36), stroke=False)
    s.line([(edge, 36), (x + 9.4, 36), (x + 9.4, 32.6), (edge, 32.6)])
    s.poly(box(x + 5.9, 0, x + 8.1, 32.6))
    s.poly(box(x - 5, 36, x + 5, 37.6).buffer(.3), fill="#000", w=.8)


def bird(s, x, y): s.line([(x - 4, y + 1.6), (x - 2, y + 2.6), (x, y), (x + 2, y + 2.6), (x + 4, y + 1.6)], w=1.0)


def d6():
    hair = "short"; out = []; F = (-42, -2, 68, 142)
    s = new(); table_phone(s, -30, F[0]); walk(s, 12, 12, 90, 16, 14, hair); floor(s, F[0], 68); cloud(s, 34, 124); out.append(s)
    s = new(); walk(s, 6, 17, 87, 32, 50, hair); floor(s, -42, 68); arrow(s, [(28, 80), (46, 80)]); cloud(s, -18, 120); bush(s, 57, 8); out.append(s)
    s = new(); tree(s, 32, k=.9); Side(hip=(-20, HY), torso=91, neck=98, head=112, arm=(-96, -86), hair=hair, **stand(-20)).draw(s); floor(s, -42, 68); bird(s, -8, 126); out.append(s)
    return out, F


def chest_lift(s, hair, x=0):
    f = Side(hip=(x, HY), torso=91, curve=-2.4, neck=94, head=101); Side(hip=(x, HY), torso=91, curve=-2.4, neck=94, head=101, arm=lower_back(f), hair=hair, **stand(x)).draw(s)
    arrow(s, [(x + 13, 66), (x + 18, 73), (x + 16, 82)])


def d7():
    hair = "curly"; out = []
    s = new(); Side(hip=(0, HY), arm=(-96, -86), neck=93, head=90, hair=hair, shoulder_shift=(-1.2, 1.6), **stand()).draw(s); roll_arrow(s); floor(s, -20, 24); out.append(s)
    s = new(); chest_lift(s, hair); floor(s, -20, 24); out.append(s)
    s = new(); hx = long_stretch(s, 24, hair); out.append(s)
    return out, [(-51, -2, 53, 107), (-51, -2, 53, 107), (hx - 14, -2, hx + 90, 107)]


# --- week 2 -----------------------------------------------------------------

def hip_stretch(s, hair, hip=(0, 43.2), torso=90, arm2=(-94, -84), arrows=True):
    chair(s, 27); Side(hip=hip, torso=torso, neck=90, head=90, leg=heel_up(-20, 46), leg2=flat(7), arm=hold(27), arm2=arm2, hair=hair).draw(s); floor(s, -34, 54)
    if arrows: arrow(s, [(-12, 38), (-9, 46), (-13.5, 54)][::-1])


def d8():
    hair = "bun"; out = []
    s = new(); chair(s, 17); Side(hip=(0, HY), arm=hold(17), arm2=(-93, -84), hair=hair, **stand()).draw(s); floor(s, -34, 54); out.append(s)
    s = new(); chair(s, 27); Side(hip=(-3, 47.0), torso=90, leg=heel_up(-24, 40), leg2=flat(7), arm=hold(27), arm2=(-93, -84), hair=hair).draw(s); floor(s, -34, 54); out.append(s)
    s = new(); hip_stretch(s, hair, hip=(1, 41.6), torso=92); out.append(s)
    return out, (-35, -2, 55, 107)


def mat(s, x0, x1): s.poly(box(x0, -2.2, x1, 0).buffer(0.3))


def bridge(s, tilt, hair):
    """Shoulders, head and arms stay on the mat. The torso pivots about the shoulders."""
    sh = (-26.5, 6.6); hip = add(sh, d2(tilt, 26.5)); top = add(hip, d2(180 + tilt, 29)); foot = 21.5
    nk = math.degrees(math.atan2(6.9 - top[1], -5.0))
    Side(hip=hip, torso=180 + tilt, neck=nk, head=180, leg=flat(foot), leg2=flat(foot + 2.4), arm=dict(to=(sh[0] + 32.1, 2.4), bend=-1, end=0, hand="flat"), arm2="none", hair=hair).draw(s)
    return sh, hip


def d9():
    hair = "short"; out = []; F = (-52, -4, 46, 46)
    s = new(); mat(s, -50, 44); bridge(s, 0, hair); out.append(s)
    s = new(); mat(s, -50, 44); bridge(s, 12, hair); arrow(s, [(-6, 24), (-6, 37)]); out.append(s)
    s = new(); mat(s, -50, 44); sh, hip = bridge(s, 23.5, hair); u = d2(23.5); n = d2(113.5, 10.5)
    s.line([add(add(sh, n), d2(23.5, 5)), add(add(sh, n), d2(23.5, 48))], w=1.1, dash="1"); out.append(s)
    return out, F


def cradle(torso, curve, neck, head):
    """Hands support the back of the head. The near elbow sits forward of the chest, so the whole arm reads and the face stays clear."""
    t = Side(hip=(0, SH), torso=torso, curve=curve, neck=neck, head=head); u, v = d2(head - 90), d2(head)
    H = lambda x, y: (t.neck_top[0] + u[0] * x + v[0] * y, t.neck_top[1] + u[1] * x + v[1] * y)
    return dict(torso=torso, curve=curve, neck=neck, head=head, arm=dict(el=H(8.6, -7.0), wr=H(-3.9, 3.2), end=head + 12, th=-1), arm2="none")


def d10():
    hair = "bob"; out = []
    s = new(); seated(s, hair, **cradle(90, 0, 90, 90)); floor(s, -26, 42); out.append(s)
    s = new(); seated(s, hair, **cradle(103, -3.4, 116, 118)); floor(s, -26, 42); arc_arrow(s, (2, 56), 41, 84, 112); out.append(s)
    s = new(); seated(s, hair, **cradle(90, 0, 90, 90)); floor(s, -26, 42); arc_arrow(s, (2, 56), 41, 112, 84); out.append(s)
    return out, (-30, -2, 43, 101)


def d11():
    hair = "pony"; out = []; F = (-66, -4, 62, 58)
    def quad(s, arm=None, leg2=None, neck=8, head=4):
        hip = (-15, 28.3); to = 14.2; sh = add(hip, add(d2(to, 26.5), (0, 0)))
        down = dict(to=(sh[0] + .8, 2.6), bend=-1, end=-2, hand="flat")
        Side(hip=hip, torso=to, neck=neck, head=head, arm=arm or down, arm2=dict(down, to=(sh[0] + 2.4, 2.6)), leg=(-90, 180.5, 180), leg2=leg2 or (-88, 180.5, 180), hair=hair).draw(s)
    s = new(); mat(s, -56, 40); quad(s); out.append(s)
    s = new(); mat(s, -56, 40); quad(s, leg2=(176, 176, -106)); arrow(s, [(-56, 11), (-56, 22)]); out.append(s)
    s = new(); mat(s, -56, 40); quad(s, leg2=(176, 176, -106), arm=(8, 8, 6), neck=-16, head=-14); arrow(s, [(40, 15), (40, 27)]); out.append(s)
    return out, F


def window(s, x0, x1, y0, y1):
    s.poly(box(x0, y0, x1, y1).buffer(1.6)); s.poly(box(x0 + 1, y0 + 1, x1 - 1, y1 - 1))
    w = x1 - x0; m = (x0 + x1) / 2
    s.line([(x0 + 1, y0 + 22), (x0 + w * .16, y0 + 29), (x0 + w * .30, y0 + 24), (x0 + w * .52, y0 + 33), (x0 + w * .74, y0 + 24), (x0 + w * .87, y0 + 28), (x1 - 1, y0 + 23)], w=1.0)
    s.poly(Point(x1 - 11, y1 - 10).buffer(3.6, 24), w=1.0)
    bird(s, x0 + 11, y1 - 12); s.poly(box(x0 - 4, y0 - 4.4, x1 + 4, y0 - 1.8).buffer(.4))


def front_bust(s, hair, **k): return Front(hip=(0, HY), legR=("none",), legL=("none",), hair=hair, **k).draw(s)


def d12():
    hair = "bun"; out = []
    s = new(); window(s, -29, 29, 64, 119); t = Scene(); f = front_bust(t, hair)
    # seen from behind: same body, no face, hair covers the head
    t.shapes = [q for q in t.shapes if q.role not in ("eye",)]; s.shapes += t.shapes
    b = f.neck_top; s.poly(affinity.translate(unary_union([affinity.scale(Point(0, 7.6).buffer(1, 48), 6.0, 6.9), Point(0, 15.8).buffer(3.1, 24), box(-3.6, .6, 3.6, 4).buffer(.5)]), *b), fill="#000", w=.8, role="hair"); out.append(s)
    s = new(); front_bust(s, hair, headstyle="left"); arc_arrow(s, (0, 107), 14, 50, 135, ry=5); out.append(s)
    s = new(); front_bust(s, hair, headstyle="right"); arc_arrow(s, (0, 107), 14, 130, 45, ry=5); out.append(s)
    return out, (-35, 52, 35, 122)


def d13():
    hair = "curly"; out = []
    s = new(); walk(s, 0, 11, 90, 14, 12, hair); floor(s, -32, 36); out.append(s)
    s = new(); walk(s, 0, 18, 85, 36, 78, hair, push=42); floor(s, -32, 36)
    for y in (60, 69, 78): s.line([(-35, y), (-24, y)], w=1.1)
    out.append(s)
    s = new(); walk(s, 0, 11, 90, 14, 12, hair); floor(s, -32, 36); out.append(s)
    return out, (-36, -2, 38, 107)


def march(s, hair, far=False, reach=True, x=0):
    """High knee, seen from the side. far=True lifts the far knee and the near arm."""
    up, dn = (2, -92, -10), flat(x)
    # the raised far arm goes straight up, so the neck and head hide it cleanly
    hi, lo = (((97, 91) if far else (89, 90)), (-100, -84)) if reach else ((-60, 14), (-120, -62))
    return Side(hip=(x, HY), torso=90, leg=dn if far else up, leg2=up if far else dn, arm=hi if far else lo, arm2=lo if far else hi, hair=hair, hand="relaxed").draw(s)


def d14():
    hair = "short"; out = []
    s = new(); hip_stretch(s, hair, hip=(1, 41.6), torso=92); out.append(s)
    s = new(); seated(s, hair, **cradle(103, -3.4, 116, 118)); floor(s, -34, 54); arc_arrow(s, (2, 56), 41, 84, 112); out.append(s)
    s = new(); march(s, hair, reach=False); floor(s, -34, 54); out.append(s)
    return out, (-35, -2, 55, 107)


# --- week 3 -----------------------------------------------------------------

def d15():
    hair = "short"; out = []
    s = new(); Side(hip=(0, HY), hair=hair, **stand()).draw(s); floor(s, -26, 34); out.append(s)
    s = new(); march(s, hair); floor(s, -26, 34); arrow(s, [(35, 36), (35, 49)]); out.append(s)
    s = new(); march(s, hair, far=True); floor(s, -26, 34); arrow(s, [(35, 36), (35, 49)]); out.append(s)
    return out, (-32, -2, 40, 119)


def d16():
    hair = "pony"; out = []; c = 20
    s = new(); chair(s, c); Side(hip=(0, HY), arm=(-93, -84), arm2=hold(c), hair=hair, **stand()).draw(s); floor(s, -32, 46); out.append(s)
    lift = (-84, -142, -52)
    s = new(); chair(s, c); Side(hip=(0, HY), leg=lift, leg2=flat(0), arm=(-93, -84), arm2=hold(c), hair=hair).draw(s); floor(s, -32, 46); arrow(s, [(-31, 8), (-31, 21)]); out.append(s)
    # fingertips only: the hand is flat and just touches the chair; the hover belongs to the harder version
    s = new(); chair(s, c); Side(hip=(0, HY), leg=lift, leg2=flat(0), arm=(-93, -84), arm2=dict(to=(c - 9.0, BACK + 3.6), bend=-1, end=-26, hand="flat"), hair=hair).draw(s); floor(s, -32, 46); out.append(s)
    return out, (-34, -2, 46, 107)


def plank_line(foot, tilt, a):
    """Hip and leg for one straight line from the ankles to the head, heels lifted by a degrees."""
    an = grounded(foot, -a, 0) if a else (foot, AY); hip = add(an, d2(tilt, 46.95)); leg = dict(to=an, end=-a, toe=0 if a else None, bend=1); return hip, leg


def wall_push(s, hair, tilt, wx=27, foot=-14, a=8):
    hip, leg = plank_line(foot, tilt, a); sh = add(hip, d2(tilt, 26.5))
    Side(hip=hip, torso=tilt, neck=tilt, head=tilt, arm=dict(to=(wx - 2.6, 72.5), bend=-1, end=88, hand="flat"), leg=leg, leg2=leg, hair=hair).draw(s); wall(s, wx, 112); floor(s, -34, wx); return sh


def d17():
    hair = "short"; out = []
    s = new(); wall_push(s, hair, 80.5); out.append(s)
    s = new(); wall_push(s, hair, 70, a=16); arrow(s, [(-20, 88), (-8, 84)]); out.append(s)
    s = new(); wall_push(s, hair, 80.5); arrow(s, [(-24, 72), (-37, 74)]); out.append(s)
    return out, (-40, -2, 34, 113)


def rise(s, hair):
    """Halfway up from the chair: weight over the feet, arms forward."""
    chair(s, -9); Side(hip=(1.5, 37), torso=54, neck=60, head=72, leg=flat(15.5), leg2=flat(18), arm=(-8, 2), hair=hair).draw(s); floor(s, -20, 50); arrow(s, [(-12, 58), (-9, 72)])


def d18():
    hair = "bob"; out = []
    s = new(); seated(s, hair, hip=(2, SH), torso=88, leg=flat(17), leg2=flat(19.5), arm=dict(to=(17, 37.4), bend=-1, end=-8)); floor(s, -20, 50); out.append(s)
    s = new(); rise(s, hair); out.append(s)
    s = new(); chair(s, -9); Side(hip=(17.2, HY), arm=(-93, -84), hair=hair, **stand(17)).draw(s); floor(s, -20, 50); arrow(s, [(0, 70), (0, 86)]); out.append(s)
    return out, (-22, -2, 62, 107)


def d19():
    hair = "bun"; out = []; F = (-52, -4, 48, 48)
    def lie(s, leg, leg2):
        Side(hip=(0, 6.6), torso=180, neck=177, head=180, arm=(90, 90, 90), arm2=(86, 88, 90), leg=leg, leg2=leg2, hair=hair).draw(s)
    up, up2 = (90, 0, 72), (86, 1, 72); tap = heel_strike(28, 12)
    s = new(); mat(s, -50, 46); lie(s, up, up2); out.append(s)
    s = new(); mat(s, -50, 46); lie(s, tap, up2); arrow(s, [(41, 34), (45, 26), (43, 16)]); out.append(s)
    s = new(); mat(s, -50, 46); lie(s, up, heel_strike(30, 12)); arrow(s, [(44, 12), (46, 20), (43, 28)]); out.append(s)
    return out, F


def calf_raise(s, hair, c=17):
    a = 36; an = grounded(5, -a, 0); hip = (an[0], an[1] + 46.9)
    chair(s, c); Side(hip=hip, leg=dict(to=an, end=-a, toe=0, bend=1), leg2=dict(to=add(an, (.6, 0)), end=-a, toe=0, bend=1), arm=hold(c), hair=hair).draw(s); arrow(s, [(-14, 4), (-14, 15)])


def d20():
    hair = "short"; out = []
    s = new(); chair(s, 17); Side(hip=(0, HY), arm=hold(17), hair=hair, **stand()).draw(s); floor(s, -30, 44); out.append(s)
    s = new(); calf_raise(s, hair); floor(s, -30, 44); out.append(s)
    s = new(); chair(s, 17); f = Side(hip=(0, HY), torso=91, leg=(-84, -158, -74), leg2=flat(0), arm=(-93, -84), arm2=hold(17), hair=hair).draw(s); floor(s, -30, 44)
    arc_arrow(s, add(f.an, (1.8, -9)), 8.2, 70, 305, ry=4.2, head=3.2); out.append(s)
    return out, (-31, -2, 45, 111)


def d21():
    hair = "bob"; out = []
    s = new(); march(s, hair); floor(s, -26, 38); arrow(s, [(35, 36), (35, 49)]); out.append(s)
    s = new(); wall_push(s, hair, 70, a=16); arrow(s, [(-20, 88), (-8, 84)]); out.append(s)
    s = new(); rise(s, hair); out.append(s)
    return out, [(-35, -2, 43, 119), (-41, -2, 37, 119), (-20, -2, 58, 119)]


# --- week 4 -----------------------------------------------------------------

def table_plank(s, hair, tilt, a, foot, line=False):
    tx = 18; hip, leg = plank_line(foot, tilt, a); table(s, tx)
    Side(hip=hip, torso=tilt, neck=tilt, head=tilt + 2, arm=dict(to=(tx + 3.6, TABLE + 2.2), bend=-1, end=0, hand="flat"), leg=leg, leg2=leg, hair=hair).draw(s); floor(s, -58, 60)
    if line: q = add(leg["to"], d2(tilt + 90, 11)); s.line([q, add(q, d2(tilt, 96))], w=1.1, dash="1")


def d22():
    hair = "curly"; out = []
    s = new(); table(s, 18); Side(hip=(-2, HY - 1), torso=68, neck=64, head=62, leg=flat(-2), leg2=flat(-0.6), arm=dict(to=(20.4, TABLE + 3.4), bend=-1, end=-8, hand="flat"), hair=hair).draw(s); floor(s, -36, 60); out.append(s)
    s = new(); table_plank(s, hair, 64, 18, -18); arrow(s, [(-30, 5), (-44, 5)]); out.append(s)
    s = new(); table_plank(s, hair, 50, 34, -36, True); out.append(s)
    return out, (-60, -2, 62, 107)


def cross_crawl(s, hair, far=False):
    up, dn = (22, -84, 0), flat(0); drive, back = (-48, 78, 72), (-142, -64, -50)
    Side(hip=(0, HY), torso=84, curve=2.6, neck=74, head=80, leg=dn if far else up, leg2=up if far else dn, arm=drive if far else back, arm2=back if far else drive, hair=hair).draw(s)


def d23():
    hair = "pony"; out = []
    s = new(); Side(hip=(0, HY), arm=(-64, 72, 76), arm2=(-58, 76, 80), hair=hair, **stand()).draw(s); floor(s, -26, 38); out.append(s)
    s = new(); cross_crawl(s, hair); floor(s, -26, 38); arrow(s, [(36, 42), (36, 56)]); out.append(s)
    s = new(); cross_crawl(s, hair, True); floor(s, -26, 38); arrow(s, [(36, 42), (36, 56)]); out.append(s)
    return out, (-30, -2, 42, 107)


WIDE = dict(legR=(-85, -90), legL=(-95, -90))
WY = AY + 23 + 24 * math.sin(math.radians(85))


def side_bend(s, hair):
    Front(hip=(3, WY), hair=hair, lean=-19, armR=(100, 122), armL=(-112, -96), **WIDE).draw(s); arc_arrow(s, (6, 72), 45, 62, 92)


def crossed_arms(s, hair):
    """Front view, arms folded across the chest. The top hand rests on the opposite upper arm, inside its outline, so the two strokes never merge."""
    shR, shL = (9.3, WY + 26.4), (-9.3, WY + 26.4)
    aR = ik(shR, (-3.4, 66.3), L["upper"], L["fore"], 1)
    aL = ik(shL, (3.4, 64.0), L["upper"], L["fore"], -1)
    Front(hip=(0, WY), hair=hair, twist=1.0, headstyle="front",
          armR=(aR[0], aR[1], 175), armL=(aL[0], aL[1], 8),
          hand="relaxed", thL=-1, **WIDE).draw(s)


def d24():
    hair = "bun"; out = []
    s = new(); Front(hip=(0, WY), hair=hair, armR=(80, 90), armL=(-102, -94), **WIDE).draw(s); floor(s, -32, 32); arrow(s, [(25, 88), (25, 104)]); out.append(s)
    s = new(); side_bend(s, hair); floor(s, -32, 32); out.append(s)
    s = new(); crossed_arms(s, hair); floor(s, -32, 32); arc_arrow(s, (0, 58), 26, 210, 330, ry=8); out.append(s)
    return out, (-35, -2, 35, 121)


def d25():
    hair = "short"; out = []
    def pose(s, hip, a):
        chair(s, 29); Side(hip=hip, leg=heel_up(-18, a), leg2=flat(9), arm=hold(29), arm2=(-94, -84), hair=hair).draw(s); floor(s, -34, 56)
    s = new(); pose(s, (0, 48.0), 40); out.append(s)
    s = new(); pose(s, (-1, 32), 58); arrow(s, [(-22, 74), (-22, 58)]); out.append(s)
    s = new(); pose(s, (0, 48.0), 40); arrow(s, [(-22, 60), (-22, 76)]); out.append(s)
    return out, (-35, -2, 57, 107)


def hip_circles(s, hair):
    """Front view, hands on hips. Legs stand straight, and each shoe meets its shin at a right angle."""
    hy = AY + L["thigh"] + L["shin"]
    Front(hip=(0, hy), hair=hair, square_shoes=True, armR=dict(to=(11.2, hy + 5.4), bend=1, end=205), armL=dict(to=(-11.2, hy + 5.4), bend=-1, end=-25), legR=(-90, -90), legL=(-90, -90)).draw(s)


def figure_four(s, hair, lean):
    """Side view, seated. The floor shin is vertical, so that shoe meets the leg at a right angle. The other ankle rests on the knee, and that shoe is square to its own shin."""
    chair(s, -10)
    hip = (-2.0, SH - (1.2 if lean else 0))
    torso = 74 if lean else 90
    knee_y = AY + L["shin"]
    reach = math.sqrt(L["thigh"] ** 2 - (knee_y - hip[1]) ** 2)
    thigh = ang(hip, (hip[0] + reach, knee_y))
    f = Side(hip=hip, torso=torso, neck=torso - (6 if lean else 0), head=torso - (12 if lean else 2),
             leg=(thigh, -90, 0), leg2="none",
             arm=dict(to=(7.2, 33.8 if not lean else 31.6), bend=-1, end=-12, hand="flat"),
             arm2="none", hair=hair).draw(s)
    # the ankle rests on the knee; the shoe turns square to the crossed shin and stays clear of the supporting leg
    knee = (f.kn[0] - 10.5, f.kn[1] + 14.5)
    ankle = (f.kn[0] - 0.4, f.kn[1] + 6.4)
    g, _, _ = leg_geom(hip, ang(hip, knee), ang(knee, ankle), min(1.0, dist(hip, knee) / L["thigh"]), min(1.0, dist(knee, ankle) / L["shin"]))
    e = lerp(hip, knee, .5)
    # the shorts alone draw the round hip end; two near-equal outlines would print as one heavy ring
    s.poly(g.intersection(half(lerp(hip, e, .5), ang(hip, knee))), role="skin")
    s.poly(capsule(hip, e, 5.8, 4.9).difference(half(e, ang(hip, knee))), role="shorts")
    s.poly(shoe_geom(ankle, ang(knee, ankle) + 90), fill="#000", w=.7, role="shoe")
    floor(s, -32, 48)


def d26():
    hair = "bob"; out = []
    s = new(); hip_circles(s, hair); floor(s, -30, 30); arc_arrow(s, (0, 42), 20, 200, 340, ry=7); out.append(s)
    s = new(); figure_four(s, hair, False); out.append(s)
    s = new(); figure_four(s, hair, True); arrow(s, [(32, 80), (32, 66)]); out.append(s)
    return out, (-32, -2, 52, 107)


def d27():
    hair = "curly"; out = []
    s = new(); Side(hip=(0, HY), torso=91, arm=(98, 91), arm2=(94, 88), hair=hair, **stand()).draw(s); floor(s, -34, 36); arrow(s, [(-15, 98), (-15, 113)]); out.append(s)
    s = new(); Side(hip=(-10, 48.2), torso=24, neck=22, head=26, arm=dict(to=(7, 31), bend=-1, end=-74), leg=flat(0), leg2=flat(1.2), hair=hair).draw(s); floor(s, -34, 36); arrow(s, [(-14, 66), (-27, 61)]); out.append(s)
    s = new(); Side(hip=(0, HY), torso=91, neck=91, head=92, arm=(-93, -84), hair=hair, **stand()).draw(s); floor(s, -34, 36); arrow(s, [(22, 58), (27, 74), (20, 90)]); out.append(s)
    return out, (-36, -2, 38, 121)


def d28():
    hair = "short"; out = []
    s = new(); rise(s, hair); out.append(s)
    s = new(); calf_raise(s, hair); floor(s, -30, 44); out.append(s)
    s = new(); side_bend(s, hair); floor(s, -32, 32); out.append(s)
    return out, [(-20, -2, 60, 119), (-33, -2, 47, 119), (-40, -2, 40, 119)]


def d29():
    hair = "pony"; out = []
    s = new(); chest_lift(s, hair); floor(s, -20, 24); out.append(s)
    s = new(); wall_push(s, hair, 70, a=16); arrow(s, [(-20, 88), (-8, 84)]); out.append(s)
    s = new(); march(s, hair, reach=False); floor(s, -26, 38); arrow(s, [(35, 36), (35, 49)]); out.append(s)
    return out, [(-35, -2, 43, 113), (-41, -2, 37, 113), (-35, -2, 43, 113)]


def d30():
    hair = "bun"; out = []; F = (-42, -2, 68, 142)
    s = new(); walk(s, 4, 13, 89, 20, 18, hair); floor(s, -42, 68); cloud(s, 34, 122); bush(s, 48, 8); out.append(s)
    s = new(); tree(s, 32, k=.9); Side(hip=(-20, HY), torso=91, neck=98, head=112, arm=(-96, -86), hair=hair, **stand(-20)).draw(s); floor(s, -42, 68); bird(s, -8, 126); out.append(s)
    s = new(); Front(hip=(10, WY), hair=hair, armR=(48, 66), armL=(132, 114), **WIDE).draw(s); floor(s, -42, 68)
    for a in (62, 90, 118): p = add((10, 100), d2(a, 24)); s.line([p, add(p, d2(a, 8))], w=1.2)
    cloud(s, -26, 120); out.append(s)
    return out, F


ALL = {1: d1, 2: d2_, 3: d3, 4: d4, 5: d5, 6: d6, 7: d7, 8: d8, 9: d9, 10: d10, 11: d11, 12: d12, 13: d13, 14: d14, 15: d15, 16: d16, 17: d17, 18: d18, 19: d19, 20: d20,
       21: d21, 22: d22, 23: d23, 24: d24, 25: d25, 26: d26, 27: d27, 28: d28, 29: d29, 30: d30}
BUST = (1, 4, 12)   # days drawn from the waist up; the panel edge crops the body
ZOOM = {4: 2.7}     # days whose small details need a larger scale than the usual limit


def panel_svg(day, width=351, height=150):
    scenes, frame = ALL[day]()
    return strip_svg(scenes, width, height, frame=frame, clip=f"d{day}" if day in BUST else None, zoom=ZOOM.get(day, 2.3))[0]


if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "illustrations"
    os.makedirs(out, exist_ok=True)
    for d in ALL:
        open(f"{out}/day{d:02d}.svg", "w").write(panel_svg(d))
