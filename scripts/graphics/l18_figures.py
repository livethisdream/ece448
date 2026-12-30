#!/usr/bin/env python3
"""L18 figures (ADS-B).

  L18-modes-*   : Mode S, where a radar asks and the aircraft answers, beside
                  ADS-B, where the aircraft sends to everyone without being asked
  L18-ppm       : the Mode S preamble and five data bits as 0.5 us chips: pulses
                  at 0, 1.0, 3.5, and 4.5 us, then a 1 as pulse-quiet and a 0 as
                  quiet-pulse
  L18-frame     : the 112 bits of a DF17 message as its five fields (not to
                  scale), with Sun's example 8D4840D6202CC371C32CE0576098 split
                  under them
  L18-me-*      : what the 56-bit ME field holds in an identification, a
                  position, and a velocity message
  L18-threshold : the Framer threshold between the noise floor and the pulses
  L18-character : the start of the example's ME field, read as a type code and
                  6-bit characters

Color: navy is the signal. In L18-ppm a bit that is 1 is purple and a bit that
is 0 teal, as in L17. In L18-frame the aircraft's address is purple and the ME
field teal. In L18-me-* and L18-character the type code is purple; in
L18-character the characters are teal. In L18-threshold the threshold is purple.

The GNU Radio screenshots are not generated here; they keep GNU Radio's own
colors. L18-run, L18-run-noise, and L18-one-message are cut from L18-adsb-rx.png
and L18-adsb-noise.png, with the sliders left off. L18-chain-rx and
L18-swap-source are cut from L18-grc-rx.png. In L18-chain-tx and
L18-chain-pluto the blocks of the flowgraph are moved closer together and the
variables are cropped off.

The retired deck keeps its own older copies in book/extras/slides; this script
does not write there.

    python3 scripts/graphics/l18_figures.py
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 15,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l17_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

EXAMPLE = "8D4840D6202CC371C32CE0576098"      # Sun, The 1090 Megahertz Riddle
CHARS = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"

# an airliner from above, nose up, 2 units long
PLANE = np.array([(0, 1), (.09, .82), (.1, .35), (.95, -.2), (.95, -.38), (.1, -.12), (.07, -.62), (.36, -.86), (.36, -1),
                  (0, -.9), (-.36, -1), (-.36, -.86), (-.07, -.62), (-.1, -.12), (-.95, -.38), (-.95, -.2), (-.1, .35), (-.09, .82)])


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    s = re.sub(r"[ \t]+$", "", s, flags=re.M)
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def plane(ax, x, y, size, deg, color):
    a = np.radians(deg)
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    ax.add_patch(Polygon(PLANE @ rot.T * size + (x, y), closed=True, fc=color, ec="none"))


def tower(ax, x, y, h, dish=False):
    ax.plot([x - 0.28, x, x + 0.28], [y, y + h, y], color=NAVY, lw=2.6, solid_joinstyle="round")
    ax.plot([x - 0.15, x + 0.15], [y + 0.45 * h] * 2, color=NAVY, lw=2.2)
    if dish:
        t = np.linspace(-1.1, 1.1, 40)
        ax.plot(x + 0.62 - 0.62 * np.cos(t) - 0.06, y + h + 0.1 + 0.42 * np.sin(t), color=NAVY, lw=4, solid_capstyle="round")
    else:
        ax.plot([x], [y + h], "o", color=NAVY, ms=8)


def arrow(ax, a, b, color=NAVY):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.6", color=color, lw=2.4, shrinkA=0, shrinkB=0))


def modes():
    fig, ax = plt.subplots(figsize=(6.2, 4.0)); ax.axis("off"); ax.set_aspect("equal")
    plane(ax, 5.0, 3.35, 0.72, -90, NAVY); tower(ax, 0.8, 0, 1.0, dish=True)
    arrow(ax, (1.55, 1.75), (4.05, 3.45)); arrow(ax, (4.35, 2.75), (1.75, 0.98))
    ax.text(2.5, 2.95, "asks at\n1030 MHz", ha="right", va="center", color=INK, fontsize=18, linespacing=1.15)
    ax.text(3.45, 1.45, "answers at\n1090 MHz", ha="left", va="center", color=INK, fontsize=18, linespacing=1.15)
    ax.text(0.8, -0.12, "radar", ha="center", va="top", color=INK, fontsize=18)
    ax.set_xlim(-0.1, 6.1); ax.set_ylim(-0.55, 4.2)
    write("L18-modes-s", fig)
    fig, ax = plt.subplots(figsize=(6.2, 4.0)); ax.axis("off"); ax.set_aspect("equal")
    plane(ax, 3.0, 3.35, 0.72, -90, NAVY); tower(ax, 0.75, 0, 1.0)
    plane(ax, 5.35, 1.35, 0.55, 60, NAVY)
    ax.add_patch(Rectangle((2.55, 0.02), 0.95, 0.5, fc=TINT, ec=NAVY, lw=2.2)); ax.plot([2.75, 2.75], [0.52, 1.05], color=NAVY, lw=3)
    arrow(ax, (2.5, 2.72), (1.0, 1.2)); arrow(ax, (3.0, 2.55), (3.0, 1.0)); arrow(ax, (3.6, 2.75), (4.75, 1.8))
    ax.text(4.0, 3.45, "sends at\n1090 MHz", ha="left", va="center", color=INK, fontsize=18, linespacing=1.15)
    for x, s in ((0.75, "tower"), (3.0, "your Pluto"), (5.3, "aircraft")):
        ax.text(x, -0.12, s, ha="center", va="top", color=INK, fontsize=18)
    ax.set_xlim(-0.1, 6.1); ax.set_ylim(-0.55, 4.2)
    write("L18-modes-adsb", fig)


def ppm():
    pre = [1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0]
    bits = [1, 0, 0, 0, 1]
    fig, ax = plt.subplots(figsize=(13.4, 3.9))
    for i, c in enumerate(pre):
        if c:
            ax.add_patch(Rectangle((i / 2, 0), 0.5, 1, fc=NAVY, ec=NAVY, lw=1))
            ax.text(i / 2 + 0.25, 1.08, f"{i / 2:g}", ha="center", va="bottom", fontsize=18, color=GRAY)
    for k, b in enumerate(bits):
        x, col = 8 + k, PURPLE if b else TEAL
        ax.add_patch(Rectangle((x + (0 if b else 0.5), 0), 0.5, 1, fc=col, ec=col, lw=1))
        ax.text(x + 0.5, 1.08, str(b), ha="center", va="bottom", fontsize=23, color=col)
    for x in range(8, 14):
        ax.plot([x, x], [0, 1.45], color=RULE, lw=1.6, zorder=0)
    for a, b, s in ((0, 7.95, "preamble, 8 \u00b5s"), (8.05, 13, "data, 1 \u00b5s a bit")):
        ax.plot([a, b], [1.62, 1.62], color=GRAY, lw=1.8)
        ax.text((a + b) / 2, 1.7, s, ha="center", va="bottom", fontsize=20, color=INK)
    ax.plot([0, 13], [0, 0], color=GRAY, lw=1.4)
    ax.set_xlim(-0.1, 13.1); ax.set_ylim(-0.02, 2.1)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xticks(range(0, 14)); ax.tick_params(axis="x", labelsize=17); ax.set_xlabel("time (\u00b5s)", fontsize=18)
    write("L18-ppm", fig)


def frame():
    fields = [("DF", 5, 8, NAVY), ("CA", 3, 8, NAVY), ("ICAO", 24, 20, PURPLE), ("ME", 56, 42, TEAL), ("PI", 24, 22, NAVY)]
    names = {"DF": "format", "CA": "capability", "ICAO": "aircraft\u2019s address", "ME": "the message", "PI": "parity"}
    hexes = [(0, 16, EXAMPLE[:2], NAVY), (16, 36, EXAMPLE[2:8], PURPLE), (36, 78, EXAMPLE[8:22], TEAL), (78, 100, EXAMPLE[22:], NAVY)]
    fig, ax = plt.subplots(figsize=(13.4, 3.3))
    x = 0
    for name, n, wd, col in fields:
        ax.add_patch(Rectangle((x + 0.25, 1), wd - 0.5, 1, fc=TINT, ec=col, lw=2))
        ax.text(x + wd / 2, 1.66, name, ha="center", va="center", fontsize=23, color=col)
        ax.text(x + wd / 2, 1.24, f"{n} bits", ha="center", va="center", fontsize=17, color=INK)
        ax.text(x + wd / 2, 2.12, names[name], ha="center", va="bottom", fontsize=17, color=GRAY) if name != "DF" and name != "CA" else None
        x += wd
    for a, b, hx, col in hexes:
        ax.plot([a + 0.5, b - 0.5], [0.8, 0.8], color=col, lw=2.4)
        ax.text((a + b) / 2, 0.42, hx, ha="center", va="center", fontsize=24, color=col)
    ax.set_xlim(-0.5, 100.5); ax.set_ylim(0.1, 2.5); ax.axis("off")
    write("L18-frame", fig)


def me_fields():
    for tag, rows in (("ident", ["type 1\u20134", "category", "callsign, eight\n6-bit characters"]),
                      ("position", ["type 9\u201318", "altitude", "latitude and\nlongitude"]),
                      ("velocity", ["type 19", "east and north\nspeeds", "climb rate"])):
        fig, ax = plt.subplots(figsize=(4.6, 3.7)); ax.axis("off")
        y = 0
        for k, s in enumerate(rows):
            h = 1.5 if "\n" in s else 0.95
            col = NAVY if k else PURPLE
            ax.add_patch(Rectangle((0, -y - h), 4, h - 0.12, fc=TINT, ec=col, lw=2.2))
            ax.text(2, -y - h / 2 - 0.06, s, ha="center", va="center", color=col, fontsize=21, linespacing=1.15)
            y += h
        ax.set_xlim(-0.05, 4.05); ax.set_ylim(-3.45, 0.05)
        write(f"L18-me-{tag}", fig)


def threshold():
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    rng = np.random.default_rng(18)
    n = np.abs(0.09 * (rng.normal(size=900) + 1j * rng.normal(size=900))) ** 2
    ax.plot(np.linspace(0, 20, 900), n + 0.01, color=NAVY, lw=1)
    for x, h in ((3.1, 0.95), (8.4, 0.42), (12.2, 0.27), (17.9, 0.68)):
        ax.plot([x, x], [0, h], color=NAVY, lw=4.5, solid_capstyle="butt")
    ax.axhline(0.17, color=PURPLE, lw=3)
    ax.text(8.8, 0.3, "Framer threshold", ha="left", va="bottom", color=PURPLE, fontsize=17)
    ax.text(3.6, 0.93, "a message", ha="left", va="center", color=NAVY, fontsize=18)
    ax.set_xlim(0, 20.4); ax.set_ylim(0, 1.05); ax.set_yticks([]); ax.set_xticks([0, 10, 20]); ax.tick_params(axis="x", labelsize=17)
    ax.set_ylabel("power", fontsize=18); ax.set_xlabel("time (ms)", fontsize=18)
    write("L18-threshold", fig)


def character():
    bits = "".join(f"{int(c, 16):04b}" for c in EXAMPLE[8:14])
    fig, ax = plt.subplots(figsize=(13.4, 3.7)); ax.axis("off")
    for k, c in enumerate(EXAMPLE[8:14]):
        ax.text(4 * k + 2, 2.62, c, ha="center", va="center", color=GRAY, fontsize=24)
        ax.plot([4 * k + 0.3, 4 * k + 3.7], [2.28, 2.28], color=RULE, lw=2)
    groups = [(0, 5, PURPLE, "type code"), (5, 8, GRAY, "category")] + [(8 + 6 * k, 14 + 6 * k, TEAL, None) for k in range(2)]
    for a, b, col, name in groups:
        v = int(bits[a:b], 2)
        for i in range(a, b):
            ax.text(i + 0.5, 1.85, bits[i], ha="center", va="center", color=col, fontsize=25)
        ax.plot([a + 0.15, b - 0.15], [1.45, 1.45], color=col, lw=3)
        ax.text((a + b) / 2, 1.02, f"{v}" if name else f"{v} \u2192 {CHARS[v]}", ha="center", va="center", color=col, fontsize=25)
        ax.text((a + b) / 2, 0.45, name or ("first character" if a == 8 else "second character"), ha="center", va="center", color=col, fontsize=18)
    for i in range(20, 24):
        ax.text(i + 0.5, 1.85, bits[i], ha="center", va="center", color=GRAY, fontsize=25)
    ax.text(22, 1.02, "and so on", ha="center", va="center", color=GRAY, fontsize=18)
    ax.set_xlim(0, 24); ax.set_ylim(0.2, 2.95)
    write("L18-character", fig)


if __name__ == "__main__":
    modes()
    ppm()
    frame()
    me_fields()
    threshold()
    character()
