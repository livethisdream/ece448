#!/usr/bin/env python3
"""L1 figures (course introduction).

  L01-light      : the fan's remote, and a laptop with a PlutoSDR, send the
                   same burst to the classroom fan, which answers both.
  L01-tour-map   : the seven stops of the spectrum tour on a log frequency
                   axis, inside the PlutoSDR's 70 MHz to 6 GHz.
  L01-two-radios : a radio built as circuits for one job, above a software
                   defined radio, where software does the job.
  L01-samples, L01-messy : a wave as a list of samples, and the same samples
                   after a real channel.

Blue or navy is the signal and the hardware. In L01-light purple is the burst,
the same in both rows. In L01-two-radios teal is software.

The tour screenshots (L01-tour-*.jpg) are SDR Flex on a simulated PlutoSDR, and
L01-tour-grc.png is L01-spectrum-tour.grc with simulated signals in place of the
PlutoSDR Source. All say so on the figure.

    python3 scripts/graphics/l01_figures.py   ->  book/extras/viz/img/L01-*.svg
"""

import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon

from l04_figures import (BLUE, GRAY, INK, NAVY, PURPLE, RULE, TEAL, TEAL_TINT, TINT,
                         antenna, arrow, box, canvas, plt, write)


def fan(ax, x, y):
    ax.plot([x, x], [y + 0.18, y + 0.62], color=NAVY, lw=3)
    for s in (-1, 1):
        ax.add_patch(Polygon([(x, y + 0.2), (x + s * 1.0, y + 0.3), (x + s * 1.0, y + 0.12), (x, y + 0.1)],
                             fc=TINT, ec=NAVY, lw=1.5))
    ax.add_patch(Circle((x, y - 0.05), 0.26, fc="#ffffff", ec=NAVY, lw=1.8))
    for a in np.radians((200, 235, 270, 305, 340)):
        ax.plot([x + 0.38 * np.cos(a), x + 0.58 * np.cos(a)], [y - 0.05 + 0.38 * np.sin(a), y - 0.05 + 0.58 * np.sin(a)],
                color=BLUE, lw=2.4)


def burst(ax, x0, y, w=2.1, h=0.46):
    """The first ten bits of Lesson 17's Light frame, as pulse widths."""
    chips = [int(c) for b in "1010011000" for c in ("110" if b == "1" else "100")]
    dx = w / len(chips)
    xs, ys = [x0], [y]
    for i, c in enumerate(chips):
        xs += [x0 + i * dx, x0 + (i + 1) * dx]
        ys += [y + h * c] * 2
    ax.plot(xs + [x0 + w], ys + [y], color=PURPLE, lw=2)


def light():
    fig, ax = canvas(6.6, 4.5)
    for y, who in ((3.25, "the remote"), (1.0, "laptop and PlutoSDR")):
        if who == "the remote":
            ax.add_patch(FancyBboxPatch((0.75, y - 0.55), 0.5, 1.15, boxstyle="round,pad=0,rounding_size=0.1", fc=TINT, ec=NAVY, lw=1.8))
            for k in range(3):
                ax.add_patch(Circle((1.0, y + 0.34 - 0.32 * k), 0.09, fc=PURPLE if k == 0 else "#ffffff", ec=NAVY, lw=1.2))
        else:
            ax.add_patch(FancyBboxPatch((0.2, y - 0.1), 0.95, 0.62, boxstyle="round,pad=0,rounding_size=0.05", fc=TINT, ec=NAVY, lw=1.8))
            ax.add_patch(Polygon([(0.08, y - 0.34), (1.27, y - 0.34), (1.15, y - 0.12), (0.2, y - 0.12)], fc="#ffffff", ec=NAVY, lw=1.5))
            ax.plot([1.27, 1.46], [y - 0.24, y - 0.24], color=GRAY, lw=1.6)
            ax.add_patch(FancyBboxPatch((1.46, y - 0.36), 0.42, 0.26, boxstyle="round,pad=0,rounding_size=0.04", fc=TINT, ec=NAVY, lw=1.6))
            antenna(ax, 1.67, y - 0.1, 0.34, 0.12)
        ax.text(1.0, y - 0.78, who, ha="center", va="center", color=INK, fontsize=15)
        burst(ax, 2.15, y - 0.05)
        arrow(ax, (2.15, y - 0.3), (4.3, y - 0.3), color=GRAY)
        fan(ax, 5.45, y)
        ax.text(5.45, y - 0.9, "light on", ha="center", va="center", color=INK, fontsize=15)
    ax.text(3.2, 4.05, "the same burst", ha="center", va="center", color=PURPLE, fontsize=15)
    write("L01-light", fig)


def tour_map():
    stops = [("1", "FM", 100.1e6, 0), ("2", "weather\nradio", 162.475e6, 0), ("3", "remotes", 433.92e6, 0),
             ("4", "cellular", 751e6, 0), ("5", "aircraft", 1090e6, 1), ("6", "GPS", 1575.42e6, 0), ("7", "Wi-Fi", 2437e6, 0)]
    fig, ax = plt.subplots(figsize=(12, 2.7))
    lo, hi = np.log10(70e6), np.log10(6e9)
    ax.barh(0, hi - lo, left=lo, height=0.42, color=TINT, ec=NAVY, lw=1.4)
    ax.text(np.log10(265e6), 0, "PlutoSDR range", ha="center", va="center", color=INK, fontsize=15)
    for n, name, f, up in stops:
        x, top = np.log10(f), 0.85 + 0.95 * up
        ax.plot([x, x], [-0.21, top], color=PURPLE, lw=1.8)
        ax.plot([x], [top + 0.05], "o", ms=25, mfc="#ffffff", mec=PURPLE, mew=1.8, clip_on=False)
        ax.text(x, top + 0.03, n, ha="center", va="center", color=PURPLE, fontsize=15)
        ax.text(x, top + 0.42, name, ha="center", va="bottom", color=INK, fontsize=15, linespacing=0.95)
    ticks = [1e8, 2e8, 5e8, 1e9, 2e9, 5e9]
    ax.set_xticks(np.log10(ticks), ["100 MHz", "200 MHz", "500 MHz", "1 GHz", "2 GHz", "5 GHz"], fontsize=14)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set(xlim=(lo - 0.02, hi + 0.02), ylim=(-0.4, 2.75))
    write("L01-tour-map", fig)


def two_radios():
    fig, ax = canvas(12, 3.3)
    for y, name in ((2.5, "hardware radio"), (0.8, "software radio")):
        ax.text(0.1, y, name.replace(" ", "\n"), ha="left", va="center", color=INK, fontsize=16)
        antenna(ax, 2.0, y, 0.45, 0.17)
        arrow(ax, (2.0, y), (2.6, y))
    xs = (3.45, 5.5, 7.55, 9.6)
    for x, t in zip(xs, ("front end", "filter", "demodulator", "decoder")):
        box(ax, x, 2.5, 1.7, 0.8, t, size=15)
        arrow(ax, (x + 0.85, 2.5), (x + 1.2, 2.5))
    ax.text(10.85, 2.5, "one job", ha="left", va="center", color=INK, fontsize=16)
    box(ax, xs[0], 0.8, 1.7, 0.8, "front end", size=15); arrow(ax, (4.3, 0.8), (4.65, 0.8))
    box(ax, 5.25, 0.8, 1.2, 0.8, "ADC", size=15); arrow(ax, (5.85, 0.8), (6.45, 0.8))
    box(ax, 8.45, 0.8, 4.0, 0.95, "software: filter,\ndemodulator, decoder", color=TEAL, fill=TEAL_TINT, size=15)
    arrow(ax, (10.45, 0.8), (10.8, 0.8))
    ax.text(10.85, 0.8, "any job", ha="left", va="center", color=TEAL, fontsize=16)
    write("L01-two-radios", fig)


def samples():
    t = np.linspace(0, 1, 400); k = np.arange(17) / 16
    s = lambda x: 0.95 * np.sin(2 * np.pi * 1.5 * x) * (0.75 + 0.25 * np.cos(2 * np.pi * x))
    rng = np.random.default_rng(448)
    for name, y in (("samples", s(k)), ("messy", 0.6 * s(k - 0.05) + 0.2 * rng.standard_normal(17))):
        fig, ax = plt.subplots(figsize=(4.8, 2.7)); ax.axis("off")
        ax.plot([0, 1], [0, 0], color=RULE, lw=1.2)
        ax.plot(t, s(t), color=GRAY if name == "messy" else BLUE, lw=1.6 if name == "messy" else 2.4, ls="--" if name == "messy" else "-")
        if name == "messy":
            ax.text(0.17, 1.06, "sent", ha="center", va="bottom", color=GRAY, fontsize=15)
            ax.text(0.64, 0.98, "received", ha="center", va="bottom", color=PURPLE, fontsize=15)
        ax.vlines(k, 0, y, color=PURPLE if name == "messy" else NAVY, lw=1.2)
        ax.plot(k, y, "o", ms=7.5, color=PURPLE if name == "messy" else NAVY)
        if name == "samples":
            ax.text(0.5, -1.62, ", ".join(f"{v:.2f}".replace("-", "\u2212") for v in y[:5]) + ", …", ha="center", va="center", color=NAVY, fontsize=16)
        ax.set(xlim=(-0.03, 1.03), ylim=(-1.85, 1.4))
        write(f"L01-{name}", fig)


if __name__ == "__main__":
    light(); tour_map(); two_radios(); samples()
