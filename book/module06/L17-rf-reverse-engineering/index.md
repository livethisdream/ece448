---
frame_view: true
---

# L17 - RF Reverse Engineering

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">RF Reverse Engineering</h1>

<div class="title-rule"></div>

Today we take a remote with no manual from its signal to its bits, and then build a transmitter that sends them.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 17

<div class="title-hero"><img src="../../viz/img/L17-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 5">
  <li>I can perform RF reverse engineering on an unknown signal: identify its modulation, symbol rate, and payload structure, and transmit a signal its receiver accepts.</li>
</ol>
::::

::::{frame} A Remote with No Manual
:::{present}
<img src="../../viz/img/L17-run.png"
     alt="L17-chips.grc running on the fan remote's recording, labeled Simulated: the envelope over 40 ms shows a frame of 16 on-off pulses of two widths, a quiet gap of about 12 ms, and the start of the next frame; the line below reads Last burst: 46 chips: 1101001101001001101101001001001001101101101101, pause 2560 samples"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A ceiling-fan remote sends five commands near 350 MHz. No one gave us its manual.
:::
:::{step} We recorded each button. This is one press of Light: pulses of two widths, then a gap.
:::
:::{step} The line of 1s and 0s below the plot is what those pulses say.
:::
:::{takeaway}
Today we learn to get that line from a recording, find the command in it, and build a transmitter that sends it.
:::

The 2025 class reverse-engineered a Hunter ceiling-fan remote, a low-power transmitter near 350 MHz that operates under FCC Part 15. Not every cadet has that fan, so this lesson uses a **Simulated** fan remote of our own with five buttons: Light, Fan Off, Low, Medium, and High. Its recording, `L17-fan-remote.sigmf-data`, holds one press of each button, and the figure is the start of that recording in `L17-chips.grc`, a GNU Radio flowgraph that reads each burst as a line of on and off chips. The figure leaves out its sliders.

The two lines of the objective from 2025 set the plan: reverse engineer a simple RF transmitter, and create a GNU Radio flowgraph that operates the fan. Lesson 11 found the bursts of a 433.92 MHz remote with an energy detector, and Lesson 12 keyed a carrier on and off. Today we read what those bursts say.
::::

::::{frame} The Process in Five Steps
:class: figure-first

:::{present}
<img src="../../viz/img/L17-process.svg"
     alt="Five boxes joined by arrows, each with a small picture: find the carrier, a peak on a spectrum; identify the modulation, a carrier keyed on and off; identify the encoding, 110 100 read as 1 0; build an encoder, three connected blocks; and transmit, an antenna. The first three are bracketed as from the recording, and the last two as back to a signal"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Steps 1 to 3 need only the recording. No radio transmits.
:::
:::{step} Step 4 uses what we found to build the same signal.
:::
:::{step} Step 5 sends it. You send into a cable, and then to our classroom's fan.
:::

The process comes from the 2025 slides. First we find the **carrier**, the frequency the transmitter uses. Next we identify the **modulation**, what the transmitter changes to send information. Then we identify the **encoding**: what the commands are, how the bits group into bytes or nibbles, and the bit rate and baud rate. With those three answers we build an **encoder** that produces the same signal, and last we transmit it.

Steps 1 to 3 work entirely from a recording, so they need no radio. Step 5 transmits: your transmitter goes into a cable, or over the air at 915 MHz at low power only if I say so. The one other place it goes is the real fan in our classroom. Every step runs in GNU Radio: a capture flowgraph finds the carrier, as in 2025, and `L17-chips.grc` takes the bursts apart.
::::

::::{frame} The Recording
:class: read-only

A recording a cadet downloads or makes in this course is a **SigMF** pair. The samples are in `L17-fan-remote.sigmf-data`, and `L17-fan-remote.sigmf-meta` is a short text file that says how to read them:

| Field in the meta file | Value | What it sets |
| :-- | :-- | :-- |
| `core:datatype` | `cf32_le` | complex float, 8 bytes a sample: the Output Type of the SigMF Source |
| `core:sample_rate` | 200000 | `samp_rate` in every flowgraph that opens the recording |
| `core:frequency` | 350000000 | the center of the recording, 350.000 MHz |
| `core:hw` | Simulated in GNU Radio; no radio | where the recording came from |
| `core:description` | the buttons, in the order pressed | which burst is which |

GNU Radio 3.10 reads and writes this pair with the **SigMF Source (Minimal)** and **SigMF Sink (Minimal)** blocks. The source block is a File Source with SigMF documentation, so we point it at the `.sigmf-data` file and set its Output Type from `core:datatype` by hand. GRC marks both blocks as deprecated, because a fuller SigMF module is planned, but they work in 3.10 and draw no error. PySDR's chapter on IQ files and SigMF describes the format.

The recording is 2.4 s long and 3.9 MB. `L17-fan-remote-gen.grc` made it: it keys a carrier 40 kHz above 350 MHz with each button's frame, adds noise, and adds a weak steady carrier that has nothing to do with the remote.
::::

::::{frame} Step 1: Find the Carrier
:::{present}
<img src="../../viz/img/L17-find.png"
     alt="L17-sigmf-view.grc running on the recording, labeled Simulated: the spectrum from 349.90 to 350.10 MHz shows a narrow steady line near 349.945 MHz and a wider bump near 350.040 MHz; the waterfall below it shows a solid vertical line at 349.945 MHz and short bursts at 350.040 MHz"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We run `L17-sigmf-view.grc` and watch the waterfall while the recording loops.
:::
:::{step} The line near 349.945 MHz never stops. No one is pressing a button that long.
:::
:::{step} The signal near 350.040 MHz comes and goes, five times a loop. That is the remote.
:::
:::{takeaway}
A remote transmits only while someone presses a button, so look for the signal that starts and stops.
:::

In 2025 the first tool was a GNU Radio capture flowgraph: a PlutoSDR Source, a **SigMF Sink (Minimal)** to record, and frequency, time, and waterfall sinks. That flowgraph is `L17-capture.grc`, with a PlutoSDR Source. `L17-sigmf-view.grc` is the same flowgraph with a SigMF Source in place of the radio: the recording, a Throttle, and a **Frequency Sink** and **Waterfall Sink** centered at 350 MHz. The recording loops, so the bursts come back every 2.4 s.

Two signals appear. A narrow line near 349.945 MHz stays on the whole time. The bursts near 350.04 MHz come and go five times per loop, once for each button press, and that is the remote. A real band holds many steady carriers, such as another receiver's oscillator or a nearby digital clock, so the waterfall is how we tell them apart: the remote's signal starts and stops when someone presses a button. The bursts are wider on the spectrum than the steady line because switching a carrier on and off spreads it.
::::

::::{frame} Step 1: Shift It to 0 Hz
:class: compare

:::{step} At an offset of 0, the remote is outside the filter. The plot stays empty.
<img src="../../viz/img/L17-env-0.png"
     alt="The envelope plot with the carrier offset at 0 Hz: a flat line at zero"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 50 kHz we are 10 kHz off. The pulses reach half their height.
<img src="../../viz/img/L17-env-50.png"
     alt="The envelope plot with the carrier offset at 50 kHz: a frame of pulses that reach about 0.5"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 40 kHz they reach full height, so the offset is right.
<img src="../../viz/img/L17-env-40.png"
     alt="The envelope plot with the carrier offset at 40 kHz: the same frame, about 20 ms long, with pulses that reach 1, a gap of about 12 ms, and the start of the next frame"
     style="max-width: 440px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The carrier is at $350.000 + 0.040 = 350.040$ MHz. Each frame lasts about 20 ms, and the frames repeat.
:::

The **Frequency Xlating FIR Filter** shifts the frequency set by the Carrier offset slider down to 0 Hz and keeps $\pm 10$ kHz around it, as in the GNU Radio wiki's Frequency Shifting tutorial. A **Complex to Mag** block then gives the signal's envelope, and the time sink triggers on a rising edge at 0.5, so it holds one frame still on screen.

At 40,000 Hz the pulses appear. In the 2025 class the next move was to fine-tune the carrier on a live spectrum; with a recording, the slider does the same thing. Move the offset 10 kHz away from 40 kHz and the pulses drop to half their height, because the signal now sits at the edge of the filter; move it 20 kHz away and they disappear. The carrier is at $350.000 + 0.040 = 350.040$ MHz.
::::

::::{frame} Search the Live Band
:::{present}
<img src="../../viz/img/L17-tune-low.svg"
     alt="A spectrum from 433.5 to 434.1 MHz: the Pluto's DC spike, in teal, at 433.72 MHz, where it is tuned, and a remote's signal, in purple, at 433.92 MHz, 200 kHz away"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We run `L17-explore-pluto.grc` at 433.72 MHz, <span class="q2">200 kHz low</span>, so the DC spike misses the <span class="q1">remotes</span>.
:::
:::{step} On the waterfall we look for bursts that start and stop, as in the recording.
:::
:::{step} We retune to 314.8 MHz and look again.
:::
:::{step} With `L17-capture.grc` you can record a key fob, a doorbell, or a sensor of your own.
:::
:::{takeaway}
Most U.S. remotes are near 315 or 433.92 MHz. Your Pluto only receives here.
:::

The recording showed one remote; the air around you holds many. `L17-explore-pluto.grc` is `L17-capture.grc` without the SigMF Sink: a **PlutoSDR Source** at 2 MS/s, the same spectrum, waterfall, and envelope displays, and a **Center frequency** control you can change while it runs. It records nothing, so the center frequency does not have to be set before it starts. It opens at 433.72 MHz, 200 kHz below 433.92 MHz, so the Pluto's DC spike at the center stays off the devices.

Look for what Step 1 taught: a steady line is a carrier that never stops, and a remote, a doorbell, or a weather sensor paints short streaks that come and go. Weather sensors send on their own about once a minute, so wait a minute before you move on. If the whole spectrum rises when a strong signal appears, lower the RX gain. Then step the center frequency to 314.8 MHz and look again; the course Plutos are set to tune from 70 MHz to 6 GHz, so 315 MHz is in range. The Pluto only receives here.

SDR Flex is an optional quick look at the same band; nothing in this lesson needs it.
::::

::::{frame} Record a Real Remote
:class: read-only

The 2025 class captured a real remote, and every step so far works the same on one. Take a key fob, a wireless doorbell, or a weather sensor that you own; in the U.S. most use 315 MHz or 433.92 MHz, FCC Part 15 frequencies. Find it first with `L17-explore-pluto.grc`, then run `L17-capture.grc` with the variable `fc` set about 200 kHz below the device's frequency, so the Pluto's DC spike stays off the signal. Set it before you start the flowgraph, because the SigMF Sink writes the center frequency into the meta file when the flowgraph starts. Press each button a few times, close the flowgraph, and rename `capture.sigmf-data` and `.sigmf-meta` for that button.

In 2025 the class fine-tuned the carrier on a live spectrum: hold a button down and read the peak off `L17-explore-pluto.grc`'s spectrum. Then open the recordings in `L17-chips.grc` as in Step 3. Receiving is always allowed, and your Pluto only receives in this step. A car key fob usually sends a **rolling code**, which changes with every press, so its frames will not repeat from press to press.
::::

::::{frame} Step 2: Name the Modulation
:class: compare

:::{step} **On-off keying** (OOK): the level switches, and the frequency stays put.
<img src="../../viz/img/L17-mod-ook.svg"
     alt="On-off keying: the envelope steps between on and off, and the frequency plot shows one track with gaps in it"
     style="max-width: 360px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **FSK**, from Lesson 8: the level is steady, and the frequency switches.
<img src="../../viz/img/L17-mod-fsk.svg"
     alt="FSK: the envelope stays on, and the frequency plot shows the signal moving between two tracks"
     style="max-width: 360px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **PSK**, from Lesson 15: both stay put. Only the phase changes.
<img src="../../viz/img/L17-mod-psk.svg"
     alt="PSK: the envelope stays on, and the frequency plot shows one track with no gaps"
     style="max-width: 360px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Our remote switches between two levels at one frequency, so it is OOK, the keyed carrier of Lesson 12.
:::

The question for Step 2 is what the transmitter changes. The envelope plot shows the amplitude jumping between zero and one level, with nothing in between. The waterfall shows the bursts in one place; an FSK signal would show two tracks, as in Lesson 8, and a PSK signal would stay on at constant amplitude, as in Lesson 15. A carrier switched fully on and off is **on-off keying** (OOK), the simplest form of amplitude-shift keying (ASK). It is Lesson 12's CW, keyed hundreds of times faster by a circuit instead of a hand.

Most simple remotes, doorbells, and weather sensors use OOK, because the transmitter is one oscillator and one switch, and the receiver needs only an envelope detector like Lesson 11's.
::::

::::{frame} Name Three Unknown Signals
:class: figure-first

:::{present}
<img src="../../viz/img/L17-sigid.png"
     alt="Spectrograms of three Simulated recordings, 0.8 s each, offsets from minus 50 to plus 50 kHz: signal A shows two parallel lines 6 kHz apart near plus 20 kHz, with the energy switching between them; signal B shows one band about 4 kHz wide near minus 15 kHz that stays on; signal C shows a narrow line that jumps to a new frequency every 80 ms among seven positions from minus 30 to plus 30 kHz"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Open the three SigID recordings in `L17-sigmf-view.grc`. Set `samp_rate` to 100000 and `fc` to 915e6 first.
:::
:::{step} For each one, ask what changes: the level, the frequency, or neither.
:::
:::{step} Name the modulation, and say what on the plot told you.
:::

The 2025 class practiced Step 2 on a set of unknown recordings, the **SigID** exercise: open each one in a frequency and waterfall flowgraph with a SigMF Source (Minimal) and say what it is. The three recordings here are Simulated, 0.8 s each at 100 kS/s; set `rec` to each file in turn. The figure shows their spectrograms, time going up.

:::{depth}
Signal A has two lines 6 kHz apart and the energy moves between them: two-level FSK, as in Lesson 8. Signal B is one band that never switches off and does not move: PSK, here QPSK, as in Lesson 15; its envelope stays constant and a constellation plot would show its four phases. Signal C is a narrow tone that jumps to a new frequency every 80 ms: a frequency hopper, as in Lesson 16. The faint horizontal lines in C are FFT frames that straddle a hop.
:::
::::

::::{frame} Step 3: Read the Chips
:class: figure-first

:::{present}
<img src="../../viz/img/L17-chain-chips.png"
     alt="L17-chips.grc in GNU Radio Companion: a SigMF Source (Minimal), a Throttle, a Frequency Xlating FIR Filter at 40 kHz, Complex to Mag, and a Multiply Const, then a QT GUI Time Sink on one branch, and on the other an Add Const of minus 0.5, a Binary Slicer, and the Chip Reader with a chip length of 80"
     style="max-width: 1150px; max-height: 28vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The shortest pulse on the plot lasts 400 µs. We call that one **chip**, 80 samples.
$$200{,}000\ \tfrac{\text{S}}{\text{s}} \times 400\ \mu\text{s} = 80$$
:::
:::{step} **Add Const** and **Binary Slicer** compare the envelope with the threshold: 1 above it, 0 below.
:::
:::{step} The **Chip Reader** starts at a burst's first rising edge and keeps the middle sample of every 80.
:::
:::{takeaway}
It prints one line of chips for each burst, and the pause that follows.
:::

<img src="../../viz/img/L17-grc-chips.png"
     alt="L17-chips.grc in GNU Radio Companion: a SigMF Source (Minimal), a Throttle, a Frequency Xlating FIR Filter at the carrier offset, Complex to Mag, a Multiply Const for the envelope gain, then a QT GUI Time Sink on one branch and an Add Const of minus the threshold, a Binary Slicer, and the Chip Reader, an Embedded Python Block, on the other; QT GUI Ranges set the carrier offset, envelope gain, threshold, and chip length, and a Function Probe feeds a QT GUI Label"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

`L17-chips.grc` starts as Step 1's flowgraph: the SigMF Source, the shift to 0 Hz, and **Complex to Mag** for the envelope. The time sink triggers at the threshold, so it holds a frame still. The shortest pulse lasts 400 µs, and at 200 kS/s that is $200{,}000\ \text{S/s} \times 400\ \mu\text{s} = 80$ samples. We call each 400 µs slot a **chip**, because the next frame shows it takes more than one chip to make a bit.

The other branch turns the envelope into chips. **Add Const** subtracts the threshold, so on is above zero and off below, and **Binary Slicer** outputs a 1 or a 0 for every sample. A **Keep 1 in N** with N = 80 would keep one sample per chip, but it would start counting anywhere. The **Chip Reader**, a short Embedded Python Block saved in the `.grc` file, does the same keeping, but it starts at each burst's first rising edge and takes the sample in the middle of each chip. After 8 off chips the burst has ended; when the next burst starts, the reader prints the line in GRC's console with the **pause**, the off samples between the two bursts, and shows it in the window. The SigMF Source loops the recording, so the last burst prints too. The Envelope gain slider raises a weak capture's pulses to about 1, so the threshold stays near 0.5.
::::

::::{frame} Step 3: Chips to Bits
:class: compare

:::{step} **Pulse width**: every bit starts on. A <span class="q1">1 is long</span>, and a <span class="q2">0 is short</span>.
<img src="../../viz/img/L17-enc-width.svg"
     alt="The bits 1 0 1 1 in pulse width: chips 110, 100, 110, 110"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Pulse distance**: every pulse is short. The gap after it is the bit.
<img src="../../viz/img/L17-enc-distance.svg"
     alt="The bits 1 0 1 1 in pulse distance: chips 1000, 10, 1000, 1000"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Manchester**: every bit switches in its middle, so the chips come in pairs.
<img src="../../viz/img/L17-enc-manchester.svg"
     alt="The bits 1 0 1 1 in Manchester: chips 10, 01, 10, 10"
     style="max-width: 380px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The fan remote prints `110 100 110 100 100`. Every group is `110` or `100`, so it uses pulse width.
:::

The Chip Reader prints the Light button's frame as `46 chips: 1101001101001001101101001001001001101101101101  pause 2560 samples`. Split into groups of three, it starts `110 100 110 100 100 110 110 100`, and every group is `110` or `100`, which is **pulse-width** coding: each bit starts with the carrier on, a 1 stays on for two chips and a 0 for one, and each bit ends off. The slide shows it beside two other common schemes. In **pulse-distance** coding every pulse is short and the length of the gap carries the bit; in **Manchester** coding every bit has a transition in its middle, so the chips come in pairs. The figure draws a 1 as on then off; IEEE 802.3 Ethernet uses the opposite convention, so a Manchester device can use either.

A frame of 16 bits is 48 chips, yet the Chip Reader prints 46 or 47. The last chip of every bit is off, and a frame ending in a 0 ends in two off chips; the reader ends a line at its last on chip, so it counts those chips as part of the pause. We add them back.
::::

::::{frame} Step 3: The Fields
:class: figure-first

:::{present}
<img src="../../viz/img/L17-frame.svg"
     alt="One frame of the Simulated fan remote's Light button, 19.2 ms long, read as 16 bits, 1010 0110 0001 1110: the first 8 bits are the address 0xA6, the next 4, in purple, the command 0x1, and the last 4, in teal, the check 0xE"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} We compare the five buttons. Eight bits never change. They are the **address**, 0xA6.
:::
:::{step} The next four count up from Light to High: 1, 2, 3, 4, 5. They are the <span class="q1">command</span>.
:::
:::{step} The last four are the command with every bit flipped, a <span class="q2">check</span>.
:::
:::{takeaway}
A receiver ignores a frame whose command and check disagree.
:::

Reading every press the same way gives one 16-bit word per button:

| Button | Word | Address | Command | Check |
| :-- | :-: | :-: | :-: | :-: |
| Light | 0xA61E | 0xA6 | 0x1 | 0xE |
| Fan Off | 0xA62D | 0xA6 | 0x2 | 0xD |
| Low | 0xA63C | 0xA6 | 0x3 | 0xC |
| Medium | 0xA64B | 0xA6 | 0x4 | 0xB |
| High | 0xA65A | 0xA6 | 0x5 | 0xA |

The first byte is the same for every button, so it identifies the remote, the way the DIP switches inside a real fan remote pick its code. The third nibble counts up with the buttons. The last nibble is the third one with every bit flipped, so a receiver can reject a frame whose two nibbles disagree.
::::

::::{frame} Find a Real Address
:class: figure-first

:::{present}
<img src="../../viz/img/L17-hunter.svg"
     alt="The first frame of three recordings of a real Hunter remote, lined up bit by bit. With the switches at 0011 the bits are 11, 0011, 0000111; at 1001 they are 11, 0110, 0000111; at 1010 they are 11, 1010, 0000111. The middle four bits, in teal, are labeled address, and the last seven, in purple, command"
     style="max-width: 1000px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} One button on a real Hunter remote, recorded at three settings of its address switches.
:::
:::{step} Four bits change, so they are the <span class="q2">address</span>.
:::
:::{step} The last seven stay the same. They are the <span class="q1">command</span>.
:::
:::{takeaway}
Here a short pulse is a 1 and a long pulse is a 0, the opposite of our Simulated remote.
:::

These are real recordings of a Hunter ceiling-fan remote, not simulations. I made them with a PlutoSDR and demonstrated them on a PlutoSDR at GRCon 2026. Each holds one press of the same button, and each file is named for the setting of the four address switches: `L17-hunter-0011`, `L17-hunter-1001`, and `L17-hunter-1010`. The figure shows the first frame of each. On the Simulated remote we kept the address and compared buttons. Here we keep the button and compare addresses, and the same idea finds the fields.

The address on the air is not the switch setting as written. Reverse the four bits and flip each one, and 0110 becomes 1001, 1010 stays 1010, and 0011 stays 0011, which are the three switch settings. Which pulse we call a 1 is our choice, because the remote has no label for it. We use short for 1, and the encoder has to use the same choice.
::::

::::{frame} Decode the Hunter Remote
:class: read-only

<img src="../../viz/img/L17-hunter-run.png"
     alt="L17-hunter.grc running on the recording with the switches at 0011: sliders for the carrier offset, envelope gain, and threshold; the envelope over 40 ms with frames of 13 pulses; and the line Last frame: 13 bits: 1100110000111, with the bit length and the quiet before it"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto 12px;">

Open `L17-hunter.grc` with the three recordings in the same folder, and change `rec` to switch between them. The chain is the one in `L17-chips.grc`, with the carrier offset at &minus;85 kHz and the threshold at 0.15. The last block is new. The Chip Reader doesn't work on this remote, because it counts chips of one fixed length, and this remote's clock slows down during a press. In the recording with the switches at 0011 a bit lasts 0.56 ms in the first frame and 0.69 ms in the sixth.

The **Pulse Reader** measures the bit length in every frame instead. In the three frames on the slide before this, every pulse ends on a grid line, so the spacing of the falling edges is one bit. A pulse shorter than half a bit is a 1, and a longer one is a 0. In chips, a 1 is `001` and a 0 is `011`, with the off chips first. The Chip Reader would drop the off chips that start the frame, which is one more reason to read pulses.

| Field | Bits | What we see |
| :-- | :-: | :-- |
| Start | 2 | `11` in every frame |
| Address | 4 | set by the switches |
| Command | 7 | `0000111` for this button |

One press repeats the frame, with 6.7 ms of quiet after the first one and more after each one that follows. After the repeats, the remote sends the same start and address with the command `1111111`, its **end-of-transmission** code. Look for it at the end of the 1001 and 1010 recordings. The last frames of a press are weak, so expect a few lines with the wrong number of bits.

The recordings do not say which button this is. I think it is the light, and we find out when we send it to the fan. The meta files also have no center frequency, because it was not saved. The remote is near 350 MHz.
::::

::::{frame} The 2025 Questions
:class: read-only

The 2025 slides asked five questions about the encoding. For the Simulated fan remote, the answers come from the Chip Reader's lines and the table above.

| Question | What the fan remote shows |
| :-- | :-- |
| What fields would we expect in a simple message? | an address that picks the fan, a command that picks the button, and a check |
| How are 1s and 0s encoded? | pulse width: `110` is a 1 and `100` is a 0, 400 µs a chip |
| Can we identify parts of the message from the captures? | yes, by comparing the five buttons: the bits that never change are the address, and the bits that do are the command |
| Is a command sent just once? | no: each press sends the frame 6 times, with about 12 ms of silence between frames |
| What else do you notice? | the steady carrier at 349.945 MHz is not the remote, and each frame's last off chips run into the pause |

The repeats let a receiver that misses one frame, to noise or to a collision with another remote, act on the next. They also mean that a press lasts about 190 ms, long enough to see on the waterfall.
::::

::::{frame} Baud Rate and Bit Rate
:class: chain

:::{step} One chip is 80 samples long.
$$\frac{80}{200{,}000\text{ S/s}} = 400\ \mu\text{s}$$
:::
:::{step} The transmitter sends one chip per symbol, so chips a second is the **baud rate**.
$$\frac{1}{400\ \mu\text{s}} = 2500\text{ baud}$$
:::
:::{step} Three chips make one bit, so the **bit rate** is a third of that.
$$\frac{2500}{3} = 833\text{ bits/s}$$
:::
:::{step} Sixteen bits of three chips each make one frame.
$$16 \times 3 \times 400\ \mu\text{s} = 19.2\text{ ms}$$
:::

The chip is the shortest thing the transmitter switches, so the **baud rate**, the rate the Chip Reader keeps samples at, is one chip per symbol. The **bit rate** counts data bits, and each bit takes three chips. That makes 2500 baud and 833 bits/s.

A frame of 16 bits takes $16 \times 1.2 = 19.2$ ms, and with the 12 ms gap a frame starts every 31.2 ms. These are the numbers the encoder needs: its Repeat block holds each chip for `chip_len` samples, and its Stream Mux inserts the gap.
::::

::::{frame} Pulse Decoder Explorer
:class: viz-frame

:::{depth}
The explorer draws one frame of the Simulated fan remote's envelope and reads it the way the Chip Reader does: it divides the frame into chips of the chosen length from the first rising edge, compares the middle of each chip with the threshold, and groups the chips in threes. It opens at a chip length of 300 µs, which is wrong. Move the Chip length slider until no group is marked `?`, then pick another button, then raise the noise.
:::

:::{present}
<iframe src="../../viz/pulse-decoder.html"
        width="100%" height="441"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Pulse decoder explorer: the Simulated fan remote's envelope with a threshold and a grid of chips of a chosen length, the chips grouped in threes as pulse-width bits, the address, command, and check fields, and readouts of the chips read, the groups that are neither 110 nor 100, the bit rate, and the frame in hex">
</iframe>
:::
::::

::::{frame} Noise Breaks the Groups
:class: compare

:::{step} At a noise amplitude of 0.2, every group is still `110` or `100`.
<img src="../../viz/img/L17-noise-low.svg"
     alt="The last eight bits of a frame at noise amplitude 0.2, labeled Simulated: the envelope stays well clear of the 0.5 threshold, and the groups read 0 0 0 1 1 1 1 0"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} At 0.5, chips land on the wrong side of the threshold. <span class="q1">Two groups</span> are neither.
<img src="../../viz/img/L17-noise-high.svg"
     alt="The same eight bits at noise amplitude 0.5: the envelope hovers near the threshold in the gaps, and two groups, 101 and 111, are shaded in purple and marked with a question mark"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
A receiver ignores a frame it cannot read. The remote sends each frame six times, so one usually gets through.
:::

Raise the Noise amplitude in the explorer a step at a time, and press new noise a few times at each step. Up to about 0.4 the envelope roughens but the frame reads correctly. From about 0.45 chips start to land on the wrong side of the threshold, and most often that breaks a group, so it reads as neither `110` nor `100` and shows `?`; by 0.5 almost every frame has a broken group. Now and then a flipped chip turns one bit into the other instead, and then the frame still reads as 16 bits but the Frame readout says the check fails.

The Chip Reader shows the same thing on a real recording: as the signal weakens, its lines of chips stop matching from one repeat to the next. A receiver throws away a frame it cannot read. The check catches a frame that reads but has a wrong bit in the command; a flipped address bit passes it, and the frame then reads as another remote's. Remotes repeat each frame so that one of the six tries usually gets through.
::::

::::{frame} Step 4: Build an Encoder
:class: figure-first

:::{present}
<img src="../../viz/img/L17-chain-encoder.png"
     alt="The encoder in GNU Radio Companion: a Vector Source of bits, a Map of 4 and 6, Unpack K Bits with K 3, Char To Float, a Repeat of 80, a Stream Mux of 3840 samples with 2400 samples from a Constant Source of 0, Float To Complex, and a Multiply by a 40 kHz Signal Source"
     style="max-width: 1150px; max-height: 32vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Map** turns a 0 into 4 and a 1 into 6. **Unpack K Bits** writes those in binary: `100` and `110`.
:::
:::{step} **Repeat** holds each chip for 80 samples, which is 400 µs.
:::
:::{step} **Stream Mux** sends one frame, 3840 samples, and then 2400 zeros, the 12 ms gap.
:::
:::{step} **Multiply** puts the pulses on the 40 kHz carrier.
:::

<img src="../../viz/img/L17-grc-tx-sim.png"
     alt="L17-fan-tx-sim.grc in GNU Radio Companion: a QT GUI Chooser of the five buttons sets the variables word and bits; a Vector Source of bits, a Map of 4 and 6, Unpack K Bits with K 3, Char To Float, a Repeat of 80, and a Stream Mux with a Constant Source of 0 make the envelope; Float To Complex and a Multiply with a 40 kHz Signal Source put it on a carrier; a Noise Source, an Add, a Throttle, a waterfall, an envelope time sink, and a SigMF Sink follow"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The encoder is the 2025 hier block laid out flat. A **Vector Source** repeats the 16 bits of the chosen button's word. A **Map** replaces each bit with a number whose binary form is its chip pattern, 0 with 4 (`100`) and 1 with 6 (`110`), and **Unpack K Bits** with $K = 3$ writes those three bits out one at a time, most significant first. **Repeat** holds each chip for `chip_len` = 80 samples, 400 µs at 200 kS/s.

The **Stream Mux** takes $48 \times 80 = 3840$ samples, one frame, from the encoder, then $30 \times 80 = 2400$ samples of zero from a **Constant Source**, the 12 ms gap, and repeats. **Float To Complex** and a **Multiply** with a 40 kHz **Signal Source** put the envelope on the carrier, as Lesson 12's keyer did. The slide shows only the encoder, with its blocks moved closer together. `L17-encoder.grc` packs the whole chain, from the Vector Source to the Multiply, into one hier block, as the 2025 class did and as the GNU Radio wiki's Hier Blocks and Parameters tutorial describes. The Map comes before Unpack K Bits because it is the Map that turns each bit into its chip pattern.
::::

::::{frame} Step 4: Check the Encoder
:class: compare

:::{step} The remote's recording, in `L17-chips.grc`:
<img src="../../viz/img/L17-same-rec.png"
     alt="The Light button in the recording, labeled Simulated: the envelope of one frame and the start of the next, and the line 46 chips: 1101001101001001101101001001001001101101101101, pause 2560 samples"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Our encoder's recording, opened the same way:
<img src="../../viz/img/L17-same-enc.png"
     alt="The Light button from our encoder: the same envelope, and the same line of 46 chips with the same pause of 2560 samples"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The chips and the pause are identical, so we found the carrier, the modulation, the encoding, and the fields correctly.
:::

`L17-fan-tx-sim.grc` runs the encoder with no radio. Its envelope plot should match the recording's frame for the same button, pulse for pulse, and its SigMF Sink writes what it makes to `my-fan-remote.sigmf-data` and `.sigmf-meta` while it runs. Run it for a few seconds, close it, and set `rec` in `L17-chips.grc` to `my-fan-remote.sigmf-data`: with the same settings as for `L17-fan-remote.sigmf-data`, the lines of chips should be identical.

That comparison is the test of the reverse engineering. If our encoder makes chips the original receiver would accept, we have found the carrier, the modulation, the encoding, and the fields correctly. One difference remains: the encoder repeats its frame for as long as it runs, while the remote stops after six.
::::

::::{frame} The Hier Block
:class: read-only

<img src="../../viz/img/L17-grc-encoder.png"
     alt="L17-encoder.grc in GNU Radio Companion: seven parameters, the bits of one frame, the chip pattern for 0 and 1 (default 4 and 6), chips per bit (3), samples per chip (80), the gap in chips (30), the carrier offset (40 kHz), and the sample rate (200 kHz); a Vector Source of the bits, Map, Unpack K Bits, Char To Float, Repeat, a Stream Mux with a Constant Source, Float To Complex, and a Multiply with a Signal Source, ending in a Pad Sink"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto 12px;">

`L17-encoder.grc` is the encoder as a **hier block**, the form the 2025 class built: Vector Source, Map, Unpack K Bits, Repeat, Stream Mux, and a Multiply with a Signal Source, in one block with no inputs. Its parameters are the frame's bits, the chip patterns, the chips per bit, the samples per chip, the gap, the carrier offset, and the sample rate, so the same block serves any pulse-coded remote of fixed bit length. Open it in GRC and press Generate once; GRC writes `L17_ook_encoder.block.yml` and its Python file to `~/.grc_gnuradio`, and after you press the Reload Blocks button on the toolbar the block, **L17 OOK Encoder**, appears under ECE 448. The lesson's flowgraphs use the same blocks laid out flat, so they open without that step.
::::

::::{frame} Step 5: Transmit
:::{present}
<img src="../../viz/img/L17-transmit.svg"
     alt="A block diagram: the encoder flowgraph feeds a PlutoSDR transmitting at 915.04 MHz, a cable joins it to a second PlutoSDR that receives, and that one writes a SigMF file, which we read as chips"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} `L17-fan-tx-pluto.grc` sends the encoder at <span class="q1">915.04 MHz</span>, not at the remote's 350 MHz.
:::
:::{step} You transmit into a cable. A <span class="q2">second PlutoSDR</span> records what arrives.
:::
:::{step} We read that recording in `L17-chips.grc`. The chips should match the remote's.
:::
:::{step} In our classroom, you can also turn on the real fan's light, at very low power. Do this nowhere else.
:::
:::{takeaway}
The fan answers a transmitter it has never seen, because a fixed code has no way to tell the two apart.
:::

The last step puts the encoder on a radio. `L17-fan-tx-pluto.grc` is the simulation flowgraph at 1 MS/s, so `chip_len` is 400 samples, with a **PlutoSDR Sink** tuned to 915 MHz in place of the noise and the waterfall; the 40 kHz tone puts the carrier at 915.04 MHz. A signal the course makes stays off the real device's frequency, with our classroom's fan as the one exception, so the encoder leaves the remote's 350 MHz for 915 MHz. A short SMA cable carries it to a second PlutoSDR running `L17-capture.grc`, with `fc` at its default of 915e6, which records what arrives at 1 MS/s as a SigMF pair. Open that recording in `L17-chips.grc` with `samp_rate` 1000000, `fc` 915e6, and a chip length of 400. Two Plutos' clocks can disagree by several kilohertz at 915 MHz, so read the bursts' offset off the capture's spectrum and set the carrier offset to it, not to 40 kHz, and raise the Envelope gain until the pulses reach about 1: the chips should match `L17-fan-remote.sigmf-data`.

You transmit into a cable, or, if I say so, over the air at 915 MHz at low power, and only when the lesson says to. The one exception is the real fan in our classroom: there you may transmit on the fan remote's own frequency. Don't transmit on it anywhere else, not in your room, at home, or at another fan. 915 MHz is in the U.S. 902 to 928 MHz ISM band; the remote's 350 MHz is an FCC Part 15 frequency, not an ISM band. The TX attenuation slider opens at 60 dB and cannot go below 30 dB; connect an antenna to this flowgraph only for the classroom fan, or when I say so.

The 2025 class ended by operating the fan, and this one does too. I go first: I turn on the light from my own encoder, over the air, a few meters from the fan, at the lowest power that still works it. The Hunter remote is not our Simulated one, so it has its own carrier, chip length, and bits. We decode its recordings together in class, with the same steps. In Assignment 17 I give you an address and a command, you build the encoder that sends them, and the bonus is working the fan yourself. Start at 60 dB of attenuation, lower it a little at a time until the light responds, and stop the flowgraph as soon as it does. The fan answers a transmitter it has never seen, which is the point of the lesson: a fixed code has no way to tell the two apart. The cadet Pluto flowgraphs have been compiled but not run on a radio, so Assignment 17 is their first run on hardware.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L17-fan-remote.sigmf-data" download>L17-fan-remote.sigmf-data</a> and <a class="doc-link" href="../../grc/L17-fan-remote.sigmf-meta" download>L17-fan-remote.sigmf-meta</a>: the Simulated fan remote, one press of each button, 200 kS/s centered at 350 MHz, 3.9 MB. Keep the two files in the same folder.
- <a class="doc-link" href="../../grc/L17-hunter-0011.sigmf-data" download>L17-hunter-0011</a>, <a class="doc-link" href="../../grc/L17-hunter-1001.sigmf-data" download>-1001</a>, and <a class="doc-link" href="../../grc/L17-hunter-1010.sigmf-data" download>-1010</a> (.sigmf-data), with <a class="doc-link" href="../../grc/L17-hunter-0011.sigmf-meta" download>0011</a>, <a class="doc-link" href="../../grc/L17-hunter-1001.sigmf-meta" download>1001</a>, and <a class="doc-link" href="../../grc/L17-hunter-1010.sigmf-meta" download>1010</a> meta files: three recordings of a real Hunter remote, 0.27 s each at 960 kS/s, 2.1 MB each.
- <a class="doc-link" href="../../grc/L17-hunter.grc" download>L17-hunter.grc</a>: the envelope of a Hunter recording, with the Pulse Reader, which prints one line of bits per frame. Needs the recording in the same folder. No hardware needed.
- <a class="doc-link" href="../../grc/L17-sigmf-view.grc" download>L17-sigmf-view.grc</a>: a SigMF recording's spectrum and waterfall, a carrier-offset slider, and the envelope after the shift. Set `rec`, `samp_rate`, and `fc` from the meta file. No hardware needed.
- <a class="doc-link" href="../../grc/L17-chips.grc" download>L17-chips.grc</a>: a SigMF recording's envelope after the shift, with an envelope gain, a threshold, and the Chip Reader, which prints one line of chips per burst. Set `rec`, `samp_rate`, and `fc` from the meta file. No hardware needed.
- <a class="doc-link" href="../../grc/L17-decode.grc" download>L17-decode.grc</a>: the Chip Reader on the fan remote's recording, with a noise slider and an empty Button Decoder, which you can write to name each button. Needs the recording in the same folder. No hardware needed.
- <a class="doc-link" href="../../grc/L17-fan-tx-sim.grc" download>L17-fan-tx-sim.grc</a>: the encoder with a button chooser and a noise slider, recording to `my-fan-remote.sigmf-data`. No hardware needed.
- <a class="doc-link" href="../../grc/L17-encoder.grc" download>L17-encoder.grc</a>: the encoder as a hier block, L17 OOK Encoder. Press Generate once to install it.
- <a class="doc-link" href="../../grc/L17-fan-remote-gen.grc" download>L17-fan-remote-gen.grc</a>: the flowgraph that made the recording. No hardware needed.
- <a class="doc-link" href="../../grc/L17-sigid-a.sigmf-data" download>L17-sigid-a</a>, <a class="doc-link" href="../../grc/L17-sigid-b.sigmf-data" download>-b</a>, and <a class="doc-link" href="../../grc/L17-sigid-c.sigmf-data" download>-c</a> (.sigmf-data), with <a class="doc-link" href="../../grc/L17-sigid-a.sigmf-meta" download>a</a>, <a class="doc-link" href="../../grc/L17-sigid-b.sigmf-meta" download>b</a>, and <a class="doc-link" href="../../grc/L17-sigid-c.sigmf-meta" download>c</a> meta files: three Simulated unknown signals for SigID, 0.8 s each at 100 kS/s, 640 KB each. <a class="doc-link" href="../../grc/L17-sigid-gen.grc" download>L17-sigid-gen.grc</a> made them.
- <a class="doc-link" href="../../grc/L17-explore-pluto.grc" download>L17-explore-pluto.grc</a>: a PlutoSDR Source at 2 MS/s with spectrum, waterfall, and envelope displays and a center frequency you change while it runs. Receive only; records nothing.
- <a class="doc-link" href="../../grc/L17-capture.grc" download>L17-capture.grc</a>: a PlutoSDR Source at 1 MS/s with spectrum, waterfall, and envelope displays, recording to `capture.sigmf-data`. Receive only; needs a PlutoSDR. Set `fc` before you run it.
- <a class="doc-link" href="../../grc/L17-fan-tx-pluto.grc" download>L17-fan-tx-pluto.grc</a>: the encoder on a PlutoSDR at 915.04 MHz. Transmit into the cable, to a second PlutoSDR, unless I say otherwise or you are at our classroom's fan.
- Optional: <a class="doc-link" href="../../grc/L17-capture-rtl.grc" download>L17-capture-rtl.grc</a> is `L17-capture.grc` with a Soapy RTL-SDR Source at 1.024 MS/s, if you own an RTL-SDR. Nothing in the lesson or its assignments needs it.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Frequency_Shifting" target="_blank" rel="noopener">GNU Radio wiki: Frequency Shifting</a> and <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Hier_Blocks_and_Parameters" target="_blank" rel="noopener">Hier Blocks and Parameters</a>: the tutorials behind Steps 1 and 4.
- <a class="doc-link" href="https://pysdr.org/content/iq_files.html" target="_blank" rel="noopener">PySDR: IQ Files and SigMF</a>: the recording format.
- <a class="doc-link" href="https://livethisdream.github.io/sdr-flex/" target="_blank" rel="noopener">SDR Flex</a>: an optional quick look at a band.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L17-sigmf-view.grc` from the radioconda prompt, in the folder that holds the recording.
::::

::::{frame} Summary
:class: read-only

Reverse engineering runs in five steps: find the carrier, identify the modulation, identify the encoding, build an encoder, and transmit. An encoder whose output decodes the same as the recording confirms the first three.

| Step | What we did | The fan remote |
| :-- | :-- | :-- |
| 1. Carrier | spectrum and waterfall, then shift to 0 Hz | 350.040 MHz; the steady line is not the remote |
| 2. Modulation | what the envelope and the waterfall do | OOK |
| 3. Encoding | `L17-chips.grc`: chips, then bits, then fields | 400 µs chips, 3-chip pulse width, 16 bits: address, command, check |
| Rates | chips and bits per second | 2500 baud, 833 bits/s, 6 frames a press |
| 4. Encoder | Map, Unpack K Bits, Repeat, Stream Mux, carrier | chips match the recording in `L17-chips.grc` |
| 5. Transmit | PlutoSDR at 915 MHz into a cable | a second PlutoSDR records it as SigMF |
| Noise | watch the chips and the check | bad frames fail the check |
::::

::::{frame} Preparing for Assignment 17
:class: read-only doc-links

In Assignment 17 you build an encoder for our classroom's Hunter remote and transmit it. The brief is one page, with no steps to follow. Read it before we start, and bring the protocol we worked out in class: the carrier, the bit length, how a pulse makes a bit, the fields of a frame, and how a press ends. I will give you the address and the command to send.

- <a class="doc-link" href="../../labs/ECE448_Lab_L17_RFReverseEngineering_blank.pdf" target="_blank" rel="noopener">Assignment 17 brief (PDF)</a>
::::

::::{frame} What's Next
:::{present}
- In Assignment 17 you build the encoder for our classroom's fan and transmit.
- Lessons 18 and 19 decode signals whose formats are published: ADS-B and AIS.
:::

In Assignment 17 you take the Hunter protocol we decode in class and build its encoder from standard blocks. You send it at 915 MHz through a cable to a second PlutoSDR, and check that the bits that arrive match the remote's. The bonus is turning on the light.

Lessons 18 and 19 receive aircraft and ship transponders. Their formats are public standards, so there the work is building and running the receiver rather than discovering the format.
::::
