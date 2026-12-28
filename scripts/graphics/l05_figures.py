#!/usr/bin/env python3
"""L5 figures (GNU Radio introduction).

  L05-fm-band-sim : what the broadcast FM band looks like on the L5 flowgraph's
                    QT GUI Sink: four stations, the receiver's own DC spike at
                    the center, and the noise floor, as a spectrum over a
                    waterfall, with the f_c +/- f_s/2 span bracketed.
                    SIMULATED -- labeled so on the figure.
  L05-gain-low / -ok / -high : the same band at too little, about the right,
                    and too much RF gain. SIMULATED -- labeled so on each.
  L05-iq-bytes    : the byte layout of a cf32_le recording and its meta file.
  L05-pluto-ports : the PlutoSDR's two ends: TX and RX SMA, data and power USB.
  L05-euler       : the spectrum of cos plus the spectrum of j sin is one spike:
                    each is two half-height spikes, and the -f halves cancel.
  L05-big-picture : the L5 Lab's three runs (tone flowgraph, FM band, PSD of
                    the recording) as one strip; PNG, from the screenshots.

Color: navy is the received signal. Purple and teal mark the two things a
figure points at: the DC spike or the spurs, and the noise floor or the
converter floor; I and Q; the RX port and the data port.

The lab figures use the lesson's settings (32 kHz, 100.1 MHz) or the L7
simulated recording (100.0 MHz), never the lab's, so none shows a Part 1
answer. L05-psd-sim.png is L05-psd.py's own plot of L07-fm-test.sigmf-data,
written by L07-fm-test-tx.grc, with "Simulated" added; draw it again with
`--psd path/to/L07-fm-test.sigmf-data`.

The GNU Radio screenshots (L05-grc-*.png, L05-tone-*.png) are not generated
here: they are GNU Radio's own windows under Xvfb at twice the usual pixel
density (GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running flowgraph), and
they keep GNU Radio's colors. L05-grc-window, -first, -mismatch, and -convert
are L05-tone.grc cut down to the blocks each slide names. L05-grc-range is the
properties of the QT GUI Range and the Signal Source in L05-tone.grc. L05-grc-fm
is L05-fm-spectrum.grc with its blocks moved closer together.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l05_figures.py   ->  book/extras/viz/img/L05-*
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 13,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})
RNG = np.random.default_rng(5)
# Waterfall power: pale for the noise floor, navy for the strongest station.
POWER = LinearSegmentedColormap.from_list("power", ["#f3f8fc", "#8fbfe6", BLUE, "#00294d"])

# As in l03_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"


def write(name, fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    s = buf.getvalue()
    s = apply_font_stack(s[s.index("<svg"):]).replace("</svg>", DARK_CSS + "</svg>")
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    print(f"wrote {name}.svg")


STATIONS = [(99.3, -62), (99.9, -48), (100.3, -38), (100.9, -55)]   # MHz, peak dB


def band(fc, fs, n, gain_db=0.0, floor_db=-95.0, clip=None, rows=1):
    """Rows of a simulated FM band spectrum, in dB, at a relative RF gain."""
    f = fc + np.linspace(-fs / 2, fs / 2, n)
    out = np.empty((rows, n))
    for r in range(rows):
        p = 10 ** (floor_db / 10) * np.ones(n)
        for f0, pk in STATIONS:
            w = 0.07 + 0.015 * np.sin(r / 9 + f0)
            c = f0 + 0.02 * np.sin(r / 5 + 3 * f0)
            p += 10 ** ((pk + gain_db) / 10) * np.exp(-0.5 * ((f - c) / w) ** 6)
        p[np.argmin(np.abs(f - fc)) + np.arange(-1, 2)] += 10 ** (-60 / 10)
        out[r] = 10 * np.log10(p * RNG.exponential(1.0, n))
    return f, out


def fm_band_sim():
    fc, fs, n = 100.1, 2.4, 1024
    f = fc + np.linspace(-fs / 2, fs / 2, n)
    stations = [(99.3, -62), (99.9, -48), (100.3, -38), (100.9, -55)]   # MHz, peak dB
    rows = 120
    wf = np.empty((rows, n))
    for r in range(rows):
        p = 10 ** (-95 / 10) * np.ones(n)                                 # noise floor
        for f0, pk in stations:
            # A wideband FM station is about 200 kHz wide and its shape moves
            # with the program audio; model that as a wandering bump.
            w = 0.07 + 0.015 * np.sin(r / 9 + f0)
            c = f0 + 0.02 * np.sin(r / 5 + 3 * f0)
            p += 10 ** (pk / 10) * np.exp(-0.5 * ((f - c) / w) ** 6)
        p[np.argmin(np.abs(f - fc)) + np.arange(-1, 2)] += 10 ** (-60 / 10)  # DC spike
        wf[r] = 10 * np.log10(p * RNG.exponential(1.0, n))
    spec = 10 * np.log10(np.mean(10 ** (wf / 10), axis=0))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.2, 5.4), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]})
    a1.plot(f, spec, color=NAVY, lw=1.2)
    a1.set_ylabel("power (dB)")
    a1.set_ylim(-132, -8)
    a1.grid(True, color=RULE, lw=0.8)
    for f0, pk in stations:
        a1.text(f0, pk + 4, f"{f0:.1f}", ha="center", color=INK, fontsize=13)
    dc = np.abs(f - fc) < 0.006
    a1.plot(f[dc], spec[dc], color=PURPLE, lw=2.6)
    a1.annotate("DC spike", (fc, -58), xytext=(fc, -20), color=PURPLE, fontsize=13, ha="center",
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.4))
    a1.text(f[-1], -97, "noise floor", color=TEAL, fontsize=13, va="top", ha="right")
    a1.axhline(-95, color=TEAL, lw=1.4, ls=(0, (4, 3)))
    a1.annotate("", (f[0], -113), (f[-1], -113), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.0))
    a1.text(fc, -115, r"display span: $f_c - f_s/2$  to  $f_c + f_s/2$", color=GRAY, fontsize=12.5, ha="center", va="top")
    a1.set_title("Simulated: 2.4 MS/s centered on 100.1 MHz", color=INK, fontsize=13, loc="left")
    a2.imshow(wf, aspect="auto", extent=[f[0], f[-1], rows, 0], cmap=POWER, vmin=-100, vmax=-38)
    a2.set_ylabel("time (newest at top)")
    a2.set_yticks([])
    a2.set_xlabel("frequency (MHz)")
    write("L05-fm-band-sim", fig)


def gain_three():
    """Too little, about right, too much: the floor, the stations, and spurs."""
    fc, fs, n = 100.1, 2.4, 1024
    adc = -88.0                                     # the converter's own floor, dBFS
    for name, g, ant in [("low", -25.0, -114.0), ("ok", 5.0, -84.0), ("high", 35.0, -54.0)]:
        fig, ax = plt.subplots(figsize=(4.6, 3.7))
        f, sp = band(fc, fs, n, gain_db=g, floor_db=10 * np.log10(10 ** (adc / 10) + 10 ** (ant / 10)), rows=40)
        spec = 10 * np.log10(np.mean(10 ** (sp / 10), axis=0))
        if g > 20:
            spec = np.minimum(spec, -6 + 0.6 * RNG.standard_normal(n))      # clipped tops
            floor = spec.copy()
            # copies of strong stations where nothing transmits (intermodulation)
            for f0, lvl in [(99.5, -40), (100.7, -44), (101.1, -50), (99.1, -52)]:
                spec = np.maximum(spec, lvl - 2 + 10 * np.log10(np.exp(-0.5 * ((f - f0) / 0.05) ** 4) + 1e-9))
            spur = spec > floor + 1
            lift = 6 * np.exp(-0.5 * ((f - 100.3) / 0.6) ** 2)               # raised, uneven floor
            spec = spec + lift
            ax.plot(f, np.where(spur, spec, np.nan), color=PURPLE, lw=2.2, zorder=3)
            ax.text(99.55, -66, "spurs", color=PURPLE, fontsize=13, ha="center")
        ax.plot(f, spec, color=NAVY, lw=1.2)
        ax.axhline(adc, color=TEAL, lw=1.4, ls=(0, (4, 3)))
        ax.text(f[0] + 0.02, adc - 1.5, "converter floor", color=TEAL, fontsize=12.5, va="top")
        ax.set_title("Simulated", color=INK, fontsize=13, loc="left")
        ax.set_ylim(-100, 2)
        ax.set_yticks([-80, -60, -40, -20, 0])
        ax.set_xticks([99, 99.5, 100, 100.5, 101])
        ax.set_xlabel("frequency (MHz)")
        ax.set_ylabel("power (dBFS)")
        write(f"L05-gain-{name}", fig)


def iq_bytes():
    """cf32_le: I then Q, 4 bytes each, no header; the meta file says how to read it."""
    from matplotlib.patches import FancyBboxPatch, Rectangle
    fig, ax = plt.subplots(figsize=(11, 2.9))
    ax.set_xlim(0, 16.6); ax.set_ylim(0, 4.4); ax.axis("off")
    for k in range(4):
        x = 0.1 + 2.3 * k
        for j, (lab, col) in enumerate([("I", PURPLE), ("Q", TEAL)]):
            ax.add_patch(Rectangle((x + 1.15 * j, 1.75), 1.15, 1.25, fc="none", ec=col, lw=1.8))
            ax.text(x + 1.15 * j + 0.575, 2.37, f"{lab}$_{k}$", ha="center", va="center", color=col, fontsize=17)
    ax.text(9.5, 2.35, "...", ha="left", va="center", color=GRAY, fontsize=17)
    ax.annotate("", (0.1, 1.4), (2.4, 1.4), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(0.1, 0.55, "one sample: 4 + 4 = 8 bytes", ha="left", color=INK, fontsize=14.5)
    ax.text(0.1, 3.5, "fm_capture.sigmf-data", color=INK, fontsize=15, fontweight="bold")
    ax.add_patch(FancyBboxPatch((11.2, 0.55), 5.1, 2.45, boxstyle="round,pad=0.08", fc="none", ec=GRAY, lw=1.4))
    ax.text(11.2, 3.5, "fm_capture.sigmf-meta", color=INK, fontsize=15, fontweight="bold")
    for i, t in enumerate(["datatype: cf32_le", "sample rate", "center frequency"]):
        ax.text(11.5, 2.45 - 0.75 * i, t, color=INK, fontsize=14.5, va="center")
    write("L05-iq-bytes", fig)


def pluto_ports():
    """The PlutoSDR's two ends, labeled; a line drawing, not to scale."""
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6, 5.6))
    for ax, title in [(a1, "SMA end"), (a2, "USB end")]:
        ax.set_xlim(0, 10); ax.set_ylim(-0.6, 4.6); ax.axis("off"); ax.set_aspect("equal")
        ax.add_patch(FancyBboxPatch((0.4, 1.0), 9.2, 2.5, boxstyle="round,pad=0.15", fc=TINT, ec=GRAY, lw=1.4))
        ax.text(0.3, 3.95, title, ha="left", color=INK, fontsize=15, fontweight="bold")
    for x, lab, col in [(3.0, "TX", GRAY), (7.0, "RX: antenna", PURPLE)]:
        a1.add_patch(Circle((x, 2.25), 0.8, fc="#ffffff", ec=col, lw=2.4))
        a1.add_patch(Circle((x, 2.25), 0.24, fc=col, ec="none"))
        a1.text(x, 0.1, lab, ha="center", va="center", color=col, fontsize=15)
    for x, lab, col in [(5.0, "data: laptop", TEAL), (8.6, "power only", GRAY)]:
        a2.add_patch(Rectangle((x - 0.65, 1.95), 1.3, 0.6, fc="#ffffff", ec=col, lw=2.4))
        a2.text(x if x < 6 else 9.9, 0.1, lab, ha="center" if x < 6 else "right", va="center", color=col, fontsize=15)
    fig.subplots_adjust(hspace=0.05)
    write("L05-pluto-ports", fig)


def euler():
    """cos + j sin = one complex tone, as three spectra; purple is +f, teal is -f."""
    fig, axs = plt.subplots(1, 3, figsize=(11, 2.7))
    rows = [("real part: cosine", 0.5, 0.5), ("imaginary part: j sine", 0.5, -0.5), ("complex tone", 1.0, 0.0)]
    for ax, (title, up, dn) in zip(axs, rows):
        ax.axhline(0, color=GRAY, lw=1.2)
        for x, h, col in [(1, up, PURPLE), (-1, dn, TEAL)]:
            if h:
                ax.plot([x, x], [0, h], color=col, lw=5, solid_capstyle="butt")
                ax.text(x, h + (0.07 if h > 0 else -0.07), {0.5: "\u00bd", -0.5: "\u2212\u00bd", 1.0: "1"}[h],
                        color=col, fontsize=15, ha="center", va="bottom" if h > 0 else "top")
        ax.set_xlim(-1.8, 1.8); ax.set_ylim(-0.85, 1.3); ax.set_yticks([])
        ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
        ax.set_xticks([-1, 0, 1], ["\u2212f", "0", "+f"], fontsize=14); ax.tick_params(length=0)
        ax.set_title(title, color=INK, fontsize=15, fontweight="bold", pad=6)
    axs[2].text(-1, 0.09, "cancels", color=TEAL, fontsize=13, ha="center", va="bottom")
    fig.subplots_adjust(wspace=0.28)
    for a, b, sign in [(0, 1, "+"), (1, 2, "=")]:
        x = (axs[a].get_position().x1 + axs[b].get_position().x0) / 2
        fig.text(x, 0.5, sign, color=INK, fontsize=24, ha="center", va="center")
    write("L05-euler", fig)


def psd_sim(recording):
    """L05-psd.py's own plot of the L7 simulated recording, in the figure's type size.

    Needs the recording, which is not in the repo: run L07-fm-test-tx.grc first."""
    import runpy
    import sys
    path = Path(recording)

    def show():
        ax = plt.gca()
        ax.set_ylabel(ax.get_ylabel().replace(" density (", " density\n("))
        ax.set_title("\n" + ax.get_title())
        plt.gcf().text(0.012, 0.972, "Simulated", fontsize=13, fontweight="bold", color=INK, va="center")
        plt.savefig(OUT / "L05-psd-sim.png", dpi=170)
        plt.close()

    with plt.rc_context({"figure.figsize": (6.4, 4.9), "axes.prop_cycle": plt.cycler(color=[NAVY]),
                         "axes.titlesize": 12.5, "figure.constrained_layout.use": True, "font.family": "Inter",
                         "axes.spines.top": True, "axes.spines.right": True}):
        plt.show, sys.argv = show, ["L05-psd.py", str(path)]
        runpy.run_path(str(ROOT / "book/extras/grc/L05-psd.py"), run_name="__main__")
    print("wrote L05-psd-sim.png")


def big_picture():
    """The lab's three runs as one strip. PNG: two panels are screenshots."""
    img = OUT
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.3), gridspec_kw={"width_ratios": [1.15, 1, 1]})
    axs[0].imshow(plt.imread(img / "L05-grc-tone.png")); axs[0].axis("off")
    f, sp = band(100.1, 2.4, 1024, rows=40)
    axs[1].plot(f, 10 * np.log10(np.mean(10 ** (sp / 10), axis=0)), color=NAVY, lw=1.0)
    axs[1].set_ylim(-100, -25); axs[1].set_yticks([]); axs[1].set_xlabel("frequency (MHz)", fontsize=9.5)
    axs[1].tick_params(labelsize=9); axs[1].text(0.02, 0.95, "Simulated", transform=axs[1].transAxes, color=INK, fontsize=10, fontweight="bold", va="top")
    axs[2].imshow(plt.imread(img / "L05-psd-sim.png")); axs[2].axis("off")
    for ax, t in zip(axs, ["Steps 1-7: build a tone flowgraph", "Steps 8-12: receive the FM band", "Steps 13-17: record and plot it"]):
        ax.set_title(t, color=INK, fontsize=11.5, fontweight="bold")
    for x in (0.395, 0.69):
        fig.text(x, 0.5, "\u2192", fontsize=22, color=GRAY, ha="center", va="center")
    fig.tight_layout(w_pad=2.5)
    fig.savefig(img / "L05-big-picture.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote L05-big-picture.png")


if __name__ == "__main__":
    import sys
    if "--psd" in sys.argv:
        psd_sim(sys.argv[sys.argv.index("--psd") + 1])
    fm_band_sim()
    gain_three()
    iq_bytes()
    pluto_ports()
    euler()
    big_picture()
