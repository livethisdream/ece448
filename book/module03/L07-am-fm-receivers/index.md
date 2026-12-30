---
frame_view: true
---

# L7 - AM and FM Receivers

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">AM and FM Receivers</h1>

<div class="title-rule"></div>

Today we build FM and AM receivers and compare the two in noise.

Module 3: Analog Modulation · Lesson 7

<div class="title-hero"><img src="../../viz/img/L07-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '3'; counter-reset: lo 2">
  <li>I can implement an FM receiver in GNU Radio, demodulate a live broadcast FM signal, and decode its RDS data.</li>
  <li>I can explain and demonstrate the trade-off between bandwidth and noise performance for AM vs. FM.</li>
</ol>
::::

::::{frame} Get Audio from One Station
:class: figure-first

:::{present}
<img src="../../viz/img/L07-fm-band.png"
     alt="A frequency sink labeled Simulated: L7 test file, showing 2.4 MHz of the FM band centered on 100.0 MHz, with a wide station at 100.3 MHz and a weaker, flat-topped station at 99.5 MHz above a noise floor near minus 70 dB"
     style="max-width: 1000px; max-height: 40vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The recording is 2.4 million complex samples per second around 100.0 MHz.
:::
:::{step} It holds two FM stations, one at 100.3 MHz and a weaker one at 99.5 MHz.
:::
:::{step} We turn one of them into audio and read its name from its RDS data.
:::
:::{takeaway}
The same flowgraph then receives a live station. After that we build an AM receiver and compare AM and FM in the same noise.
:::

In Assignment 5B you recorded a few seconds of the FM band to `fm_capture.sigmf-data`, with its sample rate and center frequency in `fm_capture.sigmf-meta`. The figure is a recording of the same kind: 2.4 million complex samples per second around 100.0 MHz, holding a station at 100.3 MHz and a weaker one at 99.5 MHz. It came from a GNU Radio flowgraph rather than an antenna, so the figure carries a "Simulated" label. The station at 100.3 MHz carries a two-tone message, the L6 message of 1 kHz and 2.5 kHz, and its name, "ECE 448", in RDS data.

By the end of the lesson we will turn that file into audio, read the station's name out of it, and then point the same flowgraph at the live band. We will also build an AM receiver for the aircraft band and compare AM and FM in the same noise.

:::{depth}
<img src="../../viz/img/L07-grc-fm-test-tx.png"
     alt="GNU Radio Companion with L07-fm-test-tx.grc open: two tones, pre-emphasis, and a level for station A's audio; an RDS Encoder, Differential Encoder, Map, Unpack K Bits, Chunks to Symbols, root raised cosine filter, resampler, and a 57 kHz Signal Source for RDS; an Add forming the multiplex, a resampler, a Frequency Mod, and a 300 kHz shift; a second station with a different test tone shifted to minus 500 kHz; a Noise Source; and an Add, Head, and File Sink"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

The test file comes from `L07-fm-test-tx.grc`. It builds each station the way a broadcaster does, with pre-emphasis, an RDS encoder from gr-rds, and levels set for 75 kHz of deviation, about 71 kHz at the peaks of this audio, then adds noise and records 4 s of samples as SigMF: 76.8 MB of samples in `L07-fm-test.sigmf-data`, and the sample rate and center frequency in `L07-fm-test.sigmf-meta`. Nothing in it transmits: its last block is a SigMF Sink, which writes a file. `L07-am-test-tx.grc` does the same for the AM receiver, with one station at 126.2 MHz. Run both once before class, in the folder that holds the receivers.
:::
::::

::::{frame} FM Moves the Frequency
:::{present}
<img src="../../viz/img/L07-fm-wave.svg"
     alt="Three traces against time. The message x of t. The carrier's frequency, the same shape as the message, swinging between f c minus delta f and f c plus delta f, with delta f in purple. The FM signal, whose height never changes and whose cycles crowd together where the message is high and spread apart where it is low"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Frequency modulation** (FM) leaves the carrier's height alone and moves its frequency.
:::
:::{step} The message $x(t)$ stays between $-1$ and 1, and it sets the frequency at each instant.
$$f(t) = f_c + \class{q1}{\Delta f}\ x(t)$$
:::
:::{step} The **peak deviation** $\class{q1}{\Delta f}$ is the farthest the carrier moves. Broadcast FM sets it to 75 kHz.
:::
:::{takeaway}
A receiver that measures the frequency at each instant gets the message back.
:::

**Frequency modulation** (FM) leaves the carrier's amplitude alone and moves its frequency instead. The instantaneous frequency is

$$f(t) = f_c + \Delta f\ x(t)$$

where the message $x(t)$ stays between $-1$ and 1, and the **peak deviation** $\Delta f$ is the farthest the carrier ever moves. The figure slows the carrier down so that we can see its cycles; the message shape on its first two traces is the same because $f(t)$ is the message, scaled by $\Delta f$ and moved up to $f_c$. Broadcast FM sets $\Delta f$ = 75 kHz and carries audio up to $W$ = 15 kHz, which makes it **wideband FM** (WBFM). Two-way radios use narrowband FM, with $\Delta f$ near 2.5 or 5 kHz. The ratio of the deviation to the message frequency $f_m$ is the **modulation index**:

$$\beta = \frac{\Delta f}{f_m}$$

For broadcast FM at its top audio frequency it is 75/15 = 5.
::::

::::{frame} FM Is About 180 kHz Wide
:::{present}
<img src="../../viz/img/L07-carson.svg"
     alt="One FM station on a frequency axis measured from its carrier. Delta f, 75 kHz on each side, is in purple, and W, another 15 kHz on each side, is in teal, for 180 kHz in all. The next stations sit 200 kHz above and below with a small gap between. Below, an AM station with the same audio is 30 kHz wide"
     style="max-width: 580px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The carrier swings $\class{q1}{\Delta f}$ to each side. It swings at audio rates, which adds about the audio's bandwidth, $\class{q2}{W}$.
:::
:::{step} **Carson's rule** adds the two and doubles the sum.
$$\begin{aligned} B &\approx 2(\class{q1}{\Delta f} + \class{q2}{W}) \\ &= 2(\class{q1}{75} + \class{q2}{15}) = 180\ \text{kHz} \end{aligned}$$
:::
:::{step} US stations sit 200 kHz apart, from 88.1 to 107.9 MHz, so each one fits its channel.
:::
:::{takeaway}
We set the receiver's channel filter from this width. AM with the same audio needs only 30 kHz.
:::

An FM signal is a little wider than $2\Delta f$, because the frequency swings at audio rates. A rule of thumb, **Carson's rule**, puts the width at about

$$B \approx 2(\Delta f + W)$$

which is the number we need to set the receiver's channel filter. For broadcast audio that is $2(75 + 15)$ = 180 kHz, which fits the 200 kHz spacing of US FM channels, 88.1 to 107.9 MHz. An AM signal carrying the same audio would be $2W$ = 30 kHz wide.
::::

::::{frame} FM Explorer
:class: viz-frame

:::{depth}
The left panel shows the spectrum of a carrier frequency modulated by one tone, with Carson's band shaded; the right panel shows how much of the signal falls inside a band of each width. Start with the L7 flowgraph preset, the settings `L07-am-vs-fm.grc` opens with later in this lesson. Raise the deviation and watch the lines spread wider; raise the tone frequency and watch them move apart. Whatever the settings, nearly all of the signal stays inside the shaded band, which is why Carson's rule is good enough to set a channel filter.
:::

:::{present}
<iframe src="../../viz/fm-explorer.html"
        width="100%" height="407"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="FM explorer: the line spectrum of a tone-modulated FM signal against deviation and tone frequency, with Carson's bandwidth and the share of the signal inside it">
</iframe>
:::
::::

::::{frame} The FM Receiver Has Six Blocks
:class: figure-first

:::{present}
<img src="../../viz/img/L07-grc-chain.png"
     alt="The signal chain of L07-wbfm-rx.grc in GNU Radio Companion: a SigMF Source and a disabled PlutoSDR Source feed a Frequency Xlating FIR Filter with decimation 10, then a Quadrature Demod, a Decimating FIR Filter with decimation 5, an FM Deemphasis block, a Multiply Const, and an Audio Sink. Frequency sinks show the received band, the demodulated multiplex, and the audio. Above are the SDR center, Station, and filter taps blocks"
     style="max-width: 1120px; max-height: 39.5vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The SigMF Source plays the file. To receive live, we enable the gray PlutoSDR Source instead.
:::
:::{step} A channel filter picks one station, and the Quadrature Demod turns its frequency into a signal.
:::
:::{step} An audio filter, a de-emphasis filter, and a volume control feed the speaker.
:::
:::{takeaway}
The SigMF Source ignores the meta file, so we type in the sample rate and center frequency.
:::

`L07-wbfm-rx.grc` is the whole receiver in six processing blocks. The **SigMF Source** plays a recording, and the PlutoSDR Source receives live at the same 2.4 MS/s, with manual gain from the RF gain slider; GRC grays it out because we disabled it. Both feed the same channel filter, so switching from a file to the air means disabling one source and enabling the other. Neither path needs a Throttle: the Audio Sink takes exactly 48,000 samples per second, as in Lesson 6, and that paces the SigMF Source too.

The SigMF Source plays the `.sigmf-data` file and does not read the `.sigmf-meta` file beside it. We open the meta file and copy three things into the flowgraph: its datatype, `cf32_le`, which is an Output Type of complex float; its sample rate, which goes in `samp_rate`; and its center frequency, which goes in SDR center. GRC outlines the block in orange because GNU Radio 3.10 marks it deprecated.

The two QT GUI Entry blocks at the top tie the receiver to the radio. `fc_mhz` is the frequency we tune the SDR to, or the center frequency we recorded the file at, and `station_mhz` is the desired station. The next four frames describe the chain one block at a time.

:::{depth}
<img src="../../viz/img/L07-grc-wbfm-rx.png"
     alt="GNU Radio Companion with all of L07-wbfm-rx.grc open: the Options block, the samp_rate variable, the SDR center and Station entries, the RF gain and Volume sliders, the channel filter taps, and an import of math across the top, with the signal chain below"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

The slide moves the blocks of the chain closer together. This is the file as it opens, with the RF gain and Volume sliders and the Options block in view.
:::
::::

::::{frame} One Block Does Three Jobs
:class: compare

:::{step} It shifts the <span class="q1">station</span> down by 300 kHz, to 0 Hz. That is $100.3 - 100.0$ MHz.
<img src="../../viz/img/L07-chan-shift.svg"
     alt="Simulated: the spectrum of the capture after the shift, minus 1200 to 1200 kHz. The desired station, in purple, sits at 0 kHz, and the other station sits at minus 800 kHz"
     style="max-width: 420px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} A low-pass <span class="q2">filter</span> passes $\pm90$ kHz and removes the other station.
<img src="../../viz/img/L07-chan-filter.svg"
     alt="Simulated: the same spectrum after the low-pass filter, whose response is in teal. Only the desired station remains, and the noise outside the filter is gone"
     style="max-width: 420px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} It keeps every tenth sample, so 2.4 MS/s becomes 240 kS/s. The plot is now 240 kHz wide.
<img src="../../viz/img/L07-chan-decim.svg"
     alt="Simulated: the spectrum after decimation, now only minus 120 to 120 kHz wide, filled by the desired station"
     style="max-width: 420px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
The **Frequency Xlating FIR Filter** does all three. Its center frequency is `(station_mhz - fc_mhz) * 1e6`, so typing a new Station tunes the receiver.
:::

The station sits 300 kHz above the center of the capture, and everything else in the 2.4 MHz is something we do not want. The **Frequency Xlating FIR Filter** does three jobs in one block. It multiplies by a complex tone at $-300$ kHz, which moves the station to 0 Hz, the same frequency shift as Lesson 6's coherent receiver. It applies a low-pass filter, here a 105 kHz cutoff with a 30 kHz transition, which passes ±90 kHz and is 28 dB down by ±120 kHz, far enough to remove the station at 99.5 MHz. Then it keeps every tenth sample. The figures are the L7 test recording after each job.

Decimating by 10 leaves 240,000 samples per second, which show $-120$ to $+120$ kHz. That rate holds everything the filter passes, and it holds the whole demodulated signal of the next frames, which reaches 59.4 kHz. Its center frequency is the expression `(station_mhz - fc_mhz) * 1e6`, so typing 99.5 into Station tunes the other station.
::::

::::{frame} Frequency Is a Change in Angle
:::{present}
<img src="../../viz/img/L07-quad-demod.svg"
     alt="Two unit circles, each with one sample and the next at 240 thousand samples per second. At 25 kHz the next sample is 37.5 degrees ahead of the first. At 75 kHz it is 112.5 degrees ahead. The angle, delta phi, is in purple"
     style="max-width: 600px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The filtered station is Lesson 5's complex tone, and the message moves its frequency $f$.
$$e^{j2\pi ft}$$
:::
:::{step} The next sample comes $1/f_s$ later, so the phase has turned by $\class{q1}{\Delta\varphi}$.
$$\class{q1}{\Delta\varphi} = \frac{2\pi f}{f_s} \ \text{so}\ f = \frac{f_s}{2\pi}\class{q1}{\Delta\varphi}$$
:::
:::{step} The **Quadrature Demod** multiplies $\class{q1}{\Delta\varphi}$ by a gain. We choose the gain that turns 75 kHz of deviation into 1.
$$\begin{aligned} \text{gain} &= \frac{f_s}{2\pi\ \Delta f} \\ &= \frac{240}{2\pi \cdot 75} = 0.509 \end{aligned}$$
:::
:::{takeaway}
At 75 kHz the phase turns 112.5°, or 1.963 rad, and $1.963 \times 0.509 = 1$. The block ignores amplitude.
:::

After the channel filter the station is a complex signal whose phase turns faster or slower as the frequency moves. The **Quadrature Demod** block measures how far the phase turns from one sample to the next, which is the frequency at that instant.

Start with Lesson 5's complex tone, $e^{j2\pi ft}$, a point that goes around the unit circle $f$ times a second. One sample period lasts $1/f_s$, so between one sample and the next the phase turns by

$$\Delta\varphi = 2\pi f \cdot \frac{1}{f_s} = \frac{2\pi f}{f_s}$$

Solve for the frequency:

$$f = \frac{f_s}{2\pi}\ \Delta\varphi$$

The angle alone therefore gives the frequency. The message holds nearly still for the 4.2 μs between two samples at 240 kS/s, so this works even though the station's frequency keeps moving. At 25 kHz the phase turns 37.5° in one sample, and at 75 kHz it turns 112.5°, as the figure shows. A frequency below 0 Hz turns the other way and gives a negative output.

The gain scales that frequency into a convenient number. The output is the frequency divided by the peak deviation, which is the message $x(t)$:

$$\frac{f}{\Delta f} = \frac{f_s}{2\pi\ \Delta f}\ \Delta\varphi$$

The factor in front of $\Delta\varphi$ is the gain:

$$\begin{aligned}
\text{gain} &= \frac{f_s}{2\pi\ \Delta f} \\
&= \frac{240\ \text{kHz}}{2\pi \cdot 75\ \text{kHz}} = 0.509
\end{aligned}$$

Here $f_s$ is the sample rate at the block's input, after the decimation. With this gain, a carrier 75 kHz above center produces an output of exactly 1, so the output is the transmitted message at its original scale. The block ignores amplitude entirely, which is why an FM receiver needs no AGC, and why a weakening FM station keeps its volume until the noise gets strong enough to break it up, as a later frame shows.
::::

::::{frame} FM Sends More Than Audio
:class: figure-first

:::{present}
<img src="../../viz/img/L07-fm-multiplex.svg"
     alt="The FM broadcast baseband from 0 to 60 kHz: L plus R mono audio from 0 to 15 kHz in navy, a pilot line at 19 kHz in purple, the L minus R stereo signal as two sidebands from 23 to 53 kHz around a missing carrier at 38 kHz, and RDS at 57 kHz in teal"
     style="max-width: 1050px; max-height: 37vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The demodulator outputs the **multiplex**. A mono receiver keeps only L+R, 0 to 15 kHz.
:::
:::{step} Stereo adds the difference, L−R, as DSB-SC on 38 kHz, which has no carrier.
:::
:::{step} The receiver doubles the 19 kHz <span class="q1">pilot</span> to rebuild that carrier.
$$2 \times \class{q1}{19} = 38\ \text{kHz}$$
:::
:::{step} <span class="q2">RDS</span>, the station's data, rides at three times the pilot.
$$3 \times \class{q1}{19} = \class{q2}{57}\ \text{kHz}$$
:::

The demodulator does not output audio; it outputs whatever the station put on its carrier, which is several signals side by side. The mono audio, the sum of the left and right channels, fills 0 to 15 kHz, so a mono receiver works by keeping only that band. A stereo station adds the difference of the two channels as DSB-SC on 38 kHz, the signal of Lesson 6 that needs carrier recovery, and sends a 19 kHz **pilot** so receivers can rebuild the 38 kHz carrier by doubling it. Above that, at 57 kHz, three times the pilot, sits **RDS**.

A stereo receiver adds and subtracts the two signals. The sum of $L+R$ and $L-R$ is $2L$, the left channel, and their difference is $2R$, the right one. Sending $L+R$ at the bottom lets a mono receiver play a stereo station without knowing about the rest.

:::{depth}
<img src="../../viz/img/L07-mpx.png"
     alt="A frequency sink labeled Simulated: L7 test file, showing the demodulated multiplex from 0 to 120 kHz: lines at 1 and 2.5 kHz, a noise floor that rises from minus 100 dB at 5 kHz to minus 80 dB at 60 kHz, and the RDS signal as two humps at 56 and 58 kHz"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

The frequency sink above is the multiplex of the test station. It has the two message tones and RDS, and no pilot or stereo, because the test station is mono. Its RDS data still sets the stereo flag on the panel of a later frame; that flag is a bit the encoder sends, not a property of the audio. Notice that the noise floor rises with frequency: FM noise at the demodulator's output grows with distance from the carrier, so the top of the audio band, the stereo signal, and RDS all receive more noise than the bottom of the audio. A live stereo station shows the pilot line and the stereo band on the same display.
:::
::::

::::{frame} De-emphasis Cuts Noise
:::{present}
<img src="../../viz/img/L07-deemphasis.svg"
     alt="Gain in dB against audio frequency from 50 Hz to 15 kHz. The transmitter curve, in purple, is flat at low frequencies and rises above a corner at 2.1 kHz. The receiver curve, in teal, falls by the same amount. The two together are a flat navy line at 0 dB"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} A 15 kHz low-pass filter keeps the mono audio and decimates by 5.
$$\frac{240\ \text{kS/s}}{5} = 48\ \text{kS/s}$$
:::
:::{step} The transmitter <span class="q1">boosts</span> the treble before it modulates. This is **pre-emphasis**.
:::
:::{step} **FM Deemphasis** <span class="q2">cuts</span> it by the same amount. A 75 μs time constant sets the corner at 2.1 kHz.
:::
:::{takeaway}
FM noise is strongest at the high frequencies, so the cut removes noise there and leaves the audio as it was sent.
:::

A **Decimating FIR Filter** keeps the mono band, 0 to 15 kHz with a 3 kHz transition, and decimates by 5 to the sound card's 48 kHz. Every other part of the multiplex is above 15 kHz, so this one filter removes the pilot, the stereo signal, and RDS.

The transmitter boosts the treble of its audio before modulating, a step called **pre-emphasis**. The **FM Deemphasis** block applies the opposite filter, set by a time constant $\tau$ of 75 μs, which restores the original audio balance. Its corner is

$$\frac{1}{2\pi\tau} = \frac{1}{2\pi \cdot 75\ \mu\text{s}} = 2.1\ \text{kHz}$$

Because the noise rises with frequency, cutting the treble at the receiver removes noise where the noise is strongest. Europe uses 50 μs, so a European station received with the US setting sounds slightly dull but is otherwise correct.
::::

::::{frame} From Radio to Audio
:class: compare

:::{step} The received band holds both stations. Station is set to 100.3 MHz.
<img src="../../viz/img/L07-win-fm-band.png"
     alt="The Received band plot, labeled Simulated: stations at 99.5 and 100.3 MHz"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The demodulated multiplex has two tones near 0 and RDS at 57 kHz.
<img src="../../viz/img/L07-win-fm-mpx.png"
     alt="The Demodulated multiplex plot, labeled Simulated: two tones near 0 Hz, a noise floor that rises with frequency, and RDS near 57 kHz"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The audio has only the message, 1 and 2.5 kHz.
<img src="../../viz/img/L07-win-fm-audio.png"
     alt="The Audio after de-emphasis plot, labeled Simulated: lines at 1 and 2.5 kHz and nothing else above the floor"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
The audio matches what the test transmitter sent, so the receiver works. Type 99.5 into Station to hear the other one.
:::

The figures are the three plots of the receiver's window as it runs on the test file. The last is the audio after de-emphasis, with the 1 kHz and 2.5 kHz tones of the message and nothing else above the floor, which is the check that the receiver works: the demodulated audio matches what the test transmitter sent. Type 99.5 into Station and the audio changes to the second station's own test signal.

:::{depth}
<img src="../../viz/img/L07-wbfm-rx.png"
     alt="The whole L7 WBFM receiver window, labeled Simulated: L7 test file. Controls for SDR center 100.0, Station 100.3, RF gain, and Volume 0.3; the received band; the demodulated multiplex; and the audio spectrum after de-emphasis"
     style="max-width: 760px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::

To use your own L5 capture, set the SigMF Source's file to `fm_capture.sigmf-data`, check that the sample rate in `fm_capture.sigmf-meta` is the flowgraph's `samp_rate`, 2.4 MS/s, and type the center frequency from the same file into SDR center, in megahertz. Then set Station to the station you centered. To receive live, disable the SigMF Source, enable the PlutoSDR Source, and run it again. A real station's audio sink will show music or speech rather than two lines.
::::

::::{frame} RDS Sends the Station Name
:::{present}
<img src="../../viz/img/L07-rds-name.svg"
     alt="Four RDS groups. Each has a PI field and two characters of the station name, in purple: E C, E space, 4 4, and 8 space. An arrow leads to the eight boxes a car radio shows, ECE 448"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **Radio Data System** (RDS) is a slow data channel at 57 kHz.
$$\frac{57\ \text{kHz}}{48} = 1187.5\ \text{bits/s}$$
:::
:::{step} The bits are BPSK, a DSB-SC signal, so the receiver has to recover the carrier, as in Lesson 6.
:::
:::{step} The data arrives in short **groups**. The **PI** code identifies the station.
:::
:::{step} The <span class="q1">PS name</span> is the eight characters a car radio displays.
:::

The **Radio Data System** (RDS, called RBDS in North America) adds a slow digital channel to an FM station. It runs at 1187.5 bits per second, which is 57 kHz divided by 48, on a 57 kHz subcarrier. The bits ride the subcarrier as BPSK, which is a DSB-SC signal like Lesson 6's, so the receiver has to recover the carrier. The bits are also differentially coded, so the receiver needs only the changes between bits, and a 180° error in the recovered carrier does no harm.

The data arrives in short **groups**, a fraction of a second each. The **PI** code is the station's identifier, the **PS** name is the eight characters a car radio displays, sent two per group, and the **radiotext** is up to 64 characters of free text.
::::

::::{frame} Decode RDS
:class: compare

:::{step} We shift 57 kHz to 0 Hz, find the bit timing, and recover the carrier. BPSK becomes two tight clusters.
<img src="../../viz/img/L07-win-rds-symbols.png"
     alt="The RDS symbols constellation sink, labeled Simulated: two tight clusters at minus 1 and plus 1"
     style="max-width: 390px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The gr-rds blocks find the groups and show the station name, "ECE 448", and the radiotext.
<img src="../../viz/img/L07-win-rds-panel.png"
     alt="The gr-rds panel, labeled Simulated, showing Frequency 100.3, Station Name ECE 448, Program Type 1093, PI Information, the clock time, and Radiotext USAFA ECE 448 test signal, simulated"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
The panel swaps two of its labels: the PI code, 1093, appears under Program Type, and the program type under PI.
:::

:::{depth}
<img src="../../viz/img/L07-grc-rds.png"
     alt="The RDS branch of L07-rds-rx.grc: a Frequency Xlating FIR Filter at 57 kHz with decimation 10, a Rational Resampler 19 over 24, a Decimating FIR Filter with the biphase taps, an AGC, a Symbol Sync, a Constellation Receiver, a Differential Decoder, and the gr-rds RDS Decoder, RDS Parser, and RDS Panel"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::

`L07-rds-rx.grc` is the WBFM receiver with an RDS branch added to the demodulator's output, following the receiver that ships with gr-rds. A second Frequency Xlating FIR Filter moves 57 kHz to 0 Hz and decimates to 24 kHz, and a Rational Resampler converts to 19 kHz, which is exactly 16 samples per bit. A filter matched to the RDS symbol shape, an AGC, and a **Symbol Sync** find the bit timing, and the **Constellation Receiver** recovers the subcarrier's phase, which is the carrier recovery Lesson 6 said DSB-SC needs. The two tight clusters on the constellation show it working. A Differential Decoder undoes the differential coding, and the three gr-rds blocks find the groups, check them, and display what they carry.

The panel shows "ECE 448" and the test transmitter's radiotext. It also shows the station's PI code, 1093 in hexadecimal, under "Program Type" and the program type under "PI": the panel swaps those two labels, so read them the other way around on a live station too. The RDS blocks come from **gr-rds**, which radioconda installs as `gnuradio-rds`.
::::

::::{frame} The AM Receiver
:class: compare

:::{step} Aircraft voice uses AM, 118 to 137 MHz. We tune this test station the same way.
<img src="../../viz/img/L07-win-am-band.png"
     alt="The AM receiver Received band plot, labeled Simulated: one narrow station at 126.2 MHz"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The filter cuts off at 5 kHz and decimates by 50, to 48 kS/s. The carrier is at 0 Hz.
<img src="../../viz/img/L07-win-am-channel.png"
     alt="The Channel after the filter plot, labeled Simulated: a carrier at 0 and sideband lines at plus and minus 1 and 2.5 kHz"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Complex to Mag** gives the envelope, which carries the message.
<img src="../../viz/img/L07-win-am-audio.png"
     alt="The Audio after the AGC plot, labeled Simulated: the two-tone message repeating every 2 ms"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
An AM receiver's volume follows the station's strength, so an AGC block holds the audio steady. FM does not need one.
:::

Aircraft and control towers talk in AM between 118 and 137 MHz, and most airports with a control tower broadcast an **ATIS**, a recorded loop of the current weather and runway in use, continuously on one of those frequencies. That makes ATIS a steady signal to receive, as Lesson 6 suggested. `L07-am-rx.grc` has the same front end as the FM receiver: a File Source or the PlutoSDR, and a Frequency Xlating FIR Filter. This one cuts off around 5 kHz, just above the 3 kHz voice band, and it decimates by 50, from 2.4 MS/s straight to the sound card's 48 kS/s.

:::{depth}
<img src="../../viz/img/L07-grc-am-rx.png"
     alt="GNU Radio Companion with L07-am-rx.grc open: a File Source and a disabled PlutoSDR Source feed a Frequency Xlating FIR Filter with decimation 50, then Complex to Mag, a Decimating FIR Filter with the 3 kHz low-pass taps, a DC Blocker, an AGC, a volume Multiply Const, and an Audio Sink"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::

After the filter, the AM station is a complex signal with its carrier at 0 Hz, and its envelope is the magnitude of each sample. **Complex to Mag** replaces the Abs block of Lesson 6, and the rest is the L6 receiver: the same 3 kHz low-pass taps and a DC Blocker that removes the carrier's constant. An **AGC** block then holds the audio level steady, because a station's strength depends on the aircraft's distance and an AM receiver's output depends on it directly. The figures show the receiver on `L07-am-test.sigmf-data`, which carries the L6 two-tone message at $m$ = 0.5; the audio repeats every 2 ms, as it did in Lesson 6.

:::{depth}
<img src="../../viz/img/L07-am-rx.png"
     alt="The whole L7 AM receiver window, labeled Simulated: L7 test file: the controls, the received band around 126.0 MHz, the channel after the filter, and the audio after the AGC"
     style="max-width: 760px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
::::

::::{frame} A Strong FM Signal Is Cleaner
:::{present}
<img src="../../viz/img/L07-win-same-noise.png"
     alt="Two plots from L07-am-vs-fm.grc at an Input SNR of 25 dB and 15 kHz of deviation. The Output SNR meters read 24.6 dB for AM and 40.0 dB for FM. The spectrum of the receiver outputs shows the 1 kHz tone, with the FM noise floor in red well under the AM noise floor in blue and rising toward 5 kHz"
     style="max-width: 404px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} `L07-am-vs-fm.grc` sends one 1 kHz tone as AM and as FM, at the same power and through the same noise.
:::
:::{step} A meter reads each receiver's **output SNR**. AM reads about 25 dB, and FM about 40.
:::
:::{step} The spectrum shows why. FM's noise floor, in red, sits well under AM's, in blue.
:::
:::{takeaway}
FM uses a wider channel, and while the signal is strong it gives a cleaner output.
:::

`L07-am-vs-fm.grc` sends one 1 kHz tone two ways with the same transmitted power: as AM at $m$ = 1, the best case from Lesson 6, and as FM. The figure runs FM at 15 kHz deviation with the Input SNR at 25 dB. Both go through the same noise. Each receiver filters to its own channel, 10 kHz for AM and a wider one for FM, and then the same 5 kHz audio filter. The **Input SNR** slider sets how strong the signal is against the noise in a 10 kHz channel, and two meters show each receiver's **output SNR**, the tone against everything else in its audio. The Listen to buttons switch the speaker between the two.

:::{depth}
<img src="../../viz/img/L07-amfm-25.png"
     alt="The whole window of L07-am-vs-fm.grc at an Input SNR of 25 dB and 15 kHz deviation: the Input SNR and FM deviation sliders, the Listen to buttons, the two output SNR meters, the spectrum of the outputs, and both outputs as clean 1 kHz sine waves"
     style="max-width: 760px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

<img src="../../viz/img/L07-grc-am-vs-fm.png"
     alt="GNU Radio Companion with L07-am-vs-fm.grc open: a 1 kHz Signal Source feeds an AM branch (Add Const 1, a power scale, Float To Complex) and a Frequency Mod; one Noise Source adds to both; the AM receiver is a Decimating FIR Filter, Complex to Mag, DC Blocker, scale, and audio filter; the FM receiver is a channel filter, Quadrature Demod, and audio filter; below, band-pass and band-reject filters, RMS, Log10, and Subtract blocks form the two SNR meters feeding a Number Sink"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::

With this strong signal the FM output is clearly the cleaner one, even though the FM receiver's wider channel lets in more noise. The spectrum shows it: FM's noise floor sits well under AM's. Drag the deviation up and FM's meter climbs further; drag it down and most of the advantage goes away. FM's cleaner output comes from its bandwidth.
::::

::::{frame} FM Breaks Up in Noise
:class: compare

:::{step} At an Input SNR of 25 dB, both tones are clean.
<img src="../../viz/img/L07-win-noise-25.png"
     alt="The AM output in blue and the FM output in red at an Input SNR of 25 dB: two smooth 1 kHz sine waves, one on top of the other"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} At 12 dB, AM is noisy all along. FM is smooth except for a few clicks.
<img src="../../viz/img/L07-win-noise-12.png"
     alt="The same plot at 12 dB: the AM trace is ragged throughout, and the FM trace is smooth except for short spikes near two of its troughs"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} At 8 dB, FM clicks in most cycles, and the two meters read about the same.
<img src="../../viz/img/L07-win-noise-08.png"
     alt="The same plot at 8 dB: both traces are ragged, and the FM trace has a spike in most cycles"
     style="max-width: 480px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
FM is cleaner while the signal is strong, then breaks up into clicks, sooner for a wider channel. AM only gets noisier.
:::

Now drag the Input SNR slider down with the speaker on FM. The FM output stays clean longer than AM's does, and then it starts to crackle with clicks and its meter drops quickly. In the last figure, at 8 dB with 15 kHz deviation, the two meters read about 7 dB each, and both tones on the time sink are ragged. That sudden collapse is the point where FM breaks into clicks: FM's advantage lasts only while the signal stays well above the noise in its own, wider channel. A click is a moment when the noise is stronger than the signal and swings the phase the wrong way around the circle, so the Quadrature Demod reads one large, false frequency. AM has no such point; its hiss rises steadily as the slider comes down, and the tone stays recognizable. Repeat the sweep at a narrower and a wider deviation: the wider the deviation, the cleaner FM sounds when the signal is strong, and the sooner it breaks up as the noise rises.

That trade is why broadcast FM and aircraft radios chose differently. A broadcast station is strong and has a 200 kHz channel to fill, so it uses FM. Aircraft use AM because a weak AM signal stays intelligible, and because two aircraft transmitting at once are both heard, where an FM receiver would lock onto the stronger one.
::::

::::{frame} Tune the SDR Off the Station
:::{present}
<img src="../../viz/img/L07-tune-offset.svg"
     alt="Simulated spectrum around the SDR center. The DC spike, in purple, is at the center, 0 kHz. The station is 300 kHz higher, inside the teal channel filter, and the spike is outside it"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Find a strong station with `L05-fm-spectrum.grc`, then stop that flowgraph.
:::
:::{step} In `L07-wbfm-rx.grc`, disable the SigMF Source and enable the PlutoSDR Source.
:::
:::{step} Set SDR center a few hundred kHz from the station, so the <span class="q1">DC spike</span> stays outside the <span class="q2">channel filter</span>.
:::
:::{step} Set RF gain to the gain you chose in Assignment 5B, and note the call sign you hear.
:::
:::{takeaway}
Receiving is unrestricted, and these flowgraphs only receive.
:::

Before decoding anything on the air, find the station and hear it. Run the Lesson 5 flowgraph, `L05-fm-spectrum.grc`, on the PlutoSDR and drag across 88 to 108 MHz; a strong station is a tall stripe about 200 kHz wide on the waterfall. Stop it, since only one flowgraph can stream from the Pluto at a time. Open `L07-wbfm-rx.grc`, disable the SigMF Source, enable the PlutoSDR Source, and run it with Station set to that frequency and SDR center a few hundred kilohertz away. The station plays.

The offset keeps the center of the band out of the channel filter. The center is where the PlutoSDR's DC tracking acts and where any offset it leaves behind sits, so a shift under about 100 kHz puts both inside the channel, where they show up as distortion or hum. Set the RF gain slider to the gain you chose for weak stations in Step 12 of Assignment 5B.

Write down the frequency and the call sign the station gives at the top of the hour, or the one the FCC lists for that frequency in your area. That name is the check that the RDS flowgraph decodes the station correctly. RDS needs a stronger signal than the audio does, because its 57 kHz subcarrier sits where the multiplex noise is highest. If the station name never appears, raise the gain or choose a stronger station before changing the flowgraph.

**ATIS.** Look up the airport's frequency in the FAA Chart Supplement or on a sectional chart, and expect a weaker signal than broadcast FM, because aircraft band stations are lower in power and need line of sight. The Pluto's own frequency can be off by a few kilohertz there; if the ATIS sounds muffled, nudge Station by 1 to 3 kHz.

**NOAA weather radio.** The same receiver also plays narrowband FM, badly, which shows what its settings are for. Tune a NOAA weather radio channel, 162.400 to 162.550 MHz in 25 kHz steps, which broadcasts continuously. The deviation is about 5 kHz instead of 75, so the voice comes out about a fifteenth as loud as the receiver expects, and the 180 kHz channel filter lets in far more noise than the few tens of kilohertz the signal occupies.

As Lesson 2 said, receiving is unrestricted and transmitting is not; every flowgraph here uses only the PlutoSDR's receive port, and nothing in this lesson transmits.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

This lesson follows:

- <a class="doc-link" href="../../legacy/L08-am-fm-receivers.pdf" target="_blank" rel="noopener">Dr. Rogers's 2025 slides, AM and FM Receivers (PDF)</a>
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Simulation_example:_Narrowband_FM_transceiver" target="_blank" rel="noopener">GNU Radio wiki, Simulation example: Narrowband FM transceiver</a>
- <a class="doc-link" href="https://pysdr.org/content/rds.html" target="_blank" rel="noopener">PySDR, RDS: an end-to-end example</a>

Downloads:

- <a class="doc-link" href="../../grc/L07-fm-test-tx.grc" download>L07-fm-test-tx.grc</a>: records `L07-fm-test.sigmf-data` and `.sigmf-meta`, 4 s (76.8 MB) of a simulated FM band around 100.0 MHz with two stations, one carrying RDS. It needs gr-rds. Run it once; it stops on its own.
- <a class="doc-link" href="../../grc/L07-am-test-tx.grc" download>L07-am-test-tx.grc</a>: records `L07-am-test.sigmf-data` and `.sigmf-meta`, 4 s (76.8 MB) of a simulated AM station at 126.2 MHz carrying the L6 two-tone message.
- <a class="doc-link" href="../../grc/L07-wbfm-rx.grc" download>L07-wbfm-rx.grc</a>: the broadcast FM receiver, playing the test file, your L5 capture, or the PlutoSDR.
- <a class="doc-link" href="../../grc/L07-rds-rx.grc" download>L07-rds-rx.grc</a>: the same receiver with the RDS decoder. It also needs gr-rds.
- <a class="doc-link" href="../../grc/L07-am-rx.grc" download>L07-am-rx.grc</a>: the AM receiver for the aircraft band.
- <a class="doc-link" href="../../grc/L07-am-vs-fm.grc" download>L07-am-vs-fm.grc</a>: one tone as AM and as FM in the same noise, with output SNR meters and an Input SNR slider. It needs no hardware.

Put every file in one folder; GRC runs a flowgraph from its own folder, so the receivers find the test files there. Each receiver plays through your laptop's speakers; start with the volume low. gr-rds comes with radioconda; if GRC reports the RDS blocks missing, run `mamba install gnuradio-rds` from the radioconda prompt.
::::

::::{frame} Summary
:class: read-only

| Receiver | Front end | Demodulator | After it | Number to remember |
| :-- | :-- | :-- | :-- | :-- |
| WBFM | Xlating FIR, ±90 kHz, ÷10 | Quadrature Demod, gain $f_s/2\pi\Delta f$ | 15 kHz low-pass ÷5, de-emphasis 75 μs | about 180 kHz wide, 200 kHz apart |
| RDS | Xlating FIR at 57 kHz, resample to 19 kHz | Symbol Sync, Constellation Receiver | Differential Decoder, gr-rds | 1187.5 bit/s on 57 kHz |
| AM | Xlating FIR, ±5 kHz, ÷50 | Complex to Mag | 3 kHz low-pass, DC Blocker, AGC | 118 to 137 MHz |
| AM vs. FM | same power, same noise | | output SNR meters | FM cleaner until the noise breaks it up |
::::

::::{frame} Preparing for Assignment 7B
:class: read-only doc-links

Part 1 of the Assignment 7B packet is two settings you work out before class. A step of Assignment 7B uses each one:

| Part 1 entry | Method on this page | Used in |
| :-- | :-- | :-- |
| Table A: the Quadrature Demod gain for Assignment 7B's decimation | "Frequency Is a Change in Angle" | Step 5 |
| Table A: the ATIS frequency of an airport you can receive | "Tune the SDR Off the Station" | Step 17 |

Run `L07-fm-test-tx.grc` and `L07-am-test-tx.grc` once before the period too, as "Get Audio from One Station" describes: Step 3 plays the FM test file, and the room's network may not let you download during class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L07_AMFMReceivers_blank.pdf" target="_blank" rel="noopener">Assignment 7B packet (PDF)</a>
- <a class="doc-link" href="../L07-lab-am-fm-receivers/index.html">Assignment 7B page</a>
::::

::::{frame} Assignment 7A: Hear Two Stations
:::{present}
<img src="../../viz/img/L07-assignment.svg"
     alt="The capture, labeled Simulated, with a station at 99.5 MHz in teal and one at 100.3 MHz in purple. Both go into a box labeled your flowgraph, and one signal comes out for each ear, marked with a question mark: Station for the left ear, Station 2 for the right"
     style="max-width: 540px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Run <a href="../../grc/L07-fm-test-tx.grc" download>L07-fm-test-tx.grc</a> once. Then save your own copy of <a href="../../grc/L07-wbfm-rx.grc" download>L07-wbfm-rx.grc</a>.
:::
:::{step} Add a second station setting, and copy each block that the second station needs one of its own.
:::
:::{step} Give the Audio Sink two inputs. The first is the left ear, and the second is the right.
:::
:::{step} Run it with headphones, and listen to one ear at a time.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about what you heard and saw.
:::

This assignment changes the receiver from class so that it receives both stations of the test file at the same time, one in each ear. It needs your laptop and headphones, and no radio.

1. **Make the recording.** Put `L07-fm-test-tx.grc` and `L07-wbfm-rx.grc` in one folder. Run `L07-fm-test-tx.grc` once if you have not already. It stops on its own and leaves `L07-fm-test.sigmf-data`, 76.8 MB, in that folder.
2. **Copy the receiver.** Open `L07-wbfm-rx.grc` and use File, Save As to save your own copy in the same folder. Run it, check that you hear station 100.3 MHz, and stop it.
3. **Add a second station setting.** Add a QT GUI Entry with ID `station2_mhz`, Type Float, Label Station 2 (MHz), and Default Value 99.5. Type the ID exactly as shown, and leave the ID `station_mhz` as it is, because the autograder sets both stations by name. If you copy the class box, clear its **GUI Hint**, because GRC refuses two controls in the same place.
4. **Copy blocks.** Decide which blocks the second station needs one of its own, and which the two stations can share. To copy several blocks, drag a box around them on the canvas, press Ctrl+C, and press Ctrl+V. The copies keep the wires between them. They can land on top of other blocks, so drag them to open space before you click anything else.
5. **Tune the second chain.** Connect the source to it, and change the one setting that decides which station it receives.
6. **Send each station to its own ear.** Open the Audio Sink and set Num Inputs to 2. Connect the first station's audio to the top input, `in0`, which is the left ear, and the second station's to `in1`, which is the right ear.
7. **Show both on one plot.** Open the QT GUI Frequency Sink named Audio after de-emphasis, set Number of Inputs to 2, and connect the second station's audio to its new input at the same point in the chain as the first.
8. **Run it.** Start with the volume low. Listen to each ear alone, then to both. Swap the two frequencies in the Station boxes while it runs, and listen again.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Save the flowgraph and upload the `.grc` file, without the recording. An autograder compiles it, plays a test recording of its own through your SigMF Source, changes the two stations, and tells you what it measured in each ear. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - You want a third station at 101.5 MHz. Can your flowgraph receive it from this recording? Why or why not?
   - On your audio plot, the tone in one ear is taller than the tones in the other. Does that tell you which station is stronger? Explain from your plots and from what each block in the chain does.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 7B plays your L5 capture, then receives live FM, RDS, and ATIS.
- Lesson 8 sends bits by switching frequency: FSK.
:::

Today we built a broadcast FM receiver, added an RDS decoder to it, built an AM receiver for the aircraft band, and watched what FM's extra bandwidth does as the noise goes up. Assignment 7B is the hands-on version: play your own L5 capture through the receiver, receive a live station and its RDS name, receive an ATIS broadcast, and turn the noise up on AM and FM yourself.

Lesson 8 moves from analog to digital modulation. Its first signal, frequency-shift keying, is FM with a message that takes only two values, so its receiver uses the same quadrature demodulator as today's.
::::
