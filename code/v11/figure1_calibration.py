"""v11: Figure 1 of the manuscript (calibration of each model's top-1 answer) with 95% intervals.

Usage: python figure1_calibration.py results/results.jsonl.gz --outdir results/figures_v11

Uses each model's canonical run (condition H0, rep0) on every case with a known reference
diagnosis. Top-1 confidence is sorted into 10 equal-width bins by the same rule as the
calibration error in analyze.py (bin = min(int(confidence * 10), 9)), so the bin counts
equal those behind the reported ECE. Each point is mean confidence against observed accuracy
in a bin; marker area is proportional to the number of cases; vertical bars are Wilson 95%
intervals for the accuracy in the bin. Writes Figure1_calibration.png and
calibration_bins_wilson.csv. No model calls and no credentials.

Differences from code/current/plots.py: (1) intervals are drawn; (2) plots.py assigned bins
with numpy.digitize on floating-point edges, which placed some values that lie exactly on a
bin edge (for example 0.6) in the lower bin; this script uses the ECE rule instead, so a few
low-count points differ from the earlier per-set figures. Reported ECE values are unaffected.
"""
import argparse
import csv
import gzip
import json
import math
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

MODELS = ["jev", "opus5_nothink", "opus_verbalized"]
STYLE = {"jev": ("o", "-", "#B5301F", "Jev 1.13"),
         "opus5_nothink": ("s", "--", "#1F6FA8", "Opus 5 (reasoning off)"),
         "opus_verbalized": ("^", ":", "#2E8B47", "Opus 5.5 (reasoning on)")}
PANELS = [("ddxplus", "DDXPlus (n = 1000)"), ("zandi80", "Ophthalmic (n = 80)"),
          ("semigran45", "Semigran (n = 45)")]


def wilson(k, n, z=1.959964):
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load(path):
    rows = defaultdict(lambda: defaultdict(list))
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as f:
        for line in f:
            r = json.loads(line)
            if (r["model"] not in MODELS or r.get("error") or not r.get("true_dx")
                    or not r["job_id"].startswith("H0|") or not r["job_id"].endswith("|rep0")):
                continue
            p = r["probs"]
            k = max(sorted(p), key=p.get)          # alphabetical tie-break, as in analyze.py
            rows[r["dataset"]][r["model"]].append((p[k], k == r["true_dx"]))
    return rows


def bin_table(rows):
    out = []
    for ds, _ in PANELS:
        for m in MODELS:
            conf = np.array([c for c, _ in rows[ds][m]])
            corr = np.array([x for _, x in rows[ds][m]], float)
            idx = np.minimum((conf * 10).astype(int), 9)
            for b in range(10):
                s = idx == b
                if s.any():
                    n, k = int(s.sum()), int(corr[s].sum())
                    lo, hi = wilson(k, n)
                    out.append({"dataset": ds, "model": m, "bin": f"{b / 10:.1f}-{(b + 1) / 10:.1f}",
                                "n": n, "correct": k, "mean_confidence": round(float(conf[s].mean()), 4),
                                "accuracy": round(k / n, 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4),
                                "n_total": len(conf)})
    return out


def draw(bins, path):
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlelocation": "left", "legend.frameon": False,
                         "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 400,
                         "savefig.bbox": "tight", "font.family": "DejaVu Sans"})
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.95), sharey=True, layout="constrained")
    for ax, (ds, title), letter in zip(axs, PANELS, "ABC"):
        ax.plot([0, 1], [0, 1], color="0.6", lw=0.8, ls=(0, (4, 2)), zorder=1)
        for m in MODELS:
            mk, ls, col, _ = STYLE[m]
            d = [b for b in bins if b["dataset"] == ds and b["model"] == m]
            x = np.array([b["mean_confidence"] for b in d])
            y = np.array([b["accuracy"] for b in d])
            lo = np.array([b["ci_low"] for b in d])
            hi = np.array([b["ci_high"] for b in d])
            n = np.array([b["n"] for b in d])
            ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="none", ecolor=col, elinewidth=0.7, alpha=0.55, zorder=2)
            ax.plot(x, y, ls=ls, color=col, lw=1.1, zorder=3)
            ax.scatter(x, y, s=np.maximum(8, 150 * n / d[0]["n_total"]), marker=mk, color=col,
                       edgecolor="white", linewidth=0.4, zorder=4)
        ax.set_xlim(0.15, 1.08)
        ax.set_ylim(-0.08, 1.1)
        ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xlabel("Top-1 confidence")
        ax.set_title(title)
        ax.grid(color="0.92", lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.text(-0.2 if letter == "A" else -0.08, 1.02, letter, transform=ax.transAxes, fontsize=10,
                fontweight="bold", va="bottom", ha="left")
    axs[0].set_ylabel("Observed accuracy")
    handles = [Line2D([], [], color="0.6", lw=0.8, ls=(0, (4, 2)), label="Perfect calibration")]
    handles += [Line2D([], [], color=c, ls=ls, lw=1.1, marker=mk, ms=5, label=lab) for mk, ls, c, lab in STYLE.values()]
    handles += [Line2D([], [], color="0.35", lw=0.7, marker="|", ms=7, ls="none", label="95% interval")]
    fig.legend(handles=handles, loc="outside lower center", ncols=5, columnspacing=1.2, handletextpad=0.5)
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    bins = bin_table(load(a.results))
    with open(os.path.join(a.outdir, "calibration_bins_wilson.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in bins[0] if k != "n_total"], extrasaction="ignore")
        w.writeheader()
        w.writerows(bins)
    draw(bins, os.path.join(a.outdir, "Figure1_calibration.png"))
    print(f"wrote Figure1_calibration.png and calibration_bins_wilson.csv ({len(bins)} bins) to {a.outdir}")


if __name__ == "__main__":
    main()
