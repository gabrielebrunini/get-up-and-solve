"""Draws every puzzle and its answer as SVG from puzzles.json, so the two can never disagree. Units are points."""
import functools, html, math, os, re

W = 351.0
AT = 'font-family="Atkinson Hyperlegible"'
NS = 'font-family="Nunito Sans"'


def svg(w, h, body, cls=""):
    return f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.2f}pt" height="{h:.2f}pt">{body}</svg>'


def T(x, y, s, fs, anchor="middle", bold=False, fam=AT, fill="#000", extra=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" {fam} font-size="{fs}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" fill="{fill}" {extra}>{html.escape(str(s))}</text>'


def L(d, w=1.25, extra=""):
    return f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def mid(fs): return fs * .345


# ------------------------------------------------------------------ mazes

def rect_walls(p, c, ox, oy):
    w, h = p["w"], p["h"]; lk = {frozenset(map(tuple, l)) for l in p["links"]}; d = []
    for y in range(h + 1):
        run = None
        for x in range(w + 1):
            wall = x < w and (y in (0, h) or frozenset(((x, y - 1), (x, y))) not in lk)
            if (y == 0 and x == 0) or (y == h and x == w - 1): wall = False
            if wall and run is None: run = x
            if not wall and run is not None: d.append(f"M{ox + run * c:.2f} {oy + y * c:.2f}H{ox + x * c:.2f}"); run = None
    for x in range(w + 1):
        run = None
        for y in range(h + 1):
            wall = y < h and (x in (0, w) or frozenset(((x - 1, y), (x, y))) not in lk)
            if wall and run is None: run = y
            if not wall and run is not None: d.append(f"M{ox + x * c:.2f} {oy + run * c:.2f}V{oy + y * c:.2f}"); run = None
    return "".join(d)


def tri(x, y, s=5, up=False):
    k = -1 if up else 1
    return f'<path d="M{x - s:.1f} {y - k * s * .7:.1f}H{x + s:.1f}L{x:.1f} {y + k * s * .9:.1f}Z" fill="#000"/>'


def maze(p, day, ans=False, maxw=W, maxh=392):
    if p["shape"] == "polar": return polar(p, ans, maxw, maxh)
    w, h = p["w"], p["h"]; phone = day == 1 and not ans; px, py = (22, 30) if phone else (1.5, 13)
    if ans: py = 1
    c = min((maxw - 2 * px) / w, (maxh - 2 * py) / h); tw, th = c * w + 2 * px, c * h + 2 * py
    b = L(rect_walls(p, c, px, py), 1 if ans else 1.5)
    if ans: b += L("M" + "L".join(f"{px + (x + .5) * c:.2f} {py + (y + .5) * c:.2f}" for x, y in p["path"]), 1.6 if w > 12 else 2.2)
    else:
        b += tri(px + c / 2, py - 8) + tri(px + (w - .5) * c, py + h * c + 8)
        if phone:
            # phone body, broken where the path enters and leaves
            x1, x2 = px + c * .1, px + c * .9; e1, e2 = px + (w - .9) * c, px + (w - .1) * c
            b += L(f"M{x2 + 5:.1f} 2H{tw - 24:.1f}Q{tw - 2:.1f} 2 {tw - 2:.1f} 24V{th - 24:.1f}Q{tw - 2:.1f} {th - 2:.1f} {tw - 24:.1f} {th - 2:.1f}H{e2 + 1:.1f}M{e1 - 5:.1f} {th - 2:.1f}H24Q2 {th - 2:.1f} 2 {th - 24:.1f}V24Q2 2 {x1 - 1:.1f} 2", 2.5)
            b += L(f"M{tw / 2 - 20:.1f} 15H{tw / 2 + 20:.1f}", 3) + f'<circle cx="{tw / 2:.1f}" cy="{th - 15:.1f}" r="7" fill="none" stroke="#000" stroke-width="1.5"/>'
    return svg(tw, th, b)


def polar(p, ans, maxw, maxh):
    R, cnt = p["rings"], p["cnt"]; lk = {frozenset(map(tuple, l)) for l in p["links"]}
    pad = 1 if ans else 14; rad = min(maxw, maxh) / 2 - pad; k = rad / (R - .35); C = rad + pad
    ro = lambda r: k * (r + .65)
    pt = lambda r, a: (C + r * math.sin(a), C - r * math.cos(a)); d = []
    for r in range(R):
        n = cnt[r]
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            if r and frozenset(((r, i), (r, (i + 1) % n))) not in lk:
                (x, y), (u, v) = pt(ro(r - 1), a1), pt(ro(r), a1); d.append(f"M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}")
            if r:
                par = (r - 1, i * cnt[r - 1] // n)
                if frozenset(((r, i), par)) not in lk:
                    (x, y), (u, v) = pt(ro(r - 1), a0), pt(ro(r - 1), a1); d.append(f"M{x:.2f} {y:.2f}A{ro(r - 1):.2f} {ro(r - 1):.2f} 0 0 1 {u:.2f} {v:.2f}")
            if r == R - 1 and i: (x, y), (u, v) = pt(ro(r), a0), pt(ro(r), a1); d.append(f"M{x:.2f} {y:.2f}A{ro(r):.2f} {ro(r):.2f} 0 0 1 {u:.2f} {v:.2f}")
    b = L("".join(d), 1 if ans else 1.4)
    cen = lambda c: (C, C) if c[0] == 0 else pt((ro(c[0]) + ro(c[0] - 1)) / 2, 2 * math.pi * (c[1] + .5) / cnt[c[0]])
    if ans: b += L("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in map(cen, p["path"])), 1.5)
    else:
        x, y = pt(rad + 8, math.pi / cnt[-1]); b += tri(x, y)
        s = k * .5; b += '<path d="M' + "L".join(f"{C + (s if i % 2 == 0 else s * .45) * math.sin(i * math.pi / 5):.2f} {C - (s if i % 2 == 0 else s * .45) * math.cos(i * math.pi / 5):.2f}" for i in range(10)) + 'Z" fill="#000"/>'
    return svg(2 * C, 2 * C, b)


# ------------------------------------------------------------------ letters and grids

DV = dict(E=(1, 0), S=(0, 1), SE=(1, 1), NE=(1, -1), W=(-1, 0), N=(0, -1), NW=(-1, -1), SW=(-1, 1))


def wordsearch(p, day, ans=False):
    n = p["n"]
    if ans:
        c = 8.7; on = {}; b = ""
        for w, (x, y, d) in p["pos"].items():
            dx, dy = DV[d]
            for i, ch in enumerate(w): on[(x + dx * i, y + dy * i)] = ch
            m = len(w) - 1; ln = math.hypot(dx, dy); ex, ey = dx / ln * 2.2, dy / ln * 2.2
        for y in range(n):
            for x in range(n):
                cx, cy = (x + .5) * c, (y + .5) * c
                b += T(cx, cy + 3.1, on[(x, y)], 9, bold=True) if (x, y) in on else f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r=".7" fill="#000"/>'
        return svg(n * c, n * c, b)
    c = min(W / n, 26.5 if n < 13 else 25); g = n * c; ox = (W - g) / 2
    b = f'<rect x="{ox + .75:.2f}" y=".75" width="{g - 1.5:.2f}" height="{g - 1.5:.2f}" rx="8" fill="none" stroke="#000" stroke-width="1.5"/>'
    for y, row in enumerate(p["grid"]):
        for x, ch in enumerate(row): b += T(ox + (x + .5) * c, (y + .5) * c + 5.2, ch, 15)
    ws = sorted(p["words"]); cols = 4; rows = math.ceil(len(ws) / cols); y0 = g + 18
    for i, w in enumerate(ws): b += T(4 + (i // rows) * (W / cols), y0 + (i % rows) * 13.5, w, 11, "start")
    return svg(W, y0 + (rows - 1) * 13.5 + 5, b)


def grid(n, c, thick, ox=1.25, oy=1.25, tw=2.5, lw=1):
    b = ""
    for i in range(n + 1):
        for v in (0, 1):
            if v and i % thick[1] == 0 or not v and i % thick[0] == 0: continue
            b += L(f"M{ox + i * c:.2f} {oy:.2f}V{oy + n * c:.2f}" if v else f"M{ox:.2f} {oy + i * c:.2f}H{ox + n * c:.2f}", lw)
    for i in range(0, n + 1, thick[1]): b += L(f"M{ox + i * c:.2f} {oy:.2f}V{oy + n * c:.2f}", tw)
    for i in range(0, n + 1, thick[0]): b += L(f"M{ox:.2f} {oy + i * c:.2f}H{ox + n * c:.2f}", tw)
    return b


def sudoku(p, day, ans=False):
    n = p["n"]; c = (10.9 if ans else (W - 2.5) / 9 if n == 9 else 50); o = 1.25; b = grid(n, c, (p["br"], p["bc"]), tw=1.6 if ans else 2.5)
    fs = 9 if ans else 22 if n == 9 else 26
    for r in range(n):
        for k in range(n):
            v = p["sol"][r][k] if ans else p["grid"][r][k]
            if v: b += T(o + (k + .5) * c, o + (r + .5) * c + mid(fs), v, fs, bold=ans and bool(p["grid"][r][k]))
    return svg(n * c + 2.5, n * c + 2.5, b)


def nonogram(p, day, ans=False):
    pic = p["pic"]; n = len(pic)
    if ans:
        c = {8: 8, 10: 7.5, 12: 7}[n]; b = grid(n, c, (n, n), tw=1.2)
        for r in range(n):
            for k in range(n):
                if pic[r][k] == "#": b += f'<rect x="{1.25 + k * c:.2f}" y="{1.25 + r * c:.2f}" width="{c}" height="{c}" fill="#000"/>'
        return svg(n * c + 2.5, n * c + 2.5, b)
    mr = max(map(len, p["rows"])); mc = max(map(len, p["cols"])); fs = 15 if n < 12 else 14
    wide = max(max(q) for q in p["rows"]) > 9; lw, th = mr * 15 + (13 if wide else 8), mc * 17 + 6; c = min((W - lw - 2.5) / n, (376 - th - 2.5) / n, 34); b = grid(n, c, (n, n) if n == 8 else (5, 5) if n == 10 else (4, 4), lw, th, 2.2)
    for r, cl in enumerate(p["rows"]):
        for i, v in enumerate(reversed(cl)): b += T(lw - (14 if wide else 11) - i * 15, th + (r + .5) * c + mid(fs), v, fs)
    for k, cl in enumerate(p["cols"]):
        for i, v in enumerate(reversed(cl)): b += T(lw + (k + .5) * c, th - 8 - i * 17, v, fs)
    return svg(lw + n * c + 1.5, th + n * c + 1.5, b)


def grid_key(clue="2 1", row="##.#."):
    """The small worked example above each picture grid."""
    c = 15; x0 = 30; b = "".join(T(9 + i * 13, 13, v, 13) for i, v in enumerate(clue.split()))
    b += "".join(f'<rect x="{x0 + i * c}" y="1" width="{c}" height="{c}" fill="{"#000" if ch == "#" else "#fff"}" stroke="#000" stroke-width="1"/>' for i, ch in enumerate(row))
    return svg(x0 + 5 * c + 1.5, 17.5, b).replace("<svg", '<svg style="flex:none"', 1)


def crypto(p, day, ans=False):
    if ans: return None
    words = p["cipher"].split(" "); hint = dict(map(tuple, p["hints"])); c = 18.5; gap = 13; rows = [[]]; x = 0
    for w in words:
        ww = sum(c if ch.isalpha() else 7 for ch in w)
        if x and x + gap + ww > W: rows.append([]); x = 0
        rows[-1].append((x + (gap if x else 0), w)); x += (gap if x else 0) + ww
    b = ""; rh = 62
    for r, row in enumerate(rows):
        y = r * rh
        for x0, w in row:
            x = x0
            for ch in w:
                if ch.isalpha():
                    b += L(f"M{x + 2:.1f} {y + 27:.1f}H{x + c - 2:.1f}", 1.4) + T(x + c / 2, y + 44, ch, 14)
                    if ch in hint: b += T(x + c / 2, y + 22, hint[ch], 17, bold=True)
                    x += c
                else: b += T(x + 3, y + 25 if ch in ".,!?'" else y + 25, ch, 17); x += 7
    y = len(rows) * rh + 8
    b += T(0, y + 8, "Your key", 11, "start", True, NS)
    ks = 27
    for i in range(26):
        x = (i % 13) * ks; yy = y + 18 + (i // 13) * 52; ch = chr(65 + i)
        b += f'<rect x="{x + .6:.1f}" y="{yy:.1f}" width="{ks - 1.2:.1f}" height="44" rx="3" fill="none" stroke="#000" stroke-width="1"/>' + T(x + ks / 2, yy + 14, ch, 12) + L(f"M{x + 5:.1f} {yy + 19:.1f}H{x + ks - 5:.1f}", 1)
        if ch in hint: b += T(x + ks / 2, yy + 37, hint[ch], 15, bold=True)
    return svg(W, y + 18 + 98, b)


def ladder(p, day, ans=False):
    if ans: return None
    ws = p["words"]; n = len(ws[0]); c = 30 if len(ws) <= 6 else 27; rh = min(58, 392 / len(ws)); bh = c; b = ""; ox = 8
    b += L(f"M{ox - 5} 0V{len(ws) * rh - 4:.1f}M{ox + n * c + 5:.1f} 0V{len(ws) * rh - 4:.1f}", 2.2)
    for i, w in enumerate(ws):
        y = i * rh + 4; end = i in (0, len(ws) - 1)
        for j, ch in enumerate(w):
            b += f'<rect x="{ox + j * c + 1:.1f}" y="{y:.1f}" width="{c - 2:.1f}" height="{bh:.1f}" rx="3" fill="none" stroke="#000" stroke-width="1.25"/>'
            if end: b += T(ox + (j + .5) * c, y + bh / 2 + mid(18), ch, 18, bold=True)
        if not end: assert _font().getlength(p["clues"][i - 1]) * 12.5 / 95 < W - ox - n * c - 16, p["clues"][i - 1]
        if not end: b += T(ox + n * c + 16, y + bh / 2 + 4, p["clues"][i - 1], 12.5, "start")
    return svg(W, len(ws) * rh, b)


def logic(p, day, ans=False):
    if ans: return None
    P = p["people"]; C = list(p["cats"].items()); n = len(P); cs = 25 if n == 3 else 22; lw = 44; lab = 92; gw = n * cs
    b = ""
    for ci, (cn, items) in enumerate(C):
        ox = lw + ci * (gw + 6) + 1
        for i, it in enumerate(items):
            x = ox + (i + .5) * cs + 4; b += f'<g transform="translate({x:.1f} {lab - 5}) rotate(-90)">' + T(0, 0, it[0].upper() + it[1:], 11, "start") + "</g>"
        for i in range(n + 1): b += L(f"M{ox + i * cs:.1f} {lab}V{lab + n * cs}", 1.8 if i in (0, n) else 1) + L(f"M{ox:.1f} {lab + i * cs}H{ox + gw:.1f}", 1.8 if i in (0, n) else 1)
    for i, q in enumerate(P): b += T(lw - 5, lab + (i + .5) * cs + 4, q, 12, "end", True)
    x0 = lw + 2 * gw + 26
    b += T(x0, 12, "Mark X for no", 11, "start") + T(x0, 26, "and O for yes.", 11, "start")
    heads = ["Name"] + ([("Phone went in"), ("Evening")] if n == 3 else ["Walked at", "Saw"])
    y = lab + n * cs + 16; g = svg(W, y - 8, b)
    clues = "".join(f"<li>{html.escape(c)}</li>" for c in p["clues"])
    t = "".join("<tr><td><b>" + q + "</b></td><td></td><td></td></tr>" for q in P)
    return f'{g}<ol class="clues">{clues}</ol><table class="ans"><tr>' + "".join(f"<th>{h}</th>" for h in heads) + f"</tr>{t}</table>"


# ------------------------------------------------------------------ drawing pages

def dots(p, day, ans=False):
    if ans:
        q = [c for l in p["strokes"] for c in l]; x0, y0 = min(c[0] for c in q), min(c[1] for c in q); k = 104 / (max(c[0] for c in q) - x0); h = (max(c[1] for c in q) - y0) * k
        return svg(107, h + 3, L("".join("M" + "L".join(f"{1.5 + (x - x0) * k:.2f} {1.5 + (y - y0) * k:.2f}" for x, y in l) for l in p["strokes"]), 1.3))
    b = ""; ys = [q[1] for q in p["pts"]] + [l[2] for l in p["labels"]]; top, bot = min(ys) - 9, max(ys) + 9
    for x, y, r in p["pts"]:
        b += f'<circle cx="{x}" cy="{y}" r="1.8" fill="#000"/>'
        if r: b += f'<circle cx="{x}" cy="{y}" r="4.3" fill="none" stroke="#000" stroke-width="1.1"/>'
    for t, x, y in p["labels"]: b += T(x, y + 3.1, t, 9)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.1f} 351 {bot - top:.1f}" width="351pt" height="{bot - top:.1f}pt">{b}</svg>'


def symmetry(p, day, ans=False):
    w, h = p["w"], p["h"]; c = min(W / (2 * w), 392 / h); g = c * h; X = W / 2; b = ""
    for i in range(2 * w + 1):
        for j in range(h + 1): b += f'<circle cx="{X + (i - w) * c:.1f}" cy="{2 + j * c:.1f}" r=".8" fill="#000"/>'
    for l in p["lines"]: b += L("M" + "L".join(f"{X - x * c:.2f} {2 + y * c:.2f}" for x, y in l), 1.8)
    b += L(f"M{X} 0V{g + 4:.1f}", 1.25, 'stroke-dasharray="5 4"')
    return svg(W, g + 5, b)


def doodle(p, day, ans=False):
    b = ""; bw, bh = 170, 114
    for i, q in enumerate(p["boxes"]):
        x, y = (i % 2) * (W - bw - 1) + .7, (i // 2) * (bh + 22) + .7
        b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 1}" height="{bh}" rx="6" fill="none" stroke="#000" stroke-width="1.25"/>'
        for l in q: b += L("M" + "L".join(f"{x + a + 6:.1f} {y + c:.1f}" for a, c in l), 2.2)
        b += L(f"M{x + 34:.1f} {y + bh + 15:.1f}H{x + bw - 2:.1f}", 1) + T(x, y + bh + 14, "Title", 10, "start")
    return svg(W, 3 * (bh + 22) + 2, b)


# ------------------------------------------------------------------ quick breaks (351 x about 200)

def scramble(p, day, ans=False):
    """Letter pitch and box size come from the longest word, so the letters can never reach the boxes."""
    if ans: return None
    b = ""; rh = 43; n = max(len(w) for _, w in p["items"]); gap = 20
    lp = min(17.5, (W - gap) / n * .44); c = min(21.5, (W - gap) / n - lp); fs = min(16, lp * .98)
    for i, (s, w) in enumerate(p["items"]):
        y = i * rh; x0 = n * lp + gap; assert len(s) * lp < x0 - 8
        for j, ch in enumerate(s): b += T((j + .5) * lp, y + 26, ch, round(fs, 1), bold=True)
        for j in range(len(w)): b += f'<rect x="{x0 + j * c + 1:.1f}" y="{y + 7}" width="{c - 2.5:.1f}" height="26" rx="3" fill="none" stroke="#000" stroke-width="1.2"/>'
    return svg(W, len(p["items"]) * rh, b)


def vowels(p, day, ans=False):
    if ans: return None
    b = ""; rh = 36; c = 25
    for i, (s, w) in enumerate(p["items"]):
        x0 = (W - len(s) * c) / 2
        for j, ch in enumerate(s):
            x = x0 + j * c
            if ch == "_": b += f'<rect x="{x + 1.5:.1f}" y="{i * rh + 3}" width="{c - 3}" height="28" rx="3" fill="none" stroke="#000" stroke-width="1.25"/>'
            else: b += T(x + c / 2, i * rh + 24, ch, 19, bold=True)
    return svg(W, len(p["items"]) * rh, b)


def pyramid(p, day, ans=False):
    lv = p["levels"]; n = len(lv); cw, ch = ((20, 13) if ans else (min(64, (W - 3) / n), 37)); g = {tuple(x) for x in p["given"]}; b = ""
    fs = 9 if ans else 18
    for r, row in enumerate(lv):
        for c, v in enumerate(row):
            x = 1 + c * cw + r * cw / 2; y = 1 + (n - 1 - r) * ch
            b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch}" fill="none" stroke="#000" stroke-width="{1 if ans else 1.4}"/>'
            if ans or (r, c) in g: b += T(x + cw / 2, y + ch / 2 + mid(fs), v, fs, bold=(r, c) in g)
    return svg(n * cw + 2, n * ch + 2, b)


GOAL = {
    "lamp": "M6 16L10 2H20L24 16ZM15 16V30M9 30H21",
    "phone": "M8 1H21Q24 1 24 4V28Q24 31 21 31H8Q5 31 5 28V4Q5 1 8 1ZM12 26H17",
    "kite": "M15 1L25 12L15 24L5 12ZM15 1V24M5 12H25M15 24C10 28 20 29 14 33",
    "plug": "M8 10H22V18Q22 24 15 24Q8 24 8 18ZM11 10V3M19 10V3M15 24V32",
    "boat": "M3 23H27L22 31H8ZM15 23V2L25 18H15M15 5L6 18H15",
}


def tangle(p, day, ans=False, goal="lamp"):
    if ans: return None
    n = p["n"]; lx, rx = 22, 34; k = (W - lx - rx) / p["w"]; b = ""
    for i, c in enumerate(p["curves"]):
        b += L("M" + "L".join(f"{lx + x * k:.2f} {y:.2f}" for x, y in c), 1.7)
        y = c[0][1]; b += f'<circle cx="11" cy="{y:.1f}" r="9" fill="#000"/>' + T(11, y + 4.1, "ABCDEFGH"[i], 11.5, bold=True, fill="#fff")
    for e in range(n):
        y = 12 + e * (p["h"] - 24) / (n - 1)
        if e == p["goal"]: g = min(max(y - 16, 0), p["h"] - 34); b += f'<g transform="translate({W - 31:.1f} {g:.1f})">{L(GOAL[goal], 1.5)}</g>'
        else: b += L(f"M{W - rx + 1:.1f} {y - 4.5:.1f}V{y + 4.5:.1f}", 2)
    return svg(W, p["h"], b)


def futoshiki(p, day, ans=False):
    n = p["n"]; c, gp = (12, 0) if ans else (36, 17); s = c + gp; b = ""; g = {(r, k): v for r, k, v in p["given"]}; fs = 9 if ans else 20
    for r in range(n):
        for k in range(n):
            x, y = 1 + k * s, 1 + r * s
            b += f'<rect x="{x:.1f}" y="{y:.1f}" width="{c}" height="{c}" rx="{0 if ans else 4}" fill="none" stroke="#000" stroke-width="{1 if ans else 1.5}"/>'
            v = p["sol"][r][k] if ans else g.get((r, k))
            if v: b += T(x + c / 2, y + c / 2 + mid(fs), v, fs, bold=(r, k) in g)
    if not ans:
        for r1, c1, r2, c2 in p["signs"]:
            mx = 1 + (c1 + c2) / 2 * s + c / 2; my = 1 + (r1 + r2) / 2 * s + c / 2; t = 4.5
            dx, dy = c1 - c2, r1 - r2
            if dx: b += L(f"M{mx - dx * t:.1f} {my - t}L{mx + dx * t:.1f} {my}L{mx - dx * t:.1f} {my + t}", 1.8)
            else: b += L(f"M{mx - t} {my - dy * t:.1f}L{mx} {my + dy * t:.1f}L{mx + t} {my - dy * t:.1f}", 1.8)
    return svg(2 + n * s - gp, 2 + n * s - gp, b)


def sunmoon(v, x, y, r, w=1.25):
    if v: return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .5:.1f}" fill="none" stroke="#000" stroke-width="{w}"/>' + L("".join(f"M{x + r * .74 * math.cos(a):.1f} {y + r * .74 * math.sin(a):.1f}L{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}" for a in [i * math.pi / 4 for i in range(8)]), w)
    q = r * .85; return f'<path d="M{x + q * .35:.1f} {y - q:.1f}A{q:.1f} {q:.1f} 0 1 0 {x + q * .35:.1f} {y + q:.1f}A{q * 1.15:.1f} {q * 1.15:.1f} 0 0 1 {x + q * .35:.1f} {y - q:.1f}Z" fill="#000"/>'


def binary(p, day, ans=False):
    n = p["n"]; c = 11.5 if ans else 33.5; g = {(r, k): v for r, k, v in p["given"]}; b = grid(n, c, (n, n), tw=1.2 if ans else 2)
    for r in range(n):
        for k in range(n):
            v = p["sol"][r][k] if ans else g.get((r, k))
            if v is not None: b += sunmoon(v, 1.25 + (k + .5) * c, 1.25 + (r + .5) * c, 4.6 if ans else 11, 1 if ans else 1.5)
    return svg(n * c + 2.5, n * c + 2.5, b)


FN = dict(maze=maze, wordsearch=wordsearch, sudoku=sudoku, nonogram=nonogram, cryptogram=crypto, ladder=ladder, logic=logic, dots=dots, symmetry=symmetry, doodle=doodle, scramble=scramble, vowels=vowels, pyramid=pyramid, tangle=tangle, futoshiki=futoshiki, binary=binary)


def draw(p, day, goal=None):
    return FN[p["type"]](p, day, **({"goal": goal} if p["type"] == "tangle" else {}))


@functools.lru_cache
def _font():
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build/fonts/AtkinsonHyperlegible-Bold.ttf"), 95)


def wrap_lines(s, w):
    n, x = 1, 0; sp = _font().getlength(" ") / 10
    for word in s.split():
        k = _font().getlength(word) / 10
        if x and x + sp + k > w - 2: n += 1; x = k
        else: x += (sp if x else 0) + k
    return n


def answer(p, day):
    """(width, height, html) of the answer, or None for drawing pages."""
    t = p["type"]
    if t in ("symmetry", "doodle"): return None

    def txt(w, lines):
        n = sum(wrap_lines(re.sub("<.*?>", "", l), w) for l in lines)
        return w, 13 * n + 1, '<div class="stx">' + "<br>".join(lines) + "</div>"
    if t == "cryptogram": return txt(171, [html.escape(p["plain"])])
    if t == "ladder": return txt(171, [", ".join(p["words"])])
    if t in ("scramble", "vowels"): return txt(171, [", ".join(w for _, w in p["items"])])
    if t == "tangle": return txt(60, [f"Line {'ABCDEFGH'[p['start']]}"])
    if t == "logic": return txt(171, [f"<b>{q}</b>: " + ", ".join(a.values()) for q, a in p["answer"].items()])
    g = maze(p, day, True, 104, 124) if t == "maze" else FN[t](p, day, True)
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', g).groups()); return w, h, g
