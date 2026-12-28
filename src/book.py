"""Builds the interior: HTML, then PDF through headless Chrome, then grayscale through Ghostscript."""
import html, json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import config as cfg, moves, icons, rig, flatfig
from config import first_page
from content import *
from puzzles import STARS, MINUTES
from render_puzzles import draw, answer, grid_key, L, T

P = {k: {int(d): v for d, v in x.items()} for k, x in json.load(open(f"{ROOT}/puzzles/puzzles.json")).items()}
esc = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False)).replace("'", "&rsquo;")


def q(s): return re.sub(r'"(.+?)"', r"&ldquo;\1&rdquo;", esc(s))


F = f"file://{ROOT}/build/fonts/"
FONTS = "".join(f"@font-face{{font-family:'{n}';src:url({F}{f}.ttf);font-weight:{w};font-style:{s}}}" for n, f, w, s in [
    ("Source Serif 4", "SourceSerif4-Regular", 400, "normal"), ("Source Serif 4", "SourceSerif4-Bold", 700, "normal"), ("Source Serif 4", "SourceSerif4-Italic", 400, "italic"),
    ("Nunito Sans", "NunitoSans-Regular", 400, "normal"), ("Nunito Sans", "NunitoSans-SemiBold", 600, "normal"), ("Nunito Sans", "NunitoSans-Bold", 700, "normal"), ("Nunito Sans", "NunitoSans-ExtraBold", 800, "normal"), ("Nunito Sans", "NunitoSans-Black", 900, "normal"),
    ("Atkinson Hyperlegible", "AtkinsonHyperlegible-Regular", 400, "normal"), ("Atkinson Hyperlegible", "AtkinsonHyperlegible-Bold", 700, "normal")])
CSS = FONTS + """
@page{size:6in 9in;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font:11pt/14.3pt 'Source Serif 4';color:#000;background:#fff;font-kerning:normal}
.page{width:6in;height:9in;position:relative;overflow:hidden;break-after:page}
.live{position:absolute;top:.6in;height:7.8in;width:4.875in;display:flex;flex-direction:column}
.odd .live{left:.625in}.even .live{left:.5in}
.fol{position:absolute;bottom:0;font:600 9pt/9pt 'Nunito Sans'}.odd .fol{right:0}.even .fol{left:0}
h1,h2,h3,.ns{font-family:'Nunito Sans'}
h1{text-indent:1pt;font-weight:900;font-size:25pt;line-height:27pt;letter-spacing:-.3pt}
.band{background:#000;color:#fff;font:800 11pt/11pt 'Nunito Sans';letter-spacing:.7pt;padding:6.5pt 9pt;display:flex;justify-content:space-between;border-radius:4pt;flex:none}
.band.big{padding:10pt 11pt 11pt;display:block}.band.big .l{display:flex;justify-content:space-between;align-items:baseline}
.band.big .l b{font-size:19pt;line-height:20pt;font-weight:900;letter-spacing:.4pt}.band.big p{font:600 11pt/14pt 'Nunito Sans';letter-spacing:0;margin-top:3pt}
.rule{display:flex;gap:11pt;margin-top:9pt;align-items:flex-start}.rule .t{flex:1}.rule svg{flex:none;margin-top:2pt}
.lab{font:800 9.5pt/12pt 'Nunito Sans';letter-spacing:.8pt;text-transform:uppercase}
.rl{font:800 15pt/18pt 'Nunito Sans';margin:1pt 0 4pt}
ul.how{list-style:none;margin-top:4pt}ul.how li{padding-left:12pt;position:relative;margin-top:1.5pt}ul.how li:before{content:"";position:absolute;left:1pt;top:5.4pt;width:4.4pt;height:4.4pt;border-radius:50%;background:#000}
.menu{display:grid;grid-template-columns:1fr 1fr;gap:3pt 8pt;margin-top:5pt;font:600 11pt/13pt 'Nunito Sans'}
.menu>div{padding-left:16pt;text-indent:-16pt}.bx{text-indent:0;display:inline-block;width:10pt;height:10pt;border:1.5pt solid #000;border-radius:2pt;margin-right:6pt;vertical-align:-1.2pt;flex:none}
.hr{border-top:1.5pt solid #000;margin:9pt 0 7pt}
.mv{font:900 16pt/18pt 'Nunito Sans';margin:1pt 0 2pt}
.tags{font:600 10pt/13pt 'Nunito Sans'}.tags b{font-weight:800}
.ill{margin:6pt 0 4pt;flex:0 1 auto;line-height:0;text-align:center}
ol.st{list-style:none}ol.st li{padding-left:18pt;position:relative;margin-top:2pt}ol.st li b{position:absolute;left:0;font:900 11pt/14.3pt 'Nunito Sans'}
.dose{border:1.5pt solid #000;border-radius:5pt;padding:5pt 8pt;margin-top:6pt;font:700 11pt/14pt 'Nunito Sans'}
.vr{margin-top:5pt}.vr p{margin-top:1.5pt}.vr b,.care b{font-family:'Nunito Sans';font-weight:800}
.pt{font:900 21pt/24pt 'Nunito Sans';margin-top:8pt;display:flex;justify-content:space-between;align-items:center;gap:8pt}
.meta{font:700 10pt/14pt 'Nunito Sans';white-space:nowrap;text-align:right;display:flex;gap:7pt;align-items:center}
.ins{margin:3pt 0 0;font-size:11.5pt;line-height:15pt}
.pz{flex:1;display:flex;align-items:center;justify-content:center;flex-direction:column;min-height:0;padding:7pt 0}
.quip{font-style:italic;text-align:center;margin-bottom:3pt}
.ft{font:700 9.5pt/12pt 'Nunito Sans';text-align:center;height:12pt;padding:0 24pt}
ol.clues{align-self:stretch;margin:6pt 0 0 15pt}ol.clues li{padding-left:3pt;font-size:11pt;line-height:14.6pt}
table.ans{border-collapse:collapse;align-self:stretch;margin-top:9pt;font:400 11pt/14pt 'Nunito Sans'}table.ans td,table.ans th{border:1.5pt solid #000;height:18pt;padding:0 6pt;text-align:left}table.ans tr>*:first-child{width:60pt}
.ck{display:grid;grid-template-columns:1fr 1fr;gap:7pt 8pt;margin-top:10pt;font:700 12pt/18pt 'Nunito Sans'}.ck div{display:flex;align-items:center}.ck .bx{width:18pt;height:18pt;border-width:1.75pt;border-radius:3pt;margin-right:7pt}
.row{display:flex;justify-content:space-between;align-items:flex-end;margin-top:9pt;font:600 10.5pt/13pt 'Nunito Sans'}
.cheer{font:900 14pt/17pt 'Nunito Sans';text-align:center;margin:5pt 0 0}
.wk{display:flex;align-items:center;justify-content:space-between;font:600 10.5pt/13pt 'Nunito Sans';margin-top:6pt}
.qb{border:1.5pt solid #000;border-radius:7pt;margin-top:9pt;flex:1;display:flex;flex-direction:column;padding:8pt 9pt 7pt;min-height:0}
.qb .h{display:flex;justify-content:space-between;align-items:baseline;font:900 13.5pt/16pt 'Nunito Sans'}.qb .h span{font:700 9pt/12pt 'Nunito Sans'}
.qb .in{font-size:11pt;line-height:14pt;margin-top:1pt}.qb .pz{padding:5pt 0 0}.qb .pz svg{max-width:330pt;height:auto}
p+p{margin-top:7pt}
.stx{font:400 9.5pt/13pt 'Atkinson Hyperlegible'}
.sol{position:absolute}.sol svg{display:block}.sol .k{white-space:nowrap;font:800 9pt/11pt 'Nunito Sans'}
"""
STAR = "M0 -5L1.5 -1.6L5 -1.3L2.3 1L3.1 4.6L0 2.7L-3.1 4.6L-2.3 1L-5 -1.3L-1.5 -1.6Z"


def stars(n):
    return '<svg width="38pt" height="12pt" viewBox="0 0 38 12">' + "".join(f'<path transform="translate({6.5 + i * 12.5} 6.2)" d="{STAR}" fill="{"#000" if i < n else "#fff"}" stroke="#000" stroke-width="1" stroke-linejoin="round"/>' for i in range(3)) + "</svg>"


def page(n, body, folio=True): return f'<section class="page {"odd" if n % 2 else "even"}" data-n="{n}"><div class="live">{body}{f"<div class=fol>{n}</div>" if folio else ""}</div></section>'


SPLIT = [(1, 7), (8, 14), (15, 22), (23, 30)]


def solpage(d): return next(cfg.SOLUTIONS + i for i, (a, b) in enumerate(SPLIT) if a <= d <= b)


ILL = {}   # height given to the drawings, set after a first layout pass
PAD = {}   # spare space on short pages, shared out around the drawings


def page_a(d):
    x = DAYS[d]; w = week(d)
    head = f'<div class="band"><span>DAY {d:02d}</span><span>WEEK {w}: {WEEKS[w]}</span></div>' if d not in (1, 8, 15, 22) else f'<div class="band big"><div class="l"><b>DAY {d:02d}</b><b>WEEK {w}: {WEEKS[w]}</b></div><p>{esc(WEEK_LINE[w])}</p></div>'
    how = f'<ul class="how">{"".join(f"<li>{q(h)}</li>" for h in x["how"])}</ul>' if x["how"] else f'<div class="menu">{"".join(f"<div><span class=bx></span>{esc(m)}</div>" for m in x["menu"])}</div>'
    maxh = ILL.get(d, 100)
    b = head + f'<div class="rule"><div class="t"><div class="lab">Today&rsquo;s screen rule</div><div class="rl">{q(x["rule"])}</div></div>{icons.icon(d, 54)}</div><p><b class="ns">Why it helps.</b> {q(x["why"])}</p>{how}'
    b += f'<div class="hr"></div><div class="lab">5-minute movement break</div><div class="mv">{esc(x["move"])}</div><div class="tags"><b>Where:</b> {x["where"]} &nbsp;&middot;&nbsp; <b>Level:</b> {x["level"]} &nbsp;&middot;&nbsp; <b>Good for:</b> {esc(x["good"])}</div>'
    b += f'<div class="ill" style="padding:{PAD.get(d, 0) * .5:.0f}pt 0 {PAD.get(d, 0) * .5:.0f}pt">{moves.panel_svg(d, 351, maxh)}</div><ol class="st">{"".join(f"<li><b>{i}</b>{esc(s)}</li>" for i, s in enumerate(x["steps"], 1))}</ol><div class="dose">{esc(x["dose"])}</div>'
    b += f'<div class="vr"><p><b>Easier:</b> {esc(x["easier"])}</p><p><b>Harder:</b> {esc(x["harder"])}</p><p><b>Take care:</b> {esc(x["safety"])}</p></div>'
    return page(first_page(d), b)


def page_b(d):
    x = DAYS[d]; p = P["main"][d]; has = p["type"] not in ("symmetry", "doodle")
    b = f'<div class="band"><span>DAY {d:02d}</span><span>BRAIN BREAK</span></div><div class="pt"><span>{esc(x["title"])}</span><span class="meta">{stars(STARS[d])}{MINUTES[d]} min</span></div><p class="ins">{q(x["instr"])}</p>'
    if p["type"] == "nonogram": b += f'<div style="display:flex;align-items:center;gap:7pt;margin-top:6pt;font:600 10pt/13pt Nunito Sans"><b style="font-weight:800">{GRID_KEY[0]}</b>{grid_key()}<span>{GRID_KEY[1]}</span></div>'
    b += f'<div class="pz">{draw(p, d)}</div><div class="quip">{esc(x["quip"])}</div><div class="ft">{f"Answer on page {solpage(d)}" if has else "There are no wrong answers here."}</div>'
    return page(first_page(d) + 1, b)


def trail(d):
    W, H = 351, 66; b = ""; pts = []
    for i in range(30):
        t = i / 29; x = 12 + t * 306; y = 36 + 19 * math.sin(t * math.pi * 5.0); pts.append((x, y))
    # even spacing along the wave
    dense = [(12 + t / 600 * 306, 35 + 20 * math.sin(t / 600 * math.pi * 5)) for t in range(601)]; ac = [0]
    for a, c in zip(dense, dense[1:]): ac.append(ac[-1] + math.dist(a, c))
    for i in range(30):
        s = ac[-1] * i / 29; k = min(range(601), key=lambda j: abs(ac[j] - s)); pts[i] = dense[k]
    for i, (x, y) in enumerate(pts, 1):
        if i < d: b += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="5.4" ry="4.6" fill="#000"/>'
        elif i == d: b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.6" fill="#fff" stroke="#000" stroke-width="2.25"/>' + T(x, y + 3.6, i, 10.5, bold=True, fam='font-family="Nunito Sans"')
        else: b += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="5" ry="4.2" fill="#fff" stroke="#000" stroke-width="1"/>'
    fx, fy = pts[-1]; b += L(f"M{fx + 15:.1f} {fy + 7:.1f}V{fy - 20:.1f}L{fx + 29:.1f} {fy - 14:.1f}L{fx + 15:.1f} {fy - 8:.1f}", 1.5)
    return f'<svg style="margin-top:4pt" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">{b}</svg>'


def bubbles(n, r=8.5, gap=22, nums=True):
    return f'<svg width="{n * gap}pt" height="{2 * r + 3}pt" viewBox="0 0 {n * gap} {2 * r + 3}">' + "".join(f'<circle cx="{gap / 2 + i * gap}" cy="{r + 1.5}" r="{r}" fill="none" stroke="#000" stroke-width="1.5"/>' + (T(gap / 2 + i * gap, r + 5, i + 1, 10, fam='font-family="Nunito Sans"') if nums else "") for i in range(n)) + "</svg>"


def batteries():
    b = ""
    for i in range(3):
        x = 2 + i * 45
        b += f'<rect x="{x}" y="2" width="30" height="15" rx="3" fill="none" stroke="#000" stroke-width="1.5"/>' + L(f"M{x + 32.5} 7V12", 2.5)
        for k in range(i + 1): b += f'<rect x="{x + 4 + k * 8}" y="5.5" width="6" height="8" fill="#000"/>'
    return f'<svg width="130pt" height="19pt" viewBox="0 0 130 19">{b}</svg>'


def page_c(d):
    x = DAYS[d]; p = P["quick"][d]
    b = f'<div class="band"><span>DAY {d:02d} OF 30</span><span>ONE-MINUTE CHECK-IN</span></div><div class="ck">' + "".join(f'<div><span class="bx"></span>{t}</div>' for t in CHECKS) + "</div>"
    b += f'<div class="row"><div>My urge to scroll today<br>{bubbles(5)}<br><span style="font-size:9pt">1 = very weak &nbsp;&nbsp; 5 = very strong</span></div><div>My energy today<br><span style="display:block;margin:0 0 1pt">{batteries()}</span><span style="font-size:9pt;display:flex;justify-content:space-between;width:122pt;padding:0 5pt 0 7pt"><i style="font-style:normal">low</i><i style="font-style:normal">okay</i><i style="font-style:normal">full</i></span></div></div>'
    b += '<div class="row" style="margin-top:8pt"><div>Screen time: ____ h ____ m</div><div>Today in one word: ____________</div></div>'
    if d % 7 == 0: b += f'<div class="wk"><span><b>Week {d // 7}.</b> Fill in a circle for each day you kept your window.</span>{bubbles(7, 7, 19, False)}</div>'
    b += trail(d) + f'<div class="cheer">{esc(x["cheer"])}</div>'
    ans = f"Answer on page {solpage(d)}"
    ins = x["qinstr"].format(goal=GOALS.get(d, ""))
    b += f'<div class="qb"><div class="h">Quick Break: {esc(x["qtitle"])}<span>{ans}</span></div><div class="in">{esc(ins)}</div><div class="pz">{draw(p, d, GOALS.get(d))}</div></div><div style="height:13pt;flex:none"></div>'
    return page(first_page(d) + 2, b)


def title_art():
    """The cover scene, drawn in black and white: a person puts the phone down and gets up."""
    ink = dict(skin="#fff", dark="#fff", shirt="#fff", shirt2="#fff", shorts="#fff", shorts2="#fff", shoe="#000", hairc="#000", prop="#fff", phone="#000", screen="#fff", line=1.2, ink="#000")
    k = 1.28; fl = 168
    scenes = [flatfig.scrolling(), flatfig.rising(), flatfig.reaching(), flatfig.walking()]
    figs = list(zip(flatfig.spaced(scenes, 10.0, 312.0, k), scenes))
    body = "".join(f'<g transform="translate({x:.1f} {fl:.1f}) scale({k:.3f})">{flatfig.paint(sc, k=k, **ink)}</g>' for x, sc in figs)
    return f'<svg style="margin:18pt auto 0" width="351pt" height="188pt" viewBox="0 0 351 188"><path d="M6 {fl}H345" fill="none" stroke="#000" stroke-width="1.5"/>{body}</svg>'


def front():
    sub = "<br>".join(esc(t) for t in cfg.SUBTITLE.replace(": ", ":\n", 1).split("\n"))
    assert cfg.TITLE == "Get Up and Solve", "the title page and the cover lettering are drawn for this title"
    p1 = f'''<div style="height:36pt"></div><div class="ns" style="font-weight:900;font-size:58pt;line-height:55pt;text-align:center;letter-spacing:-1.5pt">GET UP<div style="font-size:24pt;line-height:28pt;letter-spacing:0;font-weight:800">AND</div>SOLVE</div><div class="ns" style="font-weight:700;font-size:13pt;line-height:18pt;text-align:center;margin-top:12pt">{sub}</div>
    {title_art()}<div class="ns" style="font-weight:700;font-size:13pt;text-align:center;margin-top:22pt">{esc(cfg.AUTHOR)}</div>'''
    p2 = "".join(f'<p style="font-size:10pt;line-height:13pt">{esc(t.format(year=cfg.YEAR, author=cfg.AUTHOR))}</p>' for t in COPYRIGHT) + f'<div class="hr" style="margin:16pt 0 12pt"></div><h1 style="margin-bottom:8pt">{SAFETY_TITLE}</h1>' + "".join(f"<p>{esc(t)}</p>" for t in SAFETY)
    parts = "".join(f'<div style="display:flex;gap:10pt;margin-top:6pt"><div class="ns" style="width:24pt;height:24pt;border-radius:50%;background:#000;color:#fff;font-weight:900;font-size:13pt;line-height:24pt;text-align:center;flex:none">{a}</div><div><b class="ns" style="font-weight:800">{esc(t)}.</b> {esc(s)}</div></div>' for a, t, s in WELCOME_PARTS)
    p3 = f"<h1>{esc(WELCOME_TITLE)}</h1><p style='margin-top:6pt'>{esc(WELCOME[0])}</p><p>{esc(WELCOME[1])}</p><p>{esc(WELCOME[2])}</p>{parts}<div class='dose' style='margin-top:8pt'>{WELCOME_NEED[0]} {esc(WELCOME_NEED[1][0].lower() + WELCOME_NEED[1][1:])}</div>" + "".join(f'<p style="margin-top:6pt"><b class="ns" style="font-weight:800">{esc(a)}</b> {esc(t)}</p>' for a, t in WELCOME_RULES) + f'<div class="hr" style="margin-top:8pt"></div><p>{esc(WELCOME_CARE)}</p>'
    def blk(t, s, o, cols=2): return f'<div style="margin-top:13pt"><div class="mv" style="font-size:14pt">{esc(t)}</div><div>{q(s)}</div><div class="menu" style="grid-template-columns:repeat({cols},1fr);gap:5pt 8pt;margin-top:6pt">' + "".join(f'<div><span class="bx"></span>{esc(i)}</div>' for i in o) + "</div></div>"
    p4 = f'<h1>{esc(START_TITLE)}</h1><p style="margin-top:5pt">{esc(START_INTRO)}</p>' + "".join(blk(*s) for s in START) + f'<div style="margin-top:14pt"><div class="mv" style="font-size:14pt">{START_BASE[0]}</div><div>{q(START_BASE[1])}</div><div class="dose" style="margin-top:8pt;padding:9pt;font-size:13pt">{START_BASE[2]}</div></div><p style="margin-top:14pt;text-align:center;font-style:italic">{START_END}</p>'
    p5 = f'<h1>{SWAP_TITLE}</h1><p style="margin:5pt 0 6pt">{esc(SWAP_INTRO)}</p>' + "".join(f'<div class="ns" style="display:flex;align-items:center;font-weight:600;font-size:12pt;line-height:14pt;height:24pt;border-bottom:1.5pt solid #000"><span class="bx" style="width:12pt;height:12pt"></span>{esc(s)}</div>' for s in SWAPS)
    steps = "".join(f'<div style="display:flex;gap:10pt;margin-top:8pt"><div class="ns" style="width:22pt;height:22pt;border-radius:50%;background:#000;color:#fff;font-weight:900;font-size:12pt;line-height:22pt;text-align:center;flex:none">{n}</div><div><b class="ns" style="font-weight:800">{esc(t)}.</b> {esc(s)}</div></div>' for n, t, s in HOW_STEPS)
    levels = "".join(f'<div style="margin-top:6pt"><b class="ns" style="font-weight:800">{esc(a)}.</b> {esc(b)}</div>' for a, b in HOW_LEVELS)
    p_how = f'<h1>{esc(HOW_TITLE)}</h1><p style="margin-top:6pt">{esc(HOW_INTRO)}</p>{steps}<div class="hr"></div><div class="lab">What the levels mean</div>{levels}<p style="margin-top:10pt;font-style:italic">{esc(HOW_END)}</p>'
    blocks = "".join(f'<div class="dose" style="margin-top:8pt"><b>{esc(a)}.</b> {esc(b)}</div>' for a, b in DAY_BLOCKS)
    weeks = "".join(f'<div style="margin-top:6pt"><b class="ns" style="font-weight:800">{esc(a)}.</b> {esc(b)}</div>' for a, b in DAY_WEEKS)
    p_day = f'<h1>{esc(DAY_TITLE)}</h1><p style="margin-top:6pt">{esc(DAY_INTRO)}</p>{blocks}<div class="hr"></div><div class="lab">The four weeks</div>{weeks}<p style="margin-top:10pt"><b class="ns" style="font-weight:800">{esc(DAY_TRY[0])}.</b> {esc(DAY_TRY[1])}</p><p style="margin-top:8pt">{esc(DAY_NOTE)}</p>'
    return [page(1, p1, False), page(2, p2), *contents(), page(cfg.WELCOME, p3), page(cfg.HOW, p_how), page(cfg.ONE_DAY, p_day), page(cfg.START, p4), page(cfg.SWAPS, p5)]


def contents():
    """Two pages: every day with its rule and its movement."""
    dot = '<span style="flex:1;border-bottom:1.5pt dotted #000;margin:0 5pt 3pt;min-width:12pt"></span>'
    row = lambda t, n: f'<div class="ns" style="display:flex;align-items:flex-end;font-weight:600;font-size:11pt;line-height:14pt;margin-top:3pt"><span>{esc(t)}</span>{dot}<span style="font-weight:800">{n}</span></div>'
    lab = lambda t: f'<div class="band" style="margin-top:11pt;padding:4.5pt 8pt;font-size:10pt">{t}</div>'
    day = lambda d: f'<div class="ns" style="display:flex;align-items:baseline;font-size:10pt;line-height:13pt;padding:3.2pt 0 2.6pt;border-bottom:1pt solid #000;white-space:nowrap"><span style="width:20pt;font-weight:900;font-size:11.5pt;flex:none">{d}</span><span style="width:138pt;font-weight:800;flex:none">{esc(DAYS[d]["short"])}</span><span style="flex:1;font-weight:600">{esc(DAYS[d]["move"])}</span><span style="font-weight:800;font-size:11pt">{first_page(d)}</span></div>'
    wk = lambda w, a, z: lab(f"<span>WEEK {w}: {WEEKS[w]}</span><span>DAYS {a} TO {z}</span>") + "".join(day(d) for d in range(a, z + 1))
    start = "".join(row(t, n) for t, n in ((SAFETY_TITLE, 2), (WELCOME_TITLE, cfg.WELCOME), (HOW_TITLE, cfg.HOW), (DAY_TITLE, cfg.ONE_DAY), (START_TITLE, cfg.START), (SWAP_TITLE, cfg.SWAPS)))
    end = "".join(row(t, n) for t, n in ((KEEP_TITLE, cfg.KEEPERS), (TRACK_TITLE, cfg.TRACKER), (CLOSE_TITLE, cfg.CLOSING), (SOL_TITLE, cfg.SOLUTIONS)))
    a = f"<h1>{CONTENTS_TITLE}</h1>" + lab(CONTENTS_START.upper()) + start + wk(1, 1, 7) + wk(2, 8, 14) + f"<p style='margin-top:8pt;font-size:10pt;line-height:13pt;font-style:italic'>{esc(CONTENTS_NOTE)}</p>"
    return [page(cfg.CONTENTS, a), page(cfg.CONTENTS + 1, wk(3, 15, 21) + wk(4, 22, 30) + lab(CONTENTS_END.upper()) + end)]


def pack(items, order, lab=12, gx=8, gy=7):
    sky = [0.0] * 117; pos = []
    for k in order:
        n = math.ceil((max(items[k][0], 58) + gx) / 3); h = items[k][1] + lab; y, x = 1e9, 0
        for c in range(0, 119 - n + 1):
            t = max(sky[c:c + n])
            if t < y - .5: y, x = t, c
        for i in range(x, min(117, x + n)): sky[i] = y + h + gy
        pos.append((k, 3 * x, y))
    return max(sky) - gy, pos


import functools


@functools.lru_cache
def solutions():
    """Skyline packing with a seeded search, so every answer stays legible on four pages."""
    import random
    out = []
    for g, (lo, hi) in enumerate(SPLIT):
        items = []
        for d in range(lo, hi + 1):
            for slot in ("main", "quick"):
                a = answer(P[slot][d], d)
                if a: items.append((a[0], a[1], a[2], f"Day {d}" + (" Quick" if slot == "quick" else ""), d))
        rng = random.Random(g); best = None; top0 = 32
        cur = sorted(range(len(items)), key=lambda i: (-items[i][1], items[i][4])); ch, cp = pack(items, cur); best = (ch, cp)
        for it in range(24000):
            if best[0] < 548 - top0 - 12: break
            if it % 4000 == 3999: rng.shuffle(cur); ch, _ = pack(items, cur)
            n = cur[:]; i, j = rng.sample(range(len(n)), 2); n.insert(j, n.pop(i)); h, p = pack(items, n)
            if h <= ch + rng.random() * 2: cur, ch = n, h
            if h < best[0]: best = (h, p)
        print("solutions page", cfg.SOLUTIONS + g, "uses", round(top0 + best[0]), "of 548 pt"); assert top0 + best[0] <= 549, g
        b = "".join(f'<div class="sol" style="left:{x}pt;top:{top0 + y:.1f}pt;width:{max(items[k][0], 58):.1f}pt"><div class="k">{items[k][3]}</div>{items[k][2]}</div>' for k, x, y in best[1])
        out.append(page(cfg.SOLUTIONS + g, f'<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 style="font-size:19pt;line-height:22pt">{SOL_TITLE}</h1><span class="ns" style="font-weight:700">Days {lo} to {hi}</span></div>' + b))
    return out


def back():
    tick = lambda o, c=2: f'<div class="menu" style="grid-template-columns:repeat({c},1fr);gap:4.5pt 8pt;margin-top:5pt">' + "".join(f'<div><span class="bx"></span>{esc(i)}</div>' for i in o) + "</div>"
    h = lambda t, s="": f'<div style="margin-top:12pt"><span class="mv" style="font-size:14pt">{esc(t)}</span>' + (f"<div>{esc(s)}</div>" if s else "") + "</div>"
    ln = lambda t: f'<div class="dose" style="flex:1;font-size:12pt;padding:8pt">{t}<br><span style="font-weight:600">____ h ____ m</span></div>'
    p99 = f"<h1>{KEEP_TITLE}</h1><p style='margin-top:5pt'>{KEEP_INTRO}</p>" + h(*KEEP_PICK) + tick(KEEP_MENU) + h(*KEEP_MOVE) + tick(KEEP_MOVES) + h(KEEP_LINE[0]) + f"<div>{esc(KEEP_LINE[1])}</div><div style='display:flex;gap:9pt'>{ln(KEEP_LINE[2])}{ln(KEEP_LINE[3])}</div>" + h(KEEP_WORTH[0]) + tick(KEEP_WORTH[1]) + f"<p style='margin-top:14pt;font-style:italic'>{esc(KEEP_END)}</p>"
    r1 = "".join(f'<div class="ns" style="display:flex;align-items:flex-end;margin-top:13pt;font-weight:800;font-size:12pt;line-height:14pt"><span style="width:44pt">{esc(t)}</span><span style="flex:1;border-bottom:1.5pt solid #000"></span></div>' for t in TRACK_RULES)
    cell = lambda n: f'<div style="border:1.5pt solid #000;border-radius:4pt;padding:4pt 0 5pt;text-align:center"><div class="ns" style="font-weight:900;font-size:13pt;line-height:15pt">{n}</div><div style="display:flex;justify-content:center;gap:4pt;margin-top:5pt;font:700 9pt/9pt Nunito Sans">' + "".join(f'<div>{i}<span class="bx" style="display:block;margin:2.5pt 0 0;width:12pt;height:12pt"></span></div>' for i in (1, 2, 3)) + "</div></div>"
    p_tr = f"<h1>{TRACK_TITLE}</h1><p style='margin-top:5pt'>{esc(TRACK_INTRO)}</p>{r1}<div style='display:grid;grid-template-columns:repeat(5,1fr);gap:5.5pt;margin-top:14pt'>" + "".join(map(cell, range(1, 31))) + f"</div><div class='ns' style='display:flex;align-items:flex-end;margin-top:11pt;width:312pt;font-weight:700;font-size:11pt;line-height:14pt'><span>{esc(TRACK_END)}</span><span style='flex:1;border-bottom:1.5pt solid #000'></span></div>"
    p_end = f"<h1 style='font-size:30pt;line-height:34pt;margin-top:4pt'>{CLOSE_TITLE}</h1><div style='height:4pt'></div>" + "".join(f"<p style='font-size:12pt;line-height:16.5pt;margin-top:8pt'>{esc(t)}</p>" for t in CLOSE) + f"<p class='ns' style='font-weight:800;font-size:13pt;line-height:17pt;margin-top:15pt'>{esc(CLOSE_SIGN)}</p><p class='ns' style='margin-top:3pt;font-weight:700;font-size:12pt'>{esc(cfg.AUTHOR)}</p><div style='flex:1'></div><div style='padding-bottom:18pt;line-height:0'>{closing_art()}</div>"
    return [page(cfg.KEEPERS, p99), page(cfg.TRACKER, p_tr), page(cfg.CLOSING, p_end)]


def closing_art():
    """The walker from page 1, out in the open: hills, a low sun, a tree and a path."""
    H = 168; g = H - 20; s = rig.Scene(); rig.tree(s, 70, 132, 1.0); rig.bush(s, 108, 9); rig.bush(s, -128, 8); moves.walk(s, -30, 16, 88, 28, 40, "bun"); rig.cloud(s, -96, 96, 6); rig.cloud(s, 8, 118, 5); moves.bird(s, -58, 116); moves.bird(s, -44, 108)
    k = 1.08; hill = L(f"M4 {g - 22}Q52 {g - 74} 106 {g - 34}Q168 {g - 88} 226 {g - 30}Q290 {g - 70} 347 {g - 26}", 1.25)
    sun = f'<circle cx="321" cy="{g - 104}" r="13" fill="#fff" stroke="#000" stroke-width="1.5"/>' + L(icons.rays(321, g - 104, 18, 25, 0, 360, 12), 1.25)
    return f'<svg width="351pt" height="{H}pt" viewBox="0 0 351 {H}">{hill}{sun}{L(f"M2 {g}H349", 1.5)}{L(f"M40 {g + 9}H72M96 {g + 13}H150M190 {g + 8}H214M246 {g + 13}H300", 1.25)}{rig.to_svg_group(s, k, 166, g)}</svg>'


def build_html():
    pages = front()
    for d in range(1, 31): pages += [page_a(d), page_b(d), page_c(d)]
    pages += back() + solutions(); assert len(pages) == cfg.PAGES
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{cfg.TITLE}: {cfg.SUBTITLE}</title><style>{CSS}</style><body>{"".join(pages)}</body></html>'


CHECK = """()=>{const out=[];for(const s of document.querySelectorAll('.page')){const n=+s.dataset.n,l=s.querySelector('.live'),r=l.getBoundingClientRect();
 const f=l.querySelector('.fol');let low=0,low2=0;
 for(const e of l.querySelectorAll('*')){if(e.closest('svg')&&e.tagName!='svg')continue;const q=e.getBoundingClientRect();if(!q.width||!q.height)continue;
  if(q.right>r.right+.6||q.left<r.left-.6||q.bottom>r.bottom+.6||q.top<r.top-.6)out.push([n,'outside',e.tagName+'.'+e.className,Math.round(q.left-r.left),Math.round(q.right-r.right),Math.round(q.bottom-r.bottom)]);
  if(e!==f&&!e.contains(f)&&f&&!(f.contains(e))){const g=f.getBoundingClientRect();if((e.children.length==0&&e.textContent&&!e.classList.contains('ft'))||e.tagName=='svg')if(q.bottom>g.top+.5&&q.top<g.bottom&&q.right>g.left&&q.left<g.right)out.push([n,'folio',e.tagName+'.'+e.className,(e.textContent||'').slice(0,30)]);if(e.tagName!='DIV'||!e.classList.contains('live'))low=Math.max(low,q.bottom)}}
 for(const z of l.querySelectorAll('.pz')){if(z.scrollHeight>z.clientHeight+1)out.push([n,'puzzle overflow',z.scrollHeight-z.clientHeight]);}
 const so=[...l.querySelectorAll('.sol')].map(e=>e.getBoundingClientRect());so.forEach((a,i)=>so.forEach((b,j)=>{if(i<j&&a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1)out.push([n,'answers overlap',i,j])}));
 window._fill=window._fill||{};window._fill[n]=Math.round((r.bottom-low)*.75);}return [out,window._fill]}"""


def main():
    os.makedirs(f"{ROOT}/build/out", exist_ok=True); h = f"{ROOT}/build/out/interior.html"; open(h, "w").write(build_html())
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/local/bin/google-chrome")); g = br.new_page(viewport=dict(width=576, height=864)); g.goto("file://" + h); g.evaluate("document.fonts.ready")
        _, fill = g.evaluate(CHECK)
        for d in range(1, 31): ILL[d] = max(80, min(186, 100 + fill[str(first_page(d))] - 16))
        for _ in range(2):
            open(h, "w").write(build_html()); g.goto("file://" + h); g.evaluate("document.fonts.ready"); g.evaluate("window._fill={}"); fill = g.evaluate(CHECK)[1]
            for d in range(1, 31):
                if not PAD.get(d) and fill[str(first_page(d))] > 34: PAD[d] = min(44, fill[str(first_page(d))] - 22)
        bad, fill = g.evaluate(CHECK); json.dump(dict(problems=bad, spare_points=fill), open(f"{ROOT}/build/out/layout.json", "w"), indent=0)
        for x in bad: print("LAYOUT", x)
        g.pdf(path=f"{ROOT}/build/out/raw.pdf", width="6in", height="9in", print_background=True, prefer_css_page_size=True); br.close()
    subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.6", "-sColorConversionStrategy=Gray", "-dProcessColorModel=/DeviceGray", "-dEmbedAllFonts=true", "-dSubsetFonts=true", "-dDownsampleGrayImages=false", "-dDownsampleMonoImages=false", "-dAutoRotatePages=/None", f"-sOutputFile={ROOT}/interior.pdf", f"{ROOT}/build/out/raw.pdf"], check=True)
    return bad


if __name__ == "__main__":
    bad = main(); print("layout problems:", len(bad)); sys.exit(1 if bad else 0)
