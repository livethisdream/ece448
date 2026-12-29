---
frame_view: true
---

# L8 - FSK

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">FSK</h1>

<div class="title-rule"></div>

Today we send each bit of a text message as one of two tones and recover the text through noise.

Module 4: Digital Modulation · Lesson 8

<div class="title-hero"><img src="../../viz/img/L08-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '4'">
  <li>I can describe FSK modulation and implement an FSK transmitter and receiver in GNU Radio.</li>
</ol>
::::

::::{frame} Each Bit Becomes One of Two Tones
:class: figure-first

:::{present}
<img src="../../viz/img/L08-tx-1k.png"
     alt="The L8 transmitter flowgraph running: on the left, the bits of the message as a blue square wave between minus 1 and plus 1, with the transmitted I, in red, the same 1 kHz cosine during every bit, and Q, in green, a sine that leads or lags I depending on the bit; on the right, the spectrum with two peaks at minus 1 kHz and plus 1 kHz"
     style="max-width: 900px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **FSK** sends a 1 as a tone at $+\Delta f$ and a 0 as a tone at $-\Delta f$. Here $\Delta f$ is 1 kHz.
:::
:::{step} $I$, in red, is the cosine, the same for both tones. $Q$, in green, is the sine, and it flips when the bit changes.
$$e^{\pm j\theta} = \cos\theta \pm j\sin\theta$$
:::
:::{step} The spectrum shows both tones, one at $-1$ kHz and one at $+1$ kHz.
:::

Lessons 6 and 7 put an analog message on a carrier. From here on the message is data. **Frequency-shift keying** (FSK) sends it by shifting the frequency up by the **deviation** $\Delta f$ for each 1 and down by $\Delta f$ for each 0. The receiver only has to decide, once per bit, which of the two tones it heard.

Run `L08-fsk-tx.grc` and look at the spectrum first: two peaks, at $-1$ and $+1$ kHz, like Lesson 5's complex tone. Then look at the time plot. The blue trace is the bits. The red trace, $I$, is the same 1 kHz cosine during every bit, because a cosine cannot tell which way the phase turns. The green trace, $Q$, can: it flips relative to $I$ each time the bit changes.

Euler's identity from Lesson 5 says why. During a bit the angle is $\theta = 2\pi\Delta f\ t$, and the two tones are

$$e^{\pm j\theta} = \cos\theta \pm j\sin\theta$$

with the plus sign for a 1 and the minus sign for a 0. The cosine is the same in both, and only the sine changes sign.
::::

::::{frame} FSK Is in Pagers, Key Fobs, and Bluetooth
:class: compare

:::{step} **FSK** steps straight from one tone to the other. Pagers, weather balloons, key fobs, and garage-door remotes use it.
<img src="../../viz/img/L08-step-fsk.svg"
     alt="The frequency of an FSK signal against time for the bits 0 1 0 0 1 1 0: it steps sharply between plus delta f, for a 1, and minus delta f, for a 0">
:::
:::{step} **Gaussian FSK** (GFSK) smooths each step, so the signal takes less bandwidth. Bluetooth and many drone links use it.
<img src="../../viz/img/L08-step-gfsk.svg"
     alt="The frequency of a Gaussian FSK signal for the same bits: it moves between the same two levels along smooth curves">
:::
:::{takeaway}
The amplitude never changes, so the transmitter's power amplifier can run at full output, and the receiver stays simple.
:::

FSK is everywhere because the receiver is simple and the amplitude never changes, so the transmitter's power amplifier can run at full output. POCSAG pagers, weather-balloon radiosondes, and amateur radio's APRS use it, and so do most key fobs and garage-door remotes at 315 and 433.92 MHz, which Lesson 17 reverse engineers. Bluetooth and many drone links use **Gaussian FSK** (GFSK), which smooths each frequency step so the signal takes less bandwidth; a GFSK receiver uses the same blocks as today's.
::::

::::{frame} Build the Transmitter from Five Blocks
:class: figure-first

:::{present}
<img src="../../viz/img/L08-grc-tx.png"
     alt="The L8 transmitter in GNU Radio Companion: a Vector Source of message bytes feeds Unpack K Bits, Chunks to Symbols, Repeat, and Frequency Mod, then a Throttle and a QT GUI Frequency Sink. Above them are the variables samp_rate, sps, baud, and msg and a slider for the deviation"
     style="max-width: 1200px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Vector Source** repeats the bytes of the message, and **Unpack K Bits** splits each byte into 8 bits.
:::
:::{step} **Chunks to Symbols** turns a 0 into $-1$ and a 1 into $+1$.
:::
:::{step} **Repeat** holds each symbol for `sps` samples, the **samples per symbol**.
:::
:::{step} **Frequency Mod** turns $+1$ into a tone at $+\Delta f$ and $-1$ into a tone at $-\Delta f.$
:::
:::{takeaway}
Frequency Mod is Lesson 7's FM transmitter block. FSK is FM with a square wave of bits as the message.
:::

Follow the chain left to right on the canvas:

1. **Vector Source** repeats the bytes of a text message, with a newline at the end.
2. **Unpack K Bits** splits each byte into 8 bits, most significant first.
3. **Chunks to Symbols** maps 0 to $-1$ and 1 to $+1$.
4. **Repeat** holds each symbol for `sps` samples, the **samples per symbol**.
5. **Frequency Mod** turns $+1$ into a tone at $+\Delta f$ and $-1$ into a tone at $-\Delta f$.

Frequency Mod is the FM transmitter block, and FSK is FM with a square wave of bits as the message; the **VCO (complex)** block, which the 2025 class used, does the same job. It keeps the phase continuous from bit to bit, which keeps the spectrum compact. The picture leaves out the time plot's branch, which splits the signal into $I$ and $Q$.
::::

::::{frame} Three Numbers Set the Signal
:::{present}
<img src="../../viz/img/L08-three-numbers.svg"
     alt="The class signal's frequency against time for the bits 0 1 0 1 0 0. Each 1, in purple, sits at plus 1 kHz and each 0, in teal, at minus 1 kHz. One bit lasts 1 over R s, 1 ms. The distance from 0 to a tone is delta f, and from one tone to the other is 2 delta f"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **symbol rate** $R_s$, in baud, is how many symbols we send each second.
$$R_s = \frac{f_s}{\text{sps}} = \frac{32000}{32} = 1000$$
:::
:::{step} The **deviation** $\Delta f$ is how far each tone sits from 0. Frequency Mod takes it as radians per sample.
$$\small k \!=\! \frac{2\pi\Delta f}{f_s} \!=\! \frac{2\pi(1000)}{32000} \!=\! 0.196$$
:::
:::{step} The **modulation index** $h$ is the tone spacing over the symbol rate.
$$h = \frac{2\Delta f}{R_s} = \frac{2(1000)}{1000} = 2$$
:::
:::{takeaway}
At $h = 2$ the tones are two symbol rates apart, so the spectrum shows two clearly separate peaks.
:::

Open the Frequency Mod and Variable blocks and read off the three numbers. The **symbol rate**, in baud, is set by the sample rate and the samples per symbol. The class link sends 32 samples per symbol at 32 kHz, which is 1000 baud:

$$R_s = \frac{f_s}{\text{sps}}$$

With one bit per symbol it is also the bit rate, so one bit lasts $1/R_s = 1$ ms.

Frequency Mod takes the **deviation** as a **sensitivity**, the phase change per sample for an input of 1:

$$k = \frac{2\pi \Delta f}{f_s}$$

A tone at $\Delta f$ turns $2\pi\Delta f$ radians each second and we take $f_s$ samples each second, so each sample advances the phase by their ratio, which is $2\pi \times 1000 / 32000 = 0.196$ rad here. The **modulation index** $h = 2\Delta f/R_s$ compares the tone spacing with the symbol rate; at $h = 2$ the two peaks are clearly separate.
::::

::::{frame} Deviation and Symbol Rate Set the Bandwidth
:class: compare

:::{step} Each tone sits $\Delta f$ from 0, and switching spreads it by about $R_s.$ **Carson's rule** adds them.
$$B \approx 2(\Delta f + R_s)$$
<img src="../../viz/img/L08-carson.svg"
     alt="The spectrum of the class signal, with peaks at minus and plus delta f. On each side of 0 the distance to the tone is delta f and the distance from the tone to the edge of the shaded band is R s, so the band runs from minus 2 to plus 2 kHz">
:::
:::{step} At 1000 baud and $\Delta f = 1$ kHz, it takes 4 kHz.
$$2(1 + 1) = 4\ \text{kHz}$$
<img src="../../viz/img/L08-tx-spec-1k.png"
     alt="The transmitter's spectrum in GNU Radio with the deviation slider at 1000 Hz: two peaks at minus 1 and plus 1 kHz">
:::
:::{step} At $\Delta f = 3$ kHz, it takes 8 kHz.
$$2(3 + 1) = 8\ \text{kHz}$$
<img src="../../viz/img/L08-tx-spec-3k.png"
     alt="The same spectrum with the deviation slider at 3000 Hz: the two peaks sit at minus 3 and plus 3 kHz, and the signal is wider">
:::
:::{takeaway}
$B$ sets the receiver's first filter. A wider deviation separates the tones, but the wider filter lets in more noise.
:::

Drag the deviation slider to 3 kHz and watch the peaks move to $\pm 3$ kHz and the spectrum widen. A faster symbol rate widens it too, because a tone that switches on and off more often spreads over more frequencies. **Carson's rule** from FM adds the two:

$$B \approx 2(\Delta f + R_s)$$

The first figure shows where each term comes from. The two tones sit at $\pm\Delta f$, and most of the energy of each one falls within $R_s$ of it, so the band reaches $\Delta f + R_s$ on each side of 0 and is twice that wide.

At 1 kHz and 1000 baud that is 4 kHz, and at 3 kHz it is 8 kHz. We use the number for one thing: setting the receiver's first filter. A wider deviation makes the tones easier to tell apart, but the wider filter also lets in more noise.
::::

::::{frame} The Channel Model Stands In for the Air
:class: figure-first

:::{present}
<img src="../../viz/img/L08-grc-channel.png"
     alt="The middle of L08-fsk-link.grc in GNU Radio Companion: a Throttle feeds a Channel Model, whose output feeds a QT GUI Frequency Sink and the receiver's Low Pass Filter. Two QT GUI Range blocks set the noise voltage, 0 to 3, and the frequency offset, minus 1500 to 1500 Hz"
     style="max-width: 1000px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} `L08-fsk-link.grc` holds the transmitter, the channel, and the receiver in one flowgraph.
:::
:::{step} The **Channel Model** adds noise. Its slider raises the noise floor and leaves the tones where they are.
:::
:::{step} It also shifts the signal by a frequency offset. That slider moves both tones together.
:::

Close the transmitter and open `L08-fsk-link.grc`. Its top row is the transmitter you just ran. After the Throttle, a **Channel Model** block stands in for the air: it adds noise of a chosen voltage and shifts the signal by a chosen frequency offset. Run it and drag the noise slider: the tones on the spectrum stay put while the noise floor rises and falls. Set the noise to 0.3 and leave the offset at 0 while we go through the receiver.
::::

::::{frame} The Receiver Works in Three Steps
:class: figure-first

:::{present}
<img src="../../viz/img/L08-grc-rx.png"
     alt="The receiver in GNU Radio Companion: a Low Pass Filter with a 2 kHz cutoff feeds a Quadrature Demod with a gain of 5.09, a Moving Average of 32 samples, a Symbol Sync at 32 samples per symbol, and a Binary Slicer. A QT GUI Eye Sink shows the Moving Average's output"
     style="max-width: 1000px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Filter to the signal.** The Low Pass Filter's cutoff, in kHz, is half of Carson's bandwidth.
$$\Delta f + R_s = 1 + 1 = 2$$
:::
:::{step} **Turn frequency into a number.** The Quadrature Demod gives one level for each tone.
:::
:::{step} **Decide each bit.** The last three blocks smooth each bit, sample it once, and call it a 0 or a 1.
:::

The receiver works in three steps. A **Low Pass Filter** with a cutoff of $\Delta f + R_s = 2$ kHz passes the 4 kHz band from $-2$ to $+2$ kHz and removes the noise outside it. A **Quadrature Demod** turns the frequency of each sample into a number. The last three blocks find each bit's sampling instant and decide whether it is a 0 or a 1.
::::

::::{frame} The Quadrature Demod Turns Tones into Levels
:::{present}
<img src="../../viz/img/L08-phase-step.svg"
     alt="Top, two circles on the I-Q plane, each with two neighboring samples. For the tone at plus delta f, in purple, the second sample is 0.196 radian counterclockwise of the first. For the tone at minus delta f, in teal, it is 0.196 radian clockwise. Bottom, the demodulator output for the bits 0 1 0 1 0 0 1 1: plus 1 for each 1 and minus 1 for each 0"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The block measures how far the phase turns from one sample to the next. A <span class="q1">1</span> and a <span class="q2">0</span> turn in opposite directions.
$$\pm\frac{2\pi\Delta f}{f_s} = \pm 0.196\ \text{rad}$$
:::
:::{step} It multiplies that step by its gain. We choose the gain that turns the step into 1.
$$\small g = \frac{f_s}{2\pi\Delta f} = \frac{32000}{2\pi(1000)} = 5.09$$
:::
:::{step} A steady tone turns by the same step every time, so the output holds one level for the whole bit.
$$g\left(\pm\frac{2\pi\Delta f}{f_s}\right) = \class{q1}{+1}\ \text{or}\ \class{q2}{-1}$$
:::
:::{takeaway}
The gain is one over the transmitter's sensitivity, so the demodulator undoes the modulator, and the bits come back.
:::

**Quadrature Demod** is Lesson 7's FM demodulator. It measures how far the phase turns from one sample to the next, which is the frequency, and multiplies by its gain. (The circles draw the phase step at three times its size to make it visible.)

The output sits at two levels because the signal has only two frequencies. While a 1 is on, the tone at $+\Delta f$ advances the phase by the transmitter's sensitivity, $2\pi\Delta f/f_s = 0.196$ rad, at every sample. While a 0 is on, the tone at $-\Delta f$ takes the phase back by the same amount. Set the gain to

$$g = \frac{f_s}{2\pi \Delta f}$$

which is $32000 / (2\pi \times 1000) = 5.09$ here, and the tone at $+\Delta f$ comes out as $+1$ and the tone at $-\Delta f$ as $-1$. The gain is the reciprocal of the transmitter's sensitivity: the demodulator undoes the modulator, and out comes the square wave of bits, with noise on it.
::::

::::{frame} Save the Output and Look at It in Audacity
:class: figure-first

:::{present}
<img src="../../viz/img/L08-demod-file.svg"
     alt="Eight milliseconds of the Quadrature Demod output at noise 0.3, for the bits 0 1 0 1 0 0 1 1: the trace moves between levels near minus 1 and plus 1, with a ripple on each level, and each bit is 32 samples long"
     style="max-width: 1100px; max-height: 36vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We add a **File Sink**, type float, on the Quadrature Demod output and run for a few seconds.
:::
:::{step} In Audacity: File, Import, Raw Data. We choose 32-bit float, 1 channel, 32000 Hz.
:::
:::{step} We zoom in until each bit is one step, 32 samples long, near $+1$ or $-1$.
:::
:::{takeaway}
GNU Radio reads the file too: a File Source, type float, through a Throttle into a QT GUI Time Sink.
:::

Do this live. Drag a **File Sink** onto the canvas, set its type to float and its file to `demod.f32`, and connect it to the Quadrature Demod output. Run for a few seconds and stop. In Audacity choose File, Import, Raw Data: 32-bit float, little-endian, 1 channel, sample rate 32000. Zoom in until single bits show: each is a step near $+1$ or $-1$, `sps` samples long, with the noise riding on it and the edges rounded by the receive filter. The figure draws eight bits of the same signal, the letter S.

The file holds only samples, so whatever reads it has to be told the type and the rate. In GRC, a **File Source** with its type set to float plays it back; put a Throttle at 32000 after it, and connect a float QT GUI Time Sink.
::::

::::{frame} Three Blocks Turn the Levels into Bits
:::{present}
<img src="../../viz/img/L08-find-bits.svg"
     alt="Three traces of the same eight bits. Top, the demodulator output, with ripple on each level. Middle, its moving average, a smooth trace with one sample marked at the middle of each bit. Bottom, the slicer's decisions, 0 1 0 1 0 0 1 1, with 1 in purple and 0 in teal"
     style="max-width: 540px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **Moving Average** averages the last `sps` samples. Noise goes up and down, so averaging a whole bit cancels much of it.
:::
:::{step} The average is farthest from 0 when it covers exactly one bit. **Symbol Sync** takes its one sample there.
:::
:::{step} The **Binary Slicer** looks at the sign. Above 0 is a <span class="q1">1</span>, and below 0 is a <span class="q2">0</span>.
:::
:::{takeaway}
Symbol Sync keeps adjusting its timing, because the transmitter's clock and the receiver's clock never quite match.
:::

A **Moving Average** over `sps` samples smooths each bit: the bit's level is the same in all 32 samples and the noise is not, so the average keeps the level and cancels much of the noise. The average reaches its peak when its 32 samples all come from one bit. A sample earlier or later, it includes part of a neighbor, which may have the opposite sign.

**Symbol Sync** picks one sample per bit, at the peak, and keeps adjusting its timing because the two clocks never quite match. The **Binary Slicer** decides: above 0 is a 1, below 0 is a 0. The threshold is Lesson 3's, halfway between the two levels.
::::

::::{frame} An Open Eye Means Easy Decisions
:::{present}
<img src="../../viz/img/L08-link-eye.png"
     alt="The QT GUI Eye Sink of the L8 link at noise voltage 0.3: many two-bit stretches overlaid, with flat traces at plus 1 and minus 1 and slanted traces that cross at 0 near 0.55 and 1.55 ms. The gap between the levels is wide open near 1.05 ms"
     style="max-width: 540px; max-height: 58vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **eye diagram** cuts the averaged signal into two-bit stretches and draws them on top of each other.
:::
:::{step} Where the bit changes, the traces cross. That is the edge between two bits.
:::
:::{step} Halfway between the crossings, every trace is near $+1$ or $-1$. Symbol Sync samples there.
:::
:::{step} The gap between the two levels is the **eye opening**.
:::
:::{takeaway}
The slicer decides at 0. A wide-open eye means every sample is far from 0, and at this noise setting every line arrives intact.
:::

Now look at the **eye diagram** on the right of the running window, many two-bit stretches of the moving average overlaid. The traces cross at the bit edges; the gap between $+1$ and $-1$ is the **eye opening**. A wide-open eye means every decision is easy, and at this noise setting every line arrives intact.
::::

::::{frame} An Access Code Marks Each Line of Text
:class: figure-first

:::{present}
<img src="../../viz/img/L08-packet.svg"
     alt="A packet in the stream of bits: a 64-bit access code, a 32-bit length field that says 41, and the 41-byte line of text USAFA ECE 448: FSK over a noisy channel. An arrow points to the access code: the receiver finds this first"
     style="max-width: 1100px; max-height: 33vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The slicer gives a stream of bits. Nothing in the stream says where a byte starts.
:::
:::{step} So the transmitter puts a 64-bit **access code** and a length in front of each line. That is a **packet**.
:::
:::{step} **Correlate Access Code** searches for the code, allows 2 wrong bits, and reads the length.
:::
:::{step} **Repack Bits** turns that many bytes of bits back into text for the **Text Sink**.
:::

The slicer's bits do not say where a byte starts, so the transmitter sends each line as a **packet**. A **Protocol Formatter** builds a header, a 64-bit **access code** the receiver knows in advance followed by the line's length, and a **Tagged Stream Mux** puts it in front of the line. The figure is not to scale: the 41 bytes of text, newline included, are most of the packet.

At the receiver, **Correlate Access Code - Tag Stream** watches for the access code, allowing up to 2 wrong bits, reads the length, and passes that many bytes on. **Repack Bits** packs them back into bytes, and the **Text Sink**, a small Python block, shows the latest line and counts how many matched since a slider last moved. Lesson 10 uses the same framing for ASCII over PAM.
::::

::::{frame} More Noise Puts Errors in the Text
:class: compare

:::{step} At a noise voltage of 0.3, the eye is wide open, and 25 of 25 lines arrive intact.
<img src="../../viz/img/L08-link-clean.png"
     alt="The L8 link running at noise voltage 0.3: the received spectrum shows the two tones standing well above the noise floor, the eye diagram is wide open with traces at plus 1 and minus 1, and the labels show the received line of text and 25 correct of 25 received">
:::
:::{step} At 1.3 the floor rises, some traces stray toward 0 or across it, and only 7 of 28 lines are intact.
<img src="../../viz/img/L08-link-noisy.png"
     alt="The L8 link at noise voltage 1.3: the noise floor is higher, the eye diagram is still mostly open, with one trace falling from plus 1 to below zero in the middle of a bit, and the labels show a line with two wrong characters and 7 correct of 28 received">
:::
:::{takeaway}
A small turn of the slider takes the link from clean text to no text. That is why Lesson 2 kept a link margin.
:::

Drag the noise slider up slowly from 0.3 and watch three things: the floor on the spectrum, the eye, and the text. First the floor climbs toward the tones and the eye's traces thicken. Then now and then a sharp spike, an FM click, crosses zero; one that lands on a sampling instant is a bit error, and lines start to arrive with wrong characters. The second figure is at 1.3, where most lines have an error. Keep going and the receiver stops finding the access code at all.

The whole change, from clean text to no text, takes a small turn of the slider. That is why Lesson 2's link margin matters: a link that only just works fails on the first fade.
::::

::::{frame} FSK Explorer
:class: viz-frame

:::{depth}
The explorer repeats the noise experiment with the receiver's output in view. The left panel is the spectrum, with the Carson bandwidth shaded and the two tones dashed, purple for a 1 and teal for a 0. The right panel is the receiver's output for 16 bits, with the level each bit was sent at in the same two colors and a dot at each decision; a ring with a cross in it is a wrong bit. Raise the deviation: the tones move apart and the band widens. Set it back to 600 Hz and raise the noise slowly until the first wrong bit appears. Then choose another symbol rate, look at what it does to the band, and raise the noise again from 0. The explorer runs its own link, 48 kHz at 1200 baud, so its numbers are not the flowgraph's.
:::

:::{present}
<iframe src="../../viz/fsk-explorer.html"
        width="100%" height="403"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="FSK explorer: the spectrum and demodulator output of a 48 kHz FSK link as the deviation, symbol rate, and noise change, with the bit errors counted">
</iframe>
:::
::::

::::{frame} A Frequency Offset Moves the Whole Eye
:class: figure-first

:::{present}
<img src="../../viz/img/L08-link-offset.png"
     alt="Two plots of the L8 link at noise voltage 0.3 with a 400 Hz frequency offset. Left, the spectrum: the two tones have moved right, to minus 0.6 and plus 1.4 kHz. Right, the eye diagram: still open but shifted up, with levels at about plus 1.4 and minus 0.6"
     style="max-width: 1000px; max-height: 33vh; object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} No two radios agree exactly on frequency. An offset $f_\text{off}$ moves both tones the same way.
$$\pm\Delta f + f_\text{off}$$
:::
:::{step} The demodulator divides every frequency by $\Delta f,$ so both levels move by the same amount.
$$\tfrac{\pm\Delta f + f_\text{off}}{\Delta f} = \pm 1 + \tfrac{f_\text{off}}{\Delta f}$$
:::
:::{step} At 400 Hz the levels are $+1.4$ and $-0.6$, on their own sides of 0, so the text still arrives.
$$\tfrac{f_\text{off}}{\Delta f} = \tfrac{400}{1000} = 0.4$$
:::
:::{takeaway}
With a larger offset the lower level nears 0, where noise pushes it across, and the upper tone nears the filter's edge.
:::

No two radios agree exactly on frequency, because each one's reference oscillator is off by some parts per million (ppm). A temperature-compensated oscillator holds about 2 ppm, which is 1.8 kHz at 915 MHz, and an inexpensive SDR's reference holds less tightly. With the noise at 0.3, drag the offset slider to 400 Hz. Both tones move right, and the whole eye moves up by

$$\frac{f_\text{off}}{\Delta f} = \frac{400}{1000} = 0.4$$

because the demodulator measures frequency. Its gain turns a tone at $\Delta f$ into 1, so it turns any frequency $f$ into $f/\Delta f$. The tones now sit at $+\Delta f + f_\text{off}$ and $-\Delta f + f_\text{off}$, and both levels pick up the same extra $f_\text{off}/\Delta f$. The levels sit near $+1.4$ and $-0.6$, as in the figure. Both levels are still on the correct side of zero, so the text still arrives.

Raise the offset further and two limits come closer. The lower level moves toward zero, where the noise on it starts to cross the slicer's threshold, and the upper tone moves toward the edge of the receive filter, whose cutoff is $\Delta f + R_s$. Lines start to arrive with errors before the lower level reaches zero. Real receivers either use a deviation much larger than the expected offset, as key fobs do, or measure the offset and remove it before the demodulator. Once the offset passes the deviation, both levels sit above zero, every bit slices to a 1, and no access code is ever found; a tone pushed past the filter's cutoff also loses its level in the noise. On the spectrum the offset is the distance the midpoint of the two tones has moved, and a Frequency Xlating FIR Filter whose center moves by the same amount puts the midpoint back at 0.
::::

::::{frame} Read an Unknown FSK Signal
:class: compare

:::{step} The spacing of the two tracks on a waterfall is $2\Delta f,$ so half of it is the deviation.
$$\Delta f = \tfrac{40\ \text{kHz}}{2} = 20\ \text{kHz}$$
<img src="../../viz/img/L08-burst-sim.svg"
     alt="Simulated waterfall of an FSK burst near 433.92 MHz: two vertical tracks 40 kHz apart, with the signal on one track or the other, alternating every millisecond at first and then switching irregularly"
     style="max-height: min(39vh, 24vw);">
:::
:::{step} The shortest stay at one level of the demodulator output is one bit, $1/R_s.$
$$R_s = \tfrac{1}{1\ \text{ms}} = 1000\ \text{baud}$$
<img src="../../viz/img/L08-burst-demod.svg"
     alt="Simulated Quadrature Demod output for the first 12 ms of the same burst: a square wave between plus 1 and minus 1 for the bits 1 0 1 0 1 0 1 0 1 0 0 1, with the shortest stay marked as 1 ms"
     style="max-height: min(39vh, 24vw);">
:::
:::{takeaway}
Those two numbers set the receiver's filter, its gain, and its samples per symbol.
:::

On a waterfall, FSK is two tracks side by side with the signal jumping between them. The figures simulate a 433.92 MHz remote, the kind Lesson 17 decodes. Read two numbers off them: the tracks are 40 kHz apart, so $\Delta f = 20$ kHz, and the shortest stay on one track, in the alternating **preamble** that starts the burst, is 1 ms, so the symbol rate is 1000 baud. A live waterfall row often lasts longer than one bit, so measure the dwell on the Quadrature Demod output, as the second figure does. Those two numbers set the receiver's filter, gain, and samples per symbol. If the two tracks do not sit evenly about 0, their midpoint is the carrier, and a Frequency Xlating FIR Filter, as in Lesson 7's receiver, moves it to 0 before the demodulator.

To run this link over the air, replace the Throttle and Channel Model with a PlutoSDR Sink on one side and a source on the other, with a resampler to raise the 32 kHz stream to a rate the radio supports. In class we transmit only into a cable, and only when the lesson says to. Nothing in this lesson or its lab transmits.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L08-fsk-tx.grc" download>L08-fsk-tx.grc</a>: the FSK transmitter alone, with a deviation slider, showing the bits, the transmitted signal, and its spectrum. No hardware needed.
- <a class="doc-link" href="../../grc/L08-fsk-link.grc" download>L08-fsk-link.grc</a>: a line of text through an FSK transmitter, a Channel Model with noise and frequency offset sliders, and an FSK receiver that displays the received text. No hardware needed.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L08-fsk-link.grc` from the radioconda prompt. The link flowgraph's Text Sink is an Embedded Python Block; GRC saves its code into the `.grc` file, so it needs no other download.

This lesson follows:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Simulation_example:_FSK" target="_blank" rel="noopener">GNU Radio wiki, Simulation example: FSK</a>
- <a class="doc-link" href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">PySDR, Digital Modulation</a>, the FSK section.
- <a class="doc-link" href="../../legacy/L08-am-fm-receivers.pdf#page=9" target="_blank" rel="noopener">Dr. Rogers's 2025 slides, AM and FM Receivers, p. 9, FSK agenda</a>: FSK in GNU Radio, parallel-to-serial conversion with byte data, the VCO block, and saving to a file to view in Audacity.
::::

::::{frame} Summary
:class: read-only

FSK sends each bit as one of two tones. The transmitter is a Frequency Mod block; the receiver filters to $2(\Delta f + R_s)$, demodulates frequency into $\pm 1$, samples each bit at its peak, and slices at zero.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| FSK | a 1 at $+\Delta f$, a 0 at $-\Delta f$ | course link: $\Delta f$ = 1 kHz |
| Symbol rate | $R_s = f_s/\text{sps}$ | 32 kHz / 32 = 1000 baud |
| Modulation index | $h = 2\Delta f/R_s$ | $h = 2$ |
| Frequency Mod | sensitivity $2\pi\Delta f/f_s$ | 0.196 rad per sample |
| Quadrature Demod | gain $f_s/(2\pi\Delta f)$ | 5.09 |
| Bandwidth | $B \approx 2(\Delta f + R_s)$, sets the filter | 4 kHz |
| Frequency offset | moves both levels by $f_\text{off}/\Delta f$ | 400 Hz moves the eye up 0.4 |
| Access code | marks the start of each packet | 64 bits, 2 errors allowed |
::::

::::{frame} Preparing for the Lab
:class: read-only doc-links

Part 1 of the L8 Lab packet is three predictions you work out before the lab period. The lab then decodes a recording whose tones and symbol rate you read yourself, with the methods below:

| Part 1 entry or lab step | Method on this page | Used in |
| :-- | :-- | :-- |
| Table B: where the tones and the eye's levels sit with an offset | "A Frequency Offset Moves the Whole Eye" | Step 15 |
| Table B: the RX tuning that undoes the offset | "A Frequency Offset Moves the Whole Eye" and "Read an Unknown FSK Signal" | Step 16 |
| The recording's tones and symbol rate | "Read an Unknown FSK Signal" | Steps 2 and 3 |
| The receive filter's band | "Deviation and Symbol Rate Set the Bandwidth" and "The Receiver Works in Three Steps" | Step 5 |
| The Quadrature Demod gain | "The Quadrature Demod Turns Tones into Levels" | Step 6 |

Download the recording from the lab page before the period.

- <a class="doc-link" href="../../labs/ECE448_Lab_L08_FSK_blank.pdf" target="_blank" rel="noopener">L8 Lab packet (PDF)</a>
- <a class="doc-link" href="../L08-lab-fsk/index.html">L8 Lab page</a>
::::

::::{frame} Assignment: Double the Speed
:::{present}
<img src="../../viz/img/L08-link-clean.png"
     alt="The starting point, L08-fsk-link.grc running at 1000 baud and noise voltage 0.3: the received spectrum, the eye diagram, the received line of text, and the count of correct lines"
     style="max-width: 680px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Put your own message in <a href="../../grc/L08-fsk-link.grc" download>L08-fsk-link.grc</a> and get it back at 1000 baud.
:::
:::{step} Work out on paper what has to change for 2000 baud, and what does not.
:::
:::{step} Change a second copy to 2000 baud, check the canvas against your paper, and get the text back.
:::
:::{step} Raise the noise until one version still works and the other does not.
:::
:::{takeaway}
Upload both `.grc` files to the autograder, then answer two questions about what you saw.
:::

This assignment changes the link from class so it sends text twice as fast. It needs only your laptop.

1. **Send your own message.** Open `L08-fsk-link.grc` and use File, Save As to make a copy named `L08-1000.grc`. Change the value of the `msg` Variable to a line of your own, 20 to 40 characters long, plain letters, numbers, and punctuation, inside the quotes. Run it at the starting noise of 0.5 and check that the **Received** label shows your line and the **Lines** label counts every one as correct.
2. **Work it out on paper.** You want 2000 baud, with the same sample rate and the same tones, $\pm 1$ kHz. Copy this table and fill in the last three columns before you change the flowgraph:

   | Setting | At 1000 baud | At 2000 baud | Changes? | Why |
   | :-- | :-: | :-: | :-: | :-- |
   | Samples per symbol | 32 | | | |
   | Frequency Mod sensitivity | 0.196 | | | |
   | Modulation index $h$ | 2 | | | |
   | Bandwidth $B$ | 4 kHz | | | |
   | Low Pass Filter cutoff | 2 kHz | | | |
   | Quadrature Demod gain | 5.09 | | | |
   | Moving Average length | 32 | | | |

3. **Change the speed.** Save a second copy as `L08-2000.grc`. Decide which one Variable sets the speed, and change it. GRC works out every block's settings again and shows them on the canvas. Compare them with your table. Where they disagree, open the block, read the expression in that setting, and find out which one is right. The canvas does not show $h$ or $B$.
4. **Get the text back.** Run it at a noise of 0.5. Every line should be correct. If the **Received** label says it is waiting for a packet, the transmitter and the receiver do not agree on the speed.
5. **Raise the noise.** Run the two versions one at a time, each from a noise of 0.5. Raise the **Noise voltage** slider by 0.1, wait 20 s, and read the **Lines** label; it starts its count over each time the slider moves. Find a setting where one version still gets most of its lines right and the other gets most of them wrong. Take a screenshot of each version at that setting, with its **Lines** label showing.

Leave the IDs of the class blocks and Variables as they are, because the autograder finds them by name.

The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save both flowgraphs and upload `L08-1000.grc` and `L08-2000.grc` together. An autograder compiles and runs each one, and tells you the speed and tones it measured and how many lines of text came back correct. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, with your table and your two screenshots as evidence, and include a documentation statement that covers both submissions.
   - You double the speed again, to 4000 baud. What fails first, and what would you change?
   - In the time it takes to send a line once at 1000 baud, you can send it twice at 2000 baud. At the noise setting in your screenshots, which would you choose? Would you choose the same at a lower noise setting?

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The L8 Lab decodes a recording whose tones and baud you find yourself, then fixes the decoder when a frequency offset stops it.
- Lesson 9 sends bits as amplitudes instead of frequencies: PAM.
:::

Today we built an FSK transmitter from a Frequency Mod block, a receiver from a filter, a quadrature demodulator, and a slicer, and a packet format that lets the receiver find each line of text. The L8 Lab is the hands-on version: read the tones and the symbol rate off a recording from a transmitter like today's, build a decoder with those settings and recover its message, then shift the recording by a hidden frequency offset, find out from the spectrum and the eye why the text stops, and retune the decoder until it comes back.

Lesson 9 changes what carries the bits. Pulse-amplitude modulation (PAM) sends each symbol as a pulse of a chosen height, and Lesson 10 sends ASCII text over it. Its receiver ends the same way as today's, with symbol timing and a slicer.
::::
