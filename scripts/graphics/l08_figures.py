#!/usr/bin/env python3
"""L8 figures (FSK).

  L08-step-fsk, L08-step-gfsk : the frequency against time for the same bits,
                    with sharp steps (FSK) and with Gaussian-smoothed steps
                    (GFSK, BT = 0.5, as Bluetooth uses)
  L08-three-numbers : the class signal's frequency against time, with the bit
                    length, the deviation, and the tone spacing marked
  L08-carson      : the spectrum of the class transmitter's signal, with the
                    deviation and the symbol rate marked on each side
  L08-phase-step  : two neighboring samples of each tone on the I-Q plane, and
                    the demodulator output the two phase steps give
  L08-demod-file  : a stretch of the Quadrature Demod output as Audacity draws
                    demod.f32, for the bits of the letter S
  L08-find-bits   : the same stretch through the Moving Average, the Symbol
                    Sync's samples, and the Binary Slicer
  L08-packet      : the packet: access code, length header, text; not to scale
  L08-burst-sim   : an FSK burst from a 433.92 MHz remote on a waterfall, with
                    the tone spacing marked. SIMULATED -- labeled so.
  L08-burst-demod : the same burst's Quadrature Demod output, with the shortest
                    dwell marked. SIMULATED -- labeled so.
  L08-big-picture : the L8 Lab's three blocks, the GRC canvases that
                    scripts/graphics/lab_canvas.py takes of the recording viewer,
                    the decoder the cadet builds, and that decoder with an offset; PNG.

Color, the same in every figure: purple is a 1 and its tone at +dev, teal is a
0 and its tone at -dev. Navy is the received signal or a measured trace.

The link in L08-carson, -demod-file, and -find-bits is the class flowgraph's
(32 kHz, 32 samples per symbol, 1 kHz deviation) worked in NumPy, with the same
filter band, demodulator gain, and moving average.

The GNU Radio screenshots (L08-grc-*.png, L08-tx-*.png, L08-link-*.png) are not
generated here: they are GNU Radio's own windows under Xvfb at twice the usual
pixel density (GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running flowgraph),
in GNU Radio's own colors. The GRC canvases are the class flowgraphs with the
blocks each slide names moved together and the picture cropped to them;
L08-grc-tx also leaves out the time sink's branch. L08-tx-spec-*.png and
L08-link-eye.png are one plot of the running window, and L08-link-offset.png is
its two plots, side by side.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l08_figures.py [--big-picture]
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})
RNG = np.random.default_rng(8)
POWER = LinearSegmentedColormap.from_list("power", ["#f3f8fc", "#8fbfe6", BLUE, "#00294d"])

# As in l03_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

FS, SPS, DEV = 32000, 32, 1000                     # the class link
RS = FS / SPS
MESSAGE = b"USAFA ECE 448: FSK over a noisy channel.\n"
S_BITS = np.unpackbits(np.frombuffer(b"S", dtype=np.uint8)).astype(int)   # 0 1 0 1 0 0 1 1


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


def span(ax, a, b, color=INK):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=color, lw=1.5, shrinkA=0, shrinkB=0))


def tone(b):
    return PURPLE if b else TEAL


def modulate(bits, sps=SPS, dev=DEV, fs=FS):
    """Continuous-phase FSK, as Frequency Mod makes it."""
    return np.exp(2j * np.pi * dev / fs * np.cumsum(np.repeat(2 * np.asarray(bits) - 1, sps).astype(float)))


def receive(x, noise):
    """The class receiver: noise, low-pass at dev + RS, Quadrature Demod."""
    x = x + noise * (RNG.normal(size=x.size) + 1j * RNG.normal(size=x.size)) / np.sqrt(2)
    t = np.arange(-52, 53)
    fc = (DEV + RS) / FS
    h = 2 * fc * np.sinc(2 * fc * t) * np.hamming(t.size)
    y = np.convolve(x, h / h.sum(), mode="same")
    return FS / (2 * np.pi * DEV) * np.angle(y[1:] * np.conj(y[:-1]))


def steps():
    """The same bits as sharp steps in frequency and as Gaussian-smoothed ones."""
    bits, n = [0, 1, 0, 0, 1, 1, 0], 100
    f = np.repeat(2 * np.array(bits) - 1, n).astype(float)
    t = np.arange(f.size) / n
    sig = np.sqrt(np.log(2)) / (2 * np.pi * 0.5) * n              # BT = 0.5, in samples
    k = np.arange(-2 * n, 2 * n + 1)
    g = np.exp(-0.5 * (k / sig) ** 2)
    pad = np.r_[np.full(2 * n, f[0]), f, np.full(2 * n, f[-1])]
    smooth = np.convolve(pad, g / g.sum(), mode="valid")
    for name, y in (("fsk", f), ("gfsk", smooth)):
        fig, ax = plt.subplots(figsize=(5.4, 3.0))
        for lvl, col, lab in ((1, PURPLE, r"$+\Delta f$"), (-1, TEAL, r"$-\Delta f$")):
            ax.axhline(lvl, color=col, lw=1.3, ls=(0, (4, 3)))
            ax.text(-0.12, lvl, lab, color=col, ha="right", va="center", fontsize=16)
        ax.plot(t, y, color=NAVY, lw=3)
        for i, b in enumerate(bits):
            ax.text(i + 0.5, 1.42, str(b), color=tone(b), ha="center", fontsize=17)
        ax.set_xlim(0, len(bits)); ax.set_ylim(-1.35, 1.75)
        ax.set_yticks([]); ax.set_xticks([])
        ax.set_xlabel("time"); ax.set_ylabel("frequency", labelpad=44)
        write(f"L08-step-{name}", fig)


def three_numbers():
    fig, ax = plt.subplots(figsize=(6.2, 5.0))
    bits = S_BITS[:6]
    t = np.repeat(np.arange(7), 2)[1:-1]
    ax.axhline(0, color=RULE, lw=1.2)
    for s, lab in ((1, r"$+\Delta f$"), (-1, r"$-\Delta f$")):
        ax.axhline(s, color=tone(s > 0), lw=1.3, ls=(0, (4, 3)))
        ax.text(6.08, s, lab, color=tone(s > 0), va="center", fontsize=17)
    ax.plot(t, np.repeat(2 * bits - 1, 2), color=RULE, lw=2)
    for i, b in enumerate(bits):
        ax.plot([i, i + 1], [2 * b - 1] * 2, color=tone(b), lw=5, solid_capstyle="butt")
        ax.text(i + 0.5, 1.98, str(b), color=tone(b), ha="center", fontsize=18)
    span(ax, (1, 1.3), (2, 1.3))
    ax.text(1.5, 1.42, "$1/R_s$ = 1 ms", ha="center", color=INK, fontsize=15)
    span(ax, (4.35, 0), (4.35, -1))
    ax.text(4.45, -0.5, r"$\Delta f$", va="center", color=INK, fontsize=16)
    span(ax, (5.5, 1), (5.5, -1))
    ax.text(5.4, 0.42, r"$2\Delta f$", ha="right", va="center", color=INK, fontsize=16)
    ax.set_xlim(0, 6); ax.set_ylim(-1.4, 2.4)
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlabel("time (ms)"); ax.set_ylabel("frequency (kHz)")
    write("L08-three-numbers", fig)


def carson():
    bits = np.unpackbits(np.frombuffer(MESSAGE * 40, dtype=np.uint8))
    x = modulate(bits)
    n, w = 1024, np.blackman(1024)
    p = np.mean([np.abs(np.fft.fftshift(np.fft.fft(w * x[i:i + n]))) ** 2
                 for i in range(0, x.size - n, 512)], axis=0)
    f = np.fft.fftshift(np.fft.fftfreq(n, 1 / FS)) / 1e3
    db = 10 * np.log10(p / p.max())
    inside = p[np.abs(f) <= 2].sum() / p.sum()
    print(f"carson: {100 * inside:.1f}% of the power is within +/-2 kHz")
    fig, ax = plt.subplots(figsize=(5.4, 3.9))
    ax.add_patch(Rectangle((-2, -60), 4, 74, fc=TINT, ec="none", zorder=0))
    ax.plot(f, db, color=NAVY, lw=1.8)
    for s, col, lab in ((1, PURPLE, r"$+\Delta f$"), (-1, TEAL, r"$-\Delta f$")):
        ax.plot([s, s], [-60, 14], color=col, lw=1.6, ls=(0, (4, 3)))
        ax.text(s, 16, lab, color=col, ha="center", va="bottom", fontsize=16)
        span(ax, (0, 7), (s, 7)); span(ax, (s, 7), (2 * s, 7))
        ax.text(s * 0.5, 8, r"$\Delta f$", ha="center", va="bottom", color=INK, fontsize=14)
        ax.text(s * 1.5, 8, "$R_s$", ha="center", va="bottom", color=INK, fontsize=14)
    ax.set_xlim(-5, 5); ax.set_ylim(-60, 26)
    ax.set_yticks([-60, -40, -20, 0]); ax.set_xticks([-4, -2, 0, 2, 4])
    ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("dB below the peak")
    ax.spines["left"].set_bounds(-60, 0)
    write("L08-carson", fig)


def phase_step():
    """Two samples a phase step apart, for each tone, and the level each gives.
    The step is drawn at three times its true 11.25 degrees so it can be seen."""
    k = 2 * np.pi * DEV / FS
    print(f"phase step {k:.4f} rad = {np.degrees(k):.2f} deg, gain {1 / k:.3f}")
    fig = plt.figure(figsize=(6.2, 5.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1], hspace=0.12, wspace=0.08)
    th = np.linspace(0, 2 * np.pi, 200)
    for j, (s, col, lab) in enumerate(((1, PURPLE, r"tone at $+\Delta f$"), (-1, TEAL, r"tone at $-\Delta f$"))):
        ax = fig.add_subplot(gs[0, j]); ax.set_aspect("equal"); ax.axis("off")
        ax.plot(np.cos(th), np.sin(th), color=RULE, lw=1.5)
        a0, d = np.radians(50 if s > 0 else 50 + 3 * 11.25), 3 * k
        a1 = a0 + s * d
        for a, al in ((a0, "old"), (a1, "new")):
            ax.plot([0, np.cos(a)], [0, np.sin(a)], color=GRAY if al == "old" else col, lw=2.6, solid_capstyle="round")
            ax.plot(np.cos(a), np.sin(a), "o", color=GRAY if al == "old" else col, ms=9)
        arc = np.linspace(a0, a1, 40)
        ax.plot(0.62 * np.cos(arc[:-6]), 0.62 * np.sin(arc[:-6]), color=col, lw=2.4)
        ax.annotate("", (0.62 * np.cos(arc[-1]), 0.62 * np.sin(arc[-1])), (0.62 * np.cos(arc[-9]), 0.62 * np.sin(arc[-9])),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, mutation_scale=18, shrinkA=0, shrinkB=0))
        ax.text(0, -0.42, ("+" if s > 0 else "−") + "0.196 rad", ha="center", color=col, fontsize=17)
        ax.text(0, 1.22, lab, ha="center", color=col, fontsize=16)
        ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.1, 1.45)
    ax = fig.add_subplot(gs[1, :])
    t = np.repeat(np.arange(S_BITS.size + 1), 2)[1:-1]
    ax.plot(t, np.repeat(2 * S_BITS - 1, 2), color=RULE, lw=2)
    for i, b in enumerate(S_BITS):
        ax.plot([i, i + 1], [2 * b - 1] * 2, color=tone(b), lw=5, solid_capstyle="butt")
        ax.text(i + 0.5, 1.4, str(b), color=tone(b), ha="center", fontsize=16)
    ax.axhline(0, color=RULE, lw=1.2)
    ax.set_xlim(0, 8); ax.set_ylim(-1.4, 1.95)
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlabel("time (ms)"); ax.set_ylabel("demod output")
    write("L08-phase-step", fig)


def s_stretch(noise=0.3):
    """The demodulator output and its moving average for the letter S in the message."""
    bits = np.unpackbits(np.frombuffer(MESSAGE, dtype=np.uint8))
    d = receive(modulate(bits), noise)
    ma = np.convolve(d, np.ones(SPS) / SPS, mode="same")
    a = 8 * SPS
    sl = slice(a, a + 8 * SPS)
    assert (bits[8:16] == S_BITS).all()
    return np.arange(8 * SPS) / SPS, d[sl], ma[sl]


def demod_file(t, d):
    fig, ax = plt.subplots(figsize=(11, 3.1))
    ax.axhline(0, color=RULE, lw=1.2)
    ax.plot(t, d, color=NAVY, lw=1.6, marker="o", ms=3)
    for i, b in enumerate(S_BITS):
        ax.text(i + 0.5, 1.62, str(b), color=tone(b), ha="center", fontsize=18)
        ax.axvline(i, color=RULE, lw=1)
    span(ax, (5, -1.55), (6, -1.55))
    ax.text(5.5, -1.72, "32 samples", ha="center", va="top", color=INK, fontsize=14)
    ax.set_xlim(0, 8); ax.set_ylim(-2.2, 2.05)
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlabel("time (ms)"); ax.set_ylabel("demod.f32")
    write("L08-demod-file", fig)


def find_bits(t, d, ma):
    fig, axs = plt.subplots(3, 1, figsize=(6.2, 6.0), sharex=True, gridspec_kw={"height_ratios": [1, 1, 0.62], "hspace": 0.16})
    axs[0].plot(t, d, color=NAVY, lw=1.4); axs[0].set_ylabel("demod")
    axs[1].plot(t, ma, color=NAVY, lw=2.2); axs[1].set_ylabel("average")
    c = (np.arange(8) * SPS + SPS // 2)
    dec = (ma[c] > 0).astype(int)
    print("bits:", dec, "ok" if (dec == S_BITS).all() else "WRONG")
    for i, b in zip(c, dec):
        axs[1].plot(t[i], ma[i], "o", color=tone(b), ms=11, zorder=4)
        axs[2].plot([t[i]] * 2, [0, 2 * b - 1], color=tone(b), lw=3)
        axs[2].plot(t[i], 2 * b - 1, "o", color=tone(b), ms=9)
        axs[2].text(t[i], 1.45 if b else -1.75, str(b), color=tone(b), ha="center", va="bottom" if b else "top", fontsize=17)
    axs[2].set_ylabel("slicer")
    for ax in axs:
        ax.axhline(0, color=GRAY, lw=1.2, ls=(0, (4, 3)))
        ax.set_xlim(0, 8); ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"]); ax.set_ylim(-1.6, 1.6)
    axs[2].set_ylim(-3.6, 2.8)
    axs[2].set_xlabel("time (ms)")
    fig.align_ylabels(axs)
    write("L08-find-bits", fig)


def packet():
    """The packet: 64 bits, 32 bits, and 41 bytes of text with its newline. Not to
    scale: the line of text is three quarters of the real packet."""
    print("packet bits:", 64, 32, 8 * len(MESSAGE))
    fig, ax = plt.subplots(figsize=(11, 2.7))
    ax.axis("off")
    parts = ((130, "1010 ... 1100", "access code\n64 bits", TINT), (80, "41", "length\n32 bits", "none"),
             (345, "USAFA ECE 448: FSK over a noisy channel.", "the line of text\n41 bytes", "none"))
    L = sum(p[0] for p in parts)
    for x in (-46, L):
        ax.add_patch(Rectangle((x, 0), 46, 1, fc="none", ec=RULE, lw=1.4))
        ax.text(x + 23, 0.5, "...", ha="center", va="center", color=GRAY, fontsize=18)
    x = 0
    for w, inside, under, fc in parts:
        ax.add_patch(Rectangle((x, 0), w, 1, fc=fc, ec=NAVY, lw=1.8))
        ax.text(x + w / 2, 0.5, inside, ha="center", va="center", color=INK, fontsize=15)
        for k, line in enumerate(under.split("\n")):
            ax.text(x + w / 2, -0.4 - 0.42 * k, line, ha="center", va="center", color=INK, fontsize=15)
        x += w
    ax.annotate("the receiver finds this first", (65, 1.03), (65, 1.62), ha="center", color=INK, fontsize=15,
                arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))
    ax.set_xlim(-48, L + 48); ax.set_ylim(-1.05, 1.95)
    write("L08-packet", fig)


def burst_sim():
    fs, baud, dev = 250e3, 1e3, 20e3                 # S/s, symbols/s, Hz
    sps = int(fs / baud)
    rng = np.random.default_rng(8)
    bits = np.r_[np.tile([1, 0], 4), rng.integers(0, 2, 16)]
    nrz = np.repeat(2 * bits - 1, sps).astype(float)
    pad = np.zeros(int(3e-3 * fs))                     # quiet air before and after
    phase = 2 * np.pi * dev / fs * np.cumsum(nrz)
    x = np.r_[pad, np.exp(1j * phase), pad].astype(complex)
    on = np.r_[pad, np.ones_like(nrz), pad]
    x = 3.0 * x * on + (rng.normal(size=x.size) + 1j * rng.normal(size=x.size)) / np.sqrt(2)
    # A waterfall row is one short FFT; 128 points at 250 kS/s is 0.5 ms, half a bit.
    n, hop = 128, 32
    w = np.hanning(n)
    rows = np.array([np.fft.fftshift(np.abs(np.fft.fft(w * x[i:i + n])) ** 2)
                     for i in range(0, x.size - n, hop)])
    db = 10 * np.log10(rows / rows.max())
    f = np.fft.fftshift(np.fft.fftfreq(n, 1 / fs)) / 1e3
    t_end = x.size / fs * 1e3
    fig, ax = plt.subplots(figsize=(5.8, 4.5))
    ax.imshow(db, aspect="auto", origin="upper", cmap=POWER, vmin=-35, vmax=0,
              extent=[f[0], f[-1], t_end, 0], interpolation="nearest")
    ax.set_xlabel("frequency from 433.92 MHz (kHz)"); ax.set_ylabel("time (ms)")
    ax.set_xlim(-60, 60); ax.set_ylim(21, 0)
    ax.set_title("Simulated", color=INK, fontsize=14, loc="left")
    d = dev / 1e3
    span(ax, (-d, 2.3), (d, 2.3), "#15202c")            # on the pale image in both themes
    ax.text(0, 1.95, "40 kHz", color="#15202c", ha="center", va="bottom", fontsize=14)
    write("L08-burst-sim", fig)
    # The same burst after a low-pass filter and the Quadrature Demod, from the first bit on.
    t = np.arange(-60, 61); fc = 30e3 / fs
    h = 2 * fc * np.sinc(2 * fc * t) * np.hamming(t.size)
    y = np.convolve(x, h / h.sum(), mode="same")
    q = fs / (2 * np.pi * dev) * np.angle(y[1:] * np.conj(y[:-1]))
    a = pad.size
    ms = np.arange(12 * sps) / sps
    q = q[a:a + ms.size]
    fig, ax = plt.subplots(figsize=(5.8, 4.5))
    ax.axhline(0, color=RULE, lw=1.2)
    ax.plot(ms, q, color=NAVY, lw=1.8)
    span(ax, (2, 1.45), (3, 1.45))
    ax.text(2.5, 1.55, "1 ms", ha="center", va="bottom", color=INK, fontsize=15)
    for i, b in enumerate(bits[:12]):
        ax.text(i + 0.5, -2.1, str(b), color=tone(b), ha="center", fontsize=16)
    ax.set_xlim(0, 12); ax.set_ylim(-2.3, 2.0)
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlabel("time (ms)"); ax.set_ylabel("Quadrature Demod output")
    ax.set_title("Simulated", color=INK, fontsize=14, loc="left")
    write("L08-burst-demod", fig)


def big_picture():
    """The lab's three blocks as GRC canvases (scripts/graphics/lab_canvas.py): the
    recording viewer beside the decoder, and the decoder with an offset below."""
    img = ROOT / "book/extras/viz/img"
    fig = plt.figure(figsize=(14, 8.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.75, 1], width_ratios=[0.38, 0.62])
    for spec, (name, title) in zip([gs[0, 0], gs[0, 1], gs[1, :]],
                                   [("L08-canvas-view", "Steps 1-4: read the recording"),
                                    ("L08-canvas-decoder", "Steps 5-11: build the decoder"),
                                    ("L08-canvas-offset", "Steps 12-16: add an offset, find why the text stops, and fix it")]):
        ax = fig.add_subplot(spec)
        ax.imshow(plt.imread(img / f"{name}.png")); ax.axis("off")
        ax.set_title(title, color=INK, fontsize=13, fontweight="bold", loc="left")
    fig.tight_layout(h_pad=2.0, w_pad=2.5)
    fig.savefig(img / "L08-big-picture.png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote L08-big-picture.png")


if __name__ == "__main__":
    import sys
    if "--big-picture" in sys.argv:
        big_picture()
    else:
        steps(); three_numbers(); carson(); phase_step()
        stretch = s_stretch()
        demod_file(*stretch[:2]); find_bits(*stretch); packet(); burst_sim()
