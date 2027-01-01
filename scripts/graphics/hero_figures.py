#!/usr/bin/env python3
"""ECE 448 title-page hero figures: one picture per lesson, for the right half of the
title frame.

Neil, 2026-12-24, on what a title page is for: "should it have an image for
eye candy? I think yes", and of the three ways to get one, "Purpose-made hero
figure". A hero is drawn to be looked at while cadets walk in, so it carries
no labels, no axes, and no caption. It shows the lesson's subject in the
lesson's own drawing style and colors: blue for the thing itself, purple and
teal where two things need telling apart.

    python scripts/graphics/hero_figures.py          # all
    python scripts/graphics/hero_figures.py L02      # one

Output: book/extras/viz/img/LNN-hero.svg, transparent, so it sits on the
light and the dark page alike. Use mid-tones; a near-black or near-white
stroke disappears on one of the two.
"""
from __future__ import annotations
import io
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba


from matplotlib.patches import Circle, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_font_stack import apply_font_stack  # noqa: E402

BLUE = "#2f7fc4"      # mid blue: reads on white and on the dark page
PURPLE = "#a04f93"
TEAL = "#1f8a9c"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"

plt.rcParams.update({"svg.fonttype": "none"})


def save(fig, name):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight", pad_inches=0.02, transparent=True)
    plt.close(fig)
    (OUT / name).write_text(apply_font_stack(buf.getvalue()), encoding="utf-8")
    print("wrote", OUT / name)


def l01():
    """Lesson 1, the spectrum: traces of a busy band stacked back in time, blue,
    with one steady signal (purple) and one that comes and goes (teal)."""
    rng = np.random.default_rng(448)
    f = np.linspace(0, 10, 500)
    fig, ax = plt.subplots(figsize=(7.2, 6.0)); ax.axis("off")
    for k in range(15, -1, -1):
        sm = np.convolve(rng.standard_normal(540), np.hanning(25) / 9, "same")[20:520]
        y = 0.07 * np.abs(sm)
        bump = lambda c, w, h: h * np.exp(-(((f - c) / w) ** 4))
        back = y + bump(1.5, 0.35, 0.55 + 0.1 * rng.random()) + bump(8.4, 0.5, 0.4 + 0.1 * rng.random())
        pu = bump(4.0, 0.33, 1.15 + 0.15 * rng.random())
        te = bump(6.4, 0.16, 1.0) if k % 4 in (0, 1) else 0 * f
        b, x = 0.42 * k, 0.16 * k
        a = 1 - 0.045 * k
        ax.plot(f + x, back + pu + te + b, color=to_rgba(BLUE, a), lw=2.0)
        m = (f > 3.5) & (f < 4.5); ax.plot(f[m] + x, (back + pu + b)[m], color=to_rgba(PURPLE, a), lw=3.0)
        m = (f > 6.1) & (f < 6.7)
        if k % 4 in (0, 1): ax.plot(f[m] + x, (back + te + b)[m], color=to_rgba(TEAL, a), lw=3.0)
    save(fig, "L01-hero.svg")


def l02():
    """Lesson 2, the link budget: a wave leaves the transmitting antenna and
    weakens as it spreads, until a dish collects what reaches it."""
    fig, ax = plt.subplots(figsize=(7.0, 5.6))
    ax.set_aspect("equal"); ax.axis("off")
    x0, y0 = 0.0, 5.0                              # the radiating element
    # wavefronts: each one longer, thinner, and fainter than the last
    n = 11
    for k in range(n):
        r = 0.85 + 0.72 * k
        t = np.radians(np.linspace(-37, 28, 90))
        ax.plot(x0 + r * np.cos(t), y0 + r * np.sin(t), lw=6.2 / (1 + 0.36 * k),
                color=to_rgba(BLUE, 0.95 - 0.055 * k), solid_capstyle="round")
    # transmitter: a mast on a lattice tower
    ax.plot([x0, x0], [y0 - 0.75, y0 + 0.75], color=PURPLE, lw=8, solid_capstyle="round")
    top, bot, h0, h1 = 0.16, 0.95, y0 - 0.95, 0.0
    lev = np.linspace(0, 1, 6)
    hw = lambda u: top + (bot - top) * u
    yy = lambda u: h0 + (h1 - h0) * u
    for s in (-1, 1):
        ax.plot([x0 + s * top, x0 + s * bot], [h0, h1], color=PURPLE, lw=3.4, solid_capstyle="round")
    for i, (a, b) in enumerate(zip(lev[:-1], lev[1:])):
        for s in (-1, 1):
            ax.plot([x0 - s * hw(a), x0 + s * hw(b)], [yy(a), yy(b)], color=to_rgba(PURPLE, 0.7), lw=1.8)
        ax.plot([x0 - hw(b), x0 + hw(b)], [yy(b)] * 2, color=to_rgba(PURPLE, 0.7), lw=1.8)
    # receiver: a dish on a tripod, facing the transmitter
    vx, vy, foc = 9.35, 1.75, 0.95
    ang = np.arctan2(y0 - vy, x0 - vx)
    u, v = np.array([np.cos(ang), np.sin(ang)]), np.array([-np.sin(ang), np.cos(ang)])
    q = np.linspace(-1.35, 1.35, 60)
    pts = np.array([vx, vy]) + np.outer(q ** 2 / (4 * foc), u) + np.outer(q, v)
    ax.fill(pts[:, 0], pts[:, 1], color=to_rgba(TEAL, 0.22), lw=0)
    ax.plot(pts[:, 0], pts[:, 1], color=TEAL, lw=7, solid_capstyle="round")
    f = np.array([vx, vy]) + foc * u
    for e in (pts[0], pts[-1]):
        ax.plot([e[0], f[0]], [e[1], f[1]], color=to_rgba(TEAL, 0.8), lw=2)
    ax.plot(*f, "o", ms=11, color=TEAL)
    base = np.array([vx, vy]) - 0.12 * u
    ax.plot([base[0], base[0] + 0.1], [base[1], 0.85], color=TEAL, lw=5, solid_capstyle="round")
    for dx in (-0.55, 0.1, 0.75):
        ax.plot([base[0] + 0.1, base[0] + 0.1 + dx], [0.85, 0], color=TEAL, lw=3.4, solid_capstyle="round")
    ax.set_xlim(-1.1, 10.6); ax.set_ylim(-0.15, 9.1)
    save(fig, "L02-hero.svg")


def l03():
    """Lesson 3, signal space: 8-PSK received through noise. Each point has
    become a cloud, the boundaries run between the clouds, and the few samples
    that strayed into a neighbor's region stand out."""
    rng = np.random.default_rng(3)
    fig, ax = plt.subplots(figsize=(6.4, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    ang = np.pi / 4 * np.arange(8) + np.pi / 8
    c = np.exp(1j * ang)
    for a in ang + np.pi / 8:                      # the decision boundaries
        ax.plot([0.12 * np.cos(a), 1.62 * np.cos(a)], [0.12 * np.sin(a), 1.62 * np.sin(a)],
                color=TEAL, lw=2.0, alpha=0.6, solid_capstyle="round")
    for p in c:                                    # a soft glow behind each cloud
        for r in np.linspace(0.36, 0.08, 8):
            ax.add_patch(Circle((p.real, p.imag), r, fc=BLUE, ec="none", alpha=0.045))
    k = np.repeat(np.arange(8), 52)
    z = c[k] + 0.155 * (rng.standard_normal(k.size) + 1j * rng.standard_normal(k.size))
    wrong = np.argmin(np.abs(z[:, None] - c[None, :]), axis=1) != k
    ax.scatter(z[~wrong].real, z[~wrong].imag, s=26, color=BLUE, alpha=0.62, lw=0)
    ax.scatter(z[wrong].real, z[wrong].imag, s=62, color=PURPLE, lw=0, zorder=4)
    ax.scatter(c.real, c.imag, s=210, color=BLUE, edgecolor="white", lw=2.2, zorder=5)
    ax.set_xlim(-1.65, 1.65); ax.set_ylim(-1.65, 1.65)
    save(fig, "L03-hero.svg")


def l04():
    """Lesson 4, the SDR: one wave arrives at the antenna, passes through the
    radio, and leaves it as two streams of samples, I and Q."""
    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    ax.set_aspect("equal"); ax.axis("off")
    x0, y0 = 5.9, 3.0                              # the radio
    # the wave, growing brighter as it reaches the antenna
    x = np.linspace(0, 3.0, 181)
    y = y0 + 0.95 * np.sin(2 * np.pi * x / 1.2)
    for k in range(0, x.size - 1, 4):
        ax.plot(x[k:k + 5], y[k:k + 5], color=to_rgba(BLUE, 0.2 + 0.8 * k / x.size), lw=6.5, solid_capstyle="butt")
    ax.plot([3.45, 3.45], [y0 - 0.02, y0 + 2.6], color=BLUE, lw=8, solid_capstyle="round")
    ax.plot([3.45, x0 - 1.3], [y0, y0], color=BLUE, lw=5, solid_capstyle="round")
    ax.add_patch(FancyBboxPatch((x0 - 1.3, y0 - 1.5), 2.6, 3.0, boxstyle="round,pad=0,rounding_size=0.32",
                                fc=to_rgba(BLUE, 0.16), ec=BLUE, lw=6))
    for s in (-1, 1):
        ax.plot([x0 - 0.5, x0 + 0.5], [y0 - 0.5 * s, y0 + 0.5 * s], color=BLUE, lw=6, solid_capstyle="round")
    # the two sample streams, a quarter cycle apart
    n = np.arange(15)
    for yc, ph, col in ((4.35, 0.0, PURPLE), (1.65, np.pi / 2, TEAL)):
        xs = x0 + 1.9 + 0.34 * n
        v = 1.05 * np.cos(2 * np.pi * n / 9 - ph)
        ax.plot([xs[0] - 0.2, xs[-1] + 0.2], [yc, yc], color=to_rgba(col, 0.55), lw=2)
        ax.vlines(xs, yc, yc + v, color=col, lw=3)
        ax.plot(xs, yc + v, "o", color=col, ms=11)
    ax.set_xlim(-0.2, 12.9); ax.set_ylim(0.4, 5.8)
    save(fig, "L04-hero.svg")


def l05():
    """Lesson 5, the first flowgraph: a source block feeds a throttle, which
    feeds two sinks, one showing the tone in time and one in frequency."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
    fig, ax = plt.subplots(figsize=(7.0, 5.8))
    ax.set_aspect("equal"); ax.axis("off")

    def block(x, y, w, h, col):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.22",
                                    fc=to_rgba(col, 0.10), ec=col, lw=4))

    def port(x, y):
        ax.add_patch(Rectangle((x - 0.17, y - 0.17), 0.34, 0.34, fc=BLUE, ec="none", zorder=4))

    def wire(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-", lw=4, color=BLUE, zorder=2,
                                     connectionstyle="arc3,rad=0" if a[1] == b[1] else
                                     f"angle3,angleA=0,angleB={70 if b[1] > a[1] else -70}"))

    block(0, 3.0, 2.6, 2.2, BLUE)                  # the source: one rotating phasor
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(1.3 + 0.75 * np.cos(t), 4.1 + 0.75 * np.sin(t), color=to_rgba(BLUE, 0.55), lw=2.4)
    for k in range(8):
        a = 0.75 - 0.42 * k
        ax.plot(1.3 + 0.75 * np.cos(a), 4.1 + 0.75 * np.sin(a), "o", ms=11 if k == 0 else 7,
                color=to_rgba(BLUE, 1 - 0.11 * k))
    ax.plot([1.3, 1.3 + 0.75 * np.cos(0.75)], [4.1, 4.1 + 0.75 * np.sin(0.75)], color=BLUE, lw=3.6, solid_capstyle="round")
    block(3.6, 3.4, 1.1, 1.4, BLUE)                # the throttle
    for u in (3.95, 4.35):
        ax.plot([u, u], [3.8, 4.4], color=BLUE, lw=5, solid_capstyle="round")
    block(6.0, 4.7, 4.0, 3.0, BLUE)                # the time sink: I and Q
    x = np.linspace(0, 1, 300)
    for ph, col in ((0, PURPLE), (np.pi / 2, TEAL)):
        ax.plot(6.45 + 3.1 * x, 6.2 + 0.95 * np.cos(4.6 * np.pi * x - ph), color=col, lw=5, solid_capstyle="round")
    block(6.0, 0.5, 4.0, 3.0, BLUE)                # the frequency sink: one spike
    ax.plot([6.45, 9.55], [1.05, 1.05], color=to_rgba(BLUE, 0.6), lw=3, solid_capstyle="round")
    ax.plot([8.55, 8.55], [1.05, 3.0], color=BLUE, lw=8, solid_capstyle="round")
    wire((2.6, 4.1), (3.6, 4.1)); wire((4.7, 4.1), (6.0, 6.2)); wire((4.7, 4.1), (6.0, 2.0))
    for px, py in ((2.6, 4.1), (3.6, 4.1), (4.7, 4.1), (6.0, 6.2), (6.0, 2.0)):
        port(px, py)
    ax.set_xlim(-0.2, 10.2); ax.set_ylim(0.3, 7.9)
    save(fig, "L05-hero.svg")


def l06():
    """Lesson 6, AM: a carrier whose peaks trace the message, and the message
    recovered from them below."""
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    ax.axis("off")
    t = np.linspace(0, 2, 6001)
    msg = 0.6 * np.cos(2 * np.pi * t - 0.9) + 0.4 * np.cos(2 * np.pi * 2.5 * t - 0.4)
    env = 1 + 0.75 * msg
    y = 2.1 + env * np.cos(2 * np.pi * 13 * t)
    ax.fill_between(t, 2.1 - env, 2.1 + env, color=to_rgba(BLUE, 0.10), lw=0)
    ax.plot(t, y, color=BLUE, lw=2.6, solid_joinstyle="round")
    ax.plot(t, 2.1 + env, color=PURPLE, lw=7, solid_capstyle="round")
    ax.plot(t, 2.1 - env, color=to_rgba(PURPLE, 0.4), lw=4, solid_capstyle="round")
    ax.plot(t, -0.75 + 0.62 * msg, color=TEAL, lw=7, solid_capstyle="round")
    ax.set_xlim(-0.03, 2.03); ax.set_ylim(-1.5, 4.0)
    save(fig, "L06-hero.svg")


def l07():
    """Lesson 7, FM: a carrier whose frequency follows a message. The carrier
    keeps its height; its cycles crowd together (purple) where the message is
    high and spread apart (teal) where it is low."""
    from matplotlib.collections import LineCollection
    from matplotlib.colors import LinearSegmentedColormap
    fig, ax = plt.subplots(figsize=(7.4, 5.4)); ax.axis("off")
    t = np.linspace(0, 1, 1601)
    x = -np.cos(2 * np.pi * 1.5 * t)
    y = np.cos(2 * np.pi * np.cumsum(13 + 9 * x) / t.size)
    cm = LinearSegmentedColormap.from_list("f", [TEAL, BLUE, PURPLE])
    for amp, y0, vals, lw in ((0.62, 2.55, x, 9), (1.25, 0, y, 6.5)):
        pts = np.column_stack([t * 7.4, y0 + amp * vals])[:, None, :]
        lc = LineCollection(np.concatenate([pts[:-2:2], pts[2::2]], axis=1), cmap=cm, lw=lw, capstyle="round")
        lc.set_array(x[:-2:2]); ax.add_collection(lc)
    ax.set_xlim(-0.1, 7.5); ax.set_ylim(-1.5, 3.4)
    save(fig, "L07-hero.svg")


def l08():
    """Lesson 8, FSK: a pattern of bits, and under it the wave that sends them,
    which turns fast for each 1 and slowly for each 0."""
    bits = [1, 0, 1, 1, 0, 0, 1]
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    ax.axis("off")
    n = 240
    for i, b in enumerate(bits):
        col = PURPLE if b else TEAL
        if i and b != bits[i - 1]:
            ax.plot([i, i], [4.0, 5.6], color=to_rgba(BLUE, 0.45), lw=3)
        ax.plot([i, i + 1], [5.6 if b else 4.0] * 2, color=col, lw=9, solid_capstyle="round")
        x = np.linspace(0, 1, n)
        ax.plot(i + x, 1.35 + 1.3 * np.sin(2 * np.pi * (4 if b else 2) * x), color=col, lw=6, solid_capstyle="round")
        if i:
            ax.plot([i, i], [2.9, 3.75], color=to_rgba(BLUE, 0.35), lw=2, ls=(0, (2, 2.5)))
    ax.set_xlim(-0.15, 7.15); ax.set_ylim(-0.2, 5.9)
    save(fig, "L08-hero.svg")


def l09():
    """Lesson 9, PAM: an open eye. Many symbols drawn on top of each other all
    pass through one of two levels at the instant the receiver samples."""
    rng = np.random.default_rng(12)
    fig, ax = plt.subplots(figsize=(7.4, 5.4)); ax.axis("off")
    t = np.linspace(-1.5, 1.5, 361)
    a = 0.35

    def rc(u):
        den = 1 - (2 * a * u) ** 2
        den = np.where(np.abs(den) < 1e-6, 1e-6, den)
        return np.sinc(u) * np.cos(np.pi * a * u) / den

    for _ in range(64):
        s = rng.choice([-1, 1], 17)
        y = sum(v * rc(t - (k - 8)) for k, v in enumerate(s))
        ax.plot(t, y, color=to_rgba(BLUE, 0.34), lw=2.6, solid_capstyle="round")
    for lvl, col in ((1, PURPLE), (-1, TEAL)):
        for u in (-1, 0, 1):
            ax.plot(u, lvl, "o", color=col, ms=21, zorder=5)
    ax.set_xlim(-1.53, 1.53); ax.set_ylim(-1.75, 1.75)
    save(fig, "L09-hero.svg")


def l10():
    """Lesson 10, ASCII over PAM: the shaped wave that carries a line of text,
    sampled once a bit, and under it the bits as the text's bytes, one a row."""
    fig, ax = plt.subplots(figsize=(7.4, 5.6)); ax.set_aspect("equal"); ax.axis("off")
    text = b"USAFA"
    bits = np.unpackbits(np.frombuffer(text, dtype=np.uint8)).astype(int)
    a, n = 0.35, 16                                # a raised-cosine pulse, samples a bit
    t = np.arange(-6 * n, 6 * n + 1) / n + 1e-9
    h = np.sinc(t) * np.cos(np.pi * a * t) / (1 - (2 * a * t) ** 2)
    x = np.zeros(24 * n); x[::n] = 2 * bits[:24] - 1
    y = np.convolve(x, h, mode="same")
    k = np.arange(4 * n, 20 * n + 1)
    X = lambda i: (i / n - 4) * 0.62
    ax.plot(X(k), 6.4 + 1.0 * y[k], color=BLUE, lw=6, solid_capstyle="round", solid_joinstyle="round")
    for b in range(4, 21):
        ax.plot(X(b * n), 6.4 + 1.0 * y[b * n], "o", ms=15, color=PURPLE if bits[b] else TEAL, mec="white", mew=2)
    for c in range(8):
        for r in range(len(text)):
            v = bits[8 * r + c]
            ax.add_patch(Circle((0.55 + c * 1.26, 4.1 - r * 0.98), 0.38, fc=PURPLE if v else to_rgba(TEAL, 0.14),
                                ec=PURPLE if v else TEAL, lw=3))
    ax.set_xlim(-0.35, 10.3); ax.set_ylim(-0.4, 8.0)
    save(fig, "L10-hero.svg")


def l11():
    """Lesson 11, a block of our own: bursts of a keyed carrier go in, and a
    clean on-off key comes out."""
    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    ax.set_aspect("equal"); ax.axis("off")
    bx, w, h, y0 = 5.0, 3.2, 3.6, 2.5
    x = np.linspace(0, bx - 0.35, 1500)
    on = (x < 0.75) | ((x > 1.45) & (x < 3.55)) | (x > 4.2)
    rng = np.random.default_rng(11)
    ax.plot(x, y0 + on * 1.35 * np.sin(2 * np.pi * 4.2 * x) + 0.05 * rng.normal(size=x.size),
            color=BLUE, lw=4, solid_joinstyle="round")
    ax.add_patch(FancyBboxPatch((bx, y0 - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.4",
                                fc=to_rgba(PURPLE, 0.14), ec=PURPLE, lw=8))
    # inside the block: a power trace that crosses one level
    u = np.linspace(0, 1, 200)
    ax.plot(bx + 0.5 + 2.2 * u, y0 - 1.0 + 2.1 / (1 + np.exp(-18 * (u - 0.5))), color=PURPLE, lw=7, solid_capstyle="round")
    ax.plot([bx + 0.5, bx + w - 0.5], [y0 + 0.05] * 2, color=to_rgba(PURPLE, 0.55), lw=3.5, ls=(0, (2, 1.6)))
    k0 = bx + w + 0.35                             # the key
    kx = np.array([0, 0.75, 0.75, 1.45, 1.45, 3.55, 3.55, 4.2, 4.2, 4.7])
    ky = np.array([1, 1, 0, 0, 1, 1, 0, 0, 1, 1])
    ax.plot(k0 + kx, y0 - 1.1 + 2.2 * ky, color=TEAL, lw=8, solid_capstyle="round", solid_joinstyle="round")
    ax.set_xlim(-0.1, k0 + 4.85); ax.set_ylim(0.3, 4.7)
    save(fig, "L11-hero.svg")


def l12():
    """Lesson 12, CW: a band full of Morse stations on a waterfall, each one a
    broken line at its own frequency, and two of them picked out."""
    code = {"U": "..-", "S": "...", "A": ".-", "F": "..-.", "E": ".", "C": "-.-.", "4": "....-", "8": "---..",
            "Q": "--.-", "D": "-..", "R": ".-.", "K": "-.-", "N": "-.", "T": "-", "O": "---"}
    fig, ax = plt.subplots(figsize=(7.2, 5.6)); ax.axis("off")
    rows = [("CQ DE", 3.0, 0.35), ("USAFA", 0.0, None), ("SKED", 1.6, 0.5), ("ECE 448", 2.2, None),
            ("QRT", 0.6, 0.28), ("QSO", 4.0, 0.42)]
    cols = {1: PURPLE, 3: TEAL}
    for k, (msg, y0, fade) in enumerate(rows):
        y = -y0
        while y < 30:
            for c in msg + " ":
                if c == " ":
                    y += 4
                    continue
                for s in code[c]:
                    n = 1 if s == "." else 3
                    if y >= 0 and y + n <= 30:
                        ax.plot([k, k], [y + 0.48, y + n - 0.48], lw=13, solid_capstyle="round",
                                color=cols.get(k) or to_rgba(BLUE, fade))
                    y += n + 1
                y += 2
    ax.set_xlim(-0.4, 5.4); ax.set_ylim(-0.8, 30.6)
    save(fig, "L12-hero.svg")


def l13():
    """Lesson 13, DTMF: a row tone and a column tone cross at the one key they
    name."""
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    for r in range(4):
        for c in range(3):
            on = (r, c) == (1, 1)
            ax.add_patch(FancyBboxPatch((1.7 * c + 0.12, 1.7 * (3 - r) + 0.12), 1.46, 1.46,
                                        boxstyle="round,pad=0,rounding_size=0.32", lw=8 if on else 4.5,
                                        fc=to_rgba(BLUE, 0.22 if on else 0.05), ec=to_rgba(BLUE, 1 if on else 0.55)))
    key = (2.55, 4.25)
    u = np.linspace(-3.1, key[0], 900)             # the row tone, slower
    ax.plot(u, key[1] + 0.42 * np.sin(2 * np.pi * 0.77 * (u - key[0])), color=PURPLE, lw=7, solid_capstyle="round")
    v = np.linspace(key[1], 9.6, 900)              # the column tone, faster
    ax.plot(key[0] + 0.42 * np.sin(2 * np.pi * 1.336 * (v - key[1])), v, color=TEAL, lw=7, solid_capstyle="round")
    ax.plot(*key, "o", color=BLUE, ms=26)
    ax.set_xlim(-3.2, 5.3); ax.set_ylim(-0.1, 9.7)
    save(fig, "L13-hero.svg")


def l14():
    """Lesson 14, HD Radio: an analog FM station (blue) with a digital sideband
    on each side, many narrow subcarriers (teal) with a reference (purple)
    every few."""
    fig, ax = plt.subplots(figsize=(7.6, 5.2)); ax.axis("off")
    x = np.linspace(-3.1, 3.1, 63)
    for v, h in zip(x, 5.0 * np.exp(-(x / 1.25) ** 2)):
        ax.plot([v, v], [0, h], color=to_rgba(BLUE, 0.8), lw=5.2, solid_capstyle="round")
    for s in (-1, 1):
        for i in range(19):
            ref = i % 6 == 0
            v = s * (3.55 + 0.155 * i)
            ax.plot([v, v], [0, 2.35 if ref else 1.7], color=PURPLE if ref else TEAL, lw=5.4 if ref else 4.4, solid_capstyle="round")
    ax.set_xlim(-6.6, 6.6); ax.set_ylim(-0.2, 5.3)
    save(fig, "L14-hero.svg")


def l15():
    """Lesson 15, mPSK: four clusters of a QPSK constellation, each at the end
    of the arc it was turning through before the loop stopped it."""
    fig, ax = plt.subplots(figsize=(6.6, 6.4))
    ax.set_aspect("equal"); ax.axis("off")
    rng = np.random.default_rng(15)
    for k, col in enumerate((BLUE, PURPLE, BLUE, TEAL)):
        a = np.pi / 4 + k * np.pi / 2
        t = np.linspace(a - 1.12, a - 0.1, 26)      # the arc, fading in
        for i, v in enumerate(t):
            u = i / (t.size - 1)
            ax.plot(3 * np.cos(v), 3 * np.sin(v), "o", ms=5 + 15 * u, mew=0, color=to_rgba(col, 0.06 + 0.34 * u))
        z = 0.27 * rng.normal(size=(90, 2))
        ax.plot(3 * np.cos(a) + z[:, 0], 3 * np.sin(a) + z[:, 1], "o", ms=9.5, mew=0, color=to_rgba(col, 0.8))
    ax.set_xlim(-3.7, 3.7); ax.set_ylim(-3.7, 3.7)
    save(fig, "L15-hero.svg")


def l16():
    """Lesson 16, frequency hopping: a transmitter (blue) steps from channel to
    channel down a waterfall, a receiver (teal) stays on it, and an interferer
    (purple) sits on one channel."""
    seq = [7, 2, 0, 6, 4, 1, 3, 5, 7, 2]
    fig, ax = plt.subplots(figsize=(7.2, 6.0)); ax.axis("off")
    ax.plot([4, 4], [0.6, -9.6], color=to_rgba(PURPLE, 0.85), lw=16, solid_capstyle="round")
    for a, b in zip(range(9), range(1, 10)):       # the path from one hop to the next
        ax.plot([seq[a], seq[b]], [-a, -b], color=to_rgba(BLUE, 0.3), lw=2.5, zorder=0)
    for h, c in enumerate(seq):
        ax.add_patch(FancyBboxPatch((c - 0.46, -h - 0.36), 0.92, 0.72, boxstyle="round,pad=0,rounding_size=0.2",
                                    fc="none", ec=TEAL, lw=4))
        ax.add_patch(FancyBboxPatch((c - 0.3, -h - 0.18), 0.6, 0.36, boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=BLUE, ec="none", zorder=3))
    ax.set_xlim(-0.7, 7.7); ax.set_ylim(-9.8, 0.8)
    save(fig, "L16-hero.svg")


def l17():
    """Lesson 17, reverse engineering: the five buttons of a remote, one frame
    each. The address never changes; the command (purple) and its check (teal)
    do."""
    fig, ax = plt.subplots(figsize=(7.4, 5.6)); ax.axis("off")
    for r in range(5):
        cmd = r + 1
        word = 0xA6 << 8 | cmd << 4 | (cmd ^ 0xF)
        for i in range(16):
            col = to_rgba(BLUE, 0.6) if i < 8 else PURPLE if i < 12 else TEAL
            n = 2 if (word >> (15 - i)) & 1 else 1
            ax.add_patch(FancyBboxPatch((3 * i + 0.12, -8.4 * r), n - 0.24 + 0.5, 5.2, boxstyle="round,pad=0,rounding_size=0.45",
                                        fc=col, ec="none"))
    ax.set_xlim(-0.5, 48); ax.set_ylim(-34.5, 6)
    save(fig, "L17-hero.svg")


def l18():
    """Lesson 18, ADS-B: an aircraft (blue) sends its message as pulses, one a
    bit, in the first half of the bit (purple) or the second (teal)."""
    fig, ax = plt.subplots(figsize=(7.0, 6.0)); ax.axis("off"); ax.set_aspect("equal")
    half = np.array([(0, 1), (.09, .82), (.1, .35), (.95, -.2), (.95, -.38), (.1, -.12), (.07, -.62), (.36, -.86), (.36, -1), (0, -.9)])
    body = np.vstack([half, (half * (-1, 1))[::-1]])
    a = np.radians(-62)
    ax.fill(*(body @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) * 2.1 + (5.3, 6.4)).T, color=BLUE, lw=0)
    for k in range(5):                                  # the wave spreading down from it
        t = np.radians(np.linspace(228, 312, 80)); r = 2.5 + 0.62 * k
        ax.plot(5.3 + r * np.cos(t), 6.4 + r * np.sin(t), color=to_rgba(BLUE, 0.75 - 0.13 * k), lw=5 - 0.6 * k, solid_capstyle="round")
    for k, b in enumerate([1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1]):
        ax.add_patch(FancyBboxPatch((0.9 * k + (0.06 if b else 0.49), -1.2), 0.32, 1.5, boxstyle="round,pad=0,rounding_size=0.1",
                                    fc=PURPLE if b else TEAL, ec="none"))
    ax.set_xlim(-0.2, 11); ax.set_ylim(-1.4, 8.6)
    save(fig, "L18-hero.svg")


def l19():
    """Lesson 19, AIS: eight bursts' smoothed frequency, one above the other,
    like a sea; two ships (purple and teal) stand out from the rest."""
    fig, ax = plt.subplots(figsize=(7.4, 5.8)); ax.axis("off")
    rng = np.random.default_rng(7)
    sps, n = 24, 15
    t = np.arange(4 * sps) - 0.5 * (4 * sps - 1)
    g = np.exp(-(np.pi * 0.4 * np.sqrt(2 / np.log(2)) * t / sps) ** 2)
    for r in range(8):
        lv = np.repeat(rng.choice([-1.0, 1.0], n + 8), sps)
        y = np.convolve(lv, g / g.sum(), "same")[4 * sps:-4 * sps]
        x = np.arange(y.size) / sps
        col, a = (PURPLE, 0.95) if r == 2 else (TEAL, 0.95) if r == 5 else (BLUE, 0.35 + 0.07 * r)
        ax.plot(x, 0.42 * y - 1.18 * r, color=to_rgba(col, a), lw=5.5, solid_capstyle="round", solid_joinstyle="round")
    ax.set_xlim(-0.3, n + 0.3); ax.set_ylim(-9.0, 0.8)
    save(fig, "L19-hero.svg")


def l20():
    """Lesson 20, QAM and OFDM: subcarriers side by side, each one zero at the
    others' centers, and above three of them the 16-QAM point each carries."""
    fig, ax = plt.subplots(figsize=(7.4, 6.4)); ax.axis("off")
    x = np.linspace(-4.6, 4.6, 1200)
    cols = {-2.5: BLUE, -0.0: PURPLE, 2.5: TEAL}
    for k in np.arange(-3.75, 3.76, 1.25):
        col = cols.get(k)
        ax.plot(x, 2.5 * np.sinc((x - k) / 1.25), color=col or to_rgba(BLUE, 0.4), lw=5 if col else 2.4,
                solid_capstyle="round", zorder=3 if col else 1)
    for (c, col), pick in zip(cols.items(), ((3, 2), (0, 3), (2, 0))):
        for i in range(4):
            for j in range(4):
                on = (i, j) == pick
                ax.plot(c + 0.52 * (i - 1.5), 4.55 + 0.52 * (j - 1.5), "o", ms=19 if on else 10, mew=0,
                        color=col if on else to_rgba(col, 0.32))
    ax.set_xlim(-4.6, 4.6); ax.set_ylim(-0.9, 5.7)
    save(fig, "L20-hero.svg")


if __name__ == "__main__":
    FIGS = {k.upper(): f for k, f in list(globals().items())
            if k[0] == "l" and k[1:].isdigit()}
    for key in (sys.argv[1:] or FIGS):
        FIGS[key.upper()]()
