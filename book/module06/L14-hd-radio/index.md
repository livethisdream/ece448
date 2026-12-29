---
frame_view: true
---

# L14 - HD Radio

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">HD Radio</h1>

<div class="title-rule"></div>

Today we find the digital sidebands beside an FM station, measure them, demodulate them to QPSK, and play the station.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 14

<div class="title-hero"><img src="../../viz/img/L14-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 2">
  <li>I can describe how HD Radio works and demodulate an HD Radio signal.</li>
</ol>
::::

::::{frame} Find the Flat Bands Beside an FM Station
:::{present}
<img src="../../viz/img/L14-scan.png"
     alt="The spectrum and waterfall of L14-hd-find.grc on the test file, labeled Simulated: a rounded station at 100.3 MHz with a flat shelf on each side, and a second rounded station at 99.9 MHz with none; on the waterfall the shelves are two straight orange bands of constant width beside the station"
     style="max-width: min(540px, 100%); max-height: min(56vh, 84vw); object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We run `L14-hd-find.grc` on the PlutoSDR, centered on a strong FM station.
:::
:::{step} The station is a rounded band. Its width on the waterfall changes with the audio.
:::
:::{step} A flat band stands on each side of it, and its width never changes. An ordinary FM radio ignores both.
:::
:::{takeaway}
Those bands are **HD Radio**, a digital broadcast of the station's program, and often extra programs, on the same channel.
:::

We start on the air, with the PlutoSDR and the lesson's finder flowgraph:

1. Open `L14-hd-find.grc`. Select the File Source and the six blocks after it, through Float To Complex, and press D; then select the PlutoSDR Source and press E.
2. Run it and type a strong local station's frequency into Center; the station list at hdradio.com shows which local stations carry HD Radio.
3. Watch the waterfall. The station is a rounded band whose width changes with the audio, and a station with HD Radio also shows two flat bands of constant width on either side of it, which an ordinary FM radio ignores.
4. Drag a box across one of those bands on the spectrum to zoom in on it, and right-click to zoom back out.

Those bands are **HD Radio**, a digital broadcast that carries the station's program, and often extra programs, on the same channel. The course Plutos run in extended-frequency mode, 70 MHz to 6 GHz, so the FM band is in range.

The figure is the finder playing the lesson's test file rather than an antenna, so it carries a "Simulated" label: the station at 100.3 MHz has the two bands, and the one at 99.9 MHz has none. The rest of the lesson builds that test signal in GNU Radio, explains the finder, and measures the bands. Then we demodulate a recording of a real station one step at a time and play it with gr-hdradio, the course's HD Radio module for GNU Radio.
::::

::::{frame} A Hybrid Station Adds a Digital Sideband on Each Side
:class: figure-first

:::{present}
<img src="../../viz/img/L14-hybrid.svg"
     alt="The hybrid HD Radio layout: the analog FM host in navy at the channel center, and a purple digital sideband of ten partitions on each side, from 129.4 to 198.4 kHz, 69 kHz wide. A dashed teal box inside each sideband, from about 101.7 to 129.4 kHz, marks what an extended hybrid station adds"
     style="max-width: 1150px; max-height: 34vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **hybrid** station keeps its analog FM signal, the **host**, and adds a <span class="q1">digital sideband</span> on each side.
:::
:::{step} An **extended hybrid** station narrows the analog signal and <span class="q2">widens the sidebands inward</span>.
:::
:::{step} An **all-digital** station drops the analog host.
:::
:::{takeaway}
The digital signal carries the main program, HD1. A station can add HD2, HD3, and more, which have no analog version.
:::

HD Radio carries a station's program digitally alongside, or in place of, the analog signal. A **hybrid** station, the layout in the figure, keeps the analog FM signal Lesson 7 received in the center, about 130 kHz wide on each side, where every FM radio still plays it, and puts the digital signal in two **sidebands**, one on each side, from 129.4 to 198.4 kHz from the channel center. An **extended hybrid** station limits its analog signal to about 100 kHz each side and adds digital carriers on the inside edge of each sideband, and an **all-digital** station drops the analog signal entirely. The dashed boxes in the figure are the up to four partitions, subcarriers 280 to 355, that it can add. The standard that defines all three is **NRSC-5**.

The digital signal carries the main program, called HD1, and a station can add HD2, HD3, and more programs that have no analog version.

:::{depth}
| Part | Where | Modulation |
| :-- | :-- | :-- |
| Analog host | within about ±130 kHz | FM |
| Inside the host | 0 to 57 kHz after demodulation | audio, pilot, stereo DSB-SC, RBDS BPSK |
| Digital sidebands | ±129.4 to ±198.4 kHz | OFDM, QPSK on each subcarrier |

Each part of the spectrum uses a different modulation. The host is analog FM, and Lesson 7's demodulator turned it into the **multiplex**: mono audio up to 15 kHz, the 19 kHz stereo pilot, the stereo difference signal as DSB-SC around 38 kHz, and **RBDS**, the US name for RDS, as differentially encoded BPSK at 1187.5 bits per second on 57 kHz. To see it on the same station, run Lesson 7's `L07-rds-rx.grc`. The digital sidebands sit outside the host, where an FM demodulator never sees them, and each one is **OFDM**, a block of many narrow carriers, each carrying QPSK.
:::
::::

::::{frame} Each Sideband Is 191 Narrow Subcarriers
:::{present}
<img src="../../viz/img/L14-subcarriers.svg"
     alt="Above, the upper sideband as 191 thin lines from subcarrier 356, at 129.4 kHz, to 546, at 198.4 kHz, with 11 taller purple reference lines evenly spaced among the blue data lines. Below, its first partition enlarged: a purple reference at 356, 18 blue data subcarriers, and the next purple reference at 375"
     style="max-width: 600px; max-height: min(58vh, 62vw); width: 100%; display: block; margin: 0 auto;">
:::
:::{step} With `fft_len` 4096, one FFT bin is one **subcarrier** wide.
$$\frac{1488375}{4096} = 363.4\ \text{Hz}$$
:::
:::{step} Subcarrier $k$ sits at $k \times 363.4$ Hz from the center.
$$\begin{aligned}356 \times 363.4\ \text{Hz} &= 129.4\ \text{kHz}\\ 546 \times 363.4\ \text{Hz} &= 198.4\ \text{kHz}\end{aligned}$$
:::
:::{step} A **partition** is one <span class="q1">reference</span> and 18 data subcarriers. Ten partitions and a closing reference make a sideband.
$$10 \times 19 + 1 = 191$$
:::
:::{takeaway}
The sidebands are much weaker than the host, so they do not disturb analog radios or neighboring stations.
:::

Each sideband is not one carrier but 191 narrow ones, called **subcarriers**, spaced 363.4 Hz apart. NRSC-5 numbers them from the channel center, so subcarrier $k$ sits at $k \times 363.4$ Hz; the upper sideband runs from subcarrier 356, at 129.4 kHz, to 546, at 198.4 kHz, and the lower sideband is its mirror image. We use those numbers as block settings: the sideband meter later in the lesson takes its band from Variables named `inner` and `outer`.

The subcarriers come in **frequency partitions** of 19: 18 carry data, and one **reference subcarrier**, at 356, 375, 394, and every 19th after that, carries differentially encoded BPSK that the receiver uses to correct the phase of the data subcarriers around it. Each sideband has 10 partitions, and one more reference at 546 closes its outer edge, so $10 \times 19 + 1 = 191$ subcarriers, 11 of them references on each side and 22 in all. An extended hybrid station adds partitions inside subcarrier 356. The sidebands are much weaker than the host, so that they do not disturb analog radios or the neighboring stations; the meters in this lesson read each sideband's power relative to the host, in **dBc**.

:::{depth}
<img src="../../viz/img/L14-partition.svg"
     alt="One frequency partition, subcarriers 356 to 375: a purple reference subcarrier at each edge and 18 blue data subcarriers between them; below, a gray curve of the channel's phase across the partition, purple dots where the two references measure it, and a teal dashed straight line between those dots that the data subcarriers' blue dots sit on, close to the gray curve"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">

One partition, drawn to show the idea rather than measured: a reference at each edge and 18 data subcarriers between them. The channel's phase changes slowly from one subcarrier to the next, so a straight line between the two references' measurements stays close to it for every data subcarrier in between. The receiver uses that line later in the lesson, in "The References Correct the Data Subcarriers".
:::
::::

::::{frame} An Inverse FFT Builds One OFDM Symbol
:class: figure-first

:::{present}
<img src="../../viz/img/L14-symbol.svg"
     alt="From left to right: a list of subcarriers 356 to 546, each with one purple QPSK point; a box labeled inverse FFT; and the wave it makes, 4096 samples long. The last 224 samples are shaded teal, and an arrow copies them in front of the symbol, where they are the cyclic prefix"
     style="max-width: 1150px; max-height: 34vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **OFDM Carrier Allocator** puts one <span class="q1">QPSK point</span> on each subcarrier we list.
:::
:::{step} An **FFT** block set to Reverse turns the whole list into one symbol of samples.
:::
:::{step} **OFDM Cyclic Prefixer** copies the end of the symbol in front of it. The copy is the <span class="q2">cyclic prefix</span>.
:::
:::{takeaway}
Each symbol is $4096 + 224 = 4320$ samples long. The receiver runs the same steps backward.
:::

**Orthogonal frequency-division multiplexing** (OFDM) divides a wide channel among many slow subcarriers instead of one fast carrier. OFDM spaces the subcarriers so closely that their spectra overlap, but each one passes through zero at the center of every other one. That property is **orthogonality**, the O in OFDM, and it lets the receiver separate them with an FFT. The explorer in the next frame shows it.

Each subcarrier carries one constellation point per OFDM symbol, so a symbol is a list of I/Q points, one per subcarrier: QPSK points on HD Radio's data subcarriers. GNU Radio's **OFDM Carrier Allocator** places the points on the subcarriers we list, an inverse FFT (the **FFT** block set to Reverse) turns the whole list into one symbol of time samples, and the **OFDM Cyclic Prefixer** copies the end of each symbol in front of it. That copy is the **cyclic prefix**, also called the **guard interval**, and it separates each symbol from the one before it.

For HD Radio at 1,488,375 samples per second, `fft_len` = 4096 makes each FFT bin exactly one 363.4 Hz subcarrier, and `cp_len` = 224 samples is NRSC-5's cyclic prefix. Symbols follow one another over time, each 4096 + 224 = 4320 samples long. The receiver runs the same steps backward: it finds where each symbol starts, removes the prefix, takes a forward FFT, and reads each subcarrier's point, which the second half of the lesson does on a real station.

The wave in the figure is made from seven subcarriers instead of 191, so that you can see its shape. The prefix is drawn to scale.
::::

::::{frame} OFDM Explorer
:class: viz-frame

:::{depth}
Each OFDM symbol is a set of tones that last one FFT length, and the spectrum of a tone that lasts that long is a sinc shape whose nulls fall exactly one subcarrier spacing apart. With the subcarriers at that spacing, every subcarrier's spectrum crosses zero at the center of every other one, which is the orthogonality of the previous frame.

The left panel shows the spectra of five neighboring subcarriers with the HD Radio spacing; the purple dots on the dashed line are what the four neighbors add at the center subcarrier's frequency. At spacing 1.00 every purple dot sits on zero. Move the spacing away from 1.00 and the dots leave zero, and the readout shows the neighbors leaking in. The right panel shows two symbols with their cyclic prefixes, labeled guard, an echo of them, and the receiver's FFT window. Drag the echo delay past the prefix and the end of symbol 1's echo enters symbol 2's window, shown in purple.
:::

:::{present}
<iframe src="../../viz/ofdm-explorer.html"
        width="100%" height="405"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="OFDM explorer: the spectra of five subcarriers against their spacing, and an echo against the guard interval">
</iframe>
:::
::::

::::{frame} The Test Transmitter Builds Each Sideband with Seven Blocks
:class: figure-first

:::{present}
<img src="../../viz/img/L14-cv-branch.png"
     alt="One sideband of L14-hd-test-tx.grc in GNU Radio Companion: a Random Uniform Source, Chunks to Symbols, Stream to Tagged Stream with packet length 191, OFDM Carrier Allocator, a reverse FFT of 4096 points, OFDM Cyclic Prefixer with length 224, and a Multiply Const, into an Add block whose other inputs come from below"
     style="max-width: 1150px; max-height: 26vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Random numbers from 0 to 3 become QPSK points, in groups of 191.
:::
:::{step} The next three blocks put them on subcarriers 356 to 546, build each symbol, and add its prefix.
:::
:::{step} Multiply Const sets the level, here 23 dB below the host.
:::
:::{step} The Add block joins both sidebands, an FM host, an analog-only neighbor, and noise.
:::
:::{takeaway}
It writes 4 s as a SigMF pair, 11.9 MB. The points are random, so it tests our finder and meters, and holds no audio.
:::

The figure shows the upper sideband's blocks, moved closer together. The whole flowgraph:

<img src="../../viz/img/L14-grc-test-tx.png"
     alt="GNU Radio Companion with L14-hd-test-tx.grc open: for each sideband, a Random Uniform Source, Chunks to Symbols for QPSK, Stream to Tagged Stream, OFDM Carrier Allocator, a reverse FFT, an OFDM Cyclic Prefixer, and a level; an FM host from filtered noise and a 19 kHz pilot; an analog-only neighbor shifted to minus 400 kHz; a Noise Source; an Add, Head, and a conversion to unsigned bytes into a File Sink; and a Python Snippet that writes the SigMF meta file"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto;">

`L14-hd-test-tx.grc` recreates a hybrid station with the OFDM blocks of the previous frames. For each sideband, random QPSK points fill subcarriers 356 to 546 in the **OFDM Carrier Allocator**, an inverse **FFT** of 4096 points turns them into one symbol, and the **OFDM Cyclic Prefixer** adds the 224-sample cyclic prefix. A Multiply Const sets each sideband's level, here $-23$ dBc. The FM host is filtered noise and a 19 kHz pilot, frequency modulated with the broadcast 75 kHz deviation setting, and an analog-only station sits 400 kHz below.

The sidebands carry random symbols, not NRSC-5 data, so nrsc5 cannot decode this file; it is a test signal for finding and measuring the sidebands. It writes the SigMF pair `L14-hd-test.sigmf-data` and `L14-hd-test.sigmf-meta`: unsigned 8-bit I and Q at 1,488,375 samples per second, nrsc5's default input format, which the meta file names as datatype `cu8`, with the center frequency, 100.3 MHz. GNU Radio's SigMF Sink takes no 8-bit samples, so a File Sink writes the data file and a **Python Snippet**, `write_meta`, writes the meta file when the flowgraph starts. nrsc5 reads any file without a `.cs16` or `.cf32` ending as `cu8`, so `nrsc5 -r L14-hd-test.sigmf-data 0` reads the data file as it is, though it finds nothing to decode. Nothing in it transmits: its last block is a File Sink.
::::

::::{frame} A Sideband Has a Flat Top and Sharp Edges
:::{present}
<img src="../../viz/img/L14-shelf.png"
     alt="The finder's spectrum on the test file, labeled Simulated, zoomed in on the upper sideband: a flat shelf near minus 58 dB that rises straight up from a floor near minus 78 dB at about 100.43 MHz and falls straight down at about 100.50 MHz"
     style="max-width: min(600px, 100%); max-height: 56vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Drag a box across a band to zoom in on it. Right-click to zoom out.
:::
:::{step} The top is flat because every subcarrier carries the same power.
:::
:::{step} The edges are sharp because the subcarriers stop at 356 and 546.
$$\begin{aligned}100.3\ \text{MHz} + 129.4\ \text{kHz} &= 100.4294\ \text{MHz}\\ 100.3\ \text{MHz} + 198.4\ \text{kHz} &= 100.4984\ \text{MHz}\end{aligned}$$
:::
:::{takeaway}
On a live band, look for two straight, flat bands about 130 to 200 kHz either side of a station.
:::

<img src="../../viz/img/L14-hd-find.png"
     alt="The L14 sideband finder window labeled Simulated: L14 test file: controls for Center, Pluto RX gain, and Inner subcarrier at 356; the number sink reads minus 23.04 dBc for the upper sideband, minus 23.06 dBc for the lower, and 0.02 dB for upper minus lower; the frequency sink shows the host at 100.3 MHz peaking near minus 33 dB, flat shelves near minus 58 dB on both sides, a floor near minus 80 dB, and the analog neighbor at 99.9 MHz; the waterfall shows the shelves as two straight bands of constant width beside the host"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">

On the frequency sink, the shelves begin 129.4 kHz from the station, at 100.1706 and 100.4294 MHz, and end at 100.1016 and 100.4984 MHz. Their tops are flat because every subcarrier carries the same power, and their edges are sharp because the subcarriers stop at 356 and 546. The FM host is rounded, and on the waterfall its width changes with the audio, while the shelves stay the same width all the time. That difference is how we recognize HD Radio on a live band: look for two straight, flat bands about 130 to 200 kHz either side of a station.

The shelves sit about 25 dB under the top of the host on the display, but the meters, not the display heights, give the power ratio between the bands: the display shows the power in each 363.4 Hz bin, while each meter adds up every bin across its band.

:::{depth}
<img src="../../viz/img/L14-grc-find.png"
     alt="GNU Radio Companion with L14-hd-find.grc open: a File Source of bytes, a Throttle, UChar To Float, Add Const minus 127.5, Multiply Const 1/128, Deinterleave, and Float To Complex, and a disabled PlutoSDR Source, both feeding a frequency sink, a waterfall sink, and three Frequency Xlating FFT Filters for the host and the two sidebands, each followed by Complex to Mag squared, a Moving Average, Keep 1 in N, and Log10, with three Subtract blocks feeding a number sink; a disabled Rational Resampler and SigMF Sink hang off the PlutoSDR Source"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto;">

`L14-hd-find.grc` plays the test file, any SigMF recording of datatype `cu8` at 1,488,375 samples per second, or the PlutoSDR live. A `cu8` file stores each sample as two unsigned bytes from 0 to 255, so the first five blocks subtract 127.5, scale by 1/128, and pair the bytes into complex samples. The PlutoSDR Source delivers complex samples directly, so it skips those blocks. To switch to the radio, select the File Source and the six blocks after it, through Float To Complex, press D to disable all seven, and enable the PlutoSDR Source; GRC will not run with both paths enabled. The **QT GUI Frequency Sink** and **Waterfall Sink** use an FFT of 4096 points, so each bin is one subcarrier wide.
:::
::::

::::{frame} A Sideband Meter Reads Power Relative to the Host
:class: figure-first

:::{present}
<img src="../../viz/img/L14-cv-meter.png"
     alt="Two rows of L14-hd-find.grc in GNU Radio Companion, one for the upper sideband and one for the host. Each row is a Frequency Xlating FFT Filter, Complex to Mag squared, Moving Average, Keep 1 in N, and Log10. A Subtract block takes the host's row from the sideband's row and feeds a QT GUI Number Sink"
     style="max-width: 1150px; max-height: 36vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Frequency Xlating FFT Filter** moves one band to 0 Hz and keeps only that band.
:::
:::{step} Complex to Mag^2 gives each sample's power, and Moving Average averages it for 0.2 s.
:::
:::{step} Log10 converts the average to dB.
:::
:::{step} Subtract takes the host's reading from the sideband's, which gives **dBc**: dB relative to the host.
:::
:::{takeaway}
On the test file the two sidebands read $-23.04$ and $-23.06$ dBc, the level the transmitter set.
:::

<img src="../../viz/img/L14-hd-meters.png"
     alt="The controls and number sink of the L14 sideband finder, labeled Simulated: L14 test file: Center 100.3, Pluto RX gain 30, Inner subcarrier 356; Upper sideband minus 23.04 dBc, Lower sideband minus 23.06 dBc, and Upper minus lower 0.02 dB, each with a bar on a scale from minus 40 to 0"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">

A band-power meter is a row of blocks we have used before. A **Frequency Xlating FFT Filter** moves the band's center to 0 Hz and keeps only the band, $\pm 100$ kHz for the host and $\pm 34.7$ kHz around $\pm 163.9$ kHz for each sideband, and decimates by 6. **Complex to Mag^2** gives each sample's power, a **Moving Average** over 0.2 s averages it, **Keep 1 in N** slows the result to 50 readings a second, and **Log10** with a factor of 10 converts each reading to dB. Subtracting the host's meter from a sideband's meter gives that sideband in dBc, and a third Subtract shows the upper sideband minus the lower.

On the test file the meters read $-23.04$ and $-23.06$ dBc, the level the test transmitter sets, and the sides differ by 0.02 dB. The same flowgraph on the real station recorded in the nrsc5 project's sample file reads about $-24.3$ and $-23.8$ dBc, close to the test file. On a live station the two meters need not agree, and the lab compares them. The **Inner subcarrier** slider steps the meters' inner edge down one partition at a time, from 356 to 280, so the same meters work on an extended hybrid station: slide it down until the readings stop rising.
::::

::::{frame} Noise Raises the Floor Under the Sidebands
:class: compare

:::{step} In the test file, the shelves stand about 20 dB above the floor. The meters read $-23.0$ dBc.
<img src="../../viz/img/L14-noise-low.png"
     alt="The finder's spectrum, labeled Simulated, at noise_amp 0.03: the floor is near minus 80 dB and the shelves are near minus 58 dB"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} With `noise_amp` raised from 0.03 to 0.15, the floor rises 14 dB. The meters read $-22.2$ and $-22.3$ dBc.
<img src="../../viz/img/L14-noise-high.png"
     alt="The same spectrum, labeled Simulated, at noise_amp 0.15: the floor is near minus 66 dB, and the shelves stand only about 8 dB above it"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
A meter adds the noise in its band to the sideband, so it reads high. Trust it only while the shelves stand well above the floor.
:::

To watch noise at work, open `L14-hd-test-tx.grc`, change the Variable `noise_amp` from 0.03 to 0.15, run it to write a new test file, and run the finder on it. The second spectrum is that run, and the figure below is its whole window. The floor rises by about 14 dB, the host still stands far above it, and the shelves, which are much weaker, now stand only a few dB above the floor. The meters read about 0.8 dB higher than before, because each one measures all the power in its band and the noise in the band adds to the sideband's. On a live station the same thing happens as the signal weakens, so a meter reading is trustworthy only while the shelves stand well above the floor.

<img src="../../viz/img/L14-hd-noise.png"
     alt="The L14 sideband finder labeled Simulated: test file, noise_amp 0.15: the floor has risen from about minus 80 to minus 66 dB, the shelves stand only about 8 dB above it, and the meters read minus 22.24 and minus 22.27 dBc instead of minus 23"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">
::::

::::{frame} The Receiver Turns the Sidebands Back into QPSK Points
:class: figure-first

:::{present}
<img src="../../viz/img/L14-cv-demod.png"
     alt="The receiver in L14-hd-demod.grc in GNU Radio Companion: an FFT Filter, NRSC-5 Symbol Sync, a forward FFT of 4096 points, and NRSC-5 Subcarriers, which feeds a vector sink of scores and three constellation sinks; two number sinks show the tuning error"
     style="max-width: 1150px; max-height: 40vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A band-pass filter keeps only the sidebands.
:::
:::{step} **NRSC-5 Symbol Sync** finds where each symbol starts and cuts it out.
:::
:::{step} A forward FFT gives one point for each subcarrier.
:::
:::{step} **NRSC-5 Subcarriers** finds the references and uses them to correct the data.
:::
:::{takeaway}
We run it on a real station: 17 s of KUT 90.5 in Austin, the sample capture from the nrsc5 project.
:::

The figure shows the receiver's own blocks, moved closer together. The whole flowgraph, with the recording and the blocks that plot the cyclic prefix match:

<img src="../../viz/img/L14-grc-demod.png"
     alt="GNU Radio Companion with L14-hd-demod.grc open: the File Source, the Throttle, and the five blocks that turn unsigned bytes into complex samples, or a disabled PlutoSDR Source, and a Noise Source, into an Add; an FFT Filter that keeps the sidebands; a QT GUI Frequency Sink; a Delay of fft_len, Multiply Conjugate, Moving Average of cp_len, Stream to Vector, a second Moving Average, and Complex to Mag into a QT GUI Vector Sink; and NRSC-5 Symbol Sync, an FFT, and NRSC-5 Subcarriers into a vector sink, three constellation sinks, and two number sinks"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto;">

`L14-hd-demod.grc` runs the receiver's first steps on a real station, one plot per step. Its default recording is the sample capture that ships with the nrsc5 project: 17 s of KUT 90.5 in Austin, in the same `cu8` format at 1,488,375 samples per second as the lesson's test file. The Downloads frame has it and a SigMF meta file for it: unpack `sample.xz`, rename the result `L14-kut.sigmf-data` beside `L14-kut.sigmf-meta`, and run. The same five blocks as the finder's turn the bytes into complex samples, and the PlutoSDR path is there to run it live.

Most of the chain uses stock blocks, and three of them are new. **Multiply Conjugate** multiplies its first input by the complex conjugate of its second, **Stream to Vector** groups a stream into vectors of a set length, and **QT GUI Number Sink** shows a value as a number and a bar. Two steps have no stock block, so they are **Embedded Python Blocks**, Lesson 11's tool for a block one flowgraph needs: **NRSC-5 Symbol Sync** cuts out each symbol, and **NRSC-5 Subcarriers** reads the subcarriers after the FFT. Double-click either one to read its code. The next four frames take the plots in order.
::::

::::{frame} The Cyclic Prefix Marks Where Each Symbol Starts
:class: compare

:::{step} We multiply each sample by the conjugate of the one 4096 samples later. At the <span class="q2">prefix</span>, <span class="q1">the two are copies</span>.
<img src="../../viz/img/L14-prefix.svg"
     alt="Two rows of OFDM symbols, drawn to scale: the stream, with each symbol's 224-sample prefix in dark teal and its source, the symbol's last 224 samples, in light teal; and the same stream 4096 samples later. A purple box over both rows marks where the prefix lines up with its source"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We add up 224 products at a time. Copies add and the others cancel, so the sum peaks where a symbol starts.
<img src="../../viz/img/L14-match.png"
     alt="The cyclic prefix match on the KUT capture against the sample within one 4320-sample symbol: one tall peak near sample 450 and low ripple everywhere else"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Without the band-pass filter, the host's products are far larger, and the tallest peak falls in the wrong place.
<img src="../../viz/img/L14-match-nofilter.png"
     alt="The same match with the band-pass filter off: a jagged trace about a hundred times larger, with its tallest peak near sample 1800"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The peak gives the receiver its symbol timing. The host has no prefix, so we filter it out first.
:::

In `L14-hd-demod.grc`, these plots come from the filter and from the row of blocks that starts at Delay. The same run also shows the tuning error:

<img src="../../viz/img/L14-demod-symbols.png"
     alt="Plots from L14-hd-demod.grc on the KUT capture: on the left, the spectrum of the recording in blue with the host at the center and a shelf on each side, and the band-pass output in red with only the two shelves left; on the right, the cyclic prefix match against the sample within one 4320-sample symbol, with one tall peak near sample 450 and low ripple everywhere else; below, a number sink reading a tuning error within a subcarrier of about 96 Hz"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto;">

The cyclic prefix is a copy of the last 224 samples of each symbol, placed 4096 samples earlier. A **Delay** of `fft_len` and a **Multiply Conjugate** multiply each sample by the conjugate of the sample 4096 later, and a **Moving Average** of `cp_len` adds up 224 of those products. Over the prefix the two samples are copies, the products all point the same way, and the sum grows; everywhere else they point in random directions and cancel. One symbol's match is noisy, so **Stream to Vector** cuts the stream into 4320-sample pieces and a second Moving Average averages 16 of them, which leaves one clear peak where each symbol starts.

The band-pass filter in front is necessary because the analog host carries most of the power and has no prefix, so without the filter its products are far larger than the peak. The plot shows only the size of the match. Its angle at the peak is the phase that the radio's tuning error adds over 4096 samples, so it measures that error to within half a subcarrier, $\pm 181.7$ Hz. NRSC-5 Symbol Sync does the same matching in Python, reads that angle, and shows the tuning error on the **Tuning error within a subcarrier** readout; on the KUT capture it reads between about 90 and 100 Hz. NRSC-5 fades each symbol in and out over 224 samples, so instead of dropping the prefix, the block fades it the same way again and adds the symbol's last 224 samples onto its first 224, which rebuilds one full-strength symbol of 4096 samples for the FFT.

The Delay lines each sample up with the one 4096 samples later. Only over the prefix are the two rows copies of each other, so only there do the 224 products add up, and the match peaks once per symbol. The first figure draws it.

The third plot is the same match with the band-pass filter's taps set to `[1.0]`, which passes everything: the host's products swamp the prefix, and the tallest peak falls in the wrong place.
::::

::::{frame} The References Show Up as 22 Spikes
:class: figure-first

:::{present}
<img src="../../viz/img/L14-demod-refs.png"
     alt="Two plots from L14-hd-demod.grc on the KUT capture: on the left, a score against subcarrier from minus 600 to 600, near zero except 11 tall, evenly spaced spikes on each side between 356 and 546; on the right, the reference subcarrier points in two clusters, a large one at plus 1 and a smaller one at minus 1"
     style="max-width: 1150px; max-height: 33vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We multiply each subcarrier by the conjugate of its own value one symbol earlier.
:::
:::{step} The channel's phase $\theta$ is nearly the same in both symbols, so it cancels. A reference lands on $+1$ or $-1$.
$$(\pm e^{j\theta})(\pm e^{j\theta})^{*} = \pm 1$$
:::
:::{step} A data subcarrier carries a new QPSK point every symbol, so its product falls at a random angle, and its score stays near 0.
:::
:::{takeaway}
The 22 spikes are the references: 11 on each side, one at every 19th subcarrier from 356 to 546.
:::

The references carry BPSK with the same differential coding as Lesson 7's RDS, so the receiver needs only the change from one symbol to the next. NRSC-5 Subcarriers multiplies each FFT output by the conjugate of the same subcarrier one symbol earlier. The channel rotates a subcarrier by nearly the same phase in both symbols, so that phase cancels, and a reference subcarrier lands on $+1$ or $-1$. A data subcarrier carries a new QPSK point every symbol, so its product falls at a random angle. NRSC-5 Subcarriers averages how close each product stays to the real axis, and the **score** plot shows that average for subcarriers $-600$ to $600$: 22 spikes stand out, 11 on each side, at every 19th subcarrier from 356 to 546. The constellation shows the references' points. Most sit at $+1$, because the references carry slowly changing control data from the transmitter, so most of their bits repeat from one symbol to the next.

A tuning error larger than half a subcarrier moves the whole spike pattern. The block searches 40 subcarriers either way for the pattern, shows the shift on the **Whole subcarriers off** readout, and corrects it, so the block still finds the references when the PlutoSDR's center sits 2.5 kHz, about 7 subcarriers, off the station. On the PlutoSDR, change Center by 0.0025 MHz and watch the readout move by about 7 while the plots stay the same.
::::

::::{frame} The References Correct the Data Subcarriers
:class: compare

:::{step} Before, the channel's phase smears the data points around a ring.
<img src="../../viz/img/L14-eq-before.png"
     alt="The data subcarriers of the KUT capture straight out of the FFT: the points smeared around a ring"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The two <span class="q1">references</span> around each partition measure the channel. A <span class="q2">line between them</span> covers the 18 data subcarriers.
<img src="../../viz/img/L14-channel.svg"
     alt="The channel's phase across one partition as a gray curve, purple dots where the references at 356 and 375 measure it, and a teal dashed line between them that stays close to the curve, with a blue dot for each data subcarrier"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} After we divide each data subcarrier by its point on that line, QPSK is left.
<img src="../../viz/img/L14-eq-after.png"
     alt="The same data subcarriers after equalization: four tight round clusters at plus and minus 0.7 in I and Q"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
This is **equalization**: undoing what the channel did, using the reference subcarriers.
:::

**Multipath**, echoes of the signal off buildings and terrain like the echo in the OFDM Explorer, and the leftover timing error change the channel's gain and phase from one subcarrier to the next, but slowly. The first plot shows the data subcarriers straight out of the FFT, smeared around a ring by that phase. The two references at the edges of each partition measure the channel well for the 18 data subcarriers between them, as the middle figure shows. The receiver knows each reference's value only up to its sign, because its BPSK bit is unknown, so NRSC-5 Subcarriers squares the two measurements, which removes the sign, interpolates between them across the partition, and takes the square root. It divides each data subcarrier by the result and rotates it by 45°, because dividing by a reference on the real axis leaves the data points on the axes, while NRSC-5's QPSK points sit at 45°. That is **equalization**: undoing what the channel did, using the reference subcarriers. Each symbol puts 360 points on the last plot, 180 from each sideband, and on the KUT capture they form four tight clusters.
::::

::::{frame} More Noise Spreads the Clusters Until They Merge
:class: compare

:::{step} With no added noise, the four clusters are tight.
<img src="../../viz/img/L14-qpsk-0.png"
     alt="Equalized QPSK on the KUT capture at Added noise 0: four tight clusters"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 0.015 the clusters nearly touch, and the reference spikes have shrunk.
<img src="../../viz/img/L14-qpsk-015.png"
     alt="The same at Added noise 0.015: four wide clouds that nearly touch"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Near 0.025 they run together into one cloud.
<img src="../../viz/img/L14-qpsk-025.png"
     alt="The same at Added noise 0.025: one round cloud with no clusters left"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The station still plays at 0.035 and falls silent by 0.05. An **error-correcting code** lets the decoder fix bits that the noise turned wrong.
:::

The **Added noise** slider adds a Noise Source to the recording, as a weaker station would. Move it up and watch the plots: the spikes shrink toward the floor, and the four clusters grow until they run together near 0.025. `L14-hd-rx.grc` has the same slider, and its decoder keeps playing past that point: on this recording it plays at 0.035 and is silent by 0.05. The decoder can do that because NRSC-5 adds an **error-correcting code** before the bits go on the subcarriers: extra bits, computed from the data, that let the decoder find and fix the bits that the noise turned wrong.
::::

::::{frame} gr-hdradio Plays the Station
:::{present}
<img src="../../viz/img/L14-cv-rx.png"
     alt="The end of L14-hd-rx.grc in GNU Radio Companion: an HD Radio Receiver block with one input, eight audio outputs, and message ports; two Selectors that pass one program's left and right audio to an Audio Sink; station and id3 to a Message Debug; and files to an HD File Sink"
     style="max-width: min(600px, 100%); max-height: 58vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **HD Radio Receiver** takes the recording or the PlutoSDR at 1,488,375 samples per second.
:::
:::{step} It outputs left and right audio for four programs. The **Program** buttons pick HD1, HD2, HD3, or HD4.
:::
:::{step} Message Debug prints the station and the song.
:::
:::{step} HD File Sink saves files the station sends, such as album art.
:::
:::{takeaway}
The block undoes the error-correcting code and decompresses the audio. It takes about 5 s to lock.
:::

The figure shows the receiver and what follows it, moved closer together. The whole flowgraph:

<img src="../../viz/img/L14-grc-rx.png"
     alt="GNU Radio Companion with L14-hd-rx.grc open: the File Source, the Throttle, and the five blocks that turn unsigned bytes into complex samples, or a disabled PlutoSDR Source, with a Noise Source into an Add, then into an HD Radio Receiver block with eight audio outputs and the message ports status, station, services, id3, files, data, and hdc; two Selectors controlled by a Program chooser pick one program's left and right audio for an Audio Sink at 44.1 kHz; station and id3 go to a Message Debug, and files go to an HD File Sink writing to hd_files"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto;">

After equalization, the receiver still has to undo the error-correcting code, undo the **interleaving** that spread each block of bits across many symbols and subcarriers so a burst of noise damages only a few bits of each, and decompress the audio. **gr-hdradio** is an out-of-tree (OOT) module, the kind Lesson 11 built: GNU Radio blocks that call the nrsc5 project's decoder library. Open `L14-hd-rx.grc` in the folder with the KUT capture and run it. The receiver takes about 5 s to lock; then HD1 plays, and the console prints the station's name, its slogan, and the program's title through a **Message Debug** block:

```
((event . station_name) (name . KUT ))
((event . station_slogan) (slogan . The University of Texas at Austin))
((event . id3) ... (title . You're Listening to Q with Jian Ghomeshi) (program . 0))
```

The receiver decodes all four programs at once, and the two **Selector** blocks, each of which passes one of its inputs to its output, send the program the Program buttons pick to the Audio Sink. KUT's capture carries HD1 and HD2. The receiver's **files** port sends each file the station transmits, such as album art and logos, to the **HD File Sink**, which saves them in the `hd_files` folder; the KUT capture carries none, but most live stations send album art. To decode a live station, disable the File Source and the six blocks after it, enable the PlutoSDR Source, and type the station's frequency into Center.
::::

::::{frame} Setting Up gr-hdradio
:class: read-only

gr-hdradio is not part of radioconda, and neither is nrsc5, which it needs. Install both once, from the radioconda prompt, following the gr-hdradio README:

1. Download gr-hdradio from <a href="https://github.com/livethisdream/gr-hdradio" target="_blank" rel="noopener">github.com/livethisdream/gr-hdradio</a> and open a radioconda prompt in its folder.
2. **Linux or macOS:** install the build tools the README lists with `conda install`, then run `scripts/install_nrsc5.sh`, which builds nrsc5 into radioconda.
3. **Windows:** download the `nrsc5-win64` build from the repository's Actions page and copy `libnrsc5.dll` where the README says.
4. Install the blocks with `cmake -S . -B build` and `cmake --install build`, using the install prefix the README gives for your system, and restart GRC.

The blocks appear under **[HD Radio]** in GRC's block list. If GRC reports that it cannot find libnrsc5, nrsc5 is not installed where Python looks for it; the README lists the places it searches.
::::

::::{frame} Switch the Same Flowgraphs to the PlutoSDR
:::{present}
<img src="../../viz/img/L14-cv-switch.png"
     alt="The start of L14-hd-find.grc in GNU Radio Companion: a File Source, Throttle, UChar To Float, Add Const, Multiply Const, Deinterleave, and Float To Complex into a QT GUI Frequency Sink, and a disabled PlutoSDR Source, in gray, connected to the same sink"
     style="max-width: min(600px, 100%); max-height: 56vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Select the File Source and the six blocks after it, and press D to disable them.
:::
:::{step} Select the PlutoSDR Source and press E to enable it. Then type the station's frequency into **Center**.
:::
:::{step} Start the gain at 30 dB. Lower it if the floor rises or copies of strong stations appear.
:::
:::{takeaway}
The Pluto runs at 1,488,375 samples per second, centered on the station. Receiving is unrestricted, and nothing here transmits.
:::

To work live, disable the File Source and the six blocks after it, enable the PlutoSDR Source, and type the station's frequency into Center; `L14-hd-find.grc`, `L14-hd-demod.grc`, and `L14-hd-rx.grc` all switch the same way. At 1.5 MS/s the Pluto streams continuously, well under the 4 MS/s that Lesson 4 gives for its USB 2.0 link. Centering on the station puts the Pluto's DC correction on the host, where it does not touch the sidebands or the meters.

The finder sets the Pluto's gain by hand, from the Pluto RX gain slider, rather than with its automatic gain, so a reading at a given gain means the same thing every time. Start near 30 dB, and lower it if the floor rises or copies of strong stations appear, because the sidebands are far weaker than the host and an overloaded receiver hides them under its own distortion. Not every station carries HD Radio, so check the station list at hdradio.com, and then type its frequency into the finder.

On a weak station the meters read high, as "Noise Raises the Floor Under the Sidebands" showed. As in Lesson 7, receiving is unrestricted and transmitting is not; nothing in this lesson transmits.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L14-hd-test-tx.grc" download>L14-hd-test-tx.grc</a>: writes `L14-hd-test.sigmf-data` and `.sigmf-meta`, 4 s (11.9 MB) of a simulated hybrid station at 100.3 MHz, with an analog-only neighbor 400 kHz below. Run it once; it stops on its own.
- <a class="doc-link" href="../../grc/L14-hd-find.grc" download>L14-hd-find.grc</a>: the spectrum, waterfall, and sideband power meters, playing the test file, or any SigMF recording of datatype `cu8` at 1,488,375 samples per second, or the PlutoSDR live. Its disabled Rational Resampler and SigMF Sink record the Pluto at half rate for the lab's optional nrsc5 part.
- <a class="doc-link" href="../../grc/L14-hd-demod.grc" download>L14-hd-demod.grc</a>: the sidebands, the cyclic prefix match, the reference subcarriers, and the equalized QPSK, from the KUT capture or the PlutoSDR live, with an Added noise slider.
- <a class="doc-link" href="../../grc/L14-hd-rx.grc" download>L14-hd-rx.grc</a>: plays HD1 to HD4 with gr-hdradio, prints the station and song, and saves album art to `hd_files`, from the KUT capture or the PlutoSDR live. It needs gr-hdradio and nrsc5; see Setting Up gr-hdradio.
- <a class="doc-link" href="https://github.com/theori-io/nrsc5/raw/master/support/sample.xz" download>sample.xz</a> and <a class="doc-link" href="../../grc/L14-kut.sigmf-meta" download>L14-kut.sigmf-meta</a>: nrsc5's capture of KUT 90.5, 23 MB, and its SigMF meta file. Unpack `sample.xz` with `xz -d` or 7-Zip and rename the 50 MB result `L14-kut.sigmf-data`, beside the meta file.

Put the flowgraphs and the KUT pair in one folder and run the test transmitter first; GRC runs a flowgraph from its own folder, so the finder finds the test file there, and the demodulator and the receiver find `L14-kut.sigmf-data`.

**What this lesson follows.** The topics and their order come from the slides. The hands-on steps follow the pages those slides link and the documentation of the tools:

- <a class="doc-link" href="../../legacy/L24-hd-radio.pdf" target="_blank" rel="noopener">HD Radio slides (PDF)</a>
- <a href="https://wiki.gnuradio.org/index.php/Basic_OFDM_Tutorial" target="_blank" rel="noopener">GNU Radio wiki, Basic OFDM Tutorial</a>: the OFDM Carrier Allocator, FFT, and OFDM Cyclic Prefixer of the test transmitter. The other blocks are in the <a href="https://wiki.gnuradio.org/index.php/Tutorials" target="_blank" rel="noopener">GNU Radio tutorials</a>, and each block's wiki page has the same name as the block.
- <a href="https://github.com/livethisdream/gr-hdradio" target="_blank" rel="noopener">gr-hdradio and its README</a>: the HD Radio Receiver, HD Radio Decoder, and HD File Sink blocks, and how to install them and nrsc5.
- <a href="https://github.com/theori-io/nrsc5" target="_blank" rel="noopener">nrsc5</a>, the decoder library under gr-hdradio and the source of the KUT sample capture, and <a href="https://github.com/markjfine/nrsc5-dui" target="_blank" rel="noopener">NRSC5-DUI</a>, the graphical front end the slides list.
- <a href="https://pysdr.org/content/rds.html" target="_blank" rel="noopener">PySDR, RDS</a>, the slides' activity for decoding RBDS in Python, and <a href="https://github.com/bastibl/gr-rds" target="_blank" rel="noopener">gr-rds</a>, the RDS blocks of Lesson 7.
- <a href="https://hdradio.com/stations/" target="_blank" rel="noopener">hdradio.com station list</a>, to find local HD Radio stations.
- <a class="doc-link" href="../../legacy/refs/nrsc-1011s_hd-radio.pdf" target="_blank" rel="noopener">NRSC-5 Layer 1 FM specification, SY_IDD_1011s (PDF)</a>: Section 3.5 and Table 5-1 give the spacing and subcarriers.
- For more practice, the slides point to the GRCon 2023 CTF challenge "Not Really Superior Clatter-V", built on an HD Radio signal.
::::

::::{frame} Summary
:class: read-only

HD Radio adds two OFDM sidebands, about 23 dB below the host, 129.4 to 198.4 kHz from its center. The prefix marks each symbol, the receiver equalizes the QPSK data against the references, and gr-hdradio decodes the audio.

| Part | What to know | In GNU Radio |
| :-- | :-- | :-- |
| Modes | hybrid, extended hybrid, all digital | the shelves on the finder's waterfall |
| Host | analog FM, about ±130 kHz, with mono, pilot, stereo, RBDS | Lesson 7's receiver and gr-rds |
| Sidebands | ±129.4 to ±198.4 kHz, subcarriers 356 to 546 | the meter's `inner` and `outer` |
| Subcarriers | 363.4 Hz apart, partitions of 18 data and 1 reference | `fft_len` = 4096 at 1,488,375 S/s |
| Cyclic prefix | a copy of each symbol's end | `cp_len` = 224 |
| Symbol timing | the prefix matches its copy `fft_len` samples later | Delay, Multiply Conjugate, Moving Average |
| References | differential BPSK on every 19th subcarrier, 22 in all | NRSC-5 Subcarriers' score and BPSK plots |
| Data | QPSK, which the receiver equalizes against the references | NRSC-5 Subcarriers' before and after plots |
| Decoder | audio, station, song, and album art | gr-hdradio's HD Radio Receiver and HD File Sink |
::::

::::{frame} Preparing for the Lab
:class: read-only doc-links

Part 1 of the L14 Lab packet, the Pre-Lab, prepares you for the lab. Do it before the lab period and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L14_HDRadio_blank.pdf" target="_blank" rel="noopener">L14 Lab packet (PDF)</a>
::::

::::{frame} Assignment: Demodulate One Subcarrier
:::{present}
<img src="../../viz/img/L14-one-column.svg"
     alt="Five rows of boxes, one row for each symbol's FFT. The same box in every row, item 2048 plus k, is purple, and teal arrows join each purple box to the one in the row before it"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Open <a href="../../grc/L14-hd-demod.grc" download>L14-hd-demod.grc</a>. Its FFT block gives 4096 points for every symbol, one for each subcarrier.
:::
:::{step} Keep <span class="q1">one subcarrier's point</span> from each symbol, and throw the rest away.
:::
:::{step} Compare each point with <span class="q2">the one before it</span>, as the class did with the references.
:::
:::{step} Plot the result for a reference subcarrier, then for a data subcarrier beside it.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your two plots.
:::

This assignment pulls one subcarrier out of the station we demodulated in class, with a slider and five stock blocks. It needs only your laptop and the KUT capture from class, `L14-kut.sigmf-data`, in the same folder as the flowgraph.

1. **Open the flowgraph.** Open `L14-hd-demod.grc` and use File, Save As to make your own copy in the same folder. Run it once to see the class plots, then stop it. Leave the blocks that are already there as they are.
2. **Add a slider.** Add a QT GUI Range with the ID `subcarrier`, Label Subcarrier, Type int, Start $-546$, Stop 546, Step 1, and GUI Hint `4, 0, 1, 1`. Set its Default Value to a reference subcarrier. "Each Sideband Is 191 Narrow Subcarriers" tells you which numbers those are.
3. **Add the five blocks** and set them like this. Leave everything else at its default.

   | Block | Settings | What it does |
   | :-- | :-- | :-- |
   | Vector to Stream | IO Type complex, Num Items `fft_len` | sends out the 4096 points one after another |
   | Keep M in N | Type complex, M `1`, N `fft_len`, initial offset `2048 + subcarrier` | keeps one point from each symbol |
   | Delay | Type complex, Delay `1` | holds each point back by one symbol |
   | Multiply Conjugate | ID `compare` | multiplies each point by the conjugate of the one before it |
   | QT GUI Constellation Sink | Number of Points 256, Autoscale Yes, GUI Hint `4, 1, 1, 1` | plots the products |

   The offset is `2048 + subcarrier` because the FFT puts subcarrier 0 in the middle of its 4096 points, at item 2048, counting from 0.
4. **Connect them.** Connect the output of the FFT block to Vector to Stream, and leave its connection to NRSC-5 Subcarriers in place. Connect Vector to Stream to Keep M in N. Connect Keep M in N to the top input of Multiply Conjugate and to the Delay, and connect the Delay to the bottom input. Connect Multiply Conjugate to your Constellation Sink. Every arrow should be black.
5. **Run it.** Your slider and your plot are in a row of their own under the class plots, so scroll down if you do not see them. Wait about 10 s for the plot to settle. If **Whole subcarriers off** reads anything but 0, add that number to every subcarrier number you use.
6. **Compare two subcarriers.** Move the slider to the data subcarrier beside your reference, wait for the old points to leave the plot, and compare the two. Keep a screenshot of each for the questions. Then save the flowgraph.

The autograder finds `subcarrier`, `compare`, and `iq_file` by name, so type the first two exactly as shown and keep the third.

The assignment is two submissions on Gradescope:

1. **Build** (30 points). Upload the `.grc` file, not the recording. An autograder compiles it, runs it on a station of its own, moves your slider, and tells you what it measured. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, with your screenshots, and include a documentation statement that covers both submissions.
   - Suppose nobody told you which subcarriers are the references. What would you look for on your plot to tell a reference from a data subcarrier, and why do the two look different? Then describe something that could fool you, and how you would check.
   - Connect your Constellation Sink to the output of Keep M in N instead, and look again. What changed, and what causes it? The class receiver does not use your method on the data subcarriers; it divides them by the references. What does it learn that way that your plot doesn't explain?

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The L14 Lab builds a sideband meter, identifies a station's mode, and measures a live station.
- Lesson 15 recovers the carrier phase and symbol timing of a single mPSK carrier.
:::

Today we found the HD Radio sidebands beside an FM station, measured their power with meters built from familiar blocks, built an OFDM signal from GNU Radio's own blocks, demodulated a real station to QPSK, and played it with gr-hdradio. The L14 Lab is the hands-on version: build the sideband meter yourself, use it on a capture whose configuration you do not know, and measure a live station on the PlutoSDR, with an optional decode in its last part.

Today the cyclic prefix gave us each symbol's timing and the reference subcarriers gave us each subcarrier's phase. A single mPSK carrier has neither, so Lesson 15 recovers its carrier phase and symbol timing from the signal itself, in GNU Radio.
::::
