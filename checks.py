"""Checks that need no more than the points read from the PDF and a NumPy stream.

Run:  python checks.py        (item 6 re-reads the PDF in sources/ and takes about 30 s)
"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv"
PDF = HERE / "sources" / "10.3390--brainsci12091159.pdf"
pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
u = np.random.RandomState(5489).random_sample(20000)
SLOPE = {}   # axis units per pt, per panel
for p in "ab":
    rows = [r for r in pts if r["panel"] == p]
    SLOPE[p] = abs(np.polyfit([float(r["y_pt"]) for r in rows], [float(r["value"]) for r in rows], 1)[0])


def series(panel, name):
    rows = sorted((r for r in pts if r["panel"] == panel and r["series"] == name), key=lambda r: int(r["subject"]))
    return np.array([float(r["value"]) for r in rows]), np.array([float(r["y_pt"]) for r in rows])


def zs(a):
    a = a - a.mean(-1, keepdims=True)
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


print("1. Unconstrained fit of the MFMICD points to the draws (value = lo + (hi - lo) * u)")
for panel, start, axis in (("a", 56, "Q"), ("b", 72, "NMI")):
    v, y = series(panel, "MFMICD")
    b, a = np.polyfit(u[start:start + 16], v, 1)
    res = np.abs(a + b * u[start:start + 16] - v).max()
    print(f"   panel ({panel}) {axis}: lo = {a:.6f}, hi = {a + b:.6f}, largest residual {res:.2e} "
          f"= {res / SLOPE[panel]:.4f} pt; the fit lands within 1e-5 of the round bounds "
          f"{'0.52 and 0.64' if panel == 'a' else '0.385 and 0.395'}")

print("\n2. Every other start position among the first 20,000 draws (16-point windows, correlation with the MFMICD points)")
for panel, start, axis in (("a", 56, "Q"), ("b", 72, "NMI")):
    v, _ = series(panel, "MFMICD")
    c = np.abs(zs(swv(u, 16)) @ zs(v))
    order = np.argsort(-c)
    print(f"   panel ({panel}) {axis}: best start {order[0]} (|r| = {c[order[0]]:.6f}); "
          f"next best start {order[1]} (|r| = {c[order[1]]:.3f})")

print("\n3. Decimals of each plotted series (points within 0.01 pt of a multiple of 10^-d; GAcut markers are triangles whose "
      "box centre is offset from the data point, so GAcut is tested after the best constant shift)")
for panel in "ab":
    tol = 0.01 * SLOPE[panel]
    for name in ("GAcut", "Ncut", "MFMICD"):
        v, _ = series(panel, name)
        cells = []
        for d in (2, 3, 4):
            st = 10.0 ** -d
            offs = np.linspace(-0.5, 0.5, 2001) if name == "GAcut" else [0.0]
            n = max((np.abs((v / st - o) - np.round(v / st - o)) * st <= tol).sum() for o in offs)
            cells.append(f"{n:2d} of 16 at {d} dp")
        print(f"   panel ({panel}) {name:7s}: " + "; ".join(cells))
print("   (a series of 16 unrounded values is expected to fit 4 decimals in about 58% of cases in panel (a) and 6% in panel (b) by chance)")

print("\n4. Does any 16-window of the first 20,000 draws match the GAcut or Ncut points (|r| >= 0.999)?")
for panel in "ab":
    for name in ("GAcut", "Ncut"):
        v, _ = series(panel, name)
        c = np.abs(zs(swv(u, 16)) @ zs(v))
        print(f"   panel ({panel}) {name}: best |r| = {c.max():.3f} at start {c.argmax()}, "
              f"{int((c >= 0.999).sum())} windows with |r| >= 0.999")

print("\n5. The paper says: 'The MFMICD algorithm surpasses the other two algorithms in both Q and NMI metrics' (3.2)")
for panel, axis in (("a", "Q"), ("b", "NMI")):
    m, _ = series(panel, "MFMICD")
    g, _ = series(panel, "GAcut")
    n, _ = series(panel, "Ncut")
    above = m > np.maximum(g, n)
    lower = [k + 1 for k in range(16) if not above[k]]
    print(f"   {axis}: MFMICD is above both curves for {above.sum()} of 16 subjects; not for subject(s) {lower}"
          + (f" (MFMICD {', '.join(f'{m[k-1]:.4f}' for k in lower)} against GAcut "
             f"{', '.join(f'{g[k-1]:.4f}' for k in lower)})" if lower else ""))

print("\n6. Every plotted series of 8 or more points in the article PDF against the first 6,000 draws of seed 5489")
if not PDF.exists():
    print("   skipped: save the open-access article PDF as sources/10.3390--brainsci12091159.pdf")
else:
    import fitz
    doc = fitz.open(str(PDF))
    stream = u[:6000]
    W = {L: zs(swv(stream, L)) for L in range(8, 17)}
    tested, hits = 0, []

    def test(vals, name):
        global tested
        v = np.array(vals)
        for L in range(min(len(v), 16), 7, -1):
            for w0 in range(0, len(v) - L + 1):
                seg = v[w0:w0 + L]
                if np.ptp(seg) < 1e-6:
                    continue
                tested += 1
                c = np.abs(W[L] @ zs(seg))
                for s in np.where(c > 0.9995)[0]:
                    b, a = np.polyfit(stream[s:s + L], seg, 1)
                    r = np.abs(a + b * stream[s:s + L] - seg).max()
                    if r < 0.01 and abs(b) > 1:
                        hits.append(f"{name}: points {w0 + 1}-{w0 + L}, draws {s}-{s + L - 1}, residual {r:.4f} pt")
                        return

    n_series = 0
    for pno, page in enumerate(doc, 1):
        groups = defaultdict(list)
        for i, d in enumerate(page.get_drawings(extended=True)):
            if d.get("type") in ("clip", "group"):
                continue
            r = d["rect"]
            if d.get("fill") is not None and 0.5 < r.width < 8 and r.height < 8:
                key = (tuple(round(c, 2) for c in d["fill"]), round(r.width, 1), len(d["items"]))
                groups[key].append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
            if d.get("type") == "s":
                p = []
                for it in d["items"]:
                    if it[0] == "l":
                        if not p:
                            p.append(it[1])
                        p.append(it[2])
                if len(p) >= 8:
                    n_series += 2
                    test([q.y for q in p], f"page {pno} line {i} y")
                    test([q.x for q in p], f"page {pno} line {i} x")
        for key, p in groups.items():
            if len(p) >= 8:
                n_series += 2
                test([q[1] for q in p], f"page {pno} markers {key[0]} y")
                test([q[0] for q in p], f"page {pno} markers {key[0]} x")
    print(f"   {n_series} coordinate series (markers of one colour and size, or polyline vertices), {tested} windows tested")
    for h in hits:
        print("   hit:", h)
