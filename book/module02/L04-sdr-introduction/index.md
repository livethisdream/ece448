---
frame_view: true
---

# L4 - SDR Introduction

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">SDR Introduction</h1>

<div class="title-rule"></div>

Today we follow a signal from the antenna, through the radio, to the numbers that GNU Radio receives.

Module 2: SDR & GNU Radio Foundations · Lesson 4

<div class="title-hero"><img src="../../viz/img/L04-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '2'">
  <li>I can describe what a Software Defined Radio is, contrast it with a traditional hardware radio, and identify the SDR used in this course, the PlutoSDR.</li>
  <li>I can identify the roles of the RF frontend, ADC/DAC, and host in an SDR signal chain and describe sample-rate, bandwidth, and dynamic-range trade-offs.</li>
</ol>
::::

::::{frame} One Radio Receives Many Signals
:class: figure-first

:::{present}
<img src="../../viz/img/L04-tuning-ranges.svg"
     alt="Tuning range of the PlutoSDR on a log frequency axis: 70 MHz to 6 GHz in the extended-frequency mode the course Plutos use, and 325 MHz to 3.8 GHz as shipped. Dashed purple lines mark FM broadcast, AIS, 433.92 MHz, ADS-B, GPS L1, and the 2.4 GHz ISM band. Course mode covers all six, and as shipped the radio misses FM and AIS"
     style="max-width: 1100px; max-height: 34vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **software defined radio** (SDR) digitizes early and does the rest in software.
:::
:::{step} A new job means a new flowgraph, not new hardware.
:::
:::{step} In course mode, one PlutoSDR covers every signal marked in purple.
:::

The PlutoSDR in your kit plugs into a USB port and receives broadcast FM at 100 MHz, ship AIS at 162 MHz, key fobs at 433.92 MHz, aircraft ADS-B at 1090 MHz, and Wi-Fi at 2.4 GHz, all with the same hardware, and it transmits too. As shipped, a Pluto tunes 325 MHz to 3.8 GHz, which misses broadcast FM and AIS. The course Plutos are set to **extended-frequency mode**, which tunes 70 MHz to 6 GHz, so the PlutoSDR covers every marked signal. Planning a capture starts with checking that the signal falls inside that range.

A traditional analog radio, such as a classic FM receiver, builds each step as a circuit: its filters pass one channel width, its demodulator handles one modulation, and a different signal means a different radio. A **software defined radio** (SDR) is a radio in which some or all of the physical layer, the filtering, mixing, demodulation, and decoding, happens in software. It still needs an antenna, a filter, an amplifier, and a converter, but everything after the converter is a program, so the same box becomes an FM receiver, an ADS-B decoder, or a spectrum analyzer depending on which flowgraph runs. In this course that program is a GNU Radio flowgraph, which Lesson 5 introduces.
::::

::::{frame} The PlutoSDR Is the Course Radio
:::{present}
| Specification | PlutoSDR |
| :-- | :-- |
| Tunes | 70–6000 MHz (325–3800 as shipped) |
| Streams over USB | about 4 MS/s |
| Bursts | up to 61.44 MS/s |
| Bits | 12 |
| Transmit | full duplex |
:::
:::{step} I issue each of you a **PlutoSDR**, and every lesson and lab uses it.
:::
:::{step} We set it to **extended-frequency mode**, which adds broadcast FM and AIS at the low end.
:::
:::{step} Its USB link streams about 4 MS/s without dropped samples, so live flowgraphs run at 2 to 4 MS/s.
:::
:::{step} We capture anything wider in a short burst.
:::
:::{step} It is **full duplex**: it can transmit and receive at the same time.
:::

The **PlutoSDR** (Analog Devices ADALM-PLUTO) is the course radio: every cadet is issued one, and every lesson and lab uses it. It has 12-bit converters and one transmitter and one receiver, which can run at the same time (full duplex). Out of the box it tunes 325 MHz to 3.8 GHz; the course Plutos are set to extended-frequency mode, which treats the chip as an AD9364 and tunes 70 MHz to 6 GHz with up to 56 MHz of bandwidth.

Its converters sample at up to 61.44 MS/s, but its USB 2.0 link streams only about 4 MS/s without dropped samples, so we keep live flowgraphs at 2 to 4 MS/s and capture anything wider in short bursts. An RTL-SDR, if you own one, also works as a receive-only 8-bit radio from 0.5 MHz to 1.766 GHz; no lesson needs it. The Sources frame below links the manufacturer's numbers.
::::

::::{frame} Sources for the Specifications
:class: read-only doc-links

Every number in the table above comes from Analog Devices' data:

- <a class="doc-link" href="https://www.analog.com/ADALM-PLUTO" target="_blank" rel="noopener">Analog Devices, ADALM-PLUTO</a>: 325 MHz to 3.8 GHz as shipped, up to 20 MHz instantaneous bandwidth, 12-bit ADC and DAC, up to 61.44 MSPS, one transmitter and one receiver, half or full duplex.
- <a class="doc-link" href="https://wiki.analog.com/university/tools/pluto/users/customizing" target="_blank" rel="noopener">Analog Devices wiki, Customizing the Pluto configuration</a>: setting the PlutoSDR to run as an AD9364, 70 MHz to 6 GHz with up to 56 MHz of bandwidth, the extended-frequency mode the course Plutos use.
- <a class="doc-link" href="https://wiki.analog.com/university/tools/pluto/devs/specs" target="_blank" rel="noopener">Analog Devices wiki, ADALM-PLUTO specifications</a>: USB 2.0 streams up to 4 MSPS with no dropped samples.
::::

::::{frame} An SDR Turns the Antenna Signal into Numbers
:class: figure-first

:::{present}
<img src="../../viz/img/L04-sdr-chain.svg"
     alt="Block diagram of a direct-conversion SDR receiver. The RF front end is an antenna, a filter, and an LNA. The signal splits into two mixers driven by an LO, drawn in teal, one directly and one through a 90 degree shift. Each mixer output passes through a low-pass filter and an ADC, giving I and Q, which travel over USB to the host running GNU Radio"
     style="max-width: 1100px; max-height: 40vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **RF front end** filters the band and amplifies it.
:::
:::{step} The **mixers** and the **local oscillator** (LO) move the band down to 0 Hz.
:::
:::{step} The low-pass filters keep that band, and the **ADCs** turn $I$ and $Q$ into numbers.
:::
:::{step} The samples travel over USB to the **host**, the laptop running GNU Radio.
:::

Follow the figure from left to right. The **RF front end** comes first: a filter passes the band and a **low-noise amplifier** (LNA) raises it, first in line because, from Lesson 2, the first amplifier sets most of the noise figure. The front end also holds the gain that the PlutoSDR Source block's gain setting controls. Other SDRs reach the same $I/Q$ stream by other routes, so a flowgraph sees the same kind of samples from any radio.

The **mixer** and **local oscillator** (LO) shift the band down so the converter can sample it, the **low-pass filters** keep only the shifted band, and the two **analog-to-digital converters** (ADCs) turn it into a stream of numbers. A transmitter runs the same chain in reverse, with **digital-to-analog converters** (DACs) and a mixer that shifts the signal up. The samples travel over USB to the **host**, the laptop running GNU Radio.
::::

::::{frame} The Mixer Moves the Band Down to 0 Hz
:::{present}
<img src="../../viz/img/L04-mixer-shift.svg"
     alt="Two spectra, one above the other. Before the mixer, stations at 100.3 and 101.4 MHz sit above an LO at 100.0 MHz, drawn in teal, and a station at 98.6 MHz, in purple, sits below it. After one real mixer and a low-pass filter, the stations above the LO sit at 0.3 and 1.4 MHz, and the purple station has folded to 1.4 MHz, on top of the 101.4 MHz one"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **mixer** multiplies two cosines, the signal and the LO.
$$\begin{aligned} \cos a \cos b &= \tfrac{1}{2}\cos(a - b) \\ &\quad + \tfrac{1}{2}\cos(a + b) \end{aligned}$$
:::
:::{step} With $a = 2\pi f^{}_{\mathrm{RF}} t$ and $b = 2\pi \class{q2}{f^{}_{\mathrm{LO}}} t$, the low-pass filter removes the sum and leaves the difference.
$$f^{}_{\mathrm{RF}} - \class{q2}{f^{}_{\mathrm{LO}}}$$
:::
:::{step} A station above the LO moves down.
$$100.3 - \class{q2}{100.0} = 0.3\ \text{MHz}$$
:::
:::{step} A cosine is the same at $-1.4$ and $+1.4$ MHz, so the station below the LO folds onto $+1.4$.
$$\class{q1}{98.6} - \class{q2}{100.0} = -1.4\ \text{MHz}$$
:::
:::{takeaway}
When we set an SDR's center frequency, we set $f^{}_{\mathrm{LO}},$ and the band around it lands near 0 Hz.
:::

A **mixer** multiplies the incoming signal by the LO, a sine wave at $f^{}_{\mathrm{LO}}$. The product of two cosines is a cosine at their difference frequency plus one at their sum:

$$\begin{aligned}
\cos a \cos b &= \tfrac{1}{2}\cos(a - b) \\
&\quad + \tfrac{1}{2}\cos(a + b)
\end{aligned}$$

with $a = 2\pi f^{}_{\mathrm{RF}} t$ for the signal and $b = 2\pi f^{}_{\mathrm{LO}} t$ for the LO. The low-pass filter after the mixer removes the sum. A station at 100.3 MHz mixed with an LO at 100.0 MHz comes out at 0.3 MHz, and the filter removes the 200.3 MHz sum. When we set an SDR's center frequency in GNU Radio, we are setting $f^{}_{\mathrm{LO}}$, and the band around it lands near 0 Hz.

The figure also shows the limit of one real mixer. A cosine cannot tell a positive frequency from a negative one, so the station at 98.6 MHz, 1.4 MHz below the LO, comes out at 1.4 MHz, on top of the 101.4 MHz station.
::::

::::{frame} A Second Mixer Separates the Two Sides of the LO
:class: compare

:::{step} The second mixer runs from the LO shifted 90°. The two outputs are $I$ and $Q$.
<img src="../../viz/img/L04-iq-mixers.svg"
     alt="The signal feeds two mixers. The LO drives the first, whose output is I, and the LO shifted by 90 degrees drives the second, whose output is Q">
:::
:::{step} The sample $I + jQ$ rotates one way for a signal above the LO and the other way for one below.
<img src="../../viz/img/L04-iq-rotation.svg"
     alt="Two I-Q planes. A signal above the LO, in blue, makes the point rotate counterclockwise. A signal below the LO, in purple, makes it rotate clockwise">
:::
:::{step} The 98.6 MHz station now comes out at $-1.4$ MHz, clear of the one at $+1.4$ MHz.
<img src="../../viz/img/L04-iq-spectrum.svg"
     alt="The spectrum after both mixers, with the LO at 0 Hz in teal: stations at plus 0.3 and plus 1.4 MHz in blue, and the station from below the LO at minus 1.4 MHz in purple">
:::
:::{takeaway}
Each complex sample $I + jQ$ is a point in the plane of Lesson 3.
:::

One mixer folds $f^{}_{\mathrm{LO}} + \Delta$ and $f^{}_{\mathrm{LO}} - \Delta$ onto the same $\Delta$, and a second mixer tells them apart. Look again at the second branch of the chain figure. The signal goes to two mixers, one driven by the LO and one by the LO shifted 90°, a quarter cycle. The first output is the **in-phase** component $I$ and the second is the **quadrature** component $Q$.

Together they form one complex sample, $I + jQ$, the point in the plane of Lesson 3. A signal above the LO makes that point rotate one way and a signal below makes it rotate the other way, so the 98.6 MHz station of the last figure comes out at $-1.4$ MHz, clear of the one at $+1.4$ MHz. Lesson 5 shows what this looks like on GNU Radio's plots, including the negative frequencies it makes possible.
::::

::::{frame} A Superhet Mixes Twice
:class: viz-frame

:::{depth}
A **superheterodyne** (superhet) receiver mixes twice: first to a fixed **intermediate frequency** (IF), then to 0 Hz. The widget follows a classic FM radio, which mixes every station to 10.7 MHz. The desired station is at 100.3 MHz and the first LO at 111.0 MHz, so 111.0 − 100.3 = 10.7 MHz. A station at 111.0 + 10.7 = 121.7 MHz also comes out at 10.7 MHz; that is the **image**, drawn in purple. The LO is teal. Press Step and watch the spectrum after each block: the preselector knocks the image down, the LNA raises the signals and the noise floor together (the first amplifier sets the noise figure, from Lesson 2), the mixer moves everything by 111.0 MHz and adds sum products, the IF filter keeps one channel, and the second mixer brings it to 0 Hz for the ADC. Then check **Preselector off**: the 121.7 MHz station lands on 10.7 MHz on top of the desired one, and no filter after the mixer can separate them. **Transmit** runs the chain backward: the band-pass removes the mixer's unwanted product at 121.7 MHz and the LO leakage before the PA raises the output. This is a broadcast station's chain; a course transmitter sends its test signal at 915 MHz.
:::

:::{present}
<iframe src="../../viz/superhet.html"
        width="100%" height="468"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Superheterodyne: the simulated spectrum after each block of an FM superhet receiver or transmitter, stepping through the chain, with a switch that turns off the preselector so the image lands on the desired station">
</iframe>
:::
::::

::::{frame} Three Receiver Architectures
:class: figure-first

:::{present}
<img src="../../viz/img/L04-architectures.svg"
     alt="Three receiver chains, one above the other, with the ADC in purple. Superheterodyne: antenna, preselector, LNA, a mixer with LO 1, IF filter, IF amp, an I and Q mixer with LO 2, LPF, ADC, GNU Radio. Zero-IF, the PlutoSDR: antenna, filter, LNA, an I and Q mixer with the LO, LPF, ADC, GNU Radio. Direct sampling: antenna, filter, LNA, a very fast ADC, GNU Radio. The ADC sits closer to the antenna in each row"
     style="max-width: 1100px; max-height: 42vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Superheterodyne**: two mixers and more parts. Its preselector must reject the image.
:::
:::{step} **Zero-IF**, the PlutoSDR: one step to 0 Hz and few parts, but a DC spike and **I/Q imbalance**.
:::
:::{step} **Direct sampling**: no analog mixer, but a very fast ADC and a strong anti-alias filter.
:::

The three rows move the ADC, drawn in purple, closer to the antenna. The **superheterodyne** does most of its filtering and gain at one fixed IF, which works well for every station it tunes, but it needs two mixers, two LOs, and a preselector that removes the image before the first mixer.

The block diagram of our SDR goes from RF to 0 Hz in one step, which makes it a **direct-conversion**, or **zero-IF**, receiver; the PlutoSDR is one. Zero-IF needs few parts, but anything that leaks into the mixer output at 0 Hz lands in the middle of the band, one source of the DC spike that Lesson 5 shows, and two mixer paths that are not perfectly matched leave a faint mirror image of each signal, called **I/Q imbalance**.

A **direct-sampling** receiver has no analog mixer at all. A filter and an amplifier feed an ADC fast enough to digitize the RF band itself, and the mixing happens in software. That takes a very fast ADC and a filter that keeps out everything above half the sample rate, which would otherwise alias into the band (Lesson 5). Whatever the architecture, GNU Radio receives complex samples, so the flowgraph does not depend on how the radio produced them.
::::

::::{frame} The Sample Rate Sets How Much Spectrum We See
:::{present}
<img src="../../viz/img/L04-rate-window.svg"
     alt="A band of seven signals with a shaded window of width fs, marked in purple, centered on fLO, in teal. The window runs from fLO minus fs over 2 to fLO plus fs over 2. The three signals inside it are blue, and the four outside are faded"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Complex samples at $\class{q1}{f_s}$ show a band $\class{q1}{f_s}$ wide, centered on $\class{q2}{f^{}_{\mathrm{LO}}}$.
$$\class{q2}{f^{}_{\mathrm{LO}}} - \frac{\class{q1}{f_s}}{2} \ \text{ to }\ \class{q2}{f^{}_{\mathrm{LO}}} + \frac{\class{q1}{f_s}}{2}$$
:::
:::{step} At 2.4 MS/s we see 2.4 MHz of the FM band, twelve 200 kHz channels.
:::
:::{step} GNU Radio carries each sample in 8 bytes.
$$\begin{aligned} 8 \class{q1}{f_s} &= 8 \times 2.4\ \text{MS/s} \\ &= 19.2\ \text{MB/s} \end{aligned}$$
:::
:::{step} At 20 MS/s, which the PlutoSDR delivers only in a burst, that is 160 MB/s.
:::
:::{takeaway}
We set the sample rate a little above the signal's bandwidth, not at the radio's maximum.
:::

The sample rate $f_s$ sets how much spectrum we see at once. With complex samples, the window is $f_s$ wide, from $f^{}_{\mathrm{LO}} - f_s/2$ to $f^{}_{\mathrm{LO}} + f_s/2$. Lesson 5 shows why and what happens to signals outside it. A PlutoSDR at 2.4 MS/s sees 2.4 MHz of the FM band, twelve 200 kHz channels. Seeing the whole 20 MHz band at once takes 20 MS/s, which the PlutoSDR delivers only in a short burst. Near the edges of the window the radio's own filters begin to roll off, so the usable bandwidth is somewhat less than $f_s$, and the stations at the very ends of the band sit in that roll-off.

A higher rate also means more data. Inside GNU Radio each complex sample is two 32-bit floats, 8 bytes, so a flowgraph handles

$$8 f_s \ \text{bytes per second}$$

which is 19.2 MB/s at 2.4 MS/s and 160 MB/s at 20 MS/s. Every block processes every sample, and a laptop or a USB link that cannot keep up drops samples, which shows up as gaps in the plots and clicks in the audio. The right sample rate is a little more than the bandwidth of the signal we want, not the radio's maximum.
::::

::::{frame} SDR Window Explorer
:class: viz-frame

:::{depth}
The plot is a simulated band, and the shaded region is the part of it the chosen radio sees at its center frequency, the dashed teal line, and its sample rate. Start on the FM band with the PlutoSDR at 2.4 MS/s: three stations fit in the window. Raise the sample rate past 4 MS/s, the most the PlutoSDR's USB link streams without dropped samples, and the readout marks the rate as burst only. On the 2.4 GHz ISM band, 4 MS/s shows only a slice of one 20 MHz Wi-Fi channel. Raise the rate to about 20 MS/s, find the center frequency that puts one whole Wi-Fi channel in view, and watch the data rate into GNU Radio grow to 160 MB/s, which the PlutoSDR delivers only as a short burst.
:::

:::{present}
<iframe src="../../viz/sdr-window.html"
        width="100%" height="457"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="SDR window: the part of a simulated band that the PlutoSDR can see at a chosen center frequency and sample rate, streaming or in a burst, with the data rate into GNU Radio">
</iframe>
:::
::::

::::{frame} An ADC Rounds Every Sample and Clips the Largest Ones
:class: compare

:::{step} An $N$-bit **ADC** rounds each sample to the nearest of $2^N$ levels. Here $N = 3$, so there are 8.
<img src="../../viz/img/L04-adc-3bit.svg"
     alt="A sine wave through a 3-bit ADC: a coarse staircase in navy follows the dashed input, and the rounding error between them is shaded purple">
:::
:::{step} With 32 levels the rounding error, in purple, nearly disappears. More bits lower the converter's noise floor.
<img src="../../viz/img/L04-adc-5bit.svg"
     alt="The same sine wave through a 5-bit ADC: a fine staircase lies almost on top of the input, and the rounding error is too small to see">
:::
:::{step} The ADC cannot represent a signal above **full scale**, so it **clips** it.
<img src="../../viz/img/L04-adc-overload.svg"
     alt="A larger sine wave whose peaks pass full scale, the teal lines. The ADC output is flat at full scale, and the part of the wave that is cut off is shaded purple">
:::
:::{takeaway}
We measure levels against full scale in **dBFS**: 0 dBFS is full scale, and $-6$ dBFS is half of its amplitude.
:::

An ADC rounds each voltage to the nearest of $2^N$ levels between its negative and positive **full scale**: 4096 for the 12-bit PlutoSDR, 256 for an 8-bit radio. The first two figures use 3 and 5 bits so the steps are large enough to see. The rounding error acts like a small noise added to every sample, and finer steps mean less of it, so a radio with more bits has a lower floor. The span from the strongest signal the converter can take to that floor is its **dynamic range**, and it decides how weak a signal can be and still show up next to a strong one.

We measure signal levels against full scale in **dBFS**: 0 dBFS is full scale, and a signal at $-6$ dBFS has half the full-scale amplitude. The ADC cannot represent a signal above 0 dBFS, so it **clips** it, as in the third figure. The flowgraph below shows both limits on GNU Radio's plots.
::::

::::{frame} A Flowgraph Shows Both Limits
:class: figure-first

:::{present}
<img src="../../viz/img/L04-grc-adc.png"
     alt="GNU Radio Companion with the L4 flowgraph open: two Signal Sources, a strong tone at 300.7 kHz with amplitude 0.5 and a weak tone at minus 487.3 kHz, and a Noise Source feed an Add block, then a Multiply Const for the gain, a Throttle, and an embedded Python block named ADC with Bits 8, which feeds a QT GUI Frequency Sink and a QT GUI Time Sink. A QT GUI Chooser selects the bits and two QT GUI Ranges set the gain and the weak signal level"
     style="max-width: 1100px; max-height: 50vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We add a strong tone at $-6$ dBFS and a weak tone 64 dB below it.
:::
:::{step} **Multiply Const** applies the receiver's gain.
:::
:::{step} The **ADC** block clips at full scale and rounds to 8, 12, or 16 bits.
:::

The flowgraph `L04-adc-bits.grc` builds the receiver's problem from two tones. A strong tone at 300.7 kHz with amplitude 0.5, which is $-6$ dBFS, stands in for a nearby station, and a weak tone at $-487.3$ kHz, at $-70$ dBFS by default, stands in for a distant one. A Noise Source adds a very small noise floor. A **Multiply Const** applies the receiver's gain from a slider, in dB.

The **ADC** block is an Embedded Python Block, about 15 lines of code saved inside the `.grc` file. It clips $I$ and $Q$ to full scale, $\pm 1$, and rounds each to one of $2^N$ levels, with $N$ chosen from the bits menu: 12 for the PlutoSDR, and 8 and 16 for comparison. The frequency sink shows the spectrum after the ADC, and the time sink shows 64 output samples. The sink's 0 dB line is not full scale, so we read differences between levels on its plot, not absolute values.
::::

::::{frame} At 8 Bits the Weak Tone Is Lost among the Spurs
:class: figure-first

:::{present}
<img src="../../viz/img/L04-adc-8bit.png"
     alt="The L4 flowgraph running with 8 bits and 0 dB gain: the spectrum shows the strong tone near minus 15 dB at plus 0.3 MHz above a ragged floor of quantization noise and spurs between about minus 100 and minus 75 dB, with the tone at minus 0.49 MHz lost among the spurs; the time sink shows I and Q as sine waves of amplitude 0.5"
     style="max-width: 1100px; max-height: 50vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The ADC's rounding error fills the band with a ragged floor and spurs.
:::
:::{step} The highest spurs come within about 60 dB of the strong tone.
:::
:::{step} The weak tone, 64 dB down, does not stand out from them.
:::

With 8 bits and 0 dB gain, the strong tone stands near $-15$ dB on the sink's scale, and the ADC's rounding error fills the rest of the band with a ragged floor between about $-100$ and $-75$ dB. Because the input is a pure tone, much of that error repeats with the tone and shows up as discrete spurs rather than smooth noise. The highest of them come within about 60 dB of the strong tone.

The weak tone at $-0.49$ MHz is 64 dB below the strong one, about level with the spurs, so we cannot tell it from them, although nothing about the weak signal has changed. The time sink shows why the strong tone is safe: its peaks reach about 0.5, half of full scale.
::::

::::{frame} At 12 Bits the Weak Tone Stands above the Floor
:::{present}
<div>
<img src="../../viz/img/L04-adc-12bit.png"
     alt="The same flowgraph with 12 bits: the floor drops to about minus 118 dB and is smooth, the strong tone is unchanged near minus 15 dB, and the weak tone appears at minus 0.49 MHz near minus 79 dB, about 40 dB above the floor"
     style="max-width: 816px; max-height: 50vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
</div>
:::
:::{takeaway}
The floor drops about 20 dB, and the spurs are gone. The weak tone did not change, and it now stands about 40 dB above the floor.
:::

Switching the menu to 12 bits, the PlutoSDR's resolution, changes nothing about the input. The floor drops to about $-118$ dB and becomes smooth, and the weak tone appears at $-0.49$ MHz near $-79$ dB, about 40 dB above the floor. The extra bits did not make the weak signal stronger; they lowered the floor beneath it.

Lowering the weak-signal slider until the tone disappears shows how far below the strong tone a weak signal can sit on this radio. Switching to 16 bits lowers the floor again, but by less, because the Noise Source's noise now sits above the converter's own error and sets the floor. That is the situation a well-adjusted receiver aims for: the antenna's noise, amplified by the front end, should sit above the converter's own floor.
::::

::::{frame} Too Much Gain Creates False Signals
:class: figure-first

:::{present}
<img src="../../viz/img/L04-adc-clip.png"
     alt="The flowgraph with 8 bits and 12 dB gain: the time sink shows I and Q flat-topped at plus and minus 1, the strong tone has risen only to about minus 8 dB, and a large distortion product near minus 0.9 MHz reaches about minus 20 dB, with smaller spurs across the band"
     style="max-width: 1100px; max-height: 50vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} 12 dB of gain drives the strong tone 6 dB past full scale, so $I$ and $Q$ flatten at $\pm 1$.
:::
:::{step} The clipping creates false signals. The largest is near $-0.9$ MHz, where we sent nothing.
:::
:::{step} We raise the gain to lift weak signals, and stop before the strongest one reaches full scale.
:::

Raising the gain is the usual way to lift a weak signal out of the converter's floor, and it works only until the strongest signal reaches full scale. At 12 dB of gain the strong tone's amplitude would be 2, 6 dB above full scale. The time sink shows $I$ and $Q$ flattened at $\pm 1$, and the strong tone rises only about 7 dB on the spectrum instead of 12.

The clipping distorts the waveform, and the distortion appears as new signals. The largest, near $-0.9$ MHz, is about 12 dB below the strong tone, and smaller spurs spread across the band. On a real SDR these false signals look exactly like transmissions, which is how an overloaded receiver shows stations at frequencies where nothing transmits. The gain setting is a balance: high enough to lift weak signals above the converter's floor, and low enough to keep the strongest signal below full scale.
::::

::::{frame} Every Capture Starts with Three Settings
:class: compare

:::{step} **Range**: the signal sits inside 70 MHz to 6 GHz.
<img src="../../viz/img/L04-set-range.svg"
     alt="The tuning range from 70 MHz to 6 GHz as a blue bar, with FM at 100 MHz marked in purple inside it">
:::
:::{step} **Sample rate**: a little more than the signal's bandwidth. Past 4 MS/s, we record a burst.
<img src="../../viz/img/L04-set-rate.svg"
     alt="A signal inside a window of width fs, marked in purple, that is a little wider than the signal">
:::
:::{step} **Gain**: the strongest signal in the window stays below full scale.
<img src="../../viz/img/L04-set-gain.svg"
     alt="Three signals below the full-scale line, in teal. The strongest, in purple, comes close to the line without reaching it">
:::
:::{takeaway}
We set the gain last, against the strongest signal in the window, not the one we want.
:::

Every capture in this course starts with the same three choices on the PlutoSDR. For broadcast FM, a station about 200 kHz wide near 100 MHz, 2.4 MS/s is enough, and Lesson 5 does exactly that. A 20 MHz Wi-Fi channel at 2.4 GHz is within the tuning range but wider than the 4 MS/s the Pluto streams, so it takes a short burst capture at 20 MS/s or more. A signal the course generates never goes out on a real service's frequency: a flowgraph that transmits a test signal sends it at 915 MHz into a cable, or, if I say so, over the air at 915 MHz at low power. The PlutoSDR can receive it at the same time.

The gain comes last, set against the strongest signal in the window, not the one we want. A weak signal next to a strong one is where the PlutoSDR's 12 bits matter, and where an 8-bit radio needs a narrower window or a filter ahead of it to keep the strong signal out. Lesson 5 gives the procedure for setting the gain on a live PlutoSDR.
::::

::::{frame} Demo: Explore a Band on the PlutoSDR
:::{present}
<img src="../../viz/img/L04-demo-band.svg"
     alt="Simulated view of the FM band from 96.8 to 99.2 MHz. The spectrum shows four stations over a flat floor, and the waterfall below it shows each station as a vertical stripe. A third plot, with too much gain, shows three false stations, in purple, between the real ones"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} I run `L05-fm-spectrum.grc` on the PlutoSDR at 98 MHz.
:::
:::{step} The **spectrum** shows each station as a hump about 200 kHz wide, and the **waterfall** shows it as a stripe.
:::
:::{step} I drag the center frequency, and the stations slide across the display.
:::
:::{step} I raise the gain until false stations appear, and then back off until they disappear.
:::

Before building a receiver for a signal, we find it with a flowgraph that only looks. This is a demo I run with the Lesson 5 flowgraph, which cadets run themselves once GNU Radio is installed. A PlutoSDR Source at 2.4 MS/s feeds a spectrum and a waterfall, with sliders for the center frequency and the gain.

The figure simulates what the display shows. The top plot is the spectrum, 2.4 MHz wide around the center frequency, and the waterfall below it scrolls the same spectrum through time, so a station that stays on the air draws a steady vertical stripe. Each FM station is a stripe about 200 kHz wide. Drag the center frequency slider and the stripes slide across the display. Now raise the gain slider in steps and watch the noise floor and the strongest stations. At first the weak stations rise above the floor; past some setting, new stripes appear where nothing transmits, the clipping of the last flowgraph, now on a real radio. Back the gain off until they disappear. Lesson 7 adds the demodulator that plays a station, and the same look-first steps find a signal before every lab.
::::

::::{frame} Other SDR Software
:class: read-only

GNU Radio is the course's tool, and every lab step is a GNU Radio flowgraph. Standalone receivers are optional extras for a quick look on your own time; no lab depends on them.

| Program | What it is for |
| :-- | :-- |
| SDR Flex | my explore tool: spectrum, waterfall, demodulators, and decoders; runs in a browser |
| GQRX | a spectrum, waterfall, and AM/FM/SSB receiver built on GNU Radio |
| SDR++ | a cross-platform spectrum, waterfall, and receiver |
| SDR# (SDRSharp) | a Windows spectrum, waterfall, and receiver |
| SDRangel | a receiver and transmitter with many built-in demodulators |
| SigDigger | a signal analyzer for measuring unknown signals |
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L04-adc-bits.grc" download>L04-adc-bits.grc</a>: a strong and a weak tone through a simulated ADC, with menus and sliders for the bits, the gain, and the weak signal's level. No hardware needed.
- <a class="doc-link" href="../../notebooks/L04-adc-bits.ipynb" download>L04-adc-bits.ipynb</a>: the assignment notebook, two tones through a simulated ADC in Python.

Open the flowgraph from GRC's File menu, or run `gnuradio-companion L04-adc-bits.grc` from the radioconda prompt. The ADC block is an Embedded Python Block; GRC saves its code inside the `.grc` file, so it needs no other download. Install radioconda first; Lesson 5 walks through the install and hands out `L05-fm-spectrum.grc`, the PlutoSDR flowgraph of the demo.

This lesson follows Dr. Rogers's 2025 slides and these pages:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=What_Is_GNU_Radio" target="_blank" rel="noopener">GNU Radio wiki, What Is GNU Radio</a>
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=InstallingGR" target="_blank" rel="noopener">GNU Radio wiki, Installing GNU Radio</a>
- <a class="doc-link" href="https://pysdr.org/content/hardware.html" target="_blank" rel="noopener">PySDR, SDR Hardware</a>
- <a class="doc-link" href="https://pysdr.org/content/sampling.html" target="_blank" rel="noopener">PySDR, IQ Sampling</a>
- <a class="doc-link" href="https://pysdr.org/content/frequency_domain.html" target="_blank" rel="noopener">PySDR, Frequency Domain</a>
- <a class="doc-link" href="https://pysdr.org/content/pluto.html" target="_blank" rel="noopener">PySDR, PlutoSDR in Python</a>
::::

::::{frame} Summary
:class: read-only

An SDR mixes a band to 0 Hz and digitizes $I$ and $Q$. The sample rate sets the visible spectrum; the ADC's bits and the gain set how weak a signal can be near a strong one.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| SDR | filtering, mixing, demodulation, and decoding in software | one radio, many signals |
| PlutoSDR | the course radio: full duplex, 12 bits | 70–6000 MHz (extended mode), 4 MS/s streaming |
| Mixer | $f^{}_{\mathrm{LO}} + \Delta$ comes out at $\Delta$ | center frequency = $f^{}_{\mathrm{LO}}$ |
| $I$ and $Q$ | two mixers 90° apart | tell $+\Delta$ from $-\Delta$ |
| Architectures | superhet, zero-IF, direct sampling | the PlutoSDR is zero-IF; FM IF 10.7 MHz |
| Sample rate | window $f_s$ wide | $8 f_s$ bytes per second in GNU Radio |
| ADC bits | more bits, lower floor | 8 bits: 256 levels; 12 bits: 4096 |
| Clipping | strongest signal above 0 dBFS | false signals across the band |
::::

::::{frame} Assignment: Change the Bits and the Gain
:class: figure-first

:::{present}
<img src="../../viz/img/L04-assignment.svg"
     alt="The first plot the notebook draws, at 12 bits and 0 dB of gain. On the left is the spectrum after the ADC, with the strong tone at minus 6 dBFS and the weak tone at minus 60 dBFS, each marked by a purple triangle, over a flat floor. On the right is the I output, a sine wave that reaches half of full scale"
     style="max-width: 1100px; max-height: 38vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Run <a href="../../notebooks/L04-adc-bits.ipynb" download>the notebook</a>. It sends two tones through a 12‑bit ADC.
:::
:::{step} Use fewer bits until you lose the weak tone.
:::
:::{step} Make the weak tone weaker, and use more bits to bring it back.
:::
:::{step} Raise the gain until false tones appear.
:::
:::{takeaway}
Upload the notebook to the autograder, then answer two questions about what you saw.
:::

This assignment repeats the bits and gain experiment from class in Python, with two different tones. You do not need GNU Radio or a PlutoSDR for it. The notebook already draws the spectrum and the ADC's output, and each part changes a line or two of a cell that works. There is nothing to derive.

- <a class="doc-link" href="../../notebooks/L04-adc-bits.ipynb" download>L04-adc-bits.ipynb</a>: open it in your own Jupyter setup. It needs only NumPy and Matplotlib, and its first cell tells you if either one is missing.
- <a href="https://colab.research.google.com/github/livethisdream/ece448/blob/main/book/extras/notebooks/L04-adc-bits.ipynb" target="_blank" rel="noopener">Open it in Google Colab</a> if your setup is not working. Save a copy there before you close it.

Run the cells from top to bottom, and leave each part at the setting that answers its question. The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save the notebook and upload the `.ipynb` file. An autograder checks the settings you left in each part and tells you which parts to look at again. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, with your own plots as evidence, and include a documentation statement that covers both submissions.
   - A tone shows up on your SDR. How would you prove it's real and not made by your own receiver?
   - A weak signal and a strong one are in the same window. You can have four more bits in the ADC, or a filter ahead of the ADC that removes the strong signal. Which would you choose, and what would make you change your mind?

**Generative AI: Level 3** (syllabus, Generative AI). Change the code and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Lesson 5 installs GNU Radio and builds the first flowgraphs.
- It shows complex sampling, aliasing, and gain on a live PlutoSDR.
:::

Today we followed a signal from the antenna through the front end, the mixer and LO, and the ADCs to the host, and we saw how the sample rate and the ADC's bits limit what a capture can show. Checking the PlutoSDR's tuning range, sample rate, and gain against the signal is the first step of every lab.

Lesson 5 picks up where the ADC leaves off. It installs radioconda, builds a flowgraph from a signal source and then from a real PlutoSDR, and shows complex sampling, aliasing, the DC spike, and the gain setting on GNU Radio's plots. Before Lesson 5, download `L04-adc-bits.grc` so it is ready to open once you install GNU Radio.
::::
