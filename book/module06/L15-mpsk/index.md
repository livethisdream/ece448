---
frame_view: true
---

# L15 - mPSK

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">mPSK</h1>

<div class="title-rule"></div>

Today we send text in the phase of a carrier, and recover the timing and the carrier to read it back.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 15

<div class="title-hero"><img src="../../viz/img/L15-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 3">
  <li>I can implement an mPSK modulator and demodulator (BPSK, QPSK, 8PSK) and recover carrier and symbol timing.</li>
</ol>
::::

::::{frame} Send Text over QPSK
:::{present}
<img src="../../viz/img/L15-run-clean.png"
     alt="Two plots and two labels from the L15 link flowgraph running QPSK at a noise amplitude of 0.5 with a 50 Hz frequency offset. Before carrier recovery the Symbol Sync output is a ring; after the Costas Loop it is four tight clusters. The labels read Received: USAFA ECE 448: ASCII over mPSK. and Lines: 254 correct of 254 received in 11 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Each symbol carries two bits of text as one of four phases. That is **QPSK**.
:::
:::{step} The carrier arrives 50&nbsp;Hz off, so the received symbols keep turning and draw a ring.
:::
:::{step} The **Costas Loop** recovers the carrier. The ring becomes four clusters, and the text arrives.
:::
:::{takeaway}
We build the transmitter, add a channel, and undo what the channel did one step at a time. Then we turn up the noise.
:::

The figure is today's flowgraph, `L15-psk-link.grc`, running, with its sliders and its third plot left out of the picture. Run it and type 50 into the frequency offset box to get the same picture. It sends the same packets of text as Lesson 10, but each symbol now carries two bits as one of four phases, which is **QPSK**. The channel adds noise, and here its frequency offset slider is set to move the carrier 50 Hz away from where the receiver expects it; the slider opens at 0.

The left plot shows the received symbols after timing recovery. They form a ring, because the frequency offset turns the constellation a little further with every symbol. The right plot shows the same symbols after **carrier recovery**, which a **Costas Loop** does: the ring becomes four clusters, and the text arrives. Today we follow the GNU Radio wiki's **Guided Tutorial PSK Demodulation** step by step, with PySDR's Digital Modulation and Synchronization chapters as background: transmit, add a channel, recover the timing, undo multipath, recover the carrier, and decode. Then we turn up the noise and watch what happens to each constellation.
::::

::::{frame} Two, Four, or Eight Points
:class: compare

:::{step} **BPSK** has two points, so a symbol carries one bit.
<img src="../../viz/img/L15-points-bpsk.png"
     alt="The constellation sink of L15-psk-tx.grc showing BPSK: two points, at plus and minus 1 on the I axis"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$k = \log_2 2 = 1$$
:::
:::{step} **QPSK** has four points, so a symbol carries two bits.
<img src="../../viz/img/L15-points-qpsk.png"
     alt="The constellation sink of L15-psk-tx.grc showing QPSK: four points, at 45, 135, 225, and 315 degrees on the unit circle"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$k = \log_2 4 = 2$$
:::
:::{step} **8PSK** has eight points, so a symbol carries three bits.
<img src="../../viz/img/L15-points-8psk.png"
     alt="The constellation sink of L15-psk-tx.grc showing 8PSK: eight points, at 22.5 degrees plus multiples of 45 degrees on the unit circle"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">

$$k = \log_2 8 = 3$$
:::
:::{takeaway}
Every point is the same distance from the center. Only the phase carries the bits.
:::

**M-ary phase-shift keying** (mPSK) puts $M$ points on a circle of radius 1. Every point has the same amplitude, so only the phase carries information. Lesson 3 introduced these constellations; here they come from `L15-psk-tx.grc`, with a chooser that switches $M$ while the flowgraph runs.

A constellation with $M$ points carries $k = \log_2 M$ bits per symbol. At the same symbol rate, QPSK sends twice as many bits as BPSK, and 8PSK three times as many. The points of QPSK sit at 45° plus multiples of 90°, and those of 8PSK at 22.5° plus multiples of 45°, because those are the positions the Costas Loop's detectors expect.
::::

::::{frame} Every M Fills the Same Band
:class: figure-first

:::{present}
<img src="../../viz/img/L15-chain-tx.png"
     alt="The L15 transmitter in GNU Radio Companion: a Random Source of values 0 to 7, Chunks to Symbols with the table of points, a Throttle at 4 kHz, and an Interpolating FIR Filter with interpolation 8 and the RRC taps, with a constellation sink after the Throttle and a frequency sink after the filter"
     style="max-width: 1150px; max-height: 31vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Chunks to Symbols** looks up the point for each number from 0 to $M - 1$.
:::
:::{step} The Interpolating FIR Filter shapes the points with Lesson 9's RRC pulse, 8 samples a symbol.
$$R_s = \frac{32\text{ kHz}}{8} = 4\text{ kbaud}$$
:::
:::{step} The symbol rate and the roll-off set the band.
$$\begin{aligned} B &= (1 + \alpha) R_s \\ &= 1.35 \times 4 = 5.4\text{ kHz} \end{aligned}$$
:::
:::{takeaway}
$M$ is not in the equation. At 4&nbsp;kbaud, BPSK sends 4&nbsp;kb/s, QPSK 8, and 8PSK 12, all in 5.4&nbsp;kHz.
:::

The transmitter is Lesson 9's, with complex points in place of real levels. **Chunks to Symbols** takes a number from 0 to $M - 1$ and outputs that point of the constellation, and the Interpolating FIR Filter shapes it with the same RRC taps as Lesson 9: $\alpha = 0.35$, 8 samples per symbol, and 32 kHz sampling, so 4,000 symbols a second. The tutorial's **Constellation Modulator** packs the bit grouping, the mapping, and the RRC filter into one block, and `L15-psk-multipath.grc` uses it; the link shows the same chain as separate blocks, so its Gray map and its differential encoder, both explained below, are visible. Lessons 9 and 10 showed how the roll-off $\alpha$ sets the width of the band.

The spectrum does not change with $M$. The band is 5.4 kHz wide whether each symbol carries one bit or three. More bits per symbol move more data through the same bandwidth, but the points sit closer together, and "Noise Merges 8PSK First" below shows what that does.

The figure leaves out the chooser, the variables, and the time sink, and moves the blocks closer together. Run `L15-psk-tx.grc`, switch the chooser, and watch the spectrum stay the same.
::::

::::{frame} Neighbors Differ in One Bit
:::{present}
<img src="../../viz/img/L15-8psk-map.svg"
     alt="The L15 8PSK constellation: eight points on the unit circle at 22.5 degrees plus multiples of 45, each marked inside the circle with its phase index 0 to 7, in purple, counterclockwise from the first quadrant, and outside it with its Gray label, in teal: 000, 001, 011, 010, 110, 111, 101, 100"
     style="max-width: 470px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Repack Bits** groups the text's <span class="q2">bits</span>, three at a time for 8PSK.
:::
:::{step} A **Map** block turns each group into a <span class="q1">phase index</span>, counted counterclockwise around the circle.
:::
:::{step} The group <span class="q2">110</span>, for example, becomes index <span class="q1">4</span>. We can check it from the index.
$$\begin{aligned} \class{q1}{4} \oplus (\class{q1}{4} \gg 1) &= 100 \oplus 010 \\ &= \class{q2}{110} \end{aligned}$$
:::
:::{takeaway}
This is a **Gray code**. Noise usually moves a symbol to a neighboring point, and then only one bit is wrong.
:::

The text arrives as bytes, so the link flowgraph uses **Repack Bits** to regroup each byte's bits $k$ at a time, most significant first. A **Map** block then turns each $k$-bit group into a **phase index** $i$, the number of steps of $360°/M$ counterclockwise from the first point. The figure shows the map for 8PSK: the index is in purple and the bits it carries are in teal.

The labels follow a **Gray code**, as in Lesson 3, so that the two neighbors of any point differ from it in exactly one bit. Almost every symbol error is a slip to a neighbor, so one symbol error corrupts one bit. The Gray label of index $i$ is $i \oplus (i \gg 1)$, the index XORed with itself shifted right one bit. Index 4 is 100 in binary, and shifted right it is 010, so its label is 110. The flowgraph computes the labels as the variable `gray`, and the transmitter's Map uses the inverse, `ungray`.
::::

::::{frame} Bits per Symbol
:class: read-only

At $R_s = 4{,}000$ symbols per second, each modulation fills the same 5.4 kHz and carries $k$ bits per symbol:

| Modulation | $M$ | $k$ | Bit rate | Spacing of neighboring points |
| :-- | :-: | :-: | :-: | :-: |
| BPSK | 2 | 1 | 4 kb/s | 2.00 |
| QPSK | 4 | 2 | 8 kb/s | 1.41 |
| 8PSK | 8 | 3 | 12 kb/s | 0.77 |

QPSK doubles the bit rate of BPSK in the same band, and 8PSK adds another 50%. The spacing column is for points on a circle of radius 1: the more points share the circle, the closer together they sit. The link flowgraph's **Noise amplitude** slider sets the noise the Channel Model adds to each sample, and the same setting affects every $M$ alike, so we can compare them by eye.
::::

::::{frame} What the Channel Does
:class: compare

:::{step} Noise spreads each point into a cloud.
<img src="../../viz/img/L15-chan-noise.png"
     alt="The link with the noise amplitude at 0.8: the Symbol Sync output shows four broad clouds at the QPSK points"
     style="max-width: min(360px, 100%); max-height: min(29vh, 24vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A phase turns every point by the same angle, here 30°.
<img src="../../viz/img/L15-chan-phase.png"
     alt="The link with the channel phase at 30 degrees and little noise: four tight clusters, turned 30 degrees counterclockwise from the QPSK points"
     style="max-width: min(360px, 100%); max-height: min(29vh, 24vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A frequency offset keeps turning them, here by 4.5° every symbol.
<img src="../../viz/img/L15-chan-offset.png"
     alt="The link with the frequency offset at 50 Hz and little noise: the symbols fill a thin ring"
     style="max-width: min(360px, 100%); max-height: min(29vh, 24vw); width: auto; display: block; margin: 0 auto;">

$$360° \times \frac{50}{4000} = 4.5°$$
:::
:::{takeaway}
At 4.5° a symbol, the points go once around the circle every 80 symbols and draw a ring. The receiver has to remove that rotation.
:::

The **Channel Model** block stands in for the radio path, with one slider for each problem. Run `L15-psk-link.grc` and move one at a time while you watch the left plot. Two of the pictures here have the noise turned down to 0.2, so the rotation is easy to see.

Lesson 3 showed these problems on a QPSK constellation. A real receiver meets every one of them. The transmitter and receiver oscillators are never exactly equal, so the carrier arrives a few hertz to kilohertz away from where the receiver tunes, and the path length sets an unknown phase. The two sample clocks also differ, which is the clock error Symbol Sync tracked in Lesson 9, and the Channel Model has a slider for that too.

A frequency offset $\Delta f$ turns the constellation by $360° \times \Delta f / R_s$ every symbol. At 50 Hz and 4,000 symbols per second that is 4.5° per symbol, so the points go once around the circle every $360/4.5 = 80$ symbols and land everywhere on the ring, as in the opening figure, and the receiver has to remove that rotation before it decides any symbol.
::::

::::{frame} The mPSK Receiver
:class: figure-first

:::{present}
<img src="../../viz/img/L15-chain-rx.png"
     alt="The first half of the L15 receiver in GNU Radio Companion: a Decimating FIR Filter with the RRC taps, Symbol Sync with a Gardner detector and 8 samples per symbol, a Costas Loop of order 4 and loop bandwidth 0.02, a Constellation Decoder, and a Differential Decoder of modulus 4"
     style="max-width: 1150px; max-height: 31vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The matched filter and **Symbol Sync** recover the timing, with Lesson 9's settings.
:::
:::{step} The **Costas Loop** removes the carrier's phase and frequency error. Its order is $M$.
:::
:::{step} The **Constellation Decoder** outputs the phase index of the nearest point.
:::
:::{step} The rest undoes the transmitter's steps in reverse and finds the packets, as in Lesson 8.
:::

<img src="../../viz/img/L15-grc-link.png"
     alt="The whole L15 link flowgraph in GNU Radio Companion: the L10 packet transmitter, Repack Bits 8 to k, a Map, a Differential Encoder and a Selector, Chunks to Symbols, Throttle, and the RRC filter; a Channel Model; then the matched filter, Symbol Sync, the Costas Loop, a Constellation Decoder, a Differential Decoder and a Selector, a Map, Repack Bits k to 1, Correlate Access Code - Tag Stream, Repack Bits 1 to 8, and the Text Sink, with two constellation sinks and a time sink of the loop's frequency"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The top row of the whole flowgraph is the transmitter: the packets of Lessons 8 and 10, Repack Bits, the Gray Map, and Chunks to Symbols, with a Differential Encoder that a later frame explains. The Channel Model adds Gaussian noise, a frequency offset, a fixed phase rotation, and a clock error, each set by a slider.

The receiver keeps Lesson 9's matched filter and Symbol Sync with the same settings: Gardner detector, 8 samples per symbol, loop bandwidth 0.045. The **Costas Loop** follows, with its order set to $M$. The **Constellation Decoder** outputs the phase index of the nearest point, and from there the receiver undoes each transmitter step in reverse order and hands the bits to Lesson 8's access-code search and Text Sink. The slide's figure stops at the Differential Decoder and moves the blocks closer together.
::::

::::{frame} Recover the Timing First
:class: compare

:::{step} The matched filter gives 8 samples a symbol. Most of them fall between the points.
<img src="../../viz/img/L15-between.svg"
     alt="Simulated QPSK after the matched filter, all 8 samples of every symbol: dots spread across the whole square between and around the four points"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Symbol Sync keeps the one sample at each symbol instant, and those land on the points.
<img src="../../viz/img/L15-instants.svg"
     alt="The same simulated signal, only the sample at each symbol instant: four tight clusters"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
Symbol Sync locks while the constellation is still turning. The Costas Loop then works on one clean point a symbol.
:::

The receiver recovers the timing first. Gardner's detector compares samples taken half a symbol apart, and a carrier that turns only a few degrees per symbol barely changes that comparison, so Symbol Sync locks with the frequency offset still present. Its output is one sample per symbol at the right instant, which is the ring in the left plot of the opening figure. The two panels here have no frequency offset, so that the points hold still.

The Costas Loop then needs only those samples. Working at the symbol rate, it sees one clean point per symbol and has 8 times fewer samples to process than it would before Symbol Sync. The order matters in the other direction too: a carrier loop placed before timing recovery would see samples taken between symbols, where the points are not on the constellation. The tutorial does this step with the **Polyphase Clock Sync** block, which does the same job with a bank of matched filters; we keep Lesson 9's Symbol Sync, which is the one place this lesson departs from the tutorial.
::::

::::{frame} Undo Echoes with an Equalizer
:class: compare

:::{step} Echoes add with different delays, so the channel's gain is uneven across the band.
<img src="../../viz/img/L15-echo-spectrum.png"
     alt="L15-psk-multipath.grc with its four tap sliders at 0.25, 0.5, 0.6, and 0.6: the spectrum after the channel tilts, about 6 dB lower at the left edge of the band than at the right, instead of staying flat"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Each symbol smears into its neighbors, and the clusters widen.
<img src="../../viz/img/L15-echo-before.png"
     alt="The Symbol Sync output without an equalizer: four smeared square clusters"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The **Linear Equalizer** learns a filter that flattens the channel again.
<img src="../../viz/img/L15-echo-after.png"
     alt="The output of the Linear Equalizer and Costas Loop: four tight points"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
The equalizer needs no known data. It uses only the fact that every QPSK point has the same amplitude.
:::

A radio signal often reaches the receiver along more than one path, and the echoes add with different delays. That **multipath** makes the channel's gain uneven across the band, and each symbol smears into its neighbors. The tutorial's fourth stage adds it to the Channel Model and removes it with an equalizer, and `L15-psk-multipath.grc` follows that stage, with four tap sliders on the Channel Model, as in my 2025 demo. The channel is simulated. Tap 3 sets the channel's gain at the center of the band and Taps 2 and 4 near its lower and upper edges; Tap 1 sits outside the signal's band and barely changes it. At 1 the spectrum is flat and the clusters are tight; lower the sliders and the spectrum tilts and dips while the clusters smear. The figure has Taps 1 to 4 at 0.25, 0.5, 0.6, and 0.6.

The **Linear Equalizer** block, set to the CMA algorithm, learns a filter that flattens the channel again, using only the fact that every QPSK point has the same amplitude. Its output, after a Costas Loop, is four tight points again; very deep dips are beyond what it can undo. The rest of this lesson's links use a channel with no multipath, so they leave the equalizer out.
::::

::::{frame} The Costas Loop
:class: figure-first

:::{present}
<img src="../../viz/img/L15-costas.svg"
     alt="Block diagram of the Costas Loop: symbols in are rotated back by the phase estimate and go out; the rotated symbols also go to a phase-error detector of order M, in purple, then a loop filter that holds the frequency estimate, in teal, then the phase estimate, which sets the rotation"
     style="max-width: 1150px; max-height: 36vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The loop rotates each symbol back by its phase estimate.
:::
:::{step} The detector measures the <span class="q1">phase error</span>, the angle from the rotated symbol to the nearest point.
:::
:::{step} The loop filter turns the error into a step in phase and a smaller change in the <span class="q2">frequency estimate</span>.
:::
:::{takeaway}
The loop never knows which point was sent. It only needs the order $M$, so it knows where the points are.
:::

The **Costas Loop** keeps an estimate of the carrier's phase and rotates each incoming symbol back by it. A **phase detector** then measures how far the rotated symbol sits from the nearest constellation point, without knowing which point was sent. For BPSK it uses the product $I \times Q$, which is zero on the I axis. For QPSK GNU Radio's detector uses the signs of $I$ and $Q$ to find the nearest point, and for 8PSK it also checks which of $|I|$ and $|Q|$ is larger; that is why the loop needs the order $M$, and why the points have to sit where the detector expects them.

A **loop filter** turns the error into two corrections, a small step in phase and a smaller change in frequency, as Symbol Sync did for timing in Lesson 9. The frequency part makes the loop follow a constant offset with no lasting phase error. The block's second output is that frequency estimate, in radians per symbol, and the flowgraph scales it by $R_s/2\pi$ to plot it in hertz. The loop bandwidth, 0.02 here, sets how fast the loop responds: a wider loop locks faster from a larger offset but lets more noise into the phase estimate.
::::

::::{frame} The Loop Finds the Offset
:::{present}
<img src="../../viz/img/L15-run-acquire.png"
     alt="The Costas Loop frequency estimate of the L15 link with QPSK at noise amplitude 0.5 and a 200 Hz frequency offset: it rises from 0 to 200 Hz in about 0.7 s and stays there. The Lines label reads 136 correct of 137 received in 7 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The offset is 200&nbsp;Hz, and the loop starts at 0&nbsp;Hz.
:::
:::{step} The estimate climbs to 200&nbsp;Hz and settles in about 0.7&nbsp;s.
$$0.7 \times 4000 = 2800\text{ symbols}$$
:::
:::{step} Until it settles, the constellation turns and packets fail. After that, every line arrives.
:::
:::{takeaway}
The time a loop takes to lock is its **acquisition time**. The offsets it can lock from are its **pull-in range**.
:::

Here the frequency offset is 200 Hz, and the loop starts from 0 Hz. The plot shows the frequency estimate climbing to 200 Hz and settling there in about 0.7 s, about 2,800 symbols. Until it settles the constellation keeps turning and the packets fail; after that the four clusters hold still and every line arrives.

The time a loop takes to lock is its **acquisition time**, and the range of offsets from which it locks at all is its **pull-in range**. Both depend on the loop bandwidth, the constellation, and the noise.
::::

::::{frame} A Big Offset Gives False Lock
:::{present}
<img src="../../viz/img/L15-run-nolock.png"
     alt="The L15 link with QPSK at noise amplitude 0.5 and a 450 Hz frequency offset: the Costas Loop output shows eight clusters instead of four, the frequency estimate settles at about minus 50 Hz instead of 450 Hz, the Received label says waiting for a packet, and no line has arrived"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The offset is 450&nbsp;Hz, but the estimate settles at $-50$&nbsp;Hz. The loop is 500&nbsp;Hz off.
:::
:::{step} So the symbols still turn, by half the angle between neighboring QPSK points each time.
$$360° \times \frac{500}{4000} = 45°$$
:::
:::{step} They alternate between the four QPSK points and the four positions halfway between, which makes eight clusters.
:::
:::{takeaway}
The phase error averages to zero there, so the loop stays. This is a **false lock**, and no text arrives.
:::

At 450 Hz the QPSK loop does not lock. Its estimate settles near −50 Hz, 500 Hz from the true offset. The symbols then keep turning by 45° each, so they alternate between the four QPSK positions and the four positions between them, and the plot shows eight clusters. The detector's error averages to zero there, so the loop stays. This is a **false lock**, and no packet arrives.

Every Costas Loop has a limit like this, and Assignment 15B finds it for 8PSK. A real receiver therefore corrects most of the frequency error before the Costas Loop, often with a frequency-locked loop such as GNU Radio's **FLL Band-Edge** block, and leaves the Costas Loop only the last few tens of hertz. Two separate radios can differ by tens of kilohertz, far beyond any Costas Loop's range. Assignment 15B uses one Pluto, whose transmitter and receiver share the same reference, so its frequency offset is close to zero.
::::

::::{frame} Carrier Recovery Explorer
:class: viz-frame

:::{depth}
The explorer runs GNU Radio's Costas Loop algorithm at one sample per symbol for 10 s at 4,000 symbols per second. The left panel shows the loop's output for the last 600 symbols, with the ideal points as purple rings; the right panel shows the frequency estimate, with the true offset dashed in teal. A readout with a dashed border means the loop did not lock or the data is wrong. Its loop bandwidth is 0.04, twice the link's, so it locks faster and from farther away than the flowgraphs do. Start with QPSK at 100 Hz and watch the loop lock within a fraction of a second, then raise the offset until it no longer locks.
:::

:::{present}
<iframe src="../../viz/psk-carrier.html"
        width="100%" height="450"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Carrier recovery explorer: the Costas Loop locking to BPSK, QPSK, or 8PSK symbols with a chosen frequency offset, channel phase, and noise, with its frequency estimate, its lock rotation, and whether the data comes out right with and without differential coding">
</iframe>
:::
::::

::::{frame} Four Clusters but No Text
:::{present}
<img src="../../viz/img/L15-run-ambiguity.png"
     alt="The L15 link with QPSK, no frequency offset, differential coding off, and the channel phase at 90 degrees: the Symbol Sync and Costas Loop outputs both show four clean clusters, but the Received label still says waiting for a packet and the Lines label reads 0 correct of 0 received in 8 s"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We remove the frequency offset and set the channel phase to 90°, with differential coding off.
:::
:::{step} The loop locks and the clusters look perfect, but no text arrives.
:::
:::{step} QPSK turned by 90° looks the same as before, so the loop can lock in any of four positions.
$$\frac{360°}{M} = \frac{360°}{4} = 90°$$
:::
:::{takeaway}
This is the **phase ambiguity**. Here every decision is one point off, so the receiver never finds the access code.
:::

The figure removes the frequency offset, turns the channel phase to 90°, and switches differential coding off. The Costas Loop locks and the four clusters look perfect, yet no packet arrives. The loop has no way to tell which point is which: a QPSK constellation turned by 90° looks exactly like the original, so the loop can lock in any of $M$ positions. Every decision is then one point off, every bit pattern changes, and the access code never matches.

This is the **phase ambiguity** that Lesson 10's PlutoSDR link met as a polarity switch. A BPSK loop can lock right side up or upside down. A QPSK loop can lock in 4 positions and an 8PSK loop in 8, so on a real radio, where the channel phase is random, the text would arrive only on the runs that happen to lock in the right one.
::::

::::{frame} Send the Change in Phase
:::{present}
<img src="../../viz/img/L15-diff.svg"
     alt="Two rows of five QPSK phase indexes. Sent: 0, 1, 3, 3, 2. Received, one point off: 1, 2, 0, 0, 3. Purple arrows from each index to the next carry the change, mod 4, and they read 1, 2, 0, 3 in both rows"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **Differential Encoder** adds each new index to the last one it sent, mod 4, so the data is the <span class="q1">change</span>.
:::
:::{step} A loop one point off adds 1 to every index.
:::
:::{step} The **Differential Decoder** subtracts the index before, so the added 1 cancels.
$$\begin{aligned} 2 - 1 &= \class{q1}{1} \\ 0 - 2 = -2 &= \class{q1}{2} \pmod 4 \end{aligned}$$
:::
:::{takeaway}
The rows hold different indexes and the same changes, 1, 2, 0, 3, so the text arrives from any of the four positions.
:::

**Differential coding** removes the ambiguity. The **Differential Encoder** adds each new phase index to the last one it sent, mod $M$, so the data rides on the change in phase from one symbol to the next. The **Differential Decoder** subtracts the index before it from each received index, mod $M$. A loop that locked one step off adds 1 to every received index, and the differences do not change. The table shows QPSK: the data 1, 2, 0, 3 arrives as the changes whatever the rotation. The differential-encoding tutorial in the references works the same idea for bits.

| Index sent | 0 | 1 | 3 | 3 | 2 |
| :-- | :-: | :-: | :-: | :-: | :-: |
| Received, one step off | 1 | 2 | 0 | 0 | 3 |
| Change, mod 4 | – | 1 | 2 | 0 | 3 |

Differential coding has one drawback in noise. One wrong decision corrupts two differences, the one into it and the one out of it, so one wrong decision corrupts two symbols of data. It also has a second advantage: noise can make the Costas Loop slip to another rotation now and then, and without differential coding every later decision is then wrong, while with it the slip corrupts only the symbols where it happens. In the flowgraph the encoder and decoder each sit beside a **Selector**, and the variable `diff`, 1 or 0, picks the coded or the uncoded path at both ends; change it and run the flowgraph again.
::::

::::{frame} Noise Merges 8PSK First
:class: compare

:::{step} BPSK's two clouds stay far apart, and every line arrives.
<img src="../../viz/img/L15-noise-bpsk.png"
     alt="The Costas Loop output at noise amplitude 0.8: BPSK shows two well-separated clouds. The Lines label reads 208 correct of 208 received in 19 s"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} QPSK's four clouds nearly touch, and some lines arrive with a wrong character.
<img src="../../viz/img/L15-noise-qpsk.png"
     alt="The Costas Loop output at noise amplitude 0.8: QPSK shows four clouds with narrow gaps between them. The Lines label reads 376 correct of 410 received in 19 s"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{step} 8PSK's eight clouds merge into a ring, and almost no line arrives whole.
<img src="../../viz/img/L15-noise-8psk.png"
     alt="The Costas Loop output at noise amplitude 0.8: 8PSK shows eight clouds merged into a ring. The Lines label reads 1 correct of 188 received in 19 s"
     style="max-width: min(360px, 100%); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
The noise is the same in all three. More bits per symbol put the points closer together, so they need a quieter channel.
:::

The figure runs the link three times with the noise amplitude at 0.8 and no frequency offset, changing only `M`. The noise spreads every point into a cloud of the same size. BPSK's two points are far apart, so its clouds stay separate and every line arrives. QPSK's clouds grow toward each other, a few symbols cross, and a few lines arrive with a wrong character. 8PSK's eight clouds merge into a ring, the decoder picks the wrong point again and again, and almost no line arrives intact.

More bits per symbol put the points closer together, so the same channel that carries BPSK cleanly can be too noisy for 8PSK. Try it in `L15-psk-link.grc` by raising the noise amplitude a step at a time and watching the clouds grow and the Received label break up; Assignment 15B records where each constellation stops delivering text.
::::

::::{frame} mPSK on a Real Radio
:class: figure-first

:::{present}
<img src="../../viz/img/L15-chain-pluto.png"
     alt="The radio end of the L15 PlutoSDR flowgraph in GNU Radio Companion. Top row: a Multiply Const of 0.5, a Rational Resampler up by 32, and a PlutoSDR Sink at 915 MHz with 60 dB of attenuation. Bottom row: a PlutoSDR Source at 915 MHz, a Rational Resampler down by 32, an AGC3, the matched filter, and Symbol Sync"
     style="max-width: 1150px; max-height: 42vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} In Assignment 15B, the PlutoSDR replaces the Channel Model, with a cable from its TX port to its RX port.
:::
:::{step} The resamplers go up by 32, to 1.024&nbsp;MS/s, and back down.
:::
:::{step} An **AGC** holds the received level near amplitude 1.
:::
:::{step} The carrier's phase is new on every run, so differential coding decides whether text arrives.
:::

Assignment 15B moves this link onto a PlutoSDR. The transmit half ends at a PlutoSDR Sink at 915 MHz instead of the Channel Model, and the receive half starts at a PlutoSDR Source, with the same matched filter, Symbol Sync, Costas Loop, decoder, and text search. As in L10 and L12, a Rational Resampler raises the 32 kHz stream by 32, to 1.024 MS/s, on the way out and lowers it again on the way in, and an **AGC** after it holds the received level near amplitude 1 at any attenuation. The radio supplies the phase ambiguity on its own: every time the flowgraph starts, the carrier arrives with a new phase, and differential coding decides whether the text still arrives. The figure shows only the blocks around the radio.

In class we transmit only into a cable, into a shielded enclosure, or at very low power in an ISM band, and only when the lesson says to. Nothing in this lesson transmits; Assignment 15B transmits from the Pluto's TX port through a cable into its own RX port. We have run the PlutoSDR flowgraph only in simulation, with a model of the cable in place of the radio, so Assignment 15B is its first run on hardware.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L15-psk-tx.grc" download>L15-psk-tx.grc</a>: random BPSK, QPSK, or 8PSK symbols shaped by the RRC filter, with the constellation, I and Q, and the spectrum. No hardware needed.
- <a class="doc-link" href="../../grc/L15-psk-link.grc" download>L15-psk-link.grc</a>: the whole text link, with sliders for the noise amplitude, frequency offset, channel phase, and clock error, a variable that turns differential coding on or off, constellations before and after the Costas Loop, its frequency estimate, and the received text. No hardware needed.
- <a class="doc-link" href="../../grc/L15-psk-multipath.grc" download>L15-psk-multipath.grc</a>: QPSK from a Constellation Modulator through a Channel Model with four tap sliders, as in the tutorial's fourth stage, with the spectrum and the constellation before and after a Linear Equalizer. No hardware needed.
- <a class="doc-link" href="../../grc/L15-psk-message.sigmf-data" download>L15-psk-message.sigmf-data</a> and <a class="doc-link" href="../../grc/L15-psk-message.sigmf-meta" download>L15-psk-message.sigmf-meta</a>: the assignment's recording, 9 s at 32 kHz, 2.3 MB. It is simulated.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Guided_Tutorial_PSK_Demodulation" target="_blank" rel="noopener">GNU Radio wiki: Guided Tutorial PSK Demodulation</a>: the tutorial this lesson follows. Its last flowgraph, `mpsk_stage6.grc`, ships with GNU Radio in `share/gnuradio/examples/digital`.
- <a class="doc-link" href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">PySDR: Digital Modulation</a> and <a class="doc-link" href="https://pysdr.org/content/sync.html" target="_blank" rel="noopener">PySDR: Synchronization</a>: background on constellations, timing, and carrier recovery.
- <a class="doc-link" href="../../legacy/refs/differential-encoding-tutorial.pdf" target="_blank" rel="noopener">Differential encoding tutorial (PDF)</a>

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L15-psk-link.grc` from the radioconda prompt. To change the constellation in the link, double-click the variable `M`, set it to 2, 4, or 8, and run the flowgraph again; the Costas Loop's order and every table follow it. The variable `diff` works the same way: 1 turns differential coding on and 0 turns it off. The Text Sink is an Embedded Python Block saved inside the `.grc` file. The Assignment 15B page has the PlutoSDR version of the link.
::::

::::{frame} Summary
:class: read-only

mPSK sends $\log_2 M$ bits per symbol on the carrier's phase. Symbol Sync recovers the timing, a Costas Loop removes the frequency and phase error, and differential coding removes the $360°/M$ ambiguity.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| mPSK | $M$ phases on a circle | $k = \log_2 M$ bits per symbol |
| Bandwidth | set by the symbol rate, not $M$ | $(1 + \alpha) R_s$ = 5.4 kHz at 4 kbaud |
| Gray map | neighbors differ in one bit | label of index $i$ is $i \oplus (i \gg 1)$ |
| Receiver order | matched filter, Symbol Sync, Costas Loop, decoder | timing before carrier |
| Frequency offset | turns the points $360° \Delta f/R_s$ a symbol | 50 Hz is 4.5° a symbol at 4 kbaud |
| Costas Loop | phase detector of order $M$, loop filter | pull-in range shrinks as $M$ grows |
| Phase ambiguity | the loop can lock in any of $M$ rotations | $360°/M$ apart |
| Differential coding | data on the change of phase | one wrong decision corrupts two symbols |
| Noise | spreads each point into a cloud | watch the clouds and the Received label |
::::

::::{frame} Preparing for Assignment 15B
:class: read-only doc-links

Part 1 of the Assignment 15B packet, the Prep, prepares you for Assignment 15B. Do it before class and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L15_MPSK_blank.pdf" target="_blank" rel="noopener">Assignment 15B packet (PDF)</a>
- <a class="doc-link" href="../L15-lab-mpsk/index.html">Assignment 15B page</a>
::::

::::{frame} Assignment 15A: Read a PSK Signal
:class: figure-first

:::{present}
<img src="../../viz/img/L15-chain-record.png"
     alt="The changed front end in GNU Radio Companion: a SigMF Source playing L15-psk-message.sigmf-data into a Throttle at 32 kHz, which feeds the matched filter, Symbol Sync, and the Costas Loop from class"
     style="max-width: 1150px; max-height: 31vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} In <a href="../../grc/L15-psk-link.grc" download>L15-psk-link.grc</a>, replace the transmitter and channel with <a href="../../grc/L15-psk-message.sigmf-data" download>a recording</a>.
:::
:::{step} It holds one line of text, sent as BPSK, QPSK, or 8PSK. You work out which.
:::
:::{step} Look at the constellation after the Costas Loop and decide what `M` is.
:::
:::{step} Set the receiver to match, and read the line.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about signals you know less about.
:::

This assignment points the receiver from class at a signal somebody else sent. It needs only your laptop. The recording is simulated: it came from this lesson's transmitter and Channel Model, with a little noise and a small frequency offset, and with differential coding on.

1. **Get the files.** Download `L15-psk-link.grc`, <a href="../../grc/L15-psk-message.sigmf-data" download>L15-psk-message.sigmf-data</a>, and <a href="../../grc/L15-psk-message.sigmf-meta" download>L15-psk-message.sigmf-meta</a> into one folder. Open the flowgraph and use File, Save As to make your own copy in that folder.
2. **Take out the transmitter and the channel.** They are the 12 blocks from the Vector Source to the Channel Model. Eight are in the first row under the variables, from the Vector Source to the Selector, with the Differential Encoder below them. Four start the next row: Chunks to Symbols, Throttle, Interpolating FIR Filter, and Channel Model. Drag a box around the eight and press Delete, then do the same with the four. Leave the variables where they are. If you take out too much, press Ctrl+Z. The Decimating FIR Filter turns red, because nothing feeds it.
3. **Put in the recording.** Add a SigMF Source (Minimal) and set its File to `L15-psk-message.sigmf-data`. The block does not read the meta file, so open that file in a text editor and check two lines. The datatype is `cf32_le`, so the Output Type stays complex float. The sample rate is 32000, which is already `samp_rate`. Add a new Throttle, and leave it at its default settings. Connect the SigMF Source to the Throttle, and the Throttle to the Decimating FIR Filter. Every arrow should be black.
4. **Look at it.** Run the flowgraph with `M` still at 4. The four sliders no longer do anything, because the Channel Model is gone. Compare the two constellation plots, wait for the clusters after the Costas Loop to hold still, and decide how many phases the transmitter uses. Text may or may not arrive.
5. **Match it.** Stop the flowgraph, set the variable `M` to your answer, and run it again. The Received label shows the line, over and over. The Lines label counts lines as received but not as correct, because the receiver still expects the class message.
6. **Check it.** Set the variable `msg` to the line you read, in quotes, with the same capitals, spaces, and punctuation. Run it once more. When every line you receive counts as correct, save.

Keep the IDs `M`, `msg`, and `diff` on those variables, and `epy_block_0` on the Text Sink, because the autograder finds them by name. Leave the blocks from the Decimating FIR Filter to the Text Sink as they are, and use only one SigMF Source.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file, without the recording. An autograder compiles it, checks the line you read, and plays another recording from the same transmitter through your receiver. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - You play a different recording with `M` at 4. After the Costas Loop you see eight clusters, and no text arrives. Give two different causes, and describe a test that tells them apart.
   - You had to find only `M`. You already knew the symbol rate, the pulse shape, the Gray map, and the access code. Suppose a recording comes with none of these. Which one would you look for first? Say how you would find it from the recording, and what your plots would show if you had it wrong.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 15B builds a carrier-recovery loop, finds the noise and offset limits, and runs QPSK on a PlutoSDR.
- Lesson 16 hops the carrier itself from channel to channel.
:::

Assignment 15B is the hands-on version of this lesson, and it takes most of the second period. You build an 8PSK carrier-recovery flowgraph from an empty canvas, find the noise at which each constellation stops delivering text, find the 8PSK loop's pull-in range, map the phase ambiguity with differential coding off, and then send your own text through a PlutoSDR and a cable.

Lesson 16 turns to frequency hopping, where the transmitter moves its carrier from channel to channel many times a second and the receiver has to follow it. Lesson 20 returns to constellations with QAM and OFDM.
::::
