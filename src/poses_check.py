"""Draws every movement and checks what a reader would notice: joints that bend the wrong way, hands that miss what they hold,
and shoes that sink through or float over the floor. Imported by qa.py; run it alone to see the list."""
import rig
from moves import ALL, BUST


def problems():
    bad = []
    for d, draw in ALL.items():
        rig.WARN.clear(); scenes, _ = draw(); bad += [(d, *w) for w in rig.WARN]
        for i, s in enumerate(scenes, 1):
            y = [sh.geom.bounds[1] for sh in s.shapes if sh.role == "shoe"]
            if d in BUST or not y: continue
            # Day 2 figure 3 steps one foot forward, so that shoe rests on the nearer floor in front of the threshold.
            floor_limit = -12.4 if (d, i) == (2, 3) else -.15
            if min(y) < floor_limit: bad.append((d, i, "shoe below the floor", round(min(y), 2)))
            if (d, i) == (2, 3) and min(y) > -8: bad.append((d, i, "front foot is not forward", round(min(y), 2)))
            low = min(sh.geom.bounds[1] for sh in s.shapes if sh.geom is not None and sh.role)
            if low > .4 and d not in (9, 11, 19): bad.append((d, i, "figure floats", round(low, 2)))
    rig.WARN.clear(); return bad


if __name__ == "__main__":
    b = problems(); print("\n".join(map(str, b)) or "30 movements, 90 drawings: no problems"); raise SystemExit(bool(b))
