#!/usr/bin/env python3
"""L10 figures (ASCII over PAM).

  L10-ascii-bits : the characters U, S, A as ASCII bytes, as bits sent most
                   significant first, and as 2-PAM levels.
  L10-slip-right, L10-slip-late : the same bits grouped into bytes from the
                   right bit and from one bit late; the late grouping reads
                   0xAA, 0xA6, 0x82, none of which is an ASCII character.
  L10-packet     : one packet of the L10 link to scale: a 64-bit access code,
                   a 32-bit header holding the length twice, and 31 bytes of
                   text, 344 bits in all, or 86 ms at 4 kbaud.
  L10-search     : how many of the access code's 64 bits match at each start
                   position, worked on the bits of two class packets sent back
                   to back, with no noise.
  L10-fail-polarity, -order, -code : what the transmitter sends beside what the
                   receiver reads or looks for, for three mismatched settings.
  L10-carrier-offset : the spectrum and the two constellation sinks of
                   L10-pam-sim.grc with the two ends 300 Hz apart and 1.1 kHz
                   apart (TX error fixed at 1100 Hz; RX tuning 800 Hz leaves
                   300 Hz), cropped from screenshots of the sinks. SIMULATED --
                   labeled so on the figure. Build with
                   python3 scripts/graphics/l10_figures.py --carrier DIR, where
                   DIR holds s300_<sink>.png and s1100_<sink>.png.
  L10-cabling    : the L10 Lab's two hookups: the PlutoSDR's TX port through an
                   SMA cable to its RX port, with TX attenuation at 30 dB or more, and
                   the over-the-air version with an antenna on each port.
  L10-big-picture: the running window of L10-pam-pluto.grc, the one flowgraph
                   every step of the L10 Lab runs, as a map of its controls and
                   displays, each marked with the procedure blocks that use it.

Color, the same in L10-packet, L10-search, and the packet explorer: purple is
the access code, teal the header, navy the text. In the L10-slip and L10-fail
figures purple marks what the receiver gets wrong.

The GNU Radio screenshots are not generated here: they are GNU Radio's own
windows under Xvfb at twice the usual pixel density (GDK_SCALE=2 for GRC,
QT_SCALE_FACTOR=2 for a running flowgraph), in GNU Radio's own colors.
L10-link-clean is the whole window of L10-pam-link.grc; L10-link-plots, L10-link-noisy,
L10-link-mf-*, L10-link-clock*, and L10-carrier-up and -down are its two plots
(or L10-pam-sim.grc's two constellation sinks) and two labels, without the
controls. L10-carrier-up and -down fix the carrier phase at 0.6 rad and at
0.6 rad plus pi, so the loop locks each way up. The L10-grc canvases are the
class flowgraphs with the blocks each slide names moved together and the
picture cropped to them; L10-grc-tx leaves out the time sink's held-bits
branch, and the other two their plots.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l10_figures.py [--carrier DIR | --cabling | --big-picture]
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, PURPLE, TEAL = "#004a85", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT, EDGE = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7", "#cddce9"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l03_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

MSG = "USAFA ECE 448: ASCII over PAM."
# digital.packet_utils.default_access_code
CODE = [int(b) for b in "1010110011011101101001001110001011110010100011000010000011111100"]


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def bits_of(text):
    return [int(b) for c in text.encode() for b in f"{c:08b}"]


def ascii_bits():
    chars = "USA"
    bits = bits_of(chars)
    fig, ax = plt.subplots(figsize=(11, 3.7))
    ax.set_xlim(-1.4, 24.2); ax.set_ylim(-1.35, 5.6); ax.axis("off")
    for k, ch in enumerate(chars):
        x0 = 8 * k
        ax.add_patch(Rectangle((x0 + 0.1, 4.2), 7.8, 1.25, fc=TINT, ec=NAVY, lw=1.6))
        ax.text(x0 + 4, 4.8, f"'{ch}'  =  0x{ord(ch):02X}", ha="center", va="center", color=INK, fontsize=18)
        for i in range(8):
            ax.text(x0 + i + 0.5, 2.8, str(bits[x0 + i]), ha="center", va="center", fontsize=18, color=INK)
    for x in (0, 8, 16, 24):
        ax.plot([x, x], [-1.25, 3.7], color=RULE, lw=1.5, ls=(0, (3, 3)))
    ax.plot([0, 24], [0, 0], color=RULE, lw=1.2)
    x, y = [], []
    for i, b in enumerate(bits):
        x += [i, i + 1]; y += [2 * b - 1] * 2
    ax.plot(x, y, color=NAVY, lw=3)
    for v, lab in ((1, "+1"), (-1, "\u22121")):
        ax.text(-0.35, v, lab, ha="right", va="center", color=GRAY, fontsize=15)
    write("L10-ascii-bits", fig)


def slips():
    """Grouped from bit 0 and from bit 1. The late grouping's last byte takes one
    bit of the next character, 'F', whose first bit is 0."""
    bits = bits_of("USAF")[:25]
    for name, start, col in (("L10-slip-right", 0, NAVY), ("L10-slip-late", 1, PURPLE)):
        fig, ax = plt.subplots(figsize=(7.6, 2.3))
        ax.set_xlim(-0.1, 25.1); ax.set_ylim(-1.75, 0.75); ax.axis("off")
        for i, b in enumerate(bits):
            used = start <= i < start + 24
            ax.text(i + 0.5, 0, str(b), ha="center", va="center", fontsize=14.5, color=INK if used else GRAY)
        for k in range(3):
            v = int("".join(map(str, bits[start + 8 * k:start + 8 * k + 8])), 2)
            x0 = start + 8 * k
            ax.add_patch(Rectangle((x0 + 0.08, -0.55), 7.84, 1.1, fc="none", ec=col, lw=2))
            ok = 32 <= v < 127
            print(name, hex(v), "ASCII" if v < 128 else "not ASCII")
            ax.text(x0 + 4, -1.2, f"0x{v:02X} = '{chr(v)}'" if ok else f"0x{v:02X}", ha="center", va="center",
                    color=col, fontsize=18, fontweight="bold")
        write(name, fig)


def packet():
    nbytes = len(MSG) + 1
    parts = [("access code", 64, PURPLE), ("header", 32, TEAL), (f"{nbytes} bytes of text", 8 * nbytes, NAVY)]
    total = sum(n for _, n, _ in parts)
    fig, ax = plt.subplots(figsize=(11, 2.3))
    ax.set_xlim(-1, total + 1); ax.set_ylim(-1.35, 1.1); ax.axis("off")
    x = 0
    for name, n, col in parts:
        ax.add_patch(Rectangle((x + 0.6, 0), n - 1.2, 1, fc=TINT, ec=col, lw=2.4))
        ax.text(x + n / 2, 0.5, name, ha="center", va="center", color=col, fontsize=13.5, fontweight="bold")
        ax.text(x + n / 2, -0.4, f"{n} bits", ha="center", va="center", color=INK, fontsize=16)
        ax.text(x + n / 2, -0.98, f"{n / 4:g} ms", ha="center", va="center", color=GRAY, fontsize=16)
        x += n
    print("packet:", total, "bits,", total / 4, "ms; text share", 8 * nbytes / total)
    write("L10-packet", fig)


def search():
    """Matching bits at each start position over two packets sent back to back."""
    n = len(MSG) + 1
    pkt = CODE + 2 * [int(b) for b in f"{n:016b}"] + bits_of(MSG + "\n")
    s = np.array(pkt * 3)
    m = np.array([(s[i:i + 64] == CODE).sum() for i in range(2 * len(pkt) + 60)])
    away = m[m < 64]
    print("search: matches at", np.flatnonzero(m >= 62), "; elsewhere mean", away.mean().round(1), "max", away.max())
    a = 260                                       # the plot runs across the start of the second packet
    pos = np.arange(a, a + 170)
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    ax.plot(pos - 344, m[pos], color=NAVY, lw=1.8)
    ax.axhline(62, color=GRAY, lw=1.5, ls=(0, (5, 4)))
    ax.text(84, 60, "62 of 64", ha="right", va="top", color=GRAY, fontsize=15)
    ax.plot(0, 64, "o", color=PURPLE, ms=11)
    ax.text(-5, 65, "the access code", ha="right", va="center", color=PURPLE, fontsize=16)
    ax.text(84, 14, "everywhere else,\nabout half match", ha="right", va="center", color=NAVY, fontsize=15)
    ax.set_xlim(-84, 86); ax.set_ylim(0, 68)
    ax.set_yticks([0, 32, 64]); ax.set_xticks([-80, -40, 0, 40, 80])
    ax.set_xlabel("where the 64 bits start, from the packet's first bit"); ax.set_ylabel("bits that match")
    write("L10-search", fig)


def fails():
    """Eight bits as sent, over the eight bits the receiver has or expects."""
    u = bits_of("U")
    cases = (("L10-fail-polarity", CODE[:8], [1 - b for b in CODE[:8]], "sent", "received"),
             ("L10-fail-order", u, u[::-1], "sent 'U'", "read 0xAA"),
             ("L10-fail-code", CODE[:8], [0, 1, 1, 0, 1, 0, 0, 1], "sent", "expected"))
    for name, top, bot, lt, lb in cases:
        fig, ax = plt.subplots(figsize=(5.4, 2.75))
        ax.set_xlim(-0.05, 8.05); ax.set_ylim(-0.05, 4.1); ax.axis("off")
        for y, row, lab in ((2.1, top, lt), (0.0, bot, lb)):
            ax.text(0.05, y + 1.35, lab, ha="left", va="center", color=INK, fontsize=17)
            for i, b in enumerate(row):
                bad = y == 0 and b != top[i]
                ax.add_patch(Rectangle((i + 0.05, y + 0.02), 0.9, 1.0, fc="none", ec=PURPLE if bad else RULE, lw=2.4 if bad else 1.4))
                ax.text(i + 0.5, y + 0.5, str(b), ha="center", va="center", color=PURPLE if bad else INK, fontsize=19)
        write(name, fig)


def big_picture():
    """The running window of L10-pam-pluto.grc as a map: each control and display, with
    chips for the procedure blocks that use it."""
    from matplotlib.patches import FancyBboxPatch
    img = ROOT / "book/extras/viz/img"
    blocks = [("Steps 1-4", NAVY), ("Steps 5-6", PURPLE), ("Steps 7-9", TEAL), ("Steps 10-13", GRAY)]
    # (label, kind, x, y, w, h, block indices); the window's grid, top to bottom.
    tiles = [("Pluto TX attenuation (dB)", "slider", 0, 5.6, 5, 0.8, [0, 3]),
             ("Pluto RX gain (dB)", "slider", 5, 5.6, 5, 0.8, [3]),
             ("Polarity", "switch", 0, 4.8, 5, 0.8, [0, 1, 2]),
             ("TX oscillator", "switch", 5, 4.8, 5, 0.8, [2, 3]),
             ("RX tuning (Hz)", "slider", 0, 4.0, 10, 0.8, [2, 3]),
             ("Received spectrum", "plot", 0, 2.2, 5, 1.8, [0, 2, 3]),
             ("Received samples", "plot", 5, 2.2, 5, 1.8, [0, 3]),
             ("Before carrier recovery", "plot", 0, 0.4, 5, 1.8, [0, 2]),
             ("After carrier recovery", "plot", 5, 0.4, 5, 1.8, [0, 1, 2]),
             ("Received and Lines labels", "label", 0, -0.4, 10, 0.8, [0, 1, 2, 3])]
    fig, ax = plt.subplots(figsize=(10, 7.6))
    ax.set_xlim(-0.1, 10.1); ax.set_ylim(-0.55, 7.25); ax.axis("off")
    for i, (name, col) in enumerate(blocks):
        x = 0.1 + 2.5 * i
        ax.add_patch(FancyBboxPatch((x, 6.75), 2.2, 0.36, boxstyle="round,pad=0.02,rounding_size=0.12", fc=to_rgba(col, 0.12), ec=col, lw=1.6))
        ax.text(x + 1.1, 6.93, f"{i + 1}  {name}", ha="center", va="center", color=INK, fontsize=11, fontweight="bold")
    fill = {"slider": "#f5f9fc", "switch": "#f5f9fc", "plot": "#fbfdff", "label": "#f5f9fc"}
    for name, kind, x, y, w, h, use in tiles:
        ax.add_patch(FancyBboxPatch((x + 0.08, y + 0.06), w - 0.16, h - 0.12,
                                    boxstyle="round,pad=0.0,rounding_size=0.08", fc=fill[kind], ec=EDGE, lw=1.4))
        ty = y + h - 0.3 if kind == "plot" else y + h / 2
        ax.text(x + 0.3, ty, name, ha="left", va="center", color=INK, fontsize=11.5,
                fontweight="bold" if kind != "label" else "normal")
        for j, k in enumerate(use):
            cx = x + w - 0.35 - 0.42 * (len(use) - 1 - j)
            ax.add_patch(plt.Circle((cx, ty), 0.15, fc=to_rgba(blocks[k][1], 0.12), ec=blocks[k][1], lw=1.6))
            ax.text(cx, ty, str(k + 1), ha="center", va="center", color=INK, fontsize=10, fontweight="bold")
        if kind == "plot":
            ax.plot([x + 0.4, x + w - 0.4], [y + 0.45, y + 0.45], color=EDGE, lw=1)
            ax.plot([x + 0.4, x + 0.4], [y + 0.45, y + h - 0.55], color=EDGE, lw=1)
    fig.tight_layout()
    fig.savefig(img / "L10-big-picture.png", dpi=110, facecolor="white")
    plt.close(fig)
    print("wrote L10-big-picture.png")


def cabling():
    """The PlutoSDR cabled TX to RX, and with two antennas."""
    from matplotlib.patches import FancyBboxPatch
    img = ROOT / "book/extras/viz/img"
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, title in zip(axs, ["Every lab day: cable", "Only when I say so: over the air"]):
        ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
        ax.set_title(title, color=INK, fontsize=12.5, fontweight="bold", loc="left")
        ax.add_patch(FancyBboxPatch((1.0, 0.4), 8.0, 1.6, boxstyle="round,pad=0.05,rounding_size=0.25",
                                    fc="#eef4fa", ec=NAVY, lw=1.6))
        ax.text(5.0, 1.0, "PlutoSDR", ha="center", va="center", color=NAVY, fontsize=13, fontweight="bold")
        for x, lab in ((2.4, "TX"), (7.6, "RX")):
            ax.add_patch(Rectangle((x - 0.3, 2.0), 0.6, 0.45, fc=GRAY, ec=INK, lw=1))
            ax.text(x, 1.65, lab, ha="center", va="center", color=INK, fontsize=12, fontweight="bold")
    ax = axs[0]
    ax.plot([2.4, 2.4, 7.6, 7.6], [2.45, 4.2, 4.2, 2.45], color=INK, lw=2.4, solid_capstyle="round")
    ax.text(5.0, 4.5, "SMA cable", ha="center", va="center", color=GRAY, fontsize=10.5)
    ax.text(5.0, 3.2, "TX attenuation\n30 dB or more", ha="center", va="center", color=PURPLE, fontsize=11.5, fontweight="bold")
    ax = axs[1]
    for x in (2.4, 7.6):
        ax.plot([x, x], [2.45, 4.4], color=INK, lw=3.0, solid_capstyle="round")
    ax.text(5.0, 3.6, "TX attenuation\n60 dB or more", ha="center", va="center", color=PURPLE, fontsize=11.5, fontweight="bold")
    fig.tight_layout(w_pad=3)
    fig.savefig(img / "L10-cabling.png", dpi=110, facecolor="white")
    plt.close(fig)
    print("wrote L10-cabling.png")


def carrier(shots: Path):
    """Spectrum, and constellations before and after the Costas Loop, for two offsets."""
    OX, OY = 472, 405                              # the origin of a 400 x 430 constellation sink at 2x
    cols = [("s300", "300 Hz apart", 0.3, "Received: your line"), ("s1100", "1.1 kHz apart", 1.1, "Received: nothing")]
    fig = plt.figure(figsize=(6.4, 6.9))
    gs = fig.add_gridspec(3, 2, height_ratios=[0.62, 1, 1], hspace=0.2, wspace=0.08)
    for c, (pre, title, off, got) in enumerate(cols):
        im = plt.imread(shots / f"{pre}_qtgui_freq_sink_x_0.png")
        # The plot area of the 500 x 320 sink at 2x: -16.4..16.4 kHz over x 146..998.
        x0, k = 572, 852 / 32.8
        ax = fig.add_subplot(gs[0, c])
        ax.imshow(im[60:500, int(x0 - 4 * k):int(x0 + 4 * k)], aspect="auto", extent=(-4, 4, 0, 1))
        ax.axvline(0, color=GRAY, lw=1.6, ls=(0, (4, 3)))
        ax.axvline(off, color=PURPLE, lw=2.2)
        ax.set_xticks([-3, 0, 3]); ax.set_xticklabels(["\u22123", "0", "+3"], fontsize=12); ax.set_yticks([])
        ax.set_title(title, color=INK, fontsize=16)
        for r, sink in ((1, "1"), (2, "0")):
            im = plt.imread(shots / f"{pre}_qtgui_const_sink_x_{sink}.png")
            ax = fig.add_subplot(gs[r, c])
            ax.imshow(im[OY - 230:OY + 230, OX - 230:OX + 230])
            ax.axhline(230, color=GRAY, lw=1.0); ax.axvline(230, color=GRAY, lw=1.0)
            ax.set_xticks([]); ax.set_yticks([])
            if r == 2:
                ax.set_xlabel(got, color=INK, fontsize=14)
    for y, t in ((0.79, "spectrum (kHz)"), (0.535, "before the loop"), (0.215, "after the loop")):
        fig.text(0.06, y, t, rotation=90, ha="center", va="center", color=INK, fontsize=14)
    fig.text(0.9, 0.012, "Simulated", ha="right", va="bottom", color=GRAY, fontsize=12)
    fig.savefig(OUT / "L10-carrier-offset.png", dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote L10-carrier-offset.png")


if __name__ == "__main__":
    import sys
    if "--cabling" in sys.argv:
        cabling()
    elif "--carrier" in sys.argv:
        carrier(Path(sys.argv[sys.argv.index("--carrier") + 1]))
    elif "--big-picture" in sys.argv:
        big_picture()
    else:
        ascii_bits(); slips(); packet(); search(); fails()
