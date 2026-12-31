---
frame_view: true
---

# L9 - PAM Theory

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">PAM Theory</h1>

<div class="title-rule"></div>

Today we send bits as pulses of different heights and recover them through noise and a drifting clock.

Module 4: Digital Modulation · Lesson 9

<div class="title-hero"><img src="../../viz/img/L09-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '4'; counter-reset: lo 1">
  <li>I can describe PAM theory and identify the pulse-shaping, symbol-rate, and bandwidth trade-offs.</li>
  <li>I can apply matched filtering and symbol-timing recovery to a received PAM signal.</li>
</ol>
::::

::::{frame} Send Bits Through Noise
:class: figure-first

:::{present}
<img src="../../viz/img/L09-grc-matched-filter.png"
     alt="The L9 matched-filter flowgraph in GNU Radio Companion, on two rows. Top: a Random Source, Chunks to Symbols, and a Throttle feed an Interpolating FIR Filter labeled Transmitter; a Fractional Resampler and a Noise Source, labeled Channel, meet at an Add block. Bottom, continuing from the Add block: a Decimating FIR Filter labeled Matched filter feeds a Symbol Sync and a Keep 1 in N, and both feed a time sink named Symbols"
     style="max-width: 1100px; max-height: 46vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Chunks to Symbols** turns each random bit into a **symbol**, one of two levels.
:::
:::{step} A filter shapes each symbol into a pulse that fits a fixed bandwidth.
:::
:::{step} The channel adds noise and a clock error, each with its own slider.
:::
:::{step} The receiver filters, finds the instant to sample, and recovers one number per symbol.
:::

Lesson 10 sends text over a PAM link. Before that works, the link has to carry random bits reliably, and the figure is the flowgraph that does it, `L09-matched-filter.grc`. Bits become **symbols**, a filter shapes each symbol into a pulse that fits a fixed bandwidth, the channel adds noise and a clock error, and the receiver filters, finds the right instant to sample, and recovers one number per symbol. The second row of the figure continues from the Add block, and the figure leaves out the two eye plots, one before and one after the matched filter.

We start with what a PAM symbol is, what noise does to it, and how its levels look on a constellation. The rest of the lesson builds the flowgraph one block at a time, and every block has a parameter we have to choose.
::::

::::{frame} PAM Sends Bits as Heights
:::{present}
<img src="../../viz/img/L09-pam-levels.svg"
     alt="Eight bits, 1 0 1 1 0 0 1 0, as 2-PAM: eight rectangular pulses at plus or minus 1. The same bits as Gray-coded 4-PAM: four pulses, each two bit periods long, at levels plus 3, plus 1, minus 3, and plus 3. The first symbol of each is purple: it carries the bit 1 in 2-PAM and the bits 10 in 4-PAM"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Binary PAM** (2-PAM) sends $+A$ for a 1 and $-A$ for a 0. One <span class="q1">symbol</span> is one bit.
:::
:::{step} 4-PAM has four heights, so one <span class="q1">symbol</span> is two bits and lasts twice as long. $M$ levels carry $\log_2 M$ bits.
:::
:::{step} The **symbol rate**, in **baud**, is the bit rate over the bits per symbol.
$$R_s = \frac{R_b}{\log_2 M}$$
:::
:::{takeaway}
At the same bit rate, 4-PAM sends half as many symbols as 2-PAM.
:::

**Pulse amplitude modulation** (PAM) is the simplest digital signal: each symbol is a pulse, and its height carries the data. **Binary PAM**, or 2-PAM, sends a pulse of height $+A$ for a 1 and $-A$ for a 0, and the receiver decides by the sign of what it receives. The two levels are mirror images, so they sit as far apart as the transmitter's power allows. Compare FSK from Lesson 8: its two tones are orthogonal, at right angles on a constellation, so at the same power its two points sit closer together than PAM's $\pm A$, and the same noise reaches across between them sooner. **M-ary PAM** uses more levels: 4-PAM uses $\pm 1$ and $\pm 3$ and carries two bits per symbol. In general, $M$ levels carry $\log_2 M$ bits, so the **symbol rate** $R_s$, in symbols per second or **baud**, is

$$R_s = \frac{R_b}{\log_2 M}$$

where $R_b$ is the bit rate. The figure sends the same eight bits both ways: 4-PAM takes half as many symbols, each twice as long. In GNU Radio, a **Chunks to Symbols** block makes this mapping: it reads a number from 0 to $M-1$ and outputs the matching level from a table, such as `[-1, 1]`.
::::

::::{frame} More Levels Need Less Noise
:class: compare

:::{step} 2-PAM, a little noise. The samples stay in two bands, on their own sides of the <span class="q2">threshold</span>.
<img src="../../viz/img/L09-noise-2pam.svg"
     alt="Received 2-PAM samples, one per symbol, with a little noise: two tight bands at plus and minus 1. None of 160 crosses the teal dashed threshold at zero">
:::
:::{step} 2-PAM, more noise. The bands spread, and a few samples land on the <span class="q1">wrong side</span>.
<img src="../../viz/img/L09-noise-2pam-more.svg"
     alt="Received 2-PAM samples with more noise: the bands spread and 4 of 160 samples, drawn as purple crosses, land on the wrong side of the threshold">
:::
:::{step} 4-PAM at the same power, with the little noise. The levels sit closer, so more samples <span class="q1">cross</span>.
<img src="../../viz/img/L09-noise-4pam.svg"
     alt="Received 4-PAM samples at the same power, with the same little noise as the first panel: four bands closer together, three teal dashed thresholds, and 11 of 160 samples, drawn as purple crosses, on the wrong side of one">
:::
:::{takeaway}
More levels carry more bits per symbol, and they need a quieter channel.
:::

Each panel shows what the receiver gets, one sample per symbol, after the channel adds noise. The receiver picks the nearest level, so the dashed lines halfway between the levels are its **decision thresholds**. With a little noise, the 2-PAM samples stay in two tight bands and none crosses zero. Turn the noise up and the bands spread until a few samples land on the wrong side. Each purple cross is a wrong decision, which for 2-PAM is one wrong bit.

The third panel is 4-PAM at the same transmit power and the same little noise as the first, so its levels are scaled from $\pm 1, \pm 3$ to about $\pm 0.45, \pm 1.34$. Four levels in the same power sit closer together, so bands that were harmless for 2-PAM now cross the thresholds. The rest of the course keeps meeting this trade: more levels carry more bits per symbol, and they need a quieter channel. Every link in the course shows it on its displays: on a constellation sink, on an eye diagram, and in the text it delivers.
::::

::::{frame} Gray Code: One Bit Apart
:class: figure-first

:::{present}
<img src="../../viz/img/L09-constellations.svg"
     alt="Four constellation diagrams on I and Q axes: 2-PAM with points at minus 1, labeled 0, and plus 1, labeled 1; Gray-coded 4-PAM with four points on the I axis labeled 00, 01, 11, 10; Gray-coded QPSK with four points on a circle, one per quadrant, labeled 00, 01, 11, 10 going around; and 8-PSK with eight unlabeled points evenly around a circle"
     style="max-width: 1150px; max-height: 36vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} PAM changes only the height of a real pulse, so its points lie on the $I$ axis. PSK's lie on a circle.
:::
:::{step} Noise almost always pushes a sample to a neighbor. In a **Gray code**, that changes one bit.
:::
:::{step} Now we label the 8-PSK points so that every neighbor differs in one bit, all the way around.
:::

A **constellation diagram** plots each symbol as a point on the I/Q plane, the view GNU Radio's constellation sink gives. PAM changes only the height of a real pulse, so all its points sit on the real axis, $I$: two for 2-PAM, four for 4-PAM. **m-PSK**, the subject of Lesson 15, keeps the height fixed and moves the points around a circle instead, so it uses both axes. The figure ends with 8-PSK, eight points at 45° spacing, unlabeled.

The labels show which bits each point carries. In a **Gray code**, each point differs from its neighbors in exactly one bit, so 4-PAM goes 00, 01, 11, 10 rather than counting 00, 01, 10, 11. Noise almost always pushes a sample to a neighboring point, not across the constellation, so with Gray coding a wrong decision usually costs one bit rather than two. Label the 8-PSK points with a Gray code before the next frame: each point must differ from both its neighbors in one bit, all the way around.
::::

::::{frame} Sharp Edges Spread the Signal
:::{present}
<img src="../../viz/img/L09-rect-spectrum.svg"
     alt="Top, one rectangular pulse of length T, which is 1 over R s. Bottom, its spectrum in dB against frequency in multiples of the symbol rate: a main lobe between the nulls at minus 1 and plus 1, and beyond it purple sidelobes, the first 13 dB below the peak and the rest falling slowly"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **rectangular pulse** holds one level for a symbol period and then jumps. Its spectrum is a sinc.
$$T = \frac{1}{R_s}$$
:::
:::{step} The first nulls are at $\pm R_s$. The <span class="q1">sidelobes</span> continue far beyond.
:::
:::{step} The first <span class="q1">sidelobe</span> is only 13 dB below the peak, and the rest fall off slowly.
:::
:::{takeaway}
A channel has a fixed width. The sidelobes put power in the neighbors' channels, so we round off the pulse.
:::

The waveforms in "PAM Sends Bits as Heights" use **rectangular pulses**: each level holds for one symbol period $T = 1/R_s$ and then jumps, and those jumps spread the spectrum. The spectrum of a rectangular pulse is a sinc, with its first nulls at $\pm R_s$ and sidelobes that continue far beyond. The first sidelobe is only 13 dB below the peak, and the sidelobes decay slowly with frequency.

A radio channel has a fixed width, set by a regulator or by the neighbors on either side. A rectangular-pulse transmitter puts power well outside its own channel, which interferes with other users and can exceed the emission mask its license sets. The fix is to round off the pulse so that its spectrum ends, and the shape we use for that is the raised cosine.
::::

::::{frame} A Raised Cosine Fits a Channel
:::{present}
<img src="../../viz/img/L09-rc-spectrum.svg"
     alt="Raised-cosine spectra against frequency in multiples of the symbol rate: alpha 0 is a rectangle from minus 0.5 to plus 0.5; alpha 0.35, in navy, is flat to 0.325 and rolls off to zero at 0.675, with its bandwidth marked in purple as 1.35 R s; alpha 1 is a cosine bump reaching zero at plus and minus 1"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **raised-cosine** pulse has a spectrum that is flat in the middle and rolls off to exactly zero.
:::
:::{step} The **roll-off factor** $\alpha$, from 0 to 1, sets how far out each edge reaches.
$$\pm\frac{(1+\alpha)R_s}{2}$$
:::
:::{step} The <span class="q1">bandwidth</span> is the distance between the two edges.
$$\begin{aligned}
\class{q1}{B} &= 2\cdot\frac{(1+\alpha)R_s}{2} \\[.5em]
 &= (1+\alpha)R_s
\end{aligned}$$
:::
:::{takeaway}
A small $\alpha$ is narrow, but its pulse lasts long. A large $\alpha$ is wide and forgives timing errors. We use 0.35.
:::

The **raised-cosine** pulse has a spectrum that is flat in the middle and rolls off smoothly to exactly zero. The **roll-off factor** $\alpha$, between 0 and 1, sets how gradual the edge is. The spectrum spans $-(1+\alpha)R_s/2$ to $+(1+\alpha)R_s/2$, so on GNU Radio's complex baseband display, and on the air after upconversion, the signal occupies

$$B = (1+\alpha)R_s.$$

At $\alpha = 0$ the bandwidth is the minimum possible, $R_s$, but that pulse is impractical: its spectrum has a brick-wall edge, so its pulse lasts forever. At $\alpha = 1$ the bandwidth doubles, but the pulse is short and forgiving of timing errors. Most real systems sit between 0.2 and 0.5; 0.35 is a common default and the value used throughout this lesson.
::::

::::{frame} Example Problem: Symbol Rate
:::{present}
A link must fit a 12.96 kHz channel with $\alpha = 0.35.$

1. What is the largest symbol rate that fits?
2. Which sample rate gives an integer `sps`, 48 or 32 kHz?
3. What bit rates do 2-PAM and 4-PAM give?
:::

:::{admonition} Example problem — solution
:class: tip
We solve $B = (1+\alpha)R_s$ for the symbol rate. With $\alpha = 0.35$, the largest one that fits is

$$\begin{aligned}
R_s &= \frac{B}{1+\alpha} \\[.5em]
    &= \frac{12.96\ \text{kHz}}{1.35} \\[.5em]
    &= 9.6\ \text{kbaud}.
\end{aligned}$$

That number goes straight into the flowgraph. At a sample rate of 48 kHz, `sps` = 48/9.6 = 5, an integer, so the Interpolating FIR Filter interpolates by 5 and the RRC taps use a symbol rate of `samp_rate/sps`. At 32 kHz, 32/9.6 is not an integer, so the flowgraph would need a different sample rate.

| Modulation | Bits per symbol | Bit rate at 9.6 kbaud | Bandwidth |
| :-- | :-: | :-: | :-: |
| 2-PAM | 1 | 9.6 kb/s | 12.96 kHz |
| 4-PAM | 2 | 19.2 kb/s | 12.96 kHz |

4-PAM doubles the bit rate in the same channel by changing one block, the Chunks to Symbols table, but its levels sit closer together, so it breaks at less noise; try both in the PAM Eye Explorer. The other way to double the bit rate is to double the symbol rate, which doubles the bandwidth to 25.92 kHz and no longer fits the channel. Lowering $\alpha$ to 0.25 instead would fit 10.4 kbaud, but with a longer pulse that tolerates less timing error.
:::
::::

::::{frame} Pulses Overlap Without Harm
:class: figure-first

:::{present}
<img src="../../viz/img/L09-rc-pulses.svg"
     alt="Three raised-cosine pulses with alpha 0.35, one symbol period apart, for symbols plus 1, minus 1, plus 1, drawn as thin broken navy lines, and their sum as a thick purple line. At each symbol instant, marked with a dot, the sum passes exactly through that symbol's value, because every other pulse is zero there"
     style="max-width: 1100px; max-height: 38vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A smooth pulse lasts longer than one symbol, so neighbors overlap. The receiver gets the <span class="q1">sum</span>.
:::
:::{step} Each pulse is zero at every symbol instant except its own.
:::
:::{step} So at each instant the <span class="q1">sum</span> equals that symbol's value exactly.
:::
:::{takeaway}
Between the instants the neighbors do interfere, so the receiver has to sample at the right time.
:::

A smooth pulse lasts longer than one symbol, so neighboring pulses overlap. Overlap that corrupts a sample is **intersymbol interference** (ISI). The raised cosine avoids it by design: each pulse passes through zero at every symbol instant except its own. In the figure, three overlapping pulses add to the purple waveform, and at each symbol instant the waveform equals that symbol's value exactly, because the other two pulses are zero there.

That property holds only at the symbol instants. Between them, the pulses add to values that depend on the neighbors, so a receiver that samples at the wrong time sees interference. Symbol Sync, at the end of this lesson, finds the right time.
::::

::::{frame} Each End Does Half the Filter
:class: compare

:::{step} The transmitter shapes each symbol with a **root-raised-cosine** (RRC) filter.
$$\sqrt{H_{\mathrm{RC}}}$$
<img src="../../viz/img/L09-rrc-tx.svg"
     alt="The spectrum of the transmit filter, a root-raised cosine with alpha 0.35, flat in the middle and falling to zero at 0.675 of the symbol rate">
:::
:::{step} The receiver filters with the same RRC. It also rejects the noise outside the signal's band.
$$\sqrt{H_{\mathrm{RC}}}$$
<img src="../../viz/img/L09-rrc-rx.svg"
     alt="The spectrum of the receive filter, the same root-raised cosine">
:::
:::{step} One filter after the other multiplies the two, which gives the <span class="q1">raised cosine</span>.
$$\sqrt{H_{\mathrm{RC}}}\ \sqrt{H_{\mathrm{RC}}} = \class{q1}{H_{\mathrm{RC}}}$$
<img src="../../viz/img/L09-rrc-both.svg"
     alt="The product of the two filters, the raised cosine in purple, over the root-raised cosine dashed in navy: the same edges, with a steeper fall">
:::
:::{takeaway}
Only the output of the receive filter has zero ISI. The transmitted signal alone does not.
:::

In practice we split the raised cosine into two equal halves. The transmitter shapes each symbol with a **root-raised-cosine** (RRC) filter, whose spectrum is the square root of the raised cosine's, so the transmitted bandwidth is still $(1+\alpha)R_s$. The receiver applies the same RRC filter again, and the two in cascade multiply to one raised cosine, with its zero-ISI property, at the receiver's output.

The split serves a second purpose. The receive filter passes the signal's band and rejects the noise everywhere else, and the same RRC is the filter that does this best, as "A Matched Filter Opens the Eye" shows. A consequence is that the transmitted signal alone does not have zero ISI; only the output of the receive filter does.
::::

::::{frame} Shape the Pulses
:class: figure-first

:::{present}
<img src="../../viz/img/L09-grc-pulse-shaping.png"
     alt="The L9 pulse-shaping flowgraph in GNU Radio Companion: a Random Source, Chunks to Symbols, and a Throttle split into a Repeat block, which makes rectangular pulses, and an Interpolating FIR Filter with rrc_taps. Both feed a QT GUI Frequency Sink, and the RRC branch also feeds a QT GUI Eye Sink"
     style="max-width: 1000px; max-height: 44vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Repeat** holds each symbol for `sps` samples, which makes a rectangular pulse.
:::
:::{step} The **Interpolating FIR Filter** puts zeros between the symbols and filters with RRC taps, so each symbol becomes one smooth pulse.
:::
:::{step} The **samples per symbol**, `sps`, tie the symbol rate to the sample rate, in kHz here.
$$R_s = \frac{f_s}{\text{sps}} = \frac{32}{8} = 4$$
:::

The pulse-shaping flowgraph makes 2-PAM symbols at $R_s = 4$ kbaud and shapes them two ways. The **Repeat** block holds each symbol for `sps` samples, which is a rectangular pulse. The **Interpolating FIR Filter** does the RRC shaping: it inserts `sps` $- 1$ zeros after each symbol to raise the sample rate, then filters with RRC taps, so each symbol becomes one smooth pulse.

The taps come from one line of Python in the `rrc_taps` Variable:

```python
firdes.root_raised_cosine(sps, samp_rate, samp_rate/sps, alpha, 11*sps)
```

The five arguments are the gain, the sample rate, the symbol rate, $\alpha$, and the number of taps. We set the gain to `sps` so the interpolated pulse keeps the symbol's amplitude, and the length to `11*sps`, which makes the pulse 11 symbols long; a shorter filter truncates the pulse and raises its sidelobes. The **samples per symbol**, `sps` = 8 here, must be an integer, and it ties the rates together: $R_s = $ `samp_rate/sps` $= 32\text{ kHz}/8 = 4$ kbaud.
::::

::::{frame} RRC Pulses Fit in 5.4 kHz
:class: compare

:::{step} The rectangular pulses, in blue, fill all 32 kHz. The RRC pulses, in red, stay inside their bandwidth.
$$B = 1.35 \times 4 = 5.4\ \text{kHz}$$
<img src="../../viz/img/L09-spec-rect-rrc.png"
     alt="The QT GUI Frequency Sink of the L9 pulse-shaping flowgraph with alpha 0.35: the rectangular signal in blue has sidelobes across the whole 32 kHz span only 20 to 30 dB below its peak, and the RRC signal in red is confined to about plus and minus 2.7 kHz">
:::
:::{step} In the eye before the receive filter, the traces miss $\pm 1$. One RRC alone leaves some ISI.
<img src="../../viz/img/L09-eye-rrc-only.png"
     alt="The QT GUI Eye Sink of the RRC signal alone: the eye is open, but the traces spread above and below plus and minus 1 instead of meeting there">
:::
:::{takeaway}
Drag the roll-off slider, and the red edge moves with $(1+\alpha)R_s/2.$
:::

With the flowgraph running, the frequency sink shows what pulse shaping does. The rectangular signal (blue) has its main lobe between $\pm 4$ kHz, the first nulls at $\pm R_s$, and sidelobes only 20 to 30 dB below its peak across the entire 32 kHz the samples can show. The RRC signal (red) ends near $\pm 2.7$ kHz, half of $B = 1.35 \times 4 = 5.4$ kHz, and falls 50 dB or more below its peak outside that. Drag the $\alpha$ slider and the red edge moves with $(1+\alpha)R_s/2$.

The eye sink shows the RRC signal before any receive filter. The traces cluster near $\pm 1$ but do not pass cleanly through them, because one RRC alone has some ISI. The matched filter at the receiver removes it.
::::

::::{frame} Sample Where the Eye Is Open
:::{present}
<img src="../../viz/img/L09-eye-anatomy.svg"
     alt="A noiseless raised-cosine 2-PAM eye diagram two symbol periods wide: navy traces from many symbols overlaid, converging on plus 1 and minus 1 at time 0 and at plus and minus T, with a purple dashed sample-here line at time 0 and a teal arrow marking the eye opening between the two levels"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} An **eye diagram** cuts the waveform into pieces two symbols long and draws them on top of each other.
:::
:::{step} At the symbol instant every trace passes through $+1$ or $-1$. The receiver should <span class="q1">sample here</span>.
:::
:::{step} The height of the <span class="q2">eye opening</span> is the margin against noise. Its width is the margin against timing error.
:::
:::{takeaway}
Noise fills the eye in from above and below, ISI makes the traces miss the levels, and a timing error samples off center.
:::

An **eye diagram** cuts the received waveform into pieces two symbols long and draws them all on top of each other. For a raised-cosine signal with no noise, every trace passes exactly through $\pm 1$ at the symbol instant, and the gap between the levels there, the **eye opening**, is as large as it can be. Away from the symbol instant the traces spread out. They cross zero halfway between symbols on average, but at $\alpha = 0.35$ the individual crossings spread from about $0.34T$ to $0.66T$, depending on the neighboring symbols.

The eye shows three things at a glance. The height of the opening is the margin against noise, the width is the margin against timing error, and the center is where the receiver should sample. Noise fills in the eye from above and below, ISI makes the traces miss the levels, and a timing error moves the sampling instant off center. GNU Radio draws eyes with the **QT GUI Eye Sink**, which needs only the samples per symbol.
::::

::::{frame} PAM Eye Explorer
:class: viz-frame

:::{depth}
The left panel is the eye of the received signal and the right panel is the transmitted spectrum, with a rectangular pulse in gray for comparison. Start with "RRC + matched" at $\alpha = 0.35$: the eye is open and the spectrum ends at $(1+\alpha)R_s/2$. Lower $\alpha$ and the spectrum narrows while the eye's waist pinches, so timing error matters more. Switch to "rectangular" and watch the spectrum spread. Switch to "RRC only" and the eye picks up ISI, because the matched filter is missing. Then lower the SNR, move the sample time off center, and switch to 4-PAM, and watch the eye close and the count of wrong decisions climb.
:::

:::{present}
<iframe src="../../viz/pam-eye.html"
        width="100%" height="447"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="PAM eye explorer: a 2-PAM or 4-PAM signal with rectangular, RRC, or RRC plus matched-filter pulses, showing the eye diagram, the transmitted spectrum, the eye opening, and the count of wrong decisions as roll-off, noise, and sample time change">
</iframe>
:::
::::

::::{frame} A Matched Filter Opens the Eye
:class: compare

:::{step} We turn the noise up to 0.6. Before the filter, the eye is closed.
<img src="../../viz/img/L09-eye-received.png"
     alt="The QT GUI Eye Sink of the received signal at noise amplitude 0.6 and no clock error: jagged traces fill the space between the levels, and the eye is closed">
:::
:::{step} The noise fills all 32 kHz, but the signal needs only $\pm 2.7$ kHz. The <span class="q1">matched filter</span> passes that band.
<img src="../../viz/img/L09-mf-band.svg"
     alt="The received signal in frequency, from minus 16 to plus 16 kHz: a gray floor of noise across the whole span, the navy signal standing above it between about minus 2.7 and plus 2.7 kHz, and a purple dashed outline of the band the matched filter passes, the same width as the signal">
:::
:::{step} After the filter, with the same noise slider, the traces converge near $\pm 1$ and the eye is open.
<img src="../../viz/img/L09-eye-matched.png"
     alt="The QT GUI Eye Sink after the matched filter, in the same run: smooth traces converge near plus and minus 1, and the eye is open">
:::
:::{takeaway}
The **matched filter** is the transmit pulse, reversed in time. An RRC pulse is symmetric, so it is the same RRC filter.
:::

The receiver's job at each symbol is to decide which level was sent, and the best it can do is make the signal as large as possible relative to the noise at the sampling instant. The filter that does this is the **matched filter**: a filter whose impulse response is the transmitted pulse, reversed in time. An RRC pulse is symmetric, so the matched filter for RRC shaping is the same RRC filter, which is why splitting the filter between the two ends works.

The two screenshots show the effect with the noise turned up. Before the filter, the noise is spread across the full 32 kHz the samples represent, and the eye is closed: the traces fill the space between the levels. The signal occupies only about $\pm 2.7$ kHz of that. The matched filter passes that band and blocks the noise everywhere else, so after it the traces converge near $\pm 1$ and the eye is open again, with the same noise slider. Lesson 10 switches the filter off in a running link and watches the text fall apart. In GNU Radio the matched filter is a **Decimating FIR Filter** with `rx_taps` from `firdes.root_raised_cosine` with the same parameters as the transmitter except a gain of 1. Its decimation is 1, so it keeps all 8 samples per symbol for the timing recovery that follows.
::::

::::{frame} Symbol Sync Follows the Clock
:::{present}
<img src="../../viz/img/L09-timing.png"
     alt="The Symbols plot of the L9 matched-filter flowgraph with noise amplitude 0.3 and a 500 ppm clock error: Keep 1 in N samples, in blue, scatter between plus and minus 1, and Symbol Sync samples, in red, cluster tightly at plus and minus 1"
     style="max-width: 560px; max-height: 58vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} After the matched filter we need one sample per symbol. **Keep 1 in N** keeps every eighth sample.
:::
:::{step} The receiver's clock never matches the transmitter's. At 500 ppm, the sampling point slips one sample every 2000 samples.
$$\frac{1}{500\times 10^{-6}} = 2000$$
:::
:::{step} So the blue samples land wherever the drift has carried them, often near 0, where many decisions are wrong.
:::
:::{step} **Symbol Sync**, in red, keeps adjusting its instant to the center of the eye, and stays near $\pm 1.$
:::

After the matched filter, the receiver keeps one sample per symbol. The simplest way is to keep every eighth sample, which is what **Keep 1 in N** does, but it only works if the receiver knows where the eye's center falls and that point stays fixed, and neither is true. The receiver's sample clock and the transmitter's symbol clock come from different oscillators, so they start at an arbitrary offset and drift apart. A clock error of 500 ppm, set on the slider, slips the sampling point by one sample every 2000 samples.

The Symbols plot shows the result. The blue samples from Keep 1 in N land wherever the drift has carried them, often near the zero crossings, where the receiver would decide many of them wrong. The red samples from the **Symbol Sync** block stay clustered at $\pm 1$, because the block measures where the eye's center is and keeps adjusting its sampling instant to follow it. Real oscillators are accurate to tens of ppm, not 500; the flowgraph exaggerates the error so the drift shows in seconds. At 20 ppm the sampling point still slips a whole symbol every $1/(20\times 10^{-6}) = 50000$ symbols, which at 4 kbaud is every 12.5 s, so no receiver of a long message can do without timing recovery.
::::

::::{frame} Symbol Sync Is a Feedback Loop
:class: figure-first

:::{present}
<img src="../../viz/img/L09-sync-loop.svg"
     alt="The Symbol Sync block as a loop. Eight samples a symbol enter an interpolator, set by samples per symbol 8, and one sample a symbol leaves it. The output also feeds a timing error detector, Gardner, which tells a loop filter, loop bandwidth 0.045, whether the sample was early or late, and the loop filter moves the sampling instant of the interpolator"
     style="max-width: 1100px; max-height: 36vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **timing error detector** (TED) estimates whether each sample was <span class="q1">early or late</span>. We use the **Gardner** TED.
:::
:::{step} The loop filter averages those estimates over many symbols, because each one alone scatters.
:::
:::{step} The interpolator computes the signal at the <span class="q1">corrected instant</span>, usually between two input samples.
:::
:::{takeaway}
A larger **loop bandwidth** follows a drifting clock faster but lets noise jitter the samples. The default, 0.045, works here.
:::

**Symbol Sync** is a feedback loop with three parts. The **timing error detector** (TED) estimates whether each sampling instant is early or late; the **Gardner** TED we use bases that estimate on the sample halfway between symbols, where transitions cross zero on average, so it needs at least 2 samples per symbol. The loop filter averages those estimates over many symbols, which also averages out the spread of the individual zero crossings. The interpolator computes the signal's value at the corrected instant, which usually falls between two input samples.

The **loop bandwidth** is the main setting. A larger value tracks a drifting clock faster but lets noise jitter the sampling instant; a smaller value is steadier but slower to lock and to follow a drift. The default of 0.045 works for the flowgraph's 500 ppm error. The block can also apply the matched filter itself, with its "Polyphase Filterbank, Matched Filter" interpolator, but we keep the matched filter as its own block in this lesson so that each idea has its own block.

| Parameter | L9 value | What it sets |
| :-- | :-- | :-- |
| Timing error detector | Gardner | how the block measures the error |
| Samples per symbol | `sps` = 8 | the nominal spacing |
| Loop bandwidth | 0.045 | tracking speed against jitter |
| Output samples/symbol | 1 | one sample per symbol out |
::::

::::{frame} The PAM Receiver in GNU Radio
:class: read-only

| Idea | Block | Parameter |
| :-- | :-- | :-- |
| Symbol mapping | Chunks to Symbols | level table |
| Pulse shaping | Interpolating FIR Filter | RRC taps, `sps` |
| Matched filter | Decimating FIR Filter | the same RRC |
| Eye check | QT GUI Eye Sink | `sps` |
| Timing recovery | Symbol Sync | TED, loop bandwidth |

Every idea in this lesson became one block and one or two parameters. Choosing them for a real link starts from the channel: its width and $\alpha$ fix the symbol rate, the symbol rate and the radio's sample rate fix `sps`, and `sps` and $\alpha$ fix both RRC filters. The eye sink is the check at each stage, before and after the matched filter and after timing recovery.

On an SDR, the transmit half of this flowgraph ends at the radio's sink block and the receive half starts at its source block, with the channel replaced by a real one. The noise and the clock error then come from the hardware rather than from a slider, which is why the receiver we built today already handles both.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L09-pulse-shaping.grc" download>L09-pulse-shaping.grc</a>: 2-PAM with rectangular and RRC pulses, their spectra, and the RRC eye, with a roll-off slider. No hardware needed.
- <a class="doc-link" href="../../grc/L09-matched-filter.grc" download>L09-matched-filter.grc</a>: an RRC 2-PAM signal through noise and a clock error, then a matched filter and Symbol Sync, with eyes before and after the filter and plain decimation compared with timing recovery. No hardware needed.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L09-pulse-shaping.grc` from the radioconda prompt.

This lesson follows Dr. Rogers's 2025 PAM slides, <a class="doc-link" href="../../legacy/L13-pam-theory.pdf" target="_blank" rel="noopener">L13-pam-theory.pdf</a>, for its topics and these pages for the hands-on steps, in this order:

- <a class="doc-link" href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">PySDR: Digital Modulation</a>: PAM levels, constellations, and Gray coding.
- <a class="doc-link" href="https://pysdr.org/content/pulse_shaping.html" target="_blank" rel="noopener">PySDR: Pulse Shaping</a>: rectangular and raised-cosine pulses, RRC, and the eye.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Guided_Tutorial_PSK_Demodulation" target="_blank" rel="noopener">GNU Radio wiki: Guided Tutorial, PSK Demodulation</a>: the RRC transmit filter, the matched filter, and symbol timing in GRC.
- <a class="doc-link" href="https://pysdr.org/content/sync.html" target="_blank" rel="noopener">PySDR: Synchronization</a>: why the receiver's clock drifts and how a timing loop follows it.
::::

::::{frame} Summary
:class: read-only

The RRC filter at the transmitter fixes the bandwidth at $(1+\alpha)R_s$. The same RRC filter at the receiver rejects the noise and removes the ISI, and Symbol Sync finds the center of the eye.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| Symbol rate | $R_s = R_b/\log_2 M$ | 4-PAM halves $R_s$ for the same $R_b$ |
| Noise | spreads each level into a band | more levels, closer together, break sooner |
| Gray coding | neighbors differ in one bit | 4-PAM: 00, 01, 11, 10 |
| Raised cosine | zero-ISI pulse with roll-off $\alpha$ | $B = (1+\alpha)R_s$ |
| Root-raised cosine | half the raised cosine, at each end | `firdes.root_raised_cosine`, `11*sps` taps |
| Samples per symbol | `sps` = `samp_rate`/$R_s$ | an integer; L9 uses 8 |
| Eye diagram | waveform overlaid two symbols at a time | sample at the widest opening |
| Matched filter | the transmit pulse, at the receiver | opens the eye that noise closed |
| Symbol Sync | timing error detector, loop, interpolator | Gardner, loop bandwidth 0.045 |
::::

::::{frame} Assignment 9: Two Bits at a Time
:::{present}
<img src="../../viz/img/L09-assignment-start.png"
     alt="The starting point, L09-matched-filter.grc. Top, the two blocks to change on the GRC canvas: a Random Source with Minimum 0 and Maximum 2, and Chunks to Symbols with Symbol Table -1, 1. Bottom, two plots of the flowgraph running as 2-PAM at noise amplitude 0.3: the matched filter eye with one opening, and the recovered symbols at plus and minus 1"
     style="max-width: 680px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Run <a href="../../grc/L09-matched-filter.grc" download>L09-matched-filter.grc</a> as 2-PAM, then save your own copy.
:::
:::{step} Change the Random Source so it makes four symbols, 0 to 3.
:::
:::{step} Work out four evenly spaced levels with the same average power as 2-PAM, and put them in the Symbol Table.
:::
:::{step} Raise the noise until the eyes close. Compare with 2-PAM at that setting.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about what you saw.
:::

This assignment turns the 2-PAM link from class into 4-PAM: twice the bits, at the same symbol rate and the same power. It needs only your laptop.

1. **Open the flowgraph.** Open `L09-matched-filter.grc` and use File, Save As to make your own copy. Run it once to see the 2-PAM eyes, then stop it.
2. **Make four symbols.** Open the Random Source and change its Maximum. The block never outputs the Maximum itself: at 2, it makes only 0 and 1.
3. **Work out the levels.** Start from the 4-PAM levels in this lesson, $-3$, $-1$, $+1$, and $+3$, and scale all four by one number so the average power matches the 2-PAM signal's. Every symbol is equally likely, so the average power of $M$ levels $a_1$ to $a_M$ is

   $$P = \frac{a_1^2 + a_2^2 + \cdots + a_M^2}{M}$$

   and for 2-PAM, with levels $-1$ and $+1$, it is $P = 1$.
4. **Fill in the table.** Open Chunks to Symbols and type your four levels into the Symbol Table, lowest first, in square brackets with commas between them. Carry three decimal places.
5. **Run it.** Set the **Noise amplitude** slider to 0. The matched filter eye should have three openings, stacked between four levels, and the Symbol Sync samples, in red, should form four lines.
6. **Raise the noise.** Move the slider up 0.05 at a time until the three openings on the matched filter eye close, and write down the setting. Then run the 2-PAM flowgraph at the same setting and compare the two eyes and the two sets of red samples.

Change only those two blocks. The autograder finds these by their IDs, so leave the IDs as they are: the sliders `noise` and `ppm`, and the blocks `analog_random_source_x_0`, `digital_chunks_to_symbols_xx_0`, and `digital_symbol_sync_xx_0`.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Save the flowgraph and upload the `.grc` file. An autograder compiles it, runs it, turns your sliders, and tells you which levels and what average power it measured. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - Your two signals take the same bandwidth, and one carries twice the bits. Describe a link where you would still choose 2-PAM, and say what you would look for on the receiver's plots to make that choice.
   - A receiver starts out sampling at the center of the eye, but its clock runs slightly fast and nothing corrects it. What would you see happen to its samples over time, and would 2-PAM or 4-PAM make its first wrong decision sooner? Explain from the shapes of the two eyes.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Lesson 10 sends ASCII text over this PAM link.
- It adds bytes to bits, a frame marker, and a slicer back to bits.
- Assignment 10 builds the link and tests its limits.
:::

Today's receiver ends with one clean sample per symbol, and we decide the nearest level. Lesson 10 builds the rest of a working link around today's flowgraph. Text becomes bytes and bytes become bits before the Chunks to Symbols block; after Symbol Sync, a **Binary Slicer** turns each sample back into a bit; and because a receiver that starts listening mid-message cannot tell where one byte ends and the next begins, the transmitter adds a known marker that the receiver searches for.

In Assignment 10 you build that link yourself, find out what its text depends on, and then send a line through a PlutoSDR, where the noise and the clock error come from real hardware. Before Lesson 10, run both L9 flowgraphs, and be able to find the symbol rate that fits a given channel and the `sps` that a sample rate gives.
::::
