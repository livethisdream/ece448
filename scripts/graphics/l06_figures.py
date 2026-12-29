#!/usr/bin/env python3
"""L6 figures (AM simulation): real GNU Radio screenshots, and the drawings beside them.

Every screenshot comes from the three flowgraphs in book/extras/grc/ running
under GNU Radio 3.10, none of which needs hardware. The modes:

  (no option)     the lesson page's screenshots, book/extras/viz/img. Each plot
                  is captured alone, at the size the page shows it, so its type
                  stays readable:
                    L06-am-scope, -am-check        L06-dsb-am.grc at m = 0.5
                    L06-over-scope, -over-check    the same at m = 1.4
                    L06-sc-spectrum, -sc-mixer     L06-dsb-sc.grc
                    L06-sc-phi0, L06-sc-phase      LO phase 0, and 30 over 90
                    L06-ssb-usb, -ssb-lsb          L06-ssb.grc, the two sidebands
                    L06-ssb-mistuned               USB, 200 Hz off
  --svg           the drawings: L06-dsbam, -detector, -lpf, -overmod-dip,
                  -ssb-steps, -on-air (Matplotlib, SciPy; no GNU Radio)
  --layouts DIR   the flowgraph copies in LAYOUTS, for the canvas shots
  --deck          the retired deck's whole-window screenshots, in
                  book/extras/slides/img/06-am-simulation, and L06-am-spectrum
  --canvas DIR    crops of the GRC canvas captures in DIR: grc-dsb-am.png,
                  grc-ssb.png, the three --layouts copies, and
                  grc-voice.png (the assignment's flowgraph, kept with its
                  key in ECE448-faculty, on a 1420x820 screen)

The captures replace the Audio Sink with a Throttle at the sound card's rate:
a container has no sound card, and ALSA's null device runs faster than real
time, far enough for the two message tones to slip out of phase.

The screenshot modes run under Xvfb with the GNU Radio Python:

    xvfb-run -a -s "-screen 0 1400x1000x24" /usr/bin/python3.12 scripts/graphics/l06_figures.py

The canvas shots come from

    xvfb-run -a -s "-screen 0 1280x820x24" scripts/grc/grc_canvas.sh book/extras/grc/L06-ssb.grc grc-ssb.png

  L06-big-picture : the L6 Lab's three blocks as a 2x2 grid of the GRC
                    canvases that scripts/graphics/lab_canvas.py takes of the
                    lab's own flowgraphs (L06-canvas-*). Run that first; this
                    step needs neither Xvfb nor GNU Radio:

    python3 scripts/graphics/l06_figures.py --big-picture
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE, DECK = ROOT / "book/extras/viz/img", ROOT / "book/extras/slides/img/06-am-simulation"
W, H = 1060, 900
# DSB-SC has a fourth row, the receiver mixer's spectrum, so its window is taller.
HEIGHT = {"L06-dsb-sc": 1260}

# Window rows (top, bottom), measured on the captures: the control row, the
# frequency sink, and the time sinks, plus DSB-SC's mixer spectrum. Each
# control band keeps a few pixels of margin above the slider labels.
AM_CTRL, AM_SPEC, AM_TIME = (20, 62), (0, 360), (365, 870)
CTRL, SPEC, TIME = (12, 58), (0, 445), (445, 870)
SC_SPEC, SC_TIME, SC_MIX = (0, 432), (432, 862), (862, 1245)

# (flowgraph, capture name, variable settings)
RUNS = [
    ("L06-dsb-am", "am-m05", {"m": 0.5}),
    ("L06-dsb-am", "am-m14", {"m": 1.4}),
    ("L06-dsb-sc", "sc-phi0", {"phi": 0}),
    ("L06-dsb-sc", "sc-phi90", {"phi": 90}),
    ("L06-ssb", "ssb-usb", {}),
    ("L06-ssb", "ssb-lsb", {"sideband": -1}),
    ("L06-ssb", "ssb-df", {"df": 200}),
]

SHOT = """
import os, sys, importlib.util
from PyQt5 import Qt
spec = importlib.util.spec_from_file_location("fg", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cls = [v for v in vars(m).values() if isinstance(v, type) and issubclass(v, Qt.QWidget) and hasattr(v, 'start')][0]
app = Qt.QApplication(sys.argv[:1]); tb = cls()
for kv in sys.argv[3:]:
    k, v = kv.split('=')
    win = getattr(tb, '_' + k + '_win', None)
    boxes = win.findChildren(Qt.QDoubleSpinBox) if win is not None else []
    boxes[0].setValue(float(v)) if boxes else getattr(tb, 'set_' + k)(float(v))
tb.resize(%d, int(os.environ['SHOT_H'])); tb.start(); tb.show()
def done():
    tb.grab().save(sys.argv[2]); tb.stop(); tb.wait(); app.quit()
Qt.QTimer.singleShot(3000, done); app.exec_()
""" % W


def capture(tmp: Path) -> dict:
    """Compile each flowgraph, run it headless, and return the captures by name."""
    (tmp / "shot.py").write_text(SHOT)
    (tmp / "asound.conf").write_text("pcm.!default { type null }\nctl.!default { type hw card 0 }\n")
    env = {**os.environ, "ALSA_CONFIG_PATH": str(tmp / "asound.conf")}
    for fg in sorted({r[0] for r in RUNS}):
        subprocess.run([sys.executable, "/usr/bin/grcc", "-o", str(tmp), str(ROOT / f"book/extras/grc/{fg}.grc")],
                       check=True, capture_output=True)
    from PIL import Image
    shots = {}
    for fg, name, sets in RUNS:
        out = tmp / f"{name}.png"
        py = tmp / (fg.replace("-", "_") + ".py")
        subprocess.run([sys.executable, str(tmp / "shot.py"), str(py), str(out)] + [f"{k}={v}" for k, v in sets.items()],
                       check=True, capture_output=True, env={**env, "SHOT_H": str(HEIGHT.get(fg, H))})
        shots[name] = Image.open(out).convert("RGB")
        print("captured", name)
    return shots


def stack(parts):
    from PIL import Image
    o = Image.new("RGB", (max(p.size[0] for p in parts), sum(p.size[1] for p in parts)), (239, 239, 239))
    y = 0
    for p in parts:
        o.paste(p, (0, y))
        y += p.size[1]
    return o


def save(name, im, outs=(DECK,)):
    for out in outs:
        out.mkdir(parents=True, exist_ok=True)
        im.save(out / f"{name}.png")
    print(f"wrote {name}.png")


def figures(s):
    band = lambda im, r: im.crop((0, r[0], W, r[1]))
    save("L06-am-spectrum", band(s["am-m05"], AM_SPEC), (PAGE, DECK))
    save("L06-am-envelope", stack([band(s["am-m05"], AM_CTRL), band(s["am-m05"], AM_TIME)]))
    save("L06-am-overmod", stack([band(s["am-m14"], AM_CTRL), band(s["am-m14"], AM_TIME)]))
    save("L06-sc-spectrum", band(s["sc-phi0"], SC_SPEC))
    save("L06-sc-mixer", stack([band(s["sc-phi0"], CTRL), band(s["sc-phi0"], SC_MIX)]))
    for k in ("sc-phi0", "sc-phi90"):
        save(f"L06-{k}", stack([band(s[k], CTRL), band(s[k], SC_TIME)]))
    save("L06-ssb-spectra", stack([band(s["ssb-usb"], SPEC), band(s["ssb-lsb"], SPEC)]))
    save("L06-ssb-mistuned", stack([band(s["ssb-df"], CTRL), band(s["ssb-df"], TIME)]))


# (page file, capture, crop box on the 1280x820 capture)
CROPS = [
    ("L06-grc-am-tx", "grc-am-tx-row", (0, 238, 640, 586)),
    ("L06-grc-am-rx", "grc-am-rx-row", (96, 292, 684, 552)),
    ("L06-grc-ssb-tx", "grc-ssb-row", (150, 292, 1186, 520)),
]


# Copies of the class flowgraphs with a few blocks moved together, so a slide
# can show them large enough to read. Only positions change; a block not named
# here is left out, and one at y >= 560 sits below the crop.
LAYOUTS = {
    "grc-ssb-row": ("L06-ssb", {"message": (250, 252), "hilbert": (400, 256), "modulator": (690, 244),
                                "take_real": (830, 264), "ssb_spectrum": (1020, 232), "carrier": (510, 316),
                                "tone_1k": (8, 560), "tone_2k5": (8, 700)}),
    "grc-am-tx-row": ("L06-dsb-am", {"tone_1k": (8, 184), "tone_2k5": (8, 328), "message": (176, 280),
                                     "times_m": (256, 276), "plus_1": (392, 276), "carrier": (360, 384),
                                     "modulator": (528, 288), "am_spectrum": (900, 300)}),
    "grc-am-rx-row": ("L06-dsb-am", {"tone_1k": (8, 700), "carrier": (8, 560), "modulator": (8, 246),
                                     "rectifier": (140, 262), "envelope_lpf": (260, 246), "scale": (470, 262),
                                     "dc_block": (140, 410), "volume": (320, 426), "audio_sink_0": (500, 418)}),
}


def layouts(out: Path):
    import yaml
    for name, (fg, row) in LAYOUTS.items():
        d = yaml.safe_load((ROOT / f"book/extras/grc/{fg}.grc").read_text())
        d["blocks"] = [b for b in d["blocks"] if b["name"] in row or b["id"].startswith(("variable", "import"))]
        for i, b in enumerate(d["blocks"]):
            b["states"]["coordinate"] = list(row.get(b["name"], (300 + 100 * i, 700)))
        d["connections"] = [c for c in d["connections"] if c[0] in row and c[2] in row]
        if name == "grc-am-rx-row":                 # the two inputs of the off-crop Multiply
            d["connections"].append(["tone_1k", "0", "modulator", "0"])
        (out / f"{name}.grc").write_text(yaml.safe_dump(d, sort_keys=False))


def canvases(src: Path):
    """Crop GRC canvas captures: drop the menu and toolbar, then trim the blank canvas."""
    from PIL import Image, ImageOps
    for n in ("dsb-am", "ssb"):
        g = Image.open(src / f"grc-{n}.png").convert("RGB").crop((0, 66, 1280, 816))
        bb = ImageOps.invert(g.convert("L")).point(lambda v: 255 if v > 8 else 0).getbbox()
        save(f"L06-grc-{n}", g.crop((0, 0, min(1280, bb[2] + 8), min(750, bb[3] + 8))), (PAGE, DECK))
    for name, cap, box in CROPS:
        save(name, Image.open(src / f"{cap}.png").convert("RGB").crop(box), (PAGE,))
    # the assignment: the part of the class flowgraph that goes, over what replaces it
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 17)
    a = Image.open(src / "grc-dsb-am.png").convert("RGB").crop((0, 243, 357, 526))
    b = Image.open(src / "grc-voice.png").convert("RGB").crop((0, 336, 492, 412))
    im = Image.new("RGB", (492, 32 + a.size[1] + 40 + b.size[1]), "white")
    d = ImageDraw.Draw(im)
    d.text((8, 4), "In class", font=font, fill=INK)
    im.paste(a, (0, 32))
    d.text((8, 32 + a.size[1] + 12), "In your copy", font=font, fill=INK)
    im.paste(b, (0, 32 + a.size[1] + 40))
    save("L06-grc-voice", im, (PAGE,))


# ---- the page's screenshots: one plot at a time ---------------------------
# (flowgraph, settings, seconds, [(GUI widget, width, height, file)])
PANELS = [
    ("L06-dsb-am", {"m": 0.5}, 2.5, [("am_scope", 620, 350, "L06-am-scope"), ("am_check", 620, 350, "L06-am-check")]),
    ("L06-dsb-am", {"m": 1.4}, 2.5, [("am_scope", 470, 330, "L06-over-scope"), ("am_check", 470, 330, "L06-over-check")]),
    ("L06-dsb-sc", {"phi": 0}, 2.5, [("sc_spectrum", 1060, 320, "L06-sc-spectrum"), ("mixer_spectrum", 620, 380, "L06-sc-mixer"),
                                     ("sc_check", 700, 350, "L06-sc-phi0")]),
    ("L06-dsb-sc", {"phi": 30}, 2.5, [("phi", 620, 40, "phi30-ctl"), ("sc_check", 620, 250, "phi30")]),
    ("L06-dsb-sc", {"phi": 90}, 2.5, [("phi", 620, 40, "phi90-ctl"), ("sc_check", 620, 250, "phi90")]),
    ("L06-ssb", {}, 2.5, [("ssb_spectrum", 620, 350, "L06-ssb-usb")]),
    ("L06-ssb", {"sideband": -1}, 2.5, [("ssb_spectrum", 620, 350, "L06-ssb-lsb")]),
    ("L06-ssb", {"df": 200}, 2.5, [("df", 620, 40, "df-ctl"), ("ssb_check", 620, 380, "df")]),
]
STACKS = {"L06-sc-phase": ["phi30-ctl", "phi30", "phi90-ctl", "phi90"], "L06-ssb-mistuned": ["df-ctl", "df"]}

FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

GRAB = """
import os, sys, json, importlib.util
from PyQt5 import Qt
from gnuradio import gr, blocks
module, out, seconds, settings, grabs = sys.argv[1], sys.argv[2], float(sys.argv[3]), json.loads(sys.argv[4]), json.loads(sys.argv[5])
class Paced(gr.hier_block2):
    def __init__(self, rate, *_):
        gr.hier_block2.__init__(self, "paced", gr.io_signature(1, 1, 4), gr.io_signature(0, 0, 0))
        self.connect(self, blocks.throttle(4, rate), blocks.null_sink(4))
spec = importlib.util.spec_from_file_location("fg", module); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.audio.sink = Paced
cls = [v for v in vars(m).values() if isinstance(v, type) and issubclass(v, Qt.QWidget) and hasattr(v, 'start')][0]
app = Qt.QApplication(sys.argv[:1]); tb = cls()
for k, v in settings.items():
    win = getattr(tb, '_' + k + '_win', None)
    boxes = win.findChildren(Qt.QDoubleSpinBox) if win is not None else []
    boxes[0].setValue(float(v)) if boxes else getattr(tb, 'set_' + k)(float(v))
wins = []
for attr, w, h, name in grabs:
    q = getattr(tb, '_' + attr + '_win'); q.setParent(None)
    q.setMinimumSize(0, 0); [c.setMinimumSize(0, 0) for c in q.findChildren(Qt.QWidget)]
    q.setFixedSize(w, h); q.show(); wins.append((q, name))
tb.start()
def done():
    for q, name in wins:
        q.grab().save(os.path.join(out, name + '.png'))
    tb.stop(); tb.wait(); os._exit(0)
Qt.QTimer.singleShot(int(seconds * 1000), done); app.exec_()
"""


def panels():
    """Run each flowgraph at each setting and save its plots one at a time."""
    import json
    from PIL import Image
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        (tmp / "grab.py").write_text(GRAB)
        for fg in sorted({p[0] for p in PANELS}):
            subprocess.run([sys.executable, "/usr/bin/grcc", "-o", t, str(ROOT / f"book/extras/grc/{fg}.grc")],
                           check=True, capture_output=True)
        for fg, sets, secs, grabs in PANELS:
            subprocess.run([sys.executable, str(tmp / "grab.py"), str(tmp / (fg.replace("-", "_") + ".py")), t, str(secs),
                            json.dumps(sets), json.dumps(grabs)], check=True, capture_output=True)
            for *_, name in grabs:
                if name.startswith("L06-"):
                    save(name, Image.open(tmp / f"{name}.png").convert("RGB"), (PAGE,))
        for name, parts in STACKS.items():
            save(name, stack([Image.open(tmp / f"{p}.png").convert("RGB") for p in parts]), (PAGE,))


# ---- the drawings ----------------------------------------------------------
NAVY, BLUE, PURPLE, TEAL = "#004a85", "#0067b9", "#8e3a80", "#0b6b7d"
GRAY, INK, RULE, TINT = "#5b6573", "#15202b", "#b9c8d8", "#e4eef7"


def drawings():
    import io
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import firwin, freqz
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from svg_font_stack import apply_font_stack
    plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.size": 14, "mathtext.fontset": "cm",
                         "axes.edgecolor": GRAY, "axes.labelcolor": INK, "xtick.color": GRAY, "ytick.color": GRAY,
                         "axes.spines.top": False, "axes.spines.right": False})
    # As in l05_figures.py: on the dark page each color takes its light partner.
    dark = {INK: "#e6edf4", NAVY: "#a5d3f8", BLUE: "#5aaef0", PURPLE: "#dda0d4", TEAL: "#62c6d8",
            GRAY: "#a9b6c4", RULE: "#4d637b", TINT: "#1e3c5a", "#ffffff": "#14253d"}
    css = "<style>@media screen and (prefers-color-scheme: dark){" + "".join(
        f'[style*="{prop}: {a}"]{{{prop}:{b} !important}}' for a, b in dark.items()
        for prop in ("fill", "stroke")) + "}</style>"

    def write(name, fig):
        buf = io.StringIO()
        fig.savefig(buf, format="svg", transparent=True, bbox_inches="tight", pad_inches=0.06)
        plt.close(fig)
        t = buf.getvalue()
        t = apply_font_stack(t[t.index("<svg"):]).replace("</svg>", css + "</svg>")
        (PAGE / f"{name}.svg").write_text(t, encoding="utf-8")
        print(f"wrote {name}.svg")

    msg = lambda t: 0.6 * np.cos(2 * np.pi * t) + 0.4 * np.cos(2 * np.pi * 2.5 * t)     # t in ms, tones in kHz
    t = np.linspace(0, 2, 4001)
    car = np.cos(2 * np.pi * 10 * t)
    title = dict(color=INK, fontsize=15, loc="left", pad=5)

    def bare(ax, lo, hi, tmax=2):
        ax.axhline(0, color=RULE, lw=1)
        ax.set_xlim(0, tmax); ax.set_ylim(lo, hi); ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)

    def stems(ax, lines, color, lw=4):
        for f, a in lines:
            ax.plot([f, f], [0, a], color=color, lw=lw, solid_capstyle="butt")

    # DSB-AM: the message, the signal under its envelope, and the lines
    fig, axs = plt.subplots(3, 1, figsize=(6.9, 5.7), gridspec_kw={"height_ratios": [0.75, 1.25, 1]})
    axs[0].plot(t, msg(t), color=TEAL, lw=2.4); bare(axs[0], -1.15, 1.15); axs[0].set_yticks([-1, 0, 1])
    axs[0].set_title("message x(t)", **{**title, "color": TEAL})
    env = 1 + 0.5 * msg(t)
    axs[1].plot(t, env * car, color=BLUE, lw=1.1); axs[1].plot(t, env, color=PURPLE, lw=3); bare(axs[1], -1.65, 1.75)
    axs[1].set_yticks([-1, 0, 1])
    axs[1].set_title("envelope 1 + m x(t), m = 0.5", **{**title, "color": PURPLE})
    axs[2].set_title("spectrum", **title)
    stems(axs[2], [(7.5, 0.1), (9, 0.15), (10, 1), (11, 0.15), (12.5, 0.1)], NAVY)
    axs[2].set_ylim(0, 1.12); axs[2].set_yticks([]); axs[2].spines["left"].set_visible(False)
    axs[2].set_xlim(6, 14); axs[2].set_xticks([7.5, 9, 10, 11, 12.5], ["7.5", "9", "10", "11", "12.5"])
    axs[2].set_xlabel("frequency (kHz)")
    axs[2].text(10.15, 0.92, "carrier", color=INK, fontsize=14, va="center")
    axs[2].annotate("", (7.5, 0.42), (12.5, 0.42), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.2, shrinkA=0, shrinkB=0))
    axs[2].text(12.5, 0.5, "2W = 5 kHz", color=GRAY, fontsize=14, ha="right", va="bottom")
    fig.subplots_adjust(hspace=0.42)
    write("L06-dsbam", fig)

    # The envelope detector, block by block
    fig, axs = plt.subplots(3, 1, figsize=(6.6, 5.5))
    for ax, y, name in zip(axs, (env * car, np.abs(env * car), env), ("received signal", "after Abs", "after the filter and \u00d7 \u03c0/2")):
        out = ax is axs[2]
        ax.plot(t, y, color=PURPLE if out else BLUE, lw=3 if out else 1.4)
        bare(ax, -1.65 if ax is axs[0] else -0.12, 1.65)
        ax.set_yticks([-1, 0, 1] if ax is axs[0] else [0, 1])
        ax.set_title(name, **title)
    axs[1].axhline(2 / np.pi, color=TEAL, lw=2.4, ls=(0, (5, 3)))
    axs[1].text(2.03, 2 / np.pi, "2/\u03c0", color=TEAL, fontsize=16, va="center")
    fig.subplots_adjust(hspace=0.36)
    write("L06-detector", fig)

    # The filter against the rectified signal's own spectrum, at 48 kHz
    fs, n = 48.0, np.arange(4800)
    y = np.abs((1 + 0.5 * msg(n / fs)) * np.cos(2 * np.pi * 10 * n / fs))
    Y = np.abs(np.fft.rfft(y)) * 2 / n.size; Y[0] /= 2
    f = np.fft.rfftfreq(n.size, 1 / fs)
    taps = firwin(115, 3.0, fs=fs, window="hamming")            # firdes.low_pass's own design: 115 taps
    w, h = freqz(taps, worN=4096, fs=fs)
    fig, ax = plt.subplots(figsize=(6.0, 4.3))
    ax.fill_between(w, 0, np.abs(h), color=PURPLE, alpha=0.13, lw=0)
    ax.plot(w, np.abs(h), color=PURPLE, lw=2.4)
    keep = Y > 0.01
    stems(ax, zip(f[keep], Y[keep]), NAVY, 3.5)
    ax.axvline(3, ymax=0.93, color=TEAL, lw=1.8, ls=(0, (4, 3)))
    ax.text(3.35, 1.1, "cutoff 3 kHz", color=TEAL, fontsize=14.5, va="center")
    ax.text(4.2, 0.82, "filter", color=PURPLE, fontsize=15)
    ax.text(20, 0.55, "copies the\nfilter removes", color=INK, fontsize=14.5, ha="center", va="bottom")
    ax.set_xlim(-0.35, 24); ax.set_ylim(0, 1.2); ax.set_yticks([0, 0.5, 1]); ax.set_xticks([0, 3, 10, 20])
    ax.set_xlabel("frequency (kHz)"); ax.set_title("spectrum after Abs", **title)
    write("L06-lpf", fig)

    # One dip below zero, folded by Abs
    b = 1 + 1.4 * msg(t)
    fig, ax = plt.subplots(figsize=(4.7, 3.3))
    ax.axhline(0, color=GRAY, lw=1.2)
    ax.plot(t, np.abs(b), color=PURPLE, lw=3.4)
    ax.plot(t, b, color=TEAL, lw=2.4, ls=(0, (4, 2)))
    ax.set_xlim(0.2, 1.0); ax.set_ylim(-0.5, 1.5); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.set_yticks([0, 1], ["0", "1"])
    i = np.argmin(b[:1600])
    ax.text(t[i] + 0.115, -b[i], "Abs output", color=PURPLE, fontsize=16, va="center")
    ax.text(t[i] + 0.115, b[i], "1 + m x(t)", color=TEAL, fontsize=16, va="center")
    write("L06-overmod-dip", fig)

    # The phasing method as four spectra
    fig, axs = plt.subplots(1, 4, figsize=(12.4, 2.5))
    rows = [("message x(t)", [(-2.5, 0.2), (-1, 0.3), (1, 0.3), (2.5, 0.2)], BLUE),
            ("after Hilbert: z(t)", [(1, 0.6), (2.5, 0.4)], PURPLE),
            ("after the Multiply", [(11, 0.6), (12.5, 0.4)], PURPLE),
            ("real part: USB", [(-12.5, 0.2), (-11, 0.3), (11, 0.3), (12.5, 0.2)], BLUE)]
    for ax, (name, lines, col) in zip(axs, rows):
        ax.axhline(0, color=GRAY, lw=1.2); stems(ax, lines, col, 5)
        ax.set_xlim(-14.5, 14.5); ax.set_ylim(0, 0.92); ax.set_yticks([]); ax.tick_params(length=0)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_visible(False)
        ax.set_xticks([-10, 0, 10], ["\u221210", "0", "10 kHz"], fontsize=14)
        ax.set_title(name, color=INK, fontsize=15, fontweight="bold", pad=4)
    axs[2].annotate("", (10.6, 0.74), (0, 0.74), arrowprops=dict(arrowstyle="->", color=TEAL, lw=2.6, shrinkA=0, shrinkB=0))
    axs[2].text(-0.6, 0.74, "+f$_c$", color=TEAL, fontsize=16, ha="right", va="center")
    axs[2].plot([0, 0], [0, 0.8], color=TEAL, lw=1.6, ls=(0, (3, 3)))
    fig.subplots_adjust(wspace=0.16)
    write("L06-ssb-steps", fig)

    # Where the three signals are on the air
    fig, ax = plt.subplots(figsize=(12, 2.9))
    ax.set_xscale("log"); ax.set_xlim(0.35, 260); ax.set_ylim(-0.1, 3.0)
    for a, bb, lab, sub, col in [(0.54, 1.7, "AM broadcast", "DSB-AM", BLUE), (3, 30, "HF voice", "SSB", PURPLE),
                                (88, 108, "", "", PURPLE), (118, 137, "", "", BLUE)]:
        ax.barh(0.45, bb - a, left=a, height=0.75, color=col, alpha=0.28, lw=0)
        ax.barh(0.45, bb - a, left=a, height=0.75, color="none", edgecolor=col, lw=2)
        ax.text((a * bb) ** 0.5, 1.55, lab, ha="center", color=INK, fontsize=15.5)
        ax.text((a * bb) ** 0.5, 1.02, sub, ha="center", color=col, fontsize=15.5)
    ax.text(90, 1.55, "FM stereo", ha="right", color=INK, fontsize=15.5); ax.text(90, 1.02, "DSB-SC inside", ha="right", color=PURPLE, fontsize=15.5)
    ax.text(121, 1.55, "aircraft", ha="left", color=INK, fontsize=15.5); ax.text(121, 1.02, "DSB-AM", ha="left", color=BLUE, fontsize=15.5)
    ax.annotate("", (255, 2.4), (70, 2.4), arrowprops=dict(arrowstyle="->", color=TEAL, lw=2.4, shrinkA=0, shrinkB=0))
    ax.plot([70, 70], [2.2, 2.6], color=TEAL, lw=2.4)
    ax.text(64, 2.4, "our PlutoSDRs tune from 70 MHz up", ha="right", va="center", color=TEAL, fontsize=15.5)
    ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.minorticks_off()
    ax.set_xticks([0.54, 1.7, 3, 30, 100], ["0.54", "1.7", "3", "30", "100"], fontsize=14)
    ax.set_xlabel("frequency (MHz)", fontsize=14)
    write("L06-on-air", fig)


def big_picture():
    """The lab's three blocks as a 2x2 grid of GRC canvases (scripts/graphics/lab_canvas.py)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    img = ROOT / "book/extras/viz/img"
    fig, axs = plt.subplots(2, 2, figsize=(14, 7.4))
    for ax, (name, title) in zip(axs.flat, [("L06-canvas-dsb-am", "Steps 1-10: build DSB-AM"),
                                            ("L06-canvas-dsb-sc", "Steps 11-14: receive DSB-SC"),
                                            ("L06-canvas-ssb", "Steps 15-17: receive SSB")]):
        ax.imshow(plt.imread(img / f"{name}.png")); ax.axis("off")
        ax.set_title(title, color="#15202b", fontsize=13, fontweight="bold", loc="left")
    ax = axs[1, 1]; ax.axis("off")
    ax.set_title("What you record", color="#15202b", fontsize=13, fontweight="bold", loc="left")
    for i, t in enumerate(["Figure 1: your DSB-AM flowgraph and its window",
                           "Figure 2: the DSB-AM, DSB-SC, and LSB spectra",
                           "Figure 3: the DSB-SC time sink at an LO phase error",
                           "Table B: the coherent output's peak",
                           "Table B: the largest tuning error you cannot hear"]):
        ax.text(0.02, 0.85 - 0.15 * i, t, fontsize=12.5, color="#15202b", transform=ax.transAxes, va="center")
    fig.tight_layout(h_pad=2.0, w_pad=2.5)
    fig.savefig(img / "L06-big-picture.png", dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote L06-big-picture.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--big-picture", action="store_true", help="only compose the L6 Lab's Big Picture grid")
    ap.add_argument("--svg", action="store_true", help="only draw the page's SVG figures")
    ap.add_argument("--deck", action="store_true", help="the retired deck's whole-window captures")
    ap.add_argument("--layouts", type=Path, help="write the LAYOUTS copies into this directory, for grc_canvas.sh")
    ap.add_argument("--canvas", type=Path, help="directory of grc_canvas.sh captures to crop")
    ap.add_argument("--keep", type=Path, help="also save the uncropped window captures here")
    a = ap.parse_args()
    if a.big_picture:
        big_picture()
    elif a.canvas:
        canvases(a.canvas)
    elif a.layouts:
        layouts(a.layouts)
    elif a.svg:
        drawings()
    elif not a.deck:
        panels()
    else:
        with tempfile.TemporaryDirectory() as t:
            shots = capture(Path(t))
            if a.keep:
                a.keep.mkdir(parents=True, exist_ok=True)
                for name, im in shots.items():
                    im.save(a.keep / f"{name}.png")
            figures(shots)
