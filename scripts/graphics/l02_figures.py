#!/usr/bin/env python3
"""L2 figures (noise figure and link budget), for the lesson page.

    L02-levels.svg           a link as a level diagram, named, with no numbers
                             (wide, for a caption row)
    L02-ism-bands.svg        the US ISM bands against the PlutoSDR's tuning
                             range (wide)
    L02-friis.svg            two antennas, the spreading sphere, and the
                             receiving area
    L02-dbm-scale.svg        powers in watts against the same powers in dBm
    L02-path-loss.svg        free-space path loss against distance
    L02-ant-vertical.svg     an omnidirectional antenna, vertical cut
    L02-ant-horizontal.svg   the same antenna, horizontal cut
    L02-ant-directional.svg  a directional antenna with a 20 degree beamwidth
    L02-noise-figure.svg     the spectrum into and out of one stage
    L02-cascade.svg          three stages and what each adds (wide)
    L02-cascade-a/b/c.svg    the LNA, cable, and SDR in three arrangements,
                             each with the terms of its noise factor to scale
    L02-noise-floor.svg      the noise floor as a sum on a dBm axis (wide)
    L02-atmosphere.svg       sea-level attenuation by oxygen and water vapor
                             (ITU-R P.676, through the itur package)
    L02-margin.svg           received power, sensitivity, and noise floor
    L02-link-ledger.svg      the drone link with its numbers, for the reading
    L02-assignment.svg       the drone link at 915 MHz, at 3 km and at an
                             unknown distance R
    L02-snr-read.svg         the SNR on a spectrum display (simulated)
    L02-fft-size.svg         the same signal at two FFT sizes (simulated)

A figure beside a step column is about 6 in wide with type of 13 to 17 pt.
Navy or blue draws the main quantity and gray the rest. Purple and teal mark
the two quantities a frame's steps color with \\class{q1} and \\class{q2}.

Every plotted number is computed here and printed for checking against the
lesson text. The copies of the older figures under book/extras/slides/fig
belong to the archived deck, and this script no longer writes them.

    python3 scripts/graphics/l02_figures.py            # all
    python3 scripts/graphics/l02_figures.py friis      # one, by function name
"""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_font_stack import apply_font_stack  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "book/extras/viz/img"

NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, PALE = "#5b6573", "#15202b", "#c7d2e0", "#e3edf6"
MID = "#8f9cab"

C = 299_792_458.0

plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 13,
                     "text.color": INK, "axes.edgecolor": MID, "axes.labelcolor": GRAY,
                     "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})


# ------------------------------------------------------------------ helpers ---
# The figures sit on the page with no panel behind them, so each one carries its
# own dark palette. Chrome, Firefox, and Safari pass the color scheme to an SVG
# loaded through <img>, and the light colors stay the default.
DARK = {"#15202b": "#dde6ef", "#004a85": "#9cc9f2", "#0067b9": "#5fb0f0",
        "#5b6573": "#a9b5c3", "#8f9cab": "#7f8c9b", "#c7d2e0": "#33475f",
        "#e3edf6": "#1b3350", "#ffffff": "#0d1825",
        "#8e3a80": "#dda0d4", "#0b6b7d": "#62c6d8"}


def add_dark(svg: str) -> str:
    rules = "".join(f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}'
                    for a, b in DARK.items() for prop in ("fill", "stroke"))
    css = f"<style>@media (prefers-color-scheme: dark){{{rules}}}</style>"
    return svg.replace("</svg>", css + "</svg>")


def save(fig, name: str, tight: bool = True) -> None:
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True,
                **(dict(bbox_inches="tight", pad_inches=0.06) if tight else {}))
    plt.close(fig)
    (OUT / name).write_text(add_dark(apply_font_stack(buf.getvalue())), encoding="utf-8")
    print("wrote", name)


def blank(w: float, h: float, equal: bool = False):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.axis("off")
    if equal:
        ax.set_aspect("equal")
    return fig, ax


def lab(ax, x, y, base, sub="", size=16, color=INK, ha="center", va="center"):
    """An italic symbol with an optional subscript, in plain text: an SVG with
    svg.fonttype 'none' does not carry matplotlib's math fonts to a browser."""
    t = ax.text(x, y, base, fontsize=size, color=color, ha=ha, va=va, fontstyle="italic")
    if sub:
        fig = ax.figure
        fig.canvas.draw()
        w = t.get_window_extent(renderer=fig.canvas.get_renderer()).width / fig.dpi * 72
        shift = {"center": w / 2, "left": w, "right": 0}[ha]
        ax.annotate(sub, (x, y), xytext=(shift + 0.5, -size * 0.32), textcoords="offset points",
                    fontsize=size * 0.7, color=color, ha="left", va=va)


def arrow(ax, p0, p1, color=INK, lw=2.0, ms=15, style="-|>", ls="-", z=3):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, color=color,
                                 lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=z))


def bracket(ax, x, y0, y1, color, lw=2.6, ms=14):
    """A double-headed vertical arrow between two levels."""
    arrow(ax, (x, y0), (x, y1), color=color, lw=lw, ms=ms, style="<|-|>")


def antenna(ax, x, y, s=1.0, color=INK, lw=2.0):
    """The schematic antenna symbol, with its feed at (x, y)."""
    ax.plot([x, x], [y, y + 1.0 * s], color=color, lw=lw, solid_capstyle="round")
    ax.plot([x - 0.35 * s, x, x + 0.35 * s], [y + 1.0 * s, y + 0.5 * s, y + 1.0 * s],
            color=color, lw=lw, solid_capstyle="round")


def db(x: float) -> float:
    return 10 * math.log10(x)


def lin(x_db: float) -> float:
    return 10 ** (x_db / 10)


def fspl(d_m: float, f_hz: float) -> float:
    return 20 * math.log10(4 * math.pi * d_m * f_hz / C)


def M(v: float, nd: int = 1) -> str:
    """A signed number with a typographic minus."""
    s = f"{v:+.{nd}f}" if v else f"{v:.{nd}f}"
    return s.replace("-", "−")


# ----------------------------------------------------- the link, no numbers ---
def levels() -> None:
    fig, ax = blank(12, 2.75)
    ax.set_xlim(-0.2, 12.6); ax.set_ylim(-0.35, 5.0)
    floor, sens, rx = 0.62, 1.62, 2.55
    ax.add_patch(Rectangle((0, -0.22), 9.9, floor + 0.22, fc=PALE, ec="none"))
    ax.plot([0, 9.9], [floor] * 2, color=GRAY, lw=2, ls=(0, (6, 3)))
    ax.plot([0, 9.9], [sens] * 2, color=GRAY, lw=2, ls=(0, (1.5, 2.5)))
    ax.text(0.1, floor - 0.16, "noise floor", fontsize=14, color=GRAY, va="top")
    ax.text(0.1, sens + 0.1, "weakest signal the receiver can use", fontsize=14, color=GRAY, va="bottom")
    steps = [("transmitter", 4.0), ("transmit antenna", 4.4), ("path", 2.35), ("receive antenna", rx)]
    w, prev = 2.45, None
    for i, (name, lv) in enumerate(steps):
        xa, xb = i * w + 0.15, (i + 1) * w - 0.2
        ax.plot([xa, xb], [lv, lv], color=BLUE, lw=5, solid_capstyle="round")
        if prev is not None:
            ax.plot([xa - 0.35, xa], [prev, lv], color=BLUE, lw=1.6)
        ax.text((xa + xb) / 2, lv + 0.2, name, fontsize=15, color=NAVY, ha="center", va="bottom")
        prev = lv
    x = 10.15
    ax.plot([9.6, x + 0.25], [rx, rx], color=BLUE, lw=1.4)
    for y in (floor, sens):
        ax.plot([9.9, x + 0.25], [y, y], color=GRAY, lw=1.2)
    bracket(ax, x, sens, rx, TEAL)
    bracket(ax, x, floor, sens, PURPLE)
    ax.text(x + 0.4, (sens + rx) / 2, "margin", fontsize=16, color=TEAL, va="center")
    ax.text(x + 0.4, (floor + sens) / 2, "SNR it needs", fontsize=16, color=PURPLE, va="center")
    save(fig, "L02-levels.svg")


# ------------------------------------------------------------- ISM bands ---
ISM = [  # (low MHz, high MHz, label) -- US ISM allocations, 47 CFR 18.301
    (6.765, 6.795, "6.78"), (13.553, 13.567, "13.56"), (26.957, 27.283, "27.12"),
    (40.66, 40.70, "40.68"), (902, 928, "915"), (2400, 2500, "2450"),
    (5725, 5875, "5800"),
]
SDRS = [  # (name, low MHz, high MHz) -- the PlutoSDR in the extended-frequency
    # (AD9364) mode the course Plutos use, and as shipped
    ("PlutoSDR", 70, 6000),
    ("as shipped", 325, 3800),
]


def ism_bands() -> None:
    fig, ax = blank(12, 2.75)
    X = math.log10
    ax.set_xlim(-0.72, 4.08); ax.set_ylim(-0.62, 4.0)
    ax.plot([0, 4], [0, 0], color=MID, lw=1.5)
    for k, t in enumerate(("1 MHz", "10 MHz", "100 MHz", "1 GHz", "10 GHz")):
        ax.plot([k, k], [0, -0.1], color=MID, lw=1.5)
        ax.text(k, -0.18, t, fontsize=14, color=GRAY, ha="center", va="top")
    ax.text(-0.06, 2.8, "ISM bands (MHz)", fontsize=15, color=PURPLE, ha="right", va="center")
    for lo, hi, t in ISM:
        xc, w = (X(lo) + X(hi)) / 2, max(X(hi) - X(lo), 0.02)
        ax.add_patch(Rectangle((xc - w / 2, 0), w, 2.95, fc=PURPLE, ec="none", alpha=0.22))
        ax.add_patch(Rectangle((xc - w / 2, 2.65), w, 0.3, fc=PURPLE, ec="none"))
        ax.text(xc, 3.5 if t == "40.68" else 3.02, t, fontsize=14, color=PURPLE, ha="center", va="bottom")
    for (name, lo, hi), y, a in zip(SDRS, (1.55, 0.5), (0.9, 0.3)):
        ax.add_patch(Rectangle((X(lo), y), X(hi) - X(lo), 0.62, fc=BLUE, ec="none", alpha=a))
        ax.text(-0.06, y + 0.31, name, fontsize=15, color=NAVY, ha="right", va="center")
        ax.text(X(lo) + 0.05, y + 0.31, f"{lo:g} MHz to {hi / 1000:g} GHz", fontsize=14,
                color="white" if a > 0.5 else INK, ha="left", va="center")
    save(fig, "L02-ism-bands.svg")


# ----------------------------------------------------------------- Friis ---
def friis() -> None:
    """The transmitter's power spreads over a sphere, and the receiving
    antenna collects what crosses its area."""
    fig, ax = blank(6.2, 4.6, equal=True)
    ax.set_xlim(-0.9, 8.0); ax.set_ylim(-3.6, 3.4)
    xr = 5.6
    for k, r in enumerate((1.4, 2.8, 4.2, xr)):
        a = 0.95 - 0.2 * k
        ax.add_patch(Arc((0, 0), 2 * r, 2 * r, theta1=-27, theta2=27, color=PURPLE, lw=3.4 - 0.6 * k, alpha=a))
    for s in (1, -1):
        t = math.radians(27)
        ax.plot([0.5, 5.75 * math.cos(t)], [s * 0.5 * math.tan(t), s * 5.75 * math.sin(t)],
                color=PURPLE, lw=1.1, ls=(0, (5, 4)), alpha=0.6)
    # transmit antenna, and the receive antenna with its receiving area
    ax.plot([0, 0], [-0.75, 0.75], color=NAVY, lw=5, solid_capstyle="round")
    ax.add_patch(Rectangle((xr - 0.13, -0.55), 0.26, 1.1, fc=TEAL, ec="none", alpha=0.95, zorder=4))
    ax.plot([0, 0], [-0.75, -1.5], color=NAVY, lw=1.6)
    ax.plot([xr, xr], [-0.55, -1.5], color=NAVY, lw=1.6)
    lab(ax, 0, 1.15, "G", "t", color=NAVY, size=18)
    lab(ax, 0, -1.9, "P", "t", color=NAVY, size=18)
    lab(ax, xr + 0.55, 0.0, "G", "r", color=NAVY, size=18, ha="left")
    lab(ax, xr + 0.55, -1.35, "P", "r", color=NAVY, size=18)
    ax.text(xr + 0.32, 0.85, "area ∝ λ²", fontsize=15, color=TEAL, ha="left", va="center")
    # distance
    arrow(ax, (0, -3.2), (xr, -3.2), color=PURPLE, lw=1.6, style="<|-|>", ms=13)
    lab(ax, xr / 2, -2.85, "R", color=PURPLE, size=18)
    ax.text(2.55, 3.05, "the same power on a larger sphere", fontsize=15, color=PURPLE, ha="center")
    save(fig, "L02-friis.svg")


# ----------------------------------------------------------- the dBm scale ---
def dbm_scale() -> None:
    fig, ax = blank(5.6, 4.9)
    ax.set_xlim(-3.4, 3.6); ax.set_ylim(-112, 74)
    ax.plot([0, 0], [-105, 62], color=MID, lw=2)
    ax.text(-0.35, 68, "power", fontsize=15, color=GRAY, ha="right", va="center")
    ax.text(0.35, 68, "relative to 1 mW", fontsize=15, color=GRAY, ha="left", va="center")
    rows = [(120, "120 W", PURPLE), (1, "1 W", INK), (1e-3, "1 mW", INK),
            (1e-6, "1 µW", INK), (1e-9, "1 nW", INK), (1e-12, "1 pW", INK)]
    for w, name, col in rows:
        y = db(w / 1e-3)
        print(f"  {name:7s} {y:7.2f} dBm")
        ax.plot([-0.12, 0.12], [y, y], color=col, lw=3 if col == PURPLE else 2)
        ax.text(-0.35, y, name, fontsize=16, color=col, ha="right", va="center")
        ax.text(0.35, y, (M(y) if col == PURPLE else (M(y, 0) if round(y) else "0")) + " dBm",
                fontsize=16, color=col, ha="left", va="center")
    ax.text(-1.95, 50.8, "transmitter", fontsize=13, color=GRAY, ha="right", va="center")
    ax.text(-1.95, -90, "receiver", fontsize=13, color=GRAY, ha="right", va="center")
    save(fig, "L02-dbm-scale.svg")


# ----------------------------------------------------------- path loss ---
def path_loss() -> None:
    fig, ax = plt.subplots(figsize=(6.0, 4.7))
    d = np.logspace(math.log10(0.5), math.log10(30), 50)
    for f, name, col in ((5.8e9, "5.8 GHz", GRAY), (2.45e9, "2.45 GHz", BLUE), (915e6, "915 MHz", NAVY)):
        ax.semilogx(d, [fspl(x * 1e3, f) for x in d], color=col, lw=2.6)
        y3 = fspl(3000, f)
        print(f"  {name}: {y3:.2f} dB at 3 km, {fspl(6000, f):.2f} at 6 km")
        ax.plot(3, y3, "o", ms=8, color=col)
        ax.text(3.25, y3 - 0.8, f"{y3:.1f}", fontsize=14, color=col, ha="left", va="top")
        ax.text(31.5, fspl(30e3, f), name, fontsize=14, color=col, ha="left", va="center")
    y3, y6 = fspl(3000, 5.8e9), fspl(6000, 5.8e9)      # one doubling, on the top line
    ax.plot([3, 3, 6], [y3, y6, y6], color=PURPLE, lw=2.6, zorder=1)
    ax.text(4.25, y6 + 0.8, "×2", fontsize=15, color=PURPLE, ha="center", va="bottom")
    ax.text(2.8, (y3 + y6) / 2 + 1, "+6 dB", fontsize=15, color=PURPLE, ha="right", va="center")
    ax.set_xlim(0.5, 30); ax.set_ylim(82, 140)
    ax.set_xticks([0.5, 1, 3, 6, 10, 30]); ax.set_xticklabels(["0.5", "1", "3", "6", "10", "30"])
    ax.minorticks_off()
    ax.set_yticks(range(90, 141, 10))
    ax.grid(color=RULE, lw=0.7, alpha=0.7)
    ax.set_xlabel("distance (km)"); ax.set_ylabel("path loss (dB)")
    save(fig, "L02-path-loss.svg")


# --------------------------------------------------------- antenna patterns ---
def _polar(name, g_db, floor=-30, zero="E", edge=None):
    """One pattern in dB, normalized to its peak, as a panel."""
    fig = plt.figure(figsize=(4.9, 3.9))
    ax = fig.add_axes([0.17, 0.1, 0.66, 0.8], projection="polar")
    th = np.linspace(0, 2 * np.pi, len(g_db))
    r = np.clip(g_db - g_db.max(), floor, 0) - floor
    ax.fill(th, r, color=BLUE, alpha=0.10, lw=0)
    ax.plot(th, r, color=BLUE, lw=2.8)
    ax.set_theta_zero_location(zero)
    ax.set_ylim(0, -floor)
    ax.set_yticks([-floor - 10, -floor - 20]); ax.set_yticklabels([])
    ax.set_xticks(np.radians(range(0, 360, 45))); ax.set_xticklabels([])
    ax.grid(color=RULE, lw=0.9)
    ax.spines["polar"].set_color(MID)
    if edge:
        for a in (-edge / 2, edge / 2):
            ax.plot([np.radians(a)] * 2, [0, -floor], color=PURPLE, lw=2, ls=(0, (4, 2.5)))
        ax.text(np.radians(17), -floor + 2, "−3 dB", fontsize=15, color=PURPLE, ha="left", va="center")
        ax.text(0, -floor + 2, f"{edge:.0f}°", fontsize=15, color=PURPLE, ha="left", va="center")
    return fig, ax, name


def antenna_patterns() -> None:
    th = np.linspace(0, 2 * np.pi, 361)
    # Half-wave dipole, vertical: elevation cut, angle from the horizon.
    c = np.cos(th)
    with np.errstate(divide="ignore", invalid="ignore"):
        e = np.where(np.abs(c) < 1e-6, 0.0, np.cos(np.pi / 2 * np.sin(th)) / c)
    dip = 20 * np.log10(np.maximum(np.abs(e), 1e-4))
    fig, ax, n = _polar("L02-ant-vertical.svg", dip)
    ax.text(np.pi / 2, 32, "up", fontsize=15, color=GRAY, ha="center", va="bottom")
    ax.text(-np.pi / 2, 32, "down", fontsize=15, color=GRAY, ha="center", va="top")
    save(fig, n, tight=False)
    fig, ax, n = _polar("L02-ant-horizontal.svg", np.zeros_like(th), zero="N")
    ax.text(0, 32, "north", fontsize=15, color=GRAY, ha="center", va="bottom")
    ax.text(np.pi, 32, "south", fontsize=15, color=GRAY, ha="center", va="top")
    save(fig, n, tight=False)
    # A directional antenna with a 20 degree half-power beamwidth: a Gaussian
    # main beam over a flat -25 dB side and back level.
    hpbw = 20.0
    off = np.degrees(np.angle(np.exp(1j * th)))
    beam = 10 * np.log10(np.maximum(np.exp(-4 * np.log(2) * (off / hpbw) ** 2), 10 ** -2.5))
    fig, ax, n = _polar("L02-ant-directional.svg", beam, edge=hpbw)
    save(fig, n, tight=False)


# ------------------------------------------------- noise figure of a stage ---
def noise_figure() -> None:
    """The same signal into and out of one stage. The stage raises the signal
    by its gain and the noise by its gain plus its noise figure. Drawn with a
    gain of 15 dB and a noise figure of 9 dB so the difference shows."""
    rng = np.random.default_rng(4)
    gain, nf, s0, n0 = 15.0, 9.0, 34.0, 8.0
    fig, axs = plt.subplots(1, 2, figsize=(6.2, 4.4), sharey=True)
    fig.subplots_adjust(wspace=0.12, left=0, right=1, top=1, bottom=0)
    f = np.linspace(-1, 1, 260)
    for ax, s, n, col, sub, title in ((axs[0], s0, n0, PURPLE, "in", "into the stage"),
                                      (axs[1], s0 + gain, n0 + gain + nf, TEAL, "out", "out of the stage")):
        ax.axis("off"); ax.set_xlim(-1.05, 1.05); ax.set_ylim(-4, 53)
        noise = n + db(1) + 1.1 * rng.standard_normal(f.size)
        sig = s - 260 * f ** 2 * 6
        y = 10 * np.log10(10 ** (noise / 10) + 10 ** (np.maximum(sig, -40) / 10))
        ax.fill_between(f, -2, y, color=BLUE, alpha=0.10, lw=0)
        ax.plot(f, y, color=BLUE, lw=2.0)
        ax.plot([-1, 1], [-2, -2], color=MID, lw=1.4)
        ax.plot([0.03, 0.72], [s, s], color=col, lw=1.2)
        bracket(ax, 0.6, n + 1, s, col)
        ax.text(0.66, (s + n) / 2, "SNR", fontsize=16, color=col, ha="left", va="bottom")
        ax.text(0.66, (s + n) / 2 - 0.5, sub, fontsize=14, color=col, ha="left", va="top")
        ax.text(0, -4.5, title, fontsize=15, color=GRAY, ha="center", va="top")
    save(fig, "L02-noise-figure.svg")


# ---------------------------------------------------------- noise cascade ---
def cascade() -> None:
    """Three stages in general: what each adds, and the gain ahead of it."""
    fig, ax = blank(12, 2.6, equal=True)
    ax.set_xlim(-0.5, 15.5); ax.set_ylim(-1.3, 1.85)
    antenna(ax, 0.6, 0, 1.0, INK)
    ax.plot([0.6, 2.2], [0, 0], color=INK, lw=2)
    xs, w, h = (2.2, 6.7, 11.2), 2.4, 1.3
    sizes = (1.0, 0.62, 0.34)                    # the noise arrow shrinks with the gain ahead
    for k, x in enumerate(xs):
        ax.add_patch(FancyBboxPatch((x, -h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc="none", ec=NAVY, lw=2.2))
        ax.text(x + w / 2, -h / 2 - 0.22, f"stage {k + 1}", fontsize=14, color=GRAY, ha="center", va="top")
        lab(ax, x + w * 0.28, 0, "F", str(k + 1), size=19, color=PURPLE)
        lab(ax, x + w * 0.70, 0, "G", str(k + 1), size=19, color=TEAL if k < 2 else INK)
        x2 = xs[k + 1] if k < 2 else x + w + 1.2
        if k < 2:
            ax.plot([x + w, x2], [0, 0], color=INK, lw=2)
        else:
            arrow(ax, (x + w, 0), (x2, 0), lw=2, ms=16)
        s = sizes[k]
        arrow(ax, (x + w * 0.28, h / 2 + 0.95 * s + 0.1), (x + w * 0.28, h / 2 + 0.06), color=PURPLE,
              lw=5.5 * s, ms=30 * s + 4)
    ax.text(xs[0] + w * 0.28 + 0.4, 1.35, "adds in full", fontsize=14, color=PURPLE, va="center")
    for x, t in ((xs[1], "divided by G₁"), (xs[2], "divided by G₁G₂")):
        ax.text(x + w * 0.28 + 0.35, 1.2, t, fontsize=14, color=TEAL, va="center")
    save(fig, "L02-cascade.svg")


STAGES = {"LNA": (1.0, 20.0), "cable": (3.0, -3.0), "SDR": (8.0, 0.0)}   # (NF dB, gain dB)


def terms(order: list[str]) -> list[float]:
    """Each stage's term in the noise factor of the chain."""
    out, g = [], 1.0
    for i, s in enumerate(order):
        nf, gdb = STAGES[s]
        out.append(lin(nf) if i == 0 else (lin(nf) - 1) / g)
        g *= lin(gdb)
    return out


def cascade_panels() -> None:
    fmax = sum(terms(["cable", "SDR"]))
    for key, order in (("a", ["LNA", "cable", "SDR"]), ("b", ["cable", "LNA", "SDR"]), ("c", ["cable", "SDR"])):
        t = terms(order)
        print(f"  {' -> '.join(order):20s} terms {[round(x, 3) for x in t]}  F = {sum(t):.3f}  NF = {db(sum(t)):.2f} dB")
        fig, ax = blank(4.6, 2.3, equal=True)
        ax.set_xlim(0, 9.2); ax.set_ylim(-2.7, 1.9)
        antenna(ax, 0.45, 0.6, 1.1, INK)
        ax.plot([0.45, 1.1], [0.6, 0.6], color=INK, lw=1.8)
        w, gap, x = 2.35, 0.42, 1.1
        for i, s in enumerate(order):
            nf, g = STAGES[s]
            col = PURPLE if i == 0 else TEAL
            ax.add_patch(FancyBboxPatch((x, 0.6 - 0.85), w, 1.7, boxstyle="round,pad=0,rounding_size=0.14",
                                        fc="none", ec=col, lw=2.2))
            ax.text(x + w / 2, 1.0, s, fontsize=16, color=col, ha="center", va="center", fontweight="bold")
            ax.text(x + w / 2, 0.28, f"NF {nf:g} dB", fontsize=13, color=GRAY, ha="center", va="center")
            gt = f"gain {g:g} dB" if g > 0 else (f"loss {-g:g} dB" if g < 0 else "")
            if gt:
                ax.text(x + w / 2, -0.62, gt, fontsize=13, color=GRAY, ha="center", va="center")
            x += w
            if i < len(order) - 1:
                ax.plot([x, x + gap], [0.6, 0.6], color=INK, lw=1.8)
                x += gap
        # the noise factor, to one scale across the three panels
        x0, full = 0.15, 8.9
        a = t[0] / fmax * full
        b = sum(t[1:]) / fmax * full
        ax.add_patch(Rectangle((x0, -1.95), a, 0.62, fc=PURPLE, ec="none"))
        ax.add_patch(Rectangle((x0 + a, -1.95), b, 0.62, fc=TEAL, ec="none"))
        ax.text(x0, -2.12, "noise factor:", fontsize=13, color=GRAY, ha="left", va="top")
        ax.text(x0 + 2.75, -2.12, "first stage", fontsize=13, color=PURPLE, ha="left", va="top")
        ax.text(x0 + 5.0, -2.12, "later stages", fontsize=13, color=TEAL, ha="left", va="top")
        save(fig, f"L02-cascade-{key}.svg")


# ------------------------------------------------------------ noise floor ---
def noise_floor() -> None:
    k, T, B, nf = 1.38e-23, 290.0, 1e6, 7.0
    n1 = db(k * T / 1e-3)
    fl = -174 + db(B) + nf
    print(f"  kT at 290 K: {k * T:.3e} W/Hz = {n1:.2f} dBm/Hz; floor {fl:.1f} dBm")
    fig, ax = blank(12, 2.5)
    ax.set_xlim(-183, -89); ax.set_ylim(-0.75, 2.6)
    ax.plot([-180, -100], [0, 0], color=MID, lw=1.6)
    for v in range(-180, -99, 10):
        ax.plot([v, v], [0, -0.12], color=MID, lw=1.4)
        ax.text(v, -0.22, f"−{-v}", fontsize=13, color=GRAY, ha="center", va="top")
    ax.text(-97, -0.22, "dBm", fontsize=13, color=GRAY, ha="left", va="top")
    y = 0.75
    arrow(ax, (-174, y), (-114, y), color=PURPLE, lw=4.5, ms=24)
    arrow(ax, (-114, y), (-107, y), color=TEAL, lw=4.5, ms=24)
    ax.text(-144, y + 0.28, "+60 dB for 1 MHz of bandwidth", fontsize=15, color=PURPLE, ha="center", va="bottom")
    ax.text(-106, y, "+7 dB noise figure", fontsize=15, color=TEAL, ha="left", va="center")
    for v, t in ((-174, "1 Hz at 290 K"), (-107, "noise floor")):
        ax.plot([v, v], [0, 1.75], color=NAVY, lw=2)
        ax.text(v, 1.85, t, fontsize=16, color=NAVY, ha="center", va="bottom")
    save(fig, "L02-noise-floor.svg")


# ------------------------------------------------------------- atmosphere ---
def atmosphere() -> None:
    import itur
    f = np.unique(np.concatenate([np.logspace(0, np.log10(350), 260), np.linspace(50, 70, 60),
                                  np.linspace(115, 122, 25), np.linspace(175, 190, 30)]))
    # Sea level: 1013.25 hPa, 15 C, 7.5 g/m^3 of water vapor (ITU-R P.835 mean).
    o2 = np.asarray(itur.models.itu676.gamma0_exact(f, 1013.25, 7.5, 288.15).value)
    h2o = np.asarray(itur.models.itu676.gammaw_exact(f, 1013.25, 7.5, 288.15).value)
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    ax.axvspan(1, 6, color=PALE, zorder=0, lw=0)
    ax.loglog(f, o2, color=PURPLE, lw=2.6)
    ax.loglog(f, h2o, color=TEAL, lw=2.6)
    ax.text(2.45, 40, "course\nSDRs", color=NAVY, fontsize=14, ha="center", va="center")
    ax.text(38, 13, "oxygen", color=PURPLE, fontsize=15, ha="right", va="center")
    ax.text(14, 0.35, "water vapor", color=TEAL, fontsize=15, ha="center", va="center")
    ax.set_xlim(1, 350); ax.set_ylim(1e-4, 150)
    ax.set_xticks([1, 6, 22, 60, 183]); ax.set_xticklabels(["1", "6", "22", "60", "183"])
    ax.minorticks_off()
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100])
    ax.set_yticklabels(["0.0001", "0.001", "0.01", "0.1", "1", "10", "100"])
    ax.set_xlabel("frequency (GHz)"); ax.set_ylabel("attenuation (dB/km)")
    ax.grid(color=RULE, lw=0.7, alpha=0.7)
    for fx in (2.45, 6, 10, 22.2, 60, 183):
        k = np.argmin(abs(f - fx))
        print(f"  {fx:6.2f} GHz: O2 {o2[k]:.4f}  H2O {h2o[k]:.4f} dB/km")
    save(fig, "L02-atmosphere.svg")


# -------------------------------------------------------- SNR and margin ---
def margin() -> None:
    fig, ax = blank(6.0, 4.5)
    ax.set_xlim(-0.2, 10.2); ax.set_ylim(-0.6, 6.2)
    floor, sens, pr = 0.9, 3.0, 5.3
    ax.add_patch(Rectangle((0, -0.5), 10, floor + 0.5, fc=PALE, ec="none"))
    ax.plot([0, 10], [floor] * 2, color=GRAY, lw=2.2, ls=(0, (6, 3)))
    ax.plot([0, 10], [sens] * 2, color=GRAY, lw=2.2, ls=(0, (1.5, 2.5)))
    ax.plot([0, 10], [pr] * 2, color=BLUE, lw=4.5, solid_capstyle="round")
    ax.text(0.1, pr + 0.18, "received power", fontsize=16, color=NAVY, va="bottom")
    ax.text(0.1, sens + 0.15, "sensitivity", fontsize=16, color=GRAY, va="bottom")
    ax.text(0.1, floor - 0.18, "noise floor", fontsize=16, color=GRAY, va="top")
    bracket(ax, 5.0, floor, pr, PURPLE, lw=3, ms=18)
    bracket(ax, 7.6, sens, pr, TEAL, lw=3, ms=18)
    ax.text(5.25, 2.0, "SNR", fontsize=17, color=PURPLE, va="center")
    ax.text(7.85, (sens + pr) / 2, "margin", fontsize=17, color=TEAL, va="center")
    save(fig, "L02-margin.svg")


# ------------------------------------------------- the drone link, numbered ---
# 630 mW at 2.45 GHz over 3 km, 1.5 dB of cable on each side, 4 dBi and 1 dBi
# antennas, 3 dB of pointing loss at the edge of the beam, and a receiver
# whose datasheet sensitivity is -93 dBm (the 2025 slides' P_rx,min).
LINK = [
    ("transmitter", None, db(630)), ("Tx cable", -1.5, None), ("Tx antenna", +4.0, None),
    ("path, 3 km", -fspl(3000, 2.45e9), None), ("pointing", -3.0, None),
    ("Rx antenna", +1.0, None), ("Rx cable", -1.5, None),
]
SENS = -93.0


def link_ledger() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    x, lv, prev = 0, 0.0, None
    for i, (name, d, start) in enumerate(LINK):
        lv = start if d is None else lv + d
        print(f"  {name:12s} {'' if d is None else f'{d:+7.2f}'} -> {lv:7.2f} dBm")
        big = d is not None and d < -10
        ax.plot([i + 0.1, i + 0.9], [lv, lv], color=PURPLE if big else BLUE, lw=5, solid_capstyle="round")
        if prev is not None:
            ax.plot([i - 0.1, i + 0.1], [prev, lv], color=MID, lw=1.5)
        t = f"{lv:.1f} dBm" if d is None else f"{M(d)} dB"
        ax.text(i + (0.6 if big else 0.5), lv + 4, t, fontsize=14, color=PURPLE if big else NAVY, ha="center", va="bottom")
        prev = lv
    n = len(LINK)
    print(f"  sensitivity {SENS:.1f}  margin {lv - SENS:.1f}")
    ax.plot([0, n + 0.2], [SENS] * 2, color=GRAY, lw=2, ls=(0, (1.5, 2.5)))
    ax.text(0.1, SENS + 2, f"sensitivity {M(SENS, 0)} dBm", fontsize=14, color=GRAY, va="bottom")
    ax.plot([n - 0.1, n + 0.2], [lv] * 2, color=BLUE, lw=1.4)
    bracket(ax, n + 0.1, SENS, lv, TEAL, lw=2.6, ms=10)
    ax.text(n + 0.28, lv + 4, f"received {M(lv)} dBm", fontsize=14, color=NAVY, va="bottom", clip_on=False)
    ax.text(n + 0.28, (lv + SENS) / 2, f"margin {lv - SENS:.1f} dB", fontsize=14, color=TEAL, va="center", clip_on=False)
    ax.set_xlim(0, n + 0.2); ax.set_ylim(-110, 45)
    ax.set_yticks(range(-100, 41, 20)); ax.set_yticklabels([M(v, 0) if v else "0" for v in range(-100, 41, 20)])
    ax.set_xticks([i + 0.5 for i in range(n)]); ax.set_xticklabels([s[0] for s in LINK], color=INK)
    ax.tick_params(axis="x", length=0)
    ax.grid(axis="y", color=RULE, lw=0.7, alpha=0.7)
    ax.set_ylabel("level (dBm)")
    save(fig, "L02-link-ledger.svg")


# ------------------------------------------------------------ the assignment ---
def _drone(ax, x, y, color):
    """A quadcopter from the side."""
    ax.add_patch(FancyBboxPatch((x - 0.26, y - 0.12), 0.52, 0.24, boxstyle="round,pad=0.03", fc=color, ec="none"))
    ax.plot([x - 0.7, x + 0.7], [y + 0.12] * 2, color=color, lw=2.6, solid_capstyle="round")
    for s in (-1, 1):
        ax.plot([x + s * 0.7] * 2, [y + 0.12, y + 0.34], color=color, lw=2.2)
        ax.plot([x + s * 0.7 - 0.36, x + s * 0.7 + 0.36], [y + 0.36] * 2, color=color, lw=2.6, solid_capstyle="round")
        ax.plot([x + s * 0.2, x + s * 0.32], [y - 0.14, y - 0.42], color=color, lw=2.0)


def assignment() -> None:
    """The class link moved to 915 MHz; no answer appears on the figure."""
    fig, ax = blank(6.2, 4.4, equal=True)
    ax.set_xlim(-0.6, 8.2); ax.set_ylim(-2.3, 4.0)
    antenna(ax, 0, 0, s=1.3, color=NAVY, lw=3)
    near, far = 3.0, 7.0
    for x, y, c in ((near, 0.95, NAVY), (far, 3.2, PURPLE)):
        ax.plot([0.45, x - 0.95], [1.25, y], color=GRAY, lw=1.4, ls=(0, (5, 4)))
        _drone(ax, x, y, c)
        ax.plot([x, x], [y - 0.65, -1.95 if c == PURPLE else -0.95], color=RULE, lw=1.2)
    ax.text(0.1, 3.4, "915 MHz", fontsize=17, color=INK, ha="left")
    arrow(ax, (0, -0.75), (near, -0.75), color=NAVY, lw=1.8, style="<|-|>", ms=13)
    ax.text(near / 2, -0.45, "3 km", fontsize=16, color=NAVY, ha="center")
    arrow(ax, (0, -1.75), (far, -1.75), color=PURPLE, lw=1.8, style="<|-|>", ms=13)
    ax.text(far / 2 + 0.2, -1.45, "R = ?", fontsize=17, color=PURPLE, ha="center", fontstyle="italic")
    ax.text(far, 1.9, "10 dB of\nmargin", fontsize=15, color=PURPLE, ha="center", va="center",
            linespacing=1.1, bbox=dict(fc="white", ec="none", pad=2))
    save(fig, "L02-assignment.svg")


# ------------------------------------------------ reading an SDR's spectrum ---
def _station(nfft: int, frames: int = 300):
    """The averaged spectrum, in dB for each FFT bin, of one FM station about
    200 kHz wide in noise, sampled at 2.4 MS/s like the L5 flowgraph."""
    rng = np.random.default_rng(448)
    fs, n = 2.4e6, 4096 * frames
    m = np.convolve(rng.standard_normal(n), np.hanning(160), "same")
    m /= m.std()
    x = 0.12 * np.exp(1j * 2 * np.pi * np.cumsum(33e3 * m) / fs)
    x = x + 0.004 * (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2) * 4
    w = np.hanning(nfft); w /= w.sum()
    seg = x[: n // nfft * nfft].reshape(-1, nfft) * w
    p = np.mean(np.abs(np.fft.fftshift(np.fft.fft(seg, axis=1), axes=1)) ** 2, axis=0)
    f = np.fft.fftshift(np.fft.fftfreq(nfft, 1 / fs)) / 1e6
    return f, 10 * np.log10(p)


def _spec_axes(name_y=True):
    fig, ax = plt.subplots(figsize=(4.6, 3.1))
    ax.set_xlim(-0.5, 0.5); ax.set_ylim(-78, -28)
    ax.set_xticks([-0.4, 0, 0.4]); ax.set_xticklabels(["99.5", "99.9", "100.3"])
    ax.set_yticks([-70, -50, -30]); ax.set_yticklabels(["−70", "−50", "−30"])
    ax.grid(color=RULE, lw=0.7, alpha=0.7)
    ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("level (dB)")
    ax.text(0.0, 1.03, "Simulated", transform=ax.transAxes, fontsize=13, color=GRAY, va="bottom")
    return fig, ax


def sdr_spectra() -> None:
    f1, p1 = _station(2048)
    f2, p2 = _station(4096)
    out = lambda f, p: p[(abs(f) > 0.25) & (abs(f) < 0.5)].mean()
    mid = lambda f, p: 10 * np.log10(np.mean(10 ** (p[abs(f) < 0.03] / 10)))
    n1, n2, s1, s2 = out(f1, p1), out(f2, p2), mid(f1, p1), mid(f2, p2)
    print(f"  2048: station {s1:.1f}, floor {n1:.1f}; 4096: station {s2:.1f}, floor {n2:.1f}; "
          f"drops {s1 - s2:.2f} and {n1 - n2:.2f} dB")
    fig, ax = _spec_axes()
    k = abs(f1) <= 0.5
    ax.plot(f1[k], p1[k], color=BLUE, lw=1.8)
    ax.plot([0, 0.31], [s1, s1], color=PURPLE, lw=1.4)
    bracket(ax, 0.26, n1, s1, PURPLE)
    ax.text(0.29, (n1 + s1) / 2, "SNR", fontsize=16, color=PURPLE, va="center")
    save(fig, "L02-snr-read.svg")
    fig, ax = _spec_axes()
    ax.plot(f1[k], p1[k], color=MID, lw=1.8)
    k2 = abs(f2) <= 0.5
    ax.plot(f2[k2], p2[k2], color=BLUE, lw=1.4)
    ax.text(-0.48, n1 + 1.5, "2048", fontsize=15, color=GRAY, va="bottom")
    ax.text(-0.48, n2 - 1.8, "4096", fontsize=15, color=BLUE, va="top")
    ax.text(0.48, n2 - 1.8, "floor 3 dB lower", fontsize=15, color=BLUE, va="top", ha="right")
    save(fig, "L02-fft-size.svg")


FIGS = [levels, ism_bands, friis, dbm_scale, path_loss, antenna_patterns, noise_figure, cascade,
        cascade_panels, noise_floor, atmosphere, margin, link_ledger, assignment,
        sdr_spectra]

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in FIGS:
        if not want or fn.__name__ in want:
            fn()
