#!/usr/bin/env python3
"""L7 figures (AM and FM receivers).

  L07-fm-wave     : a message, the frequency it sets, and the carrier that
                    results; the peak deviation in purple.
  L07-carson      : one station's 180 kHz as deviation (purple) plus audio
                    (teal) on each side, between its neighbors 200 kHz away,
                    over the 30 kHz an AM signal with the same audio needs.
  L07-chan-shift / -filter / -decim : the capture after each of the three jobs
                    of the Frequency Xlating FIR Filter, computed from the L7
                    test recording. SIMULATED, labeled on each. They need
                    `--iq path/to/L07-fm-test.sigmf-data`, which
                    L07-fm-test-tx.grc writes.
  L07-quad-demod  : two samples of a complex tone on the unit circle, at 25 and
                    75 kHz: the angle between them grows with the frequency.
  L07-fm-multiplex: the baseband a broadcast FM station puts on its carrier.
                    A layout of the standard, not a measurement, so the levels
                    are schematic and the axis carries none.
  L07-deemphasis  : the 75 us pre-emphasis and de-emphasis curves.
  L07-rds-name    : the eight characters of a station name, two to a group.
  L07-tune-offset : where to put the SDR's center: the DC spike outside the
                    channel filter.
  L07-assignment  : two stations of one capture (also from --iq), one to each ear.
  L07-big-picture, L07-canvas-air : the L7 Lab's four blocks as a 2x2 grid
                    of the GRC canvases that scripts/graphics/lab_canvas.py
                    takes of the lab's own flowgraphs (L07-canvas-*), and the
                    RDS and AM receivers stacked as one step picture; PNG.

Color: navy and blue are the signal. Purple and teal mark the two things a
figure points at, named above or on the figure.

The GNU Radio screenshots (L07-grc-*.png and the L07-win-*, -fm-band, -mpx,
-wbfm-rx, -am-rx, and -amfm-* PNGs) are not generated here: they are GNU
Radio's own windows under Xvfb at twice the usual pixel density (GDK_SCALE=2
for GRC, QT_SCALE_FACTOR=2 for a running flowgraph), from the flowgraphs in
book/extras/grc/ on the files that L07-fm-test-tx.grc and L07-am-test-tx.grc
write, and they keep GNU Radio's colors. L07-win-* are single plots of a
running window, sized to be read three across. L07-grc-chain is
L07-wbfm-rx.grc with its blocks moved closer together and the Options, sample
rate, gain, volume, and import blocks out of the picture. The ones that stand
in for a live capture carry a "Simulated" label on the image.

The retired deck keeps its own older copies in book/extras/slides; this script
does not write there.

    python3 scripts/graphics/l07_figures.py [--iq L07-fm-test.sigmf-data]
    python3 scripts/graphics/l07_figures.py --big-picture     (the PNGs only)
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l05_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def span(ax, x0, x1, y, col, label, dy=0.05, fs=14):
    """A double-headed arrow from x0 to x1 with its label above it."""
    ax.annotate("", (x1, y), (x0, y), arrowprops=dict(arrowstyle="<->", color=col, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + dy, label, color=col, ha="center", va="bottom", fontsize=fs, fontweight="bold")


def fm_wave():
    t = np.linspace(0, 1, 3000)
    x = 0.6 * np.cos(2 * np.pi * 2 * t) + 0.4 * np.cos(2 * np.pi * 5 * t)
    fc, dev = 34, 22                                     # cycles across the window
    ph = 2 * np.pi * np.cumsum(fc + dev * x) / t.size
    fig, axs = plt.subplots(3, 1, figsize=(6.2, 5.6), gridspec_kw={"height_ratios": [1, 1.25, 1], "hspace": 0.42})
    for a in axs:
        a.set_xticks([]); a.set_yticks([]); a.set_xlim(0, 1)
        for s in ("left", "bottom"):
            a.spines[s].set_visible(False)
    axs[0].axhline(0, color=RULE, lw=1); axs[0].plot(t, x, color=NAVY, lw=2.4); axs[0].set_ylim(-1.15, 1.15)
    axs[0].set_title("message x(t)", loc="left", fontsize=14, color=INK)
    a = axs[1]
    for v, l in ((1, "$f_c + \\Delta f$"), (0, "$f_c$"), (-1, "$f_c - \\Delta f$")):
        a.axhline(v, color=PURPLE if v else RULE, lw=1.4 if v else 1, ls=(0, (5, 4)) if v else "-")
        a.text(-0.015, v, l, ha="right", va="center", fontsize=14, color=PURPLE if v else GRAY)
    a.plot(t, x, color=NAVY, lw=2.4); a.set_ylim(-1.2, 1.2)
    a.annotate("", (0.68, 1), (0.68, 0), arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.8, shrinkA=0, shrinkB=0))
    a.text(0.695, 0.55, "$\\Delta f$", color=PURPLE, fontsize=16, va="center")
    a.set_title("the carrier's frequency f(t)", loc="left", fontsize=14, color=INK)
    axs[2].plot(t, np.cos(ph), color=BLUE, lw=1.5); axs[2].set_ylim(-1.15, 1.15)
    axs[2].set_title("the FM signal: same height, changing frequency", loc="left", fontsize=14, color=INK)
    write("L07-fm-wave", fig)


def carson():
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.set_xlim(-215, 215); ax.set_ylim(-1.35, 2.0); ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    for s in (-1, 1):                                    # the neighbors, cut off by the edge
        ax.add_patch(Rectangle((s * 200 - 90, 0), 180, 0.8, fc=TINT, ec=RULE, lw=1))
        ax.text(s * 162, 0.4, "next\nstation", ha="center", va="center", fontsize=12.5, color=GRAY)
        ax.add_patch(Rectangle((0 if s > 0 else -75, 0), 75, 0.8, fc=PURPLE, ec="none", alpha=0.85))
        ax.add_patch(Rectangle((75 if s > 0 else -90, 0), 15, 0.8, fc=TEAL, ec="none", alpha=0.95))
        ax.text(s * 37.5, 0.4, "$\\Delta f$ = 75", ha="center", va="center", fontsize=14, color="#ffffff", fontweight="bold")
    ax.annotate("W = 15", (82.5, 0.82), (82.5, 1.12), ha="center", va="bottom", fontsize=14, color=TEAL, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=TEAL, lw=1.4))
    ax.annotate("W = 15", (-82.5, 0.82), (-82.5, 1.12), ha="center", va="bottom", fontsize=14, color=TEAL, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=TEAL, lw=1.4))
    span(ax, -90, 90, 1.58, INK, "180 kHz")
    ax.add_patch(Rectangle((-15, -1.05), 30, 0.62, fc=TEAL, ec="none", alpha=0.95))
    ax.text(24, -0.74, "an AM station with\nthe same audio: 30 kHz", ha="left", va="center", fontsize=13, color=INK)
    ax.set_xticks([-200, -100, 0, 100, 200]); ax.set_xlabel("frequency from the carrier (kHz)")
    write("L07-carson", fig)


def psd(x, fs, n=1024):
    """Average power spectrum in dB, 0 dB for a full-scale tone."""
    w = np.blackman(n); k = x.size // n
    X = np.fft.fft(x[:k * n].reshape(k, n) * w, axis=1) / w.sum()
    return np.fft.fftshift(np.fft.fftfreq(n, 1 / fs)) / 1e3, 10 * np.log10(np.fft.fftshift(np.mean(np.abs(X) ** 2, axis=0)))


def channel(iq):
    fs, n = 2.4e6, iq.size
    x = iq * np.exp(-2j * np.pi * 300e3 / fs * np.arange(n))
    # Hamming-window low-pass, 105 kHz cutoff and 30 kHz transition, as firdes.low_pass makes it
    m = int(53 * fs / (22 * 30e3)) | 1
    k = np.arange(m) - m // 2
    h = 2 * 105e3 / fs * np.sinc(2 * 105e3 / fs * k) * np.hamming(m); h /= h.sum()
    y = np.convolve(x, h, "same"); z = y[::10]
    H = lambda f: 20 * np.log10(np.abs(np.exp(-2j * np.pi * np.outer(f / fs * 1e3, k)) @ h) + 1e-9)
    for name, (f, p), lim, ticks, filt in (
            ("L07-chan-shift", psd(x, fs), 1200, (-800, 0, 800), False),
            ("L07-chan-filter", psd(y, fs), 1200, (-800, 0, 800), True),
            ("L07-chan-decim", psd(z, fs / 10, 512), 120, (-100, 0, 100), False)):
        fig, ax = plt.subplots(figsize=(4.4, 3.5))
        ax.plot(f, p, color=NAVY, lw=1.3)
        s = np.abs(f) <= 90
        ax.plot(f[s], p[s], color=PURPLE, lw=1.8)
        if filt:
            g = np.linspace(-129, 129, 601); ax.plot(g, np.maximum(H(g) - 22, -110), color=TEAL, lw=2)
            ax.text(170, -30, "filter", color=TEAL, fontsize=15, fontweight="bold")
        if name.endswith("shift"):
            ax.text(-790, -72, "other\nstation", ha="center", va="center", color=NAVY, fontsize=14)
        ax.text(0.99, 1.02, "Simulated", transform=ax.transAxes, ha="right", va="bottom", fontsize=12.5, color=GRAY, style="italic")
        ax.set_xlim(-lim, lim); ax.set_ylim(-92, -10); ax.set_yticks([-80, -60, -40, -20]); ax.set_xticks(ticks)
        ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("dB")
        write(name, fig)


def quad_demod():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 4.0), gridspec_kw={"wspace": 0.12})
    for ax, f in zip(axs, (25, 75)):
        d = 360 * f / 240                                # degrees turned in one sample at 240 kS/s
        a0 = 8; a1 = a0 + d
        ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.32, 1.5); ax.set_ylim(-1.75, 1.5)
        ax.add_patch(Circle((0, 0), 1, fc="none", ec=RULE, lw=1.6))
        ax.plot([-1.2, 1.25], [0, 0], color=RULE, lw=1); ax.plot([0, 0], [-1.2, 1.2], color=RULE, lw=1)
        p = [np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) for a in (a0, a1)]
        for q, c in zip(p, (GRAY, NAVY)):
            ax.plot([0, q[0]], [0, q[1]], color=c, lw=2.6); ax.plot(*q, "o", color=c, ms=11)
        ax.add_patch(Arc((0, 0), 0.86, 0.86, theta1=a0, theta2=a1, color=PURPLE, lw=3.4))
        mid = np.radians((a0 + a1) / 2)
        ax.text(0.68 * np.cos(mid), 0.68 * np.sin(mid), "$\\Delta\\varphi$", color=PURPLE, fontsize=17, ha="center", va="center")
        ax.text(1.16, 0.2, "first", fontsize=13, color=GRAY, va="center")
        ax.text(p[1][0] * 1.16 + (0.06 if f == 25 else 0), p[1][1] * 1.16 + 0.05, "next", fontsize=13, color=NAVY, ha="left" if f == 25 else "center", va="center" if f == 25 else "bottom")
        ax.text(0.05, -1.42, f"f = {f} kHz", fontsize=15.5, color=INK, ha="center", fontweight="bold")
        ax.text(0.05, -1.7, f"$\\Delta\\varphi$ = {d:g}°", fontsize=15, color=PURPLE, ha="center")
    write("L07-quad-demod", fig)


def fm_multiplex():
    fig, ax = plt.subplots(figsize=(10, 3.3))
    ax.spines["left"].set_visible(False)
    # Mono audio, 30 Hz to 15 kHz, sloping down as program audio does
    ax.add_patch(Polygon([(0.03, 0), (0.03, 0.9), (15, 0.55), (15, 0)], color=NAVY, lw=0))
    ax.text(7.5, 0.32, "L+R\nmono audio", ha="center", va="center", color="#ffffff", fontsize=15, fontweight="bold")
    ax.plot([19, 19], [0, 0.6], color=PURPLE, lw=4)
    ax.text(19, 0.65, "pilot", ha="center", va="bottom", color=PURPLE, fontsize=15, fontweight="bold")
    # L-R as DSB-SC on 38 kHz: two mirror-image sidebands, no carrier
    for s in (-1, 1):
        ax.add_patch(Polygon([(38 + s * 15, 0), (38 + s * 15, 0.55), (38 + s * 0.03, 0.9), (38 + s * 0.03, 0)], color=RULE, lw=0))
        ax.text(38 + s * 7.5, 0.32, "L−R", ha="center", va="center", color=NAVY, fontsize=15, fontweight="bold")
    ax.plot([38, 38], [0, 1.0], color=GRAY, lw=1.2, ls=(0, (3, 3)))
    ax.text(38, 1.03, "stereo, no carrier", ha="center", va="bottom", color=GRAY, fontsize=13.5)
    # RDS, about 2.4 kHz either side of 57 kHz
    ax.add_patch(Polygon([(54.6, 0), (55.8, 0.24), (58.2, 0.24), (59.4, 0)], color=TEAL, lw=0))
    ax.text(57, 0.29, "RDS", ha="center", va="bottom", color=TEAL, fontsize=15, fontweight="bold")
    ax.set_xlim(0, 61); ax.set_ylim(0, 1.22); ax.set_yticks([])
    ax.set_xticks([0, 15, 19, 23, 38, 53, 57])
    ax.set_xlabel("frequency after the FM demodulator (kHz)")
    write("L07-fm-multiplex", fig)


def deemphasis():
    f = np.logspace(np.log10(50), np.log10(15e3), 400)
    g = 10 * np.log10(1 + (2 * np.pi * f * 75e-6) ** 2)
    fig, ax = plt.subplots(figsize=(6.2, 4.5))
    ax.axhline(0, color=NAVY, lw=2.6)
    ax.semilogx(f, g, color=PURPLE, lw=3); ax.semilogx(f, -g, color=TEAL, lw=3)
    ax.axvline(1 / (2 * np.pi * 75e-6), color=GRAY, lw=1.2, ls=(0, (4, 4)))
    ax.text(1950, -17.5, "corner, 2.1 kHz", ha="right", fontsize=13.5, color=GRAY)
    ax.text(1750, 11, "transmitter boosts", ha="right", color=PURPLE, fontsize=15, fontweight="bold")
    ax.text(1750, -10.5, "receiver cuts", ha="right", color=TEAL, fontsize=15, fontweight="bold")
    ax.text(55, 1.0, "both together: flat", color=NAVY, fontsize=14, fontweight="bold")
    ax.set_xticks([100, 1000, 10000]); ax.set_xticklabels(["100 Hz", "1 kHz", "10 kHz"])
    ax.set_xlim(50, 15e3); ax.set_ylim(-19, 19); ax.set_yticks([-10, 0, 10]); ax.set_ylabel("gain (dB)")
    ax.minorticks_off(); ax.set_xlabel("audio frequency")
    write("L07-deemphasis", fig)


def rds_name():
    fig, ax = plt.subplots(figsize=(6.2, 4.4)); ax.axis("off"); ax.set_aspect("equal")
    ax.set_xlim(-0.1, 8.5); ax.set_ylim(-0.3, 5.9)
    name = "ECE 448 "
    for g in range(4):
        y = 4.75 - 0.95 * g
        ax.text(0, y + 0.36, f"group {g + 1}", fontsize=14, color=GRAY, va="center")
        ax.add_patch(Rectangle((1.75, y), 1.5, 0.72, fc=TINT, ec=RULE, lw=1.3))
        ax.text(2.5, y + 0.36, "PI", ha="center", va="center", fontsize=14, color=NAVY)
        for k in range(2):
            ax.add_patch(Rectangle((3.45 + 0.8 * k, y), 0.8, 0.72, fc=to_rgba(PURPLE, 0.14), ec=PURPLE, lw=1.6))
            ax.text(3.85 + 0.8 * k, y + 0.34, name[2 * g + k], ha="center", va="center", fontsize=18, color=PURPLE, fontweight="bold")
    ax.annotate("", (4.25, 0.95), (4.25, 1.8), arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=2))
    for k, c in enumerate(name):
        ax.add_patch(Rectangle((1.05 + 0.8 * k, 0.1), 0.8, 0.75, fc=to_rgba(PURPLE, 0.14), ec=PURPLE, lw=1.6))
        ax.text(1.45 + 0.8 * k, 0.46, c, ha="center", va="center", fontsize=18, color=PURPLE, fontweight="bold")
    ax.text(5.35, 4.75 - 0.95 + 0.36 + 0.47, "two characters\nof the name in\neach group", fontsize=14, color=PURPLE, va="center")
    write("L07-rds-name", fig)


def tune_offset():
    rng = np.random.default_rng(7)
    f = np.linspace(-550, 700, 900)
    p = -70 + rng.normal(0, 1.1, f.size)
    s = 34 * np.exp(-((f - 300) / 78) ** 6) - 7 * ((f - 300) / 90) ** 2 * (np.abs(f - 300) < 130)
    p += np.where(np.abs(f - 300) < 130, np.maximum(s + rng.normal(0, 1.8, f.size), 0), 0)
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    ax.add_patch(Rectangle((210, -80), 180, 52, fc=TEAL, alpha=0.16, lw=0)); ax.plot([210, 210, 390, 390], [-80, -28, -28, -80], color=TEAL, lw=2.4)
    ax.plot(f, p, color=NAVY, lw=1.3)
    ax.plot([0, 0], [-69, -45], color=PURPLE, lw=3.6)
    ax.text(0, -43.5, "SDR center\nand DC spike", ha="center", va="bottom", fontsize=14.5, color=PURPLE, fontweight="bold")
    ax.text(300, -26.5, "channel filter", ha="center", va="bottom", fontsize=14.5, color=TEAL, fontweight="bold")
    ax.annotate("", (300, -76), (0, -76), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6, shrinkA=0, shrinkB=0))
    ax.text(105, -78, "300 kHz", ha="center", va="top", fontsize=14, color=INK)
    ax.text(0.0, 1.0, "Simulated", transform=ax.transAxes, ha="left", va="top", fontsize=12.5, color=GRAY, style="italic")
    ax.set_xlim(-450, 650); ax.set_ylim(-85, -20); ax.set_yticks([-80, -60, -40]); ax.set_ylabel("dB")
    ax.set_xticks([-300, 0, 300, 600]); ax.set_xlabel("frequency from the SDR center (kHz)")
    write("L07-tune-offset", fig)


def assignment(iq):
    f, p = psd(iq, 2.4e6, 2048); f = 100 + f / 1e3
    fig = plt.figure(figsize=(6.4, 5.6)); ax = fig.add_axes([0.12, 0.56, 0.86, 0.42]); b = fig.add_axes([0.12, 0, 0.86, 0.45])
    ax.plot(f, p, color=NAVY, lw=1.1)
    for c, col in ((100.3, PURPLE), (99.5, TEAL)):
        s = np.abs(f - c) < 0.13; ax.plot(f[s], p[s], color=col, lw=1.8)
        ax.text(c, -13, f"{c}", ha="center", fontsize=15, color=col, fontweight="bold")
    ax.text(1, 1, "Simulated", transform=ax.transAxes, ha="right", va="top", fontsize=12.5, color=GRAY, style="italic")
    ax.set_xlim(98.9, 101.1); ax.set_ylim(-66, -5); ax.set_yticks([-60, -40, -20]); ax.set_ylabel("dB"); ax.set_xticks([99, 99.5, 100, 100.5, 101]); ax.set_xticklabels(["99", "99.5", "100", "100.5", "101"])
    ax.set_xlabel("one capture, frequency (MHz)")
    b.set_xlim(98.9, 101.1); b.set_ylim(-0.14, 1); b.axis("off")
    b.add_patch(FancyBboxPatch((99.15, 0.66), 1.55, 0.2, boxstyle="round,pad=0,rounding_size=0.04", fc=TINT, ec=RULE, lw=1.4))
    b.text(99.925, 0.755, "your flowgraph", ha="center", va="center", fontsize=15, color=INK)
    for x in (99.5, 100.3):
        b.add_patch(FancyArrowPatch((x, 1.0), (x, 0.87), arrowstyle="-|>", mutation_scale=16, lw=2, color=NAVY, clip_on=False))
        b.add_patch(FancyArrowPatch((x, 0.65), (x, 0.5), arrowstyle="-|>", mutation_scale=16, lw=2, color=NAVY))
        b.add_patch(FancyBboxPatch((x - 0.13, 0.12), 0.26, 0.34, boxstyle="round,pad=0,rounding_size=0.05", fc=TINT, ec=NAVY, lw=2.4))
        b.text(x, 0.28, "?", ha="center", va="center", fontsize=20, color=NAVY, fontweight="bold")
    for x, t in ((99.5, "left ear:\nStation"), (100.3, "right ear:\nStation 2")):
        b.text(x, 0.07, t, ha="center", va="top", fontsize=14, color=INK, linespacing=1.15)
    write("L07-assignment", fig)


def air_picture():
    """The RDS receiver above the AM receiver, both on the PlutoSDR: one step picture."""
    from PIL import Image
    img = ROOT / "book/extras/viz/img"
    a, b = (Image.open(img / f"L07-canvas-{n}.png").convert("RGB") for n in ("rds-air", "am-air"))
    o = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 24), "white")
    o.paste(a, (0, 0)); o.paste(b, (0, a.height + 24))
    o.save(img / "L07-canvas-air.png")
    print("wrote L07-canvas-air.png")


def big_picture():
    """The lab's four blocks as a 2x2 grid of GRC canvases (scripts/graphics/lab_canvas.py)."""
    air_picture()
    img = ROOT / "book/extras/viz/img"
    fig, axs = plt.subplots(2, 2, figsize=(14, 7.4))
    for ax, (name, title) in zip(axs.flat, [("L07-canvas-wbfm", "Steps 1-8: build the receiver"),
                                            ("L07-canvas-capture", "Steps 9-11: your capture"),
                                            ("L07-canvas-rds-air", "Steps 12-19: on the air (RDS shown; ATIS next)"),
                                            ("L07-canvas-am-vs-fm", "Steps 20-23: AM and FM in noise")]):
        ax.imshow(plt.imread(img / f"{name}.png")); ax.axis("off")
        ax.set_title(title, color=INK, fontsize=13, fontweight="bold", loc="left")
    fig.tight_layout(h_pad=2.0, w_pad=2.5)
    fig.savefig(img / "L07-big-picture.png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote L07-big-picture.png")


if __name__ == "__main__":
    if "--big-picture" not in sys.argv:
        for fn in (fm_wave, carson, quad_demod, fm_multiplex, deemphasis, rds_name, tune_offset):
            fn()
        if "--iq" in sys.argv:
            iq = np.fromfile(sys.argv[sys.argv.index("--iq") + 1], dtype=np.complex64, count=1_200_000)
            channel(iq); assignment(iq)
    if "--big-picture" in sys.argv:
        big_picture()
