#!/usr/bin/env python3
"""L12 figures (CW).

  L12-key-carrier    : the key for the letter A, times a carrier, is the CW
                       signal: the carrier while the key is down.
  L12-paris-timing   : the word PARIS keyed on a grid of Morse units, with a
                       dit, a dah, and the 1-, 3-, and 7-unit gaps labeled;
                       50 units in all, the PARIS standard behind WPM.
  L12-product-detector: where the carrier sits after each move of the
                       receiver: 5 kHz in the band, 0 Hz after the Xlating
                       filter, 700 Hz after the BFO, inside the CW filter;
                       and where a 40 Hz tuning error puts it.
  L12-threshold      : the link's envelope at a noise amplitude of 1, with the
                       Threshold block's two levels at thr = 0.3, and the key.
  L12-decoder-windows: how the L12 decoder sorts what it measures: a mark
                       under 2 units is a dit and a longer one a dah; a space
                       under 2 units stays inside the letter, 2 to 5 ends
                       the letter, and 5 or more ends the word.
  L12-vor-waterfall  : a VOR's channel, simulated: an AM carrier with "ECE"
                       keyed as a 1020 Hz tone, so each mark is a dash 1020 Hz
                       either side of the carrier.
  L12-lab-job        : Assignment 12's job: a line goes through the keyer, the
                       PlutoSDR, a cable, and the receiver to the cadet's own
                       decoder, in purple.

Color, the same in every figure: navy is the signal; a dah is purple and a
dit teal, as in L11; in the receiver figures purple is what the step points at
(the tone, the on level) and teal the second thing to tell apart (the mistuned
tone, the off level).

The GNU Radio screenshots are not generated here. They are GNU Radio's own
windows under Xvfb at twice the usual pixel density, in GNU Radio's colors.
L12-link-*.png, L12-thr-*.png, L12-bw-*.png, L12-tx-clicks.png, and
L12-assignment-start.png are the running flowgraphs' plots and Received label,
sized to read from the back of a room, with the sliders left off. In
L12-chain-*.png the blocks of a flowgraph are moved closer together and the
variables are cropped off. The ones that show
decoded text were made with the finished decoder, which is not in this public
repo. L12-assignment-start is the flowgraph a cadet downloads, with its decoder
still empty.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l12_figures.py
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

# As in l11_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

MORSE = {"A": ".-", "C": "-.-.", "E": ".", "F": "..-.", "I": "..", "P": ".--.", "R": ".-.", "S": "...", "U": "..-"}


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def units(msg):
    """The Morse Keyer's list: one 0 or 1 per unit, each word ending in 7 zeros."""
    u = []
    for word in msg.split():
        for c in word:
            for s in MORSE[c]:
                u += [1] * (1 if s == "." else 3) + [0]
            u += [0, 0]
        u += [0] * 4
    return np.array(u, float)


def shaped_key(u, spu, m):
    """Hard keying filtered with a half-sine of m samples: the keyer's raised-cosine edges."""
    n = int(round(len(u) * spu))
    key = u[np.minimum((np.arange(n) / spu).astype(int), len(u) - 1)]
    h = np.sin(np.pi * (np.arange(m) + 0.5) / m)
    return np.roll(np.real(np.fft.ifft(np.fft.fft(key) * np.fft.fft(h / h.sum(), n))), -(m // 2))


def firdes(fs, lo, hi, tw):
    """GNU Radio's firdes low_pass (lo = 0) or band_pass with a Hamming window."""
    n = int(53 * fs / (22 * tw)) | 1
    k = np.arange(n) - n // 2
    h = (2 * hi / fs * np.sinc(2 * hi / fs * k) - 2 * lo / fs * np.sinc(2 * lo / fs * k)) * np.hamming(n)
    return h / np.abs(np.sum(h * np.exp(-2j * np.pi * (0 if lo == 0 else (lo + hi) / 2) / fs * k)))


def key_carrier():
    spu = 200
    key = shaped_key(np.r_[0, [1, 0, 1, 1, 1], 0], spu, 24)
    t = np.arange(key.size) / spu
    car = np.cos(2 * np.pi * 5 * t)
    fig, axs = plt.subplots(1, 3, figsize=(13.4, 2.5), gridspec_kw=dict(wspace=0.28))
    for ax, y, name in zip(axs, (key, car, key * car), ("the key: 1 or 0", "the carrier", "the CW signal")):
        ax.axis("off")
        ax.plot([0, 7], [0, 0], color=RULE, lw=1.2)
        ax.plot(t, y, color=NAVY, lw=2.6)
        ax.set_xlim(0, 7); ax.set_ylim(-1.9, 1.75)
        ax.text(3.5, 1.4, name, ha="center", va="bottom", fontsize=18, color=INK)
    k = axs[0]
    k.text(1.5, -0.18, "dit", ha="center", va="top", fontsize=17, color=TEAL)
    k.text(4.5, -0.18, "dah", ha="center", va="top", fontsize=17, color=PURPLE)
    for a, b, sym in ((axs[0], axs[1], "×"), (axs[1], axs[2], "=")):
        x = (a.get_position().x1 + b.get_position().x0) / 2
        fig.text(x, 0.47, sym, ha="center", va="center", fontsize=30, color=INK)
    write("L12-key-carrier", fig)


def paris_timing():
    marks, letters, t = [], [], 0
    for c in "PARIS":
        c0 = t
        for k, s in enumerate(MORSE[c]):
            n = 1 if s == "." else 3
            marks.append((t, n))
            t += n + (1 if k < len(MORSE[c]) - 1 else 0)
        letters.append((c, c0, t))
        t += 3 if c != "S" else 7
    total = t
    assert total == 50 and len(marks) == 14
    fig, ax = plt.subplots(figsize=(13.4, 3.7))
    ax.set_xlim(-0.3, total + 0.3); ax.set_ylim(-2.35, 2.0); ax.axis("off")
    for u in range(total + 1):
        ax.plot([u, u], [-0.08, 1.05], color=RULE, lw=0.9, zorder=0)
    for x0, n in marks:
        ax.add_patch(Rectangle((x0, 0), n, 1, fc=TEAL if n == 1 else PURPLE, ec="none"))
    ax.plot([0, total], [0, 0], color=GRAY, lw=1.2)
    for c, a, b in letters:
        ax.text((a + b) / 2, 1.5, c, ha="center", va="center", color=INK, fontsize=22)

    def span(a, b, y, text, col):
        ax.annotate("", xy=(a, y), xytext=(b, y),
                    arrowprops=dict(arrowstyle="|-|,widthA=0.25,widthB=0.25", color=col, lw=1.6, shrinkA=0, shrinkB=0))
        ax.text((a + b) / 2, y - 0.24, text, ha="center", va="top", color=col, fontsize=17, linespacing=1.15)
    span(0, 1, -0.4, "dit\n1", TEAL)
    span(2, 5, -0.4, "dah\n3", PURPLE)
    b_a, b_b = letters[0][2], letters[1][1]
    span(b_a, b_b, -0.4, "between\nletters 3", INK)
    r0 = letters[2][1]
    span(r0 + 1, r0 + 2, -0.4, "inside a\nletter 1", INK)
    s_end = letters[-1][2]
    span(s_end, s_end + 7, -0.4, "between\nwords 7", INK)
    write("L12-paris-timing", fig)


def product_detector():
    fig, axs = plt.subplots(3, 1, figsize=(6.4, 6.0), gridspec_kw=dict(hspace=1.0))
    titles = ("the received band", "after the Xlating filter", "after the BFO, 700 Hz")

    def line(ax, x, col, h=1.0):
        ax.plot([x, x], [0, h], color=col, lw=4, solid_capstyle="butt")
    for ax, ti in zip(axs, titles):
        ax.spines["left"].set_visible(False); ax.set_yticks([]); ax.set_ylim(0, 1.45)
        ax.set_title(ti, loc="left", fontsize=17, color=INK, pad=5)
        ax.tick_params(labelsize=16)
    a, b, c = axs
    a.set_xlim(-16000, 16000); a.set_xticks([-16000, 0, 5000, 16000]); a.set_xticklabels(["−16", "0", "5", "16 kHz"])
    line(a, 5000, NAVY)
    a.text(5600, 1.02, "carrier", color=NAVY, fontsize=17, va="center")
    for ax in (b, c):
        ax.set_xlim(-300, 1000); ax.set_xticks([0, 700]); ax.set_xticklabels(["0", "700 Hz"])
    line(b, 0, PURPLE); line(b, 40, TEAL)
    c.add_patch(Rectangle((600, 0), 200, 1.25, fc=TINT, ec=RULE, lw=1.4))
    c.text(585, 0.92, "CW filter", ha="right", va="center", color=INK, fontsize=17)
    line(c, 700, PURPLE); line(c, 740, TEAL)
    b.text(-20, 1.02, "tuned", ha="right", va="center", color=PURPLE, fontsize=17)
    b.text(62, 1.02, "tuned 40 Hz low", ha="left", va="center", color=TEAL, fontsize=17)
    write("L12-product-detector", fig)


def envelope(noise=1.0, bw=200.0, seed=3):
    """The link of L12-cw-link.grc in NumPy, from the keyer to the 1 kHz envelope."""
    fs, bfo, u = 32000, 700, units("USAFA ECE")
    key = shaped_key(u, 1.2 / 20 * fs, 160)
    n = np.arange(key.size)
    rng = np.random.default_rng(seed)
    x = key * np.exp(2j * np.pi * 5000 / fs * n) + noise * (rng.normal(size=n.size) + 1j * rng.normal(size=n.size)) / np.sqrt(2)
    x = np.convolve(x * np.exp(-2j * np.pi * 5000 / fs * n), firdes(fs, 0, 600, 400), "same")[::4]
    y = np.real(x * np.exp(2j * np.pi * bfo / 8000 * np.arange(x.size)))
    y = np.convolve(y, firdes(8000, bfo - bw / 2, bfo + bw / 2, max(bw / 4, 25)), "same")
    env = np.convolve(np.abs(y), firdes(8000, 0, 100, 100), "same")[::8]
    return env, u


def threshold():
    env, _ = envelope()
    on, off, k, key = 0.36, 0.24, 0, []
    for v in env:
        k = 1 if v > on else 0 if v < off else k
        key.append(k)
    a, b = 1360, 2700                             # "FA" of USAFA
    t = np.arange(b - a)
    fig, axs = plt.subplots(2, 1, figsize=(6.4, 5.0), sharex=True, gridspec_kw=dict(height_ratios=[2.5, 1], hspace=0.22))
    ax = axs[0]
    ax.plot(t, env[a:b], color=NAVY, lw=2.0)
    ax.axhline(on, color=PURPLE, lw=2, ls=(0, (5, 3))); ax.axhline(off, color=TEAL, lw=2, ls=(0, (5, 3)))
    ax.set_ylim(0, 0.9); ax.set_yticks([0, 0.24, 0.36, 0.64]); ax.set_xlim(0, b - a + 260)
    ax.get_yticklabels()[1].set_color(TEAL); ax.get_yticklabels()[2].set_color(PURPLE)
    ax.set_ylabel("envelope", fontsize=16)
    ax.text(b - a + 25, on + 0.02, "on level", ha="left", va="bottom", color=PURPLE, fontsize=15)
    ax.text(b - a + 25, off - 0.02, "off level", ha="left", va="top", color=TEAL, fontsize=15)
    axs[1].plot(t, key[a:b], color=NAVY, lw=2.4, drawstyle="steps-post")
    axs[1].set_ylim(-0.12, 1.25); axs[1].set_yticks([0, 1]); axs[1].set_ylabel("key", fontsize=16)
    axs[1].set_xticks(range(0, 1201, 300)); axs[1].set_xlabel("time (ms)", fontsize=16)
    write("L12-threshold", fig)


def decoder_windows():
    fig, axs = plt.subplots(1, 2, figsize=(13.4, 2.45), gridspec_kw=dict(wspace=0.09))
    rows = [("a mark", [(0.3, 2, "dit", TEAL), (2, 8, "dah", PURPLE)], [1, 3]),
            ("a space", [(0.3, 2, "inside\na letter", INK), (2, 5, "ends the\nletter", INK), (5, 8, "ends the\nword", INK)], [1, 3, 7])]
    for ax, (name, spans, ideal) in zip(axs, rows):
        ax.set_xlim(0, 8); ax.set_ylim(0, 1); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.set_xticks(range(9)); ax.tick_params(labelsize=15)
        ax.set_xlabel(f"length of {name}, in units", fontsize=17, color=INK, labelpad=4)
        ax.add_patch(Rectangle((0, 0), 0.3, 1, fc=RULE, ec="none"))
        for a, b, lab, col in spans:
            ax.add_patch(Rectangle((a, 0), b - a, 1, fc=TINT, ec="none"))
            ax.text((a + b) / 2, 0.68, lab, ha="center", va="center", color=col, fontsize=18, linespacing=1.05)
        for x in ideal:
            ax.plot([x], [0.17], "o", ms=11, color=NAVY)
        for a, *_ in spans[1:]:
            ax.plot([a, a], [0, 1.08], color=INK, lw=2, ls=(0, (4, 3)), clip_on=False)
    write("L12-decoder-windows", fig)


def vor_waterfall():
    """The channel waterfall of L12-vor-pluto.grc, simulated: "ECE" at 8 WPM."""
    fs, wpm = 4096, 8
    u = np.r_[np.zeros(4), units("ECE")]
    key = np.repeat(u, int(round(1.2 / wpm * fs)))
    t = np.arange(key.size) / fs
    rng = np.random.default_rng(5)
    x = 1 + 0.3 * key * np.cos(2 * np.pi * 1020 * t) + 0.16 * (rng.normal(size=t.size) + 1j * rng.normal(size=t.size))
    nf = 256
    fr = x[: x.size // nf * nf].reshape(-1, nf) * np.blackman(nf)
    p = 20 * np.log10(np.abs(np.fft.fftshift(np.fft.fft(fr, axis=1), axes=1)) + 1e-9)
    p -= p.max()
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    cm = LinearSegmentedColormap.from_list("w", ["#ffffff", "#b9d2e5", BLUE, "#002b50"])
    im = ax.imshow(p, aspect="auto", origin="lower", cmap=cm, vmin=-44, vmax=-10, interpolation="nearest",
                   extent=[-fs / 2, fs / 2, 0, fr.shape[0] * nf / fs])
    im.set_rasterized(True)
    ax.set_xlim(-1700, 1700); ax.set_xticks([-1020, 0, 1020]); ax.set_xticklabels(["−1020", "0", "+1020"])
    ax.get_xticklabels()[0].set_color(PURPLE); ax.get_xticklabels()[2].set_color(PURPLE)
    ax.tick_params(labelsize=15)
    ax.set_xlabel("Hz from the carrier", fontsize=16); ax.set_ylabel("time (s)", fontsize=16)
    ax.set_title("Simulated", loc="right", fontsize=15, color=GRAY)
    ax.spines[["top", "right"]].set_visible(True)
    write("L12-vor-waterfall", fig)


def lab_job():
    fig, ax = plt.subplots(figsize=(11.0, 5.4))
    ax.set_xlim(0, 15.4); ax.set_ylim(0.2, 7.8); ax.axis("off")
    arrow = dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0)
    for x, y, s, col in ((0.2, 5.2, "your line", NAVY), (5.6, 5.2, "Morse\nKeyer", NAVY), (11.0, 5.2, "PlutoSDR\nTX", NAVY),
                         (11.0, 0.8, "PlutoSDR\nRX", NAVY), (5.6, 0.8, "receiver", NAVY), (0.2, 0.8, "your\ndecoder", PURPLE)):
        ax.add_patch(FancyBboxPatch((x, y), 4.2, 2.0, boxstyle="round,pad=0,rounding_size=0.25", fc=TINT, ec=col, lw=2.2))
        ax.text(x + 2.1, y + 1.0, s, ha="center", va="center", color=INK, fontsize=22, linespacing=1.25)
    for a, b in (((4.4, 6.2), (5.56, 6.2)), ((9.8, 6.2), (10.96, 6.2)), ((11.0, 1.8), (9.84, 1.8)), ((5.6, 1.8), (4.44, 1.8))):
        ax.annotate("", xy=b, xytext=a, arrowprops=arrow)
    ax.annotate("", xy=(2.3, 5.16), xytext=(2.3, 2.8), arrowprops={**arrow, "ls": (0, (4, 3))})
    ax.text(2.6, 4.0, "the same?", ha="left", va="center", color=INK, fontsize=21)
    ax.plot([13.1, 13.1], [2.8, 5.2], color=INK, lw=5, solid_capstyle="butt")
    ax.text(12.8, 4.0, "cable, 915 MHz", ha="right", va="center", color=INK, fontsize=21)
    write("L12-lab-job", fig)


if __name__ == "__main__":
    for f in (key_carrier, paris_timing, product_detector, threshold, decoder_windows, vor_waterfall, lab_job):
        f()
    for bw, nz in ((200, 1), (200, 6), (1000, 6), (50, 6)):   # the space and mark levels the page quotes
        e, u = envelope(nz, bw)
        k = u[np.minimum((np.arange(e.size) / 60).astype(int), len(u) - 1)]
        q = (np.arange(e.size) % 60 > 25) & (np.arange(e.size) % 60 < 40)
        print(f"noise {nz}, {bw} Hz: space {e[q & (k == 0)].mean():.2f}, mark {e[q & (k == 1)].mean():.2f}")
