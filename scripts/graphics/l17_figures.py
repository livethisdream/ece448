#!/usr/bin/env python3
"""L17 figures (RF reverse engineering).

  L17-process      : the five steps of the 2025 lesson, one picture each: find
                     the carrier, identify the modulation, identify the
                     encoding, build an encoder, transmit.
  L17-tune-low     : where the Pluto tunes to look for a 433.92 MHz device:
                     200 kHz low, so its DC spike misses the signal.
  L17-mod-*        : the envelope and the waterfall of OOK, FSK, and PSK.
  L17-enc-*        : the bits 1 0 1 1 keyed three ways: pulse width, pulse
                     distance, and Manchester.
  L17-frame        : one frame of the Simulated fan remote's Light button: the
                     on and off chips, the bits, and the three fields.
  L17-hunter       : the first frame of each real Hunter remote recording,
                     L17-hunter-{0011,1001,1010}.sigmf-data, lined up bit by bit.
  L17-noise-*      : the same frame in weak and strong noise, read as the Chip
                     Reader reads it, with the groups it breaks.
  L17-transmit     : the encoder on one PlutoSDR, a cable, and a second
                     PlutoSDR that records it.
  L17-lab-job      : the L17 Lab's job: encoder, transmitter, cable, receiver.
  L17-sigid        : spectrograms of the three Simulated SigID recordings,
                     book/extras/grc/L17-sigid-{a,b,c}.sigmf-data, made by
                     L17-sigid-gen.grc (rasterized PNG).

Color: navy is the signal. In L17-lab-job purple is what
the cadet sends and teal what receives it. In L17-enc-* and L17-noise-* a bit that is 1 is
purple and a bit that is 0 teal; in L17-frame the command is purple and the
check teal; in L17-hunter the command is purple and the address teal; in L17-tune-low and L17-transmit purple is the device's signal and
teal the Pluto's own spike or the second Pluto.

The GNU Radio screenshots are not generated here. They are GNU Radio's own
windows under Xvfb at twice the usual pixel density, in GNU Radio's colors.
L17-find, L17-env-*, L17-run, L17-same-*, and L17-buttons are the running
flowgraphs' plots and labels, with the sliders left off. In L17-chain-*.png
the blocks of a flowgraph are moved closer together and the variables are
cropped off. L17-buttons was made with a finished decoder, which is not in this
public repo.

The retired deck keeps its own older copies in book/extras/slides; this script
does not write there.

    python3 scripts/graphics/l17_figures.py
"""

from __future__ import annotations

import io
import json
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

# The Simulated fan remote, as L17-fan-remote-gen.grc makes it
ADDR, LIGHT = 0xA6, 0x1
PWM = {0: [1, 0, 0], 1: [1, 1, 0]}


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def light_bits():
    word = ADDR << 8 | LIGHT << 4 | (LIGHT ^ 0xF)
    return [(word >> (15 - i)) & 1 for i in range(16)]


def steps_xy(chips):
    x, y = [0], [0]
    for k, c in enumerate(chips):
        x += [k, k + 1]; y += [c, c]
    return np.array(x + [len(chips)], float), np.array(y + [0], float)


def process():
    fig, ax = plt.subplots(figsize=(13.4, 3.5))
    ax.set_xlim(0, 10); ax.set_ylim(-0.62, 2.0); ax.axis("off")
    names = ["Find the carrier", "Identify the\nmodulation", "Identify the\nencoding", "Build an encoder", "Transmit"]
    for i, name in enumerate(names):
        x = 0.1 + 2 * i
        ax.add_patch(FancyBboxPatch((x + 0.02, 0.72), 1.56, 1.2, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc="none", ec=RULE, lw=1.8))
        ax.text(x + 0.8, 0.52, name, ha="center", va="top", color=INK, fontsize=18, linespacing=1.1)
        if i < 4:
            ax.annotate("", xy=(x + 1.98, 1.32), xytext=(x + 1.62, 1.32),
                        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    u = np.linspace(0, 1.3, 400)
    f = 0.95 + 0.72 * np.exp(-((u - 0.85) / 0.05) ** 2) + 0.03 * np.sin(97 * u) * np.cos(61 * u)
    ax.plot(0.25 + u, f, color=NAVY, lw=2.4)
    key = (np.interp(u, [0, .1, .1001, .5, .5001, .7, .7001, .9, .9001, 1.3], [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]))
    ax.plot(2.25 + u, 1.32 + 0.42 * key * np.sin(2 * np.pi * 14 * u), color=NAVY, lw=2.0)
    ax.text(4.9, 1.52, "110 100", ha="center", va="center", color=NAVY, fontsize=19)
    for x, s in ((4.62, "1"), (5.18, "0")):
        ax.text(x, 1.1, s, ha="center", va="center", color=NAVY, fontsize=19)
    for a, b in ((6.28, 1.4), (6.74, 1.4), (7.2, 1.4)):
        ax.add_patch(Rectangle((a, b - 0.24), 0.32, 0.36, fc=TINT, ec=NAVY, lw=1.8))
    for a in (6.6, 7.06):
        ax.plot([a, a + 0.14], [1.34, 1.34], color=NAVY, lw=2)
    ax.plot([8.9, 8.9], [0.92, 1.5], color=NAVY, lw=3)
    for r in (0.2, 0.4, 0.6):
        t = np.linspace(-0.75, 0.75, 60)
        ax.plot(8.92 + 0.92 * r * np.cos(t), 1.5 + 0.55 * r * np.sin(t), color=NAVY, lw=2.2)
        ax.plot(8.88 - 0.92 * r * np.cos(t), 1.5 + 0.55 * r * np.sin(t), color=NAVY, lw=2.2)
    for a, b, lab in ((0.1, 5.7, "from the recording"), (6.1, 9.7, "back to a signal")):
        ax.plot([a, a, b, b], [-0.12, -0.2, -0.2, -0.12], color=GRAY, lw=1.6)
        ax.text((a + b) / 2, -0.28, lab, ha="center", va="top", color=GRAY, fontsize=17)
    write("L17-process", fig)


def tune_low():
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    f = np.linspace(433.42, 434.12, 1400)
    rng = np.random.default_rng(4)
    base = 0.09 + 0.018 * rng.normal(size=f.size)
    sig = 0.62 * np.exp(-np.abs(f - 433.92) / 0.012)
    ax.plot(f, base, color=NAVY, lw=1.4)
    m = np.abs(f - 433.92) < 0.06
    ax.plot(f[m], (base + sig)[m], color=PURPLE, lw=2.4)
    ax.plot([433.72, 433.72], [0.07, 0.9], color=TEAL, lw=4)
    ax.set_ylim(0, 1.35); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlim(433.5, 434.08)
    ax.set_xticks([433.72, 433.92]); ax.set_xticklabels(["433.72", "433.92 MHz"], fontsize=17)
    ax.get_xticklabels()[0].set_color(TEAL); ax.get_xticklabels()[1].set_color(PURPLE)
    ax.text(433.71, 0.62, "DC spike,\nwhere we\ntune", ha="right", va="center", color=TEAL, fontsize=17, linespacing=1.15)
    ax.text(433.945, 0.5, "a remote", ha="left", va="center", color=PURPLE, fontsize=17)
    ax.annotate("", xy=(433.92, 1.03), xytext=(433.72, 1.03), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text(433.82, 1.08, "200 kHz", ha="center", va="bottom", color=INK, fontsize=17)
    write("L17-tune-low", fig)


def modulations():
    """Each signal carries 1 0 1 1 0 1 0 0: its envelope, and its waterfall turned to run left to right."""
    bits = [1, 0, 1, 1, 0, 1, 0, 0]
    t = np.linspace(0, 8, 1601)
    b = np.array(bits)[np.minimum(t.astype(int), 7)]
    for tag, env in (("ook", b.astype(float)), ("fsk", np.ones_like(t)), ("psk", np.ones_like(t))):
        fig, (a, w) = plt.subplots(2, 1, figsize=(4.6, 4.2), gridspec_kw=dict(hspace=0.55))
        x, y = np.r_[0, t, 8], np.r_[0, env, 0]
        a.plot(x if tag == "ook" else t, y if tag == "ook" else env, color=NAVY, lw=2.8)
        a.set_ylim(-0.08, 1.25); a.set_yticks([0, 1]); a.set_yticklabels(["off", "on"], fontsize=17)
        a.set_title("envelope", loc="left", fontsize=18, color=INK, pad=5)
        w.set_title("frequency", loc="left", fontsize=18, color=INK, pad=5)
        w.set_ylim(-1, 1); w.set_yticks([])
        for k, v in enumerate(bits):
            if tag == "ook":
                if v:
                    w.add_patch(Rectangle((k, -0.16), 1, 0.32, fc=NAVY, ec=NAVY, lw=0.8))
            elif tag == "fsk":
                w.add_patch(Rectangle((k, 0.34 if v else -0.66), 1, 0.32, fc=NAVY, ec=NAVY, lw=0.8))
        if tag == "psk":
            w.add_patch(Rectangle((0, -0.3), 8, 0.6, fc=NAVY, ec="none"))
        for ax in (a, w):
            ax.set_xlim(0, 8); ax.set_xticks([])
        w.set_xlabel("time", fontsize=17)
        write(f"L17-mod-{tag}", fig)


def encodings():
    bits = [1, 0, 1, 1]
    for tag, pat, span in (("width", {0: [1, 0, 0], 1: [1, 1, 0]}, 12), ("distance", {0: [1, 0], 1: [1, 0, 0, 0]}, 14),
                           ("manchester", {0: [0, 1], 1: [1, 0]}, 8)):
        fig, ax = plt.subplots(figsize=(4.8, 2.6))
        ax.axis("off")
        x0 = 0
        chips = sum((pat[b] for b in bits), [])
        ax.plot(*steps_xy(chips), color=NAVY, lw=2.6, solid_joinstyle="miter")
        for b in bits:
            n = len(pat[b])
            col = PURPLE if b else TEAL
            ax.plot([x0, x0], [-0.1, 1.72], color=RULE, lw=1.6, zorder=0)
            ax.text(x0 + n / 2, 1.46, str(b), ha="center", va="center", color=col, fontsize=22)
            for k, c in enumerate(pat[b]):
                ax.text(x0 + k + 0.5, -0.32, str(c), ha="center", va="center", color=col, fontsize=17)
            x0 += n
        ax.plot([x0, x0], [-0.1, 1.72], color=RULE, lw=1.6, zorder=0)
        ax.set_xlim(-0.15, span + 0.15); ax.set_ylim(-0.6, 1.75)
        write(f"L17-enc-{tag}", fig)


def frame():
    bits = light_bits()
    chips = sum((PWM[b] for b in bits), [])
    fig, ax = plt.subplots(figsize=(13.4, 3.7))
    x, y = steps_xy(chips)
    ax.plot(x * 0.4, y, color=NAVY, lw=2.4)
    fields = [(0, 8, "address 0xA6", NAVY), (8, 12, "command 0x1", PURPLE), (12, 16, "check 0xE", TEAL)]
    for i, b in enumerate(bits):
        ax.plot([i * 1.2] * 2, [0, 1.12], color=RULE, lw=1.2, zorder=0)
        ax.text(i * 1.2 + 0.6, 1.36, str(b), ha="center", va="center", color=[c for a, z, _, c in fields if a <= i < z][0], fontsize=22)
    ax.plot([19.2] * 2, [0, 1.12], color=RULE, lw=1.2, zorder=0)
    for a, b, label, color in fields:
        ax.plot([a * 1.2 + 0.1, b * 1.2 - 0.1], [1.7, 1.7], color=color, lw=3)
        ax.text((a + b) * 0.6, 1.82, label, ha="center", va="bottom", color=color, fontsize=20)
    ax.set_xlim(-0.1, 19.4); ax.set_ylim(-0.1, 2.3)
    ax.set_yticks([0, 1]); ax.set_yticklabels(["off", "on"], fontsize=17)
    ax.set_xticks([0, 4.8, 9.6, 14.4, 19.2], ["0", "4.8", "9.6", "14.4", "19.2"]); ax.tick_params(axis="x", labelsize=17)
    ax.set_xlabel("time (ms)", fontsize=18)
    ax.spines["left"].set_visible(False)
    ax.text(19.35, -0.62, "Simulated", ha="right", va="center", color=GRAY, fontsize=16)
    write("L17-frame", fig)


def hunter():
    """The first frame of each real recording: envelope, bits, and fields."""
    fs, rows = 960e3, ("0011", "1001", "1010")
    fig, ax = plt.subplots(figsize=(13.4, 5.0))
    for k, name in enumerate(rows):
        x = np.fromfile(ROOT / f"book/extras/grc/L17-hunter-{name}.sigmf-data", np.complex64)[:int(0.05 * fs)]
        env = np.convolve(np.abs(x), np.ones(40) / 40, "same")
        on = (env > 0.15).astype(int)
        up, down = np.flatnonzero(np.diff(on) == 1)[:13], np.flatnonzero(np.diff(on) == -1)[:13]
        bit = np.median(np.diff(down))
        bits = ["1" if b - a < bit / 2 else "0" for a, b in zip(up, down)]
        start = down[0] - bit                      # every bit ends on a falling edge
        i = np.arange(int(start), int(start + 13 * bit) + 1, 6)
        base = 2 * (2 - k)
        ax.plot((i - start) / bit, base + env[i] / env[i].max(), color=NAVY, lw=2)
        for n, b in enumerate(bits):
            color = TEAL if 2 <= n < 6 else PURPLE if n >= 6 else INK
            ax.text(n + 0.5, base + 1.32, b, ha="center", va="center", color=color, fontsize=22)
        ax.text(-0.25, base + 0.45, f"switches\n{name}", ha="right", va="center", color=INK, fontsize=17)
        print(name, "".join(bits), f"{1e3 * bit / fs:.3f} ms")
    for n in range(14):
        ax.plot([n, n], [0, 5.1], color=RULE, lw=1, zorder=0)
    for a, b, label, color in ((0, 2, "start", INK), (2, 6, "address", TEAL), (6, 13, "command", PURPLE)):
        ax.plot([a + 0.1, b - 0.1], [5.75, 5.75], color=color, lw=3)
        ax.text((a + b) / 2, 5.87, label, ha="center", va="bottom", color=color, fontsize=20)
    ax.set_xlim(-1.9, 13.1); ax.set_ylim(-0.1, 6.5); ax.axis("off")
    write("L17-hunter", fig)


def noise():
    """The last eight bits of the Light frame, command and check, as pulse-decoder.html and the Chip Reader read them."""
    chips = np.repeat(sum((PWM[b] for b in light_bits()), []), 80)
    chips = np.r_[np.zeros(60), chips, np.zeros(200)]
    for tag, sigma, seed in (("low", 0.2, 2), ("high", 0.5, 12)):
        rng = np.random.default_rng(seed)
        z = chips + sigma / np.sqrt(2) * (rng.normal(size=chips.size) + 1j * rng.normal(size=chips.size))
        env = np.convolve(np.abs(z), np.ones(20) / 20, "same")
        s0 = 60 + 24 * 80
        read = [int(env[s0 + 80 * k + 40] > 0.5) for k in range(24)]
        groups = ["".join(map(str, read[i:i + 3])) for i in range(0, 24, 3)]
        fig, ax = plt.subplots(figsize=(6.4, 3.9))
        n = np.arange(s0, s0 + 1920)
        ax.plot((n - s0) / 80, env[n], color=NAVY, lw=1.5)
        ax.plot([0, 24], [0.5, 0.5], color=GRAY, lw=1.6, ls=(0, (5, 3)))
        for i, g in enumerate(groups):
            bit, col = {"110": ("1", INK), "100": ("0", INK)}.get(g, ("?", PURPLE))
            ax.plot([3 * i] * 2, [0, 1.75], color=RULE, lw=1.2, zorder=0)
            if bit == "?":
                ax.add_patch(Rectangle((3 * i, 0), 3, 2.35, fc=PURPLE, ec="none", alpha=0.12, zorder=0))
            ax.text(3 * i + 1.5, 2.17, bit, ha="center", va="center", color=col, fontsize=21)
            ax.text(3 * i + 1.5, 1.86, g, ha="center", va="center", color=col, fontsize=15)
        ax.set_xlim(0, 24); ax.set_ylim(0, 2.4); ax.set_xticks([]); ax.set_yticks([0, 0.5, 1])
        ax.set_yticklabels(["0", "0.5", "1"], fontsize=16); ax.set_ylabel("envelope", fontsize=17); ax.yaxis.set_label_coords(-0.11, 0.24)
        ax.text(24, -0.08, "Simulated", ha="right", va="top", color=GRAY, fontsize=15)
        print(tag, groups)
        write(f"L17-noise-{tag}", fig)


def transmit():
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0.2, 8.6); ax.axis("off")

    def box(x, y, w, h, s, col, sub=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.25", fc=TINT, ec=col, lw=2.2))
        ax.text(x + w / 2, y + h / 2, s, ha="center", va="center", color=INK, fontsize=17, linespacing=1.25)
    box(0.2, 6.7, 4.0, 1.6, "encoder\nflowgraph", NAVY)
    box(0.2, 3.5, 4.0, 1.8, "PlutoSDR\nTX", PURPLE)
    box(5.8, 3.5, 4.0, 1.8, "PlutoSDR\nRX", TEAL)
    box(5.8, 0.6, 4.0, 1.6, "SigMF file,\nthen the chips", NAVY)
    ax.annotate("", xy=(2.2, 5.34), xytext=(2.2, 6.68), arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    ax.annotate("", xy=(7.8, 2.24), xytext=(7.8, 3.48), arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0))
    ax.plot([4.2, 5.8], [4.4, 4.4], color=INK, lw=5, solid_capstyle="butt")
    ax.text(5.0, 4.75, "cable", ha="center", va="bottom", color=INK, fontsize=17)
    ax.text(2.2, 3.2, "915.04 MHz", ha="center", va="top", color=PURPLE, fontsize=17)
    write("L17-transmit", fig)


def lab_job():
    fig, ax = plt.subplots(figsize=(11.0, 5.4))
    ax.set_xlim(0, 15.4); ax.set_ylim(0.2, 7.8); ax.axis("off")
    arrow = dict(arrowstyle="-|>,head_width=0.35,head_length=0.6", color=GRAY, lw=2, shrinkA=0, shrinkB=0)

    def box(x, y, s, col):
        ax.add_patch(FancyBboxPatch((x, y), 4.2, 2.0, boxstyle="round,pad=0,rounding_size=0.25", fc=TINT, ec=col, lw=2.2))
        ax.text(x + 2.1, y + 1.0, s, ha="center", va="center", color=INK, fontsize=22, linespacing=1.25)
    box(0.2, 5.2, "protocol\nfrom class", NAVY)
    box(5.6, 5.2, "your\nencoder", PURPLE)
    box(11.0, 5.2, "PlutoSDR\nTX", PURPLE)
    box(11.0, 0.8, "PlutoSDR\nRX", TEAL)
    box(3.0, 0.8, "matches\nthe remote?", NAVY)
    for a, b in (((4.4, 6.2), (5.56, 6.2)), ((9.8, 6.2), (10.96, 6.2)), ((11.0, 1.8), (7.24, 1.8))):
        ax.annotate("", xy=b, xytext=a, arrowprops=arrow)
    ax.plot([13.1, 13.1], [2.8, 5.2], color=INK, lw=5, solid_capstyle="butt")
    ax.text(12.8, 4.0, "cable, 915 MHz", ha="right", va="center", color=INK, fontsize=21)
    write("L17-lab-job", fig)


def sigid():
    fig, axes = plt.subplots(1, 3, figsize=(13.4, 4.2), sharey=True, gridspec_kw=dict(wspace=0.08))
    cm = LinearSegmentedColormap.from_list("w", ["#ffffff", "#dbe8f3", "#5a9bd0", "#002b50"])
    for ax, tag in zip(axes, "abc"):
        base = ROOT / f"book/extras/grc/L17-sigid-{tag}"
        meta = json.loads((base.parent / f"{base.name}.sigmf-meta").read_text())
        fs = meta["global"]["core:sample_rate"]
        x = np.fromfile(base.parent / f"{base.name}.sigmf-data", dtype=np.complex64)
        n = 512
        frames = x[: len(x) // n * n].reshape(-1, n) * np.hanning(n)
        spec = 20 * np.log10(np.abs(np.fft.fftshift(np.fft.fft(frames, axis=1), axes=1)) + 1e-6)
        ax.imshow(spec, aspect="auto", origin="lower", cmap=cm, vmin=spec.max() - 48, vmax=spec.max() - 4,
                  extent=[-fs / 2e3, fs / 2e3, 0, len(frames) * n / fs], interpolation="nearest")
        ax.set_title(f"Signal {tag.upper()}", color=INK, fontsize=20)
        ax.set_xlabel("offset (kHz)", fontsize=18); ax.tick_params(labelsize=17); ax.set_xticks([-40, -20, 0, 20, 40])
        ax.spines[["top", "right"]].set_visible(True)
    axes[0].set_ylabel("time (s)", fontsize=18)
    axes[2].text(0.97, 0.96, "Simulated", transform=axes[2].transAxes, ha="right", va="top", fontsize=16, color=GRAY)
    out = OUT / "L17-sigid.png"
    fig.savefig(out, dpi=130, bbox_inches="tight", pad_inches=0.1, facecolor="white")
    from PIL import Image  # a 32-color palette keeps the noise texture small
    Image.open(out).convert("RGB").quantize(32).save(out, optimize=True)
    plt.close(fig)
    print("wrote L17-sigid.png", out.stat().st_size)


if __name__ == "__main__":
    for draw in (process, tune_low, modulations, encodings, frame, hunter, noise, transmit, lab_job, sigid):
        draw()
