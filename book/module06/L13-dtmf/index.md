---
frame_view: true
---

# L13 - DTMF

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">DTMF</h1>

<div class="title-rule"></div>

Today we turn the sound of a phone keypad back into the number someone dialed.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 13

<div class="title-hero"><img src="../../viz/img/L13-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 1">
  <li>I can decode DTMF tones from a captured audio signal.</li>
</ol>
::::

::::{frame} The Receiver Reads a Phone Number from Sound
:::{present}
<img src="../../viz/img/L13-rx-bins.png"
     alt="The L13 receiver flowgraph running on the synthetic capture L13-capture.wav, labeled Simulated capture in its corner. The Digits label reads 7195550148. Two time sinks show the Goertzel bin outputs over 3 s, row bins above and column bins below, with one row peak near 0.15 and one column peak near 0.12 for each of the ten digits in each of two dialings"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Each key sends two tones at once: one for its row, and one for its column.
:::
:::{step} The receiver measures eight frequencies, four for the rows and four for the columns.
:::
:::{step} Each digit raises one row trace and one column trace. The pair names the digit.
:::
:::{takeaway}
This is **dual-tone multi-frequency** signaling, DTMF. We build a key, capture a number, and then build the decoder.
:::

The figure is today's receiver, `L13-dtmf-rx.grc`, decoding a capture of the number 719-555-0148. The two plots are the receiver's eight detectors, four for the keypad's rows and four for its columns. Each digit raises exactly one row detector and one column detector for 50 ms, and the receiver turns that pair into a digit. The running window also has a spectrum plot below these two.

This is **dual-tone multi-frequency** signaling, DTMF, the sound a telephone keypad makes. It still carries phone menus, voicemail codes, and door-entry systems, and two-way radios send it over FM to key repeaters and trigger remote equipment. Lesson 12 decoded one tone switched on and off; DTMF carries a digit in the frequencies of two tones. The capture is synthetic: `L13-dtmf-capture.grc` dialed it and added noise, as a later frame shows.
::::

::::{frame} Each Key Sends One Row Tone and One Column Tone
:::{present}
<img src="../../viz/img/L13-keypad.svg"
     alt="The 4 by 4 DTMF keypad: rows at 697, 770, 852, and 941 Hz, columns at 1209, 1336, 1477, and 1633 Hz; the keys 1 2 3 A, 4 5 6 B, 7 8 9 C, and star 0 pound D; the fourth column, A to D, is drawn dashed. The 770 Hz row is outlined in purple and the 1336 Hz column in teal, and they cross at the key 5"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The '5' key is in the <span class="q1">770&nbsp;Hz row</span>, so it sends 770&nbsp;Hz.
:::
:::{step} It is in the <span class="q2">1336&nbsp;Hz column</span>, so it sends 1336&nbsp;Hz at the same time.
:::
:::{step} Four rows and four columns give 16 keys from eight tones. Telephones leave out the fourth column.
:::
:::{takeaway}
The closest two tones are 697 and 770&nbsp;Hz, 73&nbsp;Hz apart. That spacing sets how sharp the receiver's filters must be.
:::

A key sends the tone of its row and the tone of its column together. The '5' key, for example, sends 770 Hz and 1336 Hz. The row tones run from 697 to 941 Hz, the low group, and the column tones from 1209 to 1633 Hz, the high group, and eight frequencies give 16 keys. Telephones use the first three columns; the military's AUTOVON network used the fourth column, A to D, to set call precedence, and radio systems still use it for control codes.

The frequencies are not round numbers on purpose: they are chosen so that no tone's harmonics land on another tone. The closest pair is 697 and 770 Hz, 73 Hz apart, and that spacing sets how sharp the receiver's filters must be.
::::

::::{frame} Build a Key from Two Signal Sources
:class: figure-first

:::{present}
<img src="../../viz/img/L13-grc-keypad.png"
     alt="The L13 keypad flowgraph in GNU Radio Companion: variables row_f, 770, and col_f, 1336; two float Signal Sources at 8 kHz, one at each frequency, into an Add; a Multiply Const that is 0 until Press is held; a Rational Resampler up by 6 to an Audio Sink at 48 kHz; and a time sink and a frequency sink on the gated signal"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The variables `row_f` and `col_f` look up the key's two frequencies.
:::
:::{step} Two **Signal Sources** make the tones, and an **Add** block sums them.
:::
:::{step} The **Multiply Const** is 1 while we hold Press, and 0 when we let go.
:::
:::{step} The **Rational Resampler** raises 8&nbsp;kHz to 48&nbsp;kHz, a rate every sound card accepts.
:::

`L13-dtmf-keypad.grc` builds one key from stock blocks. The Chooser sets `key` from 0 to 15, and two variables look up its frequencies: `row_f` is `[697, 770, 852, 941][key // 4]` and `col_f` is `[1209, 1336, 1477, 1633][key % 4]`. Two float Signal Sources make the tones at amplitude 0.3 each, an Add sums them, and a Multiply Const by `press` passes the sum only while you hold the Press button.

Everything runs at 8 kHz, the telephone sample rate. Laptop sound cards do not all accept 8 kHz, so a Rational Resampler raises the rate by 6 to 48 kHz for the Audio Sink. The figure leaves out the Chooser, the Push Button, and `samp_rate`, and moves the blocks closer together.

*Follows: GNU Radio wiki, [Signal Source](https://wiki.gnuradio.org/index.php/Signal_Source).*
::::

::::{frame} Two Tones Are Easy to See in Frequency
:::{present}
<img src="../../viz/img/L13-keypad-run.png"
     alt="The L13 keypad flowgraph running with key 5 pressed: the waveform plot shows 20 ms of a beating two-tone signal between about plus and minus 0.6, the sum of the two 0.3 amplitudes, and the spectrum below it shows two lines, at 770 Hz and 1336 Hz"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We hold '5'. In time, the two tones add, and the sum rises and falls as they move in and out of phase.
:::
:::{step} In frequency, the same signal is two lines, at 770 and 1336&nbsp;Hz.
:::
:::{step} One line is in the row group and one is in the column group, so we can name the key.
:::
:::{takeaway}
A DTMF receiver works in frequency. At each moment it asks which row tone and which column tone are present.
:::

With '5' held, the spectrum shows two lines, one in each group. The waveform is hard to read: the two tones add, and the sum rises and falls as they move in and out of phase. In frequency the digit is obvious, so a DTMF receiver works in frequency, and its question for each moment is which row tone and which column tone are present. The Key chooser and the Press button are above these plots in the running window.
::::

::::{frame} A Receiver Has 40 ms to Hear Each Key
:class: compare

:::{step} A tone lasts 40&nbsp;ms or longer.
<img src="../../viz/img/L13-tone.svg"
     alt="Two bursts of a key with silence between them; an arrow over the first burst is marked 40 ms or longer"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The gap between digits lasts 20&nbsp;ms or longer.
<img src="../../viz/img/L13-gap.svg"
     alt="The same two bursts; an arrow over the silence between them is marked 20 ms or longer"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The <span class="q2">column tone</span> may arrive weaker than the <span class="q1">row tone</span>. The difference is the **twist**.
<img src="../../viz/img/L13-twist.svg"
     alt="A spectrum with two lines: the row tone in purple and a shorter column tone in teal; the difference in their heights is marked twist"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
An auto-dialer typically sends 50&nbsp;ms of tone and 50&nbsp;ms of silence, which is 10 digits a second.
:::

A DTMF sender holds each tone pair for at least 40 ms and leaves at least 20 ms of silence between digits. An auto-dialer typically sends 50 ms of tone and 50 ms of silence, 10 digits a second. A receiver has to catch tones that short, and it has to ignore anything much shorter, which is how it avoids taking a burst of speech for a digit.

The two tones of a key do not always arrive at the same level. A telephone line loses more at high frequencies, so the column tone often arrives a few dB weaker than the row tone. The level difference is called **twist**, and the link flowgraph later in this lesson has a slider for it.
::::

::::{frame} We Can Read the Number off the Spectrogram
:class: figure-first

:::{present}
<img src="../../viz/img/L13-capture.svg"
     alt="Spectrogram of L13-capture.wav from 0 to 1 s and 560 to 1720 Hz: ten pairs of dark marks, one in the row-tone band and one in the column-tone band, each 50 ms long and 100 ms apart, labeled 7 1 9 5 5 5 0 1 4 8 above, on a speckled noise background; the corner reads Simulated capture"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} `L13-dtmf-capture.grc` dials a number, adds noise, and writes a WAV file.
:::
:::{step} Each digit is two short marks, one in the <span class="q1">row</span> band and one in the <span class="q2">column</span> band.
:::
:::{step} The three 5s are three digits, because a 50&nbsp;ms gap separates them.
:::

A phone recording would be ideal, but we made the capture instead, so every setting is known. `L13-dtmf-capture.grc` uses an Embedded Python Block, the **DTMF Dialer**, which sends a string of digits with a chosen tone length, gap, and twist. A Noise Source adds Gaussian noise, a Head block stops after one dialing and a 500 ms pause, and a Wav File Sink writes `L13-capture.wav`: 1.5 s at 8 kHz, 16 bits. Our capture uses 50 ms tones and gaps, a twist of $-2$ dB, and 20 dB SNR.

The spectrogram shows the result. Each digit is two short marks, one in the row band and one in the column band, and reading the grid by eye already gives 7195550148. The three 5s are three separate digits because a 50 ms gap separates them. The **SNR** setting says how strong the tones are compared with the noise; at 20 dB the noise is the light speckle behind the marks.
::::

::::{frame} A Ready-Made Decoder Reads Our Capture
:class: chain

:::{step} We install **multimon-ng**, here on Linux.
```
sudo apt install multimon-ng sox
```
:::
:::{step} We run it in the folder with the capture.
```
multimon-ng -t wav -a DTMF \
  L13-capture.wav
```
:::
:::{step} It prints one line per digit, ten in all.
```
DTMF: 7
DTMF: 1
DTMF: 9
```
:::
:::{takeaway}
Building the transmitter was easy. Next we build the decoder ourselves, which takes more thought.
:::

Ready-made decoders already handle DTMF. `multimon-ng` runs on Linux (`sudo apt install multimon-ng sox`), on macOS (`brew install multimon-ng sox`), and on Windows inside WSL2. Run `multimon-ng -t wav -a DTMF L13-capture.wav` in the folder with the capture, and it prints `DTMF: 7`, `DTMF: 1`, and so on, one line per digit, through `DTMF: 8`: all ten digits of 7195550148. The `\` on the slide continues one command on the next line. A DTMF decoder app on an Android phone does the same through the phone's microphone while the laptop plays the file. Building the transmitter in GNU Radio was easy; the rest of this lesson builds the decoder, which takes more thought.

`multimon-ng` can also read raw samples from another program. This command converts the capture with `sox` and decodes it correctly:

```
sox L13-capture.wav -t raw -e signed-integer -b 16 -r 22050 -c 1 - | multimon-ng -t raw -a DTMF -
```
::::

::::{frame} Eight Filters Show Which Two Tones Are Present
:::{present}
<img src="../../viz/img/L13-filter-bank.svg"
     alt="Above, eight band-pass filter shapes, one centered on each DTMF tone, with the two tones of a 5 drawn as dashed lines through the 770 Hz filter, in purple, and the 1336 Hz filter, in teal. Below, the energy out of each filter: only the 770 and 1336 Hz bars are tall"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We send the audio through eight band-pass filters, one for each tone.
:::
:::{step} We square each output and average it, which gives the energy at that tone.
:::
:::{step} The strongest <span class="q1">row filter</span> and the strongest <span class="q2">column filter</span> name the digit.
:::
:::{takeaway}
Each filter must reject a neighbor 73&nbsp;Hz away. A filter that narrow needs tens of milliseconds of signal.
:::

The direct way to decode DTMF is a bank of eight band-pass filters, one per tone, each followed by an energy detector: square the output and average it. The digit is the strongest row filter and the strongest column filter. The design problem is the filter width. The 697 Hz filter must pass 697 Hz, even when the tone is a little off frequency, and reject 770 Hz, only 73 Hz away.

A narrow filter needs time: the closer two tones are, the longer the filter must listen before it can tell them apart. A 40 ms tone leaves room for a block of about 25 ms, with a margin for the tone's start and end, and practical receivers use that length.
::::

::::{frame} The Goertzel Block Is That Filter
:class: compare

:::{step} **Goertzel** measures the energy at one frequency over a block of samples.
<img src="../../viz/img/L13-grc-goertzel.png"
     alt="The Goertzel block in GNU Radio Companion: Rate 8k, Length 205, Frequency 697; a float input and a complex output"
     style="max-width: 230px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} One block of 205 samples fits inside a 40&nbsp;ms tone.
<img src="../../viz/img/L13-goertzel-time.svg"
     alt="A 40 ms tone, with one block of samples shaded inside it"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">

$$\frac{N}{f_s} = \frac{205}{8000} = 25.6\ \text{ms}$$
:::
:::{step} The response falls to zero 39&nbsp;Hz either side of the tone.
<img src="../../viz/img/L13-goertzel-freq.svg"
     alt="The response of the 697 Hz bin, in purple: a peak at 697 Hz that falls to zero at 658 and 736 Hz, with the distance from peak to zero marked 39 Hz"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">

$$\frac{f_s}{N} = \frac{8000}{205} = 39\ \text{Hz}$$
:::
:::{takeaway}
The receiver uses eight Goertzel blocks with the same rate and length, one at each DTMF frequency.
:::

The **Goertzel algorithm** builds exactly that filter. It measures the energy at one frequency over a block of samples, far more cheaply than an FFT of the whole band when only eight frequencies matter. GNU Radio has it as a stock block, **Goertzel**, with three parameters: the sample rate, the block length, and the frequency to measure. We call one Goertzel block's output a **bin**, as in an FFT.

| Goertzel | Setting |
| :-- | :-- |
| Rate | 8000 |
| Length | 205 |
| Frequency | one DTMF tone |

The classic setting is a length of 205 at 8 kHz. One block then lasts $205/8000 = 25.6$ ms, which fits inside a 40 ms tone. The bin spacing is $8000/205 = 39$ Hz, which is also the distance from the peak of a bin's response to the **null**, the zero, on either side. The receiver uses eight Goertzel blocks with the same rate and length, one at each DTMF frequency.

*Follows: GNU Radio wiki, [Goertzel](https://wiki.gnuradio.org/index.php/Goertzel).*
::::

::::{frame} A Neighbor Tone Lands Far Down the Curve
:class: figure-first

:::{present}
<img src="../../viz/img/L13-goertzel.svg"
     alt="Response of the four row bins of a 205-sample Goertzel decoder at 8 kHz, in dB, from 620 to 1010 Hz. The 697 Hz bin is drawn in full in purple: it peaks at 0 dB, has nulls either side, and has sidelobes below minus 13 dB. The other three bins show their main lobes in navy. Dashed lines mark the four row tones. The 73 Hz spacing of 697 and 770 is marked, and a dot shows the 770 Hz tone 23 dB down the 697 Hz curve"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Each bin peaks at its own tone.
:::
:::{step} The 770&nbsp;Hz tone is 73&nbsp;Hz from the <span class="q1">697&nbsp;Hz bin</span>, past its null, and lands 23&nbsp;dB down.
:::
:::{step} Every other row tone lands at least 19&nbsp;dB down, so the correct bin always measures the most energy.
:::

Each Goertzel bin is a band-pass filter read once per block. The figure plots the four row bins, with the 697 Hz bin in full and the main lobes of the other three. Each peaks at its own tone, and its main lobe is 78 Hz wide from null to null, so a neighboring row tone, 73 to 89 Hz away, falls past the null. Each neighboring tone, a dashed line, lands far down the other bins' curves, at least 19 dB, so the correct bin always measures the most energy.

A longer block narrows the bins but needs a longer tone. A shorter block responds faster, so it accepts shorter bursts, and its wider bins accept tones farther off frequency. The L13 Lab changes the block length and watches both.
::::

::::{frame} Goertzel Blocks Show the Bins, and Our Block Decides
:class: figure-first

:::{present}
<img src="../../viz/img/L13-grc-rx.png"
     alt="Part of the L13 receiver flowgraph in GNU Radio Companion: a Wav File Source and a Throttle at 8 kHz feed four Goertzel blocks of length 205, at 697, 770, 852, and 941 Hz, each followed by Complex to Mag into one four-input QT GUI Time Sink; the Throttle also feeds the DTMF Decoder Embedded Python Block"
     style="max-width: 1150px; max-height: 48vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The capture feeds the **Goertzel** blocks. Each outputs one complex value per block of samples.
:::
:::{step} **Complex to Mag** gives its size. The four row bins share this plot, and the four column bins share another.
:::
:::{step} The **DTMF Decoder** runs the same eight bins itself and makes the decisions.
:::

`L13-dtmf-rx.grc` reads a WAV file at 8 kHz. Eight stock **Goertzel** blocks, one per tone with length 205, each output one complex value per block, the bin divided by $N$; a **Complex to Mag** turns it into half the tone's amplitude, which is why the row bins in the opening figure peak at 0.15 for a 0.3 tone. The figure shows the four row bins. It leaves out the four column bins, which are wired the same way, the frequency sink, and the variables, and it moves the blocks closer together.

The **DTMF Decoder** is an Embedded Python Block that runs the same eight Goertzel bins itself, on a block of 205 samples every 102 samples, so the blocks overlap by half. It applies the decision rules on the next frame and reports each number it hears to the Digits and Numbers labels.

*Follows: GNU Radio wiki, [Wav File Source](https://wiki.gnuradio.org/index.php/Wav_File_Source).*
::::

::::{frame} Four Tests Decide Whether a Block Holds a Digit
:::{present}
<img src="../../viz/img/L13-decision.svg"
     alt="The share of one block of energy in each of the eight bins, from the first 5 of the capture: 770 Hz holds 63 percent, in purple, and 1336 Hz holds 36 percent, in teal; the other six are near zero. A dashed line in each group is 6 dB below its winner"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The best <span class="q1">row</span> and <span class="q2">column</span> bins together hold at least 35% of the block's energy.
:::
:::{step} Each one beats the other bins in its group by 6&nbsp;dB.
:::
:::{step} The twist is between $-10$ and $+6$&nbsp;dB.
:::
:::{step} Three blocks in a row agree on the digit.
:::
:::{takeaway}
This block is a '5'. Its two bins hold 63% and 36%, a twist of about $-2$&nbsp;dB, and nothing else comes close.
:::

For each block, the decoder picks the strongest row bin and the strongest column bin. The figure is one block from the first '5' of `L13-capture.wav`. Test 1 rejects noise and speech, where the energy is spread out. Test 2 rejects a signal with two tones in one group. Test 3 rejects a pair whose levels differ too much: a column tone 10 dB or more weaker, or 6 dB or more stronger, than the row tone.

A digit counts once three overlapping blocks in a row agree on it, which is Test 4. The blocks start 102 samples apart, so the tone must last longer than about one 25.6 ms block, which rejects short bursts. The same digit counts again only after a block that does not show it, which is how 555 reads as three digits. A pause of 200 ms ends the number.
::::

::::{frame} DTMF Explorer
:class: viz-frame

:::{depth}
The left panel shows the response of all eight Goertzel bins for the block length N, main lobes bold, with the row tone sent marked in purple and the column tone in teal. The right panel shows the share of one noisy block's energy in each bin, with the decoder's choice in the same two colors; the two bars turn hollow when a test fails. Press keys, then lower the SNR until "too little energy" appears. Move the frequency error until the tone slides off its bin. Lower N until the main lobes overlap and "no clear winner" appears, and raise the twist past +6 dB. The explorer tests one block; the flowgraph also needs three blocks in a row to agree.
:::

:::{present}
<iframe src="../../viz/dtmf-explorer.html"
        width="100%" height="444"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="DTMF explorer: the eight Goertzel bin responses for a chosen block length, and the share of one noisy block's energy in each bin, with the decoder's decision, as the key, SNR, twist, and frequency error change">
</iframe>
:::
::::

::::{frame} Add Noise Until Digits Drop
:class: compare

:::{step} At 20&nbsp;dB the tones stand far above the noise, and every number arrives.
<img src="../../viz/img/L13-snr-20.png"
     alt="The L13 link flowgraph with the SNR slider at 20 dB: the Numbers label reads 28 correct of 28 decoded in 43 s, and the spectrum shows two tones about 30 dB above the noise"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 1&nbsp;dB the noise fills the spectrum, and about half the numbers arrive whole.
<img src="../../viz/img/L13-snr-1.png"
     alt="The same flowgraph at 1 dB: 15 correct of 27 decoded in 43 s, and the two tones stand only a little above noise near minus 40 dB"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 0&nbsp;dB, only one decibel lower, almost none do.
<img src="../../viz/img/L13-snr-0.png"
     alt="The same flowgraph at 0 dB: 1 correct of 27 decoded in 43 s, with a spectrum much like the one at 1 dB"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The spectra at 1 and 0&nbsp;dB look alike. One missed digit makes the whole number wrong, so the count falls quickly.
:::

`L13-dtmf-link.grc` puts the dialer, a noise source, and the decoder in one flowgraph, with sliders for the SNR, twist, tone and gap lengths, and frequency error, and it counts the numbers decoded correctly since a setting last changed. At 1 dB SNR the screenshot shows 15 of 27 correct. The screenshots show only the SNR slider, the Numbers label, and the spectrum.

Lower the SNR and watch the spectrum fill with noise. Every number arrives down to about 2 dB, because each bin responds only to a narrow band around its tone and so sees only a small slice of the noise. Some numbers drop near 1 dB, and almost none arrive at 0 dB. Noise alone, run for ten minutes, produced no false digits. The frequency-error slider shows the same kind of edge with no noise: every key decodes at 1.5% off frequency, and none at 2%.
::::

::::{frame} Receive DTMF from a Real Radio
:class: figure-first

:::{present}
<img src="../../viz/img/L13-grc-nfm.png"
     alt="Part of the L13 narrowband FM receiver in GNU Radio Companion: a PlutoSDR Source at 1.536 MS/s tuned to 146.32 MHz, a Frequency Xlating FIR Filter that shifts 200 kHz and decimates by 32, NBFM Receive with an 8 kHz audio rate, a 48 kHz quadrature rate, and 5 kHz maximum deviation, then a Multiply Const to an Audio Sink and the DTMF Decoder"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Two-way radios send DTMF over narrowband FM, for example to control repeaters.
:::
:::{step} The PlutoSDR tunes 200&nbsp;kHz below the channel, and the filter shifts the channel back to 0&nbsp;Hz.
:::
:::{step} **NBFM Receive** turns the FM into 8&nbsp;kHz audio.
:::
:::{step} The audio feeds the same DTMF Decoder, in place of the WAV file.
:::

On the air, radios send DTMF over narrowband FM. Amateur repeaters accept DTMF commands, and many handheld radios have a DTMF keypad. `L13-nfm-pluto.grc` receives it: type a channel that carries DTMF, such as a local 2 m repeater's output, into Channel; the course Plutos run in extended-frequency mode, 70 MHz to 6 GHz, so the 2 m band is in range. The PlutoSDR tunes 200 kHz below the channel at 1.536 MS/s, with its gain in slow-attack automatic mode, and a Frequency Xlating FIR Filter brings the channel to 0 Hz at 48 kHz. GNU Radio's **NBFM Receive** block demodulates it with a 5 kHz deviation setting, the amateur standard, and decimates the audio by 6 to the decoder's 8 kHz. The audio plays on the speaker and feeds the eight Goertzel bins and the DTMF Decoder, in the Wav File Source's place. The band and its waterfall help you find the channel, 200 kHz right of center. The flowgraph is compiled but not yet run on a live channel. The figure leaves out the Goertzel bins, the plots, and the variables.

Nothing in this lesson transmits, and decoding is receive-only. In class we transmit only into a cable, into a shielded enclosure, or at very low power in an ISM band, and only when the lesson says to. The L13 Lab uses a real acoustic signal instead: `L13-dtmf-mic.grc` decodes a phone's keypad tones from the laptop's microphone. It is compiled only and not yet tested with a real microphone.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L13-dtmf-keypad.grc" download>L13-dtmf-keypad.grc</a>: one DTMF key, played on the laptop's speaker and shown in time and frequency. No hardware needed.
- <a class="doc-link" href="../../grc/L13-dtmf-capture.grc" download>L13-dtmf-capture.grc</a>: dials a number, adds noise, writes `L13-capture.wav`, and stops. No hardware needed.
- <a class="doc-link" href="../../grc/L13-capture.wav" download>L13-capture.wav</a>: the synthetic capture of 719-555-0148, 1.5 s at 8 kHz.
- <a class="doc-link" href="../../grc/L13-dtmf-rx.grc" download>L13-dtmf-rx.grc</a>: the receiver, with the eight Goertzel bins and the DTMF Decoder. No hardware needed.
- <a class="doc-link" href="../../grc/L13-dtmf-link.grc" download>L13-dtmf-link.grc</a>: dialer, noisy channel, and decoder, with sliders. No hardware needed.
- <a class="doc-link" href="../../grc/L13-nfm-pluto.grc" download>L13-nfm-pluto.grc</a>: a narrowband FM receiver on the PlutoSDR feeding the DTMF Decoder, with the band, a waterfall, and audio. Needs a PlutoSDR; receive only.
- <a class="doc-link" href="../../grc/L13-dtmf-sweep.py" download>L13-dtmf-sweep.py</a>: the noise and frequency-error sweeps behind this page's observations, run headless. Put it beside `L13-dtmf-link.grc`.

Put the files in one folder; the receiver opens the WAV file by name from that folder. Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L13-dtmf-rx.grc` from the radioconda prompt. The DTMF Dialer and DTMF Decoder are Embedded Python Blocks, saved inside the `.grc` files.

Tutorials this lesson follows:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>, GNU Radio wiki: how the DTMF Dialer and DTMF Decoder are written.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Goertzel" target="_blank" rel="noopener">Goertzel</a>, GNU Radio wiki: the block behind the receiver's eight bins.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Signal_Source" target="_blank" rel="noopener">Signal Source</a>, GNU Radio wiki: the two tones of the keypad.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Wav_File_Source" target="_blank" rel="noopener">Wav File Source</a>, GNU Radio wiki: how the receiver reads a capture.
- <a class="doc-link" href="https://github.com/EliasOenal/multimon-ng" target="_blank" rel="noopener">multimon-ng</a>: the ready-made decoder from the 2025 deck.
::::

::::{frame} Summary
:class: read-only

Each DTMF key is one row tone plus one column tone. Goertzel blocks of length 205 at 8 kHz separate tones 73 Hz apart, and a digit counts when one row bin and one column bin dominate for three blocks.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| DTMF key | one row tone plus one column tone | rows 697-941 Hz, columns 1209-1633 Hz |
| Tone spacing | closest pair, 697 and 770 Hz | 73 Hz apart |
| Timing | tones 40 ms and up, gaps 20 ms and up | auto-dialers send 50 ms and 50 ms |
| Twist | the two tones arrive at different levels | the link has a slider for it |
| Goertzel block | energy at one frequency over one block | length 205: 25.6 ms, bins 39 Hz apart |
| Decoder | share, 6 dB winner, twist, three blocks | digits start to drop near 1 dB SNR |
::::

::::{frame} Preparing for the Lab
:class: read-only doc-links

Part 1 of the L13 Lab packet, the Pre-Lab, prepares you for the lab. Do it before the lab period and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L13_DTMF_blank.pdf" target="_blank" rel="noopener">L13 Lab packet (PDF)</a>
- <a class="doc-link" href="../L13-lab-dtmf/index.html">L13 Lab page</a>
::::

::::{frame} Assignment: Open with a Code
:::{present}
<img src="../../viz/img/L13-lock-opens.png"
     alt="The finished assignment running: the Number box and the Digits label both read 1776, and a time sink named Lock steps from 0 to 1 and stays there"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Choose two numbers for <a href="../../grc/L13-dtmf-link.grc" download>L13-dtmf-link.grc</a>: one that opens a lock, and one that closes it.
:::
:::{step} Change the DTMF Decoder block so it compares each finished number with your two codes.
:::
:::{step} Give the block an output: 1 while the lock is open, and 0 while it is closed.
:::
:::{step} Dial both codes, then numbers that are nearly your codes. Only the codes may move the lock.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your lock.
:::

A repeater's owner turns it off by radio with a DTMF code, and a gate opens the same way. This assignment adds that last step to the link from class. It needs only your laptop.

1. **Open the flowgraph.** Open `L13-dtmf-link.grc` and use File, Save As to make your own copy. Run it, type a number of your own into Number, press Enter, and watch the Digits label. Then stop it.
2. **Choose your codes.** Add two Variable blocks with the IDs `open_code` and `close_code`. Give each one a number of your own, 4 to 8 keys long, as text in quotes, such as `'1776'`. Use the digits, `*`, `#`, and capital A to D, and make the two codes different.
3. **Change the block.** Double-click the DTMF Decoder and press **Open in Editor**. The change is about ten lines, in three places:
   - In `__init__()`, add two arguments at the end, `open_code=''` and `close_code=''`, and keep both in `self`. Also start a variable in `self` for the state of the lock, closed. The block has no output yet, so change `out_sig=None` to `out_sig=[np.float32]`.
   - In `finish()`, which runs once, at the pause that ends each number, compare the number with your two codes right after the line that sets `self.shown`. Any other number leaves the lock as it was.
   - In `work()`, before the `return`, fill `output_items[0]` with the state of the lock.

   Save the file. If GRC marks the block in red, open its properties and read the error.
4. **Connect the codes.** The block's properties now list Open_Code and Close_Code. Set them to `open_code` and `close_code`, with no quotes, because these are your two variables.
5. **Show the lock.** Add a QT GUI Time Sink: Type Float, Name `"Lock"`, Number of Points 16000, Y min $-0.5$, and Y max 1.5. Connect the decoder's new output to it. It draws the last 2 s of the lock, below the spectrum.
6. **Try to fool it.** Leave the SNR at 20 dB. Dial your open code, then your close code, and check that the lock follows within about 5 s. Then dial numbers that are nearly your codes: one with an extra key at the start, one with an extra key at the end, and one with a key missing. None of them should move the lock. Last, open the lock and dial something else, and check that it stays open.

Keep the ID `dtmf_decoder` on the decoder, with the lock as its only output, and keep `number`, `snr_db`, `open_code`, and `close_code` as they are, because the autograder finds them by name. It reads your two codes from the variables and sets `number`, as you do when you type into Number.

The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save the flowgraph and upload the `.grc` file. An autograder compiles it, runs it, dials numbers, and tells you whether the lock did the right thing after each one. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, and include a documentation statement that covers both submissions.
   - Your lock opens a gate over a radio channel that anyone can receive. Someone with this lesson's receiver is listening the next time you open it. What can they do with what they heard, and would a longer code stop them? Describe one change to your block that would, and say what it makes harder for you.
   - Noise drops one digit while you dial. Say what your lock does if that digit was in your open code, and if it was in your close code. Name something this lock could control where one of those two is dangerous, and describe a change that makes it safe.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph, write the code, and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The L13 Lab builds the keypad, decodes a capture, finds the decoder's limits, and decodes a real phone.
- Lesson 14 receives HD Radio, a digital signal beside an FM station.
:::

Today we built a DTMF key from two Signal Sources, captured a number, and decoded it with eight Goertzel bins and four tests. The L13 Lab is the hands-on version of this lesson. You build the keypad from an empty canvas, decode a second capture whose number you do not know, watch where the decoder starts to miss digits as you change the noise, twist, timing, and block length, and decode the keypad tones of a real phone through the laptop's microphone.

Lesson 14 moves from audio back to RF with HD Radio, the digital broadcast that sits on either side of many FM stations.
::::
