#!/usr/bin/env python3
"""L4 figures (SDR introduction), one file per picture a step frame shows.

  L04-tuning-ranges : the PlutoSDR's tuning range on a log frequency axis, in
                      the course's extended-frequency mode and as shipped,
                      with signals an SDR can receive marked. The ranges are
                      Analog Devices' numbers (the page's Sources frame).
  L04-sdr-chain     : the receive chain of a direct-conversion SDR: front end,
                      quadrature mixer and LO, low-pass filters, two ADCs, and
                      the host running GNU Radio.
  L04-mixer-shift   : a single real mixer moves the band around the LO down
                      to 0 Hz, and folds the station 1.4 MHz below the LO onto
                      the one 1.4 MHz above it.
  L04-iq-mixers, L04-iq-rotation, L04-iq-spectrum : the two mixers, which way
                      the sample I + jQ rotates for a signal on each side of
                      the LO, and the same three stations after both mixers.
  L04-architectures : three receiver chains, one above the other:
                      superheterodyne, zero-IF (the PlutoSDR), and direct RF
                      sampling. The ADC sits closer to the antenna in each row.
  L04-rate-window   : the band a complex sample rate fs shows, centered on fLO.
  L04-adc-3bit, L04-adc-5bit, L04-adc-overload : one sine through an ADC with
                      8 levels, with 32 levels, and past full scale.
  L04-set-range, L04-set-rate, L04-set-gain : the three settings of a capture.
  L04-demo-band     : simulated FM band, spectrum and waterfall, and the same
                      spectrum with too much gain.
  L04-assignment    : the first plot of the assignment notebook, drawn by the
                      notebook's own cells.

Color, the same in every figure and in the lesson's two widgets: blue or navy
is the signal, teal is the reference (the LO in the RF figures, full scale in
the ADC figures), and purple is the one thing the slide points at.

The GNU Radio screenshots (L04-grc-adc.png, L04-adc-*bit.png, L04-adc-clip.png)
are not generated here: they are taken from book/extras/grc/L04-adc-bits.grc
running under Xvfb (see CLAUDE.md, "Flowgraphs").

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l04_figures.py   ->  book/extras/viz/img/L04-*.svg
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"

NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
TEAL_TINT, PURPLE_TINT = "#e2f1f3", "#f6eaf3"
DASH = (0, (4, 3))
FLO, FS = "$\\mathregular{f_{LO}}$", "$\\mathregular{f_s}$"

plt.rcParams.update({
    "svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
    "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
    "axes.spines.top": False, "axes.spines.right": False,
})

# The figures are transparent, so on the dark page each color takes its light
# partner, as in l03_figures.py.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", TEAL_TINT: "#173f49",
        PURPLE_TINT: "#40294a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"


def write(name: str, fig) -> None:
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg ({len(s) // 1024} KB)")


# ------------------------------------------------------------- the pieces ---
def box(ax, x, y, w, h, text, color=NAVY, fill=TINT, size=15):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=fill, ec=color, lw=1.6))
    ax.text(x, y, text, ha="center", va="center", color=INK, fontsize=size, linespacing=1.05)


def arrow(ax, p, q, color=GRAY, lw=1.6, head=14, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=head, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0, **kw))


def times(ax, x, y, r=0.25):
    ax.add_patch(Circle((x, y), r, fc="#ffffff", ec=NAVY, lw=1.6))
    d = 0.5 * r
    for s in (-1, 1):
        ax.plot([x - d, x + d], [y - s * d, y + s * d], color=NAVY, lw=1.8)


def antenna(ax, x, y, h=0.6, w=0.2):
    ax.plot([x, x], [y, y + h], color=INK, lw=1.8)
    ax.plot([x - w, x, x + w], [y + h + w, y + h, y + h + w], color=INK, lw=1.8)


def canvas(w, h):
    """An axis whose data units are inches."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    return fig, ax


def bare(ax):
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)


def station(ax, center, height, color, alpha=0.85, w=0.18):
    f = np.linspace(center - 0.32, center + 0.32, 80)
    y = height * np.exp(-0.5 * ((f - center) / w) ** 8)
    ax.fill_between(f, y, color=color, alpha=alpha, lw=0)


# --------------------------------------------------------------- Part 0 ---
def tuning_ranges() -> None:
    radios = [("course mode", 70e6, 6e9, BLUE), ("as shipped", 325e6, 3.8e9, GRAY)]
    signals = [("FM", 98e6, 0), ("AIS", 162e6, 0), ("433.92 MHz", 433.92e6, 0), ("ADS-B", 1090e6, 1),
               ("GPS L1", 1575.42e6, 0), ("2.4 GHz ISM", 2.44e9, 1)]
    fig, ax = plt.subplots(figsize=(12, 2.35))
    for y, (name, lo, hi, col) in zip((1, 0), radios):
        ax.barh(y, np.log10(hi / lo), left=np.log10(lo), height=0.6, color=col)
        ax.text(7.0, y, name, ha="left", va="center", color=INK, fontsize=17)
        ax.text(np.log10(hi) + 0.04, y, "70 MHz to 6 GHz" if y else "325 MHz to 3.8 GHz", ha="left",
                va="center", color=INK, fontsize=16)
    for label, f, up in signals:
        top = 1.62 + 0.55 * up
        ax.plot([np.log10(f)] * 2, [-0.45, top], color=PURPLE, lw=1.8, ls=DASH, zorder=3)
        # The two upper labels would meet in the middle, so each leans away.
        ha, dx = {"ADS-B": ("right", 0.02), "2.4 GHz ISM": ("left", -0.02)}.get(label, ("center", 0))
        ax.text(np.log10(f) + dx, top + 0.05, label, ha=ha, va="bottom", color=PURPLE, fontsize=16)
    ticks = [1e8, 1e9, 1e10]
    ax.set_xticks(np.log10(ticks), ["100 MHz", "1 GHz", "10 GHz"], fontsize=15)
    ax.set(xlim=(7.0, 10.45), ylim=(-0.5, 2.75))
    bare(ax)
    write("L04-tuning-ranges", fig)


# --------------------------------------------------------------- Part 1 ---
def sdr_chain() -> None:
    fig, ax = canvas(12, 3.35)
    yi, yq, ym = 2.75, 1.05, 1.9
    antenna(ax, 0.3, ym)
    arrow(ax, (0.3, ym), (0.75, ym))
    box(ax, 1.25, ym, 1.0, 0.7, "filter")
    arrow(ax, (1.75, ym), (2.1, ym))
    box(ax, 2.55, ym, 0.9, 0.7, "LNA")
    ax.plot([3.0, 3.3], [ym, ym], color=GRAY, lw=1.6)
    ax.plot([3.3, 3.3], [yq, yi], color=GRAY, lw=1.6)
    for y in (yi, yq):
        arrow(ax, (3.3, y), (3.85, y))
        times(ax, 4.1, y)
    box(ax, 5.4, ym + 0.33, 0.9, 0.5, "LO", TEAL, TEAL_TINT)
    box(ax, 5.4, ym - 0.4, 0.9, 0.5, "90°", TEAL, TEAL_TINT)
    arrow(ax, (5.4, ym + 0.08), (5.4, ym - 0.15), TEAL)
    for y, tip in ((ym + 0.33, yi - 0.25), (ym - 0.4, yq + 0.25)):
        ax.plot([4.95, 4.1], [y, y], color=TEAL, lw=1.6)
        arrow(ax, (4.1, y), (4.1, tip), TEAL)
    for y, name in ((yi, "I"), (yq, "Q")):
        arrow(ax, (4.35, y), (6.3, y))
        box(ax, 6.8, y, 1.0, 0.7, "LPF")
        arrow(ax, (7.3, y), (7.65, y))
        box(ax, 8.15, y, 1.0, 0.7, "ADC")
        arrow(ax, (8.65, y), (9.75, y))
        ax.text(9.15, y + 0.07, name, ha="center", va="bottom", color=INK, fontsize=18, fontstyle="italic")
    box(ax, 10.8, ym, 2.1, 2.45, "host:\nGNU Radio", size=17)
    ax.text(9.2, ym, "USB", ha="center", va="center", color=GRAY, fontsize=15)
    for x0, x1, name in ((0.1, 3.1, "RF front end"), (3.7, 6.0, "mixer and LO"), (6.2, 8.75, "filter and digitize"),
                         (9.75, 11.85, "software")):
        ax.plot([x0, x1], [0.42, 0.42], color=RULE, lw=2)
        ax.text((x0 + x1) / 2, 0.33, name, ha="center", va="top", color=GRAY, fontsize=16)
    write("L04-sdr-chain", fig)


def mixer_shift() -> None:
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.0, 5.0), gridspec_kw={"hspace": 0.75})
    # Frequencies relative to 100.0 MHz. A single real mixer cannot tell +f from
    # -f, so the 98.6 MHz station folds onto the 101.4 MHz one.
    for ax in (a1, a2):
        station(ax, 0.3, 1.0, BLUE)
        station(ax, 1.4, 0.8, BLUE)
        ax.set(ylim=(0, 1.45), xlim=(-2.3, 2.3))
        bare(ax)
        ax.tick_params(labelsize=15)
    station(a1, -1.4, 0.5, PURPLE)
    station(a2, 1.4, 0.5, PURPLE)
    a1.axvline(0, color=TEAL, lw=2.4, ymax=0.82)
    a1.text(0.05, 1.2, f"{FLO} = 100.0", color=TEAL, fontsize=16, ha="right", va="bottom")
    a1.text(-1.4, 0.55, "98.6", color=PURPLE, fontsize=16, ha="center", va="bottom")
    a1.text(0.36, 1.03, "100.3", color=BLUE, fontsize=16, ha="left", va="bottom")
    a1.text(1.4, 0.85, "101.4", color=BLUE, fontsize=16, ha="center", va="bottom")
    a1.set_xticks([-2, -1, 0, 1, 2], ["98", "99", "100", "101", "102"])
    a1.set_xlabel("frequency at the antenna (MHz)", fontsize=15)
    a2.text(0.3, 1.05, "0.3", color=BLUE, fontsize=16, ha="center", va="bottom")
    a2.text(1.4, 0.85, "both at 1.4", color=PURPLE, fontsize=16, ha="center", va="bottom")
    a2.spines["bottom"].set_bounds(0, 2.3)
    a2.set_xticks([0, 1, 2])
    a2.set_xlabel("frequency after one mixer (MHz)", fontsize=15)
    write("L04-mixer-shift", fig)


def iq_mixers() -> None:
    fig, ax = canvas(4.3, 3.0)
    yi, yq, ym = 2.5, 0.5, 1.5
    ax.text(0.02, ym + 0.08, "signal", color=INK, fontsize=16, va="bottom")
    ax.plot([0.05, 0.85], [ym, ym], color=GRAY, lw=1.6)
    ax.plot([0.85, 0.85], [yq, yi], color=GRAY, lw=1.6)
    for y, name in ((yi, "I"), (yq, "Q")):
        arrow(ax, (0.85, y), (1.4, y))
        times(ax, 1.65, y)
        arrow(ax, (1.9, y), (3.5, y))
        ax.text(3.6, y, name, color=INK, fontsize=22, fontstyle="italic", va="center")
    box(ax, 2.95, ym + 0.36, 0.95, 0.52, "LO", TEAL, TEAL_TINT, 17)
    box(ax, 2.95, ym - 0.36, 0.95, 0.52, "90°", TEAL, TEAL_TINT, 17)
    arrow(ax, (2.95, ym + 0.1), (2.95, ym - 0.1), TEAL)
    for y, tip in ((ym + 0.36, yi - 0.25), (ym - 0.36, yq + 0.25)):
        ax.plot([2.47, 1.65], [y, y], color=TEAL, lw=1.6)
        arrow(ax, (1.65, y), (1.65, tip), TEAL)
    write("L04-iq-mixers", fig)


def iq_rotation() -> None:
    fig, ax = plt.subplots(figsize=(4.3, 3.0))
    ax.set_aspect("equal")
    ax.axis("off")
    for x0, sgn, col, name in ((-1.55, 1, BLUE, "above the LO"), (1.55, -1, PURPLE, "below the LO")):
        t = np.linspace(0, 2 * np.pi, 100)
        ax.plot(x0 + np.cos(t), np.sin(t), color=RULE, lw=1.4, ls=DASH)
        ax.plot([x0 - 1.25, x0 + 1.25], [0, 0], color=GRAY, lw=1.1)
        ax.plot([x0, x0], [-1.25, 1.25], color=GRAY, lw=1.1)
        ax.text(x0 + 1.27, -0.06, "I", color=GRAY, fontsize=15, ha="right", va="top")
        ax.text(x0 + 0.08, 1.3, "Q", color=GRAY, fontsize=15, ha="left", va="top")
        a = np.radians(np.linspace(35, 125, 40)) * sgn
        ax.plot(x0 + np.cos(a[:-4]), np.sin(a[:-4]), color=col, lw=3.4)
        arrow(ax, (x0 + np.cos(a[-6]), np.sin(a[-6])), (x0 + np.cos(a[-1]), np.sin(a[-1])), col, 3.0, 22)
        ax.plot([x0, x0 + np.cos(a[0])], [0, np.sin(a[0])], color=col, lw=1.8)
        ax.plot(x0 + np.cos(a[0]), np.sin(a[0]), "o", color=col, ms=11)
        ax.text(x0, -1.42, name, color=col, fontsize=16, ha="center", va="top")
    ax.set(xlim=(-2.9, 2.9), ylim=(-1.9, 1.4))
    write("L04-iq-rotation", fig)


def iq_spectrum() -> None:
    fig, ax = plt.subplots(figsize=(4.3, 2.6))
    station(ax, 0.3, 1.0, BLUE)
    station(ax, 1.4, 0.8, BLUE)
    station(ax, -1.4, 0.5, PURPLE)
    ax.axvline(0, color=TEAL, lw=2.4, ymax=0.82)
    ax.text(0, 1.2, FLO, color=TEAL, fontsize=18, ha="center", va="bottom")
    ax.text(-1.4, 0.55, "−1.4", color=PURPLE, fontsize=17, ha="center", va="bottom")
    ax.text(0.36, 1.03, "0.3", color=BLUE, fontsize=17, ha="left", va="bottom")
    ax.text(1.4, 0.85, "1.4", color=BLUE, fontsize=17, ha="center", va="bottom")
    ax.set(xlim=(-2.3, 2.3), ylim=(0, 1.45))
    ax.set_xticks([-2, -1, 0, 1, 2], ["−2", "−1", "0", "1", "2"], fontsize=15)
    ax.set_xlabel("frequency after both mixers (MHz)", fontsize=15)
    bare(ax)
    write("L04-iq-spectrum", fig)


def architectures() -> None:
    rows = [
        ("Superheterodyne", ["pre-\nselector", "LNA", "×LO 1", "IF\nfilter", "IF\namp", "×LO 2\nI and Q", "LPF", "ADC"]),
        ("Zero-IF\n(the PlutoSDR)", ["filter", "LNA", "×LO\nI and Q", "LPF", "ADC"]),
        ("Direct\nsampling", ["filter", "LNA", "ADC\n(very fast)"]),
    ]
    fig, ax = canvas(12.6, 3.75)
    bw, step, x0 = 0.94, 1.12, 2.95
    for (title, blocks), y in zip(rows, (3.2, 1.95, 0.6)):
        ax.text(0, y, title, ha="left", va="center", color=INK, fontsize=16, fontweight="bold", linespacing=1.15)
        antenna(ax, x0 - 0.62, y, 0.32, 0.14)
        prev = x0 - 0.62
        for k, name in enumerate(blocks):
            x, w = x0 + k * step, bw
            if name.startswith("×"):
                lo, _, iq = name[1:].partition("\n")
                arrow(ax, (prev, y), (x - 0.22, y), head=11)
                times(ax, x, y, 0.22)
                ax.text(x, y - 0.27, lo, ha="center", va="top", color=TEAL, fontsize=14)
                if iq:
                    ax.text(x, y + 0.25, iq, ha="center", va="bottom", color=INK, fontsize=13)
                prev = x + 0.22
                continue
            col, fill = (PURPLE, PURPLE_TINT) if name.startswith("ADC") else (NAVY, TINT)
            if "fast" in name:
                w, x = 1.25, x + 0.15
            arrow(ax, (prev, y), (x - w / 2, y), head=11)
            box(ax, x, y, w, 0.66, name, col, fill, 14)
            prev = x + w / 2
        arrow(ax, (prev, y), (prev + 0.32, y), head=11)
        ax.text(prev + 0.38, y, "GNU\nRadio", ha="left", va="center", color=INK, fontsize=14, linespacing=1.05)
    write("L04-architectures", fig)


# --------------------------------------------------------------- Part 2 ---
def rate_window() -> None:
    fig, ax = plt.subplots(figsize=(6.0, 3.9))
    ax.axvspan(-1.2, 1.2, ymax=0.76, color=TINT, lw=0)
    for c, h in ((-2.2, 0.8), (-1.65, 0.45), (-0.9, 0.6), (-0.35, 0.95), (0.55, 0.7), (1.6, 0.9), (2.1, 0.5)):
        station(ax, c, h, BLUE if abs(c) < 1.2 else GRAY, 0.85 if abs(c) < 1.2 else 0.4, 0.15)
    ax.plot([0, 0], [0, 1.18], color=TEAL, lw=2.2, ls=DASH)
    ax.text(0, 1.2, FLO, color=TEAL, fontsize=20, ha="center", va="bottom")
    for x in (-1.2, 1.2):
        ax.plot([x, x], [0, 1.64], color=PURPLE, lw=2)
    ax.annotate("", (-1.2, 1.56), (1.2, 1.56), arrowprops={"arrowstyle": "<|-|>", "color": PURPLE, "lw": 2.2,
                                                         "shrinkA": 0, "shrinkB": 0, "mutation_scale": 18})
    ax.text(0, 1.62, FS, color=PURPLE, fontsize=22, ha="center", va="bottom")
    ax.set_xticks([-1.2, 1.2], [f"{FLO} − {FS}/2", f"{FLO} + {FS}/2"], fontsize=17, color=PURPLE)
    ax.set_xlabel("frequency", fontsize=15)
    ax.set(xlim=(-2.6, 2.6), ylim=(0, 1.95))
    bare(ax)
    write("L04-rate-window", fig)


# --------------------------------------------------------------- Part 3 ---
def quantize(v, bits):
    """The flowgraph's ADC block: clip to full scale, round to 2**bits levels."""
    n = 2.0 ** (bits - 1)
    return np.round(np.clip(v, -1, 1 - 1 / n) * n) / n


def adc_figures() -> None:
    t = np.linspace(0, 1, 1200)
    for name, bits, amp in (("3bit", 3, 0.72), ("5bit", 5, 0.72), ("overload", 12, 1.7)):
        v = amp * np.sin(2 * np.pi * (1.25 if bits > 8 else 0.8) * t + 0.25)
        y = quantize(v, bits)
        fig, ax = plt.subplots(figsize=(4.3, 3.0))
        if bits < 8:
            for k in range(-2 ** (bits - 1), 2 ** (bits - 1)):
                ax.plot([0, 1], [k / 2 ** (bits - 1)] * 2, color=RULE, lw=0.8)
        ax.fill_between(t, v, y, color=PURPLE, alpha=0.6, lw=0)
        ax.plot(t, v, color=GRAY, lw=1.8, ls=DASH)
        ax.plot(t, y, color=NAVY, lw=2.6)
        for s in (-1, 1):
            ax.plot([0, 1], [s, s], color=TEAL, lw=2)
        ax.text(1.02, 1, "full\nscale", color=TEAL, fontsize=15, va="center", linespacing=1.0)
        ax.set(xlim=(0, 1), ylim=(-1.85, 1.85) if bits > 8 else (-1.08, 1.08))
        ax.axis("off")
        write(f"L04-adc-{name}", fig)


def settings_figures() -> None:
    fig, ax = plt.subplots(figsize=(4.3, 2.8))
    lo, hi = np.log10(70e6), np.log10(6e9)
    ax.barh(0, hi - lo, left=lo, height=0.5, color=BLUE)
    ax.plot([8, 8], [-0.4, 0.75], color=PURPLE, lw=3)
    ax.text(8, 0.8, "FM, 100 MHz", color=PURPLE, fontsize=17, ha="center", va="bottom")
    ax.text(lo, -0.45, "70 MHz", color=INK, fontsize=16, ha="center", va="top")
    ax.text(hi, -0.45, "6 GHz", color=INK, fontsize=16, ha="center", va="top")
    ax.set(xlim=(7.45, 10.1), ylim=(-1.3, 1.7))
    ax.axis("off")
    write("L04-set-range", fig)

    fig, ax = plt.subplots(figsize=(4.3, 2.8))
    ax.axvspan(-1, 1, ymax=0.68, color=TINT, lw=0)
    f = np.linspace(-1.7, 1.7, 500)
    ax.fill_between(f, 0.95 * np.exp(-0.5 * (f / 0.68) ** 10), color=BLUE, alpha=0.85, lw=0)
    for x in (-1, 1):
        ax.plot([x, x], [0, 1.32], color=PURPLE, lw=2)
    ax.annotate("", (-1, 1.25), (1, 1.25), arrowprops={"arrowstyle": "<|-|>", "color": PURPLE, "lw": 2.2,
                                                       "shrinkA": 0, "shrinkB": 0, "mutation_scale": 18})
    ax.text(0, 1.32, FS, color=PURPLE, fontsize=22, ha="center", va="bottom")
    ax.text(0, 0.45, "signal", color="#ffffff", fontsize=17, ha="center", va="center")
    ax.set(xlim=(-1.7, 1.7), ylim=(0, 1.75))
    bare(ax)
    ax.set_xticks([])
    write("L04-set-rate", fig)

    fig, ax = plt.subplots(figsize=(4.3, 2.8))
    for c, h, col in ((-0.9, 1.15, PURPLE), (0.1, 0.4, BLUE), (0.9, 0.55, BLUE)):
        ax.fill_between([c - 0.13, c + 0.13], [h, h], color=col, alpha=0.85, lw=0)
    ax.plot([-1.7, 1.7], [1.4, 1.4], color=TEAL, lw=2.4)
    ax.text(1.7, 1.44, "full scale", color=TEAL, fontsize=17, ha="right", va="bottom")
    ax.text(-0.7, 1.0, "strongest signal", color=PURPLE, fontsize=17, ha="left", va="center")
    ax.set(xlim=(-1.7, 1.7), ylim=(0, 1.75))
    bare(ax)
    ax.set_xticks([])
    write("L04-set-gain", fig)


def demo_band() -> None:
    """Simulated: levels, station spacing, and false stations are illustrative."""
    rng = np.random.default_rng(448)
    f = np.linspace(96.8, 99.2, 420)
    real = [(97.1, 22), (97.7, 40), (98.3, 14), (98.9, 28)]
    false = [(97.4, 14), (98.0, 20), (98.6, 11)]

    def hump(c, h, wobble=0.0, w=0.075):
        return h * np.exp(-0.5 * ((f - c - wobble) / w) ** 6)

    fig, (a, b, c) = plt.subplots(3, 1, figsize=(6.0, 5.6), sharex=True,
                                  gridspec_kw={"height_ratios": (1, 1.15, 1), "hspace": 0.42})
    y = 5 + rng.normal(size=f.size) * 0.7 + sum(hump(*s) for s in real)
    a.plot(f, y, color=BLUE, lw=1.6)
    a.set_title("spectrum", loc="left", fontsize=15, color=INK, pad=3)
    rows = [rng.normal(size=f.size) * 2.4 + 4 + sum(hump(s, h, 0.018 * rng.normal()) for s, h in real)
            for _ in range(70)]
    cmap = LinearSegmentedColormap.from_list("blue", ["#f4f8fc", "#8fbfe6", BLUE, NAVY])
    b.imshow(rows, aspect="auto", extent=(f[0], f[-1], 0, 1), cmap=cmap, vmin=0, vmax=42, interpolation="nearest")
    b.set_title("waterfall: time runs down", loc="left", fontsize=15, color=INK, pad=3)
    y = 9 + rng.normal(size=f.size) * 1.1 + sum(hump(s, min(h + 8, 37)) for s, h in real)
    c.plot(f, y + sum(hump(*s) for s in false), color=BLUE, lw=1.6)
    for s, h in false:
        m = abs(f - s) < 0.1
        c.fill_between(f[m], (y + sum(hump(*q) for q in false))[m], 9, color=PURPLE, alpha=0.75, lw=0)
    c.set_title("too much gain: false stations", loc="left", fontsize=15, color=PURPLE, pad=3)
    for ax in (a, b, c):
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.tick_params(labelsize=15)
    for ax in (a, c):
        ax.set_ylim(0, 52)
    c.set(xlim=(f[0], f[-1]))
    c.set_xticks([97, 97.5, 98, 98.5, 99], ["97", "97.5", "98", "98.5", "99"])
    c.set_xlabel("frequency (MHz)", fontsize=15)
    a.set_title("Simulated", loc="right", fontsize=15, color=GRAY, pad=3)
    write("L04-demo-band", fig)


def assignment() -> None:
    """Run the notebook's setup, functions, and Part 1 cells as they ship."""
    nb = json.loads((ROOT / "book/extras/notebooks/L04-adc-bits.ipynb").read_text(encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    ns: dict = {}
    plt.rcParams.update({"text.color": INK, "axes.titlesize": 15})
    show, plt.show = plt.show, lambda: None
    try:
        for src in cells[:3]:
            exec(src, ns)
    finally:
        plt.show = show
    write("L04-assignment", plt.gcf())


if __name__ == "__main__":
    tuning_ranges()
    sdr_chain()
    mixer_shift()
    iq_mixers()
    iq_rotation()
    iq_spectrum()
    architectures()
    rate_window()
    adc_figures()
    settings_figures()
    demo_band()
    assignment()
