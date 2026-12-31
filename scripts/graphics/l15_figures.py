#!/usr/bin/env python3
"""L15 figures (mPSK).

  L15-8psk-map     : the L15 8PSK constellation: phase index i at 22.5 + 45i
                     degrees, and the Gray label each point carries
  L15-between, L15-instants : the matched filter's output for QPSK, every one
                     of the 8 samples a symbol, and only the sample at each
                     symbol instant. Simulated here, with a little noise.
  L15-costas       : the Costas Loop as a block diagram: rotate, find the
                     phase error, filter it, and update the phase estimate
  L15-lab-job      : Assignment 15: the spectrum of its recording, the receiver,
                     the message
  L15-diff         : the QPSK indexes a transmitter sends and the ones a
                     receiver locked one point off decides, with the changes
                     between them

Color: on the map, purple is the phase index and teal is the bits; on the loop,
purple is the phase error and teal is the frequency estimate; on L15-diff,
purple is the change from one index to the next. On L15-lab-job, purple is the
part the cadet builds. Navy is the signal.

The GNU Radio screenshots (L15-chain-*.png, L15-run-*.png, L15-points-*.png,
L15-chan-*.png, L15-echo-*.png, L15-noise-*.png) are not generated here: they
are GNU Radio's own windows under Xvfb (see CLAUDE.md, "Flowgraphs") at twice
the usual pixel density (GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running
flowgraph), in GNU Radio's own colors. In L15-chain-* some blocks are left out
and the rest are moved closer together, and a block name GRC shows in red
because its neighbor is left out is drawn in black, as in the whole flowgraph.
The others are L15-psk-tx.grc, L15-psk-link.grc, or L15-psk-multipath.grc with
the other controls and plots hidden, so the type reads from the back of a room.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l15_figures.py
"""

from __future__ import annotations

import io
import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l11_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06, dpi=150)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    s = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r"(\d+\.\d)\d+", r"\1", m.group(1)) + '"', s)
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def map_8psk():
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.set_aspect("equal")
    ax.set_xlim(-1.75, 1.75)
    ax.set_ylim(-1.6, 1.7)
    ax.axis("off")
    ax.plot([-1.65, 1.65], [0, 0], color=RULE, lw=1.4, zorder=0)
    ax.plot([0, 0], [-1.5, 1.5], color=RULE, lw=1.4, zorder=0)
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th), np.sin(th), color=RULE, lw=1.2, ls=(0, (3, 3)), zorder=0)
    gray = [i ^ (i >> 1) for i in range(8)]
    for i in range(8):
        a = math.pi / 8 + math.pi / 4 * i
        ax.scatter([math.cos(a)], [math.sin(a)], s=110, color=NAVY, zorder=3)
        ax.text(1.36 * math.cos(a), 1.29 * math.sin(a), f"{gray[i]:03b}", ha="center", va="center",
                color=TEAL, fontsize=20, fontweight="bold")
        ax.text(0.73 * math.cos(a), 0.73 * math.sin(a), str(i), ha="center", va="center",
                color=PURPLE, fontsize=19, fontweight="bold")
    ax.text(1.68, -0.06, "I", color=GRAY, ha="right", va="top", fontsize=15)
    ax.text(0.07, 1.54, "Q", color=GRAY, ha="left", va="top", fontsize=15)
    print("  8PSK phase index -> Gray label:", [f"{i}:{gray[i]:03b}" for i in range(8)])
    print("  8PSK Gray value -> phase index (the transmitter's Map):", [gray.index(b) for b in range(8)])
    write("L15-8psk-map", fig)


def timing():
    """RRC QPSK, alpha 0.35, 8 samples a symbol, after the matched filter."""
    sps, alpha, n = 8, 0.35, 260
    t = np.arange(-11 * sps // 2, 11 * sps // 2 + 1) / sps + 1e-9
    h = (np.sin(np.pi * t * (1 - alpha)) + 4 * alpha * t * np.cos(np.pi * t * (1 + alpha))) / (
        np.pi * t * (1 - (4 * alpha * t) ** 2))
    h /= np.sqrt(np.sum(h ** 2))
    rng = np.random.default_rng(17)
    s = np.exp(1j * (np.pi / 4 + np.pi / 2 * rng.integers(0, 4, n)))
    x = np.zeros(n * sps, complex)
    x[::sps] = s
    y = np.convolve(np.convolve(x, h), h)[2 * (len(h) // 2):][:n * sps]
    y += np.convolve(rng.normal(size=(y.size, 2)) @ [1, 1j], h, "same") * 0.04
    y = y[14 * sps:-14 * sps]
    for name, z, ms in (("L15-between", y, 3.4), ("L15-instants", y[::sps], 6)):
        fig, ax = plt.subplots(figsize=(4.4, 4.0))
        ax.set_aspect("equal")
        ax.axis("off")
        ax.plot([-1.7, 1.7], [0, 0], color=RULE, lw=1.4, zorder=0)
        ax.plot([0, 0], [-1.5, 1.5], color=RULE, lw=1.4, zorder=0)
        ax.plot(z.real, z.imag, "o", ms=ms, mew=0, color=NAVY)
        ax.text(1.7, -0.06, "I", color=GRAY, ha="right", va="top", fontsize=15)
        ax.text(0.07, 1.55, "Q", color=GRAY, ha="left", va="top", fontsize=15)
        ax.text(1.75, -1.62, "Simulated", color=GRAY, ha="right", va="center", fontsize=13, style="italic")
        ax.set_xlim(-1.78, 1.78)
        ax.set_ylim(-1.72, 1.6)
        write(name, fig)


def costas():
    fig, ax = plt.subplots(figsize=(12.0, 3.9))
    ax.set_xlim(-0.1, 14.3)
    ax.set_ylim(-0.1, 4.55)
    ax.axis("off")

    def box(x, y, w, text, col=NAVY):
        ax.add_patch(FancyBboxPatch((x, y), w, 1.25, boxstyle="round,pad=0,rounding_size=0.14", fc=TINT, ec=col, lw=2))
        ax.text(x + w / 2, y + 0.62, text, ha="center", va="center", color=col if col != NAVY else INK, fontsize=18)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=2, shrinkA=0, shrinkB=0, mutation_scale=18))

    ax.text(0.0, 3.62, "symbols\nin", ha="left", va="center", color=INK, fontsize=17)
    arrow(1.35, 3.62, 2.2, 3.62)
    box(2.2, 3.0, 3.1, "rotate back by\nthe estimate")
    arrow(5.3, 3.62, 12.8, 3.62)
    ax.text(12.95, 3.62, "symbols\nout", ha="left", va="center", color=INK, fontsize=17)
    ax.plot([11.3], [3.62], "o", color=GRAY, ms=8)
    arrow(11.3, 3.62, 11.3, 1.25)
    box(9.8, 0.0, 3.0, "phase error\n(order M)", PURPLE)
    arrow(9.8, 0.62, 8.5, 0.62)
    box(6.0, 0.0, 2.5, "loop filter")
    arrow(6.0, 0.62, 5.3, 0.62)
    box(2.2, 0.0, 3.1, "phase estimate")
    arrow(3.75, 1.25, 3.75, 3.0)
    arrow(7.25, 1.25, 7.25, 1.95)
    ax.text(7.25, 2.05, "frequency estimate", ha="center", va="bottom", color=TEAL, fontsize=18)
    write("L15-costas", fig)


def diff():
    sent = [0, 1, 3, 3, 2]
    got = [(i + 1) % 4 for i in sent]
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    ax.axis("off")
    for y, row, lab in ((3.2, sent, "sent"), (0.0, got, "received, one point off")):
        ax.text(-0.42, y + 1.75, lab, ha="left", va="center", color=INK, fontsize=18)
        for k, v in enumerate(row):
            ax.add_patch(FancyBboxPatch((1.6 * k - 0.4, y - 0.4), 0.8, 0.8, boxstyle="round,pad=0,rounding_size=0.12", fc=TINT, ec=NAVY, lw=1.8))
            ax.text(1.6 * k, y, str(v), ha="center", va="center", color=INK, fontsize=22)
            if k:
                ax.annotate("", (1.6 * k - 0.12, y + 0.44), (1.6 * k - 1.48, y + 0.44),
                            arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=2, connectionstyle="arc3,rad=-0.45", shrinkA=0, shrinkB=0, mutation_scale=16))
                ax.text(1.6 * k - 0.8, y + 0.98, f"{(v - row[k - 1]) % 4}", ha="center", va="bottom", color=PURPLE, fontsize=20, fontweight="bold")
    print("  changes:", [(b - a) % 4 for a, b in zip(sent, sent[1:])], [(b - a) % 4 for a, b in zip(got, got[1:])], "received", got)
    ax.set_xlim(-0.5, 6.95)
    ax.set_ylim(-0.5, 5.3)
    write("L15-diff", fig)


def lab_job():
    x = np.fromfile(ROOT / "book/extras/grc/L15-unknown-psk.sigmf-data", np.complex64)[:600 * 512]
    s = np.mean(np.abs(np.fft.fftshift(np.fft.fft(x.reshape(-1, 512) * np.blackman(512), axis=1), axes=1)) ** 2, axis=0)
    s = 10 * np.log10(s)
    s = 2.3 + 3.6 * (s - np.median(s)) / (s.max() - np.median(s))
    fig, ax = plt.subplots(figsize=(11.0, 5.0))
    ax.set_xlim(0, 15.4)
    ax.set_ylim(0.4, 7.4)
    ax.axis("off")
    ax.add_patch(Rectangle((0.2, 1.9), 5.0, 4.6, fc="none", ec=NAVY, lw=2.2))
    ax.plot(np.linspace(0.25, 5.15, 512), s, color=BLUE, lw=2)
    ax.text(2.7, 6.75, "an unknown PSK signal", ha="center", va="bottom", color=INK, fontsize=21)
    ax.text(2.7, 1.6, "Simulated", ha="center", va="top", color=GRAY, fontsize=18)
    for x0, t, col in ((6.6, "your\nreceiver", PURPLE), (11.8, "the\nmessage?", NAVY)):
        ax.add_patch(FancyBboxPatch((x0, 3.1), 3.5, 2.2, boxstyle="round,pad=0,rounding_size=0.18", fc=TINT, ec=col, lw=2.2))
        ax.text(x0 + 1.75, 4.2, t, ha="center", va="center", color=INK, fontsize=22, linespacing=1.25)
    for a, b in ((5.25, 6.56), (10.1, 11.76)):
        ax.annotate("", xy=(b, 4.2), xytext=(a, 4.2), arrowprops=dict(
            arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    write("L15-lab-job", fig)


if __name__ == "__main__":
    map_8psk()
    timing()
    costas()
    diff()
    lab_job()
