#!/usr/bin/env python3
"""L9 figures (PAM theory).

  L09-pam-levels   : eight bits sent as 2-PAM and as Gray-coded 4-PAM, with
                     rectangular pulses, so the symbol rate halves for 4-PAM.
  L09-noise-2pam, L09-noise-2pam-more, L09-noise-4pam : received samples, one
                     per symbol, for 2-PAM with a little and with more noise,
                     and for 4-PAM at the same power with a little noise. No
                     error-rate numbers: noise is something to watch (ROADMAP,
                     "Sources and noise").
  L09-constellations : 2-PAM, Gray-coded 4-PAM, Gray-coded QPSK, and unlabeled
                     8-PSK on the I/Q plane, as on the 2025 deck's constellation
                     slides; the 8-PSK Gray code is left for the class to fill in.
  L09-rect-spectrum : one rectangular pulse and its spectrum, with the power
                     beyond the first nulls in purple.
  L09-rc-spectrum  : the raised-cosine spectrum for alpha = 0, 0.35, and 1, in
                     units of the symbol rate, with the bandwidth marked.
  L09-rc-pulses    : three raised-cosine pulses one symbol apart and their sum;
                     each pulse is zero at every other symbol instant.
  L09-rrc-tx, L09-rrc-rx, L09-rrc-both : the RRC spectrum at each end of the
                     link and the raised cosine that the two make together.
  L09-eye-anatomy  : a noiseless raised-cosine 2-PAM eye with the sampling
                     instant and the eye opening marked.
  L09-mf-band      : the class signal at noise amplitude 0.6 in frequency, and
                     the band that the matched filter passes.
  L09-sync-loop    : the three parts of the Symbol Sync block as a loop.

Color: navy is the signal. Purple is the one thing each figure points at (a
symbol, a wrong decision, the power outside the channel, the sum of the pulses,
the sampling instant, the matched filter), and teal is the second one (a
decision threshold, the eye opening).

The GNU Radio screenshots are not generated here: they are GNU Radio's own
windows under Xvfb at twice the usual pixel density (GDK_SCALE=2 for GRC,
QT_SCALE_FACTOR=2 for a running flowgraph), in GNU Radio's own colors.
L09-grc-*.png are the class flowgraphs with the blocks moved together;
L09-grc-matched-filter leaves out the two eye sinks and sets the receiver on a
second row. L09-spec-rect-rrc, L09-eye-*, and L09-timing are one plot of a
running window each, and L09-assignment-start is two blocks of the canvas above
two plots of the running window.

The retired deck keeps its own older copies in book/extras/slides/fig; this
script does not write there.

    python3 scripts/graphics/l09_figures.py
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from svg_font_stack import apply_font_stack  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "book/extras/viz/img"
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14,
                     "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.spines.top": False, "axes.spines.right": False})
RNG = np.random.default_rng(9)

# As in l03_figures.py: on the dark page each color takes its light partner.
DARK = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
        GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
DARK_CSS = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
    f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in DARK.items()
    for prop in ("fill", "stroke")) + "}</style>"

ALPHA = 0.35                                        # the roll-off of every L9 flowgraph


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


def rc(t, a):
    """Raised-cosine pulse, t in symbol periods."""
    t = np.asarray(t, float)
    out = np.sinc(t) * np.cos(np.pi * a * t)
    den = 1 - (2 * a * t) ** 2
    sing = np.abs(den) < 1e-8
    out[~sing] /= den[~sing]
    out[sing] = np.pi / 4 * np.sinc(1 / (2 * a))
    return out


def rc_shape(f, a):
    """Raised-cosine spectrum, f in multiples of the symbol rate."""
    af = np.abs(f)
    h = np.zeros_like(f)
    h[af <= (1 - a) / 2] = 1
    band = (af > (1 - a) / 2) & (af <= (1 + a) / 2)
    if a > 0:
        h[band] = 0.5 * (1 + np.cos(np.pi / a * (af[band] - (1 - a) / 2)))
    return h


def pam_levels():
    bits = [1, 0, 1, 1, 0, 0, 1, 0]
    gray = {(0, 0): -3, (0, 1): -1, (1, 1): 1, (1, 0): 3}
    s2 = [1 if b else -1 for b in bits]
    s4 = [gray[(bits[i], bits[i + 1])] for i in range(0, 8, 2)]
    fig, axs = plt.subplots(2, 1, figsize=(6.2, 5.6), sharex=True, gridspec_kw={"hspace": 0.3})
    for ax, s, T, lab, top in ((axs[0], s2, 1, "2-PAM: 1 bit per symbol", 1.75), (axs[1], s4, 2, "4-PAM: 2 bits per symbol", 5.2)):
        ax.axhline(0, color=RULE, lw=1.2)
        for k in range(len(s) + 1):
            ax.axvline(k * T, color=RULE, lw=1, ls=":")
        ax.plot(np.repeat(np.arange(len(s) + 1) * T, 2)[1:-1], np.repeat(s, 2), color=NAVY, lw=3)
        ax.plot([0, T], [s[0]] * 2, color=PURPLE, lw=5, solid_capstyle="butt", zorder=4)
        ax.set_title(lab, loc="left", fontsize=15, color=INK)
        ax.set_yticks([-1, 1] if T == 1 else [-3, -1, 1, 3])
        ax.set_yticklabels(["−1", "+1"] if T == 1 else ["−3", "−1", "+1", "+3"])
        for k in range(len(s)):
            ax.text((k + 0.5) * T, top, "".join(str(b) for b in bits[k * T:(k + 1) * T]), ha="center", va="center",
                    color=PURPLE if k == 0 else INK, fontsize=17)
    axs[0].set_ylim(-1.5, 2.2); axs[1].set_ylim(-3.9, 6.4)
    axs[1].set_xlabel("time (bit periods)"); axs[1].set_xticks(range(9)); axs[1].set_xlim(0, 8)
    write("L09-pam-levels", fig)


def pam_noise():
    rng = np.random.default_rng(448)
    n = 160
    l4 = np.array([-3, -1, 1, 3]) / np.sqrt(5)          # 4-PAM at the same average power as 2-PAM
    for name, lev, sig in (("2pam", np.array([-1.0, 1.0]), 0.25), ("2pam-more", np.array([-1.0, 1.0]), 0.6),
                           ("4pam", l4, 0.25)):
        tx = rng.choice(lev, n)
        rx = tx + rng.normal(0, sig, n)
        bad = lev[np.argmin(np.abs(rx[:, None] - lev[None, :]), axis=1)] != tx
        print(f"noise {name}: {bad.sum()} wrong of {n}")
        k = np.arange(n)
        fig, ax = plt.subplots(figsize=(4.9, 4.4))
        for t in (lev[1:] + lev[:-1]) / 2:
            ax.axhline(t, color=TEAL, lw=2, ls=(0, (4, 3)))
        ax.plot(k[~bad], rx[~bad], "o", color=NAVY, ms=4.2, mew=0)
        ax.plot(k[bad], rx[bad], "X", color=PURPLE, ms=11, mew=0)
        ax.set_yticks(np.round(lev, 2)); ax.set_yticklabels([f"{v:+.2g}".replace("-", "−") if len(lev) == 2 else f"{v:+.2f}".replace("-", "−") for v in lev])
        ax.set_ylim(-2.8, 2.8); ax.set_xlim(-2, n + 1)
        ax.set_xlabel("symbol number"); ax.set_xticks([0, 80, 160])
        ax.set_title(f"{bad.sum()} wrong of {n}", fontsize=15, color=PURPLE if bad.any() else INK)
        write(f"L09-noise-{name}", fig)


def constellations():
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.5), gridspec_kw={"wspace": 0.16})
    l4 = np.array([-3, -1, 1, 3]) / np.sqrt(5)
    sets = (("2-PAM", [(-1, 0, "0"), (1, 0, "1")]),
            ("4-PAM", [(x, 0, b) for x, b in zip(l4, ["00", "01", "11", "10"])]),
            ("QPSK", [(np.cos(a), np.sin(a), b) for a, b in
                      zip(np.pi / 4 * np.array([1, 3, 5, 7]), ["00", "01", "11", "10"])]),
            ("8-PSK", [(np.cos(a), np.sin(a), "") for a in np.pi / 4 * np.arange(8)]))
    th = np.linspace(0, 2 * np.pi, 200)
    for ax, (title, pts) in zip(axes, sets):
        ax.axhline(0, color=RULE, lw=1.2); ax.axvline(0, color=RULE, lw=1.2)
        if "PSK" in title:
            ax.plot(np.cos(th), np.sin(th), color=RULE, lw=1.2, ls=":")
        for x, y, b in pts:
            ax.plot(x, y, "o", color=NAVY, ms=11)
            ax.text(x, y + 0.2, b, ha="center", va="bottom", color=INK, fontsize=17)
        ax.set_title(title, fontsize=16, color=INK)
        ax.text(1.72, -0.06, "I", ha="right", va="top", color=GRAY, fontsize=14)
        ax.text(0.07, 1.68, "Q", ha="left", va="top", color=GRAY, fontsize=14)
        ax.set_xlim(-1.75, 1.75); ax.set_ylim(-1.35, 1.7); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    write("L09-constellations", fig)


def rect_spectrum():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.2, 5.6), gridspec_kw={"height_ratios": [1, 1.9], "hspace": 0.6})
    a1.plot([-1.6, 0, 0, 1, 1, 2.6], [0, 0, 1, 1, 0, 0], color=NAVY, lw=3)
    span(a1, (0, 1.22), (1, 1.22))
    a1.text(0.5, 1.32, "$T = 1/R_s$", ha="center", va="bottom", color=INK, fontsize=16)
    a1.set_xlim(-1.6, 2.6); a1.set_ylim(-0.1, 1.75); a1.set_yticks([]); a1.set_xticks([]); a1.set_xlabel("time")
    f = np.linspace(-4, 4, 3201)
    db = 20 * np.log10(np.maximum(np.abs(np.sinc(f)), 1e-3))
    side = db[(f > 1) & (f < 2)].max()
    print(f"first sidelobe {side:.2f} dB at f = {f[(f > 1) & (f < 2)][db[(f > 1) & (f < 2)].argmax()]:.2f} Rs")
    for lo, hi, col in ((-4, -1, PURPLE), (-1, 1, NAVY), (1, 4, PURPLE)):
        m = (f >= lo) & (f <= hi)
        a2.plot(f[m], np.maximum(db[m], -40), color=col, lw=2.4)
        if col == PURPLE:
            a2.fill_between(f[m], -40, np.maximum(db[m], -40), color=PURPLE, alpha=0.16, lw=0)
    a2.plot([0, 1.95], [0, 0], color=GRAY, lw=1, ls=":"); a2.plot([1.43, 1.95], [side] * 2, color=GRAY, lw=1, ls=":")
    span(a2, (1.9, 0), (1.9, side))
    a2.text(2.0, side / 2, "13 dB", va="center", color=INK, fontsize=15)
    a2.set_xlim(-4, 4); a2.set_ylim(-40, 3); a2.set_yticks([-40, -20, 0]); a2.set_yticklabels(["−40", "−20", "0"])
    a2.set_xticks(range(-4, 5)); a2.set_xticklabels(["", "−3", "−2", "−1", "0", "1", "2", "3", ""])
    a2.set_xlabel("frequency (multiples of $R_s$)"); a2.set_ylabel("dB")
    write("L09-rect-spectrum", fig)


def rc_spectrum():
    f = np.linspace(-1.25, 1.25, 2001)
    fig, ax = plt.subplots(figsize=(6.2, 4.7))
    for a, ls in ((0.0, "--"), (1.0, "-")):
        ax.plot(f, rc_shape(f, a), color=GRAY, lw=1.8, ls=ls)
    ax.plot(f, rc_shape(f, ALPHA), color=NAVY, lw=3.4)
    e = (1 + ALPHA) / 2
    for s in (-1, 1):
        ax.plot([s * e] * 2, [0, -0.17], color=PURPLE, lw=1.4)
    span(ax, (-e, -0.12), (e, -0.12), PURPLE)
    ax.text(0, -0.16, "$B = 1.35R_s$", ha="center", va="top", color=PURPLE, fontsize=17)
    ax.annotate("α = 0", (-0.5, 0.93), (-0.72, 0.93), ha="right", va="center", color=GRAY, fontsize=15, arrowprops=dict(arrowstyle="-", color=GRAY, lw=1))
    ax.annotate("α = 0.35", (0.44, 0.75), (0.7, 0.86), ha="left", va="center", color=NAVY, fontsize=16, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1))
    ax.annotate("α = 1", (0.79, 0.105), (0.92, 0.36), ha="left", va="center", color=GRAY, fontsize=15, arrowprops=dict(arrowstyle="-", color=GRAY, lw=1))
    ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(["−1", "−0.5", "0", "0.5", "1"])
    ax.set_xlabel("frequency (multiples of $R_s$)"); ax.set_yticks([0, 1])
    ax.set_xlim(-1.25, 1.25); ax.set_ylim(-0.32, 1.06); ax.spines["left"].set_bounds(0, 1)
    write("L09-rc-spectrum", fig)


def rc_pulses():
    t = np.linspace(-3, 5, 2001)
    syms = [1, -1, 1]
    fig, ax = plt.subplots(figsize=(11, 3.7))
    ax.axhline(0, color=RULE, lw=1.2)
    for k in range(-3, 6):
        ax.axvline(k, color=RULE, lw=1, ls=":")
    total = np.zeros_like(t)
    for k, s in enumerate(syms):
        p = s * rc(t - k, ALPHA)
        total += p
        ax.plot(t, p, color=NAVY, lw=1.8, ls=("--", "-.", ":")[k])
    ax.plot(t, total, color=PURPLE, lw=3.4)
    for k, s in enumerate(syms):
        ax.plot(k, s, "o", color=PURPLE, ms=11, zorder=5)
        ax.text(k, s + (0.2 if s > 0 else -0.2), "+1" if s > 0 else "−1", ha="center", va="bottom" if s > 0 else "top", color=PURPLE, fontsize=16)
    ax.set_xlabel("time (symbol periods)"); ax.set_xticks(range(-3, 6))
    ax.set_xticklabels([str(k).replace("-", "−") for k in range(-3, 6)])
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlim(-3, 5); ax.set_ylim(-1.75, 1.75)
    write("L09-rc-pulses", fig)


def rrc_split():
    f = np.linspace(-1, 1, 1601)
    h = rc_shape(f, ALPHA)
    for name, y, col in (("tx", np.sqrt(h), NAVY), ("rx", np.sqrt(h), NAVY), ("both", h, PURPLE)):
        fig, ax = plt.subplots(figsize=(4.9, 3.3))
        if name == "both":
            ax.plot(f, np.sqrt(h), color=NAVY, lw=1.6, ls="--")
        ax.plot(f, y, color=col, lw=3.4)
        ax.set_xlim(-1, 1); ax.set_ylim(0, 1.12); ax.set_yticks([0, 1])
        ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(["−1", "−0.5", "0", "0.5", "1"])
        ax.set_xlabel("frequency (multiples of $R_s$)")
        write(f"L09-rrc-{name}", fig)


def eye_anatomy():
    sps, n = 16, 94
    sym = RNG.choice([-1, 1], n)
    h = rc(np.arange(-8 * sps, 8 * sps + 1) / sps, ALPHA)
    up = np.zeros(n * sps)
    up[::sps] = sym
    y = np.convolve(up, h)
    d = 8 * sps
    fig, ax = plt.subplots(figsize=(6.2, 4.9))
    for k in range(12, n - 12):
        c = d + k * sps
        ax.plot(np.arange(-sps, sps + 1) / sps, y[c - sps:c + sps + 1], color=NAVY, lw=1, alpha=0.4)
    lo = min(y[d + k * sps] for k in range(12, n - 12) if sym[k] > 0)
    print(f"eye: smallest +1 sample {lo:.4f}")
    ax.plot([0, 0], [-1.8, 1.8], color=PURPLE, lw=2.2, ls=(0, (4, 3)))
    ax.text(0, 1.86, "sample here", color=PURPLE, fontsize=17, ha="center", va="bottom")
    span(ax, (0, -lo), (0, lo), TEAL)
    ax.text(0.035, 0.0, "eye\nopening", color=TEAL, fontsize=15, va="center")
    ax.set_xticks([-1, -0.5, 0, 0.5, 1]); ax.set_xticklabels(["−T", "−T/2", "0", "T/2", "T"])
    ax.set_yticks([-1, 0, 1]); ax.set_yticklabels(["−1", "0", "+1"])
    ax.set_xlabel("time from the symbol instant")
    ax.set_ylim(-1.8, 2.15); ax.set_xlim(-1, 1); ax.spines["left"].set_bounds(-1.8, 1.8)
    write("L09-eye-anatomy", fig)


def mf_band():
    """The class signal has average power 1 in Rs = 4 kHz of noise bandwidth, and
    noise of amplitude 0.6 has power 0.36 spread over the 32 kHz sample rate."""
    f = np.linspace(-16, 16, 3201)
    noise = 0.36 / 32
    ref = 1 / 4 + noise
    db = lambda p: 10 * np.log10(p / ref)   # noqa: E731
    shape = rc_shape(f / 4, ALPHA)
    floor = db(noise)
    print(f"mf band: noise floor {floor:.1f} dB below the signal")
    fig, ax = plt.subplots(figsize=(4.9, 4.4))
    ax.fill_between(f, -24, floor, color=GRAY, alpha=0.25, lw=0)
    ax.plot(f, db(shape / 4 + noise), color=NAVY, lw=3)
    e = 4 * (1 + ALPHA) / 2
    ax.plot([-e, -e, e, e], [-24, 2, 2, -24], color=PURPLE, lw=2.4, ls=(0, (4, 3)))
    ax.text(0, 3, "matched filter", ha="center", va="bottom", color=PURPLE, fontsize=16)
    ax.annotate("signal", (2.0, -3), (5.5, -3), ha="left", va="center", color=NAVY, fontsize=16, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1.2))
    for x in (-9.6, 9.6):
        ax.text(x, (floor - 24) / 2, "noise", ha="center", va="center", color=INK, fontsize=16)
    ax.set_xlim(-16, 16); ax.set_ylim(-24, 7); ax.set_xticks([-16, -8, 0, 8, 16]); ax.set_xticklabels(["−16", "−8", "0", "8", "16"])
    ax.set_yticks([]); ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("power (dB scale)")
    write("L09-mf-band", fig)


def sync_loop():
    fig, ax = plt.subplots(figsize=(12, 3.5))
    ax.axis("off")

    def box(x, y, w, h, head, sub, color=NAVY):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=TINT, ec=color, lw=2))
        ax.text(x + w / 2, y + h * 0.66, head, ha="center", va="center", color=INK, fontsize=17)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", color=GRAY, fontsize=14.5)

    def arrow(a, b, col=NAVY):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, mutation_scale=20, shrinkA=0, shrinkB=0))

    box(3.6, 2.0, 3.2, 1.1, "Interpolator", "Samples per symbol: 8")
    box(7.1, 0.1, 3.6, 1.1, "Timing error detector", "Gardner")
    box(2.6, 0.1, 3.4, 1.1, "Loop filter", "Loop bandwidth: 0.045")
    arrow((0.2, 2.55), (3.6, 2.55)); arrow((6.8, 2.55), (12.6, 2.55))
    ax.text(1.85, 2.7, "8 samples a symbol", ha="center", va="bottom", color=INK, fontsize=15.5)
    ax.text(10.85, 2.7, "1 sample a symbol", ha="center", va="bottom", color=INK, fontsize=15.5)
    arrow((8.9, 2.55), (8.9, 1.2)); arrow((7.1, 0.65), (6.0, 0.65), PURPLE); arrow((4.7, 1.2), (4.7, 2.0), PURPLE)
    ax.text(6.55, 0.78, "early\nor late", ha="center", va="bottom", color=PURPLE, fontsize=15.5)
    ax.text(4.55, 1.6, "move the sampling instant", ha="right", va="center", color=PURPLE, fontsize=15.5)
    ax.set_xlim(0.1, 12.7); ax.set_ylim(0, 3.3)
    write("L09-sync-loop", fig)


if __name__ == "__main__":
    for draw in (pam_levels, pam_noise, constellations, rect_spectrum, rc_spectrum, rc_pulses, rrc_split,
                 eye_anatomy, mf_band, sync_loop):
        draw()
