---
frame_view: true
---

# L6 - AM Simulation

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">AM Simulation</h1>

<div class="title-rule"></div>

Today we put a message on a carrier three ways in GNU Radio, and recover it from each one.

Module 3: Analog Modulation · Lesson 6

<div class="title-hero"><img src="../../viz/img/L06-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '3'">
  <li>I can describe DSB-AM, DSB-SC, and SSB and identify each on a spectrum.</li>
  <li>I can implement an AM modulator and demodulator in GNU Radio and verify demodulated audio against the source.</li>
</ol>
::::

::::{frame} Modulation Moves a Message Up to a Carrier
:class: figure-first

:::{present}
<img src="../../viz/img/L06-am-spectrum.png"
     alt="The L6 DSB-AM flowgraph's frequency sink: a carrier at 10 kHz with a pair of sidebands at 9 and 11 kHz and a smaller pair at 7.5 and 12.5 kHz"
     style="max-width: 1000px; max-height: 39vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Modulation** moves an audio message up to a **carrier** frequency, so each transmitter gets its own channel.
:::
:::{step} The tall line is the carrier, at 10 kHz.
:::
:::{step} The message is two tones, 1 and 2.5 kHz. Each tone makes a pair of lines, one on either side of the carrier.
:::
:::{takeaway}
Today we build this signal, DSB-AM, and two relatives. We receive each one and check it against the message.
:::

**Modulation** moves an audio message up to a **carrier** frequency, so each transmitter gets its own channel. Varying the carrier's amplitude with the message is **amplitude modulation** (AM), still on the air in AM broadcast, every aircraft radio, and HF voice links.

Open `L06-dsb-am.grc` and run it; no hardware is needed. The figure is its frequency sink. The message is two tones, 1 kHz and 2.5 kHz, on a 10 kHz carrier. The tall line in the middle is the carrier, and each tone makes a pair of lines on either side of it. Today we build this signal and two relatives, receive each one, and check the output against the message.
::::

::::{frame} The Envelope Carries the Message
:::{present}
<img src="../../viz/img/L06-dsbam.svg"
     alt="Three plots. The two-tone message over 2 ms, in teal. The DSB-AM signal, in blue, filling in under its envelope, 1 + m x(t) at m = 0.5, in purple; the envelope has the shape of the message and stays above zero. The spectrum: a carrier line at 10 kHz with short sideband lines at 9 and 11 kHz and at 7.5 and 12.5 kHz, spanning 5 kHz"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **DSB-AM** adds 1 to the scaled message and multiplies a carrier by the sum. The bracket is the **envelope**.
$$\begin{aligned} s(t) = {}&A_c\class{q1}{\left[1 + m\ \class{q2}{x(t)}\right]} \\ &\times \cos(2\pi f_c t) \end{aligned}$$
:::
:::{step} The **modulation index** $m$ sets how far the envelope swings. At $m = 0.5$ it stays between 0.5 and 1.5.
:::
:::{step} The 1 makes the carrier line. A message tone at $f$ makes two lines, as in Lesson 4's mixer.
$$f_c - f \quad\text{and}\quad f_c + f$$
:::
:::{step} The highest tone, $W = 2.5$ kHz, sets the bandwidth.
$$2W = 2(2.5) = 5\ \text{kHz}$$
:::

**Double-sideband AM** (DSB-AM, or simply AM) multiplies a carrier at $f_c$ by one plus the scaled message:

$$s(t) = A_c\left[1 + m\ x(t)\right]\cos(2\pi f_c t)$$

The message $x(t)$ stays between $-1$ and 1, and the **modulation index** $m$ is the slider that sets how far the carrier's amplitude swings: at $m = 0.5$, between 0.5 and 1.5 times $A_c$. The bracket is the **envelope**, the outline of the carrier's peaks, which is a copy of the message riding on a constant.

Multiplying by the carrier shifts the message's spectrum up to $f_c$, the same way Lesson 4's mixer moves a station. The product of two cosines is one at their difference plus one at their sum:

$$\begin{aligned}
&\cos(2\pi f t)\cos(2\pi f_c t) \\
&\quad = \tfrac{1}{2}\cos\left(2\pi (f_c - f) t\right) \\
&\quad + \tfrac{1}{2}\cos\left(2\pi (f_c + f) t\right)
\end{aligned}$$

The constant 1 becomes the carrier line, and each message tone at $f$ becomes two lines, one at $f_c + f$ in the **upper sideband** and one at $f_c - f$ in the **lower sideband**. On the opening figure the sideband lines sit well below the carrier, and the louder 1 kHz tone makes the taller pair; raise $m$ and every sideband line grows while the carrier stays put. The signal occupies $f_c - W$ to $f_c + W$, where $W$ is the highest message frequency, so its **bandwidth** is $2W$, 5 kHz for our message. The FCC spaces US AM broadcast stations 10 kHz apart for the same reason: each carries about 5 kHz of audio.
::::

::::{frame} Build the Transmitter and Receiver in One Flowgraph
:class: compare

:::{step} **Transmitter**: the blocks follow the equation. Add makes $x(t)$, Multiply Const applies $m$, Add Const adds 1, and Multiply puts it on the carrier.
<img src="../../viz/img/L06-grc-am-tx.png"
     alt="The transmitter blocks of L06-dsb-am.grc: two Signal Sources at 1 and 2.5 kHz into an Add, a Multiply Const, an Add Const of 1, and a Multiply with a 10 kHz Signal Source"
     style="max-width: 640px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Receiver**: Abs and a low-pass filter recover the envelope. A DC Blocker removes the 1, and an Audio Sink plays the message.
<img src="../../viz/img/L06-grc-am-rx.png"
     alt="The receiver blocks of L06-dsb-am.grc: Abs, a Decimating FIR Filter using lpf_taps, a Multiply Const of 1.5708, a DC Blocker, a volume Multiply Const, and an Audio Sink at 48 kHz"
     style="max-width: 640px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
The sound card takes 48,000 samples per second, so the **Audio Sink** paces the flowgraph and we leave out the Throttle.
:::

<img src="../../viz/img/L06-grc-dsb-am.png"
     alt="GNU Radio Companion with L06-dsb-am.grc open: two Signal Sources added to form the message, Multiply Const by m, Add Const 1, and a Multiply with a 10 kHz carrier source feed a frequency sink and a time sink; below, Abs, a Decimating FIR Filter, and Multiply Const pi over 2 form the envelope detector, followed by a DC Blocker, a volume control, and an Audio Sink"
     style="max-width: 1000px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

The top row of `L06-dsb-am.grc` is the transmitter, block for block from the equation: two Signal Sources add to make $x(t)$, a Multiply Const applies $m$, an Add Const adds the 1, and a Multiply mixes the result with a third Signal Source at $f_c$. Its output goes to a frequency sink and to a time sink that overlays the modulated signal on its envelope $1 + m\ x(t)$. The bottom row is the receiver, an **envelope detector**, which the next frames take apart. Its output goes to a second time sink for checking and, through a DC Blocker and a volume slider, to an **Audio Sink**, so we can listen to it.

The whole flowgraph runs at 48 kHz, a rate every laptop sound card supports. Lesson 5 said to use a Throttle only when no hardware sets the pace. The sound card is hardware: it takes exactly 48,000 samples per second, so the Audio Sink sets the pace and a Throttle would only cause audio dropouts.
::::

::::{frame} Check the Detector Against the Envelope
:class: compare

:::{step} The carrier fills in under its envelope, $1 + m\ x(t)$, in red.
<img src="../../viz/img/L06-am-scope.png"
     alt="QT GUI time sink at m = 0.5: the AM signal, in blue, fills in under a red envelope that swings between about 0.5 and 1.5 over 10 ms"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The detector output, in red, lies on the delayed envelope, in blue.
<img src="../../viz/img/L06-am-check.png"
     alt="QT GUI time sink at m = 0.5: the detector output, in red, lies on top of the delayed envelope, in blue"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
When the two traces lie on top of each other, the demodulated signal matches the source.
:::

The left time sink shows 10 ms of the transmitted signal in blue, with the envelope $1 + m\ x(t)$ in red. The carrier is 10 kHz, so 100 cycles fill the window and blur into a solid band, and the red trace outlines its peaks. The pattern repeats every 2 ms because 1 kHz and 2.5 kHz are both multiples of 500 Hz.

The right time sink compares the receiver's output, in red, with the envelope in blue. The two traces lie on top of each other, which is the check the objective asks for: the demodulated signal matches the source. The receiver's low-pass filter delays everything that passes through it by half its length, so the flowgraph's Delay block holds the envelope back the same 57 samples before the comparison.
::::

::::{frame} Abs and a Low-pass Filter Recover the Envelope
:::{present}
<img src="../../viz/img/L06-detector.svg"
     alt="Three plots over 2 ms at m = 0.5. The received AM signal swings positive and negative. After Abs, every half-cycle is positive, and a dashed teal line marks the average of the rectified carrier, 2 over pi. After the low-pass filter and the multiply by pi over 2, only the envelope remains, in purple"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Abs** flips the carrier's negative half-cycles up, as a diode does in hardware.
:::
:::{step} A **low-pass filter** keeps the slow envelope and removes the carrier, as a capacitor does. The rectified carrier averages to $\class{q2}{2/\pi}$ of its peak.
:::
:::{step} A Multiply Const restores the level.
$$\frac{\pi}{2} \times \class{q2}{\frac{2}{\pi}} = 1$$
:::
:::{step} A DC Blocker removes the constant 1, and what is left is the message.
:::

An AM receiver only has to recover the envelope; a diode and a capacitor do it in hardware. The bottom row of the flowgraph does the same with blocks. **Abs** is the diode: it flips the carrier's negative half-cycles up. The **low-pass filter** is the capacitor: it keeps the slowly varying envelope and removes the rest. After Abs, the envelope sits near 0 Hz and the rest of the signal sits at higher frequencies, which the filter of the next frame removes.

Averaging the rectified carrier leaves $2/\pi$ of its peak, so a Multiply Const of $\pi/2$ restores the envelope's original level. The DC Blocker then removes the constant 1, which carries no information, before the audio reaches the speaker.
::::

::::{frame} Set the Filter by Its Cutoff and Transition
:::{present}
<img src="../../viz/img/L06-lpf.svg"
     alt="The spectrum after Abs, from 0 to 24 kHz, with the filter response over it in purple. The filter passes the envelope's lines at 0, 1, and 2.5 kHz and falls to zero just past the 3 kHz cutoff, marked in teal. The copies near 8 and 20 kHz are outside it"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} A <span class="q2">cutoff</span> of 3 kHz keeps both message tones and removes the copies near 20 kHz.
:::
:::{step} A **transition** of 1 kHz sets the edge: the filter passes up to about 2.5 kHz and stops above about 3.5 kHz.
:::
:::{step} GNU Radio picks the length, here 115 taps. A narrower transition needs a longer filter.
:::
:::{step} The filter delays its output by half its length, 1.2 ms. The Delay block holds the envelope back to match.
$$\frac{115 - 1}{2} = 57\ \text{samples}$$
:::

The **Low-pass Filter Taps** variable designs a filter from the sample rate, a cutoff frequency, a transition width, and a window, and a **Decimating FIR Filter** block with decimation 1 applies it. We choose a 3 kHz cutoff and a 1 kHz transition, so the filter passes everything up to about 2.5 kHz, which keeps both message tones, and stops everything above about 3.5 kHz.

GNU Radio sets the number of taps from the transition width: a narrower transition needs a longer filter, and 1 kHz at 48 kHz gives 115 taps. A filter with $N$ taps delays its output by half its length:

$$\begin{aligned}
\frac{N-1}{2} &= \frac{115-1}{2} \\
&= 57\ \text{samples}
\end{aligned}$$

At 48,000 samples per second, 57 samples last 1.2 ms. The Delay block uses the expression `len(lpf_taps)//2`, so it follows the filter if we change it. Every receiver in this lesson uses these taps.
::::

::::{frame} Past m = 1, the Detector Folds the Message
:class: compare

:::{step} We set $m = 1.4$. The message's lowest point takes the bracket below zero.
$$1 + 1.4(-0.91) = -0.27$$
<img src="../../viz/img/L06-over-scope.png"
     alt="QT GUI time sink at m = 1.4: the red envelope 1 + m x(t) dips below zero once every 2 ms"
     style="max-width: 470px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Abs cannot return a negative number, so it folds the dip up.
$$\class{q1}{\left\vert \class{q2}{1 + m\ x(t)} \right\vert} = 0.27$$
<img src="../../viz/img/L06-overmod-dip.svg"
     alt="One dip of the bracket at m = 1.4. The teal dashed curve, 1 + m x(t), goes below zero, and the purple curve, the output of Abs, folds the same dip above zero"
     style="max-width: 470px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The detector output, in red, leaves the envelope at every dip, and the tones turn harsh.
<img src="../../viz/img/L06-over-check.png"
     alt="QT GUI time sink at m = 1.4: the detector output, in red, stays above zero where the delayed envelope, in blue, dips below it"
     style="max-width: 470px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
This is **overmodulation**. If $m \le 1$ and the message stays within $\pm1$, the bracket never goes negative.
:::

Keeping $m \le 1$ guarantees no overmodulation for any message with $\vert x(t)\vert \le 1$. Past that, the bracket $1 + m\ x(t)$ goes negative at the message's deepest troughs. Our message never quite reaches $-1$, so on the slider overmodulation starts a little above $m = 1$. The carrier's amplitude cannot be negative, so the detector sees the dips fold back up, as the red trace on the detector plot shows at $m = 1.4$, and the output no longer matches the message. This is **overmodulation**. At $m = 1.4$ the lowest point of our message, $-0.91$, takes the bracket to

$$1 + 1.4(-0.91) = -0.27$$

and Abs returns 0.27.

Drag $m$ slowly from 0.5 to 1.4 with the audio on. Watch for the red trace to split from the envelope, and listen for the tones to turn harsh. The frequency sink still shows the same five lines, with taller sidebands, because our Multiply block can multiply by a negative number.

Many real AM transmitters cannot. When the bracket goes negative, the carrier shuts off instead, and that clipping makes new lines that spread into the neighboring channel. That is why AM transmitters keep $m$ below 1.
::::

::::{frame} DSB-SC Drops the Carrier
:class: figure-first

:::{present}
<img src="../../viz/img/L06-sc-spectrum.png"
     alt="The L6 DSB-SC flowgraph's frequency sink: the four sideband lines at 7.5, 9, 11, and 12.5 kHz and no line at the 10 kHz carrier"
     style="max-width: 1000px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Double-sideband suppressed carrier** (DSB-SC) drops the 1 from the bracket.
$$s(t) = A_c\ x(t)\cos(2\pi f_c t)$$
:::
:::{step} No line appears at 10 kHz, so all of the power goes into the sidebands. The bandwidth is still 5 kHz.
:::
:::{step} The message goes negative, so the envelope is $\vert x(t)\vert$. An envelope detector outputs that folded signal.
:::
:::{takeaway}
DSB-SC needs a receiver that does not depend on the envelope.
:::

**Double-sideband suppressed carrier** (DSB-SC) drops the 1 from the bracket and multiplies the carrier by the message alone:

$$s(t) = A_c\ x(t)\cos(2\pi f_c t)$$

Open and run `L06-dsb-sc.grc`: its transmitter is the DSB-AM one with the Multiply Const and Add Const removed. The frequency sink shows the same four sideband lines and the same 5 kHz bandwidth, and nothing at 10 kHz. On the DSB-AM spectrum the carrier was the tallest line, yet it carries no information; it is there to keep the receiver simple.

Without the carrier, the envelope is $\vert x(t)\vert$, because the message itself goes negative. An envelope detector outputs that folded signal, the same as overmodulation, so DSB-SC needs a different receiver.
::::

::::{frame} Multiply by the Carrier Again to Bring the Message Back
:::{present}
<img src="../../viz/img/L06-sc-mixer.png"
     alt="A frequency sink on the DSB-SC receiver's Multiply output: lines at 1 and 2.5 kHz, and a copy of the four sideband lines around 20 kHz, at 17.5, 19, 21, and 22.5 kHz"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} A **coherent receiver** multiplies by its own copy of the carrier, a **local oscillator** (LO). With $a = 2\pi f_c t$:
$$x(t)\cos a \times \cos a$$
:::
:::{step} This is Lesson 4's mixer with equal frequencies. The difference is 0 Hz, and the sum is $2f_c = 20$ kHz.
$$\tfrac{1}{2} x(t) + \tfrac{1}{2} x(t)\cos 2a$$
:::
:::{step} The low-pass filter removes the copy near 20 kHz.
$$\tfrac{1}{2} x(t)$$
:::
:::{step} A Multiply Const of 2 restores the level.
$$2 \times \tfrac{1}{2} x(t) = x(t)$$
:::

A **coherent receiver**, also called a product detector, multiplies the received signal by its own copy of the carrier, a **local oscillator** (LO), and low-pass filters the product. The mixer relation of Lesson 4 shows why the message comes back. With $a = b = 2\pi f_c t$, the difference is 0, and $\cos 0 = 1$:

$$\begin{aligned}
&x(t)\cos a \cos a \\
&\quad = \tfrac{1}{2} x(t)\cos 0 + \tfrac{1}{2} x(t)\cos 2a \\
&\quad = \tfrac{1}{2} x(t) + \tfrac{1}{2} x(t)\cos(4\pi f_c t)
\end{aligned}$$

The figure is a frequency sink on that Multiply's output: the message is back at 1 and 2.5 kHz, with a copy around $2f_c = 20$ kHz that the filter removes. A Multiply Const of 2 restores the level.

<img src="../../viz/img/L06-sc-phi0.png"
     alt="The DSB-SC flowgraph's time sink with the receiver's LO phase at 0 degrees: the coherent receiver's output lies on the message, and the envelope detector's output is a filtered, rectified copy"
     style="max-width: 820px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">

The flowgraph builds both receivers side by side. On its time sink, above, the message is blue, the coherent receiver is red on top of it, and the envelope detector is green and does not match. Switch the Listen To menu between Coherent and Envelope and hear the difference.
::::

::::{frame} An LO Phase Error Shrinks the Output
:::{present}
<img src="../../viz/img/L06-sc-phase.png"
     alt="The DSB-SC flowgraph's phase slider and time sink at two settings. At 30 degrees the coherent receiver's red trace is slightly smaller than the message. At 90 degrees it is a flat line at zero"
     style="max-width: 620px; max-height: min(62vh, 56vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} We turn the receiver's LO by a phase $\phi$. The difference term is now $\cos\phi$ instead of 1.
$$\begin{aligned} &\tfrac{1}{2} x(t)\cos\phi \\ &+ \tfrac{1}{2} x(t)\cos(2a + \phi) \end{aligned}$$
:::
:::{step} After the filter and the multiply by 2, the output is $x(t)\cos\phi$.
:::
:::{step} At 30° the red trace shrinks a little, and at 90° it is flat.
$$\cos 30^\circ = 0.87 \quad \cos 90^\circ = 0$$
:::
:::{step} A frequency error is worse. The phase drifts continuously, and the output fades in and out.
:::
:::{takeaway}
Here both oscillators use the same `fc`. A real transmitter has to help, as FM stereo does with a 19 kHz **pilot tone**.
:::

The coherent receiver works only if its LO matches the transmitter's carrier in both frequency and phase. Drag the LO phase slider and watch the red trace: a phase error $\phi$ multiplies the output by $\cos\phi$. In the product, with $a = 2\pi f_c t$, the difference term is no longer $\cos 0$:

$$\begin{aligned}
&x(t)\cos a \cos(a + \phi) \\
&\quad = \tfrac{1}{2} x(t)\cos\phi \\
&\quad + \tfrac{1}{2} x(t)\cos(2a + \phi)
\end{aligned}$$

The filter removes the second term, and the multiply by 2 leaves $x(t)\cos\phi$, so $30°$ leaves a peak of $\cos 30° = 0.87$ of the in-phase peak, and at $90°$ the output vanishes, as the flat red trace shows. A frequency error is worse: the phase drifts continuously and the output fades in and out.

Here both oscillators come from the same `fc` variable, so they match. A real DSB-SC receiver has no carrier to copy, so the transmitter has to help. FM stereo sends a 19 kHz **pilot tone** so receivers can rebuild the 38 kHz LO for its DSB-SC subcarrier; Lesson 7 shows it in the FM multiplex.
::::

::::{frame} SSB Sends One Sideband
:class: compare

:::{step} **Upper sideband** (USB): the lines at $f_c + f$ stay, at 11 and 12.5 kHz.
<img src="../../viz/img/L06-ssb-usb.png"
     alt="Frequency sink from L06-ssb.grc with USB selected: lines at 11 and 12.5 kHz, and the lower pair suppressed far below them"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Lower sideband** (LSB): the lines at $f_c - f$ stay, at 9 and 7.5 kHz. The higher tone is now the lower line.
<img src="../../viz/img/L06-ssb-lsb.png"
     alt="Frequency sink from L06-ssb.grc with LSB selected: lines at 9 and 7.5 kHz, and the upper pair suppressed far below them"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{takeaway}
The two sidebands carry the same information, so **single sideband** (SSB) sends one. It needs $W = 2.5$ kHz, half the bandwidth of DSB.
:::

The two sidebands are mirror images, so either one alone carries the whole message. **Single sideband** (SSB) sends one: the **upper sideband** (USB) or the **lower sideband** (LSB). It has no carrier and needs half the bandwidth, which is why it is the standard for long-range HF voice.

Open and run `L06-ssb.grc` and switch its Sideband menu; the figures show both settings. With USB selected, the lines at 11 and 12.5 kHz remain and the lower pair sits far below the kept lines. With LSB selected, only the lines at 9 and 7.5 kHz remain. Note that the LSB reverses the message's spectrum: the higher tone is the line farther below the carrier.
::::

::::{frame} A Complex Signal Has One Side to Shift
:class: figure-first

:::{present}
<img src="../../viz/img/L06-grc-ssb-tx.png"
     alt="The transmitter of L06-ssb.grc in GNU Radio Companion: Add, Hilbert, a Multiply with a complex 10 kHz Signal Source, Complex To Real, and a frequency sink"
     style="max-width: 1000px; max-height: 18vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
<img src="../../viz/img/L06-ssb-steps.svg"
     alt="Four spectra, one under each stage. The real message has lines at plus and minus 1 and 2.5 kHz. After Hilbert, in purple, only the positive pair remains. After the Multiply, a teal arrow shows that pair shifted up by f c to 11 and 12.5 kHz. The real part has lines at plus and minus 11 and 12.5 kHz, which is the upper sideband"
     style="max-width: 1100px; max-height: 20vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The message is real, so its spectrum has two sides, as in Lesson 5.
:::
:::{step} **Hilbert** makes a complex signal, $\class{q1}{z(t)},$ with only the positive side.
:::
:::{step} A Multiply by a complex tone shifts it up by $\class{q2}{f_c}$.
$$\class{q1}{z(t)}\ \class{q2}{e^{j2\pi f_c t}}$$
:::
:::{step} **Complex To Real** gives the USB.
$$\mathrm{Re}\left\{\class{q1}{z(t)}\ \class{q2}{e^{j2\pi f_c t}}\right\}$$
:::
:::{takeaway}
This is the **phasing method**. Set the complex tone to $-f_c$ and the same blocks make the LSB.
:::

The flowgraph makes SSB by the **phasing method**, as in the GNU Radio wiki's SSB transceiver example. The **Hilbert** block turns the message into a complex signal with only positive frequencies, like Lesson 5's complex tone that turned in one direction. A real message has two sides because a real cosine is two complex tones, one at $+f$ and one at $-f$; the Hilbert block's output, $z(t)$, keeps only the one at $+f$.

A Multiply by a complex Signal Source at $+f_c$ moves those frequencies to just above $f_c$, and Complex To Real gives the USB:

$$s(t) = \mathrm{Re}\left\{z(t)\ e^{\pm j2\pi f_c t}\right\}$$

The Sideband menu just flips the source's frequency to $-f_c$ for LSB. The Hilbert block is a 129-tap filter, and its imperfection is why the unwanted sideband sits far below the kept lines rather than gone.

<img src="../../viz/img/L06-grc-ssb.png"
     alt="GNU Radio Companion with L06-ssb.grc open: the message feeds a Hilbert block, whose complex output multiplies a complex 10 kHz Signal Source; Complex To Real gives the SSB signal, which feeds a frequency sink and a product detector made of a Multiply with a real 10 kHz source, a Decimating FIR Filter, and a Multiply Const of 2"
     style="max-width: 1000px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
::::

::::{frame} A Tuning Error Shifts Every SSB Tone
:::{present}
<img src="../../viz/img/L06-ssb-mistuned.png"
     alt="The SSB flowgraph's time sink with a receiver tuning error of 200 Hz: the product detector's output no longer lies on the delayed message because each tone has shifted in frequency"
     style="max-width: 620px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} In USB, a message tone at $f$ arrives at $f_c + f$. The receiver is the same multiply and filter as DSB-SC, which keep the difference.
$$(f_c + f) - f_c = f$$
:::
:::{step} We tune the receiver's LO high by $\Delta f$.
$$\begin{aligned} &(f_c + f) - (f_c + \Delta f) \\ &\quad = f - \Delta f \end{aligned}$$
:::
:::{step} At $\Delta f = 200$ Hz, both tones come out 200 Hz low, and the traces drift apart.
$$\begin{aligned} 1000 - 200 &= 800\ \text{Hz} \\ 2500 - 200 &= 2300\ \text{Hz} \end{aligned}$$
:::
:::{takeaway}
The pitch shifts, but the audio never fades, so an operator tunes by ear until the voice sounds natural.
:::

The SSB receiver is the same product detector as DSB-SC: multiply by a cosine at $f_c$, low-pass filter, and multiply by 2. Tuned exactly, its output lies on the message for USB and LSB alike. Now select USB and drag the tuning slider to $+200$ Hz: every tone moves down by 200 Hz, so the traces drift apart, as in the figure. The tone at $f$ arrives at $f_c + f$, and the receiver subtracts its own LO frequency:

$$(f_c + f) - (f_c + \Delta f) = f - \Delta f$$

The 1 kHz tone comes out at 800 Hz, and the 2.5 kHz tone at 2300 Hz. On LSB the same error raises the tones.

Listen while you drag. The pitch shifts, but the audio never fades, and a voice stays intelligible out to about 100 Hz of error. That is why an SSB receiver needs no carrier recovery: the operator turns the tuning knob until the voice sounds natural.
::::

::::{frame} Compare All Four in the AM Explorer
:class: viz-frame

:::{depth}
The left panel plots 2 ms of the signal, its envelope in purple, and the message in dashed teal; the right panel shows the spectral lines around the 10 kHz carrier. It starts with one tone and DSB-AM at $m = 0.5$; notice the envelope follow the message. Raise $m$ past 1 and watch the envelope fold. Then switch to two tones, the flowgraphs' message, and drag $m$ again. Switch to DSB-SC and the carrier line disappears, while the envelope becomes $\vert x(t)\vert$. Switch to USB or LSB and notice the bandwidth halve, and that the envelope of the two-tone SSB signal is not the message at all, which is why SSB needs a product detector.
:::

:::{present}
<iframe src="../../viz/am-explorer.html"
        width="100%" height="427"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="AM explorer: DSB-AM, DSB-SC, USB, and LSB in time and frequency, with the modulation index, bandwidth, carrier line, and whether an envelope detector recovers the message">
</iframe>
:::
::::

::::{frame} Two Questions Identify Each One
:class: figure-first

:::{present}
| | DSB-AM | DSB-SC | SSB |
| :-- | :-: | :-: | :-: |
| Carrier line | yes | no | no |
| Sidebands | two | two | one |
| Bandwidth | $2W$ | $2W$ | $W$ |
| Receiver | envelope | coherent | product |
:::
:::{step} Is there a steady line at the center? Only DSB-AM has one.
:::
:::{step} Is the signal symmetric about its center? DSB-AM and DSB-SC are, and SSB sits on one side.
:::
:::{takeaway}
DSB-AM puts most of its power in a carrier so the receiver can be simple. DSB-SC and SSB drop the carrier, so the receiver supplies its own.
:::

On any spectrum display, ask two questions. Is there a steady line at the center? Only DSB-AM has one. Is the signal symmetric about its center? DSB-AM and DSB-SC are; SSB sits on one side, above the carrier frequency for USB and below for LSB. A voice SSB signal on a waterfall is a band about 3 kHz wide that comes and goes with speech, with no line beside it.

The last row says what to build to receive each one.

DSB-AM puts most of its power in a carrier so the receiver can be an envelope detector. DSB-SC and SSB drop the carrier, and the receiver has to supply its own.
::::

::::{frame} On an SDR, the Envelope Is One Block
:class: figure-first

:::{present}
<img src="../../viz/img/L06-on-air.svg"
     alt="A log frequency axis with four bands. AM broadcast, 0.54 to 1.7 MHz, and aircraft, 118 to 137 MHz, are DSB-AM, in blue. HF voice, 3 to 30 MHz, is SSB, and FM stereo at 88 to 108 MHz has DSB-SC inside it, both in purple. A teal arrow marks where the course PlutoSDRs tune, from 70 MHz up"
     style="max-width: 1100px; max-height: 32vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} AM broadcast and aircraft radio send a carrier. HF voice and the DSB-SC inside FM stereo, in <span class="q1">purple</span>, do not.
:::
:::{step} An SDR's samples are centered on its tuned frequency, so the carrier arrives at 0 Hz.
:::
:::{step} The envelope is the magnitude of each sample, and **Complex to Mag** computes it.
$$\sqrt{I^2 + Q^2}$$
:::
:::{takeaway}
Lesson 7 builds this receiver for the aircraft band, which our PlutoSDRs can tune.
:::

Each of today's signals is on the air. AM broadcast fills 540 to 1700 kHz, and every aircraft and control tower talks in AM between 118 and 137 MHz, including the recorded airport weather broadcasts (ATIS), which make a good first target for Lesson 7's AM receiver. SSB carries long-range HF voice: military and maritime stations use USB, and amateurs use LSB below 10 MHz and USB above it. DSB-SC rides inside every FM stereo broadcast.

An SDR delivers complex samples centered on its tuned frequency, so a signal arrives with its carrier already at 0 Hz. The envelope is then the magnitude of each sample, the distance from the origin in Lesson 3's plane:

$$\sqrt{I^2 + Q^2}$$

The whole envelope detector is one **Complex to Mag** block, which is what GNU Radio's AM Demod block contains. An SSB receiver on an SDR keeps the real part after a frequency shift. Lesson 7 builds the AM receiver around a PlutoSDR.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L06-dsb-am.grc" download>L06-dsb-am.grc</a>: a two-tone message as DSB-AM on a 10 kHz carrier, with an envelope detector, a modulation-index slider, and audio out. No hardware needed.
- <a class="doc-link" href="../../grc/L06-dsb-sc.grc" download>L06-dsb-sc.grc</a>: the same message as DSB-SC, with a coherent receiver and an envelope detector side by side and an LO phase slider.
- <a class="doc-link" href="../../grc/L06-ssb.grc" download>L06-ssb.grc</a>: the same message as USB or LSB by the phasing method, with a product detector and a tuning-error slider.

Each flowgraph plays its receiver's output through your laptop's speakers; start with the volume low. Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L06-dsb-am.grc` from the radioconda prompt.

This lesson follows Dr. Rogers's 2025 slides, *AM Simulation*, which set the topics, and these pages:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Simulation_example:_Single_Sideband_transceiver" target="_blank" rel="noopener">GNU Radio wiki, Simulation example: Single Sideband transceiver</a>, for the SSB build
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Your_First_Flowgraph" target="_blank" rel="noopener">GNU Radio wiki, Your First Flowgraph</a> and <a class="doc-link" href="https://wiki.gnuradio.org/index.php?title=Runtime_Updating_Variables" target="_blank" rel="noopener">Runtime Updating Variables</a>, for the sliders that set $m$, the LO phase, and the tuning error
- <a class="doc-link" href="https://pysdr.org/content/filters.html" target="_blank" rel="noopener">PySDR, Filters</a>, which the 2025 deck cites, for the low-pass filter

The deck's opening sampling and data-type demos are in Lesson 5.
::::

::::{frame} Summary
:class: read-only

| Signal | Transmitter | Spectrum | Receiver | Number to remember |
| :-- | :-- | :-- | :-- | :-- |
| DSB-AM | $[1 + m\ x(t)]\cos(2\pi f_c t)$ | carrier and two sidebands, $2W$ | Abs, low-pass, $\times\pi/2$ | $m \le 1$ |
| DSB-SC | $x(t)\cos(2\pi f_c t)$ | two sidebands, $2W$ | multiply by LO, low-pass, $\times 2$ | $90°$ LO error: no output |
| SSB | $\mathrm{Re}\{z(t)\ e^{\pm j2\pi f_c t}\}$ | one sideband, $W$ | product detector at $f_c$ | $\Delta f$ shifts the audio |
::::

::::{frame} Preparing for the Lab
:class: read-only doc-links

Part 1 of the L6 Lab packet is your predictions, made before the lab period for the lab's own message. A step of the lab checks each one:

| Part 1 prediction | Method on this page | Checked in |
| :-- | :-- | :-- |
| Table A: the lines of DSB-AM | "The Envelope Carries the Message" | Step 9 |
| Table A: the lines of DSB-SC | "DSB-SC Drops the Carrier" | Step 12 |
| Table A: the lines of LSB | "SSB Sends One Sideband" | Step 16 |
| Table B: the coherent receiver's peak at an LO phase error | "An LO Phase Error Shrinks the Output" | Step 13 |

Bring headphones: every receiver in the lab plays through the Audio Sink.

- <a class="doc-link" href="../../labs/ECE448_Lab_L06_AMSimulation_blank.pdf" target="_blank" rel="noopener">L6 Lab packet (PDF)</a>
- <a class="doc-link" href="../L06-lab-am-simulation/index.html">L6 Lab page</a>
::::

::::{frame} Assignment: Put Your Voice on a Carrier
:::{present}
<img src="../../viz/img/L06-grc-voice.png"
     alt="Two pieces of the GRC canvas. In class: Signal Sources at 1 and 2.5 kHz into an Add, then the Multiply Const that applies m. In your copy: a Wav File Source set to voice.wav, with Repeat on, into a Decimating FIR Filter that uses lpf_taps, then the same Multiply Const"
     style="max-width: 560px; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Record a few seconds of your voice. Export it as a mono WAV at 48 kHz, with its peak at 1.
:::
:::{step} In your copy of <a href="../../grc/L06-dsb-am.grc" download>L06-dsb-am.grc</a>, replace the two tones with a **Wav File Source** and a low-pass filter.
:::
:::{step} Run it at $m = 0.5$ and listen to yourself through the envelope detector.
:::
:::{step} Raise $m$ past 1. Listen, and watch the time plots and the spectrum.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about what you heard and saw.
:::

This assignment replaces the two-tone message in the class flowgraph with your own voice. It needs your laptop, a microphone, and headphones, and no radio.

**Record your voice.** <a href="https://www.audacityteam.org/download/" target="_blank" rel="noopener">Audacity</a> is free, runs on Windows, macOS, and Linux, and needs no account.

1. Record five to ten seconds of speech, then stop. Leave a short pause at the end, because the recording will repeat.
2. Select all of it and choose Effect, then Normalize (newer versions list it under Volume and Compression). Check "Remove DC offset", set the peak amplitude to 0 dB, and apply. A peak of 0 dB is a sample value of 1, so $x(t)$ stays between $-1$ and 1, as the equation needs.
3. Choose File, then Export Audio, and save it to your computer as `voice.wav`: format WAV, mono, 48000 Hz, signed 16-bit PCM. In versions before 3.4, set the Project Rate at the bottom of the window to 48000 before you export.

The rate matters. The Wav File Source does not convert the file's sample rate, so a 44.1 kHz file plays fast and high in a 48 kHz flowgraph.

**Change the flowgraph.** Open `L06-dsb-am.grc` and use File, Save As to make your own copy.

4. Delete the 1 kHz and 2.5 kHz Signal Sources and the Add block. Keep the 10 kHz Signal Source, which is the carrier.
5. Add a **Wav File Source**, from Audio in the block library. Set File to your `voice.wav`, Repeat to Yes, and N Channels to 1.
6. Add a **Decimating FIR Filter**, from Filters, with Type Float->Float (Real Taps), Decimation 1, and Taps `lpf_taps`. Connect the Wav File Source to it, and connect it to the Multiply Const that applies $m$. Speech has energy well above 3 kHz, and the receiver's filter stops there, so we limit the message to the same 3 kHz before we send it.
7. In the **Modulation index m** QT GUI Range, set Stop to 3. A voice reaches its peak only for a moment, so it takes more than the class slider's 1.5 to hear the change.
8. In both QT GUI Time Sinks, set Number of Points to 4800, which shows 100 ms at a time, and set Y min to $-4$ and Y max to 4.
9. In the DC Blocker, set Length to 256. At 32 it also weakens everything below about 500 Hz, which the class tones did not need and your voice does.

Do not add a Throttle, because the Audio Sink still sets the pace. Leave the IDs of the class blocks as they are, because the autograder turns the slider `m` by name. If you hear nothing, check the volume slider and the file's path.

**Run it.**

10. Put on headphones, start with the volume low, and run it at $m = 0.5$. The two traces on the "Detector output against the envelope" plot should lie on top of each other. Take one screenshot of the window while you are speaking in the recording.
11. Raise $m$ slowly past 1, up to 3, and listen at each setting. Take a second screenshot at a setting where the two traces come apart. To hold a plot still, click it with the middle mouse button and choose Stop, or take a few screenshots and keep the best one.

The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save the flowgraph and upload the `.grc` file, without your recording. An autograder compiles it, plays a test recording through your Wav File Source, turns the $m$ slider, and tells you what it measured. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, with what you heard and your two screenshots as evidence, and include a documentation statement that covers both submissions.
   - Would you choose AM for a battery-powered radio? What would you give up either way?
   - You raise $m$ to make the received audio louder. How would you decide where to stop for your voice, and would you stop at the same setting for a steady tone? Explain from what the envelope detector does.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The L6 Lab builds DSB-AM from an empty canvas and measures DSB-SC and SSB.
- Lesson 7 receives real AM and FM with a PlutoSDR.
:::

Today we built DSB-AM, DSB-SC, and SSB transmitters in GNU Radio, received each one, and compared the output with the message on a time sink and by ear. The L6 Lab is the hands-on version: build the DSB-AM flowgraph yourself, find its overmodulation point with the slider, and then watch and listen to what LO phase and tuning errors do to the DSB-SC and SSB receivers.

Lesson 7 replaces the simulated transmitter with the air. A PlutoSDR delivers complex samples, the envelope detector becomes a Complex to Mag block, and we receive an aircraft band AM station, then a broadcast FM station with its RDS data.
::::
