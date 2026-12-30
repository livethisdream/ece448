---
frame_view: true
---

# L12 - CW

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">CW</h1>

<div class="title-rule"></div>

Today we send a line of Morse code on a carrier, receive it in noise, and decode it back into text.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 12

<div class="title-hero"><img src="../../viz/img/L12-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'">
  <li>I can transmit and receive CW (Morse) using GNU Radio and decode a received CW stream.</li>
</ol>
::::

::::{frame} Send and Receive Morse Code
:::{present}
<img src="../../viz/img/L12-link-clean.png"
     alt="Three parts of the L12 link flowgraph running at noise amplitude 1 with a 200 Hz CW filter and a threshold of 0.3: the waterfall shows the keyed carrier as a broken vertical line at plus 5 kHz; the envelope sits near 0.64 during each mark and near 0.04 between them, with the red key trace on top of it; and the Received label repeats USAFA ECE 448"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A keyer switches a carrier on and off in Morse code. The waterfall shows it as a broken line at $+5$ kHz.
:::
:::{step} The receiver tunes to that carrier and recovers its on-off **envelope**, the blue trace.
:::
:::{step} It decides from the envelope when the key was down. That is the red trace.
:::
:::{step} A decoder turns the marks and spaces back into letters, in the Received label.
:::

The figure is today's flowgraph, `L12-cw-link.grc`, running, with its sliders left out of the picture. In class I run a finished copy. In your download everything works up to the key, the red trace, and the CW Decoder is empty, because writing it is this lesson's assignment. A keyer turns the line `USAFA ECE 448` into Morse code and switches a carrier on and off with it. The carrier sits 5 kHz above the center of a 32 kHz band, and on the waterfall it appears as a broken vertical line, because the key keeps switching it off. The receiver tunes to that carrier, recovers its on-off **envelope**, the blue trace, and decides from it when the key was down, the red trace. A decoder then turns those marks and spaces back into letters, shown in the Received label.

Lesson 11 showed how to write a custom block. The keyer and the decoder in this flowgraph are two Embedded Python Blocks, and everything between them is standard GNU Radio.
::::

::::{frame} CW Is On-Off AM
:class: figure-first

:::{present}
<img src="../../viz/img/L12-key-carrier.svg"
     alt="The key for the letter A, a dit and a dah, times a carrier equals the CW signal: a short burst of carrier and a long one"
     style="max-width: 1150px; max-height: 28vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The key is 1 for a **mark**, a <span class="q2">dit</span> or a <span class="q1">dah</span>, and 0 for a **space**.
:::
:::{step} We multiply the key by a carrier. The carrier is on for a mark and off for a space.
:::
:::{step} The result is **CW**, for continuous wave. Its envelope is the key, so the receiver only has to recover the envelope.
:::
:::{takeaway}
CW is about 100 Hz wide at ordinary speeds. A narrow filter keeps the noise floor low, so CW reaches far on little power.
:::

**CW**, for continuous wave, is the oldest radio modulation still in use. The transmitter keys a carrier on and off: on for a **mark**, a dit or a dah, and off for a **space**. In the terms of Lesson 6, it is AM whose message is 0 or 1, so the receiver only has to recover the envelope and decide whether the carrier is there.

Lesson 2 showed that a narrower bandwidth lowers the noise floor, and CW is one of the narrowest signals in use, about 100 Hz wide at ordinary speeds, so a CW receiver can use a narrow filter and copy a weak signal. Amateur operators still use it: most U.S. amateur HF bands set aside their lowest segments, such as 7.000 to 7.125 MHz in the 40 m band, for CW and data, with no voice. Aircraft navigation beacons such as VORs and NDBs still identify themselves with a two- or three-letter Morse code identifier, and pilots check it before they use the beacon.
::::

::::{frame} Morse Code Counts in Units
:class: figure-first

:::{present}
<img src="../../viz/img/L12-paris-timing.svg"
     alt="The word PARIS keyed on a grid of Morse units: marks of 1 unit for each dit, in teal, and 3 units for each dah, in purple; gaps of 1 unit inside a letter, 3 units between letters, and 7 units after the word, 50 units in all"
     style="max-width: 1150px; max-height: 37vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} One **unit** is the length of a <span class="q2">dit</span>. A <span class="q1">dah</span> lasts 3 units.
:::
:::{step} The key stays up 1 unit inside a letter, 3 between letters, and 7 between words.
:::
:::{step} PARIS with its word gap is exactly 50 units, so operators use it as the standard word.
:::
:::{takeaway}
The receiver compares lengths. It can tell a dit from a dah without knowing any absolute time.
:::

Morse code measures everything in one time **unit**, the length of a dit. A dah lasts 3 units. The key stays up for 1 unit between the marks of one letter, for 3 units between letters, and for 7 units between words. The receiver needs nothing else: it can tell a dit from a dah and a letter gap from a word gap by comparing lengths, without knowing any absolute time.

The figure keys the word PARIS on that grid. Its 14 marks and the gaps between them, including the 7-unit gap that ends the word, add up to exactly 50 units. Operators use PARIS as the standard word for measuring speed, which the next frame turns into a formula.
::::

::::{frame} Words per Minute Sets the Dit
:class: chain

:::{step} At one **word per minute** (WPM), we send PARIS, 50 units, in 60 s.
$$\frac{60\text{ s}}{50\text{ units}} = 1.2\text{ s per unit}$$
:::
:::{step} At $W$ words per minute, each unit is $W$ times shorter. One unit is one dit.
$$t_\text{dit} = \frac{1.2\text{ s}}{W}$$
:::
:::{step} Our link sends at 20 WPM.
$$\frac{1.2\text{ s}}{20} = 60\text{ ms}$$
:::
:::{step} Our line, `USAFA ECE 448`, is 126 units long with its last word gap.
$$126 \times 60\text{ ms} = 7.56\text{ s}$$
:::

A speed of one **word per minute** (WPM) sends PARIS, 50 units, once a minute, so one unit lasts $60/50 = 1.2$ s. At $W$ words per minute the unit, the length of one dit, is

$$t_\text{dit} = \frac{1.2\text{ s}}{W}.$$

At 20 WPM a dit lasts 60 ms, a dah 180 ms, and PARIS 3.0 s, which is 20 words in a minute.

| Speed | Dit | Dah | Gap between words | `USAFA ECE 448`, 126 units |
| :-: | :-: | :-: | :-: | :-: |
| 5 WPM | 240 ms | 720 ms | 1.68 s | 30.2 s |
| 10 WPM | 120 ms | 360 ms | 0.84 s | 15.1 s |
| 20 WPM | 60 ms | 180 ms | 0.42 s | 7.56 s |
| 30 WPM | 40 ms | 120 ms | 0.28 s | 5.04 s |
| 40 WPM | 30 ms | 90 ms | 0.21 s | 3.78 s |

Our line, `USAFA ECE 448`, is 126 units long with its final word gap, so the link sends it once every 7.56 s at 20 WPM. A word of real text is not exactly 50 units, since E is 1 unit long and 0 is 19, but PARIS is close to the average word of English text.
::::

::::{frame} The Morse Keyer
:class: figure-first

:::{present}
<img src="../../viz/img/L12-chain-keyer.png"
     alt="The L12 keyer flowgraph in GNU Radio Companion: two Morse Keyer blocks with the message USAFA ECE 448 at 20 WPM, one with an edge time of 0 ms and one of 5 ms, each followed by a Throttle at 8 kHz, both feeding a QT GUI Time Sink and a QT GUI Frequency Sink with an FFT size of 8192"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **Morse Keyer** looks up each letter and outputs 1 while the key is down and 0 while it is up.
:::
:::{step} The top keyer changes in one sample, which is **hard keying**. The bottom one shapes each edge over 5 ms, the **edge time**.
:::
:::{step} We compare the two in time and in frequency.
:::

`L12-cw-tx.grc` compares two keyers. The **Morse Keyer** is an Embedded Python Block: it looks up each letter of `msg` in the Morse table, lays out the marks and gaps on the unit grid at the chosen WPM, and outputs one float per sample, 1 while the key is down and 0 while it is up. Multiplied by a carrier, that stream is the CW signal. Here we look at the stream itself, which is the carrier's envelope, at 8 kHz.

The top keyer switches between 0 and 1 in one sample, which is **hard keying**. The bottom one shapes each edge along a raised cosine over the **edge time**, 5 ms by default, and a slider changes it. A dit at 20 WPM lasts 60 ms, so a 5 ms edge changes its shape only slightly.

The figure leaves out the variables and sliders and moves the blocks closer together.
::::

::::{frame} Hard Keying Makes Key Clicks
:::{present}
<img src="../../viz/img/L12-tx-clicks.png"
     alt="The L12 keyer running at 20 WPM: the time sink shows one key-down edge, the hard-keyed trace jumping from 0 to 1 at once and the shaped trace rising over 5 ms; the frequency sink shows the hard-keyed spectrum falling only to about minus 75 dB at plus and minus 4 kHz, while the shaped spectrum falls below minus 120 dB beyond about 2 kHz from the carrier"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} In time, the two edges look almost the same.
:::
:::{step} In frequency they do not. Hard keying, in blue, is still above $-80$ dB at 4 kHz from the carrier.
:::
:::{step} The shaped edges, in red, fall below $-120$ dB beyond about 2 kHz.
:::
:::{takeaway}
A receiver tuned nearby hears the blue spread as a click at every edge, a **key click**. Shaping the edges removes it.
:::

The time sink triggers on each key-down and shows 10 ms before it and 30 ms after. Both traces reach 1 within 5 ms and look almost the same in time, but their spectra differ. The hard-keyed spectrum, in blue, falls slowly on both sides of the carrier and is still above $-80$ dB at the edges of the plot, 4 kHz away. The shaped spectrum, in red, falls much faster and is below $-120$ dB beyond about 2 kHz from the carrier.

A receiver tuned to a frequency near a hard-keyed transmitter hears that spread as a click at every edge, and operators call it a **key click**. Shaping the edges removes the clicks without changing what the receiver decodes, so CW transmitters shape their keying, typically with edges of a few milliseconds.

Drag the edge-time slider while the flowgraph runs and watch the red spectrum: at its lowest setting, 1 ms, it already sits a little below the blue one, and as the edge grows, the skirts fall away from the carrier. The edge has to stay well under a dit, though, or the dits lose their flat tops. At 40 WPM a dit lasts 30 ms, and 5 ms edges still leave 25 ms of it at full power.
::::

::::{frame} CW Keyer Explorer
:class: viz-frame

:::{depth}
The left panel shows the whole message as marks and spaces, and below it the first key-down edge enlarged, hard keying in gray and the shaped edge in blue. The right panel shows the spectrum within 1 kHz of the carrier. Start with PARIS at 20 WPM: the readouts give a 60 ms dit and a 3.00 s message. Drag the edge time from 5 ms to 0 and watch the blue spectrum rise until it overlaps the gray one, while the "1 kHz away, vs hard" readout climbs to 0 dB. Then raise the speed: the dits get shorter, the spectrum widens, and the 99% bandwidth readout, the width that holds 99% of the power, grows.
:::

:::{present}
<iframe src="../../viz/cw-keyer.html"
        width="100%" height="427"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="CW keyer explorer: a message keyed as Morse code at a chosen speed and edge time, its envelope, its first edge enlarged, and its spectrum compared with hard keying">
</iframe>
:::
::::

::::{frame} The CW Receiver
:class: figure-first

:::{present}
<img src="../../viz/img/L12-chain-rx.png"
     alt="The receiver half of the L12 link in GNU Radio Companion: a Frequency Xlating FIR Filter, a Multiply by a 700 Hz Signal Source, Complex To Real, a band-pass Decimating FIR Filter, Abs, a low-pass Decimating FIR Filter, Threshold, and the CW Decoder, with a Fast Multiply Const and an Audio Sink on a branch after the band-pass filter"
     style="max-width: 1150px; max-height: 32vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The Xlating filter tunes to the carrier. The next two blocks, the **product detector**, make it a 700 Hz tone.
:::
:::{step} A band-pass **CW filter**, 200 Hz wide, removes most of the noise.
:::
:::{step} **Abs** and a low-pass filter recover the envelope, as in Lesson 6.
:::
:::{step} **Threshold** turns the envelope into a key, and the **CW Decoder** turns the key into letters.
:::

<img src="../../viz/img/L12-grc-link.png"
     alt="The whole L12 link flowgraph in GNU Radio Companion: the Morse Keyer, Throttle, Float To Complex, and a Multiply by a 5 kHz Signal Source make the CW signal, and an Add with a Noise Source is the channel; the receiver runs along the bottom, with an audio branch, a waterfall sink, and a time sink"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The top row of the flowgraph is the transmitter and the channel. The Morse Keyer's output becomes a complex carrier at 5 kHz, and a **Noise Source** adds complex Gaussian noise whose amplitude a slider sets. The receiver starts with a **Frequency Xlating FIR Filter**, as in Lesson 7: it moves the 5 kHz carrier to 0 Hz, keeps ±600 Hz around it, and decimates by 4 to 8 kHz.

The rest of the receiver works at audio rates. The product detector makes the carrier audible as a 700 Hz tone, and an **Audio Sink** plays it. A band-pass **CW filter** 200 Hz wide around 700 Hz removes most of the noise. **Abs** and a low-pass filter recover the envelope, as in Lesson 6, and decimate it to 1 kHz. A **Threshold** block turns the envelope into a key, 1 or 0, and the **CW Decoder** turns the key into letters.

*Follows: GNU Radio wiki, [Frequency Shifting](https://wiki.gnuradio.org/index.php/Frequency_Shifting).*
::::

::::{frame} Turn the Carrier into a Tone
:::{present}
<img src="../../viz/img/L12-product-detector.svg"
     alt="Three frequency axes. In the received band the carrier is at 5 kHz. After the Xlating filter it is at 0 Hz, in purple, or at 40 Hz, in teal, if we tune 40 Hz low. After the BFO the two are at 700 and 740 Hz, both inside the shaded CW filter from 600 to 800 Hz"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The Xlating filter moves the carrier to 0 Hz, which the ear cannot hear.
:::
:::{step} We multiply by a 700 Hz tone, the **beat frequency oscillator** (BFO), and keep the real part. The carrier becomes a <span class="q1">700 Hz tone</span>.
:::
:::{step} A tuning error $\Delta f$ moves the tone. Here we tuned <span class="q2">40 Hz</span> below the carrier.
$$\begin{aligned}
\class{q1}{700} + \class{q2}{\Delta f} &= \class{q1}{700} + \class{q2}{40} \\
&= 740\text{ Hz}
\end{aligned}$$
:::
:::{takeaway}
The tone has to stay inside the CW filter, so a narrower filter needs closer tuning.
:::

After the Xlating filter the carrier sits at 0 Hz, which the ear cannot hear. The receiver multiplies it by a complex tone at 700 Hz, the **beat frequency oscillator** (BFO), which moves the carrier up to 700 Hz, and **Complex To Real** keeps the real part. That is the product detector of Lesson 6, used here with an offset so that the output is a tone instead of the envelope. The key-down periods become bursts of a 700 Hz tone, which is the sound most CW operators choose.

A tuning error moves the tone. If the receiver tunes 40 Hz below the carrier, the carrier lands at +40 Hz after the Xlating filter and the tone comes out at 740 Hz. The CW filter is centered on 700 Hz, so the tone has to stay inside it, and a narrower filter leaves less room for a tuning error. The Xlating filter's ±600 Hz passband also matters here, because it removes a signal 1.4 kHz below the carrier that would otherwise come out at the same 700 Hz.
::::

::::{frame} Set the Threshold Halfway
:::{present}
<img src="../../viz/img/L12-threshold.svg"
     alt="The envelope at a noise amplitude of 1 for the last letters of USAFA, near 0.64 in each mark and near 0.04 in each space, with the on level dashed in purple at 0.36 and the off level dashed in teal at 0.24; below it, the key, 1 during each mark"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The envelope reads about 0.04 in a space and 0.64 in a mark. Halfway is 0.34, and our slider sits at 0.3.
:::
:::{step} The key turns on above the <span class="q1">on level</span>.
$$\class{q1}{1.2 \times 0.3 = 0.36}$$
:::
:::{step} It turns off below the <span class="q2">off level</span>.
$$\class{q2}{0.8 \times 0.3 = 0.24}$$
:::
:::{takeaway}
The gap between the two levels is **hysteresis**. A noisy envelope near the threshold does not flip the key back and forth.
:::

After the low-pass filter, the envelope plot reads about 0.64 during a mark and near the noise level during a space. The 0.64 is Lesson 6's $2/\pi$: Abs rectifies a tone of amplitude 1, and the low-pass filter averages it. The threshold belongs halfway between the two levels:

$$\frac{0.04 + 0.64}{2} = 0.34$$

The **Threshold** block outputs 1 when the envelope rises above $1.2 \times$ `thr` and 0 when it falls below $0.8 \times$ `thr`. The gap between the two levels, called **hysteresis**, keeps a noisy envelope that hovers near the threshold from flipping the key back and forth. At a noise amplitude of 1, `thr` = 0.3 works, because both levels sit well inside the gap from 0.04 to 0.64.
::::

::::{frame} The Decoder Measures Length
:class: figure-first

:::{present}
<img src="../../viz/img/L12-decoder-windows.svg"
     alt="Two number lines in Morse units at the decoder's speed. A mark shorter than 2 units is a dit and a longer one a dah. A space shorter than 2 units stays inside a letter, from 2 to 5 units ends the letter, and 5 or more ends the word. A gray band marks lengths under 0.3 unit. Dots mark a perfect sender: marks of 1 and 3 units, and spaces of 1, 3, and 7"
     style="max-width: 1150px; max-height: 33vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **CW Decoder** measures how long the key stays at each level, in units at its own speed.
:::
:::{step} A mark under 2 units is a <span class="q2">dit</span>. A longer one is a <span class="q1">dah</span>.
:::
:::{step} A space of 2 units ends the letter, and a space of 5 ends the word.
:::
:::{step} A change shorter than 0.3 unit, the gray band, is noise. The decoder ignores it.
:::
:::{takeaway}
The dots are a perfect sender. Each boundary sits between two dots, so uneven timing still lands in the right window.
:::

The **CW Decoder** measures how long the key stays at each level and converts the length to units at its own WPM setting. Each boundary sits between two values a perfect sender produces: 2 units lies between a 1-unit dit and a 3-unit dah, and between a 1-unit gap inside a letter and a 3-unit gap between letters, and 5 units lies between 3 and 7. When a space reaches 2 units, the decoder looks up the dots and dashes it has collected and adds the letter to the text, or a # if the pattern is not in the table. A change of level that lasts less than 0.3 unit is noise, and the decoder ignores it.

The windows are wide, so the decoder accepts the uneven timing of a human operator. They also let it copy a sender whose speed differs from its own setting, as long as every mark and space still falls in the right window. Assignment 12B measures how far the speed can drift.
::::

::::{frame} Noise Hides the Carrier
:::{present}
<img src="../../viz/img/L12-link-noisy.png"
     alt="The L12 link at noise amplitude 6 with a 200 Hz CW filter and the threshold at 0.47: noise fills the waterfall and hides the carrier, the envelope swings widely but stays higher during the marks, the key trace follows the marks with a few extra pulses, and the Received label reads CE 448 USAFA ECE 448 USAFS ECE 447 USAFA ECE 448 USAFA ECE 4, with two wrong characters"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We raise the noise amplitude from 1 to 6. The carrier vanishes from the waterfall.
:::
:::{step} The CW filter still separates it from most of the noise. The envelope stays higher in the marks.
:::
:::{step} Most of the text arrives. USAFS should be USAFA, and 447 should be 448.
:::
:::{takeaway}
Noise split the dah of an A into two dits, which spells S. It shortened a dah of the 8 to a dit, which spells 7.
:::

The noise slider sets the amplitude of the complex noise the channel adds across the whole 32 kHz band. At 6, the noise reaches the top of the waterfall's color scale and hides the carrier there, but the CW filter still separates the carrier from most of the noise, and the envelope stays higher during marks than between them. With the threshold at 0.47, which the next frame explains, the receiver in the figure copies most of the message. Each wrong letter comes from a mark that noise splits, shortens, or invents: here a dah broke into two dits (A read as S) and another shrank to a dit (8 read as 7). Over a longer run, a wrong letter turns up every line or so.
::::

::::{frame} Raise the Threshold with Noise
:class: compare

:::{step} At a noise amplitude of 6 the space level is about 0.26. A threshold of 0.3 is too close to it.
<img src="../../viz/img/L12-thr-low.png"
     alt="The envelope and key at noise amplitude 6 with the threshold left at 0.3: the key trace chatters between 0 and 1 during the spaces, and the Received label shows mostly wrong letters and # marks"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We move the threshold halfway between 0.26 and the mark level, 0.68. That is 0.47.
<img src="../../viz/img/L12-thr-mid.png"
     alt="The same noise with the threshold at 0.47: the key trace follows the marks, and most of the Received label reads USAFA ECE 448"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Both panels have the same signal and the same noise. Only the threshold moved.
:::

At a noise amplitude of 1 the space level is about 0.04, and `thr` = 0.3 works. The figure raises the noise to 6. The space level rises to about 0.26, noise peaks cross the fixed threshold, and the decoder reads them as dits. A `#` in the text is a pattern that is not in the Morse table. Moving `thr` halfway between the new space level and the 0.68 mark level fixes it:

$$\frac{0.26 + 0.68}{2} = 0.47$$

A real decoder tracks the two levels and moves its threshold automatically; in Assignment 12B you set it by eye from the envelope plot.
::::

::::{frame} Narrow the Filter
:class: compare

:::{step} With a 1 kHz filter, the space level rises to about 0.57 and the marks are at 0.83. Much of the text breaks.
<img src="../../viz/img/L12-bw-1000.png"
     alt="The envelope and key at noise amplitude 6 with a 1 kHz CW filter and the threshold at 0.70: the space level is near 0.57 and the marks near 0.83, the key trace chatters, and about half the letters in the Received label are wrong"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} With a 50 Hz filter, the levels are about 0.14 and 0.65. The text arrives.
<img src="../../viz/img/L12-bw-50.png"
     alt="The same noise with a 50 Hz CW filter and the threshold at 0.39: the space level is near 0.14 and the marks near 0.65, the envelope has slower edges, and the Received label repeats USAFA ECE 448 with no errors"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The signal is only about 100 Hz wide, so a 1 kHz filter passes mostly noise. The narrow filter needs closer tuning.
:::

Both panels keep the noise amplitude at 6 and set the threshold halfway between the two levels. Compared with the 200 Hz filter, the 1 kHz filter lets five times as much noise reach the envelope detector, the space level rises to about 0.57, and even with the threshold moved to 0.70, the gap between the two levels is too small for clean decisions. The signal itself is only about 100 Hz wide, so a 1 kHz filter passes mostly noise. Narrowing the filter to 50 Hz goes the other way: the space level falls to about 0.14, the threshold goes to 0.39, and at the same noise amplitude a wrong letter is rare.

A narrow filter has two limits. The tone must stay inside it, so a narrower filter needs more accurate tuning and a more stable transmitter. And the filter's own response slows the envelope's edges, which matters only at speeds well above ours: at 40 WPM the 50 Hz filter still copied nearly every letter.
::::

::::{frame} What We Saw
:class: read-only

We ran the link headless, without the Throttle, on long runs of random five-letter groups at 20 WPM, and at each setting set the threshold halfway between the measured space and mark levels.

| Noise amplitude | 50 Hz filter | 200 Hz filter | 1 kHz filter |
| :-: | :-: | :-: | :-: |
| 3 | clean | clean | clean |
| 4 | clean | clean | an occasional wrong letter |
| 5 | clean | an occasional wrong letter | a wrong letter every line |
| 6 | an occasional wrong letter | a wrong letter every line | mostly wrong |
| 7 | an occasional wrong letter | many wrong letters | mostly wrong |

Every column breaks the same way as the noise rises, and the narrower the filter, the later it breaks. That is Lesson 2's point: the noise that reaches the detector grows with the bandwidth. The threshold matters as much as the filter. Left at 0.3, the 200 Hz receiver garbled many letters at a noise amplitude of 5 and most of them at 6.
::::

::::{frame} CW Through a PlutoSDR
:class: figure-first

:::{present}
<img src="../../viz/img/L12-chain-pluto.png"
     alt="The parts of the L12 PlutoSDR flowgraph that replace the simulated channel, in GNU Radio Companion: a Rational Resampler up by 32 into a PlutoSDR Sink at 915 MHz with 60 dB of TX attenuation; and a PlutoSDR Source at 915 MHz, a Rational Resampler down by 32, the Frequency Xlating FIR Filter, and an AGC3"
     style="max-width: 1150px; max-height: 28vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The transmitter ends at a PlutoSDR Sink at 915 MHz, into a cable. The resampler raises 32 kHz to 1.024 MS/s.
:::
:::{step} The receiver starts at a PlutoSDR Source. A resampler brings the rate back to 32 kHz.
:::
:::{step} An **AGC** holds the carrier near amplitude 1, so the marks still read about 0.64 at any TX attenuation.
:::

Assignment 12B moves this link onto a PlutoSDR. The transmit half ends at a PlutoSDR Sink at 915 MHz instead of the Noise Source, and the receive half starts at a PlutoSDR Source, with the same Xlating filter, product detector, CW filter, envelope detector, threshold, and decoder. As in L10, a Rational Resampler raises the 32 kHz stream by 32, to 1.024 MS/s, on the way out and lowers it again on the way in. The received level depends on the cable, the TX attenuation, and the Pluto's gain, and at the course's settings it is much smaller than in the simulation, so the Assignment 12B flowgraph adds an **AGC** after the Xlating filter. It holds the tuned carrier near amplitude 1, which puts the envelope's mark level back near 0.64 at any attenuation, and the envelope plot shows the threshold as a red line so you can check it sits halfway between the space and mark levels.

In class we transmit only into a cable, into a shielded enclosure, or at very low power in an ISM band, and only when the lesson says to. Nothing in this lesson transmits; Assignment 12B transmits from the Pluto's TX port through a cable into its own RX port. We have run the PlutoSDR flowgraph only in simulation, with a model of the cable in place of the radio, so Assignment 12B is its first run on hardware.

The figure shows only the blocks that replace the simulated channel, and moves them closer together. The rest of the flowgraph is the keyer and the receiver from class.
::::

::::{frame} A VOR Sends Morse Code
:::{present}
<img src="../../viz/img/L12-vor-waterfall.svg"
     alt="A simulated channel waterfall of a VOR: a steady carrier at the center, and the letters ECE as short dashes 1020 Hz either side of it. The figure is labeled Simulated"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **VOR** is an aircraft navigation beacon, from 108 to 118 MHz. The Pluto can hear one.
:::
:::{step} It keys its identifier as a <span class="q1">1020 Hz</span> tone in AM. Each mark is a dash on both sides of the carrier.
:::
:::{step} `L12-vor-pluto.grc` tunes to it and turns it into audio. It only receives.
:::
:::{takeaway}
Find the nearest VOR on a sectional chart. Its box gives the frequency and the Morse code to listen for.
:::

To hear real Morse, run `L12-vor-pluto.grc`, an AM receiver for a **VOR**, the aircraft navigation beacons between 108 and 118 MHz. Find the frequency of the nearest one on an FAA sectional chart, free at [SkyVector](https://skyvector.com/), where each VOR's box lists its frequency and its Morse identifier, and type it into the VOR control. The course Plutos run in extended-frequency mode, 70 MHz to 6 GHz, so the VOR band is in range. The PlutoSDR tunes 100 kHz below the station at 1.536 MS/s, because its DC correction at the center would also remove an AM carrier sitting there. A Frequency Xlating FIR Filter brings the VOR to 0 Hz at 48 kHz, an AGC holds its carrier near 1, and GNU Radio's **AM Demod** block turns it into audio. The Pluto's gain runs in its slow-attack automatic mode, which suits a steady broadcast of unknown strength. Every few seconds the station keys its two- or three-letter identifier as a 1020 Hz tone, and the channel waterfall shows each mark as a short dash 1020 Hz either side of the carrier. Most amateur CW is on HF, below the Pluto's 70 MHz; 2 m CW at 144.0 to 144.1 MHz is in range. Listening is receive-only. The flowgraph is compiled but not yet run on a live VOR.

The figure is a simulation of that waterfall, with the letters "ECE" in place of a station's identifier.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L12-cw-tx.grc" download>L12-cw-tx.grc</a>: a hard-keyed and a shaped Morse keyer side by side, in time and in frequency. No hardware needed.
- <a class="doc-link" href="../../grc/L12-cw-link.grc" download>L12-cw-link.grc</a>: the whole CW link, with sliders for the noise, the CW filter, the threshold, the tuning, and both speeds, a waterfall, the envelope, the key, and the audio. Its CW Decoder is empty, and you write it in the assignment. No hardware needed.
- <a class="doc-link" href="../../grc/L12-vor-pluto.grc" download>L12-vor-pluto.grc</a>: an AM receiver for a VOR's Morse identifier, 108 to 118 MHz, with the band, a channel waterfall, and audio. Needs a PlutoSDR; receive only.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L12-cw-link.grc` from the radioconda prompt. The Morse Keyer and the CW Decoder are Embedded Python Blocks, saved inside the `.grc` file; double-click one and choose Open in Editor to read its code. The Assignment 12B page has the PlutoSDR version of the link.

Tutorials this lesson follows:

- GNU Radio wiki: <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>, <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Frequency_Shifting" target="_blank" rel="noopener">Frequency Shifting</a>, <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Low_Pass_Filter_Example" target="_blank" rel="noopener">Low Pass Filter Example</a>, and <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Runtime_Updating_Variables" target="_blank" rel="noopener">Runtime Updating Variables</a>.
- PySDR: <a class="doc-link" href="https://pysdr.org/content/filters.html" target="_blank" rel="noopener">Filters</a> and <a class="doc-link" href="https://pysdr.org/content/noise.html" target="_blank" rel="noopener">Noise and dB</a>.
::::

::::{frame} Summary
:class: read-only

CW keys a carrier on and off, and a dit lasts $1.2/W$ s at $W$ WPM. Shaped edges keep it narrow. A narrow filter rejects the noise, and a threshold midway between the envelope's two levels recovers the text.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| CW | a carrier keyed on and off | AM with a 0 or 1 message |
| Morse timing | dit 1, dah 3; gaps 1, 3, 7 | PARIS = 50 units |
| Speed | $t_\text{dit} = 1.2/W$ s | 60 ms at 20 WPM |
| Key clicks | hard edges spread energy far from the carrier | shape the edges over a few ms |
| Product detector | multiply by a BFO, keep the real part | tone at $700 + \Delta f$ Hz |
| CW filter | band-pass around the tone | narrower passes less noise, needs closer tuning |
| Threshold | halfway between space and mark levels | rises with the noise |
| Decoder | marks: 2 units; spaces: 2 and 5 units | ignores changes under 0.3 unit |
::::

::::{frame} Preparing for Assignment 12B
:class: read-only doc-links

Part 1 of the Assignment 12B packet, the Prep, prepares you for Assignment 12B. It runs the link with the decoder you write in this lesson's assignment, so finish the assignment first. Do Part 1 before class and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L12_CW_blank.pdf" target="_blank" rel="noopener">Assignment 12B packet (PDF)</a>
::::

::::{frame} Assignment 12A: Build a CW Decoder
:::{present}
<img src="../../viz/img/L12-assignment-start.png"
     alt="The link flowgraph running with an empty decoder. The envelope sits near 0.64 in each mark and near 0.04 in each space, the key is a clean row of short and long pulses with short and long gaps between them, and the Received label reads: listening"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} In <a href="../../grc/L12-cw-link.grc" download>L12-cw-link.grc</a> the CW Decoder is empty. The key arrives, but no text comes out.
:::
:::{step} Count how long the key stays at each level. A mark under 2 units is a dit. A longer one is a dah.
:::
:::{step} When a space reaches 2 units, look up the letter. When it reaches 5, add a word space.
:::
:::{step} Ignore any change shorter than 0.3 unit. Noise makes those.
:::
:::{step} Check it on a line of your own, at a second speed, and with more noise.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about what noise does to it. Assignment 12B uses your decoder.
:::

In class we built the transmitter and followed the signal through the receiver. You finish the link by writing its decoder, in about 20 lines of Python. In Assignment 11B you wrote a decoder for a different code, and the same way of working applies here. The assignment needs only your laptop.

Assignment 12B uses this decoder from its first question to its last, so finish it before Assignment 12B. If yours doesn't work by Assignment 12B, ask me for one.

1. **Open the link.** Download `L12-cw-link.grc` and run it. The plot shows the envelope and the key, and the Received label stays at "(listening)". Pick out the letters U and S of `USAFA` in the red trace by eye. Your code has to do the same.
2. **Open the block.** Double-click the CW Decoder and choose Open in Editor. The table `LETTERS` turns a string of dots and dashes into a letter, so `LETTERS['.-']` is `'A'`. The function `text()` is finished, and it returns the last 60 characters of `self.out`. You write `work()`, and add lines to `__init__()` for anything your decoder has to remember.
3. **Find the unit.** The key arrives at `self.samp_rate`, 1000 samples a second. Work out how many samples one dit lasts at `self.wpm` words per minute. Do this inside `work()`, so that the decoder follows the Decoder speed slider.
4. **Count.** Go through the key one sample at a time and count how long it has stayed at its present level. When the level changes, start the count again.
5. **Read the marks.** When a mark ends, its count tells you which kind it was: under 2 units is a dit, and 2 units or more is a dah. Add a `.` or a `-` to the marks of the letter you are building.
6. **Read the spaces.** While the key is up, watch the count. When the space reaches 2 units, the letter is over: look the marks up, add the letter to `self.out`, and clear the marks for the next letter. When the space reaches 5 units, the word is over: add one space. If the marks are not in the table, add a `#`. Assignment 12B measures how far a sender's speed can drift, and its results depend on these two boundaries.
7. **Check it.** Run it at the default settings until `USAFA ECE 448` repeats without an error. The first letters can be wrong, because the decoder may start in the middle of one. Then change `msg` to a line of your own and check that. Last, set the Sender speed and the Decoder speed to a second value, the same for both, and check it again.
8. **Ignore short changes.** Set the noise to 3.5 and the threshold to 0.35, and wrong letters appear. Assignment 12B turns the noise up further. Treat a change of level that lasts less than 0.3 unit as if it never happened: the old level and its count carry on through it. The text should now repeat without an error at these settings.

GNU Radio hands `work()` the key in pieces, and a mark can start in one call and end in the next. Whatever the decoder has to remember between calls, such as the count, the level, and the marks so far, belongs in `self`, as in Lesson 11.

Keep the block's name, CW Decoder, and its ID, `epy_block_1`. Keep the function name `text()` and the IDs `msg`, `wpm`, `rx_wpm`, `noise`, and `thr`. The autograder finds them by name.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file. An autograder compiles it, runs it with other lines, at other speeds, and at the noise setting in step 8, always with the sender and the decoder set to the same speed, and reads `text()`. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - At 20 WPM, the sender keys `ET`. Halfway through the gap between the two letters, a burst of noise turns the key on for 5 ms. What does a decoder without step 8 print? Now suppose the decoder leaves the short mark out of the letter, but still starts its count again at the burst. What does it print, and why is that still wrong?
   - Noise turns `USAFA` into `USAFS`, and your decoder prints it without a `#` or any other warning. Why can't the decoder tell that it is wrong? You may change what the sender keys and what your decoder does with it. Describe a change that would let the decoder know that a word arrived wrong, and say what the change costs.

**Generative AI: Level 3** (syllabus, Generative AI). Write the decoder and the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 12B keys your initials by hand, sweeps the noise, and sends CW through a PlutoSDR.
- Lesson 13 decodes DTMF, a signal made of two tones at once.
:::

Assignment 12B is the hands-on version of this lesson. You build a keyer from standard blocks on an empty canvas and see its key clicks, measure how the noise, the filter width, the decoder's speed, and the tuning limit the link, and then send a message of your own through a PlutoSDR and a cable and decode it.

Lesson 13 turns to DTMF, the tones a telephone keypad sends. Each key sends two tones at once, so where today's receiver asked whether one tone was present, the DTMF receiver asks which two of eight tones are present.
::::
