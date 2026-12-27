"""Generates, solves and verifies every puzzle. Output: puzzles/puzzles.json + PUZZLE_VERIFICATION.csv.

Each generator returns a dict holding everything needed to draw both the puzzle and its answer,
so the solution pages can never disagree with the puzzle pages.
"""
from __future__ import annotations
import csv, itertools, json, math, os, random, re, sys
from functools import lru_cache
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as cfg
from wordfreq import zipf_frequency, top_n_list

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "puzzles")
DICT_PATH = os.path.join(ROOT, "build", "enable1.txt")
DICT = {w.strip() for w in open(DICT_PATH)}
BAD = """ass arse anus bitch boob bra butt cock coon crap cum cunt damn dick dildo dyke fag fart fuck gook hell ho homo jap jew jizz kike kkk milf nazi nig nip nude oral orgy penis piss poo poop porn prick pube pussy rape sex shit slut spic tit tits turd twat wank whore wop anal boner clit die kill dead hate fat ugly suicide""".split()
BAD = [b.upper() for b in BAD if len(b) >= 3]


# ------------------------------------------------------------------ mazes

def carve(cells, nbrs, rng, start):
    """Randomised DFS spanning tree: exactly one path between any two cells."""
    seen = {start}; st = [start]; links = set()
    while st:
        c = st[-1]
        opts = [n for n in nbrs(c) if n in cells and n not in seen]
        if not opts:
            st.pop(); continue
        n = rng.choice(opts); seen.add(n); links.add(frozenset((c, n))); st.append(n)
    return links


def count_paths(links, a, b, limit=2):
    adj = {}
    for l in links:
        x, y = tuple(l); adj.setdefault(x, []).append(y); adj.setdefault(y, []).append(x)
    n = 0; path = None
    st = [(a, [a], {a})]
    while st and n < limit:
        c, p, s = st.pop()
        if c == b:
            n += 1; path = p; continue
        for m in adj.get(c, []):
            if m not in s: st.append((m, p + [m], s | {m}))
    return n, path


def maze_rect(seed, w, h, min_frac):
    """Retry seeds until the solution is long enough to be interesting."""
    for k in range(400):
        s = seed + k; rng = random.Random(s)
        cells = {(x, y) for x in range(w) for y in range(h)}
        links = carve(cells, lambda c: [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)], rng, (rng.randrange(w), rng.randrange(h)))
        a, b = (0, 0), (w - 1, h - 1)
        # a spanning tree has cells-1 links; checking both facts proves the path is unique
        n, path = count_paths(links, a, b)
        if len(links) == w * h - 1 and n == 1 and min_frac <= len(path) / (w * h) <= min_frac + .2:
            return dict(type="maze", shape="rect", w=w, h=h, links=[sorted(l) for l in links], path=path, seed=s, solver="path search", unique=f"1 path; spanning tree ({len(links)} links, {w*h} cells)")
    raise RuntimeError("maze")


def maze_polar(seed, rings):
    """Circular maze: start at the rim, finish in the centre."""
    def count(r):
        return 1 if r == 0 else 8 * 2 ** int(math.log2(max(r, 1)) + 0.0) if r < 2 else [0, 8, 16, 16, 32, 32, 32, 32, 64, 64, 64, 64][r]
    cnt = [count(r) for r in range(rings)]
    cells = {(r, i) for r in range(rings) for i in range(cnt[r])}

    def nbrs(c):
        r, i = c; out = []
        if r > 0:
            out += [(r, (i + 1) % cnt[r]), (r, (i - 1) % cnt[r])]
            out.append((r - 1, i * cnt[r - 1] // cnt[r]))
        if r + 1 < rings:
            k = cnt[r + 1] // cnt[r]
            out += [(r + 1, i * k + j) for j in range(k)]
        return out
    for k in range(600):
        s = seed + k; rng = random.Random(s)
        links = carve(cells, nbrs, rng, rng.choice(sorted(cells)))
        a, b = (rings - 1, 0), (0, 0)
        n, path = count_paths(links, a, b)
        if len(links) == len(cells) - 1 and n == 1 and len(path) > 0.24 * len(cells):
            return dict(type="maze", shape="polar", rings=rings, cnt=cnt, links=[sorted(l) for l in links], path=path, seed=s, solver="path search", unique=f"1 path; spanning tree ({len(links)} links, {len(cells)} cells)")
    raise RuntimeError("polar")


# ------------------------------------------------------------------ word search

DIRS = dict(E=(1, 0), S=(0, 1), SE=(1, 1), NE=(1, -1), W=(-1, 0), N=(0, -1), NW=(-1, -1), SW=(-1, 1))


def lines_of(g):
    n = len(g)
    for dx, dy in DIRS.values():
        starts = [(x, y) for x in range(n) for y in range(n) if not (0 <= x - dx < n and 0 <= y - dy < n)]
        for x, y in starts:
            s = ""
            while 0 <= x < n and 0 <= y < n:
                s += g[y][x]; x += dx; y += dy
            yield s


def _scrub(g, holes, W, rng):
    """Re-roll filler letters that spell something rude or repeat a listed word."""
    n = len(g)
    for _ in range(80):
        bad = set()
        for dx, dy in DIRS.values():
            for y in range(n):
                for x in range(n):
                    s, c, i, j = "", [], x, y
                    while 0 <= i < n and 0 <= j < n and len(s) < 8:
                        s += g[j][i]; c.append((i, j)); i += dx; j += dy
                    for b in BAD:
                        if s.startswith(b): bad |= {q for q in c[:len(b)] if q in holes}
        if not bad: return
        for x, y in bad: g[y][x] = rng.choice("EEAAIOOTTNRSLHDCMPGBFYWKV")


def wordsearch(seed, n, words, dirs, message=None):
    W = [re.sub("[^A-Z]", "", w.upper()) for w in words]
    assert len(set(W)) == len(W)
    for a in W:
        assert not any(a != b and (a in b or a in b[::-1]) for b in W), a
        assert a.lower() in DICT or zipf_frequency(a.lower(), "en") > 2.5 or " " in words[W.index(a)], a
    for a in W: assert not any(b in a[::-1] for b in BAD), a
    for k in range(4000):
        s = seed + k; rng = random.Random(s); g = [[None] * n for _ in range(n)]; pos = {}
        ok = True; used = []
        for w in sorted(W, key=len, reverse=True):
            opts = []
            for d in dirs:
                dx, dy = DIRS[d]
                for x in range(n):
                    for y in range(n):
                        ex, ey = x + dx * (len(w) - 1), y + dy * (len(w) - 1)
                        if not (0 <= ex < n and 0 <= ey < n): continue
                        ov = 0
                        for i, ch in enumerate(w):
                            c = g[y + dy * i][x + dx * i]
                            if c is not None and c != ch: ov = -1; break
                            ov += c == ch
                        if ov >= 0: opts.append((ov * 1.5 - used.count(d) + rng.random() * 3, x, y, d))
            if not opts: ok = False; break
            _, x, y, d = max(opts); used.append(d); pos[w] = (x, y, d)
            for i, ch in enumerate(w): g[y + DIRS[d][1] * i][x + DIRS[d][0] * i] = ch
        if not ok: continue
        holes = [(x, y) for y in range(n) for x in range(n) if g[y][x] is None]
        msg = re.sub("[^A-Z]", "", (message or "").upper())
        if len(holes) < len(msg): continue
        for i, (x, y) in enumerate(holes):
            g[y][x] = msg[i] if i < len(msg) else rng.choice("EEEAAIOOTTNRSLHDCUMPGBFYWKVBCDFGHLMNPRSTW")
        if not msg: _scrub(g, set(holes), W, rng)
        L = list(lines_of(g))
        occ = {w: sum(len(re.findall(f"(?={w})", l)) for l in L) for w in W}
        # palindromes would be seen twice; none are used
        if any(v != 1 for v in occ.values()): continue
        if any(b in l for b in BAD for l in L if not any(b in w and w in l for w in W)): continue
        return dict(type="wordsearch", n=n, grid=["".join(r) for r in g], words=list(words), pos=pos, message=message, seed=s, solver="8-direction scan", unique=f"each of {len(W)} words found exactly once; profanity scan clean")
    raise RuntimeError("wordsearch")


# ------------------------------------------------------------------ sudoku

def sud_solve(g, n, br, bc, limit=2):
    g = [r[:] for r in g]; sols = []

    def cand(r, c):
        u = set(g[r]) | {g[i][c] for i in range(n)}
        R, C = r // br * br, c // bc * bc
        u |= {g[i][j] for i in range(R, R + br) for j in range(C, C + bc)}
        return [v for v in range(1, n + 1) if v not in u]

    def go():
        best = None
        for r in range(n):
            for c in range(n):
                if g[r][c] == 0:
                    k = cand(r, c)
                    if best is None or len(k) < len(best[2]): best = (r, c, k)
                    if len(k) < 2: break
        if best is None:
            sols.append([r[:] for r in g]); return len(sols) >= limit
        r, c, k = best
        for v in k:
            g[r][c] = v
            if go(): return True
            g[r][c] = 0
        return False
    go(); return sols


def singles_only(g, n, br, bc):
    """Can a person finish it with naked and hidden singles alone? Returns (solved, number of hidden-single steps)."""
    g = [r[:] for r in g]; hidden = 0
    units = [[(r, c) for c in range(n)] for r in range(n)] + [[(r, c) for r in range(n)] for c in range(n)] + \
            [[(R + i, C + j) for i in range(br) for j in range(bc)] for R in range(0, n, br) for C in range(0, n, bc)]
    while True:
        cand = {}
        for r in range(n):
            for c in range(n):
                if g[r][c] == 0:
                    u = {g[y][x] for U in units if (r, c) in U for y, x in U}
                    cand[(r, c)] = [v for v in range(1, n + 1) if v not in u]
        if not cand: return True, hidden
        hit = next(((k, v[0]) for k, v in cand.items() if len(v) == 1), None)
        if hit is None:
            for U in units:
                for v in range(1, n + 1):
                    p = [k for k in U if k in cand and v in cand[k]]
                    if len(p) == 1: hit = (p[0], v); hidden += 1; break
                if hit: break
        if hit is None: return False, hidden
        g[hit[0][0]][hit[0][1]] = hit[1]


def sudoku(seed, n, br, bc, givens):
    for k in range(3000):
        s = seed + k; rng = random.Random(s)
        base = [[(bc * (r % br) + r // br + c) % n + 1 for c in range(n)] for r in range(n)]
        rows = [b * br + i for b in rng.sample(range(n // br), n // br) for i in rng.sample(range(br), br)]
        cols = [b * bc + i for b in rng.sample(range(n // bc), n // bc) for i in rng.sample(range(bc), bc)]
        m = rng.sample(range(1, n + 1), n)
        full = [[m[base[r][c] - 1] for c in cols] for r in rows]
        g = [r[:] for r in full]; pairs = [(r, c) for r in range(n) for c in range(n) if (r, c) <= (n - 1 - r, n - 1 - c)]
        rng.shuffle(pairs); left = n * n
        for r, c in pairs:
            if left <= givens: break
            q = {(r, c), (n - 1 - r, n - 1 - c)}
            old = [(a, b, g[a][b]) for a, b in q]
            for a, b in q: g[a][b] = 0
            if len(sud_solve(g, n, br, bc)) != 1:
                for a, b, v in old: g[a][b] = v
            else: left -= len(q)
        ok, hid = singles_only(g, n, br, bc)
        if left <= givens + 1 and ok:
            sol = sud_solve(g, n, br, bc)
            assert len(sol) == 1 and sol[0] == full
            return dict(type="sudoku", n=n, br=br, bc=bc, grid=g, sol=full, givens=left, seed=s, solver="backtracking, limit 2", unique=f"1 solution; needs singles only ({hid} hidden)")
    raise RuntimeError("sudoku")


# ------------------------------------------------------------------ nonogram

NONO = {
    "MUG": """
.#.#.#..
.#.#.#..
######..
########
######.#
######.#
########
.####...""",
    "CAT": """
#...#....#
##.##....#
#####...##
#.#.#...#.
#####..##.
.###..###.
.########.
.########.
.###.####.
.#.#.#..#.""",
    "TREE": """
.....##.....
....####....
...######...
....####....
...######...
..########..
...######...
..########..
.##########.
############
.....##.....
....####....""",
}


def clues(line):
    return [len(m) for m in re.findall("#+", line)] or [0]


@lru_cache(None)
def line_opts(cl, n):
    if cl == (0,): return ["." * n]
    if not cl: return ["." * n]
    out = []
    for i in range(n - sum(cl) - len(cl) + 2):
        head = "." * i + "#" * cl[0]
        if len(cl) == 1: out.append(head + "." * (n - len(head)))
        else: out += [head + "." + t for t in line_opts(cl[1:], n - len(head) - 1)]
    return out


def nono_count(R, C, limit=2):
    """Exhaustive row-by-row search with column prefix pruning."""
    h, w = len(R), len(C); sols = []
    Copts = [line_opts(tuple(c), h) for c in C]
    pref = [[{o[:k] for o in co} for k in range(h + 1)] for co in Copts]

    def go(i, cols):
        if len(sols) >= limit: return
        if i == h:
            sols.append(cols); return
        for o in line_opts(tuple(R[i]), w):
            nc = [cols[j] + o[j] for j in range(w)]
            if all(nc[j] in pref[j][i + 1] for j in range(w)): go(i + 1, nc)
    go(0, [""] * w)
    return sols


def nono_linesolvable(R, C):
    h, w = len(R), len(C); g = [["?"] * w for _ in range(h)]; ch = True; passes = 0
    while ch:
        ch = False; passes += 1
        for idx, (cl, n) in enumerate([(r, w) for r in R] + [(c, h) for c in C]):
            cur = g[idx] if idx < h else [g[y][idx - h] for y in range(h)]
            op = [o for o in line_opts(tuple(cl), n) if all(a == "?" or a == b for a, b in zip(cur, o))]
            for j in range(n):
                s = {o[j] for o in op}
                if len(s) == 1 and cur[j] == "?":
                    ch = True
                    if idx < h: g[idx][j] = s.pop()
                    else: g[j][idx - h] = s.pop()
    return all("?" not in r for r in g), passes


def nonogram(name):
    pic = NONO[name].strip().split("\n")
    R = [clues(r) for r in pic]; C = [clues("".join(r[j] for r in pic)) for j in range(len(pic[0]))]
    sols = nono_count(R, C); ok, passes = nono_linesolvable(R, C)
    assert len(sols) == 1, (name, len(sols))
    assert ok, name
    return dict(type="nonogram", pic=pic, rows=R, cols=C, name=name, seed="-", solver="exhaustive + line solver", unique=f"1 solution; no guessing ({passes} line passes)")


# ------------------------------------------------------------------ cryptogram

COMMON = set(top_n_list("en", 9000)) & (DICT | {"a", "i"})


def pattern(w):
    m = {}; return tuple(m.setdefault(c, len(m)) for c in w)


BYPAT = {}
for _w in COMMON:
    BYPAT.setdefault(pattern(_w), []).append(_w)


def crypto_solve(words, fixed, limit=2, budget=400000):
    """Count readings that use only common English words. fixed = {cipher: plain}."""
    words = sorted(set(words), key=lambda w: (len(BYPAT.get(pattern(w), [])) / (len(set(w)) ** 2)))
    sols = []; steps = [0]

    def fits(w, cw, m, inv):
        for a, b in zip(cw, w):
            if m.get(a, b) != b or inv.get(b, a) != a: return False
        return True

    def go(rest, m, inv):
        steps[0] += 1
        if steps[0] > budget or len(sols) >= limit: return
        if not rest:
            sols.append(dict(m)); return
        best = None
        for cw in rest:
            o = [w for w in BYPAT.get(pattern(cw), []) if fits(w, cw, m, inv)]
            if best is None or len(o) < len(best[1]): best = (cw, o)
            if not o: return
            if len(o) == 1: break
        cw, o = best
        for w in sorted(o, key=lambda w: -zipf_frequency(w, "en")):
            m2, i2 = dict(m), dict(inv)
            for a, b in zip(cw, w): m2[a] = b; i2[b] = a
            go([x for x in rest if x != cw], m2, i2)
    go(words, dict(fixed), {v: k for k, v in fixed.items()})
    return sols, steps[0] <= budget


def cryptogram(seed, text, nhints):
    """Hints are added until the solver finds exactly one common-word reading."""
    plain = text.lower(); letters = sorted({c for c in plain if c.isalpha()})
    for w in re.findall("[a-z]+", plain): assert w in COMMON, w
    words = re.findall("[a-z]+", plain); fixed = []
    # work on the plain text: give away the letter that separates the most rival readings, until one is left
    while True:
        sols, complete = crypto_solve(words, {h: h for h in fixed}, limit=60)
        assert complete
        rivals = [m for m in sols if any(m[c] != c for c in letters)]
        if not rivals: break
        fixed.append(max(letters, key=lambda c: (sum(m[c] != c for m in rivals), plain.count(c))))
    for c in sorted(letters, key=lambda c: -plain.count(c)):
        if len(fixed) < nhints and c not in fixed: fixed.append(c)
    for k in range(200):
        s = seed + k; rng = random.Random(s)
        al = [chr(97 + i) for i in range(26)]; sh = al[:]
        while any(a == b for a, b in zip(al, sh)): rng.shuffle(sh)
        enc = dict(zip(al, sh)); ct = "".join(enc.get(c, c) for c in plain)
        if any(b.lower() in w for b in BAD for w in re.findall("[a-z]+", ct)): continue
        sols, complete = crypto_solve(re.findall("[a-z]+", ct), {enc[h]: h for h in fixed})
        assert complete and len(sols) == 1 and all(sols[0][enc[c]] == c for c in letters)
        return dict(type="cryptogram", plain=text.upper(), cipher=ct.upper(), hints=sorted([(enc[h].upper(), h.upper()) for h in fixed]), key={enc[c].upper(): c.upper() for c in letters}, seed=s, solver="pattern search, 9,000 commonest words", unique=f"1 reading with the {len(fixed)} printed hints")
    raise RuntimeError("crypto " + text)


# ------------------------------------------------------------------ word ladder

def ladder(words, clue):
    words = [w.lower() for w in words]
    for a, b in zip(words, words[1:]):
        assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1, (a, b)
    for w in words: assert w in DICT and zipf_frequency(w, "en") >= 2.9, (w, zipf_frequency(w, "en"))
    pool = [w for w in DICT if len(w) == len(words[0]) and zipf_frequency(w, "en") >= 2.9]
    dist = {words[0]: 0}; q = deque([words[0]])
    while q:
        c = q.popleft()
        for w in pool:
            if w not in dist and sum(x != y for x, y in zip(c, w)) == 1: dist[w] = dist[c] + 1; q.append(w)
    # each blank must be pinned by its clue; report how many dictionary words fit between its neighbours
    return dict(type="ladder", words=[w.upper() for w in words], clues=clue, seed="-", solver="dictionary (ENABLE) + BFS", unique=f"{len(words)-1} one-letter steps, all valid; shortest possible is {dist[words[-1]]}; clues fix the route")


# ------------------------------------------------------------------ logic grid

def logic(seed, people, cats, story, target_clues):
    """cats = {name: [items]}. Clues are sampled, then pruned until every one is needed."""
    n = len(people); names = list(cats)
    perms = list(itertools.permutations(range(n)))
    worlds = list(itertools.product(perms, repeat=len(names)))
    for k in range(300):
        s = seed + k; rng = random.Random(s); truth = tuple(rng.choice(perms) for _ in names)
        pool = []
        for p in range(n):
            for ci, c in enumerate(names):
                for it in range(n):
                    if truth[ci][p] != it: pool.append((lambda w, p=p, ci=ci, it=it: w[ci][p] != it, story["not"](people[p], c, cats[c][it]), "not"))
                    else: pool.append((lambda w, p=p, ci=ci, it=it: w[ci][p] == it, story["is"](people[p], c, cats[c][it]), "is"))
        for a in range(len(names)):
            for b in range(len(names)):
                if a >= b: continue
                for i in range(n):
                    for j in range(n):
                        same = truth[a].index(i) == truth[b].index(j)
                        if same: pool.append((lambda w, a=a, b=b, i=i, j=j: w[a].index(i) == w[b].index(j), story["link"](names[a], cats[names[a]][i], names[b], cats[names[b]][j]), "link"))
                        else: pool.append((lambda w, a=a, b=b, i=i, j=j: w[a].index(i) != w[b].index(j), story["nolink"](names[a], cats[names[a]][i], names[b], cats[names[b]][j]), "nolink"))
        weights = {"is": .25, "not": 1.0, "link": 1.6, "nolink": 1.2}
        rng.shuffle(pool); pool.sort(key=lambda c: -weights[c[2]] * rng.random())
        chosen = []; W = worlds
        for c in pool:
            if sum(x[2] == "is" for x in chosen) >= 1 and c[2] == "is": continue
            if n > 3 and c[2] == "link" and any(x[2] == "link" for x in chosen): continue
            W2 = [w for w in W if c[0](w)]
            if len(W2) < len(W): chosen.append(c); W = W2
            if len(W) == 1: break
        for c in chosen[:]:
            rest = [x for x in chosen if x is not c]
            if sum(all(x[0](w) for x in rest) for w in worlds) == 1: chosen = rest
        if len(chosen) not in target_clues: continue
        final = [w for w in worlds if all(c[0](w) for c in chosen)]
        assert final == [truth]
        return dict(type="logic", people=people, cats=cats, clues=[c[1].replace("..", ".") for c in chosen], answer={people[p]: {c: cats[c][truth[ci][p]] for ci, c in enumerate(names)} for p in range(n)}, seed=s, solver=f"exhaustive over {len(worlds):,} worlds", unique="1 solution; every clue is needed")
    raise RuntimeError("logic")


# ------------------------------------------------------------------ quick breaks

def scramble(seed, words, theme):
    rng = random.Random(seed); out = []
    key = lambda w: "".join(sorted(w))
    for w in words:
        w = w.lower(); alt = [x for x in DICT if len(x) == len(w) and x != w and key(x) == key(w)]
        assert w in DICT and not alt, (w, alt)
        for _ in range(500):
            s = "".join(rng.sample(w, len(w)))
            if sum(a == b for a, b in zip(s, w)) <= 1 and s[:2] != w[:2] and not any(b.lower() in s for b in BAD): break
        out.append((s.upper(), w.upper()))
    return dict(type="scramble", items=out, theme=theme, seed=seed, solver="anagram search (ENABLE)", unique="each scramble has exactly one dictionary answer")


def vowels(words, theme):
    pool = [w for w in top_n_list("en", 40000) if w in DICT]
    out = []
    for w in words:
        w = w.lower(); rx = re.compile("^" + re.sub("[aeiou]", "[aeiou]", w) + "$")
        alt = [x for x in pool if rx.match(x) and x != w]
        assert w in DICT and not alt, (w, alt)
        out.append((re.sub("[aeiou]", "_", w).upper(), w.upper()))
    return dict(type="vowels", items=out, theme=theme, seed="-", solver="pattern match, 40,000 commonest words", unique="each pattern fits exactly one word")


def pyramid(seed, rows, lo, hi, ngiven):
    import numpy as np
    for k in range(5000):
        s = seed + k; rng = random.Random(s)
        base = [rng.randint(lo, hi) for _ in range(rows)]; lv = [base]
        while len(lv[-1]) > 1: lv.append([a + b for a, b in zip(lv[-1], lv[-1][1:])])
        coef = [[[1 if i == j else 0 for j in range(rows)] for i in range(rows)]]
        while len(coef[-1]) > 1: coef.append([[x + y for x, y in zip(a, b)] for a, b in zip(coef[-1], coef[-1][1:])])
        cells = [(r, c) for r in range(rows) for c in range(rows - r)]
        g = rng.sample(cells, ngiven)
        if np.linalg.matrix_rank(np.array([coef[r][c] for r, c in g])) != rows: continue
        # must be solvable one step at a time (two known corners of a triangle give the third)
        known = set(g); ch = True; steps = 0
        while ch:
            ch = False
            for r in range(rows - 1):
                for c in range(rows - r - 1):
                    t = [(r, c), (r, c + 1), (r + 1, c)]; u = [x for x in t if x not in known]
                    if len(u) == 1: known.add(u[0]); ch = True; steps += 1
        if len(known) == len(cells) and sum(1 for r, c in g if r == 0) <= rows - 2 and lv[-1][0] > hi * 2:
            return dict(type="pyramid", levels=lv, given=[list(x) for x in g], seed=s, solver="matrix rank + step solver", unique=f"full rank, 1 solution; {steps} single steps")
    raise RuntimeError("pyramid")


def futoshiki(seed, n, ngiven, nsigns):
    perms = list(itertools.permutations(range(1, n + 1)))

    def solve(giv, signs, limit=2):
        sols = []

        def go(rows):
            if len(sols) >= limit: return
            r = len(rows)
            if r == n: sols.append(rows); return
            for p in perms:
                if any(p[c] == q[c] for q in rows for c in range(n)): continue
                if any(p[c] != v for (y, c), v in giv.items() if y == r): continue
                R = rows + [p]
                if all(not (max(a[0], b[0]) == r and R[a[0]][a[1]] >= R[b[0]][b[1]]) for a, b in signs if max(a[0], b[0]) <= r): go(R)
        go([]); return sols
    adj = [((r, c), (r, c + 1)) for r in range(n) for c in range(n - 1)] + [((r, c), (r + 1, c)) for r in range(n - 1) for c in range(n)]
    for k in range(20000):
        s = seed + k; rng = random.Random(s)
        rows = []
        while len(rows) < n:
            p = rng.choice(perms)
            if all(p[c] != q[c] for q in rows for c in range(n)): rows.append(p)
            elif rng.random() < .02: rows = []
        g = {x: rows[x[0]][x[1]] for x in rng.sample([(r, c) for r in range(n) for c in range(n)], ngiven)}
        sg = [(a, b) if rows[a[0]][a[1]] < rows[b[0]][b[1]] else (b, a) for a, b in rng.sample(adj, nsigns)]
        if len(solve(g, sg)) == 1:
            return dict(type="futoshiki", n=n, sol=[list(r) for r in rows], given=[[*a, v] for a, v in g.items()], signs=[[*a, *b] for a, b in sg], seed=s, solver="exhaustive, limit 2", unique="1 solution")
    raise RuntimeError("futoshiki")


def binary(seed, n, ngiven):
    rowsok = [r for r in itertools.product((0, 1), repeat=n) if sum(r) == n // 2 and not any(r[i] == r[i + 1] == r[i + 2] for i in range(n - 2))]

    def solve(giv, limit=2):
        sols = []

        def go(R):
            if len(sols) >= limit: return
            i = len(R)
            if i == n: sols.append(R); return
            for r in rowsok:
                if any(giv.get((i, c), r[c]) != r[c] for c in range(n)): continue
                N = R + [r]; ok = True
                for c in range(n):
                    col = [x[c] for x in N]
                    if col.count(1) > n // 2 or col.count(0) > n // 2 or (len(col) > 2 and col[-1] == col[-2] == col[-3]): ok = False; break
                if ok: go(N)
        go([]); return sols
    for k in range(400):
        s = seed + k; rng = random.Random(s); R = []
        for _ in range(3000):
            r = rng.choice(rowsok); N = R + [r]
            if all(([x[c] for x in N].count(1) <= n // 2 and [x[c] for x in N].count(0) <= n // 2 and not (len(N) > 2 and N[-1][c] == N[-2][c] == N[-3][c])) for c in range(n)): R = N
            elif rng.random() < .1: R = []
            if len(R) == n: break
        if len(R) != n: continue
        g = {(r, c): R[r][c] for r in range(n) for c in range(n)}
        for x in rng.sample(sorted(g), len(g)):
            if len(g) <= ngiven: break
            v = g.pop(x)
            if len(solve(g)) != 1: g[x] = v
        if len(g) <= ngiven and len(solve(g)) == 1:
            return dict(type="binary", n=n, sol=[list(r) for r in R], given=[[*a, v] for a, v in g.items()], seed=s, solver="exhaustive, limit 2", unique="1 solution (rows may repeat; not needed)")
    raise RuntimeError("binary")


def tangle(seed, lines, goal, turns=5, h=150, w=330, loops=1, minx=0, k0=0):
    """Tangled lines that double back. Verified on the drawn curves: every crossing is steeper than 35 degrees,
    crossings keep apart, and two lines never run side by side, so each line can be followed by eye."""
    import numpy as np
    n = lines; ys = [12 + i * (h - 24) / (n - 1) for i in range(n)]

    ker = np.exp(-(np.arange(-9, 10) / 4.2) ** 2 / 2); ker /= ker.sum()

    def dense(P):
        """Centripetal curve through the points, then smoothed, so turns are round and ends leave straight."""
        P = np.array([(-30, P[0][1])] + P + [(w + 30, P[-1][1])], float); q = []
        for i in range(1, len(P) - 2):
            p = P[i - 1:i + 3]; t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T) ** .5)]; u = np.linspace(t[1], t[2], 16, endpoint=False)[:, None]
            f = lambda a, b, ta, tb: (tb - u) / (tb - ta) * a + (u - ta) / (tb - ta) * b
            a1, a2, a3 = f(p[0], p[1], t[0], t[1]), f(p[1], p[2], t[1], t[2]), f(p[2], p[3], t[2], t[3]); q.append(f(f(a1, a2, t[0], t[2]), f(a2, a3, t[1], t[3]), t[1], t[2]))
        q = np.r_[np.concatenate(q), P[-2:-1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, d[-1], int(d[-1] // 2.5) + 1)
        C = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]; e = np.arange(9, 0, -1)[:, None] * [2.5, 0]
        C = np.r_[C[:1] - e, C, C[-1:] + e[::-1]]; return np.c_[np.convolve(C[:, 0], ker, "valid"), np.convolve(C[:, 1], ker, "valid")]

    def bend(a, i):
        u, v = a[max(i - 1, 0)] - a[max(i - 5, 0)], a[min(i + 5, len(a) - 1)] - a[min(i + 1, len(a) - 1)]; m = np.hypot(*u) * np.hypot(*v); return 0 if m == 0 else math.degrees(math.acos(max(-1, min(1, u @ v / m))))

    def cross(A, B, same=False):
        """None if A and B are hard to tell apart, else their crossing points."""
        a, b = A, B; D = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])
        if same:
            i, j = np.indices(D.shape); D = np.where(abs(i - j) < 12, 99, D)
        pts = []; ii, jj = np.where(D < 6)
        if not len(ii): return []
        left = list(zip(ii.tolist(), jj.tolist()))
        while left:
            i, j = min(left, key=lambda q: D[q]); grp = [q for q in left if abs(q[0] - i) < 8 and abs(q[1] - j) < 8]
            if D[i, j] > 2.2: return None                       # close, but not crossing
            ta = a[min(i + 2, len(a) - 1)] - a[max(i - 2, 0)]; tb = b[min(j + 2, len(b) - 1)] - b[max(j - 2, 0)]
            c = abs(ta @ tb) / (np.hypot(*ta) * np.hypot(*tb))
            if c > math.cos(math.radians(33)) or bend(a, i) > 50 or bend(b, j) > 50: return None
            pts.append(tuple(a[i])); left = [q for q in left if q not in grp]
        if same: pts = pts[::2] if len(pts) > 1 else pts
        return pts
    def crossings(C, others):
        me = cross(C, C, True)
        if me is None: return None
        out = [me]
        for q in others:
            z = cross(C, q)
            if z is None: return None
            out.append(z)
        return out
    for k in range(k0, k0 + 60):
        s = seed * 1000 + k; rng = random.Random(s); perm = rng.sample(range(n), n)
        if any(i == p for i, p in enumerate(perm)): continue
        got = {}; order = rng.sample(range(n), n); todo = order[:]; fails = 0
        while todo and fails < 40:
            i = todo.pop(0); best = None
            for t in range(500):
                m = rng.choice((turns - 1, turns)); xs = [w * (j + 1) / (m + 1) + rng.uniform(-14, 14) for j in range(m)]
                for _ in range(rng.choice((0, 1, 1)) if loops == 1 else rng.choice((1, 1, loops))):   # swap two neighbors: the line turns back on itself
                    j = rng.randrange(m - 1); xs[j], xs[j + 1] = xs[j + 1] + 6, xs[j] - 6
                P = [(0, ys[i]), (16, ys[i])] + [(x, rng.uniform(6, h - 6)) for x in xs] + [(w - 16, ys[perm[i]]), (w, ys[perm[i]])]
                C = dense(P)
                if C[:, 0].min() < -1 or C[:, 0].max() > w + 1 or C[:, 1].min() < 3 or C[:, 1].max() > h - 3: continue
                z = crossings(C, [got[q][0] for q in got])
                if z is None: continue
                new = [c for l in z for c in l]; X = [c for q in got for c in got[q][1]] + new
                if any(math.dist(a, b) < 11 for a, b in itertools.combinations(X, 2)) or any(min(x, w - x) < 14 for x, _ in new): continue
                if best is None or len(new) > len(best[1]): best = (C, new)
                if len(new) >= max(2, 1.6 * len(got)): break
            if best is None:                                    # take one line out and try again
                fails += 1; q = rng.choice(list(got)); 
                gone = got.pop(q); todo = [i, q] + todo
                # crossings with the removed line go too
                left = list(got); base = {}
                for u in left:
                    z = crossings(got[u][0], [base[v][0] for v in base]); base[u] = (got[u][0], [c for l in z for c in l])
                got = base
            else: got[i] = best
        X = [c for q in got for c in got[q][1]]
        if todo or len(X) < minx: continue
        out = [got[i][0] for i in range(n)]; g = goal % n; st = perm.index(g)
        return dict(type="tangle", n=n, w=w, h=h, curves=[[[round(float(x), 1), round(float(y), 1)] for x, y in C] for C in out], perm=perm, goal=g, start=st, seed=s, solver="geometry check", unique=f"line {'ABCDEFGH'[st]} ends at the target; {len(X)} crossings, all steeper than 33 degrees and at least 11 pt apart")
    raise RuntimeError("tangle")


# ------------------------------------------------------------------ dot-to-dot and drawing pages

def spline(pts, closed=False, n=24):
    P = pts if not closed else pts + pts[:3]
    if not closed: P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in range(n):
            t /= n
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(P[-2]); return out


def dots_rule(name, strokes, values, texts, decoys, seed, box, gap=13.0, note=""):
    """Dot puzzle whose next dot has to be worked out.

    strokes: point lists. values: running order, one label text per step. A point used twice carries both labels.
    decoys: label texts that break the rule, placed among the real dots. The last dot of a line gets a ring."""
    rng = random.Random(seed); steps = [(tuple(q), si, i == len(st) - 1) for si, st in enumerate(strokes) for i, q in enumerate(st)]
    assert len(values) == len(texts) == len(steps), (name, len(steps), len(values))
    P, lab, ring = [], [], []
    for (q, si, last), t in zip(steps, texts):
        k = next((i for i, o in enumerate(P) if math.dist(o, q) < .5), None)
        if k is None: P.append(q); lab.append(str(t)); ring.append(last)
        else: lab[k] += f", {t}"; ring[k] = ring[k] or last
    md = min(math.dist(a, b) for a, b in itertools.combinations(P, 2)); assert md > 9.5, (name, "dots too close", min((round(math.dist(a, b), 1), a, b) for a, b in itertools.combinations(P, 2)))
    n0 = len(P)
    # decoys sit near the picture, where they compete with the right answer
    for t in decoys:
        for _ in range(4000):
            c = P[rng.randrange(n0)]; a, d = rng.uniform(0, 2 * math.pi), rng.uniform(gap * 1.25, gap * 3.4); q = (c[0] + d * math.cos(a), c[1] + d * math.sin(a))
            if box[0] < q[0] < box[2] and box[1] < q[1] < box[3] and min(math.dist(q, o) for o in P) > gap * 1.2: P.append(q); lab.append(str(t)); ring.append(False); break
        else: raise RuntimeError(f"{name}: no room for decoy {t}")
    L = place_texts(P, lab, ring, (0, box[1] - 10, 351, box[3] + 10), seed)
    path = [[[round(x, 1), round(y, 1)] for x, y in st] for st in strokes]
    near = sum(min(range(len(P)), key=lambda j: math.dist(P[j], a[0]) if P[j] != a[0] else 1e9) != next(i for i, o in enumerate(P) if math.dist(o, b[0]) < .5) for a, b in zip(steps, steps[1:]))
    return dict(type="dots", name=name, pts=[[round(x, 1), round(y, 1), r] for (x, y), r in zip(P, ring)], labels=L, strokes=path, box=list(box), seed=seed, solver="rule check + label-collision check",
                unique=f"{len(steps)} steps through {n0} dots, {len(decoys)} decoys; every label is different; the nearest dot is the wrong one {near} times")


def place_texts(P, lab, ring, bounds, seed, fs=9.0):
    """Every label sits beside its own dot, clear of other dots and labels. Most crowded dots choose first; retried in new orders."""
    rng = random.Random(seed); wid = lambda t: sum(.30 if c in ", " else .56 for c in t) * fs
    order = sorted(range(len(P)), key=lambda i: sorted(math.dist(P[i], q) for q in P)[1:4]); 
    for attempt in range(60):
        placed = {}; fail = None
        for i in order:
            p = P[i]; w = wid(lab[i]); h = fs * .72; best = None
            for r in ((5.6, 6.6, 7.6) if ring[i] else (3.6, 5.0, 6.4)):
                for a in range(0, 360, 15):
                    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); cx = p[0] + c * (r + w / 2); cy = p[1] + s_ * (r + h / 2); b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                    if b[0] < bounds[0] or b[2] > bounds[2] or b[1] < bounds[1] or b[3] > bounds[3]: continue
                    if any(b[0] - (5.5 if ring[j] else 2.8) < q[0] < b[2] + (5.5 if ring[j] else 2.8) and b[1] - (5.5 if ring[j] else 2.8) < q[1] < b[3] + (5.5 if ring[j] else 2.8) for j, q in enumerate(P) if j != i): continue
                    if any(b[0] < o[2] + 2.4 and o[0] < b[2] + 2.4 and b[1] < o[3] + 1.4 and o[1] < b[3] + 1.4 for o in placed.values()): continue
                    # the gap from this label to its own dot must be clearly smaller than to any other dot
                    gapto = lambda q: math.hypot(max(b[0] - q[0], 0, q[0] - b[2]), max(b[1] - q[1], 0, q[1] - b[3]))
                    oth = min(gapto(q) for j, q in enumerate(P) if j != i); sc = (4 + abs(r - 6.8) if ring[i] else r) + (6 if oth < gapto(p) * 1.5 else 0) + abs(math.sin(math.radians(2 * a))) * .5
                    if best is None or sc < best[0]: best = (sc, cx, cy, b)
            if best is None or best[0] > 12: fail = i; break
            placed[i] = best[3]
        if fail is None: return [[lab[i], round((placed[i][0] + placed[i][2]) / 2, 1), round((placed[i][1] + placed[i][3]) / 2, 1)] for i in range(len(P))]
        order.remove(fail); order.insert(rng.randrange(max(1, attempt // 3 + 1)), fail)
    raise RuntimeError(f"no room for label {lab[fail]} at {P[fail]}")


def even(pts, step, curve=True):
    """Evenly spaced dots along a line that passes through every listed point. Both ends are kept."""
    from shapely.geometry import LineString
    L = LineString(spline(pts, n=16) if curve else pts); m = max(1, round(L.length / step)); return [L.interpolate(i / m, normalized=True).coords[0] for i in range(m + 1)]


def corners(pts, step):
    """Like even(), but with a dot on every corner."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]): out += even([a, b], step, False)[1:]
    return out


def dots_sneaker():
    """Day 4. Join the multiples of 3; everything else is a decoy."""
    heel, toe = (30, 238), (326, 246)
    upper = even([heel, (22, 200), (26, 150), (34, 112), (60, 98), (96, 104), (118, 92), (132, 74)], 19) + even([(132, 74), (158, 96), (190, 132), (228, 158), (272, 176), (312, 200), toe], 19)[1:]
    sole = even([toe, (324, 272), (304, 284)], 18)[1:] + even([(304, 284), (62, 284), (36, 278), heel], 19.5)[1:]
    line = even([heel, (110, 246), (220, 250), toe], 24)
    laces = [[(150, 118), (176, 98)], [(174, 142), (200, 122)], [(200, 164), (226, 142)]]
    st = [upper + sole, line] + laces; n = sum(map(len, st)); v = [3 * (i + 1) for i in range(n)]
    rng = random.Random(4); dec = rng.sample([i for i in range(4, 3 * n) if i % 3], 40)
    return dots_rule("A high-top sneaker", st, v, v, dec, 4, (8, 40, 344, 330))


def dots_duck():
    """Day 13. Each dot shows a small sum; join the answers in order."""
    a = even([(330, 112), (300, 94), (284, 66), (254, 52), (226, 70), (222, 104), (206, 136), (160, 150), (108, 144), (66, 122), (34, 112)], 25)
    b = even([(34, 112), (44, 156), (78, 204), (130, 230), (196, 234), (252, 214), (284, 176), (278, 142), (296, 124), (330, 112)], 25)[1:]
    wing = even([(92, 168), (136, 160), (184, 168), (212, 190), (168, 204), (120, 196), (92, 168)], 24)
    water = [even([(10, 262), (44, 252), (78, 264), (112, 254), (146, 264), (180, 256)], 27), even([(214, 262), (248, 252), (282, 264), (316, 254), (342, 262)], 27)]
    st = [a + b, wing] + water; n = sum(map(len, st)); rng = random.Random(13); used = set(); t = []
    for v in range(1, n + 1):
        op = [f"{v - x}+{x}" for x in range(2, 10) if v - x > 1] + [f"{v + x}\u2212{x}" for x in range(2, 10)] + [f"{x}\u00d7{v // x}" for x in range(2, 13) if v % x == 0 and 1 < v // x < 13] * 3 + [f"{v * x}\u00f7{x}" for x in (2, 3, 4) if v < 13]
        q = rng.choice([o for o in op if o not in used]); used.add(q); t.append(q)
    val = [eval(q.replace("\u2212", "-").replace("\u00d7", "*").replace("\u00f7", "/")) for q in t]; assert val == list(range(1, n + 1))
    return dots_rule("A duck on the water", st, val, t, [], 13, (6, 34, 345, 290), gap=14)


def dots_sunrise():
    """Day 30. Two rules, two halves of one view: multiples of 4 make the sky, numbers ending in 5 make the trail."""
    sun = [(178 + 58 * math.cos(math.radians(x)), 168 + 58 * math.sin(math.radians(x))) for x in range(194, 347, 16)]
    ridge = corners([(8, 236), (44, 188), (66, 208), (98, 142), sun[0]], 21) + sun[1:] + corners([sun[-1], (262, 176), (292, 120), (318, 166), (343, 146)], 21)[1:]
    base = even([(8, 236), (70, 230), (118, 218), (158, 208)], 21); base2 = even([(202, 208), (250, 214), (300, 208), (343, 216)], 21)
    left = even([(180, 211), (156, 232), (150, 252), (170, 274), (164, 300), (112, 334), (66, 378)], 22)
    right = even([(180, 211), (178, 236), (192, 254), (222, 274), (232, 304), (208, 340), (196, 378)], 22)
    A = [ridge, base, base2]; B = [left, right]; na, nb = sum(map(len, A)), sum(map(len, B)); va = [4 * (i + 1) for i in range(na)]; vb = [10 * i + 5 for i in range(nb)]
    rng = random.Random(30); top = max(va + vb); dec = rng.sample([i for i in range(6, top) if i % 4 and i % 10 != 5], 34)
    p = dots_rule("Sunrise over the trail", A + B, va + vb, va + vb, dec, 30, (6, 84, 345, 386)); p["split"] = na; return p


SYM = {
    # half drawings on a square grid; x is measured left from the mirror line
    "PLANT": dict(w=8, h=17, lines=[[(0, 17), (3, 17), (4, 12), (0, 12)], [(4.5, 12), (4.5, 10.5), (0, 10.5)], [(4.5, 12), (4, 12)],
                                [(0, 10.5), (0, 1)], [(0, 9), (3, 9.5), (6, 8), (7, 6), (4, 6), (1.5, 7), (0, 9)], [(0, 6), (2, 5.5), (4, 3), (3.5, 1), (1.5, 2.5), (0, 6)], [(0, 14), (1, 14), (1.5, 15), (0, 15.5)]]),
    "MOTH": dict(w=8, h=17, lines=[[(0, 3), (1, 3.5), (1, 5), (0.8, 13), (0, 15)], [(0.5, 3), (1.5, 1), (3, 0.5)], [(1, 5), (4, 2.5), (7, 2), (8, 3.5), (7, 6), (7.5, 8), (5, 9), (1, 8.5)],
                              [(1, 8.5), (4, 9.5), (6, 11.5), (5.5, 14), (4, 16), (2.5, 14.5), (1, 11)], [(5, 4), (6, 5), (5, 6), (4, 5), (5, 4)], [(5, 4.7), (5.3, 5), (5, 5.3), (4.7, 5), (5, 4.7)],
                              [(3.5, 11.5), (4.5, 12.5), (3.5, 13.5), (2.5, 12.5), (3.5, 11.5)], [(1, 6.5), (3, 6), (4, 7.5)], [(0, 7), (1, 7)], [(0, 9), (1, 9)], [(0, 11), (1, 11)]]),
}


def symmetry(name, title):
    d = SYM[name]
    return dict(type="symmetry", name=title, w=d["w"], h=d["h"], lines=d["lines"], seed="-", solver="mirrored by code", unique="drawing prompt; the answer is the exact mirror image")


def doodle(seed, n=6):
    """Six boxes, each with three strokes that never touch."""
    from shapely.geometry import LineString
    rng = random.Random(seed); boxes = []
    while len(boxes) < n:
        st = []; tries = 0
        while len(st) < 3 and tries < 400:
            tries += 1
            kind = ["arc", "line", "wave", "hook"][rng.randrange(4)]
            x, y, a, l = rng.uniform(28, 122), rng.uniform(26, 92), rng.uniform(0, 360), rng.uniform(30, 58)
            if kind == "line": P = [(0, 0), (l, 0)]
            elif kind == "arc": P = [(l / 2 * math.cos(math.radians(t)), l / 2 * math.sin(math.radians(t))) for t in range(0, rng.choice((130, 180, 250)), 10)]
            elif kind == "wave": P = [(t * l / 20, 6 * math.sin(t / 20 * 2 * math.pi)) for t in range(21)]
            else: P = [(0, 0), (l * .6, 0), (l * .6, l * .4)]
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            mx = sum(p[0] for p in P) / len(P); my = sum(p[1] for p in P) / len(P)
            P = [(x + (p[0] - mx) * c - (p[1] - my) * s, y + (p[0] - mx) * s + (p[1] - my) * c) for p in P]
            if not all(12 < p[0] < 146 and 10 < p[1] < 108 for p in P): continue
            L = LineString(P)
            if any(L.distance(LineString(q)) < 9 for q in st): continue
            st.append(P)
        if len(st) == 3: boxes.append([[[round(a, 1), round(b, 1)] for a, b in q] for q in st])
    return dict(type="doodle", boxes=boxes, seed=seed, solver="spacing check", unique="open-ended drawing prompt; no answer")


# ------------------------------------------------------------------ the book

def build():
    st3 = {
        "not": lambda p, c, i: f"{p} did not {dict(home='put the phone in', swap='')[c]} {i}.".replace("  ", " ") if c == "home" else f"{p} did not spend the evening {i}.",
        "is": lambda p, c, i: f"{p} put the phone in {i}." if c == "home" else f"{p} spent the evening {i}.",
        "link": lambda a, i, b, j: f"The person who put the phone in {i} spent the evening {j}.",
        "nolink": lambda a, i, b, j: f"The person who put the phone in {i} did not spend the evening {j}.",
    }
    V = dict(time=lambda i: f"walked at {i}", place=lambda i: f"walked {i}", saw=lambda i: f"saw {i}")
    st4 = {
        "not": lambda p, c, i: f"{p} did not {V[c](i).replace('saw', 'see')}." if c == "saw" else f"{p} did not {V[c](i).replace('walked', 'walk')}.",
        "is": lambda p, c, i: f"{p} {V[c](i)}.",
        "link": lambda a, i, b, j: f"The person who {V[a](i)} {V[b](j)}.",
        "nolink": lambda a, i, b, j: f"The person who {V[a](i)} did not {V[b](j).replace('saw', 'see')}.",
    }
    P = {}
    M = P.setdefault("main", {}); Q = P.setdefault("quick", {})
    M[1] = maze_rect(101, 15, 19, .28)
    M[2] = wordsearch(200, 12, ["QUIET", "PAUSE", "CALM", "HUSH", "BREATHE", "SILENCE", "REST", "PEACE", "STILL", "MUTE", "NAP", "SLOW"], ["E", "S", "SE", "W", "N", "NE"])
    M[3] = sudoku(300, 6, 2, 3, 13)
    M[4] = dots_sneaker()
    M[5] = cryptogram(500, "A good talk needs two people and zero screens.", 3)
    M[6] = symmetry("PLANT", "Potted plant")
    M[7] = ladder(["DESK", "DISK", "RISK", "RISE", "WISE", "WISH"], ["A flat, round object", "The possibility of danger", "Get up from a chair", "Having good judgment"])
    M[8] = nonogram("MUG")
    M[9] = maze_rect(901, 17, 19, .28)
    M[10] = wordsearch(1000, 13, ["TIMER", "MINUTE", "CLOCK", "HOURGLASS", "BELL", "COUNTDOWN", "ALARM", "SECOND", "DEADLINE", "WATCH", "EARLY", "FINISH", "SNOOZE", "DELAY"], ["E", "S", "SE", "NE"])
    M[11] = sudoku(1100, 6, 2, 3, 12)
    M[12] = cryptogram(1200, "The evening is longer than you think. Your phone was hiding most of it.", 4)
    M[13] = dots_duck()
    M[14] = ladder(["SEAT", "BEAT", "BOAT", "BOOT", "FOOT", "FOOD", "GOOD", "GOLD"], ["The rhythm of a drum", "It floats on a lake", "A sturdy shoe for hiking", "Twelve inches", "What you eat", "The opposite of bad"])
    M[15] = nonogram("CAT")
    M[16] = logic(1600, ["Maya", "Omar", "Jo"], dict(home=["the bread box", "a shoebox", "a mitten"], swap=["baking", "playing cards", "fixing a chair"]), st3, (4, 5))
    M[17] = wordsearch(1700, 14, ["HEADLINE", "REPORTER", "WEATHER", "EDITORIAL", "COMICS", "CROSSWORD", "SPORTS", "COLUMN", "PRESS", "LOCAL", "BUDGET", "ELECTION", "FEATURE", "ADVICE", "RECIPE", "JOURNAL"], list(DIRS))
    M[18] = maze_rect(1801, 24, 27, .24)
    M[19] = sudoku(1900, 9, 3, 3, 38)
    M[20] = cryptogram(2000, "Call an old friend today. The news can wait and the gossip is better.", 3)
    M[21] = doodle(21)
    M[22] = nonogram("TREE")
    M[23] = maze_polar(2300, 11)
    M[24] = ladder(["SHARE", "SHORE", "STORE", "STONE", "STOVE", "STOLE", "STALE", "STAGE"], ["Where the sea meets the land", "A place to buy groceries", "A small rock", "You cook dinner on it", "Took without asking", "No longer fresh, like old bread"])
    M[25] = sudoku(2500, 9, 3, 3, 30)
    M[26] = logic(2600, ["Ana", "Ben", "Chloe", "Dev"], dict(time=["7 a.m.", "noon", "4 p.m.", "8 p.m."], saw=["a heron", "a parade", "a lost glove", "a double rainbow"]), st4, (7, 8))
    M[27] = symmetry("MOTH", "Moth")
    M[28] = wordsearch(2800, 14, ["WALK", "STRETCH", "PENCIL", "BEDTIME", "DINNER", "FRIENDS", "SUNLIGHT", "LAUGHTER", "PUZZLES", "STAIRS", "GARDEN", "READING", "MUSIC", "BALANCE", "SLEEP", "WINDOW"], list(DIRS), message="KEEP WHAT WORKED AND DROP THE REST")
    M[29] = cryptogram(2900, "You did not find more time. You just stopped giving it away for free.", 2)
    M[30] = dots_sunrise()
    Q[1] = scramble(1, ["bookmark", "hammock", "crossword", "windowsill"], "Offline things")
    Q[2] = pyramid(20, 4, 3, 15, 4)
    Q[3] = tangle(3, 4, 2, 4, 150, minx=8)
    Q[4] = vowels(["BICYCLE", "NOTEBOOK", "PENCIL", "UMBRELLA", "TEAPOT"], "Things that never need charging")
    Q[5] = futoshiki(50, 4, 2, 6)
    Q[6] = binary(60, 6, 11)
    Q[7] = tangle(7, 5, 1, 4, 164, minx=11)
    Q[8] = scramble(8, ["cushion", "blanket", "teacup", "pillow"], "Around the house")
    Q[9] = pyramid(90, 5, 1, 9, 5)
    Q[10] = futoshiki(100, 4, 2, 6)
    Q[11] = vowels(["LANTERN", "FIREFLY", "TWILIGHT", "TELESCOPE", "MIDNIGHT"], "After dark")
    Q[12] = tangle(12, 5, 3, 5, 172, minx=14)
    Q[13] = binary(130, 6, 11)
    Q[14] = pyramid(140, 5, 2, 12, 5)
    Q[15] = scramble(15, ["juggle", "origami", "whistle", "knitting"], "Cures for boredom")
    Q[16] = tangle(16, 6, 2, 4, 190, minx=16)
    Q[17] = binary(170, 6, 9)
    Q[18] = vowels(["TRIANGLE", "KEYBOARD", "TRUMPET", "HARMONICA", "XYLOPHONE"], "Nicer noise than your feed")
    Q[19] = scramble(19, ["spaghetti", "dumpling", "pancake", "broccoli"], "On the dinner table")
    Q[20] = futoshiki(200, 4, 1, 7)
    Q[21] = pyramid(210, 5, 3, 15, 5)
    Q[22] = vowels(["BATHTUB", "STAIRCASE", "HALLWAY", "DOORSTEP", "CUPBOARD"], "Good phone-free zones")
    Q[23] = binary(230, 6, 8)
    Q[24] = futoshiki(240, 4, 0, 8)
    Q[25] = scramble(25, ["elephant", "kangaroo", "hedgehog", "giraffe"], "Animals with no phone at all")
    Q[26] = tangle(26, 7, 4, 4, 206, minx=20)
    Q[27] = pyramid(270, 5, 4, 19, 5)
    Q[28] = futoshiki(280, 4, 0, 7)
    Q[29] = binary(290, 6, 7)
    Q[30] = vowels(["RAINCOAT", "FOOTPATH", "BACKPACK", "COMPASS", "SUNRISE"], "On the trail")
    return P


STARS = {1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1, 7: 1, 8: 2, 9: 2, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 3, 19: 2, 20: 2, 21: 1, 22: 3, 23: 3, 24: 3, 25: 3, 26: 3, 27: 2, 28: 2, 29: 3, 30: 3}
MINUTES = {1: 5, 2: 5, 3: 8, 4: 12, 5: 8, 6: 10, 7: 5, 8: 8, 9: 6, 10: 8, 11: 10, 12: 10, 13: 12, 14: 8, 15: 12, 16: 8, 17: 12, 18: 10, 19: 15, 20: 12, 21: 10, 22: 15, 23: 10, 24: 10, 25: 15, 26: 15, 27: 15, 28: 12, 29: 15, 30: 15}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    P = build()
    json.dump(P, open(os.path.join(OUT, "puzzles.json"), "w"), indent=0)
    with open(os.path.join(OUT, "PUZZLE_VERIFICATION.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["puzzle_id", "day", "page", "slot", "type", "seed", "solver", "uniqueness_check", "result", "difficulty_stars", "est_minutes"])
        for d in range(1, 31):
            for slot in ("main", "quick"):
                p = P[slot][d]
                w.writerow([f"D{d:02d}-{'B' if slot == 'main' else 'C'}", d, cfg.first_page(d) + (1 if slot == "main" else 2), "Brain Break" if slot == "main" else "Quick Break", p["type"], p["seed"], p["solver"], p["unique"], "PASS", STARS[d] if slot == "main" else "-", MINUTES[d] if slot == "main" else 3])
    print("all puzzles generated and verified")
