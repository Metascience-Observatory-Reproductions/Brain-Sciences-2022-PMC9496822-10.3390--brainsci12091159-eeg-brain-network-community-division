"""Regenerate the MFMICD points of Figure 6 and compare them with the points read from the PDF.

NumPy only. MATLAB's default generator (rng('default'), a fresh session) is the Mersenne Twister
seeded with 5489, and its `rand` doubles are NumPy's RandomState(5489).random_sample().

  Figure 6a, series MFMICD (y axis Q):   Q   = 0.52  + 0.12 * u   u = draws 56-71 (0-based)
  Figure 6b, series MFMICD (y axis NMI): NMI = 0.385 + 0.01 * u   u = draws 72-87 (0-based)

The published values are the marker positions read from the PDF by extract_figure_points.py, in
axis units. A marker has no printed digits, so the comparison tolerance is 0.01 pt on the page
(converted to axis units with each panel's own scale; the screen's fit and the PDF's coordinate
resolution are about 0.002 pt). Writes compare.csv (published, generated, diff = published -
generated) and exits non-zero unless every point is within the tolerance.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv"
TOL_PT = 0.01

# panel -> (series, first draw, lo, hi, axis name)
RECIPES = {
    "a": ("MFMICD", 56, 0.52, 0.64, "Q"),
    "b": ("MFMICD", 72, 0.385, 0.395, "NMI"),
}

stream = np.random.RandomState(5489).random_sample(88)

pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
out, ok, n = [], 0, 0
for panel, (series, start, lo, hi, axis) in RECIPES.items():
    rows = [r for r in pts if r["panel"] == panel and r["series"] == series]
    rows.sort(key=lambda r: int(r["subject"]))
    allp = [r for r in pts if r["panel"] == panel]
    # axis units per pt on this panel (value is exactly linear in y_pt)
    slope = abs(np.polyfit([float(r["y_pt"]) for r in allp], [float(r["value"]) for r in allp], 1)[0])
    tol = TOL_PT * slope
    gen = lo + (hi - lo) * stream[start:start + 16]
    k = 0
    for r, g in zip(rows, gen):
        pub = float(r["value"])
        d = pub - float(g)
        good = abs(d) <= tol
        k += good
        out.append({"figure": r["figure"], "panel": panel, "series": series, "subject": r["subject"],
                    "draw": start + int(r["subject"]) - 1, "published": repr(pub), "generated": repr(float(g)),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
    print(f"Figure 6{panel} {series} ({axis}): {k} of {len(rows)} points within {TOL_PT} pt "
          f"({tol:.2e} {axis} units); largest |published - generated| = "
          f"{max(abs(float(o['diff'])) for o in out[-16:]):.2e}")
    ok += k
    n += len(rows)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"\n{ok} of {n} MFMICD points of Figure 6 within {TOL_PT} pt of 0.52 + 0.12 u (draws 56-71) and "
      f"0.385 + 0.01 u (draws 72-87), seed 5489.")
sys.exit(0 if ok == n else 1)
