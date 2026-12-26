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


if __name__ == "__main__":
    FIGS = {k.upper(): f for k, f in list(globals().items())
            if k[0] == "l" and k[1:].isdigit()}
    for key in (sys.argv[1:] or FIGS):
        FIGS[key.upper()]()
