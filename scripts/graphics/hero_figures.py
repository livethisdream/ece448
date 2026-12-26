#!/usr/bin/env python3
"""ECE 448 title-page hero figures: one picture per lesson, for the right half of the
title frame.

Neil, 2026-12-24, on what a title page is for: "should it have an image for
eye candy? I think yes", and of the three ways to get one, "Purpose-made hero
figure". A hero is drawn to be looked at while cadets walk in, so it carries
no labels, no axes, and no caption. It shows the lesson's subject in the
lesson's own drawing style and colors: blue for the thing itself, purple and
teal where two things need telling apart.

    python scripts/graphics/hero_figures.py          # all
    python scripts/graphics/hero_figures.py L02      # one

Output: book/extras/viz/img/LNN-hero.svg, transparent, so it sits on the
light and the dark page alike. Use mid-tones; a near-black or near-white
stroke disappears on one of the two.
"""
from __future__ import annotations
import io
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_font_stack import apply_font_stack  # noqa: E402

BLUE = "#2f7fc4"      # mid blue: reads on white and on the dark page
PURPLE = "#a04f93"
TEAL = "#1f8a9c"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"

plt.rcParams.update({"svg.fonttype": "none"})


def save(fig, name):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight", pad_inches=0.02, transparent=True)
    plt.close(fig)
    (OUT / name).write_text(apply_font_stack(buf.getvalue()), encoding="utf-8")
    print("wrote", OUT / name)


def l03():
    """Lesson 3, signal space: 8-PSK received through noise. Each point has
    become a cloud, the boundaries run between the clouds, and the few samples
    that strayed into a neighbor's region stand out."""
    rng = np.random.default_rng(3)
    fig, ax = plt.subplots(figsize=(6.4, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    ang = np.pi / 4 * np.arange(8) + np.pi / 8
    c = np.exp(1j * ang)
    for a in ang + np.pi / 8:                      # the decision boundaries
        ax.plot([0.12 * np.cos(a), 1.62 * np.cos(a)], [0.12 * np.sin(a), 1.62 * np.sin(a)],
                color=TEAL, lw=2.0, alpha=0.6, solid_capstyle="round")
    for p in c:                                    # a soft glow behind each cloud
        for r in np.linspace(0.36, 0.08, 8):
            ax.add_patch(Circle((p.real, p.imag), r, fc=BLUE, ec="none", alpha=0.045))
    k = np.repeat(np.arange(8), 52)
    z = c[k] + 0.155 * (rng.standard_normal(k.size) + 1j * rng.standard_normal(k.size))
    wrong = np.argmin(np.abs(z[:, None] - c[None, :]), axis=1) != k
    ax.scatter(z[~wrong].real, z[~wrong].imag, s=26, color=BLUE, alpha=0.62, lw=0)
    ax.scatter(z[wrong].real, z[wrong].imag, s=62, color=PURPLE, lw=0, zorder=4)
    ax.scatter(c.real, c.imag, s=210, color=BLUE, edgecolor="white", lw=2.2, zorder=5)
    ax.set_xlim(-1.65, 1.65); ax.set_ylim(-1.65, 1.65)
    save(fig, "L03-hero.svg")


if __name__ == "__main__":
    FIGS = {k.upper(): f for k, f in list(globals().items())
            if k[0] == "l" and k[1:].isdigit()}
    for key in (sys.argv[1:] or FIGS):
        FIGS[key.upper()]()
