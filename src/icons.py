"""Thirty rule icons plus small marks. 64-unit grid, one line weight, no logos."""
import math

PH = "M{x} {y}h{w}q4 0 4 4v{h}q0 4 -4 4h-{w}q-4 0 -4 -4v-{h}q0 -4 4 -4z"


def ph(x, y, w=16, h=30): return PH.format(x=x + 4, y=y, w=w - 8, h=h - 8) + f"M{x + w / 2 - 2} {y + h - 4}h4"


def circ(x, y, r): return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


def rays(x, y, a, b, t0=0, t1=360, n=8):
    return "".join(f"M{x + a * math.cos(math.radians(t)):.1f} {y + a * math.sin(math.radians(t)):.1f}L{x + b * math.cos(math.radians(t)):.1f} {y + b * math.sin(math.radians(t)):.1f}" for t in [t0 + (t1 - t0) * i / (n if t1 - t0 == 360 else n - 1) for i in range(n)])


BELL = "M16 44h32M20 44c0 -6 1 -10 1 -16c0 -8 5 -13 11 -13s11 5 11 13c0 6 1 10 1 16M28 48a4 4 0 0 0 8 0M32 15v-4"
CUP = "M14 28h28v16q0 10 -10 10h-8q-10 0 -10 -10zM42 32h4q6 0 6 6t-6 6h-4"

I = {
    1: circ(32, 32, 16) + circ(32, 32, 9) + "M7 14v12q0 4 3 4v22M13 14v12q0 4 -3 4M10 14v10M54 52V14q-6 4 -6 14v6h6",
    2: BELL + "M12 12L52 52",
    3: "M8 46h48M18 46a14 14 0 0 1 28 0" + rays(32, 46, 19, 25, 180, 360, 7) + "M16 53h32",
    4: "M8 30L32 10L56 30M14 26v28h36v-28" + ph(25, 30, 14, 22),
    5: "M8 12h28q4 0 4 4v14q0 4 -4 4H20l-8 7v-7H8q-4 0 -4 -4V16q0 -4 4 -4zM44 24h12q4 0 4 4v14q0 4 -4 4h-2v7l-8 -7H30q-4 0 -4 -4v-2",
    6: "M6 32q26 -30 52 0q-26 30 -52 0z" + circ(32, 32, 9) + circ(32, 32, 3),
    7: circ(32, 32, 24) + "M32 32V13M32 32L48 40M32 5v3M32 56v3M5 32h3M56 32h3",
    8: "M16 4h32q5 0 5 5v46q0 5 -5 5H16q-5 0 -5 -5V9q0 -5 5 -5zM19 14h9v9h-9zM36 14h9v9h-9zM19 31h9v9h-9zM22 52h20|M36 31h9v9h-9z",
    9: "M6 16v36M6 44h42v8M6 36h42v8M48 36q0 -8 -8 -8H24v8M10 30h10v6H10z" + "M50 6l-5 8h7l-5 8",
    10: "M16 8h32M16 56h32M20 8v8q0 8 12 16q-12 8 -12 16v8M44 8v8q0 8 -12 16q12 8 12 16v8M26 50q6 -8 12 0M32 32v10",
    11: circ(32, 32, 22) + "#M32 10a22 22 0 0 1 0 44z",
    12: "M40 10a22 22 0 1 0 14 34a18 18 0 0 1 -14 -34zM48 14l2 4l4 2l-4 2l-2 4l-2 -4l-4 -2l4 -2z",
    13: "M6 34h52q-2 20 -20 20H26q-18 0 -20 -20zM14 34q4 -14 12 -8q4 -12 12 -4q8 -4 10 12M44 6L34 24M50 9L38 25",
    14: "M18 8v48M18 34h24v22M18 14h4v16h-4M42 34h-2M52 40V14M46 20l6 -7l6 7",
    15: "M8 22h38l-9 -9M56 42H18l9 9",
    16: "M18 12h26M18 40h20M44 12a10 14 0 0 1 0 28a10 14 0 0 1 0 -28zM18 12a10 14 0 0 0 0 28M44 22a3 4 0 0 1 0 8a3 4 0 0 1 0 -8zM34 26v30h-24v-24M10 46h24",
    17: "M8 12h40v36q0 6 6 6H14q-6 0 -6 -6zM48 22h10v26q0 6 -5 6M15 20h26M15 28h11v11H15zM31 28h10M31 34h10M31 40h10M15 46h26",
    18: circ(26, 20, 9) + "M8 52q0 -18 18 -18q8 0 13 4M42 46h16",
    19: "M22 28h12v28H22zM28 28v-6M28 22q-6 -6 0 -14q6 8 0 14zM12 56h32M48 34v22M44 34v7q0 3 4 3t4 -3v-7",
    20: "M12 10q6 -4 10 2l4 8q1 4 -4 7q4 10 13 15q4 -5 8 -4l8 5q5 5 0 10q-8 8 -22 -2q-16 -10 -21 -26q-2 -9 4 -15zM38 10q14 2 16 16M37 18q8 1 9 9",
    21: circ(32, 26, 11) + rays(32, 26, 15, 21) + "M6 56q13 -12 26 -4q13 8 26 -4",
    22: "M20 4h24q4 0 4 4v48q0 4 -4 4H20q-4 0 -4 -4V8q0 -4 4 -4z" + circ(32, 17, 7) + ph(26, 31, 12, 21) + "M21 51L43 32",
    23: circ(32, 36, 21) + "M26 6h12M32 6v9M48 18l4 -4M32 36V23M32 36l8 6",
    24: "M8 14h48v42H8zM8 25h48M20 8v11M44 8v11M16 33h7M29 33h7M42 33h7M16 41h7M42 41h7M16 49h7M29 49h7|#M28 38h9v7h-9z",
    25: "M12 18h40M24 18v-7h16v7M16 18l4 40h24l4 -40M26 27l1 22M38 27l-1 22M32 27v22",
    26: circ(32, 32, 24) + circ(32, 32, 2) + "#M32 13l6 19h-12z" + "|M26 32l6 19l6 -19",
    27: CUP + "M22 20q-4 -5 0 -9M30 20q-4 -5 0 -9M38 20q-4 -5 0 -9M10 58h38",
    28: "M8 10h12v12H8zM8 27h12v12H8zM8 44h12v12H8zM28 16h28M28 33h28M28 50h28M10 15l4 4l9 -11M10 32l4 4l9 -11M10 49l4 4l9 -11",
    29: "M22 6h20v14H22zM26 13l4 4 8-9" + "M22 25h20v14H22zM26 32l4 4 8-9" + "M22 44h20v14H22zM26 51l4 4 8-9",
    30: "M6 56L26 24L36 40L42 32L58 56zM26 24V6l14 5l-14 6",
}


def icon(d, size=56):
    raw = I[d]; out = ""
    for n, part in enumerate(raw.split("|")):
        a, _, b = part.partition("#")
        dash = ' stroke-dasharray="2.5 3"' if d == 8 and n else ""
        if a: out += f'<path d="{a}" fill="none"{dash}/>'
        if b: out += f'<path d="{b}" fill="#000"/>'
    w = 1.25 * 64 / size
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}pt" height="{size}pt" stroke="#000" stroke-width="{w:.2f}" stroke-linecap="round" stroke-linejoin="round">{out}</svg>'


if __name__ == "__main__":
    import sys, os
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for d in I: open(f"{o}/rule{d:02d}.svg", "w").write(icon(d, 72))
