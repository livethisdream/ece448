---
frame_view: true
---

# L5 - GNU Radio Introduction

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">GNU Radio Introduction</h1>

<div class="title-rule"></div>

Today we install GNU Radio, build a first flowgraph, and use it to receive the FM band.

Module 2: SDR & GNU Radio Foundations · Lesson 5

<div class="title-hero"><img src="../../viz/img/L05-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '2'; counter-reset: lo 2">
  <li>I can install GNU Radio and use GNU Radio Companion (GRC) to build, inspect, and run a basic flowgraph.</li>
  <li>I can capture a real RF signal using an SDR and interpret its time- and frequency-domain representations.</li>
</ol>
::::

::::{frame} Control the Radio with a Flowgraph
:class: figure-first

:::{present}
<img src="../../viz/img/L05-grc-tone.png"
     alt="GNU Radio Companion with the L5 tone flowgraph open: an Options block, a samp_rate variable, a QT GUI Range for the tone frequency, and a Signal Source feeding a Throttle that feeds a QT GUI Time Sink and a QT GUI Frequency Sink"
     style="max-width: 1000px; max-height: 44vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **source** makes the samples. Here it is the Signal Source, which makes a tone.
:::
:::{step} The samples pass through processing blocks. Here there is one, the Throttle.
:::
:::{step} A **sink** ends the flowgraph. Here it is two plots, one in time and one in frequency.
:::
:::{step} We press Run, and **GNU Radio Companion** (GRC) writes a Python program from the diagram and runs it.
:::

Lesson 4 followed a signal from the antenna through the SDR's front end to the analog-to-digital converter. Everything after that point is software, and in this course the software is **GNU Radio**. A GNU Radio program is a **flowgraph**: samples come out of a **source**, such as an SDR or a signal generator, pass through processing blocks, and end in a **sink**, such as a plot, a speaker, or a file. **GNU Radio Companion** (GRC) is the graphical editor we use to draw flowgraphs. When we press run, GRC writes a Python program from the diagram and runs it.

The figure is the first flowgraph of this lesson, opened in GRC: a signal source that makes a tone, a throttle that sets its pace, and two plots that show it in time and in frequency. Every flowgraph in the course, up to the ADS-B and AIS decoders of Module 6, is built from the same pieces.
::::

::::{frame} Install With Radioconda
:class: figure-first

:::{present}
<img src="../../viz/img/L05-grc-window.png"
     alt="The GNU Radio Companion window after File, New, QT GUI: a toolbar with a Run button, a canvas holding an Options block and a samp_rate variable, and the block library in a list on the right"
     style="max-width: 960px; max-height: 40vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Radioconda** installs GNU Radio 3.10, GRC, and the PlutoSDR's drivers in one step, on Windows, macOS, or Linux.
:::
:::{step} On Windows, we also install Analog Devices' USB driver for the Pluto, once.
:::
:::{step} We open GRC. The canvas is on the left, and the block library is on the right.
:::
:::{step} We run the three checks in "Verify the Install" before Assignment 5B.
:::

The course standard is **radioconda**, a packaged installer built on the conda package manager that the GNU Radio project recommends for Windows and macOS. One installer brings GNU Radio 3.10, GNU Radio Companion, and the PlutoSDR's libraries (libiio and libad9361) and GNU Radio blocks, along with drivers for many other radios and SoapySDR, which lets one GNU Radio block talk to many kinds of hardware. Download the installer for your operating system from the <a href="https://github.com/ryanvolz/radioconda" target="_blank" rel="noopener">radioconda releases page</a> and accept the defaults.

On Windows, the PlutoSDR also needs Analog Devices' USB driver installed once, from the <a href="https://wiki.analog.com/university/tools/pluto/drivers/windows" target="_blank" rel="noopener">PlutoSDR Windows driver page</a>; without it the Pluto appears only as a USB drive. The next frame lists the commands that confirm each piece works.
::::

::::{frame} Verify the Install
:class: read-only

Open the radioconda prompt (on Windows, "Radioconda Prompt" in the Start menu; on macOS and Linux, a terminal) and run each command. Each line names what a working result looks like.

| Command | Checks | A working result |
| :-- | :-- | :-- |
| `gnuradio-companion` | GRC itself | the GRC window opens |
| `iio_info -s` | the PlutoSDR on USB | Windows and Linux: an entry for your radio with a `usb:` URI, and often an `ip:` one; macOS: a `usb:` URI only, until the NCM switch |
| `iio_attr -a -c ad9361-phy altvoltage0 frequency_available` | extended-frequency mode | `[70000000 1 6000000000]`: 70 MHz to 6 GHz |

A Pluto that reports `[325000000 1 3800000000]` on the `iio_attr` line is still in its stock 325 MHz to 3.8 GHz mode; bring it to EI, where it takes a minute to switch. A command that reports no device usually means a USB driver problem or a cable that carries power but not data.
::::

::::{frame} Build Your First Flowgraph
:::{present}
<img src="../../viz/img/L05-grc-first.png"
     alt="Top, the GRC canvas: an Options block and a samp_rate variable of 32k above a Signal Source wired to a Throttle wired to a QT GUI Time Sink. Bottom, its running window: I and Q of a 1 kHz tone against time, for 8 ms"
     style="max-width: 540px; max-height: min(52vh, 92vw); width: 100%; display: block; margin: 0 auto;">
:::
:::{step} File, New, QT GUI starts a flowgraph with an **Options** block and a `samp_rate` variable.
:::
:::{step} We add a **Signal Source**, a **Throttle**, and a **QT GUI Time Sink**, and wire each output to the next input.
:::
:::{step} We press Run, and a window opens with the tone on a time plot.
:::
:::{takeaway}
The Throttle limits a flowgraph with no hardware to `samp_rate` samples per second. With an SDR, the hardware sets the pace, so we leave it out.
:::

This follows the wiki's "Your First Flowgraph." Every flowgraph starts with an **Options** block, which sets the flowgraph's title, the name of the Python file GRC generates, and the kind of window it opens; "QT GUI" gives the windows with plots and sliders we use all semester. Add a Signal Source, a Throttle, and a QT GUI Time Sink, connect them in that order by clicking an output port and then the input port it feeds, and press run: a window opens with the tone on the time plot. Then add a **QT GUI Frequency Sink** off the same throttle output to see the tone in frequency too.

A flowgraph with real hardware runs at the rate the hardware delivers samples. A flowgraph with no hardware, like a signal source feeding a plot, has nothing to slow it down and would use a whole processor core computing samples as fast as it can. The **Throttle** block limits it to `samp_rate` samples per second. Use one only when no hardware block sets the pace; with an SDR in the flowgraph, a throttle is unnecessary and can cause dropped samples.
::::

::::{frame} A Complex Tone Has One Spike
:class: figure-first

:::{present}
<img src="../../viz/img/L05-tone-1k.png"
     alt="The L5 tone flowgraph running with the Tone frequency slider at 1000 Hz: the time sink shows I as a cosine and Q as a sine a quarter cycle behind, eight cycles in 8 ms; the frequency sink shows a single spike at plus 1 kHz"
     style="max-width: 900px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The time sink plots $I$, a cosine, and $Q$, a sine a quarter cycle behind it.
:::
:::{step} The window is 8 ms long and holds eight cycles, as it should at 1 kHz.
:::
:::{step} The frequency sink shows one spike, at $+1$ kHz. A real cosine would show a second one at $-1$ kHz.
:::
:::{takeaway}
With complex samples, an SDR can tell a signal above its tuned frequency from one below.
:::

The tone flowgraph runs at `samp_rate` = 32 kHz with `freq` at 1 kHz. The time sink plots the real and imaginary parts, $I$ and $Q$, as two traces: $I$ is a cosine and $Q$ is a sine, a quarter cycle behind it, which is the point $e^{j2\pi ft}$ going around the unit circle of Lesson 3. The 8 ms window holds eight cycles, as it should at 1 kHz.

The frequency sink shows the same signal as a single spike at $+1$ kHz. There is no spike at $-1$ kHz. A real cosine would have one at each, but a complex tone is not a cosine: it rotates in one direction, and the sign of its frequency says which. That is why an SDR delivers complex samples: it can tell a signal 100 kHz above its tuned frequency from one 100 kHz below.
::::

::::{frame} Real Has Two, Complex Has One
:class: figure-first

:::{present}
<img src="../../viz/img/L05-euler.svg"
     alt="Three spectra in a row, as a sum. The cosine has a spike of one half at plus f, in purple, and one half at minus f, in teal. The j sine has one half at plus f and minus one half at minus f. Their sum, the complex tone, has one spike of height 1 at plus f; at minus f the two halves cancel"
     style="max-width: 900px; max-height: 26vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A real sample is one number, and a complex sample is two, $I + jQ$. With $\theta = 2\pi ft$, **Euler's identity** links them.
$$e^{j\theta} = \cos\theta + j\sin\theta$$
:::
:::{step} A real cosine is two complex tones, so it has two spikes.
$$\cos\theta = \class{q1}{\tfrac12 e^{j\theta}} + \class{q2}{\tfrac12 e^{-j\theta}}$$
:::
:::{step} So is $j$ times a sine, but its $-f$ half is negative. Add them: the $-f$ halves cancel, and one spike is left.
$$j\sin\theta = \class{q1}{\tfrac12 e^{j\theta}} - \class{q2}{\tfrac12 e^{-j\theta}}$$
:::
:::{takeaway}
From $I$ alone, $+1$ kHz and $-1$ kHz look the same. $Q$ tells them apart.
:::

A **real** signal is one number per sample, such as the voltage on a wire. A **complex** signal is two numbers per sample, $I$ and $Q$, which we write as one, $I + jQ$. **Euler's identity** connects the two kinds:

$$e^{j2\pi ft} = \cos(2\pi ft) + j\sin(2\pi ft)$$

A tone at $-f$ turns the other way. The cosine keeps its sign and the sine changes its sign:

$$e^{-j2\pi ft} = \cos(2\pi ft) - j\sin(2\pi ft)$$

Add the two equations and the sines cancel. Subtract them and the cosines cancel:

$$\begin{aligned} e^{j2\pi ft} + e^{-j2\pi ft} &= 2\cos(2\pi ft) \\ e^{j2\pi ft} - e^{-j2\pi ft} &= 2j\sin(2\pi ft) \end{aligned}$$

Divide each by 2 to get the cosine and the $j$ sine of the slide, which writes $\theta$ for $2\pi ft$. Each is a pair of complex tones, one at $+f$ and one at $-f$, and each complex tone is one spike in the spectrum. A real cosine therefore always shows two spikes, each half as tall. In our tone, $I$ is the cosine and $Q$ is the sine, so the two pairs add: the halves at $+f$ make one full spike, and the halves at $-f$ cancel.

A real signal always has this mirror image, because nothing in one number per sample says which way the tone turns. To see it in GRC, change the Signal Source's Output Type to Float, put a Float To Complex block after it, and run the flowgraph again: a second spike appears at $-1$ kHz.
::::

::::{frame} A Slider Changes a Variable
:::{present}
<img src="../../viz/img/L05-grc-range.png"
     alt="The properties of two blocks in GRC. The QT GUI Range has ID freq, label Tone frequency (Hz), type float, default 1000, start minus 48000, stop 48000, and step 250. The Signal Source has output type complex, sample rate samp_rate, waveform Cosine, and frequency freq"
     style="max-width: 540px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **Variable** names a number that many blocks share. Every block here takes its sample rate from `samp_rate`.
:::
:::{step} A **QT GUI Range** is a variable with a slider. We give it the ID `freq` and set its start, stop, and step.
:::
:::{step} We type `freq` into the Signal Source's Frequency.
:::
:::{step} We press Run and drag the slider, and the tone moves on both plots.
:::
:::{takeaway}
Any block parameter can be a Python expression, so a slider can control any setting we want to turn.
:::

This is the wiki's "Python Variables in GRC," "Variables in Flowgraphs," and "Runtime Updating Variables." Any block parameter can be a Python expression, and a **Variable** block gives a name to a value that several blocks share. The sample rate is the most important one, and by convention we call it `samp_rate`; change it in one place and every block that uses it follows. Try it: change `samp_rate` from its default 32000 to 64000, watch both sinks rescale, and set it back.

A **QT GUI Range** is a variable with a slider. Add one with ID `freq`, from $-48000$ to $48000$, type `freq` into the Signal Source's frequency, and run. Dragging the slider moves the tone while the flowgraph runs, which is how every flowgraph in this course exposes the settings we want to turn.
::::

::::{frame} Port Colors Show Data Types
:::{present}
| Color | Type | Bytes/sample |
| :-- | :-- | :-: |
| <span style="display:inline-block;width:0.9em;height:0.9em;border-radius:2px;vertical-align:-0.1em;background:#2196f3"></span> blue | complex | 8 |
| <span style="display:inline-block;width:0.9em;height:0.9em;border-radius:2px;vertical-align:-0.1em;background:#f57c00"></span> orange | float | 4 |
| <span style="display:inline-block;width:0.9em;height:0.9em;border-radius:2px;vertical-align:-0.1em;background:#009688"></span> green | int | 4 |
| <span style="display:inline-block;width:0.9em;height:0.9em;border-radius:2px;vertical-align:-0.1em;background:#ffeb3b"></span> yellow | short | 2 |
| <span style="display:inline-block;width:0.9em;height:0.9em;border-radius:2px;vertical-align:-0.1em;background:#d500f9"></span> purple | byte | 1 |
:::
:::{step} A **complex** sample is a pair of 32-bit floats, $I$ and $Q$, so it takes 8 bytes. An SDR produces these.
:::
:::{step} A **float** is one 32-bit value. Audio in GNU Radio is float.
:::
:::{step} The integer types carry bits and symbols in later lessons.
:::
:::{step} Most blocks have a type setting, and changing it changes the color of their ports.
:::

This is the wiki's "Signal Data Types." Each block port carries one data type, and GRC colors the port to show which. A **complex** sample is a pair of 32-bit floats, the $I$ and $Q$ of Lesson 3, so it takes 8 bytes; a **float** is one 32-bit value; and the integer types carry bits and symbols in later lessons; audio in GNU Radio is float.
::::

::::{frame} Connected Ports Must Match
:class: compare

:::{step} A blue complex output feeds an orange float input. GRC draws the arrow in red and does not run.
<img src="../../viz/img/L05-grc-mismatch.png"
     alt="GRC canvas: the Throttle's blue complex output wired to a QT GUI Time Sink's orange float input. The arrow is red"
     style="max-width: 700px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Complex to Float** splits $I$ and $Q$ into two float streams, and the sink takes one on each input.
<img src="../../viz/img/L05-grc-convert.png"
     alt="GRC canvas: the Throttle's blue output feeds a Complex To Float block, whose two orange outputs, re and im, feed the two inputs of a float QT GUI Time Sink. Every arrow is black"
     style="max-width: 800px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
A red arrow is the most common error in a first flowgraph. Change a block's type, or put a conversion block between the two.
:::

This is the wiki's "Converting Data Types." Two connected ports must have the same type. When they do not, GRC draws the connection in red and refuses to run, which is the most common error in a first flowgraph. Most blocks have a type setting that changes their port color, and conversion blocks sit between types when we need both. Try it on the tone flowgraph: add a second Time Sink with its type set to float and see the red arrow, then set that sink's Number of Inputs to 2, insert **Complex to Float**, and connect its two outputs to the two sink inputs. The plot shows $I$ and $Q$ as separate traces, the same two curves the complex sink drew. Packing bits, vectors, and hierarchical blocks, the next wiki tutorials, come back in later lessons.
::::

::::{frame} Complex Sampling and Aliasing
:class: figure-first

:::{present}
<img src="../../viz/img/L05-tone-alias.png"
     alt="The same flowgraph with the slider at 20 kHz, beyond half the 32 kHz sample rate: the frequency sink shows the spike at minus 12 kHz"
     style="max-width: 900px; max-height: 34vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Complex samples at rate $f_s$ represent $-f_s/2$ to $+f_s/2$. At 32 kHz that is $\pm16$ kHz, the width of this plot.
:::
:::{step} A tone outside the plot **aliases**: it moves by whole steps of $f_s$ until it lands inside.
$$f_\text{alias} = f - f_s\ \text{round}\!\left(\frac{f}{f_s}\right)$$
:::
:::{step} The slider asks for 20 kHz. Since $20/32 = 0.625$ rounds to 1, the tone moves down once.
$$20 - 32(1) = -12\ \text{kHz}$$
:::
:::{takeaway}
Real samples have no negative side, so a real tone **folds** to $\lvert f_\text{alias}\rvert$, which is 12 kHz here.
:::

A complex sample stream at rate $f_s$ can represent any frequency from $-f_s/2$ to $+f_s/2$, a band $f_s$ wide. That is twice what real samples at the same rate can show, because real samples cannot tell positive from negative frequencies and so represent only 0 to $f_s/2$. Lesson 4's SDRs all sample complex for that reason: a PlutoSDR at 2.4 MS/s shows 2.4 MHz of spectrum at once.

A tone outside the window does not disappear. Its samples are identical to those of a tone $f_s$ higher or lower, so it **aliases** into the window: add or subtract $f_s$ until it lands between $-f_s/2$ and $+f_s/2$. The formula does that in one step, because $\text{round}(f/f_s)$, the nearest whole number to $f/f_s$, counts how many times to subtract $f_s$:

| We ask for | $f/f_s$ at 32 kHz | Rounds to | Appears at |
| :-- | :-- | :-- | :-- |
| 20 kHz | 0.625 | 1 | $20 - 32 = -12$ kHz |
| $-20$ kHz | $-0.625$ | $-1$ | $-20 + 32 = +12$ kHz |
| 40 kHz | 1.25 | 1 | $40 - 32 = +8$ kHz |
| 75 kHz | 2.34 | 2 | $75 - 64 = +11$ kHz |

Real samples cannot show which side of 0 Hz the tone is on, so we take the absolute value: a real tone at 20 kHz **folds** to 12 kHz. A tone exactly at $+f_s/2$ lands on the window's edge, and the frequency sink shows it at $-f_s/2$. An SDR's filters remove most out-of-band signals before the converter for exactly this reason, and a strong signal that leaks through anyway appears at a frequency where nothing is transmitting.
::::

::::{frame} Sampling Wheel
:class: viz-frame

:::{depth}
The left panel plots the tone's last eight samples on the unit circle, one new sample about every half second, so we can watch which way it turns. The right panel marks where the tone appears on the frequency axis, with the band the samples can represent shaded. Start at 4 kHz: eight samples per cycle, turning counterclockwise, a spike at $+4$ kHz. Raise the frequency past 16 kHz, half the sample rate, and watch the wheel reverse: each sample has advanced more than half a turn, which looks the same as a smaller step backward, and the spike jumps to the negative side. The dashed purple line stays at the frequency we asked for, and the teal spike marks where the tone appears. Then switch to real samples. A real signal cannot turn in either direction, so it shows a spike and its mirror image, and a tone and its alias become indistinguishable.
:::

:::{present}
<iframe src="../../viz/sampling-wheel.html"
        width="100%" height="407"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Sampling wheel: a tone's samples on the unit circle and its position on the frequency axis, for complex or real sampling at 32 kHz, showing aliasing past half the sample rate">
</iframe>
:::
::::

::::{frame} Connect the PlutoSDR
:::{present}
<img src="../../viz/img/L05-pluto-ports.svg"
     alt="A line drawing of the PlutoSDR's two ends. SMA end: TX on the left, RX on the right, where the antenna goes. USB end: the data and power port, where the laptop's cable goes, and a power-only port."
     style="max-width: 480px; max-height: min(50vh, 74vw); width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The antenna goes on the <span class="q1">RX</span> port.
:::
:::{step} The USB cable goes on the middle micro-USB port, which carries <span class="q2">data</span>. The one at the end carries only power.
:::
:::{step} The PlutoSDR Source opens the radio at `ip:192.168.2.1`. A Mac needs one extra step first.
:::
:::{step} Course Plutos tune 70 MHz to 6 GHz, so the FM band is in range.
:::
:::{takeaway}
Only one flowgraph can stream from the Pluto at a time, so stop one before starting the next.
:::

The PlutoSDR has two SMA connectors, TX and RX, and two micro-USB ports: the middle one carries data and power, and the one at the end carries power only. Screw an antenna onto RX, the course's broadband whip if you have one; the two small antennas that ship with the Pluto are cut for the cellular bands and show only the strongest FM stations. Connect the data port to the laptop. The Pluto appears as a small USB network adapter, and every course flowgraph's PlutoSDR Source opens it at the URI `ip:192.168.2.1`. How that works depends on the laptop:

| Laptop | Setup | URI in the PlutoSDR Source |
| :-- | :-- | :-- |
| Windows | install Analog Devices' PlutoSDR USB driver once | `ip:192.168.2.1` |
| Linux | nothing to install | `ip:192.168.2.1` |
| macOS | the Pluto's default USB-Ethernet mode, RNDIS, does not work; switch the Pluto to NCM mode once (see ADI's PlutoSDR wiki, USB Ethernet mode), or use the `usb:` URI | `ip:192.168.2.1` after the switch, or the `usb:` URI that `iio_info -s` prints |


Out of the box a Pluto tunes 325 MHz to 3.8 GHz, which misses broadcast FM. The course Plutos are set to extended-frequency mode, which tunes 70 MHz to 6 GHz; the `iio_attr` line in the Verify table confirms it. Only one flowgraph can stream from the Pluto at a time, so stop one before starting the next.
::::

::::{frame} Aside: A Second Port Pair
:class: read-only doc-links

The Pluto's radio chip can run two receivers and two transmitters, but only one of each reaches the SMA connectors. On a Pluto marked Rev C or later, the second pair is inside the case, on small U.FL connectors. Two receivers that share one clock can compare the same signal at two antennas, which is how a radio finds a signal's direction.

You can use the second pair, but nothing in this course needs it. It takes three things:

- **Hardware**: open the case and attach U.FL-to-SMA cables to the second connectors.
- **Firmware**: switch the Pluto to its two-channel mode, `2r2t`, from its command line.
- **GNU Radio**: use the FMComms2/3/4 Source with RX2 Enabled set to True, which adds a second output. The PlutoSDR Source shows only the first receiver.

Ask me before you open a Pluto the course issued you. Analog Devices' guide gives the commands and the firmware version they need: <a class="doc-link" href="https://analogdevicesinc.github.io/documentation/solutions/platforms/pluto/setup/hacking.html" target="_blank" rel="noopener">Expand the Frequency and RF Ports</a>.
::::

::::{frame} A Real Signal in GRC
:class: figure-first

:::{present}
<img src="../../viz/img/L05-grc-fm.png"
     alt="GNU Radio Companion with the L5 FM flowgraph open: a PlutoSDR Source at 2.4 MS/s with manual gain, tuned by a center-frequency slider, feeding a QT GUI Sink, with a disabled SigMF Sink below and a DC tracking check box above"
     style="max-width: 1000px; max-height: 37vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **PlutoSDR Source** replaces the Signal Source and the Throttle. We set its center frequency, sample rate, and gain.
:::
:::{step} The display spans $f_c \pm f_s/2$, which is 2.4 MHz of the FM band at once.
:::
:::{step} The gray **SigMF Sink** is disabled. We enable it to record.
:::
:::{takeaway}
An SDR hands us $f_s$ of spectrum centered on $f_c$, and everything we do to it is a block.
:::

The second flowgraph replaces the signal source with a PlutoSDR. The **PlutoSDR Source** block has three settings that matter today: the **LO frequency**, the center frequency $f_c$ the radio tunes to; the **sample rate** $f_s$ it digitizes at, 2.4 MS/s, well below the few MS/s its USB 2.0 link streams without dropping samples (<a href="https://pysdr.org/content/pluto.html" target="_blank" rel="noopener">PySDR, PlutoSDR</a>); and the **gain**, set to Manual so a slider controls it. Its output is the same complex stream as the tone flowgraph's, so the plots work unchanged. We give the **QT GUI Sink** the center frequency so its axis reads in real frequencies, from $f_c - f_s/2$ to $f_c + f_s/2$. At 2.4 MS/s centered on 100.1 MHz, the display spans 98.9 to 101.3 MHz, enough to see several FM stations at once; drag the center frequency slider through 88 to 108 MHz to find the tallest one.

We disabled the SigMF Sink below, so GRC draws it in gray. Enabling it records every sample to a pair of files, which the last part of this lesson reads in Python. There is no throttle here: the PlutoSDR delivers samples at exactly 2.4 MS/s, so the hardware sets the pace. An optional RTL-SDR also works in place of the Pluto, with the Soapy RTLSDR Source at the same 2.4 MS/s.
::::

::::{frame} Read the Spectrum Plots
:::{present}
<img src="../../viz/img/L05-fm-band-sim.svg"
     alt="Simulated view of the FM band around 100.1 MHz: four stations at 99.3, 99.9, 100.3, and 100.9 MHz, each about 200 kHz wide, a narrow DC spike at the 100.1 MHz center, and a flat noise floor; below it a waterfall showing the stations as vertical bands that wander slightly over time"
     style="max-width: 620px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Each FM station is about 200 kHz wide and sits on an odd tenth of a megahertz.
:::
:::{step} The flat <span class="q2">noise floor</span> runs between the stations. Their heights differ by tens of dB, from distance and power.
:::
:::{step} The <span class="q1">DC spike</span> at the center is the receiver's own offset, not a signal.
:::
:::{step} The **waterfall** stacks the spectrum over time, newest at the top. A darker color is more power.
:::
:::{takeaway}
DC tracking subtracts the offset, but it can also remove part of a signal at the center. Tune a little off the station.
:::

The figure is a simulation of what the flowgraph shows, so we know what to look for before Assignment 5B; Assignment 5B replaces it with the real band. The **frequency display** on top averages the spectrum. US broadcast FM stations sit on the odd tenths of a megahertz from 88.1 to 107.9 MHz, and each occupies about 200 kHz. Their heights differ by tens of dB because the stations are at different distances and powers, which is Lesson 2's link budget in action. The flat region between them is the noise floor.

The **waterfall** below stacks the spectrum over time, newest at the top, with color for power; the figure uses darker blue for more power, and GNU Radio uses its own color scale. A steady carrier is a straight vertical line, a station's audio makes its band wander, and a burst transmitter, such as a key fob, appears as short dashes. The thin line exactly at the center frequency is the **DC spike**: a small offset in the receiver's own mixer and converter that looks like a signal at 0 Hz. Every zero-IF SDR makes one. The PlutoSDR's DC tracking, the flowgraph's **DC tracking** check box, subtracts its estimate of that offset, and the check box turns the tracking on and off. Tracking can also eat into a signal that sits right at 0 Hz, so either way tune a little off a signal of interest rather than directly onto it.
::::

::::{frame} Setting the Gain
:class: compare

:::{step} With too little gain, the weakest station barely clears the <span class="q2">converter floor</span>.
<img src="../../viz/img/L05-gain-low.svg"
     alt="Simulated FM band at too little gain: the noise floor lies on the converter floor and the weakest station barely shows above it"
     style="max-width: 420px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We raise the gain until the noise floor lifts a few dB, and stop there.
<img src="../../viz/img/L05-gain-ok.svg"
     alt="Simulated FM band at about the right gain: the noise floor is a few dB above the converter floor and all four stations stand clear"
     style="max-width: 420px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} With too much gain, the converter clips, and <span class="q1">spurs</span> appear where nothing transmits.
<img src="../../viz/img/L05-gain-high.svg"
     alt="Simulated FM band at too much gain: the strongest station flattens near full scale, the floor rises and turns uneven, and spurs appear between the stations"
     style="max-width: 420px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
No single setting shows a strong local station and a weak distant one well.
:::

The RF gain sets how loud the signal is when it reaches the analog-to-digital converter, and both extremes hurt. Too little gain leaves weak signals below the converter's own noise, so they never appear. Too much drives strong signals past the top of the converter's range, and the clipping creates false signals, spurs and copies of strong stations at frequencies where nothing transmits. A useful procedure: start low, raise the gain until the noise floor on the display rises by a few dB, which means the antenna's noise now dominates the converter's, and stop there.

The PlutoSDR's 12-bit converter gives a wider span from its own noise to full scale than an 8-bit radio, but the span is still finite. A strong local station and a distant weak one can differ by more than that span, which is why no single gain setting shows both well. Lesson 4's quantizer flowgraph showed the same thing with two tones. The PlutoSDR Source also offers automatic gain, Slow Attack, which holds the strongest signal below full scale on its own; we keep Manual here so the slider shows the trade-off.
::::

::::{frame} Recording IQ
:class: figure-first

:::{present}
<img src="../../viz/img/L05-iq-bytes.svg"
     alt="The byte layout of fm_capture.sigmf-data: I0, Q0, I1, Q1 and so on, each a 4-byte float, one sample 8 bytes, no header; beside it the fm_capture.sigmf-meta card listing datatype cf32_le, sample_rate, and frequency"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A SigMF Sink writes every complex sample as two 4-byte floats, $\class{q1}{I}$ then $\class{q2}{Q}$, with no header.
:::
:::{step} Each sample is 8 bytes, so each second of recording holds $8 f_s$ bytes.
$$\begin{aligned} 8 f_s &= 8 \times 10^6 \\ &= 8\ \text{MB at 1 MS/s} \end{aligned}$$
:::
:::{step} A small meta file beside the samples holds the datatype, the sample rate, and the center frequency.
:::
:::{takeaway}
The pair is **SigMF**, the format of every recording in this course. We can replay one through a receiver as often as we need.
:::

Enabling the SigMF Sink writes every complex sample to `fm_capture.sigmf-data` as two 32-bit floats, $I$ then $Q$, with no header. A recording therefore fills $8 f_s$ bytes every second: at 1 MS/s that is $10^6 \times 8 = 8$ MB per second, so a 10 s capture is 80 MB. Samples alone are useless without the sample rate and the center frequency used to capture them, so the sink also writes `fm_capture.sigmf-meta`, a short text file that names the datatype (`cf32_le`), the sample rate, and the center frequency. That pair is **SigMF**, the course's recording format: every recording you download or make in this course is one. The sink writes the meta file when the flowgraph starts, so set the center frequency before you press Run. GRC outlines the block in orange because GNU Radio 3.10 marks it deprecated, but the block records correctly.

A recording turns a live signal into data we can replay. A **SigMF Source** block plays the samples back into any flowgraph, so we can develop a receiver against the same capture repeatedly instead of waiting for a transmitter. Most of the decoders in Module 6 start that way.
::::

::::{frame} Read a Recording in NumPy
:::{present}
<img src="../../viz/img/L05-psd-sim.png"
     alt="Simulated: L05-psd.py's plot of L07-fm-test.sigmf-data, power spectral density against frequency from 98.8 to 101.2 MHz, with a station at 99.5 MHz and a stronger one at 100.3 MHz over a flat floor"
     style="max-width: 620px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} One line reads the samples into a complex array.
```python
x = np.fromfile(
    "fm_capture.sigmf-data",
    dtype=np.complex64)
```
:::
:::{step} Their mean square is the average power, in dB relative to full scale.
```python
10*np.log10(np.mean(np.abs(x)**2))
```
:::
:::{step} An FFT gives the spectrum, and `fftshift` puts 0 Hz in the middle.
```python
np.fft.fftshift(np.fft.fft(x[:2048]))
```
:::
:::{takeaway}
GNU Radio reads the same file: a **SigMF Source** plays it into any flowgraph.
:::

```python
x = np.fromfile("fm_capture.sigmf-data", dtype=np.complex64)
power_dbfs = 10*np.log10(np.mean(np.abs(x)**2))
X = np.fft.fftshift(np.fft.fft(x[:2048]))
```

Because the samples are plain 32-bit floats, NumPy reads a raw capture such as `fm_capture.sigmf-data` in one line as `complex64`. From there, the average power of the capture, in dB relative to full scale, is the mean of $\vert x\vert^2$, and the spectrum is an FFT with `fftshift` to put 0 Hz in the middle, which is what the frequency sink computes. The array carries no sample rate and no center frequency, though, so its FFT bins have no frequencies until someone supplies both. That is the meta file's job. The downloadable script below reads them from `fm_capture.sigmf-meta`, averages many FFTs with a window, labels the axis in real frequencies, and plots the result:

```
python L05-psd.py fm_capture.sigmf-data
```

Give it a raw file with no meta file and it stops and asks for `--fs` and `--fc`.

Its plot should match the frequency sink: the same stations at the same frequencies, with the DC spike at the center. The figure is the script's plot of a simulated recording, the L7 test band centered on 100.0 MHz: the axis reads in real frequencies only because the meta file supplied $f_s$ and $f_c$.

**The same recording in GNU Radio.** NumPy is good for a quick look or a calculation. To run a recording through a receiver, play it back in GRC. In `L05-fm-spectrum.grc`:

1. Disable the PlutoSDR Source and the SigMF Sink.
2. Add a SigMF Source. Set File to `fm_capture.sigmf-data` and Output Type to complex float. The block does not read the meta file, so check that the meta file's datatype is `cf32_le`, which is GNU Radio's complex type.
3. Connect it to a Throttle set to `samp_rate`, since no hardware sets the pace now, and connect the Throttle to the plots.
4. Set `samp_rate` and the center frequency to the values in the meta file, and press Run.

The spectrum and waterfall look as they did live, and the file repeats until you stop it.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L05-tone.grc" download>L05-tone.grc</a>: a complex tone in time and frequency, with a frequency slider for the aliasing demonstration. No hardware needed.
- <a class="doc-link" href="../../grc/L05-fm-spectrum.grc" download>L05-fm-spectrum.grc</a>: the FM band from a PlutoSDR as a spectrum and waterfall, with frequency and gain sliders, a DC tracking check box, and a SigMF Sink to enable for recording.
- <a class="doc-link" href="../../grc/L05-psd.py" download>L05-psd.py</a>: reads a SigMF recording, takes the sample rate and center frequency from its `.sigmf-meta`, and plots its power spectral density.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L05-tone.grc` from the radioconda prompt.

**Follows.** This lesson walks the GNU Radio wiki's Beginner Tutorials 1 to 6, in order, and two chapters of PySDR:

1. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Your_First_Flowgraph" target="_blank" rel="noopener">Your First Flowgraph</a>
2. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Python_Variables_in_GRC" target="_blank" rel="noopener">Python Variables in GRC</a>
3. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Variables_in_Flowgraphs" target="_blank" rel="noopener">Variables in Flowgraphs</a>
4. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Runtime_Updating_Variables" target="_blank" rel="noopener">Runtime Updating Variables</a>
5. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Signal_Data_Types" target="_blank" rel="noopener">Signal Data Types</a>
6. <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Converting_Data_Types" target="_blank" rel="noopener">Converting Data Types</a>

The next three Beginner Tutorials come back in later lessons: <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Packing_Bits" target="_blank" rel="noopener">Packing Bits</a>, <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Streams_and_Vectors" target="_blank" rel="noopener">Streams and Vectors</a>, and <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Hier_Blocks_and_Parameters" target="_blank" rel="noopener">Hier Blocks and Parameters</a>.

PySDR and the PlutoSDR:

- <a class="doc-link" href="https://pysdr.org/content/sampling.html" target="_blank" rel="noopener">PySDR: IQ Sampling</a>
- <a class="doc-link" href="https://pysdr.org/content/frequency_domain.html" target="_blank" rel="noopener">PySDR: Frequency Domain</a>
- <a class="doc-link" href="https://pysdr.org/content/pluto.html" target="_blank" rel="noopener">PySDR: PlutoSDR in Python</a>
- <a class="doc-link" href="https://wiki.analog.com/university/tools/pluto/users/customizing" target="_blank" rel="noopener">Analog Devices wiki: Customizing the Pluto configuration</a>, which sets extended-frequency mode
::::

::::{frame} Summary
:class: read-only

A flowgraph is the receiver. An SDR hands GNU Radio a stream of complex samples that shows $f_s$ of spectrum centered on $f_c$, and everything we do to that stream is a block.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| Flowgraph | sources, blocks, and sinks wired together | GRC generates the Python |
| `samp_rate` | the variable every block shares | tone flowgraph: 32 kHz |
| Throttle | paces a flowgraph with no hardware | never with an SDR |
| Complex samples | $I + jQ$, 8 bytes each | show $-f_s/2$ to $+f_s/2$ |
| Aliasing | $f_\text{alias} = f - f_s\ \text{round}(f/f_s)$ | 20 kHz at 32 kHz appears at $-12$ kHz |
| DC spike | the receiver's own offset at $f_c$ | Pluto's DC tracking subtracts it; tune a little off the signal |
| Gain | raise until the floor lifts a few dB | stop before spurs appear |
| IQ file size | $8 f_s$ bytes per second | 8 MB/s at 1 MS/s |
::::

::::{frame} Preparing for Assignment 5B
:class: read-only doc-links

Part 1 of the Assignment 5B packet is your predictions, made before class. A step of Assignment 5B checks each one:

| Part 1 prediction | Method on this page | Checked in |
| :-- | :-- | :-- |
| Table A: where three tones appear at 48 kHz | "Complex Sampling and Aliasing" | Step 7 |
| Table B: the lowest and highest frequency the FM display shows at a given center | "A Real Signal in GRC" | Step 9 |
| Table B: the size of a 3 s recording | "Recording IQ" | Step 15 |

Install radioconda and run the three checks in "Verify the Install" before the period too: Step 1 needs GRC, and Step 8 needs the PlutoSDR in extended-frequency mode.

- <a class="doc-link" href="../../labs/ECE448_Lab_L05_FirstFlowgraphs_blank.pdf" target="_blank" rel="noopener">Assignment 5B packet (PDF)</a>
- <a class="doc-link" href="../L05-lab-first-flowgraphs/index.html">Assignment 5B page</a>
::::

::::{frame} Assignment 5A: Add a Second Tone
:::{present}
<img src="../../viz/img/L05-grc-tone.png"
     alt="The starting point on the GRC canvas, L05-tone.grc: a Signal Source feeding a Throttle that feeds a QT GUI Time Sink and a QT GUI Frequency Sink, with one QT GUI Range for the tone frequency"
     style="max-width: 680px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Finish the install and run its three checks. Then open <a href="../../grc/L05-tone.grc" download>L05-tone.grc</a> and save your own copy.
:::
:::{step} Add a second Signal Source, with one slider for its frequency and one for its amplitude.
:::
:::{step} Add the two tones with an **Add** block, ahead of the Throttle, and run it.
:::
:::{step} Move both new sliders and watch the two plots.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about what you saw.
:::

This assignment finishes the install and changes the flowgraph from class. It needs only your laptop, except for the two PlutoSDR checks. If a check in "Verify the Install" fails, bring your laptop and your Pluto to EI before Assignment 5B.

1. **Open the flowgraph.** Open `L05-tone.grc` and use File, Save As to make your own copy. Run it once to see the single tone, then stop it.
2. **Add two sliders.** Add two QT GUI Range blocks with these settings, and leave everything else at its default. They appear below the plots when you run the flowgraph. Type each ID exactly as shown, because the autograder turns your sliders by name.

   | Setting | First new slider | Second new slider |
   | :-- | :-- | :-- |
   | ID | `freq2` | `amp2` |
   | Label | Second tone frequency (Hz) | Second tone amplitude |
   | Default Value | 5000 | 0.5 |
   | Start | $-15000$ | 0 |
   | Stop | 15000 | 1 |
   | Step | 250 | 0.05 |

3. **Add the source.** Add a second Signal Source: output type complex, sample rate `samp_rate`, waveform Cosine, frequency `freq2`, amplitude `amp2`.
4. **Add the tones.** Add an Add block, from Math Operators in the block library, with IO Type complex and 2 inputs. Click the wire from the first Signal Source to the Throttle and press Delete. Connect each source to one input of the Add block, and the Add block to the Throttle. Every arrow should be black.
5. **Make room on the time plot.** The sum of two tones can reach an amplitude of 2, so set the QT GUI Time Sink's Y min to $-2$ and Y max to 2.
6. **Run it.** Leave the first tone at 1 kHz, and find both tones on the frequency plot.
7. **Turn the sliders.** Move the second tone's frequency to both sides of 0, then lower its amplitude toward 0 a step at a time.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Save the flowgraph and upload the `.grc` file. An autograder compiles it, runs it, turns your sliders, and tells you which tones it measured. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - You set a tone to +5 kHz, but the spike is at $-5$ kHz. What could cause that, and how would you check?
   - An unknown signal could hold one tone or several. Which of the two plots would you use to count them, and what could make that plot give you the wrong count?

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 5B builds both flowgraphs and records the FM band.
- Lesson 6 modulates and demodulates AM in a flowgraph.
- Lesson 7 turns today's FM spectrum into audio.
:::

Today we built a flowgraph from a signal source and from a real SDR, and saw what complex sampling, aliasing, the DC spike, and the gain setting look like on GNU Radio's plots. Assignment 5B is the hands-on version: predict first, then build the tone flowgraph from an empty canvas, read where its tones appear, and receive, record, and plot the FM band with a PlutoSDR.

Lesson 6 adds the first processing blocks between source and sink to modulate and demodulate AM, and Lesson 7 returns to today's FM band to demodulate a station into audio and decode its RDS data. Before the next lesson, have radioconda installed and `gnuradio-companion` opening on your laptop.
::::
