#!/usr/bin/env python3
"""L14 figures (HD Radio).

  L14-hybrid      : where a hybrid HD Radio station puts its signals: the analog
                    FM host around the channel center, and the two primary main
                    OFDM sidebands from subcarrier 356 to 546 on each side,
                    129,361 to 198,402 Hz, with their ten frequency partitions.
                    A layout of NRSC-5 (SY_IDD_1011s, Table 5-1), not a
                    measurement, so the levels are schematic and the axis
                    carries none. The dashed teal boxes are the up to four
                    partitions an extended hybrid station adds, 280 to 355.
  L14-subcarriers : the upper sideband's 191 subcarriers, and its first
                    partition enlarged: a reference, 18 data subcarriers, and
                    the next partition's reference.
  L14-symbol      : how the transmitter builds one symbol: a list of QPSK
                    points, an inverse FFT, and the end of the symbol copied in
                    front. The prefix is to scale (224 of 4320 samples); the
                    wave is the real part of seven subcarriers, few enough to
                    see, not HD Radio's 191.
  L14-prefix      : how the cyclic prefix match finds a symbol: the stream, the
                    same stream fft_len samples later, and the cp_len samples
                    where the prefix lines up with the end of its own symbol.
                    Drawn to scale for fft_len 4096 and cp_len 224.
  L14-channel     : the channel's phase across one partition, the two reference
                    measurements, and the straight line between them. Schematic.
  L14-partition   : the same as L14-channel, with the partition's subcarriers above it, for the
                    reading text.
  L14-lab-job     : the assignment page's one figure: one subcarrier (purple) from the
                    station, through the class flowgraph and the cadet's blocks (teal), to
                    an empty plot. Schematic, and it shows no result.

Color, the same in every figure: navy and blue are the station's own signal;
purple is what the slide points at (the digital sidebands, the reference
subcarriers, the match); teal is the second thing to tell apart (the extended
partitions, the cyclic prefix, the line between the references).

The GNU Radio screenshots are taken from the real flowgraphs in
book/extras/grc/ running under Xvfb (see CLAUDE.md, "Flowgraphs"); this script
only crops them, stamps "Simulated: L14 test file" on every one that shows the
test file, and reduces them to a palette so they stay small.

For the slides, slide_shots() takes these from DIR, at twice the usual pixel
density (QT_SCALE_FACTOR=2 for a running flowgraph, GDK_SCALE=2 for GRC):

    o_scan.png   L14-hd-find.grc, 620x580, its controls and meters hidden
    o_zoom.png   the same, 620x330, spectrum only, zoomed on the upper shelf
    o_n0.png     560x300, spectrum only; o_n1.png, on a file with noise_amp 0.15
    cv/NAME.png  GRC with the blocks one slide is about moved together and the
                 rest moved out of the picture: branch (L14-hd-test-tx), meter, switch (L14-hd-find), demod (L14-hd-demod), and rx
                 (L14-hd-rx, with gr-hdradio's block files on GRC_BLOCKS_PATH)

The full-window shots in the reading text come from shots() and demod_shots():

    grcc -o DIR book/extras/grc/L14-hd-test-tx.grc book/extras/grc/L14-hd-find.grc
    (cd DIR && python3.12 L14_hd_test_tx.py)               # writes L14-hd-test.sigmf-data and .sigmf-meta
    (cd DIR && xvfb-run python3.12 scripts/grc/grc_shot.py --size 1060x1000 L14_hd_find.py find.png 12)
    # find_noise.png: the same, on a test file written with noise_amp = 0.15
    scripts/grc/grc_canvas.sh book/extras/grc/L14-hd-find.grc DIR/canvas_find.png 1800x1100
    scripts/grc/grc_canvas.sh book/extras/grc/L14-hd-test-tx.grc DIR/canvas_tx.png 1800x1000

The demodulation figures come from L14-hd-demod.grc and L14-hd-rx.grc. Their
recording is nrsc5's sample capture of KUT 90.5 (support/sample.xz in the nrsc5
repository, unpacked as sample), a real station, so only the runs on the test
file or with added noise carry a stamp. Take the GUI shots at twice the size:

    grcc -o DIR book/extras/grc/L14-hd-demod.grc     # set iq_file per run
    QT_SCALE_FACTOR=2 xvfb-run -s "-screen 0 3800x2200x24" python3.12 \\
        scripts/grc/grc_shot.py --size 1800x980 L14_hd_demod.py demod_kut.png 10
    # demod_n015.png and demod_n025.png: the same with noise_amp=0.015 and 0.025
    # demod_nofilter.png: the same with the FFT Filter's taps set to [1.0]
    scripts/grc/grc_canvas.sh book/extras/grc/L14-hd-demod.grc DIR/canvas_demod.png 1880x1260
    scripts/grc/grc_canvas.sh book/extras/grc/L14-hd-rx.grc DIR/canvas_rx.png 2060x1100

The retired deck keeps its own older copies in book/extras/slides; this script
does not write there.

    python3 scripts/graphics/l14_figures.py [DIR]
"""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUTS = SHOTS = (ROOT / "book/extras/viz/img",)
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
STAMP, STAMP_BG = NAVY, "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14, "text.color": INK,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})

# As in l11_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

DF = 1488375 / 4096          # OFDM subcarrier spacing, Hz


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = apply_font_stack(buf.getvalue()[buf.getvalue().index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    for out in OUTS:
        (out / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def hybrid():
    fig, ax = plt.subplots(figsize=(11.6, 3.0))
    xs = np.linspace(-128, 128, 401)
    ax.fill_between(xs, 0.95 * np.exp(-(xs / 42) ** 2), color=NAVY, alpha=0.85, lw=0)
    ax.text(0, 0.33, "analog FM\nhost", ha="center", va="center", color="white", fontsize=14, fontweight="bold")
    lo, hi, ex = 356 * DF / 1e3, 546 * DF / 1e3, 280 * DF / 1e3
    for sgn in (1, -1):
        a, b = sorted((sgn * lo, sgn * hi))
        ax.add_patch(Rectangle((a, 0), b - a, 0.24, color=PURPLE, alpha=0.75, lw=0))
        for p in range(1, 10):   # ten frequency partitions of 19 subcarriers
            x = sgn * (356 + 19 * p) * DF / 1e3
            ax.plot([x, x], [0, 0.24], color="white", lw=0.9)
        ax.text((a + b) / 2, 0.29, "digital sideband\n10 partitions, 69 kHz", ha="center", va="bottom", color=PURPLE, fontsize=14)
        c, d = sorted((sgn * ex, sgn * (lo - 1)))
        ax.add_patch(Rectangle((c, 0), d - c, 0.24, fill=False, ec=TEAL, lw=1.8, ls=(0, (4, 3))))
    ax.annotate("extended hybrid\nadds these", xy=(ex + 12, 0.25), xytext=(88, 0.62), ha="center", va="bottom", color=TEAL,
                fontsize=14, arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.3))
    ax.set_xlim(-215, 215); ax.set_ylim(0, 1.0); ax.set_yticks([])
    t = [-198.4, -129.4, 0, 129.4, 198.4]
    ax.set_xticks(t); ax.set_xticklabels([str(v).replace("-", "\u2212") for v in t])
    ax.set_xlabel("frequency from the channel center (kHz)")
    write("L14-hybrid", fig)


def subcarriers():
    fig, (top, bot) = plt.subplots(2, 1, figsize=(6.2, 4.7), gridspec_kw={"height_ratios": [1, 1.15], "hspace": 0.75})
    for ax, ks in ((top, range(356, 547)), (bot, range(356, 376))):
        for k in ks:
            ref = (k - 356) % 19 == 0
            w = (2.4, 0.9) if ax is top else (5, 3.4)
            ax.plot([k, k], [0, 1.0 if ref else 0.62], color=PURPLE if ref else BLUE, lw=w[0] if ref else w[1],
                    alpha=1 if ref or ax is bot else 0.75, solid_capstyle="butt")
        ax.set_yticks([]); ax.set_ylim(0, 1.05); ax.patch.set_visible(False)
    top.set_xlim(350, 552); bot.set_xlim(355.2, 375.8)
    top.set_xticks([356, 451, 546]); top.set_xticklabels(["356\n129.4 kHz", "451", "546\n198.4 kHz"])
    top.set_title("the upper sideband", loc="left", fontsize=14, color=INK, pad=8)
    bot.set_xticks([356, 360, 365, 370, 375]); bot.set_xlabel("subcarrier")
    bot.text(365.5, 0.7, "18 data", ha="center", va="bottom", color=BLUE, fontsize=15)
    bot.text(356.4, 1.05, "reference", ha="left", va="bottom", color=PURPLE, fontsize=15)
    bot.text(374.6, 1.05, "next reference", ha="right", va="bottom", color=PURPLE, fontsize=15)
    from matplotlib.patches import ConnectionPatch
    for xa, xb in ((355, 355.2), (376, 375.8)):   # the partition the lower plot enlarges
        fig.add_artist(ConnectionPatch((xa, 0), (xb, 1.3), "data", "data", axesA=top, axesB=bot, color=GRAY, lw=1, annotation_clip=False))
    write("L14-subcarriers", fig)


def symbol():
    N, CP = 4096, 224
    rng = np.random.default_rng(3)
    ks = np.arange(4, 11)
    pts = (rng.choice([-1, 1], ks.size) + 1j * rng.choice([-1, 1], ks.size)) / 2 ** 0.5
    t = np.arange(N)
    x = sum(p * np.exp(2j * np.pi * k * t / N) for p, k in zip(pts, ks)).real
    x = np.concatenate([x[-CP:], x]) / abs(x).max()
    fig = plt.figure(figsize=(11.6, 2.5))
    ax = fig.add_axes([0, 0.08, 0.17, 0.8]); ax.axis("off"); ax.set_xlim(0, 4); ax.set_ylim(-0.4, 5)
    for r in range(5):     # the list: one QPSK point a subcarrier
        y = 4.4 - r * 1.05
        if r == 3:
            ax.text(1.1, y, "\u22ee", ha="center", va="center", fontsize=16, color=INK); ax.text(3.0, y, "\u22ee", ha="center", va="center", fontsize=16, color=INK); continue
        ax.text(1.1, y, ("356", "357", "358", "", "546")[r], ha="center", va="center", fontsize=14, color=INK)
        ax.plot([2.55, 3.45], [y, y], color=RULE, lw=1); ax.plot([3, 3], [y - 0.42, y + 0.42], color=RULE, lw=1)
        i, q = ((1, 1), (-1, 1), (1, -1), (0, 0), (-1, -1))[r]
        ax.plot(3 + 0.28 * i, y + 0.26 * q, "o", color=PURPLE, ms=7)
    ax = fig.add_axes([0.19, 0.08, 0.17, 0.8]); ax.axis("off"); ax.set_xlim(0, 4); ax.set_ylim(-0.4, 5)
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((0.95, 1.3), 2.1, 2.1, boxstyle="round,pad=0,rounding_size=0.2", fc=TINT, ec=NAVY, lw=1.5))
    ax.text(2, 2.35, "inverse\nFFT", ha="center", va="center", fontsize=14, color=NAVY)
    for a, b in ((0.05, 0.85), (3.15, 3.95)):
        ax.annotate("", xy=(b, 2.35), xytext=(a, 2.35), arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.6))
    ax = fig.add_axes([0.38, 0.08, 0.62, 0.8]); ax.axis("off"); ax.set_xlim(-CP - 20, N + 20); ax.set_ylim(-1.45, 2.6)
    n = np.arange(-CP, N)
    ax.axvspan(-CP, 0, ymin=0.08, ymax=0.62, color=TEAL, alpha=0.18, lw=0); ax.axvspan(N - CP, N, ymin=0.08, ymax=0.62, color=TEAL, alpha=0.18, lw=0)
    ax.plot(n[CP:], x[CP:], color=NAVY, lw=2); ax.plot(n[:CP + 1], x[:CP + 1], color=TEAL, lw=3); ax.plot(n[-CP:], x[-CP:], color=TEAL, lw=3)
    ax.annotate("", xy=(-CP / 2, 1.12), xytext=(N - CP / 2, 1.12), arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.6, connectionstyle="arc3,rad=0.1"))
    ax.text(N / 2, 1.95, "copy the last 224 samples in front: the cyclic prefix", ha="center", va="bottom", color=TEAL, fontsize=14)
    ax.text(N / 2, -1.45, "one symbol: 4096 samples", ha="center", va="bottom", color=NAVY, fontsize=14)
    write("L14-symbol", fig)


def prefix():
    N, CP = 4096, 224
    S = N + CP
    fig, axes = plt.subplots(2, 1, figsize=(4.5, 3.2), sharex=True, gridspec_kw={"hspace": 0.6})
    s0 = 500
    for ax, shift in zip(axes, (0, N)):
        for k in range(-1, 3):
            a = s0 + k * S - shift
            ax.add_patch(Rectangle((a, 0), S, 1, facecolor=TINT, edgecolor=NAVY, lw=1))
            ax.add_patch(Rectangle((a, 0), CP, 1, facecolor=TEAL, alpha=0.85, lw=0))
            ax.add_patch(Rectangle((a + N, 0), CP, 1, facecolor=TEAL, alpha=0.4, lw=0))
        ax.add_patch(Rectangle((s0 - 60, -0.12), CP + 120, 1.24, fill=False, ec=PURPLE, lw=2.4, clip_on=False, zorder=5))
        ax.set_ylim(-0.15, 1.15); ax.set_yticks([]); ax.set_xlim(0, s0 + S + 400)
    axes[0].text(s0 + CP + 150, 0.5, "prefix", ha="left", va="center", color=TEAL, fontsize=14)
    axes[0].text(s0 + N - 80, 0.5, "its source", ha="right", va="center", color=TEAL, fontsize=14)
    axes[0].set_title("the stream", loc="left", fontsize=14, color=NAVY)
    axes[1].set_title("4096 samples later", loc="left", fontsize=14, color=NAVY)
    axes[1].text(s0 + 2 * CP + 110, 0.5, "these two match", ha="left", va="center", color=PURPLE, fontsize=14)
    axes[1].set_xlabel("sample"); axes[1].set_xticks([0, 2000, 4000])
    write("L14-prefix", fig)


# schematic channel phase: it changes slowly across a partition, so the
# straight line between the two references stays close to it
def phase(k):
    return 0.6 * (k - 356) / 19 + 0.06 * math.sin(math.pi * (k - 356) / 19)


def channel_axes(ax, fs, big):
    fine = [356 + i / 10 for i in range(191)]
    a, b = phase(356), phase(375)
    ax.plot(fine, [phase(k) for k in fine], color=GRAY, lw=1.6 * big, label="channel's phase")
    ax.plot([356, 375], [a, b], color=TEAL, lw=2 * big, ls="--", label="line between references")
    for k in range(357, 375):
        ax.plot(k, a + (b - a) * (k - 356) / 19, "o", color=BLUE, ms=3.4 * big)
    ax.plot([356, 375], [a, b], "o", color=PURPLE, ms=8 * big)
    ax.set_yticks([]); ax.set_ylabel("phase", color=GRAY); ax.set_xlabel("subcarrier"); ax.set_xticks([356, 360, 365, 370, 375])
    ax.legend(loc="upper left", fontsize=fs, frameon=False, borderpad=0, handlelength=1.6)


def channel():
    fig, ax = plt.subplots(figsize=(4.4, 3.2))
    channel_axes(ax, 14, 1.3)
    ax.set_xticks([356, 375]); ax.set_ylim(-0.2, 1.12)
    ax.text(356, -0.12, "reference", ha="left", va="center", color=PURPLE, fontsize=14)
    ax.text(375, 0.73, "reference", ha="right", va="center", color=PURPLE, fontsize=14)
    write("L14-channel", fig)


def partition():
    fig, (top, bot) = plt.subplots(2, 1, figsize=(8.4, 3.8), sharex=True, gridspec_kw={"height_ratios": [1, 1.5]})
    for k in range(356, 376):
        ref = k in (356, 375)
        top.plot([k, k], [0, 1.0 if ref else 0.6], color=PURPLE if ref else BLUE, lw=3 if ref else 2)
    for k in (356, 375):
        top.text(k, 1.08, "reference", ha="center", va="bottom", color=PURPLE, fontsize=13)
    top.text(365.5, 0.72, "18 data subcarriers", ha="center", va="bottom", color=BLUE, fontsize=13)
    top.set_ylim(0, 1.45); top.set_yticks([])
    channel_axes(bot, 13, 1)
    write("L14-partition", fig)


def lab_job():
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(8.6, 7.0))
    ax.set_xlim(0, 11.4); ax.set_ylim(0, 9.3); ax.set_aspect("equal"); ax.axis("off")

    def box(y, s, col):
        ax.add_patch(FancyBboxPatch((7.0, y), 4.2, 2.0, boxstyle="round,pad=0,rounding_size=0.25", fc=TINT, ec=col, lw=2.2))
        ax.text(9.1, y + 1.0, s, ha="center", va="center_baseline", color=INK, fontsize=22, linespacing=1.25)
    xs = np.linspace(-1.25, 1.25, 201)
    ax.fill_between(2.6 + xs, 5.6, 5.6 + 2.6 * np.exp(-(xs / 0.55) ** 2), color=NAVY, alpha=0.85, lw=0)
    for c in (0.65, 4.55):
        ax.add_patch(Rectangle((c - 0.55, 5.6), 1.1, 0.9, color=BLUE, alpha=0.35, lw=0))
    ax.plot([0.1, 5.1], [5.6, 5.6], color=GRAY, lw=1.5)
    ax.plot([4.7, 4.7], [5.6, 6.5], color=PURPLE, lw=5, solid_capstyle="butt")
    ax.annotate("one\nsubcarrier", xy=(4.7, 6.6), xytext=(4.8, 7.6), ha="center", va="bottom", color=PURPLE, fontsize=22,
                linespacing=1.1, arrowprops=dict(arrowstyle="->", color=PURPLE, lw=2, shrinkB=2))
    ax.text(2.6, 5.35, "HD Radio station", ha="center", va="top", color=INK, fontsize=22)
    box(5.1, "class\nflowgraph", NAVY); box(1.4, "your\nblocks", TEAL)
    for a, b in (((5.5, 6.1), (6.9, 6.1)), ((9.1, 5.0), (9.1, 3.5)), ((6.9, 2.4), (4.4, 2.4))):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    ax.add_patch(Rectangle((1.1, 0.9), 3.0, 3.0, fill=False, ec=GRAY, lw=1.8))
    ax.plot([1.1, 4.1], [2.4, 2.4], color=RULE, lw=1.5); ax.plot([2.6, 2.6], [0.9, 3.9], color=RULE, lw=1.5)
    ax.text(2.6, 2.4, "?", ha="center", va="center", color=PURPLE, fontsize=40, fontweight="bold")
    ax.text(2.6, 0.7, "what it sends", ha="center", va="top", color=INK, fontsize=22)
    write("L14-lab-job", fig)


def slide_shots(raw: Path):
    """The 2x shots the slides use: trim the margins, stamp the simulated ones."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)

    def trim(im, bg, pad):
        box = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 * (v > 12)).getbbox()
        return im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))

    def save(im, name, colors=96):
        im = im.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        im.save(SHOTS[0] / f"{name}.png", optimize=True)
        print(f"wrote {name}.png {im.size}")

    def shot(src, name, label):   # the stamp sits in the plot's own title row
        im = Image.open(raw / src).convert("RGB"); bg = im.getpixel((3, 3)); im = trim(im, bg, 14)
        d = ImageDraw.Draw(im); w = d.textbbox((0, 0), label, font=f)[2]
        d.rectangle((im.width - w - 34, 6, im.width - 6, 48), fill=STAMP_BG); d.text((im.width - 20, 27), label, font=f, fill=STAMP, anchor="rm")
        save(im, name)

    shot("o_scan.png", "L14-scan", "Simulated")
    shot("o_zoom.png", "L14-shelf", "Simulated")
    shot("o_n0.png", "L14-noise-low", "Simulated")
    shot("o_n1.png", "L14-noise-high", "Simulated")
    # canvas crops, in canvas pixels at 2x below GRC's menu and tool bars
    size = dict(branch=(1400, 200), meter=(1130, 268), switch=(790, 452), demod=(1010, 398), rx=(690, 518))
    for name, (w, h) in size.items():
        im = Image.open(raw / f"cv/{name}.png").convert("RGB")
        save(im.crop((0, 134, 2 * w, 134 + 2 * h)), f"L14-cv-{name}", 64)
    # panels of the demodulation shots, already at 2x
    img = SHOTS[0]
    sym, eq, noise, nof = (Image.open(img / f"L14-demod-{n}.png").convert("RGB") for n in ("symbols", "eq", "noise", "nofilter"))
    save(sym.crop((1172, 0, sym.width, 770)), "L14-match")
    save(nof.crop((0, 64, 1180, 834)), "L14-match-nofilter")
    save(eq.crop((0, 0, 1172, 860)), "L14-eq-before"); save(eq.crop((1184, 0, eq.width, 860)), "L14-eq-after")
    for i, n in enumerate(("0", "015", "025")):
        x0 = (0, 1174, 2358)[i]
        save(noise.crop((x0, 60, (1170, 2350, noise.width)[i], noise.height)), f"L14-qpsk-{n}")


def shots(raw: Path):
    from PIL import Image, ImageDraw, ImageFont

    def font(size):
        for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
            if Path(f).exists():
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()

    def stamp(im, xy, text="Simulated: L14 test file"):
        d = ImageDraw.Draw(im)
        f = font(17)
        x0, y0, x1, y1 = d.textbbox(xy, text, font=f, anchor="ra")
        d.rectangle((x0 - 6, y0 - 4, x1 + 6, y1 + 4), fill=STAMP_BG)
        d.text(xy, text, font=f, fill=STAMP, anchor="ra")
        return im

    def save(im, name, colors=96):
        im = im.convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for out in SHOTS:
            out.mkdir(parents=True, exist_ok=True)
            im.save(out / f"{name}.png", optimize=True)
        print(f"wrote {name}.png ({(SHOTS[0] / f'{name}.png').stat().st_size // 1024} KB)")

    find = Image.open(raw / "find.png").convert("RGB")
    save(stamp(find.copy(), (1020, 412)), "L14-hd-find", colors=16)
    save(stamp(find.crop((0, 0, 1060, 362)), (1020, 70)), "L14-hd-meters", colors=32)
    noisy = Image.open(raw / "find_noise.png").convert("RGB")
    save(stamp(noisy, (1020, 412), "Simulated: test file, noise_amp 0.15"), "L14-hd-noise", colors=12)
    save(Image.open(raw / "canvas_find.png").crop((0, 68, 1700, 1100)), "L14-grc-find", colors=64)
    save(Image.open(raw / "canvas_tx.png").crop((0, 68, 1790, 940)), "L14-grc-test-tx", colors=64)


def demod_shots(raw: Path):
    """Panels of L14-hd-demod.grc, from shots at twice the 1800x980 window."""
    from PIL import Image, ImageDraw, ImageFont

    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    box = {"spectrum": (20, 20, 1190, 790), "prefix": (1200, 20, 2380, 790),
           "score": (2385, 20, 3560, 790), "bpsk": (20, 800, 1190, 1660),
           "raw": (1200, 800, 2380, 1660), "qpsk": (2385, 800, 3560, 1660),
           "fine": (20, 1740, 1190, 1940)}

    def panel(shot, name, label=None):
        im = Image.open(raw / shot).convert("RGB").crop(box[name])
        if label:  # in a strip of its own, clear of the plot title
            bg = im.getpixel((4, 4))
            framed = Image.new("RGB", (im.size[0], im.size[1] + 64), bg)
            framed.paste(im, (0, 64))
            im = framed
            d = ImageDraw.Draw(im)
            xy = (im.size[0] - 30, 14)
            x0, y0, x1, y1 = d.textbbox(xy, label, font=f, anchor="ra")
            d.rectangle((x0 - 12, y0 - 8, x1 + 12, y1 + 8), fill=STAMP_BG)
            d.text(xy, label, font=f, fill=STAMP, anchor="ra")
        return im

    def row(parts):
        bg = parts[0].getpixel((4, 4))
        out = Image.new("RGB", (sum(p.size[0] for p in parts), max(p.size[1] for p in parts)), bg)
        x = 0
        for p in parts:
            out.paste(p, (x, 0))   # top-aligned on the panels' own gray
            x += p.size[0]
        return out

    def column(parts):
        bg = parts[0].getpixel((4, 4))
        out = Image.new("RGB", (max(p.size[0] for p in parts), sum(p.size[1] for p in parts)), bg)
        y = 0
        for p in parts:
            out.paste(p, (0, y))
            y += p.size[1]
        return out

    def save(im, name, colors=48):
        im = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for out in SHOTS:
            out.mkdir(parents=True, exist_ok=True)
            im.save(out / f"{name}.png", optimize=True)
        print(f"wrote {name}.png ({(SHOTS[0] / f'{name}.png').stat().st_size // 1024} KB)")

    kut = "demod_kut.png"
    top = row([panel(kut, "spectrum"), panel(kut, "prefix")])
    save(column([top, panel(kut, "fine")]), "L14-demod-symbols")
    save(row([panel(kut, "score"), panel(kut, "bpsk")]), "L14-demod-refs")
    save(row([panel(kut, "raw"), panel(kut, "qpsk")]), "L14-demod-eq")
    save(row([panel(kut, "qpsk", "Added noise 0"), panel("demod_n015.png", "qpsk", "Added noise 0.015"),
              panel("demod_n025.png", "qpsk", "Added noise 0.025")]), "L14-demod-noise")
    save(row([panel("demod_nofilter.png", "prefix", "No band-pass filter"),
              panel(kut, "prefix", "With the band-pass filter")]), "L14-demod-nofilter")
    for name in ("demod", "rx"):
        canvas = Image.open(raw / f"canvas_{name}.png").convert("RGB")
        save(canvas.crop((0, 68, canvas.size[0], canvas.size[1])), f"L14-grc-{name}", colors=64)


if __name__ == "__main__":
    for draw in (hybrid, subcarriers, symbol, prefix, channel, partition, lab_job):
        draw()
    if len(sys.argv) > 1:
        raw = Path(sys.argv[1])
        if (raw / "cv").exists():
            slide_shots(raw)
        if (raw / "find.png").exists():
            shots(raw)
        if (raw / "demod_kut.png").exists():
            demod_shots(raw)
