#!/usr/bin/env python3
"""L3 figures (signal space), one file per picture a step frame shows.

  L03-family-ask / -psk / -fsk : the same four bits on a carrier, changing the
                       amplitude, the phase, or the frequency
  L03-binary-pam     : a binary PAM waveform and its samples, which collapse to
                       two points either side of the threshold
  L03-pam-noise      : received binary PAM samples at two SNRs, stacked
  L03-antipodal, L03-orthogonal : the two binary signal sets at the same energy
                       and the same noise
  L03-basis          : a carrier as its cosine part and its sine part
  L03-iq-point       : the same symbol as a point (I, Q)
  L03-constellations : BPSK (2-PAM), 4-PAM, QPSK, and 8-PSK at the same
                       average symbol energy, with the neighbor spacing marked
  L03-regions        : one received sample and its distances to the QPSK points
  L03-qpsk-20db / -10db / -4db : QPSK received through noise at three SNRs
  L03-gray-blank     : 8-PSK with only 000 labeled, to fill in by hand
  L03-gray-natural, L03-gray-8psk : 8-PSK in natural binary order and in Gray
                       order, with the same pair of neighbors marked
  L03-imp-noise / -phase / -freq / -timing : what four receiver problems do to
                       a QPSK constellation
  L03-assignment     : the first plot of the assignment notebook, drawn by the
                       notebook's own cells

Color, the same in every figure with samples: blue is a received sample, navy
a transmitted point, teal the threshold or decision boundary, and purple a
sample in the wrong region. L03-basis and L03-iq-point draw I in purple and Q
in teal, as the equation beside them does.

SNR is signal power over noise power, as an SDR display reads it. Every
plotted number is computed here and printed for checking against the lesson
text. `draw_data` keeps the order of the random draws fixed, so the counts the
lesson quotes stay the same; do not reorder it.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l03_figures.py   ->  book/extras/viz/img/L03-*.svg
"""

from __future__ import annotations

import io
import json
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
DASH = (0, (4, 3))

plt.rcParams.update({
    "svg.fonttype": "none", "font.family": "sans-serif", "font.size": 13,
    "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
    "axes.spines.top": False, "axes.spines.right": False,
})
RNG = np.random.default_rng(448)

# The figures are transparent, so on the dark page each color takes its light
# partner (purple and teal are the shell's own dark pair). An SVG in an <img>
# follows the reader's color scheme through its own style element.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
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
    print(f"wrote {name}.svg")


# ---------------------------------------------------------------- the data ---
def constellation(name: str) -> np.ndarray:
    """Unit average symbol energy."""
    if name == "BPSK":
        c = np.array([-1, 1], complex)
    elif name == "4-PAM":
        c = np.array([-3, -1, 1, 3], complex)
    elif name == "QPSK":
        c = np.exp(1j * (np.pi / 4 + np.pi / 2 * np.arange(4)))
    elif name == "8-PSK":
        c = np.exp(1j * np.pi / 4 * np.arange(8))
    else:
        raise ValueError(name)
    return c / np.sqrt(np.mean(np.abs(c) ** 2))


def awgn(n: int, snr_db: float) -> np.ndarray:
    """Complex noise for unit-power symbols: total noise power 1/SNR, half per axis."""
    p = 10 ** (-snr_db / 10)
    return np.sqrt(p / 2) * (RNG.standard_normal(n) + 1j * RNG.standard_normal(n))


def rc_pulse(t, beta=0.35):
    t = np.asarray(t, float)
    out = np.sinc(t) * np.cos(np.pi * beta * t)
    den = 1 - (2 * beta * t) ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(np.abs(den) < 1e-9, np.pi / 4 * np.sinc(1 / (2 * beta)), out / den)
    return out


def received(c, n, snr):
    """n random symbols of c through noise: the samples and which land wrong."""
    tx = RNG.integers(0, len(c), n)
    r = c[tx] + awgn(n, snr)
    wrong = np.argmin(np.abs(r[:, None] - c[None, :]), axis=1) != tx
    return r, wrong


def draw_data() -> dict:
    """Every random draw, in one fixed order from one seed."""
    d = {}
    for snr in (14, 4):                                    # binary PAM
        n = 1500
        tx = 2 * RNG.integers(0, 2, n) - 1
        r = (tx + awgn(n, snr)).real
        d["pam", snr] = r, np.sign(r) != tx, RNG.uniform(-1, 1, n)
        print(f"  binary PAM SNR {snr} dB: {d['pam', snr][1].sum()} wrong in {n}")
    for key, c in (("antipodal", np.array([-1, 1], complex)),
                   ("orthogonal", np.array([1, 1j], complex))):
        d[key] = c, *received(c, 600, 6.0)
        print(f"  {key} SNR 6 dB: {d[key][2].sum()} wrong in 600")
    q = constellation("QPSK")
    for snr in (20, 10, 4):
        d["qpsk", snr] = received(q, 600, snr)
        print(f"  QPSK SNR {snr} dB: {d['qpsk', snr][1].sum()} wrong in 600")
    n = 500
    tx = q[RNG.integers(0, 4, n)]
    d["noise"] = tx + awgn(n, 14)
    d["phase"] = tx * np.exp(1j * np.radians(25)) + awgn(n, 24)
    d["freq"] = tx * np.exp(1j * 2 * np.pi * 0.004 * np.arange(n)) + awgn(n, 24)
    # Timing: raised-cosine pulses sampled 0.3 symbol away from their peaks.
    taps = rc_pulse(np.arange(-8, 9) + 0.3)
    d["timing"] = np.convolve(tx, taps, mode="same") + awgn(n, 24)
    return d


# ------------------------------------------------------------- the drawing ---
def bare(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def plane(ax, lim, names=("I", "Q"), size=14):
    """The I-Q plane: two gray axes with a name at the end of each."""
    bare(ax)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.plot([-lim, lim], [0, 0], color=RULE, lw=1.2, zorder=0)
    ax.plot([0, 0], [-lim, lim], color=RULE, lw=1.2, zorder=0)
    if names:
        ax.text(lim, -0.04 * lim, names[0], color=GRAY, ha="right", va="top", fontsize=size)
        ax.text(0.05 * lim, lim, names[1], color=GRAY, ha="left", va="top", fontsize=size)


def circle(ax, r=1.0):
    th = np.linspace(0, 2 * np.pi, 160)
    ax.plot(r * np.cos(th), r * np.sin(th), color=RULE, lw=1.2, ls=DASH, zorder=0)


def cloud(ax, r, wrong=None, s=7):
    wrong = np.zeros(len(r), bool) if wrong is None else wrong
    ax.scatter(r[~wrong].real, r[~wrong].imag, s=s, color=BLUE, alpha=0.5, lw=0, zorder=2)
    ax.scatter(r[wrong].real, r[wrong].imag, s=2.6 * s, color=PURPLE, lw=0, zorder=4)


def points(ax, c, s=70):
    ax.scatter(c.real, c.imag, s=s, color=NAVY, edgecolor="white", lw=1.3, zorder=5)


# ---------------------------------------------------------- three families ---
def families() -> None:
    bits = [1, 0, 1, 1]
    t = np.linspace(0, len(bits), 1601)
    b = np.array(bits + [bits[-1]])[t.astype(int)]
    waves = {
        "ask": (np.where(b == 1, 1.0, 0.35) * np.sin(2 * np.pi * 3 * t), ("tall", "short")),
        "psk": (np.where(b == 1, 1.0, -1.0) * np.sin(2 * np.pi * 3 * t), ("0°", "180°")),
        "fsk": (np.sin(2 * np.pi * np.where(b == 1, 5, 2) * t), ("fast", "slow")),
    }
    for key, (y, words) in waves.items():
        fig, ax = plt.subplots(figsize=(4.3, 2.75))
        bare(ax)
        ax.plot([0, 4], [0, 0], color=RULE, lw=1.1, zorder=0)
        ax.plot(t, y, color=BLUE, lw=2.1)
        for k in range(5):
            ax.plot([k, k], [-1.95, 1.75], color=RULE, lw=1.1, ls=DASH, zorder=0)
        for k, bit in enumerate(bits):
            ax.text(k + 0.5, 1.5, str(bit), ha="center", va="center", color=INK, fontsize=17, fontweight="bold")
            ax.text(k + 0.5, -1.62, words[1 - bit], ha="center", va="center", color=NAVY, fontsize=15)
        ax.set_xlim(-0.05, 4.05)
        ax.set_ylim(-1.95, 1.8)
        write(f"L03-family-{key}", fig)


# -------------------------------------------------------------- binary PAM ---
def binary_pam() -> None:
    bits = np.array([1, 0, 1, 1, 0, 0, 1, 0])
    a = 2 * bits - 1
    n = len(bits)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.0, 2.75), sharey=True,
                                  gridspec_kw={"width_ratios": [4.2, 1.25], "wspace": 0.1})
    t = np.repeat(np.arange(n + 1), 2)[1:-1]
    ax.plot(t, np.repeat(a, 2), color=BLUE, lw=2.6, solid_joinstyle="miter")
    mid = np.arange(n) + 0.5
    ax.scatter(mid, a, s=85, color=NAVY, edgecolor="white", lw=1.4, zorder=4)
    for m, b in zip(mid, bits):
        ax.text(m, 1.62, str(b), ha="center", va="center", color=INK, fontsize=17, fontweight="bold")
    ax.set_yticks([-1, 0, 1], ["−A", "0", "+A"], fontsize=16, color=INK)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(0, n + 0.05)
    ax.set_ylim(-1.75, 1.95)
    ax.text(n / 2, -1.7, "time", ha="center", va="center", color=GRAY, fontsize=15)
    # The samples slide across onto one vertical line: two points.
    bare(ax2)
    ax2.plot([0, 0], [-1.45, 1.45], color=RULE, lw=1.4, zorder=0)
    ax2.scatter([0, 0], [-1, 1], s=150, color=NAVY, edgecolor="white", lw=1.4, zorder=4)
    ax2.text(0.17, 1, "decide 1", va="center", color=INK, fontsize=16)
    ax2.text(0.17, -1, "decide 0", va="center", color=INK, fontsize=16)
    ax2.text(0.17, 0.12, "threshold", va="bottom", color=TEAL, fontsize=16)
    ax2.text(0, -1.7, "the samples", ha="center", va="center", color=GRAY, fontsize=15)
    ax2.set_xlim(-0.75, 1.05)
    ax.plot([0, n + 0.05], [0, 0], color=TEAL, lw=2, ls=DASH, zorder=1)
    ax2.plot([-0.75, 1.05], [0, 0], color=TEAL, lw=2, ls=DASH, zorder=1)
    for y in (-1, 1):
        ax2.add_patch(FancyArrowPatch((-0.7, y), (-0.14, y), arrowstyle="-|>", mutation_scale=16,
                                      color=GRAY, lw=1.5))
    write("L03-binary-pam", fig)


def pam_noise(d) -> None:
    # Each received sample is a dot at its value, spread up and down at random
    # so the dots do not pile on one another; the height means nothing.
    fig, axs = plt.subplots(2, 1, figsize=(6.2, 4.75), sharex=True, gridspec_kw={"hspace": 0.52})
    for ax, snr in zip(axs, (14, 4)):
        r, wrong, y = d["pam", snr]
        cloud(ax, r + 1j * y, wrong, s=6)
        points(ax, np.array([-1, 1], complex), s=110)
        ax.plot([0, 0], [-1.15, 1.15], color=TEAL, lw=2.2, zorder=3)
        bare(ax)
        ax.set_xlim(-3, 3)
        ax.set_ylim(-1.2, 1.2)
        ax.text(-3, 1.32, f"SNR = {snr} dB", color=INK, fontsize=16, fontweight="bold", va="bottom")
        ax.text(3, 1.32, f"{wrong.sum()} of {len(r)} on the wrong side", ha="right", va="bottom",
                color=PURPLE if wrong.any() else INK, fontsize=15)
        ax.plot([-3, 3], [-1.2, -1.2], color=GRAY, lw=1.2, clip_on=False)
        for x, name, col in ((-1, "−A", INK), (0, "0", TEAL), (1, "+A", INK)):
            ax.text(x, -1.34, name, ha="center", va="top", color=col, fontsize=16)
    axs[1].text(0, -1.85, "received sample", ha="center", va="top", color=GRAY, fontsize=14)
    write("L03-pam-noise", fig)


def binary_sets(d) -> None:
    for key in ("antipodal", "orthogonal"):
        c, r, wrong = d[key]
        fig, ax = plt.subplots(figsize=(4.9, 4.35))
        plane(ax, 2.0, names=None)
        ax.set_xlim(-2.75, 2.75)          # room for the axis names; both panels share a scale
        ax.set_ylim(-2.5, 2.4)
        if key == "orthogonal":
            ax.plot([-1.75, 2], [-1.75, 2], color=TEAL, lw=2.2, zorder=3)
            ax.text(2.06, 0, "tone 1", ha="left", va="center", color=GRAY, fontsize=15)
            ax.text(0, 2.06, "tone 2", ha="center", va="bottom", color=GRAY, fontsize=15)
            ax.text(-1.3, -1.05, "boundary", ha="right", va="center", color=TEAL, fontsize=15)
        else:
            ax.plot([0, 0], [-2, 2], color=TEAL, lw=2.2, zorder=3)
            ax.text(0.1, -1.9, "boundary", ha="left", va="bottom", color=TEAL, fontsize=15)
        cloud(ax, r, wrong)
        points(ax, c, s=90)
        ax.text(0, -2.3, f"{wrong.sum()} of {len(r)} on the wrong side", ha="center", va="center",
                color=PURPLE, fontsize=16)
        write(f"L03-{key}", fig)


# ------------------------------------------------------------- I and Q -------
I0, Q0 = 0.8, 0.6          # one symbol, drawn in both figures


def basis() -> None:
    t = np.linspace(0, 2, 500)
    rows = ((I0 * np.cos(2 * np.pi * t), PURPLE, "I cos(2πf t)"),
            (-Q0 * np.sin(2 * np.pi * t), TEAL, "−Q sin(2πf t)"),
            (I0 * np.cos(2 * np.pi * t) - Q0 * np.sin(2 * np.pi * t), BLUE, "s(t)"))
    fig, ax = plt.subplots(figsize=(6.2, 4.9))
    bare(ax)
    for k, (y, col, name) in enumerate(rows):
        y0 = -2.5 * k
        ax.plot([0, 2], [y0, y0], color=RULE, lw=1.2, zorder=0)
        ax.plot(t, y0 + y, color=col, lw=2.8)
        if k < 2:            # the subscript c, drawn small beside f
            i = name.index("f") + 1
            ax.text(2.07, y0, f"{name[:i]}$\\mathregular{{_c}}$ {name[i + 1:]}", color=col, fontsize=17, va="center")
        else:
            ax.text(2.07, y0, name, color=col, fontsize=17, va="center")
    ax.text(-0.09, -1.25, "+", ha="center", va="center", color=INK, fontsize=22)
    ax.text(-0.09, -3.75, "=", ha="center", va="center", color=INK, fontsize=22)
    ax.annotate("", xy=(2.0, -6.35), xytext=(0, -6.35),
                arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.text(2.07, -6.35, "time", color=GRAY, fontsize=14, va="center")
    ax.set_xlim(-0.16, 2.95)
    ax.set_ylim(-6.5, 1.0)
    write("L03-basis", fig)


def iq_point() -> None:
    fig, ax = plt.subplots(figsize=(5.0, 4.6))
    bare(ax)
    ax.set_aspect("equal")
    for xy in ((1.3, 0), (0, 1.12)):
        ax.annotate("", xy=xy, xytext=(-0.4 * (xy[0] > 0), -0.32 * (xy[1] > 0)),
                    arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.3, shrinkA=0, shrinkB=0), zorder=1)
    ax.text(1.3, -0.05, "cosine", ha="right", va="top", color=GRAY, fontsize=15)
    ax.text(-0.05, 1.1, "sine", ha="right", va="top", color=GRAY, fontsize=15)
    ax.plot([0, I0], [0, 0], color=PURPLE, lw=4, solid_capstyle="butt", zorder=2)
    ax.plot([I0, I0], [0, Q0], color=TEAL, lw=4, solid_capstyle="butt", zorder=2)
    ax.scatter([I0], [Q0], s=170, color=NAVY, edgecolor="white", lw=1.4, zorder=4)
    ax.text(I0 / 2, -0.05, "I", ha="center", va="top", color=PURPLE, fontsize=21, fontstyle="italic")
    ax.text(I0 + 0.05, Q0 / 2, "Q", ha="left", va="center", color=TEAL, fontsize=21, fontstyle="italic")
    ax.text(I0 + 0.02, Q0 + 0.08, "one symbol: (I, Q)", ha="center", va="bottom", color=NAVY, fontsize=17)
    ax.set_xlim(-0.42, 1.34)
    ax.set_ylim(-0.34, 1.16)
    write("L03-iq-point", fig)


# --------------------------------------------------------- constellations ---
MODS = {"BPSK": 1, "4-PAM": 2, "QPSK": 2, "8-PSK": 3}


def constellations() -> None:
    fig, axs = plt.subplots(1, 4, figsize=(12.0, 3.35), gridspec_kw={"wspace": 0.12})
    for ax, (m, bits) in zip(axs, MODS.items()):
        c = constellation(m)
        plane(ax, 1.5, size=15)
        circle(ax)
        # one pair of neighbors, the closest in the set
        pair = {"BPSK": (0, 1), "4-PAM": (2, 3), "QPSK": (0, 3), "8-PSK": (0, 1)}[m]
        p = c[list(pair)]
        ax.plot(p.real, p.imag, color=PURPLE, lw=4, solid_capstyle="butt", zorder=2)
        points(ax, c, s=130)
        ax.set_title("BPSK (2-PAM)" if m == "BPSK" else m, color=INK, fontsize=18, fontweight="bold", pad=5)
        ax.text(0, -1.78, f"{bits} bit{'s' if bits > 1 else ''} per symbol", ha="center", va="center",
                color=INK, fontsize=16)
        print(f"  {m:6s} {bits} bits, neighbor spacing {abs(p[0] - p[1]):.3f}")
    write("L03-constellations", fig)


def regions() -> None:
    c = constellation("QPSK")
    r = 0.26 + 1.14j
    fig, ax = plt.subplots(figsize=(5.0, 5.0))
    lim = 1.85
    plane(ax, lim, names=None)
    ax.add_patch(Rectangle((0, 0), lim, lim, fc=TINT, ec="none", lw=0, zorder=-1))
    ax.plot([-lim, lim], [0, 0], color=TEAL, lw=2.2, zorder=1)
    ax.plot([0, 0], [-lim, lim], color=TEAL, lw=2.2, zorder=1)
    k = int(np.argmin(np.abs(r - c)))
    for i, p in enumerate(c):
        near = i == k
        ax.plot([r.real, p.real], [r.imag, p.imag], color=PURPLE if near else GRAY,
                lw=3.4 if near else 1.4, ls="-" if near else DASH, zorder=2)
    points(ax, c, s=130)
    ax.scatter([r.real], [r.imag], s=90, color=BLUE, edgecolor="white", lw=1.3, zorder=5)
    ax.text(r.real + 0.08, r.imag + 0.07, "received sample", color=BLUE, fontsize=14, va="bottom")
    ax.text(0.86, 0.68, "nearest\npoint", color=PURPLE, fontsize=15, va="center", linespacing=1.1)
    ax.text(lim - 0.06, lim - 0.06, "decision region", color=NAVY, fontsize=14, ha="right", va="top")
    ax.text(0.07, -lim + 0.03, "boundary", color=TEAL, fontsize=15, ha="left", va="bottom")
    write("L03-regions", fig)


def qpsk_noise(d) -> None:
    c = constellation("QPSK")
    for snr in (20, 10, 4):
        r, wrong = d["qpsk", snr]
        fig, ax = plt.subplots(figsize=(3.9, 4.0))
        plane(ax, 2.0, names=None)
        ax.plot([-2, 2], [0, 0], color=TEAL, lw=1.9, zorder=3)
        ax.plot([0, 0], [-2, 2], color=TEAL, lw=1.9, zorder=3)
        cloud(ax, r, wrong)
        points(ax, c, s=80)
        ax.text(0, -2.25, f"{wrong.sum()} of {len(r)} wrong", ha="center", va="center",
                color=PURPLE if wrong.any() else INK, fontsize=16)
        write(f"L03-qpsk-{snr}db", fig)


# --------------------------------------------------------------- Gray 8-PSK ---
def labels_8psk() -> None:
    a = np.pi / 4 * np.arange(8)
    natural = list(range(8))
    gray = [i ^ (i >> 1) for i in range(8)]
    print("  8-PSK Gray labels around the circle:", [f"{g:03b}" for g in gray])
    for name, code in (("L03-gray-blank", None), ("L03-gray-natural", natural), ("L03-gray-8psk", gray)):
        fig, ax = plt.subplots(figsize=(4.7, 4.3))
        plane(ax, 1.62, names=None)
        circle(ax)
        if code:                       # the pair between 135° and 180° in both
            flips = bin(code[3] ^ code[4]).count("1")
            ax.plot(np.cos(a[3:5]), np.sin(a[3:5]), color=PURPLE, lw=5, solid_capstyle="butt", zorder=2)
            ax.text(-0.72, 0.3, f"{flips} bit{'s' if flips > 1 else ''}\nchange{'' if flips > 1 else 's'}",
                    color=PURPLE, fontsize=15, ha="left", va="center", linespacing=1.1)
        ax.scatter(np.cos(a), np.sin(a), s=130, color=NAVY, edgecolor="white", lw=1.3, zorder=3)
        for i in range(8):
            x, y = 1.36 * np.cos(a[i]), 1.3 * np.sin(a[i])
            if code or i == 0:
                marked = code and i in (3, 4)
                ax.text(x, y, f"{(code or natural)[i]:03b}", ha="center", va="center",
                        color=PURPLE if marked else INK, fontsize=19, fontweight="bold")
            else:
                ax.add_patch(Rectangle((x - 0.24, y - 0.13), 0.48, 0.26, fc="none", ec=GRAY, lw=1.3, ls=DASH))
        write(name, fig)


# ------------------------------------------------------------- impairments ---
def impairments(d) -> None:
    c = constellation("QPSK")
    for key in ("noise", "phase", "freq", "timing"):
        fig, ax = plt.subplots(figsize=(3.3, 3.3))
        plane(ax, 1.85, names=None)
        cloud(ax, d[key], s=8)
        ax.scatter(c.real, c.imag, s=80, facecolor="none", edgecolor=NAVY, lw=2, zorder=5)
        if key in ("phase", "freq"):
            # the rotation: 25° for the phase offset, without end for the frequency offset
            th = np.radians(np.linspace(45, 70, 30) if key == "phase" else np.linspace(-20, 290, 90))
            rad = 1.42
            ax.plot(rad * np.cos(th), rad * np.sin(th), color=PURPLE, lw=2.6, zorder=4)
            e, tan = rad * np.exp(1j * th[-1]), 1j * np.exp(1j * th[-1])
            tip = e + 0.2 * tan
            ax.add_patch(FancyArrowPatch((e.real, e.imag), (tip.real, tip.imag), arrowstyle="-|>",
                                         mutation_scale=18, color=PURPLE, lw=0, shrinkA=0, shrinkB=0, zorder=4))
            if key == "phase":
                ax.text(1.0, 1.42, "25°", color=PURPLE, fontsize=17, ha="left", va="center")
        write(f"L03-imp-{key}", fig)



def assignment() -> None:
    """Run the notebook's setup, functions, and Part 1 cells as they ship."""
    nb = json.loads((ROOT / "book/extras/notebooks/L03-constellation-noise.ipynb").read_text(encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    ns: dict = {}
    plt.rcParams["text.color"] = INK        # the dark palette swaps INK, not black
    show, plt.show = plt.show, lambda: None
    try:
        for src in cells[:3]:
            exec(src, ns)
    finally:
        plt.show = show
    write("L03-assignment", plt.gcf())


if __name__ == "__main__":
    data = draw_data()
    families()
    binary_pam()
    pam_noise(data)
    binary_sets(data)
    basis()
    iq_point()
    constellations()
    regions()
    qpsk_noise(data)
    labels_8psk()
    impairments(data)
    assignment()
