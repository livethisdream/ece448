#!/usr/bin/env python3
"""L16 figures (frequency hopping).

  L16-who-bluetooth, L16-who-sincgars, L16-who-ism : 20 ms of three real
                  hoppers, hop times to scale: 32 hops of 625 us, 2 hops of
                  10 ms, and part of one hop that may last 0.4 s. The channels
                  are a drawn pseudo-random order, not a recording.
  L16-hop-frame : one hop of the L16 link to scale: 16 guard bits, the 64-bit
                  access code, the 32-bit header, the 112-bit payload, and 16
                  more guard bits, 240 bits or 240 ms at 1000 baud.
  L16-acquire   : sync on a known hop: the transmitter's channel hop by hop,
                  and the receiver parked on the sync channel until hop 0
                  arrives there, then hopping with it.
  L16-jam-miss, L16-jam-hit, L16-jam-cycle : the spectrum after Hop Sync on a
                  hop away from the jammer's channel and on a hop to it, and
                  one cycle of 8 hops with the jammed one marked. Drawn, not
                  measured.
  L16-lab-job   : Assignment 16: part of its recording's waterfall, the
                  receiver, the message.

Color, the same in every lesson figure and in fhss-explorer.html: navy is the
transmitter's signal, teal is the receiver, and purple is the jammer. In
L16-lab-job, purple is the part the cadet builds.

The GNU Radio screenshots (L16-grc-*.png, L16-tx-hops.png, L16-link-*.png)
are not generated here: they are GNU Radio's own windows
under Xvfb (see CLAUDE.md, "Flowgraphs") at twice the usual pixel density
(GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running flowgraph), in GNU Radio's
own colors. L16-grc-tx, L16-grc-rx, and L16-grc-radio show part of
L16-fhss-tx.grc, L16-fhss-link.grc, and L16-fhss-pluto.grc, with the blocks
moved closer together; the titles GRC turns red when a block's neighbors are
left out are drawn black, as they are in the whole flowgraph. The running
windows show only the controls, plots, and labels the slide uses, so the type
reads from the back of a room.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l16_figures.py
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l13_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

SEQ = [7, 2, 0, 6, 4, 1, 3, 5]      # key 448, as the flowgraphs draw it


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    s = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r"(\d+\.\d)\d+", r"\1", m.group(1)) + '"', s)
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def span(ax, x0, x1, y, text, col=INK, dy=0.0, va="top", fs=15):
    """A double-headed arrow between two x positions, with its length by it."""
    ax.annotate("", xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="<->", color=col, lw=1.5, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + dy, text, ha="center", va=va, color=col, fontsize=fs)


def who():
    rng = np.random.default_rng(16)
    for name, hop_ms, lw in (("bluetooth", 0.625, 5), ("sincgars", 10, 5), ("ism", 400, 5)):
        fig, ax = plt.subplots(figsize=(4.4, 2.7))
        ax.set_xlim(-1.6, 20.2); ax.set_ylim(-0.2, 1.03); ax.axis("off")
        ax.plot([0, 0, 20], [1, 0, 0], color=GRAY, lw=1.4)
        n = int(np.ceil(20 / hop_ms))
        ch = rng.permutation(max(n, 4))[:n] / max(n, 4) if n > 2 else ([0.62, 0.2] if n == 2 else [0.45])
        for i, c in enumerate(ch):
            a, b = i * hop_ms, min(20, (i + 1) * hop_ms)
            ax.add_patch(Rectangle((a, 0.06 + 0.86 * c), b - a, 0.05, fc=NAVY, ec="none"))
        ax.text(-0.5, 0.5, "channel", rotation=90, ha="right", va="center", color=GRAY, fontsize=14)
        ax.text(10, -0.05, "20 ms", ha="center", va="top", color=GRAY, fontsize=14)
        write(f"L16-who-{name}", fig)


def hop_frame():
    parts = [("guard", 16), ("access code", 64), ("header", 32), ("payload: USAFA ECE 448", 112), ("guard", 16)]
    fig, ax = plt.subplots(figsize=(12.0, 2.7))
    ax.set_xlim(-3, 243); ax.set_ylim(-1.35, 1.75); ax.axis("off")
    x = 0
    for name, n in parts:
        g = name == "guard"
        ax.add_patch(Rectangle((x + 0.3, 0), n - 0.6, 1, fc="none" if g else TINT, ec=GRAY if g else NAVY, lw=1.8,
                               ls=(0, (3, 2)) if g else "-"))
        ax.text(x + n / 2, 0.5, str(n), ha="center", va="center", color=INK, fontsize=18, fontweight="bold")
        ax.text(x + n / 2, 1.4, name, ha="center", va="center", color=GRAY if g else NAVY, fontsize=17)
        x += n
    span(ax, 0, 240, -0.4, "one hop: 240 bits, 240 ms at 1000 baud", dy=-0.25, fs=17)
    write("L16-hop-frame", fig)


def grid(ax, n_hops):
    ax.set_xlim(0, n_hops)
    ax.set_yticks(range(8))
    ax.spines["left"].set_bounds(-0.5, 7.5)
    for c in range(8):
        ax.plot([0, n_hops], [c, c], color=RULE, lw=0.7, zorder=0)
    ax.set_ylabel("channel", fontsize=16)
    ax.tick_params(labelsize=15)


def acquire():
    n_hops, start, park = 14, 3, SEQ[0]
    fig, ax = plt.subplots(figsize=(12.0, 3.9))
    grid(ax, n_hops)
    ax.set_ylim(-0.5, 9.3)
    ax.set_xticks([h + 0.5 for h in range(n_hops)], [str((start + h) % 8) for h in range(n_hops)])
    ax.set_xlabel("hop in the cycle, 240 ms each", fontsize=16)
    lock = None
    for h in range(n_hops):
        k = (start + h) % 8
        if lock is None and k == 0:
            lock = h
        ax.add_patch(Rectangle((h + 0.13, SEQ[k] - 0.3), 0.74, 0.6, fc=NAVY, ec="none"))
        if lock is not None:
            ax.add_patch(Rectangle((h + 0.03, SEQ[k] - 0.45), 0.94, 0.9, fc="none", ec=TEAL, lw=2.6))
    ax.add_patch(Rectangle((0.03, park - 0.45), lock - 0.1, 0.9, fc="none", ec=TEAL, lw=2.6, ls=(0, (3, 2))))
    ax.text(0.05, 8.5, "receiver parked on 7", ha="left", va="center", fontsize=17, color=TEAL)
    ax.text(lock + 0.05, 8.5, "hop 0 arrives: the receiver locks, then hops too", ha="left", va="center", fontsize=17, color=TEAL)
    ax.text(3.6, 0.55, "transmitter", ha="left", va="center", fontsize=17, color=NAVY)
    write("L16-acquire", fig)


def jammed():
    f = np.linspace(-32, 32, 1200)
    sig = 0.42 * np.exp(-(f / 1.7) ** 4)
    for name, fj, note in (("miss", 20, "hop to channel 2"), ("hit", 0, "hop to channel 4")):
        fig, ax = plt.subplots(figsize=(4.4, 2.7)); ax.axis("off")
        ax.add_patch(Rectangle((-4, 0), 8, 1.02, fc=TINT, ec="none"))
        ax.plot([-32, 32], [0, 0], color=GRAY, lw=1.4)
        ax.fill_between(f, 0, sig, color=NAVY, lw=0)
        ax.plot([fj, fj], [0, 0.93], color=PURPLE, lw=5, solid_capstyle="butt")
        ax.text(fj + (0 if fj else 5), 1.0 if fj else 0.8, "jammer", ha="center" if fj else "left", va="bottom", color=PURPLE, fontsize=15)
        ax.text(-5, 0.34, "signal", ha="right", va="center", color=NAVY, fontsize=15)
        ax.text(0, 1.06, "filter", ha="center", va="bottom", color=BLUE, fontsize=15)
        ax.text(0, -0.05, "0 Hz", ha="center", va="top", color=GRAY, fontsize=14)
        ax.set_xlim(-32, 32); ax.set_ylim(-0.24, 1.3)
        write(f"L16-jam-{name}", fig)
    fig, ax = plt.subplots(figsize=(4.4, 2.7))
    ax.axis("off")
    ax.add_patch(Rectangle((0, 3.6), 8, 0.8, fc=PURPLE, ec="none", alpha=0.3))
    for h, c in enumerate(SEQ):
        hit = c == 4
        ax.add_patch(Rectangle((h + 0.1, c - 0.32), 0.8, 0.64, fc=PURPLE if hit else NAVY, ec="none"))
    ax.plot([0, 0, 8], [7.7, -0.6, -0.6], color=GRAY, lw=1.4)
    ax.text(-0.2, 3.5, "channel", rotation=90, ha="right", va="center", color=GRAY, fontsize=14)
    ax.text(4, -0.9, "one cycle of 8 hops", ha="center", va="top", color=GRAY, fontsize=14)
    ax.set_xlim(-0.7, 8.1); ax.set_ylim(-2.1, 7.8)
    write("L16-jam-cycle", fig)


def lab_job():
    x = np.fromfile(ROOT / "book/extras/grc/L16-unknown-hopper.sigmf-data", np.complex64)[64000:64000 + 1024 * 128]
    s = np.abs(np.fft.fftshift(np.fft.fft(x.reshape(-1, 512) * np.hanning(512), axis=1), axes=1)) ** 2
    s = 10 * np.log10(s.reshape(64, 4, 128, 4).max(axis=(1, 3)) + 1e-12)
    cm = LinearSegmentedColormap.from_list("w", ["#ffffff", "#dbe8f3", "#5a9bd0", "#002b50"])
    fig, ax = plt.subplots(figsize=(11.0, 5.0)); ax.set_xlim(0, 15.4); ax.set_ylim(0.4, 7.4); ax.axis("off")
    ax.imshow(s, cmap=cm, aspect="auto", extent=(0.2, 5.2, 1.9, 6.5), vmin=np.percentile(s, 60), vmax=s.max(), interpolation="nearest")
    ax.add_patch(Rectangle((0.2, 1.9), 5.0, 4.6, fill=False, ec=NAVY, lw=2.2))
    ax.text(2.7, 6.75, "the recording", ha="center", va="bottom", color=INK, fontsize=21)
    ax.text(2.7, 1.6, "Simulated", ha="center", va="top", color=GRAY, fontsize=18)
    for x0, t, col in ((6.6, "your\nreceiver", PURPLE), (11.8, "the\nmessage?", NAVY)):
        ax.add_patch(FancyBboxPatch((x0, 3.1), 3.5, 2.2, boxstyle="round,pad=0,rounding_size=0.18", fc=TINT, ec=col, lw=2.2))
        ax.text(x0 + 1.75, 4.2, t, ha="center", va="center", color=INK, fontsize=22, linespacing=1.25)
    for a, b in ((5.25, 6.56), (10.1, 11.76)):
        ax.annotate("", xy=(b, 4.2), xytext=(a, 4.2), arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.7", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    write("L16-lab-job", fig)


if __name__ == "__main__":
    who()
    hop_frame()
    acquire()
    jammed()
    lab_job()
