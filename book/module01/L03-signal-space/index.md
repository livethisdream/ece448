---
frame_view: true
---

# L3 - Signal Space

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">Signal Space</h1>

<div class="title-rule"></div>

Today we draw each digital modulation as a set of points and see what noise does to them.

Module 1: Foundations of Detection & Link Budgets · Lesson 3

<div class="title-hero"><img src="../../viz/img/L03-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '1'; counter-reset: lo 2">
  <li>I can describe signal-space concepts (basis functions, constellations, decision regions) and apply them to a digital modulation scheme.</li>
</ol>
::::

::::{frame} Three Families Change Amplitude, Phase, or Frequency
:class: compare

:::{step} **ASK** and **PAM** change the amplitude of the signal. We build PAM in Lessons 9 and 10.
<img src="../../viz/img/L03-family-ask.svg"
     alt="The bits 1 0 1 1 on a carrier with amplitude-shift keying: the carrier is tall for a 1 and short for a 0">
:::
:::{step} **PSK** keeps the amplitude and changes the phase. We build it in Lesson 15.
<img src="../../viz/img/L03-family-psk.svg"
     alt="The bits 1 0 1 1 on a carrier with phase-shift keying: the carrier has a phase of 0 degrees for a 1 and flips to 180 degrees for a 0">
:::
:::{step} **FSK** changes the frequency. We build it in Lesson 8.
<img src="../../viz/img/L03-family-fsk.svg"
     alt="The bits 1 0 1 1 on a carrier with frequency-shift keying: the carrier oscillates fast for a 1 and slowly for a 0">
:::
:::{takeaway}
Each interval is one **symbol**. With $M$ choices per symbol, each symbol carries $\log_2 M$ bits, and 4-PAM, 8-PSK, and 2-FSK put $M$ in the name.
:::

A digital transmitter sends one **symbol** at a time, and each symbol is one of a small set of waveforms agreed on in advance. The modulation families differ in what they change from symbol to symbol. **Amplitude-shift keying** (ASK) and **pulse amplitude modulation** (PAM) change the height of the signal. **Phase-shift keying** (PSK) keeps the height and changes the phase of the carrier. **Frequency-shift keying** (FSK) changes the frequency. The figures send the same four bits, 1 0 1 1, all three ways.

| Family | What changes per symbol | In this course |
| :-- | :-- | :-- |
| ASK / PAM | amplitude | Lessons 9 and 10 |
| PSK | phase | Lesson 15 |
| FSK | frequency | Lesson 8 |

With $M$ waveforms to choose from, we call a modulation **$M$-ary**, as in 4-PAM, 8-PSK, or 2-FSK, and each symbol carries $\log_2 M$ bits: two choices carry one bit, four carry two, eight carry three. The receiver's whole job is to decide, for each symbol, which of the $M$ waveforms was sent. Today we look at that decision the way the receiver does, as a picture, and watch what noise does to it. Each family gets its own flowgraph later in the course.
::::

::::{frame} Binary PAM Turns Each Bit into One of Two Points
:class: figure-first

:::{present}
<img src="../../viz/img/L03-binary-pam.svg"
     alt="A binary PAM waveform for the bits 1 0 1 1 0 0 1 0: one rectangular pulse per bit, at plus A for a 1 and minus A for a 0, with one sample marked at the middle of each pulse. To the right the eight samples collapse to two points, plus A and minus A, on a line, with the threshold at zero between them"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We send a pulse at $+A$ for a 1 and at $-A$ for a 0.
:::
:::{step} The receiver takes one sample in the middle of each pulse.
:::
:::{step} Without noise, all eight samples collapse onto two points, $+A$ and $-A$.
:::
:::{step} The **decision threshold** is 0, halfway between the points, so the receiver decides by sign.
:::

The simplest digital signal is **binary PAM**. Each bit becomes one pulse, $+A$ for a 1 and $-A$ for a 0, and the pulses follow one another at the symbol rate. The two waveforms are the same pulse with opposite signs, so they are called **antipodal**.

The receiver takes one sample in the middle of each pulse. Without noise, every sample is exactly $+A$ or $-A$, and the right end of the figure shows all eight collapsing onto two points on a line. Deciding is then trivial: a sample above zero is a 1 and a sample below zero is a 0. Zero, halfway between the two points, is the **decision threshold**. Lesson 10 builds exactly this receiver, and GNU Radio's Binary Slicer block is this threshold.
::::

::::{frame} Noise Pushes Samples Across the Threshold
:::{present}
<img src="../../viz/img/L03-pam-noise.svg"
     alt="1500 received binary PAM samples at each of two SNRs, each drawn as a dot at its value. At an SNR of 14 dB the dots form two narrow bands at minus A and plus A and none crosses zero. At 4 dB the bands are wide and meet at zero, and the 21 samples that land on the wrong side are drawn in purple"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Noise adds a random offset to every sample, so each point becomes a spread of samples.
:::
:::{step} At an SNR of 14 dB the spreads are narrow, and no sample comes near 0.
:::
:::{step} At 4 dB the spreads meet at 0. The receiver decides the 21 samples past the threshold wrong.
:::
:::{takeaway}
The threshold stays at 0 as the noise goes up. A higher SNR, or points farther apart, keeps each sample on its own side.
:::

A real receiver adds noise to every sample, the noise floor of Lesson 2, so the received value is $+A$ or $-A$ plus a random offset. The figure shows 1500 received samples at two SNRs, each drawn as a dot at its value; the up-and-down spread only keeps the dots apart. At 14 dB each point becomes a narrow band, and no sample comes anywhere near zero. At 4 dB the bands spread out until their edges meet at the threshold, and every sample that lands on the wrong side, drawn in purple, is a wrong bit.

We will see this picture again on every display in the course. Nothing about the decision changes as the noise goes up; the threshold stays at zero. The samples just stray farther, and more of them stray across. Two things keep them on the right side: a higher SNR, which narrows the bands, and points that sit farther apart, which moves the threshold farther from each one.
::::

::::{frame} Antipodal Points Sit Farther Apart Than Orthogonal Points
:class: compare

:::{step} **Antipodal** points, such as binary PAM, have opposite signs. They sit as far apart as the energy allows.
<img src="../../viz/img/L03-antipodal.svg"
     alt="600 samples of an antipodal binary signal at 6 dB SNR. The two points sit on opposite sides of the origin, the boundary between them is the vertical axis, and 1 of 600 samples lands on the wrong side">
:::
:::{step} **Orthogonal** points, such as two FSK tones, each get their own axis. They sit closer together.
<img src="../../viz/img/L03-orthogonal.svg"
     alt="600 samples of an orthogonal binary signal at the same energy and the same 6 dB SNR. One point sits on each axis, closer together than the antipodal points, the boundary between them is the diagonal, and 17 of 600 samples land on the wrong side">
:::
:::{takeaway}
At the same energy and the same 6 dB of SNR, the orthogonal pair has less room between its points and its boundary, so more samples cross.
:::

Binary PAM is not the only way to send one bit. Binary FSK sends one of two tones, and the two tones are **orthogonal**: neither looks anything like the other, so each gets its own axis. Drawn at the same energy, the antipodal points sit on opposite sides of the origin, while the orthogonal points sit one on each axis, closer together, with the boundary on the diagonal between them.

The figures send both through the same 6 dB of noise. The clouds are the same size in both figures, but the orthogonal pair has less room between its points and its boundary, so 17 of 600 samples cross against 1 for the antipodal pair. That is the reason PAM and PSK, which can use antipodal points, get more out of the same transmitter power than FSK does. FSK has other strengths, such as a simple receiver that ignores amplitude, and Lesson 8 builds one.
::::

::::{frame} A Carrier Carries Two Independent Numbers
:::{present}
<img src="../../viz/img/L03-basis.svg"
     alt="A carrier drawn as a sum. The top trace is I times a cosine, in purple. The middle trace is minus Q times a sine at the same frequency, in teal. The bottom trace, s of t, is their sum: one sinusoid with its own amplitude and phase"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} For each symbol we choose how much cosine, $\class{q1}{I}$, and how much sine, $\class{q2}{Q}$, to send.
:class: result
$$\begin{aligned} s(t) = {} &\class{q1}{I\cos(2\pi f_c t)} \\ &- \class{q2}{Q\sin(2\pi f_c t)} \end{aligned}$$
:::
:::{step} A cosine and a sine at the same frequency are orthogonal, so the receiver recovers $\class{q1}{I}$ and $\class{q2}{Q}$ separately.
:::
:::{step} The two waveforms are **basis functions**: they are the two axes of the **signal space**.
:::

On a carrier, a transmitter can change two things per symbol: how much cosine and how much sine it sends. Those two waveforms are orthogonal, in the same sense as the two FSK tones, so the receiver can recover the cosine amount and the sine amount separately. The figure adds the two parts for one symbol, and their sum is a single sinusoid whose amplitude and phase follow from $I$ and $Q$.

That makes the cosine and the sine a pair of **basis functions**, the axes of a two-dimensional **signal space**, and every symbol a point with coordinates $(I, Q)$.

The SDR does that separation in hardware, and Lesson 4 opens it.
::::

::::{frame} Each Symbol Is a Point (I, Q)
:::{present}
<img src="../../viz/img/L03-iq-point.svg"
     alt="One symbol as a point in the signal space. The leg along the horizontal cosine axis is I, in purple, and the leg parallel to the vertical sine axis is Q, in teal"
     style="max-width: 460px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The amount of cosine, $\class{q1}{I}$, is how far the point sits along the horizontal axis.
:::
:::{step} The amount of sine, $\class{q2}{Q}$, is how far it sits along the vertical axis.
:::
:::{step} GNU Radio receives the pair as one complex number per sample.
:class: result
$$\class{q1}{I} + j\class{q2}{Q}$$
:::
:::{takeaway}
Plotting one sample per symbol on this plane gives a **constellation diagram**.
:::

The figure draws the symbol of the last frame as a point: its cosine amount $I$ is the leg along the horizontal axis, and its sine amount $Q$ is the leg parallel to the vertical axis.

What arrives in GNU Radio is already the pair for every sample, packed into one complex number, $I + jQ$. Plotting one sample per symbol on the I-Q plane gives the picture this lesson is named for.
::::

::::{frame} More Points at the Same Energy Sit Closer Together
:class: figure-first

:::{present}
<img src="../../viz/img/L03-constellations.svg"
     alt="Four constellations at the same average symbol energy, marked by a dashed circle, with the distance between two neighbors drawn in purple. BPSK, which is 2-PAM, has two points on the I axis; 4-PAM has four points on the I axis; QPSK has four points on the circle, one per quadrant; and 8-PSK has eight points on the circle. The distance is largest for BPSK and smallest for 8-PSK"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} PAM puts its points on a line, and PSK puts them on a circle.
:::
:::{step} All four have the same average energy, the dashed circle. The purple line joins two neighbors.
:::
:::{step} QPSK and 4-PAM both carry two bits, but QPSK uses both axes and keeps its points farther apart.
:::

A **constellation diagram** plots the points a modulation uses. **2-PAM** is the binary PAM we started with, two points on the I axis; on a carrier the same two points are called **BPSK**, since flipping the sign is a 180° phase shift. **4-PAM** puts four points on that line and carries two bits per symbol. **$M$-PSK** spreads $M$ points around a circle: **QPSK** has four, one in each quadrant, and **8-PSK** has eight.

The figure draws all four at the same average energy, which is the same transmitter power, marked by the dashed circle, and the purple line in each panel joins two neighboring points. More points in the same power means the points sit closer together. QPSK and 4-PAM both carry two bits, but QPSK uses both axes and keeps its points farther apart, which is why radios use QPSK rather than 4-PAM on a carrier. 4-PAM still has its place: Lesson 9 shapes it as a baseband signal, where only one axis exists.
::::

::::{frame} The Receiver Picks the Nearest Point
:::{present}
<img src="../../viz/img/L03-regions.svg"
     alt="One received QPSK sample with its distance drawn to each of the four points. The shortest distance, in purple, reaches the point in the upper right quadrant, and a tint marks that point's decision region. The two axes, in teal, are the boundaries"
     style="max-width: 460px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The receiver measures the distance from each sample to every point and picks the nearest one.
:::
:::{step} All the samples nearest one point form its **decision region**, and the boundaries sit halfway between neighbors.
:::
:::{step} For QPSK the regions are the four quadrants, so the receiver needs only the signs of $I$ and $Q$.
:::

The receiver decides each symbol the way it did for binary PAM: it picks the nearest point. The figure draws one received sample and its distance to each of the four QPSK points.

Every sample closer to one point than to any other falls in that point's **decision region**, and the boundaries sit halfway between neighbors. For QPSK the regions are the four quadrants, so the receiver needs only the signs of $I$ and $Q$. Binary PAM's threshold at zero is the same idea on a line.
::::

::::{frame} Lower SNR Puts More Symbols in the Wrong Region
:class: compare

:::{step} At 20 dB the clouds are tight, and every symbol lands in its own quadrant.
<img src="../../viz/img/L03-qpsk-20db.svg"
     alt="600 QPSK symbols at 20 dB SNR: four tight clouds, one per quadrant, and none in the wrong region">
:::
:::{step} At 10 dB the clouds widen, and 3 of 600 symbols stray across a boundary.
<img src="../../viz/img/L03-qpsk-10db.svg"
     alt="600 QPSK symbols at 10 dB SNR: the four clouds are wider, and 3 symbols, in purple, land in the wrong region">
:::
:::{step} At 4 dB the clouds overlap, and 53 of 600 land in the wrong region.
<img src="../../viz/img/L03-qpsk-4db.svg"
     alt="600 QPSK symbols at 4 dB SNR: the four clouds overlap, and 53 symbols, in purple, land in the wrong region">
:::
:::{takeaway}
Noise turns each point into a cloud. Points farther apart, or a higher SNR, keep the clouds in their own regions.
:::

The figures send 600 QPSK symbols at three SNRs. Noise adds a random offset to both $I$ and $Q$, so each point arrives as a round cloud. At 20 dB the clouds are tight and every symbol lands in its own quadrant. At 10 dB a few stray across. At 4 dB the clouds overlap and the purple samples, the ones in the wrong region, are everywhere. This is what the GNU Radio constellation sink shows, starting with the RDS receiver in Lesson 7.
::::

::::{frame} Try It in GNU Radio
:class: compare

:::{step} Run `L03-noise-constellation.grc`. At 20 dB the constellation sink shows four tight dots.
<img src="../../viz/img/L03-grc-snr20.png"
     alt="The L3 noise flowgraph running in GNU Radio, with the SNR slider at 20 dB and the phase offset at 0. The constellation sink shows four tight QPSK dots, one per quadrant">
:::
:::{step} Drag the SNR down to 6 dB. The clouds cross the axes and run into each other.
<img src="../../viz/img/L03-grc-snr6.png"
     alt="The L3 noise flowgraph running in GNU Radio, with the SNR slider at 6 dB and the phase offset at 0. The constellation sink shows four wide clouds that spread across the axes">
:::
:::{takeaway}
Then set the SNR back to 20 dB, raise the phase offset, and watch the clouds rotate.
:::

This is the same demonstration as the figures, and it needs no SDR: a demo I run today, and one to repeat after the Lesson 5 install. The flowgraph is adapted from the GNU Radio wiki's *QPSK Mod and Demod* tutorial (its first half, without pulse shaping). A **Random Source** picks symbols 0 to 3, **Chunks to Symbols** maps each one to a QPSK point through a Gray-coded table, and a **Channel Model** adds noise; its noise voltage is set from the SNR slider. A **QT GUI Constellation Sink** plots the result. A Multiply Const block between them rotates every point by the phase offset.

Start at 20 dB, where the four points are tight dots, and drag the slider down. Somewhere below 10 dB the clouds start to reach the axes, which are QPSK's decision boundaries, and at 6 dB, the second screenshot, they run into each other. Then put the SNR back at 20 dB and raise the phase offset toward 45°. Open Chunks to Symbols and read its symbol table: that list of four complex numbers is the constellation, in Gray order.
::::

::::{frame} Constellation Explorer
:class: viz-frame

:::{depth}
The widget transmits random symbols, adds noise at the chosen SNR, and decides each one by the nearest point. The shaded tiles are the decision regions, and a symbol that lands in the wrong one turns purple; the readouts count them. Start on QPSK at 12 dB, then switch to 8-PSK at the same SNR: the points sit closer together, the clouds reach the boundaries, and the wrong-region count climbs. Raise the SNR until 8-PSK is as clean as QPSK was, then step up to 16-PSK and do it again: each step up the ladder needs more SNR. Then try 4-PAM against QPSK at the same SNR. Last, return to QPSK and add a phase offset: the clouds rotate toward the boundaries, and past $45^\circ$ every symbol would land in the wrong region even with no noise at all, which is why the receiver of Lesson 15 corrects the phase before it decides.
:::

:::{present}
<iframe src="../../viz/constellation-explorer.html"
        width="100%" height="411"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Constellation explorer: random symbols for BPSK, QPSK, 8-PSK, 16-PSK, or 4-PAM through noise at a chosen SNR and phase offset, with the decision regions shaded and the symbols that land in the wrong region in purple">
</iframe>
:::
::::

::::{frame} Example Problem: Label the Points of 8-PSK
:::{present}
Noise almost always pushes a sample into a neighbor's region.

Label the eight points, starting from 000 at 0°, so that every pair of neighbors, including the last and the first, differs in one bit.
:::
:::{present}
<img src="../../viz/img/L03-gray-blank.svg"
     alt="The eight points of 8-PSK on a circle. The point at 0 degrees carries the label 000, and the other seven have empty boxes beside them"
     style="max-width: 460px; width: 100%; display: block; margin: 0 auto;">
:::

Which bits go on which point is a design choice, and it matters. When noise pushes a sample into the wrong region, it is almost always a neighbor's region, so the labels should make that slip corrupt as few bits as possible.

Try it before reading the next frame: label the eight points of 8-PSK, starting from 000 at 0°, so that every pair of neighbors, including the last and the first, differs in one bit.
::::

::::{frame} With a Gray Code, a Slip to a Neighbor Changes One Bit
:class: compare

:::{step} In natural binary order, 011 and 100 are neighbors, and a slip between them changes all three bits.
<img src="../../viz/img/L03-gray-natural.svg"
     alt="8-PSK labeled in natural binary order around the circle: 000, 001, 010, 011, 100, 101, 110, 111. A purple line joins the neighbors 011 and 100, where all three bits change">
:::
:::{step} **Gray coding** labels the points so that each one differs from its neighbors in exactly one bit.
<img src="../../viz/img/L03-gray-8psk.svg"
     alt="8-PSK with Gray-coded labels: going around the circle, 000, 001, 011, 010, 110, 111, 101, 100, each differing from its neighbors in one bit. A purple line joins the neighbors 010 and 110, where one bit changes">
:::
:::{takeaway}
Every modulator we build in GNU Radio uses a Gray code, set in the table of its Chunks to Symbols or Constellation Object block.
:::

**Gray coding** labels the points so that each one differs from its neighbors in exactly one bit. The second figure is one answer to the problem.

With the natural binary order instead, 011 and 100 sit next to each other, and a slip between them corrupts all three bits. Every modulator we build in GNU Radio uses a Gray code, set in the table of its Chunks to Symbols or Constellation Object block.
::::

::::{frame} Each Receiver Problem Leaves Its Own Shape
:class: compare

:::{step} **Noise** spreads each point into a round cloud.
<img src="../../viz/img/L03-imp-noise.svg"
     alt="A QPSK constellation with noise: each point is a round cloud">
:::
:::{step} A **phase offset** rotates the whole constellation.
<img src="../../viz/img/L03-imp-phase.svg"
     alt="A QPSK constellation with a 25 degree phase offset: all four clouds sit 25 degrees counterclockwise of the transmitted points">
:::
:::{step} A **frequency offset** rotates the points into a ring.
<img src="../../viz/img/L03-imp-freq.svg"
     alt="A QPSK constellation with a frequency offset: the samples form a ring">
:::
:::{step} A **timing offset** mixes in the neighboring symbols.
<img src="../../viz/img/L03-imp-timing.svg"
     alt="A QPSK constellation with a timing offset of 0.3 symbol: each point smears into a square spread">
:::
:::{takeaway}
When a receiver fails, check this plot first.
:::

GNU Radio's constellation sink plots received samples exactly as in this lesson, and from Lesson 7 on it is the first place to look when a receiver fails, because each problem leaves its own shape. **Noise** spreads each point into a round cloud, and the cloud's size tells us how good the SNR is. A **phase offset** between the transmitter and receiver oscillators rotates the whole constellation. A **frequency offset** makes that rotation continuous, so the points smear into a ring. A **timing offset**, sampling each symbol off its peak, mixes in neighboring symbols and smears each point into a spread that noise does not explain. The figures mark the four transmitted points with navy rings; the phase offset is 25°, and the timing offset is 0.3 symbol.

Lesson 9 recovers symbol timing for PAM, and Lesson 15 recovers carrier phase and frequency for PSK. Each fix shows up on the constellation sink as these shapes collapsing back into tight clouds, and that is how we will check every receiver we build.
::::

::::{frame} Sources and Downloads
:class: read-only doc-links

This lesson follows Dr. Rogers's 2025 slides, <a href="../../legacy/L03-signal-space.pdf" target="_blank" rel="noopener">Signal Space</a>, for its topics and order. The hands-on steps follow these tutorials:

- GNU Radio wiki, <a href="https://wiki.gnuradio.org/index.php/QPSK_Mod_and_Demod" target="_blank" rel="noopener">QPSK Mod and Demod</a>: the Try It flowgraph is adapted from its first half, without pulse shaping.
- PySDR, <a href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">Digital Modulation</a>: ASK, PSK, and FSK, constellations, and Gray coding.

Downloads:

- <a class="doc-link" href="../../grc/L03-noise-constellation.grc" download>L03-noise-constellation.grc</a>: random QPSK symbols through noise onto a constellation sink, with SNR and phase-offset sliders. No hardware needed.
- <a class="doc-link" href="../../notebooks/L03-constellation-noise.ipynb" download>L03-constellation-noise.ipynb</a>: the assignment notebook, BPSK and QPSK through noise in Python.
::::

::::{frame} Summary
:class: read-only

A modulation is a set of points. Noise turns each point into a cloud, and a sample in a neighbor's region is a wrong decision. Points farther apart, or a higher SNR, keep the clouds in their own regions.

| Idea | What it is | What to remember |
| :-- | :-- | :-- |
| PAM, PSK, FSK | change amplitude, phase, or frequency | $M$ choices carry $\log_2 M$ bits |
| Binary PAM | pulses at $+A$ and $-A$ | threshold at 0 |
| Antipodal vs orthogonal | opposite signs vs separate axes | antipodal points sit farther apart |
| Basis functions | $\cos$ and $\sin$ at $f_c$; axes $I$ and $Q$ | one complex sample per symbol |
| Constellation | the $M$ points a modulation uses | more points, closer together |
| Decision region | samples nearest each point | QPSK: the four quadrants |
| Noise | spreads each point into a cloud | lower SNR, more samples in the wrong region |
| Gray coding | neighbors differ in one bit | a slip costs one bit |
::::

::::{frame} Assignment: Draw BPSK and Add Noise
:::{present}
<img src="../../viz/img/L03-assignment.svg"
     alt="The first plot the notebook draws: 1000 BPSK samples at 20 dB SNR, in two tight clouds at plus 1 and minus 1 on the I axis, with the boundary between them on the Q axis and none in the wrong region"
     style="max-width: 400px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Run <a href="../../notebooks/L03-constellation-noise.ipynb" download>the notebook</a>. It draws BPSK at 20 dB.
:::
:::{step} Lower the SNR until the two clouds meet.
:::
:::{step} Add two points to make QPSK, at the same power and the same SNR.
:::
:::{step} Go back to BPSK and rotate it until the receiver cannot tell the points apart.
:::
:::{takeaway}
Upload the notebook to the autograder, then answer two questions about what you saw.
:::

This assignment makes the plots from class in Python. The notebook already draws BPSK, the antipodal pair we started with, and each part changes a line or two of a cell that works. There is nothing to decode.

- <a class="doc-link" href="../../notebooks/L03-constellation-noise.ipynb" download>L03-constellation-noise.ipynb</a>: open it in your own Jupyter setup. It needs only NumPy and Matplotlib, and its first cell tells you if either one is missing.
- <a href="https://colab.research.google.com/github/livethisdream/ece448/blob/main/book/extras/notebooks/L03-constellation-noise.ipynb" target="_blank" rel="noopener">Open it in Google Colab</a> if your setup is not working. Save a copy there before you close it.

Run the cells from top to bottom, and leave each part at the setting that answers its question. The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save the notebook and upload the `.ipynb` file. An autograder checks the settings you left in each part and tells you which parts to look at again. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, with your own plots as evidence, and include a documentation statement that covers both submissions.
   - At the same power and the same SNR, QPSK puts more samples in the wrong region than BPSK. Why would a radio use QPSK anyway, and when should it switch back to BPSK?
   - Your constellation spins slowly instead of sitting at one angle. What does that tell you about the two radios, and why does turning up the transmit power not fix it?

**Generative AI: Level 3** (syllabus, Generative AI). Change the code and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Lesson 4 opens the SDR that turns a carrier into $I + jQ$.
- Lesson 7 puts a constellation sink on a real signal.
- Lessons 9, 10, and 15 build PAM and PSK receivers on these ideas.
:::

Today we treated the receiver as an ideal box that hands us $(I, Q)$ once per symbol. Lesson 4 opens that box: the mixers that multiply by the cosine and the sine, the filters, and the analog-to-digital converter that produce the complex sample stream. Lesson 5 then puts a real signal into GNU Radio, and Lesson 7's RDS receiver puts one onto a constellation sink.

The rest of the course builds on this picture. Lessons 9 and 10 build a PAM link and recover its symbol timing, and Lesson 15 does the same for PSK with carrier recovery. In each one we will turn up the noise and watch the clouds grow, just as we did today. Before the next lesson, be able to sketch 2-PAM, 4-PAM, QPSK, and 8-PSK, mark their decision regions, and label 8-PSK with a Gray code.
::::
