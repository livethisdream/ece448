#!/usr/bin/env python3
"""L19 figures (AIS).

  L19-slots      : slots on both channels, with one ship's bursts picked out
                   (a drawing of the scheme, not a recording).
  L19-tune       : where the Pluto tunes to see both channels.
  L19-burst      : one AIS position report in its 26.67 ms slot of 256 bits
                   (not to scale).
  L19-stuff, L19-nrzi : bit stuffing and NRZI on the same bits.
  L19-gmsk       : a stretch of bits through the Gaussian filter of
                   L19-ais-tx.grc, and the constant envelope.
  L19-decode     : the first bits of a burst from L19-ais-tx.grc, undone a step
                   at a time (ship ECE TRAINER's position report).
  L19-nmea       : the parts of one !AIVDM sentence.
  L19-fields     : the 168 bits of ECE TRAINER's position report.
  L19-cable      : two PlutoSDRs, a cable, and the receiver flowgraph.
  L19-lab-job    : Assignment 19: a waterfall of its recording, the receiver, the ships.

Color: navy and blue are the signal. A flag is purple and a stuffed 0 teal in
L19-burst, -stuff, and -decode, as in viz/ais-bits.html. In L19-slots purple is
one ship; in L19-tune the ships are purple and the Pluto's own spike teal; in
L19-nmea and -fields the message ID is purple and the MMSI teal; in L19-cable
purple transmits and teal receives; in L19-lab-job the part the cadet builds is
purple.

The GNU Radio screenshots are not generated here. L19-ais-rx, L19-ais-burst,
and L19-ais-noise-* are L19-ais-rx.grc's own plots and labels under Xvfb at twice
the usual pixel density, with the sliders left off. L19-chain-* are GRC's canvas with
channel A's blocks moved closer together and Virtual Sinks and Sources standing in
for the rest of the flowgraph. The retired deck keeps its own older copies in
book/extras/slides; this script does not write there.

    python3 scripts/graphics/l19_figures.py
"""

from __future__ import annotations

import io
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
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 15,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l12_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"
ARROW = "-|>,head_width=0.35,head_length=0.6"

# The first bits after ECE TRAINER's training sequence, as the AIS Frames block
# of L19-ais-tx.grc sends them (slot 11): the flag, three bytes, one stuffed 0.
FLAG = "01111110"
SENT = "0010000011101010001111100"          # bit 24 (index 23) is the stuffed 0
STUFFED = 23


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def box(ax, x, y, w, h, s, col, fs=17, fc=TINT, tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.18", fc=fc, ec=col, lw=2.2))
    ax.text(x + w / 2, y + h / 2, s, ha="center", va="center", color=tc, fontsize=fs, linespacing=1.25)


def arrow(ax, a, b, col=GRAY):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle=ARROW, color=col, lw=2, shrinkA=0, shrinkB=0))


def nrzi(bits, level=1):
    out = []
    for b in bits:
        level = -level if b == "0" else level
        out.append(level)
    return out


def stairs(levels, y0, amp, x0=0):
    x, y = [], []
    for k, v in enumerate(levels):
        x += [x0 + k, x0 + k + 1]; y += [y0 + amp * v] * 2
    return x, y


def slots():
    fig, ax = plt.subplots(figsize=(13.4, 4.0)); ax.axis("off")
    n = 14
    mine = [(1, 1), (6, 0), (11, 1)]                        # one ship, alternating channels
    others = [(0, 0), (3, 0), (4, 0), (8, 0), (12, 0), (3, 1), (5, 1), (8, 1), (9, 1)]
    for ch, name in ((1, "A   161.975 MHz"), (0, "B   162.025 MHz")):
        y = ch * 1.5
        for k in range(n):
            ax.add_patch(Rectangle((k, y), 1, 1, fc="none", ec=RULE, lw=1.5))
        ax.text(-0.25, y + 0.5, name, ha="right", va="center", color=INK, fontsize=19)
    for group, col in ((others, BLUE), (mine, PURPLE)):
        for k, ch in group:
            ax.add_patch(FancyBboxPatch((k + 0.08, ch * 1.5 + 0.17), 0.8, 0.66, boxstyle="round,pad=0,rounding_size=0.1", fc=col, ec="none"))
    ax.annotate("", xy=(4, 2.72), xytext=(3, 2.72), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text(4.2, 2.74, "one slot: 256 bits, 26.67 ms", ha="left", va="center", color=INK, fontsize=19)
    arrow(ax, (0, -0.35), (n, -0.35)); ax.text(n / 2, -0.5, "time", ha="center", va="top", color=GRAY, fontsize=18)
    ax.set_xlim(-3.9, n + 0.1); ax.set_ylim(-0.95, 3.0)
    write("L19-slots", fig)


def tune():
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    f = np.linspace(-48, 48, 1400); rng = np.random.default_rng(19)
    base = 0.09 + 0.018 * rng.normal(size=f.size)
    ax.plot(f, base, color=NAVY, lw=1.4)
    for c in (-25, 25):
        m = np.abs(f - c) < 7
        ax.plot(f[m], (base + 0.62 * np.exp(-((f - c) / 3.6) ** 4))[m], color=PURPLE, lw=2.4)
    ax.plot([0, 0], [0.07, 0.9], color=TEAL, lw=4)
    for c, s in ((-25, "channel A"), (25, "channel B")):
        ax.text(c, 0.79, s, ha="center", va="bottom", color=PURPLE, fontsize=17)
        ax.annotate("", xy=(c, 1.07), xytext=(0, 1.07), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
        ax.text(c / 2, 1.11, "25 kHz", ha="center", va="bottom", color=INK, fontsize=17)
    ax.set_xlim(-48, 48); ax.set_ylim(0, 1.3); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xticks([-25, 0, 25]); ax.set_xticklabels(["161.975", "162.000", "162.025"], fontsize=17)
    for t, c in zip(ax.get_xticklabels(), (PURPLE, TEAL, PURPLE)): t.set_color(c)
    ax.set_xlabel("MHz", fontsize=17)
    write("L19-tune", fig)


def burst():
    parts = [("ramp", 8, 10, GRAY), ("training", 24, 15, NAVY), ("flag", 8, 10, PURPLE), ("message", 168, 30, NAVY),
             ("CRC", 16, 11, NAVY), ("flag", 8, 10, PURPLE), ("buffer", 24, 14, GRAY)]
    fig, ax = plt.subplots(figsize=(13.4, 3.1)); x = 0
    for name, n, wd, col in parts:
        ax.add_patch(FancyBboxPatch((x + 0.4, 0.4), wd - 0.8, 0.75, boxstyle="round,pad=0,rounding_size=0.0", fc=TINT, ec=col, lw=2.2))
        ax.text(x + wd / 2, 0.92, name, ha="center", va="center", fontsize=21, color=col if col != GRAY else INK)
        ax.text(x + wd / 2, 0.6, f"{n} bits", ha="center", va="center", fontsize=18, color=INK)
        x += wd
    ax.text(17.5, 0.22, "0101…", ha="center", va="center", fontsize=18, color=NAVY)
    for x0 in (30, 81):
        ax.text(x0, 0.22, "01111110", ha="center", va="center", fontsize=18, color=PURPLE)
    ax.annotate("", xy=(0.2, 1.32), xytext=(x - 0.2, 1.32), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text(x / 2, 1.4, "one slot: 256 bits at 9600 b/s, 26.67 ms", ha="center", va="bottom", fontsize=19, color=INK)
    ax.set_xlim(-0.2, x + 0.2); ax.set_ylim(0.08, 1.65); ax.axis("off")
    write("L19-burst", fig)


def stuff():
    data, fig = "0111111001", plt.figure(figsize=(6.6, 3.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    sent = data[:6] + "0" + data[6:]
    for row, (s, lab) in enumerate(((data, "data"), (sent, "sent"))):
        y = 1.5 * (1 - row)
        ax.text(-0.35, y + 0.4, lab, ha="right", va="center", color=INK, fontsize=20)
        for k, b in enumerate(s):
            new = row == 1 and k == 6
            ax.add_patch(Rectangle((k + 0.04, y), 0.92, 0.8, fc=TINT, ec=TEAL if new else RULE, lw=3 if new else 1.3))
            ax.text(k + 0.5, y + 0.39, b, ha="center", va="center", color=TEAL if new else NAVY, fontsize=23)
    ax.annotate("", xy=(1.05, 2.5), xytext=(5.95, 2.5), arrowprops=dict(arrowstyle="-", color=INK, lw=1.8))
    ax.text(3.5, 2.58, "five 1s", ha="center", va="bottom", color=INK, fontsize=19)
    arrow(ax, (6, 1.42), (6.5, 0.86), TEAL)
    ax.set_xlim(-1.7, 11.1); ax.set_ylim(-0.1, 3.1)
    write("L19-stuff", fig)


def nrzi_fig():
    sent = "01111100001"
    fig = plt.figure(figsize=(6.6, 3.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    lv = [1] + nrzi(sent)
    for k in range(len(sent) + 1):
        ax.plot([k, k], [0, 2.75], color=RULE, lw=1.1, zorder=0)
    for k, b in enumerate(sent):
        ax.text(k + 0.5, 2.4, b, ha="center", va="center", color=NAVY, fontsize=23)
    ax.text(-0.75, 2.4, "sent", ha="right", va="center", color=INK, fontsize=20)
    ax.text(-0.75, 1.0, "level", ha="right", va="center", color=INK, fontsize=20)
    x, y = stairs(lv, 1.0, 0.75, -1)
    ax.plot(np.maximum(x, -0.5), y, color=NAVY, lw=3)
    ax.set_xlim(-2.4, 11.2); ax.set_ylim(-0.1, 3.0)
    write("L19-nrzi", fig)


def gauss(sps, bt):
    """firdes.gaussian(1, sps, bt, 4 * sps) convolved with a one-bit hold, as gtaps in L19-ais-tx.grc."""
    t = np.arange(4 * sps) - 0.5 * (4 * sps - 1)
    g = np.exp(-(np.pi * bt * np.sqrt(2 / np.log(2)) * t / sps) ** 2)
    return np.convolve(g / g.sum(), np.ones(sps))


def gmsk():
    bits, sps = "00100111010", 40
    lv = nrzi(bits, -1); n = len(bits)
    up = np.zeros((n + 8) * sps); up[::sps] = [lv[0]] * 4 + lv + [lv[-1]] * 4
    y = np.convolve(up, gauss(sps, 0.4)); d = 2 * sps          # the filter's delay
    t = np.arange(n * sps) / sps; y = y[4 * sps + d - 1:][:n * sps]
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.2, 5.2), gridspec_kw=dict(height_ratios=[3, 1.05], hspace=0.62))
    a.plot(*stairs(lv, 0, 2.4), color=GRAY, lw=1.8, ls=(0, (4, 3)))
    a.plot(t, 2.4 * y, color=BLUE, lw=3)
    a.set_yticks([-2.4, 0, 2.4]); a.set_yticklabels(["−2.4", "0", "+2.4"], fontsize=17); a.set_ylim(-2.9, 2.9)
    a.set_title("frequency (kHz)", loc="left", fontsize=17, color=INK)
    b.plot([0, n], [1, 1], color=BLUE, lw=3); b.set_ylim(0, 1.35); b.set_yticks([0, 1]); b.tick_params(axis="y", labelsize=17)
    b.set_title("envelope", loc="left", fontsize=17, color=INK)
    b.set_xlabel("time (bits)", fontsize=17)
    for ax in (a, b):
        ax.set_xlim(0, n); ax.set_xticks(range(0, n + 1, 2)); ax.tick_params(axis="x", labelsize=16)
    write("L19-gmsk", fig)


def decode():
    s = FLAG + SENT; n = len(s); f = len(FLAG); st = f + STUFFED
    fig, ax = plt.subplots(figsize=(13.4, 5.0)); ax.axis("off")
    y = dict(level=3.9, bits=2.75, clean=1.6, rev=0.45)
    lab = dict(level="level", bits="undo NRZI", clean="drop the stuffed 0", rev="reverse each byte")
    for k, v in lab.items():
        ax.text(-0.7, y[k], v, ha="right", va="center", color=INK, fontsize=19)
    x, lv = stairs([-1] + nrzi(s, -1), y["level"], 0.33, -1)
    ax.plot(np.maximum(x, -0.4), lv, color=NAVY, lw=2.8)
    for k, c in enumerate(s):
        col = PURPLE if k < f else TEAL if k == st else NAVY
        ax.text(k + 0.5, y["bits"], c, ha="center", va="center", color=col, fontsize=21)
    ax.add_patch(Rectangle((0.02, y["bits"] - 0.36), f - 0.04, 0.72, fc="none", ec=PURPLE, lw=2.4))
    ax.text(f / 2, y["bits"] - 0.48, "flag", ha="center", va="top", color=PURPLE, fontsize=19)
    ax.add_patch(Rectangle((st + 0.02, y["bits"] - 0.36), 0.96, 0.72, fc="none", ec=TEAL, lw=2.4))
    clean = SENT[:STUFFED] + SENT[STUFFED + 1:]
    for i in range(3):
        byte = clean[8 * i:8 * i + 8]; x0 = f + 8 * i
        for row, b in (("clean", byte), ("rev", byte[::-1])):
            ax.add_patch(Rectangle((x0 + 0.08, y[row] - 0.36), 7.84, 0.72, fc=TINT, ec=RULE, lw=1.3))
            for k, c in enumerate(b):
                ax.text(x0 + k + 0.5, y[row], c, ha="center", va="center", color=NAVY, fontsize=21)
    ax.plot([f + 0.15, f + 5.85], [-0.05, -0.05], color=INK, lw=2.4)
    ax.text(f + 3, -0.16, "message ID 1", ha="center", va="top", color=INK, fontsize=19)
    ax.plot([f + 8.15, f + 23.85], [-0.05, -0.05], color=INK, lw=2.4)
    ax.text(f + 16, -0.16, "the start of the MMSI", ha="center", va="top", color=INK, fontsize=19)
    ax.text(n, 4.55, "Simulated", ha="right", va="center", color=GRAY, fontsize=16)
    ax.set_xlim(-8.5, n + 0.1); ax.set_ylim(-0.65, 4.75)
    write("L19-decode", fig)


def nmea():
    rows = [("!AIVDM", "AIS, from another ship", NAVY), ("1", "sentences in this message", NAVY), ("1", "this sentence's number", NAVY),
            ("(empty)", "sequence number", GRAY), ("A", "channel", NAVY), ("14eG;o@034…", "the message", PURPLE),
            ("0", "fill bits", NAVY), ("7D", "checksum, after the *", TEAL)]
    fig, ax = plt.subplots(figsize=(6.6, 5.9)); ax.axis("off")
    for i, (a, b, col) in enumerate(rows):
        y = -i
        ax.add_patch(Rectangle((0, y - 0.4), 4.6, 0.8, fc=TINT, ec=col if col in (PURPLE, TEAL) else RULE, lw=2.4 if col in (PURPLE, TEAL) else 1.3))
        ax.text(0.25, y, a, ha="left", va="center", color=col, fontsize=19)
        ax.text(4.9, y, b, ha="left", va="center", color=INK, fontsize=18)
    ax.set_xlim(-0.05, 10.2); ax.set_ylim(-7.5, 1.4)
    ax.text(0, 0.95, "!AIVDM,1,1,,A,14eG;o@034o8sd<L9i:a;WF>062D,0*7D", ha="left", va="center", color=INK, fontsize=16)
    write("L19-nmea", fig)


def fields():
    parts = [("ID", 6, 9, PURPLE, "1"), ("repeat", 2, 10, NAVY, "0"), ("MMSI", 30, 16.5, TEAL, "366944810"),
             ("status, turn,\nspeed", 23, 19, NAVY, "8.4 kt"), ("longitude", 28, 15, NAVY, "−76.3305°"),
             ("latitude", 27, 14.5, NAVY, "36.9612°"), ("course,\nheading", 21, 12.5, NAVY, "312.0°"), ("the rest", 31, 12, GRAY, "")]
    assert sum(p[1] for p in parts) == 168
    fig, ax = plt.subplots(figsize=(13.4, 3.5)); x = 0
    for name, n, wd, col, val in parts:
        ax.add_patch(Rectangle((x + 0.4, 0.4), wd - 0.8, 1.05, fc=TINT, ec=col if col != NAVY else RULE, lw=2.4 if col in (PURPLE, TEAL) else 1.6))
        ax.text(x + wd / 2, 1.12, name, ha="center", va="center", fontsize=18, color=INK if col == GRAY else col, linespacing=1.05)
        ax.text(x + wd / 2, 0.62, f"{n} bits", ha="center", va="center", fontsize=17, color=INK)
        ax.text(x + wd / 2, 0.2, val, ha="center", va="center", fontsize=18, color=INK if col in (GRAY, NAVY) else col)
        x += wd
    ax.text(x - 0.4, 1.65, "Simulated", ha="right", va="center", color=GRAY, fontsize=16)
    ax.text(0.4, 1.65, "a position report, 168 bits", ha="left", va="center", color=INK, fontsize=19)
    ax.set_xlim(-0.2, x + 0.2); ax.set_ylim(0.02, 1.8); ax.axis("off")
    write("L19-fields", fig)


def cable():
    fig, ax = plt.subplots(figsize=(6.2, 5.2)); ax.set_xlim(0, 10); ax.set_ylim(0.2, 8.6); ax.axis("off")
    box(ax, 0.1, 6.7, 3.9, 1.6, "four simulated\nships", NAVY)
    box(ax, 0.1, 3.5, 3.9, 1.8, "PlutoSDR\nTX", PURPLE)
    box(ax, 6.0, 3.5, 3.9, 1.8, "PlutoSDR\nRX", TEAL)
    box(ax, 6.0, 0.6, 3.9, 1.6, "AIS receiver", NAVY)
    arrow(ax, (2.05, 6.68), (2.05, 5.34)); arrow(ax, (7.95, 3.48), (7.95, 2.24))
    ax.plot([4.0, 6.0], [4.4, 4.4], color=INK, lw=5, solid_capstyle="butt")
    ax.text(5.0, 4.75, "cable", ha="center", va="bottom", color=INK, fontsize=17)
    ax.text(2.05, 3.2, "915 MHz", ha="center", va="top", color=PURPLE, fontsize=17)
    write("L19-cable", fig)


def lab_job():
    x = np.fromfile(ROOT / "book/extras/grc/L19-lab-ais.sigmf-data", np.complex64)[:192000 * 2]
    s = np.abs(np.fft.fftshift(np.fft.fft(x.reshape(-1, 1024) * np.hanning(1024), axis=1), axes=1)) ** 2
    s = 10 * np.log10(s[: len(s) // 5 * 5].reshape(-1, 5, 128, 8).max(axis=(1, 3)) + 1e-12)
    cm = LinearSegmentedColormap.from_list("w", ["#ffffff", "#dbe8f3", "#5a9bd0", "#002b50"])
    fig, ax = plt.subplots(figsize=(11.0, 5.0)); ax.set_xlim(0, 15.4); ax.set_ylim(0.4, 7.4); ax.axis("off")
    ax.imshow(s, cmap=cm, aspect="auto", extent=(0.2, 5.2, 1.9, 6.5), vmin=np.percentile(s, 40), vmax=s.max(), interpolation="nearest")
    ax.add_patch(Rectangle((0.2, 1.9), 5.0, 4.6, fill=False, ec=NAVY, lw=2.2))
    ax.text(2.7, 6.75, "the new recording", ha="center", va="bottom", color=INK, fontsize=21)
    ax.text(2.7, 1.6, "Simulated", ha="center", va="top", color=GRAY, fontsize=18)
    for x0, t, col in ((6.6, "your\nreceiver", PURPLE), (11.8, "every\nship?", NAVY)):
        box(ax, x0, 3.1, 3.5, 2.2, t, col, fs=22)
    arrow(ax, (5.25, 4.2), (6.56, 4.2)); arrow(ax, (10.1, 4.2), (11.76, 4.2))
    write("L19-lab-job", fig)


if __name__ == "__main__":
    for f in (slots, tune, burst, stuff, nrzi_fig, gmsk, decode, nmea, fields, cable, lab_job):
        f()
