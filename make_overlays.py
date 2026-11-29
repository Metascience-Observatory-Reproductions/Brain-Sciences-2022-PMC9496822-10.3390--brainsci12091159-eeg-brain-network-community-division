"""Overlay the generated values on Figure 6 of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every point that replay.py reproduces (the MFMICD series of panels a and b),
  - a black + at the generated value (0.52 + 0.12 u, 0.385 + 0.01 u), at the point's own x position and
    the y position of the generated value,
  - a grey ring around every other extracted point (GAcut and Ncut series, not reproduced),
  - a label on each reproduced series with its draws and constants.

Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib; run extract_figure_points.py
and replay.py first (this script reads the points CSV and compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--brainsci12091159.pdf"
POINTS = HERE / "Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv"
OUT = HERE / "overlays"
ZOOM = 6          # render scale, pixels per pt
TOL_PT = 0.01     # the tolerance of replay.py
PAGE = 10
LABELS = {"a": "draws 56-71\n0.52 + 0.12 u", "b": "draws 72-87\n0.385 + 0.01 u"}


def main():
    OUT.mkdir(exist_ok=True)
    pts = [{"panel": r["panel"], "series": r["series"], "subject": int(r["subject"]),
            "x": float(r["x_pt"]), "y": float(r["y_pt"]), "value": float(r["value"])}
           for r in csv.DictReader(open(POINTS, encoding="utf-8"))]
    gen = {(r["panel"], r["series"], int(r["subject"])): float(r["generated"])
           for r in csv.DictReader(open(HERE / "compare.csv"))}
    # y position (pt) of a value: exactly linear within a panel, y = alpha + beta * value
    cal = {}
    for p in "ab":
        rows = [r for r in pts if r["panel"] == p]
        beta, alpha = np.polyfit([r["value"] for r in rows], [r["y"] for r in rows], 1)
        cal[p] = (alpha, beta)
    repro, other, maxdiff = [], [], 0.0
    for r in pts:
        key = (r["panel"], r["series"], r["subject"])
        alpha, beta = cal[r["panel"]]
        if key in gen and abs(r["value"] - gen[key]) * abs(beta) <= TOL_PT:
            r["y_gen"] = alpha + beta * gen[key]
            maxdiff = max(maxdiff, abs(r["value"] - gen[key]))
            repro.append(r)
        else:
            other.append(r)

    page = fitz.open(str(PDF))[PAGE - 1]
    xs, ys = [r["x"] for r in pts], [r["y"] for r in pts]
    # whole of both panels with axes, legend and panel letters (the caption below is left out)
    clip = fitz.Rect(min(xs) - 40, min(ys) - 18, max(xs) + 25, max(ys) + 22)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]

    w_in = 7.0
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=150)
    for ax in axes:
        ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 6 as published", fontsize=10)
    axes[1].set_title(f"Figure 6: {len(repro)} of {len(pts)} points reproduced by MATLAB rand, seed 5489 (rng('default'))",
                      fontsize=10)
    ax = axes[1]
    ax.scatter([r["x"] for r in other], [r["y"] for r in other], s=30, facecolors="none", edgecolors="0.55", linewidths=0.6)
    ax.scatter([r["x"] for r in repro], [r["y"] for r in repro], s=34, facecolors="none", edgecolors="#d62728", linewidths=0.8)
    ax.scatter([r["x"] for r in repro], [r["y_gen"] for r in repro], s=16, marker="+", color="black", linewidths=0.7)
    for p, label in LABELS.items():
        grp = [r for r in repro if r["panel"] == p]
        ax.annotate(label, (np.mean([r["x"] for r in grp]), min(r["y"] for r in grp) - 7), ha="center", va="bottom",
                    fontsize=6, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#d62728", lw=0.4, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published point, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7.5, frameon=False)
    fig.text(0.5, 0.075, f"largest |published - generated| in this figure: {maxdiff:.1e} (axis units: Q in panel a, NMI in panel b)",
             ha="center", fontsize=7, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.14, wspace=0.03)
    fig.savefig(OUT / "figure_6_overlay.png")
    plt.close(fig)
    print("wrote overlays/figure_6_overlay.png:", len(repro), "of", len(pts), "points reproduced")


if __name__ == "__main__":
    main()
