---
frame_view: true
---

# L20 - QAM and OFDM

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">QAM and OFDM</h1>

<div class="title-rule"></div>

Today we put more bits on each symbol, and send many symbols side by side, the way Wi-Fi and LTE do.

Module 7: Final Project · Lesson 20

<div class="title-hero"><img src="../../viz/img/L20-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '7'">
  <li>I can describe QAM and OFDM and identify use cases for each.</li>
</ol>
::::

::::{frame} Send Text over OFDM
:::{present}
<img src="../../viz/img/L20-run-clean.png"
     alt="Two plots and two labels from L20-ofdm-link.grc on a clean channel: the received spectrum is a flat block from about minus 41 to plus 41 kHz with steep edges, and after the equalizer the points form a clean 4 by 4 grid. The labels read Received: USAFA ECE 448: text over OFDM, and Lines: 2219 correct of 2219 received in 9 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} 48 narrow subcarriers carry the text side by side. That is **OFDM**.
:::
:::{step} Together they make a flat block with steep edges.
:::
:::{step} Each subcarrier carries **16-QAM**, a 4 by 4 grid of points, so a symbol holds 4 bits.
:::
:::{takeaway}
We start with QAM on one carrier. Then we send it on many carriers at once, and put echoes in the way.
:::

The figure is today's second flowgraph, `L20-ofdm-link.grc`, running, with its sliders and its third plot left out of the picture. It sends a line of text as packets, and each packet travels as **OFDM**: 48 narrow subcarriers side by side, the idea Lesson 14 found beside an HD Radio station. Each subcarrier carries **16-QAM**, a constellation of 16 points on a grid, so every symbol on every subcarrier carries 4 bits. The spectrum is the flat block of all 52 subcarriers, 48 for data and 4 pilots.

<img src="../../viz/img/L20-ofdm-clean.png"
     alt="L20-ofdm-link.grc, labeled Simulated channel, running on a clean channel: sliders for Taps 1 to 4 at 1, echo delay 8 samples, echo level 0, and noise amplitude 0.02; the received spectrum is a flat-topped block from about minus 41 to plus 41 kHz with steep edges; the subcarrier points before the equalizer lie on rings; after the equalizer they form a clean 4 by 4 grid; the labels read USAFA ECE 448: text over OFDM and 1987 correct of 1987 received in 8 s"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

This is the whole window. The left constellation shows the subcarrier points as the receiver's FFT delivers them, and the right one shows them after the receiver's **equalizer** has corrected each subcarrier. The left points lie on rings because the receiver starts its FFT a few samples early, inside the guard, which turns each subcarrier by its own angle. The equalizer measures that turn and removes it.

Today we build both halves. We start with QAM on a single carrier, following GNU Radio's constellation objects and **Constellation Modulator** block and PySDR's Digital Modulation chapter, and we watch noise act on QPSK, 16-QAM, and 64-QAM. Then we follow the OFDM transmitter and receiver that ship with GNU Radio as the examples `tx_ofdm.grc` and `rx_ofdm.grc`, with the blocks of the GNU Radio wiki's Basic OFDM Tutorial, and we put Lesson 15's multipath channel and a longer echo in front of them. We finish with which systems use each one and how to recognize it on a live band.
::::

::::{frame} QAM Also Uses the Amplitude
:class: compare

:::{step} **QPSK** is a 2 by 2 grid. A symbol carries two bits.
<img src="../../viz/img/L20-points-qpsk.png"
     alt="The QPSK plot of L20-qam-noise.grc at noise amplitude 0.05: four tight points at plus and minus 0.71"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$\log_2 4 = 2$$
:::
:::{step} **16-QAM** has 4 levels on each axis. A symbol carries four bits.
<img src="../../viz/img/L20-points-16qam.png"
     alt="The 16-QAM plot of L20-qam-noise.grc at noise amplitude 0.05: a 4 by 4 grid of tight points at plus and minus 0.32 and 0.95"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$\log_2 16 = 4$$
:::
:::{step} **64-QAM** has 8 levels on each axis. A symbol carries six bits.
<img src="../../viz/img/L20-points-64qam.png"
     alt="The 64-QAM plot of L20-qam-noise.grc at noise amplitude 0.05: an 8 by 8 grid of small clusters between about minus 1.1 and plus 1.1"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$\log_2 64 = 6$$
:::
:::{takeaway}
All three fill the same 10.8&nbsp;kHz at 8,000 symbols a second. 64-QAM sends three times the bits of QPSK.
:::

Lesson 15's PSK put every point on one circle, so only the phase carried data. **Quadrature amplitude modulation** (QAM) also uses the amplitude: the points fill a square grid, and each point is one level of $I$ and one level of $Q$. 16-QAM has 4 levels on each axis and 64-QAM has 8, so their symbols carry $\log_2 16 = 4$ and $\log_2 64 = 6$ bits. QPSK is the smallest grid, 2 by 2. Lesson 3 drew decision regions for PAM and PSK; on a QAM grid each point's region is the square around it.

The plots come from `L20-qam-noise.grc` with almost no noise. Each modulation sends 8,000 symbols per second through the same RRC filter as Lesson 15, with $\alpha = 0.35$, so all three fill the same band, as the flowgraph's spectrum plot shows:

$$(1 + \alpha) R_s = 1.35 \times 8 = 10.8\text{ kHz}$$

At the same symbol rate, 16-QAM carries twice the bits of QPSK and 64-QAM three times as many.
::::

::::{frame} Bits per Symbol
:class: read-only

At 8,000 symbols per second, each modulation fills the same 10.8 kHz:

| Modulation | Points | Bits per symbol | Bit rate | Spacing of neighboring points |
| :-- | :-: | :-: | :-: | :-: |
| QPSK | 4 | 2 | 16 kb/s | 1.41 |
| 16-QAM | 16 | 4 | 32 kb/s | 0.63 |
| 64-QAM | 64 | 6 | 48 kb/s | 0.31 |
| 256-QAM | 256 | 8 | 64 kb/s | 0.15 |

The spacing column is for constellations scaled to the same average power, which is how GNU Radio's built-in 16-QAM is scaled and how this flowgraph's QPSK and 64-QAM objects are set, with Normalization Type set to Power, so all four reach the receiver with the same signal strength. Each step up the table adds 2 bits per symbol and roughly halves the distance between neighboring points. The QPSK and 16-QAM spacings can be read off the plots in the previous frame: QPSK's points sit at $\pm 0.71$, and 16-QAM's at $\pm 0.32$ and $\pm 0.95$.
::::

::::{frame} The QAM Flowgraph
:class: figure-first

:::{present}
<img src="../../viz/img/L20-chain-qam.png"
     alt="The 16-QAM row of L20-qam-noise.grc in GNU Radio Companion: a Random Source of bytes, a Constellation Modulator with 4 samples per symbol and an excess bandwidth of 0.35, a Throttle, and a Channel Model in the top row; a Decimating FIR Filter with the RRC taps, Symbol Sync, a Multiply Const, and a QT GUI Constellation Sink"
     style="max-width: 1150px; max-height: 42vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **Constellation Modulator** maps bytes to points and shapes them with the RRC filter.
:::
:::{step} The Channel Model adds noise. One slider sets it for all three rows.
:::
:::{step} The matched filter and Symbol Sync are Lesson 15's receiver.
:::
:::{step} The Multiply Const is the Receiver gain slider.
:::

<img src="../../viz/img/L20-grc-qam.png"
     alt="L20-qam-noise.grc in GNU Radio Companion: three Constellation Object blocks named qpsk, qam16, and qam64; three identical rows of Random Source, Constellation Modulator, Throttle, Channel Model, Decimating FIR Filter with the RRC taps, Symbol Sync, Multiply Const, and QT GUI Constellation Sink; the three Channel Model outputs also feed one QT GUI Frequency Sink; a QT GUI Range named noise sets every Channel Model's noise voltage"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The slide shows the 16-QAM row, cut into two lines: the Channel Model at the end of the top line feeds the Decimating FIR Filter at the start of the bottom one. The whole flowgraph has three such rows. A **Constellation Object** block holds a constellation as a variable. GNU Radio has 16-QAM built in; the QPSK and 64-QAM objects list their points, $\pm 1 \pm 1j$ and the 8 by 8 grid of odd numbers from $-7$ to $7$, and scale them to an average power of 1, as the built-in 16-QAM is. The **Constellation Modulator** takes bytes, splits them into groups of bits, maps each group to a point, and shapes the symbols with the RRC filter, 4 samples per symbol here. This is the block Lesson 15's multipath flowgraph used for QPSK.

Each row then adds noise in a **Channel Model** and runs the receiver of Lesson 15: the matched filter and Symbol Sync. All three Channel Models take their noise amplitude from the same slider, so every constellation sees the same noise. The flowgraph has no frequency offset, so it needs no carrier recovery.
::::

::::{frame} Noise Merges 64-QAM First
:class: compare

:::{step} QPSK's four clouds stay well apart.
<img src="../../viz/img/L20-noise-qpsk.png"
     alt="The QPSK plot at noise amplitude 0.3: four round clouds well apart"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} 16-QAM's clouds nearly touch, and a stray point crosses now and then.
<img src="../../viz/img/L20-noise-16qam.png"
     alt="The 16-QAM plot at noise amplitude 0.3: sixteen clouds with narrow gaps between them and a few stray points"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} 64-QAM's clouds merge, so the receiver keeps picking wrong points.
<img src="../../viz/img/L20-noise-64qam.png"
     alt="The 64-QAM plot at noise amplitude 0.3: the points spread into one square of scattered dots with no gaps"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
The noise is the same in all three. More points carry more bits, but they sit closer together, so they need a cleaner signal.
:::

The figure raises the noise amplitude from 0.05 to 0.3. The noise is the same in all three channels, and it spreads every point into a cloud of the same size. QPSK's four points sit far apart, and its clouds stay well separated. 16-QAM's clouds spread toward each other, and a stray point crosses into a neighbor's region now and then. 64-QAM's points sit closest together, and its clouds have merged into one square with no gaps, so the receiver picks wrong points constantly.

Every QAM link faces this tradeoff. More points carry more bits in the same band, but they sit closer together, so they need a cleaner signal. PySDR's Digital Modulation chapter runs the same comparison with BPSK, QPSK, and 16-QAM.
::::

::::{frame} QAM Explorer
:class: viz-frame

:::{depth}
The explorer sends the line `USAFA ECE 448: QAM` over and over with the chosen constellation and adds noise to every symbol. Its noise slider matches the Noise amplitude slider of `L20-qam-noise.grc`. Symbols that land in another point's region are purple, and so is every wrong character in the received text. Start with 16-QAM at 0.1, then raise the noise until the text breaks; switch to 64-QAM and 256-QAM at the same setting, then back to QPSK.
:::

:::{present}
<iframe src="../../viz/qam-explorer.html"
        width="100%" height="411"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="QAM explorer: QPSK, 16-QAM, 64-QAM, or 256-QAM symbols carrying a line of text through adjustable noise, with the decision regions, the wrong decisions in purple, and the received text">
</iframe>
:::
::::

::::{frame} QAM Needs the Right Level
:::{present}
<img src="../../viz/img/L20-level.svg"
     alt="The I-Q plane with the full-size 16-QAM grid as open gray circles at plus and minus 0.32 and 0.95, dashed teal decision lines at plus and minus 0.63 on both axes, and the same grid at a receiver gain of 0.6 as filled dots: the outer points, in purple, sit at 0.57, just inside the teal lines, and the four inner points are navy"
     style="max-width: min(500px, 100%); max-height: min(54vh, 72vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A 16-QAM receiver separates outer points from inner ones with a <span class="q2">line</span> halfway between them.
$$\frac{0.32 + 0.95}{2} = \class{q2}{0.63}$$
:::
:::{step} A receiver gain of 0.6 shrinks the grid, and the <span class="q1">outer points</span> land inside the line.
$$0.6 \times 0.95 = \class{q1}{0.57}$$
:::
:::{step} Every outer point is now read as an inner one. QPSK still works, because its points stay in their quadrants.
:::
:::{takeaway}
A QAM receiver runs an **AGC** to hold the level where the constellation expects it. Assignment 20 adds one.
:::

A PSK receiver ignores the amplitude, because every point sits on the same circle, but a QAM receiver cannot, because its points differ in amplitude. The **Receiver gain** slider in `L20-qam-noise.grc` scales the received points, as a receiver with the wrong level would, and the figure sets it to 0.6. QPSK's points shrink but stay in their quadrants, so a QPSK decoder still reads every one. 16-QAM's outer points move from $\pm 0.95$ to about $\pm 0.57$, inside the lines at $\pm 0.63$ that separate outer points from inner ones, so a decoder that expects the full-size grid reads every outer point as an inner one.

<img src="../../viz/img/L20-qam-gain.png"
     alt="L20-qam-noise.grc, labeled Simulated channel, at noise amplitude 0.05 with the Receiver gain at 0.6: all three grids have shrunk toward the center; QPSK's points sit at about plus and minus 0.43, 16-QAM's outer points at about plus and minus 0.57, and 64-QAM's grid spans about plus and minus 0.65"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

A real QAM receiver therefore runs an **AGC** to hold the level where the constellation expects it, as Assignment 15B's PlutoSDR flowgraph did, and its amplifiers have to stay out of compression, which would squeeze the outer points inward. Carrier recovery for QAM uses GNU Radio's **Constellation Receiver** block in place of the Costas Loop, and a final project that sends QAM over a radio would start there.
::::

::::{frame} Many Slow Subcarriers
:class: compare

:::{step} One fast carrier: an echo <span class="q1">smears</span> most of every symbol.
<img src="../../viz/img/L20-one-carrier.svg"
     alt="Frequency against time: sixteen short symbols one after another, each as tall as the whole band, with the first 70 percent of each one shaded purple"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} OFDM sends the same symbols on slow subcarriers. The same echo smears only the start of each one.
<img src="../../viz/img/L20-many-carriers.svg"
     alt="Frequency against time: the same band split into eight rows, each holding two long symbols, with a narrow purple strip at the start of each one"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} At the <span class="q2">center</span> of <span class="q1">one subcarrier</span>, all the others are zero, so an FFT separates them.
<img src="../../viz/img/L20-spacing.svg"
     alt="The spectra of five neighboring subcarriers, one in purple; at its center, a dashed teal line, the other four curves all cross zero"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
OFDM is **orthogonal frequency-division multiplexing**. Each subcarrier carries one QPSK or QAM point per OFDM symbol.
:::

Lesson 14 met OFDM in HD Radio's sidebands. **Orthogonal frequency-division multiplexing** divides a channel among many subcarriers spaced so that each one is zero at the centers of all the others, which lets the receiver separate them with an FFT. Each OFDM symbol is a list of constellation points, one per subcarrier: the **OFDM Carrier Allocator** places the points, an inverse FFT turns the list into time samples, and the **OFDM Cyclic Prefixer** adds the guard. HD Radio puts QPSK on its subcarriers; today's link puts 16-QAM on them.

Many slow subcarriers have one large advantage over a single fast carrier. Each OFDM symbol lasts much longer than one symbol of a single carrier with the same total bit rate, so an echo a few samples late smears only a small part of it, and the guard absorbs that part. The next frames show this with Lesson 15's multipath taps.
::::

::::{frame} The OFDM Flowgraph
:class: figure-first

:::{present}
<img src="../../viz/img/L20-chain-ofdm.png"
     alt="The main blocks of L20-ofdm-link.grc in GNU Radio Companion. Top row, the transmitter: OFDM Carrier Allocator, a reverse FFT of 64 points, and OFDM Cyclic Prefixer with a length of 16. Bottom row, the receiver: a forward FFT of 64 points, OFDM Frame Equalizer, OFDM Serializer, and Constellation Decoder"
     style="max-width: 1150px; max-height: 40vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The Carrier Allocator places the points on 48 data subcarriers, with 4 known **pilots**.
:::
:::{step} A reverse FFT builds each symbol, and the Cyclic Prefixer adds its guard.
:::
:::{step} In the receiver, an FFT gets the points back.
:::
:::{step} The Equalizer undoes each subcarrier's gain and phase, measured on a known **preamble**.
:::

<img src="../../viz/img/L20-grc-ofdm.png"
     alt="L20-ofdm-link.grc in GNU Radio Companion: in the top row, a Vector Source of the text, Stream to Tagged Stream, Packet Header Generator, Additive Scrambler, Repack Bits, two Chunks to Symbols, Tagged Stream Mux, OFDM Carrier Allocator, a reverse FFT, and OFDM Cyclic Prefixer; in the middle row, Multiply Const, Tag Gate, Channel Model, Throttle, and a QT GUI Frequency Sink; in the bottom rows, Schmidl and Cox OFDM synch, Frequency Mod, Delay, Multiply, Header/Payload Demux, FFTs, OFDM Channel Estimation, OFDM Frame Equalizers, OFDM Serializers, Constellation Decoders, Packet Header Parser, Repack Bits, Additive Scrambler, the Text Sink, and two constellation sinks"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The slide shows only the blocks at the center of each half. In the whole flowgraph, the top row is the transmitter of GNU Radio's `tx_ofdm.grc` example. Each packet gets a header in BPSK and a payload in 16-QAM; the Carrier Allocator places them on 48 data subcarriers with 4 **pilot** subcarriers of known value, and puts two known **preamble** symbols at the start of every packet. The FFT is 64 points and the guard is 16 samples, at 100,000 samples per second, so the subcarriers sit 1,562.5 Hz apart. The middle row is the channel: a Channel Model with Lesson 15's four tap sliders, an echo, and noise.

The bottom rows are the receiver of `rx_ofdm.grc`. The **Schmidl & Cox OFDM synch** block finds the start of each packet from the first preamble symbol. The FFT of the second preamble symbol, whose values the receiver knows, gives the channel's gain and phase on every subcarrier, which is the **channel estimate**. The **OFDM Frame Equalizer** divides each subcarrier by its gain and turns it back by its phase, and the decoders read the header and then the 16-QAM payload.
::::

::::{frame} The Guard Absorbs the Echo
:class: figure-first

:::{present}
<img src="../../viz/img/L20-guard.svg"
     alt="Two OFDM symbols, each a purple 16-sample guard followed by a 64-sample symbol, with an arrow showing that the guard is a copy of the last 16 samples of its symbol; below them the same two symbols arrive again as an echo 8 samples later; a dashed teal box marks the receiver's 64-sample FFT window over symbol 2 of the direct path, which on the echo row holds only symbol 2 and the end of its guard"
     style="max-width: 1150px; max-height: 31vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The <span class="q1">guard</span> is a copy of each symbol's last 16 samples, sent first.
$$\frac{16}{100\text{ kHz}} = 160\text{ µs}$$
:::
:::{step} The <span class="q2">FFT window</span> skips the guard.
:::
:::{step} An echo 8 samples late puts only symbol 2 in the window, because its guard is a copy of symbol 2.
:::
:::{takeaway}
Each subcarrier then sees one new gain and phase, which the equalizer removes. An echo later than the guard brings in symbol 1.
:::

The **guard interval**, also called the **cyclic prefix**, is a copy of the last 16 samples of each symbol placed in front of it. The figure shows why it is there. An echo arrives 8 samples after the direct signal, so the end of its symbol 1 overlaps the start of the direct path's guard for symbol 2. The receiver's FFT window skips the guard (in this receiver, about 9 of its 16 samples; see "An Echo Past the Guard"), so it sees only symbol 2 from both paths: the direct one, and the echo's copy, which is the same symbol turned and scaled. On each subcarrier that sum is one point with a new gain and phase, which the equalizer removes.

An echo later than the guard reaches past it into the FFT window, and part of symbol 1 lands in symbol 2's FFT, where the equalizer cannot remove it. In the link flowgraph the guard lasts 16 samples, or 160 µs, and Lesson 14's explorer showed the same effect with HD Radio's guard.
::::

::::{frame} OFDM Undoes Lesson 15's Taps
:class: compare

:::{step} Lesson 15's tap settings tilt the spectrum.
<img src="../../viz/img/L20-taps-spectrum.png"
     alt="The received spectrum of L20-ofdm-link.grc with Taps 1 to 4 at 0.25, 0.5, 0.6, and 0.6: it climbs from about minus 42 dB at the lower edge to about minus 30 dB at the upper edge"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Every subcarrier has its own gain and phase, so the points are a jumble.
<img src="../../viz/img/L20-taps-before.png"
     alt="The subcarrier points before the equalizer: short arcs scattered inside a circle of radius 1, with no grid"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The equalizer divides each one by its own gain, and the grid is back.
<img src="../../viz/img/L20-taps-after.png"
     alt="The points after the equalizer: a 4 by 4 grid of small clusters, larger at the outer points"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
Lesson 15 needed a filter that learned the channel. OFDM needs one complex number per subcarrier, and it measures that from the preamble.
:::

The four tap sliders use the expression of `L15-psk-multipath.grc`: each sets the channel's gain at one frequency. At this flowgraph's 100,000 samples per second those frequencies move outward, so Tap 1 now sets the gain near the lower edge, at $-40$ kHz, and Taps 2, 3, and 4 sit at $-20$, 0, and $+20$ kHz, all inside the OFDM block. At Lesson 15's settings the spectrum tilts, weak at the lower edge and strong at the upper one. Before the equalizer the subcarrier points are a jumble, because every subcarrier has a different gain and phase. After it, they form the 16-QAM grid again, and the text arrives.

Lesson 15 needed an adaptive equalizer, a filter that learned the inverse of the channel, to undo the same tap settings on a single QPSK carrier. OFDM needs only one complex number per subcarrier, measured from the preamble. The clusters for the weakest subcarriers come out a little larger, because the equalizer amplifies their noise along with their signal; with the noise amplitude at 0.05 the weak edge corrupts about half the lines.
::::

::::{frame} An Echo Inside the Guard
:::{present}
<img src="../../viz/img/L20-run-echo-in.png"
     alt="L20-ofdm-link.grc with an echo 8 samples late at level 0.5: the spectrum ripples, and after the equalizer the points form a clean 4 by 4 grid. The labels read Received: USAFA ECE 448: text over OFDM, and Lines: 2220 correct of 2220 received in 9 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We add a copy of the signal at half the amplitude, 8 samples late.
:::
:::{step} The copies add at some frequencies and partly cancel at others, so the spectrum ripples.
:::
:::{step} The echo ends inside the 16-sample guard. The grid is clean, and every line arrives.
:::
:::{takeaway}
A ripple is a different gain on each subcarrier, and the equalizer has already measured every one.
:::

<img src="../../viz/img/L20-ofdm-echo-in.png"
     alt="L20-ofdm-link.grc, labeled Simulated channel, with the taps at 1, an echo 8 samples late at level 0.5, and noise amplitude 0.02: the spectrum has deep ripples, about six across the signal's band and eight across the 100 kHz window; the points before the equalizer lie on many separate arcs; after the equalizer they form a clean 4 by 4 grid; the text arrives, 1982 correct of 1982"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The **Echo delay** and **Echo level** sliders add a second copy of the signal, delayed and weaker, like a reflection from a building. An echo 8 samples late at half the amplitude makes the spectrum ripple: the two copies add at some frequencies and partly cancel at others, eight times across the 100 kHz window. Each subcarrier lands at its own place on that ripple, so before the equalizer the points fall on many separate arcs.

The echo ends inside the 16-sample guard, so each subcarrier sees only a fixed change in gain and phase. The channel estimate measures it, the equalizer removes it, and every line arrives. A single-carrier link carrying the same bit rate in the same band would see each symbol smeared across its neighbors, as Lesson 15's clusters were.
::::

::::{frame} An Echo Past the Guard
:::{present}
<img src="../../viz/img/L20-run-echo-out.png"
     alt="L20-ofdm-link.grc with an echo 20 samples late at level 0.5: after the equalizer the points are scattered with no clear grid, the received line is garbled, and the Lines label reads 0 correct of 2231 received in 9 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Now the same echo comes 20 samples late, past the end of the 16-sample guard.
:::
:::{step} The end of symbol 1 lands in the FFT window of symbol 2.
:::
:::{step} The equalizer has one number per subcarrier, and that cannot remove a different symbol. No line arrives whole.
:::
:::{takeaway}
The noise has not changed. The guard has to be longer than the echoes we expect.
:::

At 20 samples the echo is longer than the guard, and the end of each symbol's echo reaches into the next symbol's FFT window. That leakage acts like noise that the equalizer cannot remove, and the grid falls apart even though the noise amplitude has not changed.

The text breaks before the echo reaches the full 16 samples. The receiver starts its FFT window about 7 samples before the end of the guard, as a margin for its own timing error, which leaves about 9 samples of the guard for echoes. Step the echo delay up one sample at a time from 8 and watch where the lines start to fail. A real system chooses its guard to be longer than the echoes it expects, and the next frame lists some of those choices.
::::

::::{frame} Systems That Use Each One
:::{present}
| System | On each subcarrier | Guard |
| :-- | :-- | :-- |
| Wi-Fi | BPSK up to 4096-QAM | 0.4 to 3.2 µs |
| LTE downlink | QPSK up to 256-QAM | 4.7 µs |
| DVB-T TV | QPSK up to 64-QAM | up to 224 µs |
| HD Radio | QPSK | 0.15 ms |
:::
:::{takeaway}
A longer guard covers echoes from farther away: reflections in a room for Wi-Fi, and in a whole region for TV and HD Radio.
:::

OFDM serves wireless systems that meet echoes: Wi-Fi indoors, LTE and 5G across a city, and digital TV and HD Radio across a whole region, where a guard of hundreds of microseconds covers reflections from kilometers away. A 20 MHz 802.11a or 802.11g Wi-Fi channel uses exactly the subcarrier layout of today's flowgraph, 48 data and 4 pilot subcarriers in a 64-point FFT, at 20 million samples per second, so its subcarriers are 312.5 kHz apart. LTE uses 15 kHz, and 5G NR uses 15 kHz or a wider multiple of it. DVB-T is Europe's digital TV; the newer US standard, ATSC 3.0 or NextGen TV, is OFDM too.

Single-carrier QAM serves channels with few echoes, such as cable TV and cable modems on coaxial cable, which carry 64-QAM and 256-QAM in 6 MHz channels (DOCSIS 3.1 moved cable modems to OFDM as well), and point-to-point microwave links between towers. Coaxial cable keeps the signal off the air, so an SDR antenna cannot receive it.
::::

::::{frame} Echoes and Noise Decide
:class: compare

:::{step} Echoes decide between OFDM and one carrier. With this echo, OFDM still delivers every line.
<img src="../../viz/img/L20-echo-spectrum.png"
     alt="The received spectrum with an echo 8 samples late at level 0.5: deep ripples across the block. The labels read USAFA ECE 448: text over OFDM, and 2107 correct of 2107 received in 8 s"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Noise decides how many points. With this noise, 16-QAM loses most lines, and QPSK would not.
<img src="../../viz/img/L20-run-noise.png"
     alt="The points after the equalizer at noise amplitude 0.15 with no echo: the sixteen clouds touch. The labels show a line with wrong characters, and 335 correct of 2102 received in 8 s"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
Wi-Fi and LTE choose the number of points as you move: 64-QAM or more near the transmitter, and QPSK far from it.
:::

The two choices answer different questions. OFDM or a single carrier depends on the channel's echoes. The constellation depends on the noise: in the second plot the noise amplitude is 0.15, the 16-QAM clouds touch, and most lines arrive with errors, where QPSK on the same subcarriers would still deliver them.

Wi-Fi and LTE make the second choice continuously. A receiver close to the access point or tower, with a clean signal, gets 64-QAM or more on every subcarrier; as it moves away and the signal weakens, the link steps down to 16-QAM, then QPSK, and adds more error-correcting code. PySDR's Channel Coding chapter calls these combinations **modulation and coding schemes**. HD Radio, which must reach car radios at the edge of a station's coverage, stays with QPSK.
::::

::::{frame} Find Them on the Air
:class: compare

:::{step} **Wi-Fi**, near 2.4 GHz: short bursts, flat on top.
<img src="../../viz/img/L20-band-wifi.svg"
     alt="A simulated spectrum of a Wi-Fi channel: a flat purple top 17 MHz wide with steep edges and a dip at the center"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} **LTE**, near 740 MHz: flat, and always on.
<img src="../../viz/img/L20-band-lte.svg"
     alt="A simulated spectrum of a 10 MHz LTE carrier: a flat purple top 9 MHz wide with steep edges"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} **HD Radio**: a flat shelf on each side of an FM station.
<img src="../../viz/img/L20-band-hd.svg"
     alt="A simulated spectrum of an FM station with HD Radio: a tall navy hump at the center and a flat purple shelf 69 kHz wide on each side, from 129 to 198 kHz out"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
A flat top with steep edges is the mark of OFDM. We look at the spectrum only, and we transmit nothing.
:::

These signals are on the air around you, and the PlutoSDR shows their spectrum. The plots here are simulated. We look only at the spectrum; we do not decode anyone's traffic. `L20-band-pluto.grc` is a **PlutoSDR Source** with a frequency sink and a waterfall, a **Center frequency** control you change while it runs, and a **Sample rate** choice of 2 MS/s or 20 MS/s. It opens at 2 MS/s and 100.1 MHz. The course Plutos run from 70 MHz to 6 GHz, so all three signals are in range.

A Pluto streams about 4 MS/s continuously over USB 2.0, and a Wi-Fi channel is 20 MHz wide. At 20 MS/s the Pluto still fills each buffer of 131,072 samples without a break, 6.5 ms of signal, but the laptop cannot take the buffers as fast as they come, so samples are lost between them. The spectrum needs only a short unbroken stretch, so the displays still show the channel's shape; they skip some of what happens between buffers.

1. At 2 MS/s, find an FM station near 100 MHz that carries HD Radio, and set the center frequency about 400 kHz to one side of it, so the Pluto's own mark at 0 Hz stays off the station and both of Lesson 14's flat shelves. If the whole spectrum rises and spreads, lower the RX gain.
2. Choose 20 MS/s and tune to 2.437 GHz, Wi-Fi channel 6, and watch the waterfall. Short bursts come and go. Those carrying data are OFDM: a flat top with steep edges about 17 MHz wide, often with a small dip at the center, where the subcarrier at 0 Hz is left empty. The Pluto marks its own 0 Hz too, so tune 2 MHz higher: the dip that moves with the channel is Wi-Fi's. Some access points still send beacons in the older 802.11b format, which look rounded instead.
3. Still at 20 MS/s, tune between 729 and 756 MHz, where US carriers run LTE downlinks; which frequencies are in use varies by area. A 10 MHz LTE carrier shows as a flat top about 9 MHz wide with steep edges, and unlike Wi-Fi's bursts it stays on.
4. At 2 MS/s, find the same LTE carrier. The window shows only a flat slice of it, so step the center frequency 2 MHz at a time to find both edges.

As in every lesson, receiving is unrestricted and transmitting is not; nothing in this lesson transmits.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L20-qam-noise.grc" download>L20-qam-noise.grc</a>: random symbols in QPSK, 16-QAM, and 64-QAM through three Channel Models that share one noise slider, with the three constellations and their spectra. No hardware needed.
- <a class="doc-link" href="../../grc/L20-band-pluto.grc" download>L20-band-pluto.grc</a>: a PlutoSDR Source with spectrum and waterfall, a center frequency you change while it runs, and 2 MS/s or 20 MS/s. Receive only; needs a PlutoSDR.
- <a class="doc-link" href="../../grc/L20-ofdm-link.grc" download>L20-ofdm-link.grc</a>: a line of text over OFDM with 16-QAM subcarriers, through Lesson 15's four multipath taps, an echo, and noise, with the spectrum, the subcarrier points before and after the equalizer, and the received text. No hardware needed.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L20-ofdm-link.grc` from the radioconda prompt. To send QPSK on the subcarriers instead of 16-QAM, double-click the variable `payload_mod`, change it to `digital.constellation_qpsk()`, and run the flowgraph again. The Text Sink is an Embedded Python Block saved inside the `.grc` file.

**What this lesson follows.** L20 has no 2025 slides, so the GNU Radio examples and wiki lead, then PySDR:

- GNU Radio's OFDM examples `tx_ofdm.grc`, `rx_ofdm.grc`, and `ofdm_loopback.grc`, which ship with GNU Radio in `share/gnuradio/examples/digital/ofdm`. `L20-ofdm-link.grc` is `tx_ofdm.grc` and `rx_ofdm.grc` joined, with a text source, a 16-QAM payload, and the Channel Model of `L15-psk-multipath.grc`. It also differs from them in four smaller ways: it drops the CRC blocks, so a damaged line arrives with wrong characters instead of not at all; it scrambles each packet's bits, as the OFDM Transmitter block does with Scramble Bits set to True, so the repeated text does not put the same point on the same subcarrier every time; its payload equalizer is the static one, which outputs the equalized points instead of its decisions, so the right-hand plot shows the noise; and it runs at 100,000 samples per second.
- <a href="https://wiki.gnuradio.org/index.php/Basic_OFDM_Tutorial" target="_blank" rel="noopener">GNU Radio wiki, Basic OFDM Tutorial</a>: the OFDM Carrier Allocator, FFT, and OFDM Cyclic Prefixer.
- <a href="https://wiki.gnuradio.org/index.php/Constellation_Modulator" target="_blank" rel="noopener">GNU Radio wiki, Constellation Modulator</a> and <a href="https://wiki.gnuradio.org/index.php/Constellation_Object" target="_blank" rel="noopener">Constellation Object</a>: the blocks of `L20-qam-noise.grc`.
- <a href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">PySDR, Digital Modulation</a> for QAM, <a href="https://pysdr.org/content/multipath_fading.html" target="_blank" rel="noopener">PySDR, Multipath Fading</a>, whose OFDM section is a one-paragraph overview, and <a href="https://pysdr.org/content/channel_coding.html" target="_blank" rel="noopener">PySDR, Channel Coding</a> for modulation and coding schemes.
- <a href="https://wiki.gnuradio.org/index.php/PlutoSDR_Source" target="_blank" rel="noopener">GNU Radio wiki, PlutoSDR Source</a>: the block behind `L20-band-pluto.grc`.
::::

::::{frame} Summary
:class: read-only

More QAM points carry more bits but need a cleaner signal. OFDM splits a channel into slow subcarriers with a guard, so an echo shorter than the guard becomes one gain and phase per subcarrier.

| Idea | What it is | In GNU Radio |
| :-- | :-- | :-- |
| QAM | points on a grid: amplitude and phase | Constellation Object, Constellation Modulator |
| Bits per symbol | $\log_2$ of the number of points | 16-QAM 4, 64-QAM 6, 256-QAM 8 |
| Noise | the same clouds; closer points merge first | one noise slider on three Channel Models |
| QAM receiver | needs the level right and the carrier recovered | AGC, Constellation Receiver |
| OFDM | many slow subcarriers, one point each per symbol | Carrier Allocator, FFT, Cyclic Prefixer |
| Guard | a copy of each symbol's end | `cp_len` = 16 of `fft_len` = 64 |
| Equalizer | one gain and phase per subcarrier, from the preamble | OFDM Channel Estimation, Frame Equalizer |
| Echo inside the guard | a ripple the equalizer removes | the text arrives |
| Echo past the guard | leakage between symbols | the grid scatters |
| Use cases | OFDM: Wi-Fi, LTE, 5G, DVB-T, ATSC 3.0, HD Radio; single carrier: cable, microwave links | |
::::

::::{frame} Assignment 20: Hold the Level
:::{present}
<img src="../../viz/img/L20-run-agc.png"
     alt="The finished assignment running with the Receiver gain slider at 0.6: the QPSK points have shrunk to about plus and minus 0.42, and the 16-QAM points are still at plus and minus 0.32 and 0.95"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} In <a href="../../grc/L20-qam-noise.grc" download>L20-qam-noise.grc</a>, the Receiver gain slider moves every point.
:::
:::{step} Add one **AGC** block to the 16-QAM row. Leave the QPSK and 64-QAM rows alone.
:::
:::{step} Choose its Reference, so the points land at 0.32 and 0.95.
:::
:::{step} Choose its Rate. It has to follow the slider and still leave the clusters small.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your AGC.
:::

In class a gain of 0.6 made a 16-QAM receiver read every outer point wrong. You finish that receiver with one stock block, so the 16-QAM points stay on the grid wherever the slider goes. The assignment needs only your laptop.

1. **Open the flowgraph.** Open `L20-qam-noise.grc` and use File, Save As to make your own copy. Run it and move the Receiver gain slider from 0.5 to 1.5. All three grids shrink and grow. Look at how wide the 16-QAM clusters are at a gain of 1, because you compare with them later. Then stop it.
2. **Add the block.** Add an **AGC** block with the ID `agc` and the Type complex. It multiplies its input by a gain. After every sample, it compares the amplitude of its output with Reference, and changes the gain by Rate times the difference. Leave Gain and Max Gain at their defaults. Assignments 10B and 15B used AGC2 and AGC3, which have two rates, an attack rate and a decay rate. You may use one of those if you prefer, with the same ID.
3. **Decide where it goes.** The block corrects only what happens before it, and it sees only the signal that passes through it. Follow the 16-QAM row and find the place where it can undo the slider. Every arrow should be black.
4. **Work out the Reference.** The AGC block holds the average *amplitude* of its output at Reference. That is not the average power, which is 1 for our 16-QAM. The 16 points sit at $\pm 0.32$ and $\pm 0.95$ on each axis. Find how far each one is from the center, and average the 16 distances. The default, 1, puts the points a little too far out. For AGC3 this average is only a starting point, and you adjust it until the points land.
5. **Choose the Rate.** Run it with the default Rate, move the slider from 1 to 0.5, and count the seconds until the points are back. Then make the Rate 1000 times larger, and look closely at the shape of the 16-QAM clusters. You need the second one for the first question. Choose a Rate between the two that passes step 6.
6. **Check it.** Leave the noise at 0.05, and set the slider to 0.5, 1, and 1.5. Hold the cursor over a cluster to read its position. These three things should be true at each one:
   - Within 3 s of moving the slider, the 16-QAM points are at $\pm 0.32$ and $\pm 0.95$. The average position of the outer ones is within 0.03 of 0.95.
   - The 16-QAM clusters are less than twice as wide as they were in step 1 at a gain of 1.
   - The QPSK and 64-QAM points still shrink and grow with the slider.

   Then save the flowgraph.

Leave the other blocks and variables as they are. The autograder finds `agc`, `rx_gain`, `noise`, and the three constellation sinks, `cs_qpsk`, `cs_qam16`, and `cs_qam64`, by name.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file. An autograder compiles it, runs it, moves the slider, and tells you where your points landed and how wide the clusters are. You earn the 1 when every check in step 6 passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - Describe what the large Rate in step 5 did to the 16-QAM clusters, and use the way the AGC changes its gain to explain it. If you put the same AGC with the same Rate in the QPSK row, would the same thing happen to its points? Say why.
   - Your AGC sees amplitudes and knows nothing about the data. Suppose the transmitter sends only the four inner points for 10 s, and then all 16 again. What does your receiver show during those 10 s, what would a decoder read, and what happens when the outer points come back? Today's OFDM link does at least two things that would help. Name one, and say how it would help here.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The final project starts now: pick a signal, write success criteria, and build it.
- Today's two flowgraphs are starting points for a QAM or OFDM project, and so is your AGC.
:::

L20 is the last lesson of the course. The rest of Module 7 is the final project, in which you choose a signal to build, receive, or decode, write the success criteria we will grade it against, and demonstrate it working. Every lesson's flowgraphs are starting points, and today's two are a direct route into a project on a modern waveform: send a file over `L20-ofdm-link.grc` through a PlutoSDR and a cable, with TX attenuation at 30 dB or more and an AGC like the one you just added, add a 64-QAM payload by copying the `qam64` Constellation Object from `L20-qam-noise.grc` into `payload_mod`, or measure the spectrum of the Wi-Fi and LTE bands around the Academy.
::::
