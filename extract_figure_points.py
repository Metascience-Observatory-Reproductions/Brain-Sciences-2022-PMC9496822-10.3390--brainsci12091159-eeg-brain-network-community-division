"""Read the plotted points of Figure 6 (page 10) out of the article PDF and convert them to axis units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--brainsci12091159.pdf (open access, not redistributed with this repository).
Writes `Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv`,
one row per plotted marker: figure, panel, series, subject, x and y position on the page (pt) and
the value read off the y axis.

How it works. Figure 6 is vector graphics. Each marker is a small filled shape (GAcut: light-blue
triangle, Ncut: green circle, MFMICD: orange square) whose centre is the centre of its bounding box;
the 16 markers of a series, in drawing order, are subjects 1 to 16. The y axis of each panel is
calibrated from its 8 major tick marks (thin black filled rectangles, 1.8 pt wide, left of the
plot): value = a + b * y_pt, a least-squares line; the largest tick residual is printed. The tick
labels are drawn as outlines, not text, so they are typed in below from the printed figure:
panel (a), Q: 0.30, 0.35, ..., 0.65; panel (b), NMI: 0.360, 0.365, ..., 0.395.

Run:  python extract_figure_points.py
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--brainsci12091159.pdf"
OUT = HERE / "Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv"
PAGE = 10                      # 1-based page of Figure 6
SERIES = {                     # fill colour (rounded to 2 decimals) -> series name
    (0.30, 0.75, 0.93): "GAcut",
    (0.39, 0.83, 0.07): "Ncut",
    (1.00, 0.41, 0.16): "MFMICD",
}
# panel -> (x range in pt, tick labels from the top of the page downwards: highest value first)
PANELS = {
    "a": ((185, 345), np.linspace(0.65, 0.30, 8)),   # y axis "Q"
    "b": ((385, 545), np.linspace(0.395, 0.36, 8)),  # y axis "NMI"
}
Y_PLOT = (436, 566)            # y range of the plots on the page, pt


def main():
    page = fitz.open(str(PDF))[PAGE - 1]
    draw = [d for d in page.get_drawings(extended=True) if d.get("type") not in ("clip", "group")]
    rows = []
    for panel, ((x0, x1), labels) in PANELS.items():
        # major ticks: black filled rectangles 1.8 pt wide, 0.5 pt high, left of the plot area
        ticks = sorted(
            (d["rect"].y0 + d["rect"].y1) / 2 for d in draw
            if d.get("fill") == (0.0, 0.0, 0.0)
            and 1.7 < d["rect"].width < 1.9 and 0.4 < d["rect"].height < 0.7
            and x0 - 3 < d["rect"].x0 < x0 + 1 and Y_PLOT[0] < d["rect"].y0 < Y_PLOT[1])
        assert len(ticks) == 8, (panel, ticks)
        b, a = np.polyfit(ticks, labels, 1)
        resid = np.abs(a + b * np.array(ticks) - labels).max()
        print(f"panel ({panel}): value = {a:.6f} + {b:.8f} * y_pt, largest tick residual {resid:.2e}")
        for name_rgb, series in SERIES.items():
            marks = [d for d in draw
                     if d.get("fill") is not None and tuple(round(c, 2) for c in d["fill"]) == name_rgb
                     and 1.9 < d["rect"].width < 3.2 and x0 < d["rect"].x0 < x1
                     and Y_PLOT[0] < d["rect"].y0 < Y_PLOT[1]]
            # legend key (drawn after the series) is dropped: the first 16 markers are the subjects
            marks = marks[:16]
            assert len(marks) == 16, (panel, series, len(marks))
            for k, d in enumerate(marks, 1):
                x = (d["rect"].x0 + d["rect"].x1) / 2
                y = (d["rect"].y0 + d["rect"].y1) / 2
                rows.append({"figure": "Figure 6", "panel": panel, "series": series, "subject": k,
                             "x_pt": f"{x:.4f}", "y_pt": f"{y:.4f}", "value": repr(float(a + b * y))})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} points to {OUT.name}")


if __name__ == "__main__":
    main()
