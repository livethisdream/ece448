#!/usr/bin/env python3
"""L20 figures (QAM and OFDM).

  L20-level        : the 16-QAM grid at a receiver gain of 0.6 against the
                     decision lines of the full-size grid
  L20-one-carrier, L20-many-carriers : the same 16 symbols sent one after
                     another across the whole band, and side by side on eight
                     slow subcarriers, with the start of each symbol that a
                     late echo smears
  L20-spacing      : the spectra of five neighboring subcarriers. At the center
                     of each one the others are zero
  L20-guard        : two OFDM symbols, each with its guard (a copy of the
                     symbol's end), the same two arriving again as an echo, and
                     the receiver's FFT window over symbol 2
  L20-band-wifi, L20-band-lte, L20-band-hd : what the PlutoSDR's spectrum shows
                     for a Wi-Fi channel, an LTE carrier, and an HD Radio
                     station. Simulated here from random QPSK subcarriers
  L20-lab-job      : Assignment 20's job: the class link, with a PlutoSDR and a
                     cable where the simulated channel was

Color: on L20-level, purple is an outer point and teal the line it crossed; on
the carriers, purple is the smeared part of a symbol; on L20-spacing, purple is
the subcarrier we read and teal its center; on L20-guard, purple is the guard
and teal the FFT window; on the bands, purple is the OFDM signal;
on L20-lab-job, purple is what the cadet puts in. Navy is the
rest of the signal.

The GNU Radio screenshots (L20-chain-*.png, L20-points-*.png, L20-noise-*.png,
L20-taps-*.png, L20-echo-spectrum.png, L20-run-*.png) are not generated here: they are GNU Radio's own
windows under Xvfb (see CLAUDE.md, "Flowgraphs") at twice the usual pixel
density, in GNU Radio's own colors, from L20-qam-noise.grc and
L20-ofdm-link.grc with the other controls and plots hidden. In L20-chain-* most
blocks are left out and the rest are moved closer together, and a block name
GRC shows in red because its neighbor is left out is drawn in black, as in the
whole flowgraph. L20-grc-*, L20-qam-*,
and L20-ofdm-* are the whole windows.

The retired deck keeps its own older copies in book/extras/slides; this script
does not write there.

    python3 scripts/graphics/l20_figures.py
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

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


def level():
    lev = np.array([-3, -1, 1, 3]) / np.sqrt(10)      # GNU Radio's 16-QAM: 0.32 and 0.95
    line = 2 / np.sqrt(10)                            # halfway between them: 0.63
    fig, ax = plt.subplots(figsize=(6.0, 5.6))
    ax.set_aspect("equal")
    for x in lev:
        for y in lev:
            ax.plot(x, y, "o", ms=13, mfc="none", mec=GRAY, mew=1.3)
            out = max(abs(x), abs(y)) > line
            ax.plot(0.6 * x, 0.6 * y, "o", ms=10, color=PURPLE if out else NAVY, mew=0)
    for v in (-line, 0, line):
        c, ls = (TEAL, (0, (6, 4))) if v else (RULE, "-")
        ax.plot([v, v], [-1.2, 1.2], color=c, lw=1.8 if v else 1.2, ls=ls, zorder=0)
        ax.plot([-1.2, 1.2], [v, v], color=c, lw=1.8 if v else 1.2, ls=ls, zorder=0)
    ax.text(line, 1.23, "0.63", color=TEAL, ha="center", va="bottom", fontsize=16)
    ax.text(0.6 * lev[3], -1.23, "0.57", color=PURPLE, ha="center", va="top", fontsize=16)
    ax.text(lev[3], -1.23, "0.95", color=GRAY, ha="center", va="top", fontsize=16)
    ax.text(1.24, 0, "I", color=INK, ha="left", va="center", fontsize=16)
    ax.text(0, 1.23, "Q", color=INK, ha="center", va="bottom", fontsize=16)
    ax.set_xlim(-1.24, 1.36); ax.set_ylim(-1.36, 1.36); ax.axis("off")
    write("L20-level", fig)


def carriers():
    echo = 0.7                                        # the echo's delay, in fast symbols
    for name, rows, long in (("L20-one-carrier", 1, 1), ("L20-many-carriers", 8, 8)):
        fig, ax = plt.subplots(figsize=(4.8, 3.5))
        for k in range(16 // long):
            for r in range(rows):
                x, y, h = k * long, 8 * r / rows, 8 / rows
                ax.add_patch(Rectangle((x, y), long, h, fc=TINT, ec="none"))
                ax.add_patch(Rectangle((x, y), echo, h, fc=PURPLE, ec="none", alpha=0.75))
                ax.add_patch(Rectangle((x, y), long, h, fc="none", ec=NAVY, lw=1.2))
        ax.set_xlim(-0.2, 16.2); ax.set_ylim(-0.1, 8.1)
        ax.set_xticks([]); ax.set_yticks([])
        ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
        ax.set_xlabel("time", fontsize=17); ax.set_ylabel("frequency", fontsize=17)
        write(name, fig)


def spacing():
    f = np.linspace(-3.6, 3.6, 721)
    fig, ax = plt.subplots(figsize=(4.8, 3.5))
    for k in (-2, -1, 1, 2, 0):
        ax.plot(f, np.sinc(f - k), color=NAVY if k else PURPLE, lw=1.6 if k else 3)
    ax.axhline(0, color=RULE, lw=1.2, zorder=0)
    ax.plot([0, 0], [-0.3, 1.12], color=TEAL, lw=1.8, ls=(0, (6, 4)))
    ax.plot(range(-2, 3), [1] * 5, "o", ms=8, mew=0, color=NAVY); ax.plot(0, 1, "o", ms=11, mew=0, color=PURPLE)
    ax.set_xlim(-3.6, 3.6); ax.set_ylim(-0.32, 1.16); ax.set_xticks([]); ax.set_yticks([])
    ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
    ax.set_xlabel("frequency", fontsize=17)
    write("L20-spacing", fig)


def guard():
    # L20-ofdm-link.grc's numbers: a 64-sample symbol and a 16-sample guard.
    N, CP, ECHO = 64, 16, 8
    fig, ax = plt.subplots(figsize=(10.6, 3.3))

    def row(y, x0, label):
        for k in range(2):
            s = x0 + k * (N + CP)
            ax.add_patch(Rectangle((s, y), CP, 0.66, fc=PURPLE, ec="none", alpha=0.22))
            ax.add_patch(Rectangle((s, y), CP, 0.66, fc="none", ec=PURPLE, lw=1.6))
            ax.add_patch(Rectangle((s + CP, y), N, 0.66, fc=TINT, ec=NAVY, lw=1.6))
            if not x0:        # on the echo row the window's edge crosses a guard
                ax.text(s + CP / 2, y + 0.33, "guard", color=PURPLE, ha="center", va="center", fontsize=14)
            ax.text(s + CP + N / 2, y + 0.33, f"symbol {k + 1}", color=NAVY, ha="center", va="center", fontsize=16)
        ax.text(-3, y + 0.33, label, color=INK, ha="right", va="center", fontsize=16)

    row(1.35, 0, "direct")
    row(0.4, ECHO, "echo")
    # the guard is a copy of the end of its symbol
    ax.plot([N, N, N + CP, N + CP], [2.08, 2.16, 2.16, 2.08], color=PURPLE, lw=1.6)
    ax.add_patch(FancyArrowPatch((N + CP / 2, 2.18), (CP / 2, 2.08), connectionstyle="arc3,rad=0.2",
                                 arrowstyle="-|>", mutation_scale=16, color=PURPLE, lw=1.6))
    ax.text((N + CP) / 2 + 3, 2.78, "copy", color=PURPLE, ha="center", va="bottom", fontsize=16)
    # FFT window over symbol 2 of the direct path
    w0 = N + 2 * CP
    ax.plot([w0, w0, w0 + N, w0 + N], [2.1, -0.02, -0.02, 2.1], color=TEAL, lw=2.2, ls=(0, (6, 4)))
    ax.text(w0 + N / 2, -0.1, "FFT window", color=TEAL, ha="center", va="top", fontsize=16)
    ax.set_xlim(-22, 2 * (N + CP) + ECHO + 1); ax.set_ylim(-0.55, 3.15); ax.axis("off")
    write("L20-guard", fig)


def band():
    """Spectra as a PlutoSDR would show them, simulated."""
    rng = np.random.default_rng(20)

    def ofdm(used, nfft, sym, cp):
        X = np.zeros((sym, nfft), complex)
        X[:, np.array(used) % nfft] = rng.choice([-1, 1], (sym, len(used))) + 1j * rng.choice([-1, 1], (sym, len(used)))
        x = np.fft.ifft(X, axis=1)
        x = np.hstack([x[:, -cp:], x]).ravel()
        return x / np.sqrt(np.mean(abs(x) ** 2))

    def spectrum(x, fs, n=256):
        w = np.blackman(n); k = len(x) // n
        P = np.mean(abs(np.fft.fftshift(np.fft.fft(x[:k * n].reshape(k, n) * w, axis=1), axes=1)) ** 2, axis=0)
        return np.fft.fftshift(np.fft.fftfreq(n, 1 / fs)), 10 * np.log10(P / P.max())

    def noise(x, a):
        return x + a * (rng.normal(size=x.size) + 1j * rng.normal(size=x.size)) / np.sqrt(2)

    def panel(name, f, P, on, xlabel, marks, ticks, low=-30):
        fig, ax = plt.subplots(figsize=(4.8, 3.5))
        ax.plot(f, P, color=NAVY, lw=1.6)
        ax.plot(f, np.where(on, P, np.nan), color=PURPLE, lw=2.4)
        for a, b, y, t in marks:
            ax.annotate("", xy=(a, y), xytext=(b, y), arrowprops=dict(arrowstyle="<->", color=PURPLE, lw=1.8, shrinkA=0, shrinkB=0))
            ax.text((a + b) / 2, y + 1.5, t, color=PURPLE, ha="center", va="bottom", fontsize=16)
        ax.text(0.01, 1.06, "Simulated", transform=ax.transAxes, color=GRAY, ha="left", va="bottom", fontsize=13)
        ax.set_xlim(f[0], f[-1]); ax.set_ylim(low, 14); ax.set_yticks([]); ax.set_xticks(ticks)
        ax.spines["left"].set_visible(False); ax.set_xlabel(xlabel, fontsize=16); ax.tick_params(labelsize=14)
        write(name, fig)

    # 802.11g: 52 of 64 subcarriers, 20 MS/s
    f, P = spectrum(noise(ofdm([k for k in range(-26, 27) if k], 64, 1500, 16), 0.03), 20)
    panel("L20-band-wifi", f, P, abs(f) < 8.6, "MHz from the channel's center", [(-8.3, 8.3, 5, "17 MHz")], [-8, -4, 0, 4, 8])
    # LTE, 10 MHz: 600 subcarriers 15 kHz apart. 2048 points give 30.72 MS/s, shown over 20 MHz
    f, P = spectrum(noise(ofdm([k for k in range(-300, 301) if k], 2048, 120, 144), 0.03), 30.72, 512)
    k = abs(f) <= 10
    panel("L20-band-lte", f[k], P[k], abs(f[k]) < 4.6, "MHz from the carrier's center", [(-4.5, 4.5, 5, "9 MHz")], [-8, -4, 0, 4, 8], -50)
    # an FM station with audio, and HD Radio's shelves 129 to 198 kHz out (Lesson 14), at 1 MS/s
    fs, n = 1000, 400000
    t = np.arange(n) / fs                             # ms
    audio = np.convolve(rng.normal(size=n), np.hanning(160), "same"); audio /= np.abs(audio).max()
    fm = np.exp(2j * np.pi * np.cumsum(75 * audio) / fs)
    sub = [k for k in range(-545, 546) if 356 <= abs(k)]
    hd = ofdm(sub, 2752, 130, 129)[:n] * 0.12         # 1000 / 2752 = 0.363 kHz apart
    m = min(n, hd.size)
    f, P = spectrum(noise(fm[:m] + hd[:m], 0.025), fs, 512)
    k = abs(f) <= 320
    panel("L20-band-hd", f[k], P[k], (abs(f[k]) > 131) & (abs(f[k]) < 197), "kHz from the station",
          [(-198, -129, -16, "69 kHz"), (129, 198, -16, "69 kHz")], [-200, 0, 200], -52)


def lab_job():
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(11.0, 5.4))
    ax.set_xlim(0, 15.4); ax.set_ylim(0.2, 7.8); ax.axis("off")
    arrow = dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=PURPLE, lw=2.4, shrinkA=0, shrinkB=0)

    def box(x, y, w, s, col, **kw):
        ax.add_patch(FancyBboxPatch((x, y), w, 2.0, boxstyle="round,pad=0,rounding_size=0.25", fc=kw.get("fc", TINT), ec=col, lw=2.2, ls=kw.get("ls", "-")))
        ax.text(x + w / 2, y + 1.0, s, ha="center", va="center", color=kw.get("tc", INK), fontsize=22, linespacing=1.25)
    box(0.2, 5.4, 4.2, "OFDM\ntransmitter", NAVY)
    box(5.6, 5.4, 4.2, "simulated\nchannel", GRAY, fc="white", ls=(0, (4, 3)), tc=GRAY)
    box(11.0, 5.4, 4.2, "OFDM\nreceiver", NAVY)
    box(0.2, 1.6, 4.2, "PlutoSDR\nTX", PURPLE)
    box(11.0, 1.6, 4.2, "PlutoSDR\nRX", PURPLE)
    ax.annotate("", xy=(2.3, 3.64), xytext=(2.3, 5.4), arrowprops=arrow)
    ax.annotate("", xy=(13.1, 5.36), xytext=(13.1, 3.6), arrowprops=arrow)
    ax.plot([4.4, 11.0], [2.6, 2.6], color=PURPLE, lw=5, solid_capstyle="butt")
    ax.text(7.7, 2.95, "cable, 915 MHz", ha="center", va="bottom", color=INK, fontsize=21)
    write("L20-lab-job", fig)


if __name__ == "__main__":
    level(); carriers(); spacing(); guard(); band(); lab_job()
