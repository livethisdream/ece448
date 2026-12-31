#!/usr/bin/env python3
"""L13 figures (DTMF).

  L13-keypad       : the 4 x 4 DTMF keypad with its row and column frequencies,
                     and the '5' key's row and column picked out.
  L13-tone, L13-gap, L13-twist : what a sender holds to: a tone of 40 ms or
                     longer, a gap of 20 ms or longer, and a column tone that
                     may arrive weaker than the row tone.
  L13-capture      : the spectrogram of book/extras/grc/L13-capture.wav, the
                     synthetic capture that L13-dtmf-capture.grc writes, with
                     each digit labeled. It is labeled "Simulated" on the figure.
  L13-filter-bank  : eight band-pass filters with the two tones of a '5', and
                     the energy each filter passes. The filter shapes are drawn,
                     not measured.
  L13-goertzel-time, L13-goertzel-freq : one block of N = 205 samples inside a
                     40 ms tone, and the response of the 697 Hz bin near its
                     peak, with its nulls 39 Hz either side.
  L13-goertzel     : the response of the four row bins of a Goertzel decoder with
                     N = 205 at 8 kHz, with the four row tones marked; the 697
                     Hz bin and what it passes of the 770 Hz tone are picked
                     out, and the other bins show their main lobes only.
  L13-decision     : the share of one block's energy in each Goertzel bin, from
                     the first '5' of L13-capture.wav.
  L13-lab-job      : Assignment 13's job: a Dial button starts the cadet's own
                     transmitter, in purple, and the number goes through the
                     PlutoSDR, a cable, and the class receiver to the Digits
                     label.

Color, the same in every figure: purple is the row tone, teal is the column
tone, and navy is the signal or anything else measured.

The GNU Radio screenshots (L13-grc-*.png, L13-keypad-run.png, L13-rx-*.png,
L13-snr-*.png, L13-lock-opens.png) are not generated here: they are GNU Radio's
own windows under Xvfb (see CLAUDE.md, "Flowgraphs") at twice the usual pixel
density (GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running flowgraph), in GNU
Radio's own colors. In L13-grc-rx, L13-grc-keypad, and L13-grc-nfm the blocks
are moved closer together, and the variables, the four column bins, and some
sinks are left out. L13-rx-bins is L13-dtmf-rx.grc with its spectrum hidden, and
L13-snr-20, -1, and -0 are L13-dtmf-link.grc at three SNRs, with the other
controls hidden, so the type reads from the back of a room. L13-dial-sim is
Assignment 13's finished flowgraph (private), run with a software stand-in for
the PlutoSDR and labeled SIMULATED, with its two spectra and waterfall hidden.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l13_figures.py
"""

from __future__ import annotations

import io
import re
import wave
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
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

ROWS = (697, 770, 852, 941)
COLS = (1209, 1336, 1477, 1633)
KEYS = ("123A", "456B", "789C", "*0#D")
FS, N = 8000, 205


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06, dpi=150)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    s = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r"(\d+\.\d)\d+", r"\1", m.group(1)) + '"', s)
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def span(ax, x0, x1, y, text, col=BLUE, dy=0.0, va="bottom", fs=15):
    """A double-headed arrow between two x positions, with its length over it."""
    ax.annotate("", xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="<->", color=col, lw=1.6, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + dy, text, ha="center", va=va, color=col, fontsize=fs)


def keypad():
    fig, ax = plt.subplots(figsize=(6.0, 5.0))
    ax.set_xlim(-1.75, 4.15)
    ax.set_ylim(-0.1, 5.3)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((-0.05, 2.03), 4.1, 0.94, boxstyle="round,pad=0,rounding_size=0.14", fc="none", ec=PURPLE, lw=2.2))
    ax.add_patch(FancyBboxPatch((1.03, -0.05), 0.94, 4.1, boxstyle="round,pad=0,rounding_size=0.14", fc="none", ec=TEAL, lw=2.2))
    for c, f in enumerate(COLS):
        ax.text(c + 0.5, 4.4, f"{f}", ha="center", va="center", color=TEAL if c == 1 else GRAY, fontsize=17,
                fontweight="bold" if c == 1 else "normal")
    for r, f in enumerate(ROWS):
        y = 3.5 - r
        ax.text(-0.25, y, f"{f}", ha="right", va="center", color=PURPLE if r == 1 else GRAY, fontsize=17,
                fontweight="bold" if r == 1 else "normal")
        for c in range(4):
            on, extra = (r, c) == (1, 1), c == 3
            ax.add_patch(FancyBboxPatch((c + 0.13, y - 0.37), 0.74, 0.74, boxstyle="round,pad=0,rounding_size=0.1",
                                        fc=TINT if on else "none", ec=GRAY if extra else NAVY,
                                        lw=2.4 if on else 1.2, ls=(0, (3, 2)) if extra else "-"))
            ax.text(c + 0.5, y, KEYS[r][c], ha="center", va="center", fontsize=20,
                    fontweight="bold" if on else "normal", color=GRAY if extra else INK)
    ax.text(2.0, 5.0, "column tones (Hz)", ha="center", va="center", color=INK, fontsize=16)
    ax.text(-1.55, 2.0, "row tones (Hz)", ha="center", va="center", color=INK, fontsize=16, rotation=90)
    write("L13-keypad", fig)


def bare(w=4.4, h=2.7):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axis("off")
    return fig, ax


def bursts(ax, edges, hi=0.35):
    """Keyed two-tone bursts (a '5'), in ms."""
    t = np.arange(edges[0][0], edges[-1][1], 1 / 24)
    x = 0.5 * np.sin(2 * np.pi * 0.770 * t) + hi * np.sin(2 * np.pi * 1.336 * t)
    on = np.zeros(t.size, bool)
    for a, b in edges:
        on |= (t >= a) & (t < b)
    ax.plot(t, np.where(on, x, 0), color=NAVY, lw=1.1)


def timing():
    fig, ax = bare()
    bursts(ax, [(0, 50), (100, 150)])
    span(ax, 0, 50, 1.05, "40 ms or longer", BLUE, 0.08)
    ax.set_xlim(-6, 156); ax.set_ylim(-1.0, 1.6)
    write("L13-tone", fig)
    fig, ax = bare()
    bursts(ax, [(0, 50), (100, 150)])
    span(ax, 50, 100, 1.05, "20 ms or longer", BLUE, 0.08)
    ax.set_xlim(-6, 156); ax.set_ylim(-1.0, 1.6)
    write("L13-gap", fig)
    fig, ax = bare()
    ax.plot([400, 1700], [0, 0], color=GRAY, lw=1.4)
    for f, h, col, lab in ((770, 1.0, PURPLE, "row"), (1336, 0.72, TEAL, "column")):
        ax.plot([f, f], [0, h], color=col, lw=5, solid_capstyle="butt")
        ax.text(f, -0.09, f"{lab} tone", ha="center", va="top", color=col, fontsize=15)
    ax.plot([770, 1560], [1.0, 1.0], color=GRAY, lw=1, ls=(0, (4, 3)))
    ax.annotate("", xy=(1500, 0.72), xytext=(1500, 1.0), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.6, shrinkA=0, shrinkB=0))
    ax.plot([1336, 1560], [0.72, 0.72], color=GRAY, lw=1, ls=(0, (4, 3)))
    ax.text(1450, 1.06, "twist", ha="center", va="bottom", color=BLUE, fontsize=15)
    ax.set_xlim(400, 1750); ax.set_ylim(-0.32, 1.3)
    write("L13-twist", fig)


def read_wav():
    with wave.open(str(ROOT / "book/extras/grc/L13-capture.wav")) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768


def capture():
    x = read_wav()
    nfft, hop = 256, 32
    win = np.hanning(nfft)
    frames = np.array([x[i:i + nfft] * win for i in range(0, len(x) - nfft, hop)])
    s = 20 * np.log10(np.abs(np.fft.rfft(frames, axis=1)) + 1e-6)
    t = (np.arange(len(frames)) * hop + nfft / 2) / FS
    fr = np.fft.rfftfreq(nfft, 1 / FS)
    vmax = s.max()
    keep_t, keep_f = t <= 1.0, (fr >= 560) & (fr <= 1720)
    t, fr, s = t[keep_t], fr[keep_f], s[keep_t][:, keep_f]
    fig, ax = plt.subplots(figsize=(12.0, 3.5))
    # rasterized: a vector mesh of every time-frequency cell is several megabytes
    ax.pcolormesh(t, fr, s.T, shading="auto", cmap="Blues", vmin=vmax - 50, vmax=vmax, rasterized=True)
    ax.set_ylim(560, 1720)
    ax.set_xlim(0.016, 1.0)
    ax.set_xlabel("time (s)", fontsize=16)
    ax.set_ylabel("frequency (Hz)", fontsize=16)
    ax.tick_params(labelsize=15)
    for k, d in enumerate("7195550148"):
        ax.text(0.025 + 0.1 * k, 1.05, d, ha="center", va="center", color=INK, fontsize=21, fontweight="bold",
                transform=ax.get_xaxis_transform())
    for lo, hi, col, lab in ((ROWS[0], ROWS[-1], PURPLE, "row tones"), (COLS[0], COLS[-1], TEAL, "column tones")):
        ax.plot([1.012, 1.012], [lo - 25, hi + 25], color=col, lw=5, clip_on=False, solid_capstyle="butt")
        ax.text(1.022, (lo + hi) / 2, lab, ha="left", va="center", color=col, fontsize=16)
    ax.text(0.99, 612, "Simulated capture", ha="right", va="center", color="#40506a", fontsize=14, style="italic")
    write("L13-capture", fig)


def filter_bank():
    f = np.linspace(600, 1730, 2400)
    tones = ROWS + COLS
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.4, 5.0), gridspec_kw=dict(hspace=0.62))
    shape = lambda f, fk: 1 / (1 + ((f - fk) / 17) ** 4)
    for fk in tones:
        on = PURPLE if fk == 770 else TEAL if fk == 1336 else NAVY
        a.plot(f, shape(f, fk), color=on, lw=2.4 if on != NAVY else 1.5)
    for fk, col in ((770, PURPLE), (1336, TEAL)):
        a.plot([fk, fk], [0, 1.2], color=col, lw=2, ls=(0, (3, 2)))
        a.text(fk + (12 if fk == 770 else 0), 1.24, f"{fk} Hz", ha="center", va="bottom", color=col, fontsize=15)
    a.set_title("eight band-pass filters", fontsize=16, color=INK, pad=32)
    a.set_ylim(0, 1.2); a.set_yticks([]); a.set_xlim(620, 1710)
    a.set_xticks([800, 1200, 1600]); a.set_xlabel("frequency (Hz)", fontsize=14, labelpad=1)
    a.spines["left"].set_visible(False)
    e = [sum(shape(t, fk) ** 2 for t in (770, 1336)) for fk in tones]
    x = np.array([0, 1, 2, 3, 4.6, 5.6, 6.6, 7.6])
    b.bar(x, np.maximum(e, 0.02), 0.62, color=[PURPLE if k == 1 else TEAL if k == 5 else RULE for k in range(8)])
    b.set_xticks(x, [str(t) for t in tones], fontsize=13)
    b.set_yticks([]); b.set_ylim(0, 1.05); b.spines["left"].set_visible(False)
    b.set_title("energy out of each filter", fontsize=16, color=INK, pad=8)
    write("L13-filter-bank", fig)


def bin_db(f, fk):
    d = np.pi * (np.asarray(f, float) - fk) / FS
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(np.abs(d) < 1e-12, 1, np.abs(np.sin(N * d) / (N * np.sin(d))))
    return 20 * np.log10(np.maximum(h, 1e-4))


def goertzel_panels():
    fig, ax = bare(4.4, 3.0)
    T = 1000 * N / FS
    ax.add_patch(Rectangle((7, -0.95), T, 1.9, fc=TINT, ec=BLUE, lw=1.6))
    bursts(ax, [(0, 40)])
    span(ax, 7, 7 + T, 1.12, "one block", BLUE, 0.07)
    span(ax, 0, 40, -1.2, "40 ms tone", GRAY, -0.1, va="top")
    ax.set_xlim(-2, 42); ax.set_ylim(-1.75, 1.65)
    write("L13-goertzel-time", fig)
    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    f = np.linspace(640, 754, 900)
    ax.plot(f, 10 ** (bin_db(f, 697) / 20), color=PURPLE, lw=2.6)
    ax.plot([697, 697], [0, 1.02], color=GRAY, lw=1, ls=(0, (4, 3)))
    span(ax, 697, 697 + FS / N, 0.1, "39 Hz", BLUE, 0.03)
    ax.set_ylim(0, 1.12); ax.set_xlim(640, 754); ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks([697 - FS / N, 697, 697 + FS / N], ["658", "697", "736"], fontsize=15)
    ax.set_xlabel("frequency (Hz)", fontsize=15)
    write("L13-goertzel-freq", fig)


def goertzel():
    f = np.linspace(620, 1010, 2000)
    fig, ax = plt.subplots(figsize=(12.0, 3.9))
    for fk in ROWS:
        ax.plot([fk, fk], [-46, 0], color=GRAY, lw=1.1, ls=(0, (4, 3)))
        ax.text(fk, 1.5, f"{fk} Hz", ha="center", va="bottom", color=PURPLE if fk == 697 else INK, fontsize=17)
    for fk in ROWS[::-1]:
        on = fk == 697
        g = f if on else f[np.abs(f - fk) < FS / N]       # the other bins: the main lobe only
        ax.plot(g, bin_db(g, fk), color=PURPLE if on else NAVY, lw=3.0 if on else 1.8)
    y = float(bin_db(770, 697))
    ax.plot([770], [y], "o", color=PURPLE, ms=10)
    ax.text(753.5, -33, f"{abs(y):.0f} dB\ndown", color=PURPLE, fontsize=16, ha="center", va="center")
    span(ax, 697, 770, -6, "73 Hz", BLUE, 0.6, fs=16)
    ax.set_xlim(620, 1010); ax.set_ylim(-46, 0.5)
    ax.set_yticks([-40, -20, 0], ["−40", "−20", "0"])
    ax.tick_params(labelsize=15)
    ax.set_xlabel("frequency (Hz)", fontsize=16)
    ax.set_ylabel("response (dB)", fontsize=16)
    write("L13-goertzel", fig)
    worst = max(float(bin_db(b, a)) for a in ROWS for b in ROWS if a != b)
    print(f"  worst neighboring row tone: {worst:.1f} dB; 770 Hz in the 697 Hz bin: {y:.1f} dB")


def decision():
    """One block of the DTMF Decoder, 205 samples, inside the first '5'."""
    x = read_wav()[2400 + 100:][:N]             # the fourth digit starts at 0.3 s
    p = []
    for fk in ROWS + COLS:
        k = np.exp(-2j * np.pi * fk * np.arange(N) / FS)
        p.append(abs(np.dot(x, k)) ** 2 * 2 / (N * np.dot(x, x)))
    r, c = int(np.argmax(p[:4])), 4 + int(np.argmax(p[4:]))
    print("  shares:", " ".join(f"{v:.3f}" for v in p), f"twist {10 * np.log10(p[c] / p[r]):.1f} dB")
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    pos = np.array([0, 1, 2, 3, 4.6, 5.6, 6.6, 7.6])
    ax.bar(pos, np.maximum(p, 0.004), 0.66, color=[PURPLE if k == r else TEAL if k == c else GRAY for k in range(8)])
    for k, col, x0, x1 in ((r, PURPLE, -0.5, 3.5), (c, TEAL, 4.1, 8.1)):
        ax.text(pos[k], p[k] + 0.012, f"{100 * p[k]:.0f}%", ha="center", va="bottom", color=col, fontsize=18, fontweight="bold")
        ax.plot([x0, x1], [p[k] / 4] * 2, color=col, lw=1.6, ls=(0, (4, 3)))
        ax.text(x1, p[k] / 4 + 0.01, "6 dB below", ha="right", va="bottom", color=col, fontsize=14)
    ax.set_xticks(pos, [str(f) for f in ROWS + COLS], fontsize=13)
    ax.set_xlabel("bin (Hz)", fontsize=15)
    ax.set_ylabel("share of the block's energy", fontsize=15)
    ax.set_yticks([0, 0.2, 0.4, 0.6], ["0", "20%", "40%", "60%"])
    ax.set_ylim(0, 0.8); ax.set_xlim(-0.6, 8.2)
    ax.text(1.5, 0.78, "rows", ha="center", va="center", color=INK, fontsize=15)
    ax.text(6.1, 0.78, "columns", ha="center", va="center", color=INK, fontsize=15)
    write("L13-decision", fig)


def lab_job():
    fig, ax = plt.subplots(figsize=(11.0, 5.4))
    ax.set_xlim(0, 15.4); ax.set_ylim(0.2, 7.8); ax.axis("off")
    arrow = dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0)
    for x, y, s, col in ((0.2, 5.2, "a number\nand Dial", NAVY), (5.6, 5.2, "your\ntransmitter", PURPLE),
                         (11.0, 5.2, "PlutoSDR\nTX", NAVY), (11.0, 0.8, "PlutoSDR\nRX", NAVY),
                         (5.6, 0.8, "class\nreceiver", NAVY), (0.2, 0.8, "Digits label", NAVY)):
        ax.add_patch(FancyBboxPatch((x, y), 4.2, 2.0, boxstyle="round,pad=0,rounding_size=0.25", fc=TINT, ec=col, lw=2.2))
        ax.text(x + 2.1, y + 1.0, s, ha="center", va="center", color=INK, fontsize=22, linespacing=1.25)
    for a, b in (((4.4, 6.2), (5.56, 6.2)), ((9.8, 6.2), (10.96, 6.2)), ((11.0, 1.8), (9.84, 1.8)), ((5.6, 1.8), (4.44, 1.8))):
        ax.annotate("", xy=b, xytext=a, arrowprops=arrow)
    ax.annotate("", xy=(2.3, 5.16), xytext=(2.3, 2.8), arrowprops={**arrow, "ls": (0, (4, 3))})
    ax.text(2.6, 4.0, "the same?", ha="left", va="center", color=INK, fontsize=21)
    ax.plot([13.1, 13.1], [2.8, 5.2], color=INK, lw=5, solid_capstyle="butt")
    ax.text(12.8, 4.0, "cable, 915 MHz", ha="right", va="center", color=INK, fontsize=21)
    write("L13-lab-job", fig)


if __name__ == "__main__":
    keypad()
    timing()
    capture()
    filter_bank()
    goertzel_panels()
    goertzel()
    decision()
    lab_job()
