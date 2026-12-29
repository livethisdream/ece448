#!/usr/bin/env python3
"""L11 figures (out-of-tree modules and custom blocks), and the module zip.

  L11-epy-copies, L11-oot-shared : the same block pasted into three flowgraphs
                     as an Embedded Python Block, and once in a module that
                     three flowgraphs use.
  L11-oot-tree     : the gr-ece448 tree that gr_modtool makes, with the three
                     files a Python block lives in picked out.
  L11-block-*      : sync, decimator, interpolator, and general blocks as
                     input and output samples: 1:1, N:1, 1:N, and any ratio.
  L11-energy-steps : what the Energy Detector does to a keyed tone: average
                     |x|^2 over each run of N samples, convert to dB, then key
                     on above the on level and off below the off level.
  L11-reshape      : how work() cuts the stream into n rows of N samples, one
                     output per row.
  L11-hysteresis   : the eight inputs of test_002_hysteresis, the two levels,
                     and the key the test expects.
  L11-key-timing   : what the Key Timer counts on the Morse "ECE" key at 1000
                     samples per second: each mark's length in key samples,
                     the 120-sample boundary between a dit and a dah, and a
                     call of work() that ends inside a dah.
  L11-lab-tree     : the gr-l11lab files the L11 Lab edits (Steps 9-12), with
                     a PNG copy for the lab's Big Picture.
  L11-big-picture  : the L11 Lab's blocks: the receiver canvas, the module
                     steps, and the link canvas (from scripts/graphics/lab_canvas.py),
                     with what the cadet records. Run with --big-picture.

Color, the same in every figure: navy is the signal and the block's own output;
purple is what the slide points at (our block and its files, the on level, a
dah), and teal is the second thing to tell apart (the off level, a dit).

It also writes book/extras/grc/L11-gr-ece448.zip from the module tree beside
it, so the download and the tree on GitHub are the same files.

The GNU Radio screenshots (L11-grc-*.png, L11-keyed-*.png, L11-gain-low.png)
are not generated here: they are GNU Radio's own windows under Xvfb at twice
the usual pixel density (GDK_SCALE=2 for GRC, QT_SCALE_FACTOR=2 for a running
flowgraph), with gr-ece448 installed, in GNU Radio's own colors. In
L11-grc-keyed and L11-grc-ook the blocks are moved closer together and the
variables are cropped off. L11-keyed-* are L11-keyed-carrier.grc in a narrow
window with its sliders hidden and each plot 225 px tall, so the type reads
from the back of a room. L11-gain-low is L11-keyed-carrier-epy.grc, sized the
same way, with the assignment's gain_db slider added and set to -20 dB.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l11_figures.py             # the lesson, and the zip
    python3 scripts/graphics/l11_figures.py --lab       # L11-lab-tree
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
TREE = ROOT / "book/extras/grc/L11-gr-ece448"
ZIP = ROOT / "book/extras/grc/L11-gr-ece448.zip"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
MONO = "DejaVu Sans Mono"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})

# As in l08_figures.py: on the dark page each color takes its light partner.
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


def canvas(w, h):
    """A drawing canvas in inches, with no axes."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", col=NAVY, fc=TINT, fs=14, **kw):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, ec=col, lw=1.8))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=col, fontsize=fs, **kw)


def arrow(ax, a, b, col=GRAY):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, color=col, lw=1.8, shrinkA=0, shrinkB=0))


def where_code_lives():
    """The same block in three flowgraphs: three pasted copies, or one module."""
    fig, ax = canvas(5.6, 3.3)
    for k in range(3):
        x = 0.1 + 1.85 * k
        box(ax, x, 0.7, 1.65, 2.1, col=NAVY, fc="#ffffff")
        ax.text(x + 0.82, 2.45, f"flowgraph {k + 1}", ha="center", va="center", color=NAVY, fontsize=14)
        box(ax, x + 0.22, 1.0, 1.2, 1.05, "block\ncode", PURPLE, fs=14)
    ax.text(2.8, 0.3, "three copies to keep the same", ha="center", va="center", color=PURPLE, fontsize=15)
    write("L11-epy-copies", fig)
    fig, ax = canvas(5.6, 3.3)
    box(ax, 1.6, 0.1, 2.4, 1.15, "", PURPLE)
    ax.text(2.8, 0.88, "gr-ece448", ha="center", va="center", color=PURPLE, fontsize=15, family=MONO)
    ax.text(2.8, 0.42, "one copy, one test", ha="center", va="center", color=PURPLE, fontsize=14)
    for k in range(3):
        x = 0.1 + 1.85 * k
        box(ax, x, 2.35, 1.65, 0.8, f"flowgraph {k + 1}", NAVY, "#ffffff")
        arrow(ax, (2.2 + 0.6 * k, 1.3), (x + 0.82, 2.3), PURPLE)
    write("L11-oot-shared", fig)


def oot_tree():
    # (indent, name, color); the three files of the block are purple.
    rows = [(0, "gr-ece448/", INK), (1, "CMakeLists.txt", GRAY),
            (1, "grc/", INK), (2, "ece448_energy_detector.block.yml", PURPLE),
            (1, "python/ece448/", INK), (2, "__init__.py", GRAY), (2, "energy_detector.py", PURPLE),
            (2, "qa_energy_detector.py", PURPLE), (2, "CMakeLists.txt", GRAY),
            (1, "include/  lib/", GRAY), (1, "apps/  docs/  examples/  cmake/", GRAY)]
    fig, ax = canvas(6.0, 4.9)
    for k, (ind, name, col) in enumerate(rows):
        x, y = 0.12 + 0.48 * ind, 4.65 - 0.44 * k
        if ind:
            ax.plot([x - 0.32, x - 0.32, x - 0.08], [y + 0.22, y, y], color=RULE, lw=1.6)
        ax.text(x, y, name, ha="left", va="center", family=MONO, fontsize=15, color=col,
                fontweight="bold" if col == PURPLE else "normal")
    write("L11-oot-tree", fig)


def block_types():
    for name, nin, nout, lab_in, lab_out in (
            ("sync", 6, 6, "6", "6"), ("decimator", 8, 2, "8", "2"),
            ("interpolator", 2, 8, "2", "8"), ("general", 7, 3, "7", "3")):
        fig, ax = canvas(3.4, 2.7)
        box(ax, 0.95, 0.75, 1.5, 1.3, "work()", NAVY, fs=22, family=MONO)
        for n, x, col, lab in ((nin, 0.25, NAVY, lab_in), (nout, 3.15, PURPLE, lab_out)):
            ax.plot([x] * n, 1.4 + 0.27 * (np.arange(n) - (n - 1) / 2), "o", ms=8, color=col)
            ax.text(x, 0.12, lab, ha="center", va="center", color=col, fontsize=20)
        arrow(ax, (0.45, 1.4), (0.92, 1.4)); arrow(ax, (2.48, 1.4), (2.95, 1.4))
        write(f"L11-block-{name}", fig)


def energy_steps():
    """A keyed tone in noise through the block's three steps, N = 32."""
    rng = np.random.default_rng(11)
    n, gate = 32, np.repeat([0, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0], 64)
    x = gate * np.exp(2j * np.pi * 0.035 * np.arange(gate.size))
    x = x + 0.17 / np.sqrt(2) * (rng.normal(size=x.size) + 1j * rng.normal(size=x.size))
    p = np.mean(np.abs(x.reshape(-1, n)) ** 2, axis=1)
    db, on, off = 10 * np.log10(p), -6, -10
    key, state = [], 0
    for v in db:
        state = 1 if v > on else 0 if v < off else state
        key.append(state)
    t = np.arange(p.size + 1)
    fig, axs = plt.subplots(1, 4, figsize=(13.2, 3.1))
    axs[0].plot(np.arange(x.size) / n, x.real, color=NAVY, lw=1.1)
    axs[0].axvspan(6, 7, color=PURPLE, alpha=0.25, lw=0)
    axs[0].text(6.5, 1.42, "N samples", color=PURPLE, ha="center", va="bottom", fontsize=15)
    axs[1].stairs(p, t, color=NAVY, lw=2.4, baseline=None)
    axs[1].plot([6, 7], [p[6]] * 2, color=PURPLE, lw=5)
    axs[1].text(6.5, 1.2, "one output", color=PURPLE, ha="center", va="bottom", fontsize=15)
    axs[2].stairs(db, t, color=NAVY, lw=2.4, baseline=None)
    axs[2].axhline(on, color=PURPLE, lw=2, ls=(0, (5, 3))); axs[2].axhline(off, color=TEAL, lw=2, ls=(0, (5, 3)))
    axs[2].text(24.4, on, "on", color=PURPLE, va="center", fontsize=15)
    axs[2].text(24.4, off, "off", color=TEAL, va="center", fontsize=15)
    axs[3].stairs(key, t, color=NAVY, lw=3, baseline=None)
    lims = [(-1.4, 1.8), (-0.08, 1.45), (-21, 4), (-0.15, 1.45)]
    for ax, name, lim in zip(axs, ("samples in", "average power", "power (dB)", "key"), lims):
        ax.set_xlim(0, 24); ax.set_ylim(*lim); ax.set_xticks([]); ax.set_yticks([])
        ax.set_xlabel(name, fontsize=17)
    axs[1].set_yticks([0, 1]); axs[2].set_yticks([0, -10, -20]); axs[3].set_yticks([0, 1])
    fig.tight_layout(w_pad=1.6)
    write("L11-energy-steps", fig)


def reshape_rows():
    """The stream, the n rows of N samples reshape makes of it, and one output a row."""
    fig, ax = canvas(6.2, 4.7)
    c, x0, ncol = 0.36, 0.1, 8
    shade = [PURPLE, TEAL, NAVY]
    ax.text(x0, 4.5, "samples in", color=INK, fontsize=16, va="center")
    s = 0.245
    for i in range(24):
        ax.add_patch(Rectangle((x0 + i * s, 3.9), s * 0.9, 0.3, fc=shade[i // ncol], ec="none"))
    ax.text(x0 + 1.45, 2.95, "N samples a row", color=INK, fontsize=16, ha="center", va="center")
    ax.text(5.0, 2.95, "one output a row", color=INK, fontsize=16, ha="center", va="center")
    arrow(ax, (x0 + 1.45, 3.75), (x0 + 1.45, 3.25))
    for r in range(3):
        y = 2.2 - 0.72 * r
        for i in range(ncol):
            ax.add_patch(Rectangle((x0 + i * c, y), c * 0.88, 0.45, fc=shade[r], ec="none"))
        arrow(ax, (x0 + ncol * c + 0.1, y + 0.225), (4.6, y + 0.225))
        ax.text(3.8, y + 0.45, "average", color=GRAY, fontsize=14, ha="center", va="center")
        ax.add_patch(Rectangle((4.72, y), 0.56, 0.45, fc=shade[r], ec="none"))
    ax.text(x0, 0.28, "n rows", color=INK, fontsize=16, va="center")
    ax.text(5.0, 0.28, "n outputs", color=INK, fontsize=16, ha="center", va="center")
    write("L11-reshape", fig)


def hysteresis_test():
    p = np.array([-30, -19, -21, -22, -24, -21, -19, -25])
    key = [0, 1, 1, 1, 0, 0, 1, 0]
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.2, 5.0), height_ratios=[2.6, 1], sharex=True)
    for lvl, col, name in ((-20, PURPLE, "on"), (-23, TEAL, "off")):
        a.axhline(lvl, color=col, lw=2, ls=(0, (5, 3)))
        a.text(8.05, lvl, f"{name}\n{lvl}".replace("-", "\u2212"), color=col, va="center", fontsize=15)
    a.plot(np.arange(8) + 0.35, p, "o", color=NAVY, ms=11)
    for i, v in enumerate(p):
        a.text(i + 0.49, v, str(v).replace("-", "\u2212"), color=NAVY, ha="left", va="center", fontsize=14)
    a.set_ylim(-31.5, -16.5); a.set_yticks([]); a.set_ylabel("power (dB)", fontsize=16)
    b.stairs(key, np.arange(9), color=NAVY, lw=3, baseline=None)
    b.set_ylim(-0.2, 1.75); b.set_yticks([0, 1]); b.set_ylabel("key", fontsize=16)
    b.set_xlim(0, 8); b.set_xticks([]); b.set_xlabel("output, 1 to 8", fontsize=16)
    fig.tight_layout()
    write("L11-hysteresis", fig)


def module_zip():
    """Zip the tree with fixed timestamps, so an unchanged tree gives an unchanged zip."""
    files = sorted(p for p in TREE.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                   and not p.relative_to(TREE).parts[0].startswith("build"))
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo("gr-ece448/" + p.relative_to(TREE).as_posix(), date_time=(2026, 10, 20, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    print(f"wrote {ZIP.name}: {len(files)} files")


def key_timing():
    pat = [1, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 0]
    key = np.repeat(pat, 60)
    fig, ax = plt.subplots(figsize=(12.4, 3.5))
    ax.stairs(key, np.arange(key.size + 1), color=NAVY, lw=2.6, baseline=None)
    ax.set_ylim(-1.15, 1.95); ax.set_xlim(-10, key.size + 10)
    ax.set_yticks([0, 1]); ax.set_xlabel("key sample (1000 per second)", fontsize=16); ax.set_ylabel("key", fontsize=16)
    edges = np.flatnonzero(np.diff(np.r_[0, key, 0]))
    for a, b in zip(edges[::2], edges[1::2]):
        col = PURPLE if b - a > 120 else TEAL
        ax.annotate("", (a, 1.2), (b, 1.2), arrowprops=dict(arrowstyle="<->", color=col, lw=1.8, shrinkA=0, shrinkB=0))
        ax.text((a + b) / 2, 1.34, f"{b - a}", ha="center", va="bottom", fontsize=18, color=col)
    ax.annotate("", (600, -0.42), (720, -0.42), arrowprops=dict(arrowstyle="|-|", color=INK, lw=1.8, shrinkA=0, shrinkB=0))
    ax.text(740, -0.42, "boundary, 120", ha="left", va="center", fontsize=16, color=INK)
    ax.plot([330, 330], [-0.75, 1.12], color=BLUE, lw=2, ls=(0, (4, 3)))
    ax.text(330, -0.95, "one call of work() ends, self.run = 90", ha="center", va="center", fontsize=16, color=BLUE)
    write("L11-key-timing", fig)


def lab_tree():
    rows = [
        (0, "gr-l11lab/", INK, "gr_modtool newmod l11lab"),
        (1, "grc/", INK, ""),
        (2, "l11lab_key_decoder.block.yml", NAVY, "Step 11: label, make, parameters, input"),
        (1, "python/l11lab/", INK, ""),
        (2, "key_decoder.py", NAVY, "Step 10: your class, renamed key_decoder"),
        (2, "qa_key_decoder.py", NAVY, "Step 12: your unit test"),
        (2, "CMakeLists.txt", PURPLE, "Step 10: gr_python_install lists key_decoder.py"),
        (1, "build/", GRAY, "Step 13: cmake, ctest, install"),
    ]
    fig, ax = plt.subplots(figsize=(8.4, 2.9))
    n = len(rows)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.4, n)
    ax.axis("off")
    for k, (ind, name, col, note) in enumerate(rows):
        y = n - 1 - k
        x = 0.15 + 0.42 * ind
        if ind:
            ax.plot([x - 0.3, x - 0.3, x - 0.08], [y + 0.5, y, y], color=RULE, lw=1.2)
        ax.text(x, y, name, ha="left", va="center", family=MONO, fontsize=10.5, color=col,
                fontweight="bold" if col in (NAVY, PURPLE) else "normal")
        if note:
            ax.text(5.0, y, note, ha="left", va="center", fontsize=10, color=PURPLE if col == PURPLE else GRAY)
    fig.savefig(OUT / "L11-lab-tree.png", dpi=110, bbox_inches="tight", facecolor="white")
    write("L11-lab-tree", fig)


def big_picture():
    """The lab's three blocks in a row: receiver canvas, module files, link canvas."""
    img = ROOT / "book/extras/viz/img"
    fig, axs = plt.subplots(3, 1, figsize=(11, 10), gridspec_kw={"height_ratios": [1.0, 0.75, 1.0]})
    for ax, (name, title) in zip(axs, [
            ("L11-chain-rx", "Steps 1-8: run the broken chain, write the Key Decoder"),
            ("L11-lab-tree", "Steps 9-14: put it in a module, gr-l11lab"),
            ("L11-chain-link", "Steps 15-18: write the Key Encoder, send your own line")]):
        ax.imshow(plt.imread(img / f"{name}.png")); ax.axis("off")
        ax.set_title(title, color=INK, fontsize=15, fontweight="bold", loc="left")
    fig.tight_layout(h_pad=1.5)
    fig.savefig(img / "L11-big-picture.png", dpi=100, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote L11-big-picture.png")


if __name__ == "__main__":
    import sys
    if "--lab" in sys.argv:
        lab_tree()
        raise SystemExit
    if "--big-picture" in sys.argv:
        big_picture()
        raise SystemExit
    for f in (where_code_lives, oot_tree, block_types, energy_steps, reshape_rows, hysteresis_test, key_timing,
              module_zip):
        f()
