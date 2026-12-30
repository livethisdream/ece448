---
frame_view: true
---

# L19 - AIS

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">AIS</h1>

<div class="title-rule"></div>

Today we build the signal a ship uses to say who and where it is, and then the receiver that reads it.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 19

<div class="title-hero"><img src="../../viz/img/L19-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 7">
  <li>I can receive and decode AIS messages from marine vessels.</li>
</ol>
::::

::::{frame} Ships in the Harbor
:::{present}
<img src="../../viz/img/L19-ais-rx.png"
     alt="L19-ais-rx.grc running on the simulated recording, labeled Simulated: the Frames label reads 188 passed CRC, 0 failed; a waterfall shows short bursts on two channels, at 161.975 and 162.025 MHz; the Ships label lists four ships, RAMPART, ECE TRAINER, FALCON SPIRIT, and CAPE TERCEL, with their MMSI numbers, positions near Norfolk, Virginia, speeds, and courses"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} This is `L19-ais-rx.grc` playing a recording of four ships off Norfolk, Virginia.
:::
:::{step} Each mark on the waterfall is one burst, on one of two channels 50 kHz apart.
:::
:::{step} The table lists each ship by its number, name, position, speed, and course.
:::
:::{takeaway}
Ships announce who and where they are several times a minute. Today we build that signal, and then a receiver that reads it.
:::

Ships do on VHF what aircraft did on 1090 MHz in Lesson 18: they announce who they are and where they are, several times a minute, to anyone listening. The figure is today's receiver, `L19-ais-rx.grc`, playing the **Simulated** recording `L19-ais-sim.sigmf-data`, which loops every 4 s. Each mark on the waterfall is one burst, on one of two channels 50 kHz apart, and the table fills with ships. The running window also has a plot of one burst after the FM demodulator, which we read later, and the sliders, which the figure leaves out.

There are no AIS-equipped ships near USAFA, so this lesson works from recordings: one we make ourselves with a simulated transmitter, and any real one you bring back from a coast. The same transmitter can also go out from a PlutoSDR at 915 MHz into a cable, never on the AIS channels, so a Pluto receives it live. The topics follow the 2025 slides: what AIS is, its message, its modulation, the NMEA sentences decoders print, and the tools, with the slides' CRC placed where the decoder checks it.
::::

::::{frame} Two Channels, Cut into Slots
:class: figure-first

:::{present}
<img src="../../viz/img/L19-slots.svg"
     alt="Time slots on two channels, A at 161.975 MHz and B at 162.025 MHz: each slot is 256 bits, 26.67 ms; bursts fill some of the slots, and three bursts in purple, from one ship, alternate from A to B to A"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} AIS uses two marine VHF channels, <strong>161.975</strong> and <strong>162.025 MHz</strong>, at 9600 b/s.
:::
:::{step} A burst fills one slot or a few. Each minute has 2,250 slots on each channel.
:::
:::{step} <span class="q1">One ship</span> alternates between channels, and it announces which slots it will use next.
:::
:::{takeaway}
Nearby ships choose different slots, so their bursts do not collide.
:::

The **Automatic Identification System** (AIS) lets ships identify themselves to each other and to shore stations, which use it to track traffic and avoid collisions. Every large ship carries a Class A transponder, and many small craft carry a lower-power Class B. A moving Class A ship reports its position every 2 to 10 s and its name and voyage every 6 minutes.

AIS uses two marine VHF channels, called A at 161.975 MHz and B at 162.025 MHz, and ships alternate between them. Each channel's minute is divided into 2,250 **slots** of 26.67 ms, exactly 256 bits at 9600 b/s, and each transmission fills one slot or a few. Ships choose free slots themselves and announce which ones they will use next, so nearby ships do not collide; that scheme is called **SOTDMA**, Self-Organizing Time Division Multiple Access.
::::

::::{frame} Find It on the Air
:::{present}
<img src="../../viz/img/L19-tune.svg"
     alt="A spectrum centered on 162.000 MHz: the Pluto's DC spike, in teal, at the center, and the two AIS channels, in purple, 25 kHz to either side, at 161.975 and 162.025 MHz"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} In `L19-ais-rx.grc` we disable the recording and enable the PlutoSDR Source, Low Pass Filter, and AGC.
:::
:::{step} We tune to 162 MHz, so the <span class="q2">DC spike</span> falls between the <span class="q1">channels</span>.
:::
:::{step} We raise the RX gain and look for short bursts at −25 and +25 kHz.
:::
:::{takeaway}
On a coast, the table fills with ships. In Colorado the waterfall stays empty, so we use recordings.
:::

On a coast, the first look uses today's receiver with the PlutoSDR in place of the recording. The course Plutos run from 70 MHz to 6 GHz, so 162 MHz is in range:

1. Open `L19-ais-rx.grc`, select the SigMF Source and the Throttle, and press D to disable both. Select the gray PlutoSDR Source, Low Pass Filter, and AGC and press E to enable them. The **AGC** scales the bursts to a power near 1 whatever their strength, so the squelch keeps its meaning; start the squelch near −10 dB. The Pluto's URI is `ip:192.168.2.1`, and its center frequency is the variable `fc`, 162e6, halfway between the channels.
2. Run it, and raise the Pluto RX gain slider until the bursts stand well above the waterfall's floor.
3. Watch the waterfall for short bursts, each a little shorter than one 26.67 ms slot, at −25 kHz (channel A) and +25 kHz (channel B). In a busy harbor several arrive every second, and the Ships label fills.

In Colorado the waterfall stays empty at 162 MHz, which is why we use recordings, and why we send our own ships at 915 MHz.
::::

::::{frame} One Burst Fills One Slot
:class: figure-first

:::{present}
<img src="../../viz/img/L19-burst.svg"
     alt="One AIS position report in its 256-bit slot, not to scale: an 8-bit ramp, a 24-bit training sequence 0101, an 8-bit start flag 01111110 in purple, the 168-bit message, a 16-bit CRC, an 8-bit end flag in purple, and a 24-bit buffer; one slot is 256 bits at 9600 b/s, 26.67 ms"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The <strong>training</strong> bits alternate, so the receiver can lock its timing.
:::
:::{step} A <span class="q1">flag</span>, 01111110, marks where the message starts and ends.
:::
:::{step} The <strong>CRC</strong> tells the receiver whether the message arrived intact.
:::

Each transmission is one **burst**, laid out as in the slides. The transmitter ramps up for 8 bits, then sends 24 **training** bits, alternating 0 and 1, which give the receiver's timing loop something regular to lock to. An 8-bit **flag**, 01111110 or 0x7E, marks the start of the data. The 168-bit **message** follows, then a 16-bit **CRC** computed from it, and a second flag marks the end. The last 24 bits are a **buffer** for stuffed bits and for the time the signal takes to travel up to about 200 nautical miles.

This framing is **HDLC**, a standard data-link format, and it is why the decoder searches for flags. A longer message, such as the 424-bit name and voyage report, fills two slots instead of one.
::::

::::{frame} Bit Stuffing and NRZI
:class: compare

:::{step} **Bit stuffing**: after five 1s in a row, the transmitter inserts <span class="q2">a 0</span>.
<img src="../../viz/img/L19-stuff.svg"
     alt="The data 0111111001 with five of its six 1s in a row marked, and below it the bits sent, 01111101001, with the inserted 0 boxed in teal"
     style="max-width: 480px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **NRZI**: a 0 changes the level, and a 1 keeps it.
<img src="../../viz/img/L19-nrzi.svg"
     alt="The bits 01111100001 above the level they make: it changes at the start of every 0 and stays flat through the five 1s"
     style="max-width: 480px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Only a flag has six 1s in a row. The receiver asks whether the level changed, so it never needs to know which level is which.
:::

Two coding steps sit between the bits and the radio. The first is **bit stuffing**. A flag has six 1s in a row, so the data must never have six; whenever the message and CRC hold five 1s in a row, the transmitter inserts a 0 after them, and the receiver removes any 0 that follows five 1s. That makes a burst a few bits longer than 256 minus its buffer, which is one reason for the buffer.

The second is **NRZI**, Non-Return-to-Zero Inverted: a 0 changes the transmitted level and a 1 keeps it. The receiver only asks whether the level changed, so it does not need to know which level is which. The training bits, alternating 0 and 1, become a level that changes every other bit, and long runs of 1s become steady levels, which is why bit stuffing also keeps the level changing often enough for the receiver to track its timing.
::::

::::{frame} GMSK Is Smoothed FSK
:::{present}
<img src="../../viz/img/L19-gmsk.svg"
     alt="Two plots over 11 bits: the frequency, a dashed line that steps between plus and minus 2.4 kHz and a solid line that rounds each step, with a single-bit pulse reaching only about 1.8 kHz; and the envelope, a flat line at 1"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The frequency moves 2.4 kHz up for one level and 2.4 kHz down for the other. That is FSK, from Lesson 8.
:::
:::{step} A <strong>Gaussian filter</strong> rounds each step, from the dashed line to the solid one.
:::
:::{step} The envelope never changes, so the amplifier can run at full power.
:::
:::{takeaway}
AIS uses GMSK with BT = 0.4. A smaller BT rounds the steps more, and a single bit falls further short of 2.4 kHz.
:::

The levels go on the air as **Gaussian Minimum Shift Keying** (GMSK), a type of FSK, as the slides say. The frequency moves 2.4 kHz up for one level and 2.4 kHz down for the other, the smallest shift for which the receiver can still separate the two tones at 9600 b/s; that is what "minimum shift" means. Before the frequency modulator, a **Gaussian filter** rounds each step from one level to the other, which keeps the signal's power inside its 25 kHz channel instead of spreading it into the neighbors.

The filter's sharpness is set by its **BT**, the product of its bandwidth and one bit's duration. AIS uses BT = 0.4. A smaller BT gives a narrower spectrum but smears each bit into its neighbors; the explorer shows the smearing. GMSK, like FM, has a **constant envelope**: only the frequency changes, so the transmitter's amplifier can run at full power without distorting it. GSM phones use GMSK for the same reason.
::::

::::{frame} AIS Bit Explorer
:class: viz-frame

:::{depth}
The explorer follows one short stretch of a burst through the transmitter of `L19-ais-tx.grc`: the bits with the flag boxed in purple and any stuffed 0 in teal, the NRZI level, and the frequency after the Gaussian filter, with the unfiltered level dashed. The bottom rows are a receiver: the frequency it demodulates with noise added, a sample at the center of each bit, and the bits it decides after undoing NRZI. Choose "Five 1s" to watch a stuffed 0 appear, start at BT 0.4, where single bits already fall short of ±2.4 kHz, lower it and watch them shrink further, and then raise the noise until a sample lands on the wrong side and a box marks the wrong bit.
:::

:::{present}
<iframe src="../../viz/ais-bits.html"
        width="100%" height="528"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="AIS bit explorer: bit stuffing, NRZI, and the Gaussian-filtered GMSK frequency for a stretch of an AIS burst, and the bits a receiver decides as noise rises">
</iframe>
:::
::::

::::{frame} The Simulated Transmitter
:class: figure-first

:::{present}
<img src="../../viz/img/L19-chain-tx.png"
     alt="Channel A of L19-ais-tx.grc in GNU Radio Companion: the AIS Frames block's first output goes to an Interpolating FIR Filter, taps gtaps, and a Frequency Mod; its second goes to a Repeat and a Float To Complex; a Signal Source at minus 25 kHz and both of those meet in a Multiply, which goes to the Add. Virtual Sinks stand for channel B's level and gate"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **AIS Frames** builds each burst and outputs its NRZI levels.
:::
:::{step} The **Interpolating FIR Filter** applies the Gaussian, and **Frequency Mod** makes GMSK.
:::
:::{step} The second output is a gate. It turns the carrier on for each burst.
:::
:::{step} The Signal Source moves channel A to −25 kHz. Channel B is the same at +25 kHz.
:::

<img src="../../viz/img/L19-grc-tx.png"
     alt="GNU Radio Companion with L19-ais-tx.grc open: the AIS Frames embedded block with four outputs; for each channel an Interpolating FIR Filter with Gaussian taps, a Frequency Mod, a Repeat and Float To Complex for the on-off gate, and a Signal Source at minus or plus 25 kHz, multiplied together; an Add with a Noise Source; a Throttle, a Head, and a SigMF Sink, with a QT GUI Waterfall Sink"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

`L19-ais-tx.grc` follows the GMSK test plots on the 2025 slides: levels, a Gaussian filter, and FM. The **AIS Frames** block is an Embedded Python Block that does the framing of the last frames for four ships: message, CRC, stuffing, flags, and NRZI. It outputs, for each channel, the level of every bit and a gate that is 1 during a burst. An **Interpolating FIR Filter** holds each level for 10 samples and applies the Gaussian filter, with taps built from `firdes.gaussian` at BT 0.4, and **Frequency Mod** turns the result into ±2.4 kHz. The gate switches the carrier on and off, and a Signal Source moves each channel to −25 or +25 kHz.

A Noise Source adds noise, and a **SigMF Sink** writes 4 s at 96 kS/s, centered on 162 MHz, to `L19-ais-sim.sigmf-data`, labeled Simulated in its `.sigmf-meta`. The ships report much more often than real ones, so a few seconds hold every message type. Nothing transmits. `L19-ais-tx-pluto.grc` sends the same ships from a PlutoSDR at 915 MHz into a cable instead, never on 161.975 or 162.025 MHz; we use it in "Send Your Own Ships".

In the slide's picture, channel A's blocks sit closer together than in the file, and the Virtual Sinks stand for the parts we left out.
::::

::::{frame} Receive Each Channel
:class: figure-first

:::{present}
<img src="../../viz/img/L19-chain-rx.png"
     alt="Channel A of L19-ais-rx.grc in GNU Radio Companion: from the Add, a Frequency Xlating FIR Filter at minus 25 kHz with decimation 2, a Power Squelch at minus 25 dB, a Quadrature Demod with gain 3.1831, a Symbol Sync with a zero-crossing detector at 5 samples per symbol, a Binary Slicer, and the AIS Decoder, whose second input takes channel B's bits"
     style="max-width: 1150px; max-height: 28vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **Frequency Xlating FIR Filter** moves the channel to 0 Hz and drops the other one.
:::
:::{step} **Power Squelch** passes a burst and outputs zeros between bursts.
:::
:::{step} **Quadrature Demod** turns the frequency back into levels.
:::
:::{step} **Symbol Sync** picks one sample per bit, and the **Binary Slicer** decides it.
:::

<img src="../../viz/img/L19-grc-rx.png"
     alt="GNU Radio Companion with L19-ais-rx.grc open: a SigMF Source and Throttle, a disabled PlutoSDR Source, Low Pass Filter, and AGC, and an Add with a Noise Source; a waterfall; then for each channel a Frequency Xlating FIR Filter at minus or plus 25 kHz with decimation 2, a Power Squelch, a Quadrature Demod, a Symbol Sync with a zero-crossing detector at 5 samples per symbol, and a Binary Slicer, both into the AIS Decoder embedded block; a QT GUI Time Sink shows both demodulator outputs"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The SigMF Source plays the recording at 96 kS/s. For a radio, a PlutoSDR Source at 576 kS/s, a Low Pass Filter that decimates by 6, and an AGC replace the SigMF Source and the Throttle. We keep the Pluto above about 521 kS/s, the lowest rate its AD9364 chip runs at on its own. Each channel then gets its own chain. A **Frequency Xlating FIR Filter** moves the channel to 0 Hz, keeps ±7 kHz, and decimates by 2, to 48 kS/s, which is 5 samples per bit. A **Power Squelch** passes the signal only while its power is above the **Squelch** slider and outputs zeros between bursts, so the timing loop does not chase noise. **Quadrature Demod** is the FM demodulator of Lesson 7; its gain is set so that ±2.4 kHz comes out as ±1. **Symbol Sync**, from Lesson 9, picks one sample per bit; here it uses the zero-crossing detector, which locks within the 24 training bits. The **Binary Slicer** turns each sample into a 1 or a 0, and the **AIS Decoder** reads both channels' bits.
::::

::::{frame} What the Demodulator Shows
:::{present}
<img src="../../viz/img/L19-ais-burst.png"
     alt="The FM demodulator output of channel A over 10 ms, labeled Simulated: after the trigger the trace swings between plus and minus 1 every two bits for about 2.5 ms, the training; it then stays high for about 0.7 ms, the flag; and then the data begins, with runs of different lengths"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The <strong>training</strong> is a steady square wave, because the level changes every other bit.
:::
:::{step} The <strong>flag</strong> is the first long flat run, near 4.5 ms: six 1s with no change.
:::
:::{step} After the flag, the lengths of the runs follow the data.
:::
:::{takeaway}
The edges are rounded and single bits fall short of ±1. That is the Gaussian filter, seen from the receiver.
:::

The time sink triggers when channel A's demodulator output crosses 0.5 and shows 10 ms, starting 1 ms before the trigger. The first 2.5 ms are the 24 training bits: under NRZI, alternating 0s and 1s change the level every other bit, so the trace is a regular square wave with a period of four bits. Then the trace holds high for seven bits, about 0.7 ms: that is the flag, whose six 1s keep the level and whose 0s change it at each end. The data begins after it, with runs whose lengths follow the bits.

The edges are rounded and the single-bit swings fall short of ±1: that is the Gaussian filter at BT 0.4, seen from the receiver.
::::

::::{frame} Undo Each Step
:class: figure-first

:::{present}
<img src="../../viz/img/L19-decode.svg"
     alt="The first 33 bits of a simulated burst after its training: the level; the bits after undoing NRZI, with the flag 01111110 boxed in purple and one stuffed 0 boxed in teal; the three bytes left after dropping the stuffed 0, 00100000 11101010 00111110; and the same bytes reversed, 00000100 01010111 01111100, whose first six bits are message ID 1 and whose last two bytes start the MMSI"
     style="max-width: 1150px; max-height: 40vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} We undo NRZI: a change is a 0, and no change is a 1.
:::
:::{step} We find the <span class="q1">flag</span>, and collect bits until the next one.
:::
:::{step} We drop <span class="q2">every 0</span> that follows five 1s, and check the CRC.
:::
:::{step} We reverse each byte, because AIS sends a byte's last bit first.
:::

The **AIS Decoder** is an Embedded Python Block, and it runs the transmitter's steps backward on each channel's bits. It undoes NRZI by asking whether each bit's level matches the one before, watches for the flag 01111110, and collects the bits up to the next flag. It removes every 0 that follows five 1s, then checks the 16-bit **CRC**; a frame that fails is counted and dropped. HDLC sends each byte least significant bit first, so the decoder reverses each byte to recover the message, then prints it and updates the table.

The slides show Python's `crc` library with a CRC-8 example; AIS uses a 16-bit CRC, the X.25 form that HDLC uses, which the decoder computes in a few lines. The **Frames** label counts frames that passed and failed the CRC.

The figure takes the start of one burst from ECE TRAINER, one of our simulated ships, through those steps. The bits after the flag are `0010000011101010001111100`. The 0 after the five 1s was stuffed, so we drop it, and the first three bytes are `00100000 11101010 00111110`. Reversed, they are `00000100 01010111 01111100`. The first six bits, `000001`, are message ID 1, a position report, and the last two bytes start the MMSI.
::::

::::{frame} An NMEA Sentence
:::{present}
<img src="../../viz/img/L19-nmea.svg"
     alt="An !AIVDM sentence split into its parts: !AIVDM, AIS from another ship; 1, sentences in this message; 1, the number of this sentence; an empty sequence number; A, the channel; the message, in purple; 0, fill bits; and 7D, the checksum after the asterisk, in teal"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Decoders hand each message to a chart plotter as a line of text, an <strong>NMEA 0183</strong> sentence.
:::
:::{step} The <span class="q1">message</span> is packed 6 bits to a character: 28 characters for 168 bits.
:::
:::{step} The <span class="q2">checksum</span> guards the sentence, not the radio burst. The CRC did that.
:::
:::{takeaway}
Our decoder prints every message this way. You can paste one into `pyais` or an online decoder to check it.
:::

The sentence in the figure, from the slides, is `!AIVDM,1,1,,A,14eG;o@034o8sd<L9i:a;WF>062D,0*7D`.

Decoders hand their results to chart plotters in **NMEA 0183** sentences, the format in the slides. `!AIVDM` marks an AIS message received from another ship; then come the number of sentences in this message and this sentence's number, a sequence number for messages that need more than one sentence, the channel, the message itself, the number of fill bits, and after the `*` a two-digit checksum: the XOR of every character between the `!` and the `*`, not the CRC the 2025 slide names. The message is packed 6 bits to a character, so the slides' 28 characters carry a 168-bit position report. Our decoder prints every message this way, and you can paste a sentence into `pyais` or an online decoder to check it.
::::

::::{frame} Inside the Message
:class: figure-first

:::{present}
<img src="../../viz/img/L19-fields.svg"
     alt="The 168 bits of a simulated position report from ECE TRAINER, as fields: message ID, 6 bits, 1, in purple; repeat, 2 bits, 0; MMSI, 30 bits, 366944810, in teal; status, turn, and speed, 23 bits, 8.4 kt; longitude, 28 bits, minus 76.3305 degrees; latitude, 27 bits, 36.9612 degrees; course and heading, 21 bits, 312.0 degrees; and the rest, 31 bits"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The <span class="q1">message ID</span> says what follows. IDs 1, 2, and 3 are positions, and 5 is a name and voyage.
:::
:::{step} The <span class="q2">MMSI</span> is the ship's 9-digit number. Its first three digits name the country.
:::
:::{step} Longitude and latitude count in steps of 1/10,000 of a minute.
:::

The first 6 bits of the message are the **message ID**, the next 2 a repeat indicator, and the next 30 the **MMSI**, the ship's Maritime Mobile Service Identity; its first three digits say which country registered it, such as 338 and 366 to 369 for the US; the ITU's table of Maritime Identification Digits lists them all. A position report goes on to the navigation status, speed, longitude, latitude, course, and heading. Our decoder reads message IDs 1, 2, 3, 5, 18, and 24, which cover the positions and names of both classes.

| Field | Bits | Meaning |
| :-- | :-: | :-- |
| Message ID | 6 | 1, 2, 3: position; 5: name and voyage |
| MMSI | 30 | the ship's 9-digit number |
| Position | 55 | longitude, latitude in 1/10,000 minute |
::::

::::{frame} Raise the Squelch with Noise
:class: compare

:::{step} No added noise: every frame passes the CRC.
<img src="../../viz/img/L19-ais-noise-0.png"
     alt="L19-ais-rx.grc with no added noise and the squelch at minus 25 dB, labeled Simulated: 120 frames passed the CRC and 0 failed, and channel A shows one clean burst with channel B flat"
     style="max-width: 400px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Noise at 0.2 opens the squelch. Symbol Sync chases it, and frames fail.
<img src="../../viz/img/L19-ais-noise-25.png"
     alt="The same receiver with added noise at 0.2 and the squelch at minus 25 dB: 20 frames passed and 14 failed, and both traces swing wildly between the limits"
     style="max-width: 400px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We raise the squelch to −15 dB, and the frames come back.
<img src="../../viz/img/L19-ais-noise-15.png"
     alt="The same noise with the squelch at minus 15 dB: 120 frames passed and 0 failed, and the burst is clear again, a little rougher than without noise"
     style="max-width: 400px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Noise that opens the squelch throws the timing off. Raise the squelch too far, though, and the weak ships disappear.
:::

The middle plot raises the added noise to 0.2. The bursts still show on the waterfall, but the demodulated trace of each burst blurs, some bits land on the wrong side of the slicer, and frames start failing the CRC. Both traces in the time plot swing wildly: the noise alone is above the −25 dB squelch, so the squelch stays open, and Symbol Sync chases noise between bursts and starts each burst out of step.

Raise the **Squelch** slider until the noise between bursts stays out and the traces go quiet between bursts, and frames come back. The plot on the right is the same noise with the squelch at −15 dB. Raise it too far and the weak ships disappear. A real receiver sets this threshold from the noise it measures.
::::

::::{frame} Ready-Made Decoders
:class: read-only

radioconda has no AIS module, so our decoder is an Embedded Python Block. Other tools decode AIS too.

The slides list gr-ais, gr-satellites, SDR Angel, and SCEPTRE. **gr-ais**, by Nick Foster, is an out-of-tree GNU Radio module with an AIS receiver; a fork has a branch for GNU Radio 3.10, but radioconda does not ship it, so our flowgraph uses the AIS Decoder above. **gr-satellites** decodes AIS among its many satellite telemetry formats, since satellites in low orbit receive AIS over the open ocean. Optional: outside GNU Radio, SDRangel, the commercial SCEPTRE, and, on a coast, AIS-catcher or rtl_ais with an RTL-SDR decode AIS.

The slides' first activity builds an NMEA sentence with **pyais**, which also decodes them: `pyais.decode(sentence)` returns every field. Their second activity, a SigMF recording from the Noir CTF challenge, is replaced here by the lesson's own recording.
::::

::::{frame} Send Your Own Ships
:::{present}
<img src="../../viz/img/L19-cable.svg"
     alt="A block diagram: four simulated ships feed a PlutoSDR transmitting at 915 MHz, in purple; a cable joins it to a second PlutoSDR that receives, in teal, which feeds the AIS receiver"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} `L19-ais-tx-pluto.grc` sends our four ships at <span class="q1">915 MHz</span>, into a cable.
:::
:::{step} In `L19-ais-rx.grc` we enable the <span class="q2">PlutoSDR Source</span> and set `fc` to 915e6.
:::
:::{step} We run both, the transmitter first, and set the squelch near −10 dB.
:::
:::{takeaway}
Never transmit on the AIS channels. Ships depend on them to avoid each other.
:::

`L19-ais-tx-pluto.grc` sends the four ships from a PlutoSDR at 915 MHz, with channel A at −25 kHz and channel B at +25 kHz, as they sit around 162 MHz. A Rational Resampler raises its 96 kS/s to the Pluto's 576 kS/s. It goes into a cable from the Pluto's TX port to a Pluto's RX port, its own or a second Pluto's. Or, if I say so, it goes over the air at 915 MHz at low power. In `L19-ais-rx.grc`, enable the PlutoSDR Source, Low Pass Filter, and AGC as in Find It on the Air, set `fc` to 915e6, run both, and set the squelch near −10 dB; raise it if the traces swing wildly between bursts. With two Plutos on one laptop, give each flowgraph its Pluto's `usb:` URI. On one Pluto, the transmitter and receiver share one sample-rate clock, so both run at 576 kS/s; start the transmitter first, and expect a brief glitch when the receiver starts. Never set TX attenuation below 30 dB or change the slider's range.

Receiving AIS is legal; transmitting on the AIS channels is not, because ships depend on them to avoid each other. The slides' last activity, sending AIS data to someone, goes out at 915 MHz or into a file, never on 161.975 or 162.025 MHz.
::::

::::{frame} Open a Real Recording
:class: read-only

Open the recording's `.sigmf-meta` and read the sample rate and center frequency. Type the file name into the SigMF Source, set `samp_rate` to the recording's rate, and choose `decim` so that the rate after decimation is about 48 kS/s; `sps` follows. Set `chan_a` and `chan_b` to 161.975 and 162.025 MHz minus the center frequency. Then lower the squelch until bursts decode, raise it until the noise stays out, and pick a setting between. On a coast, a SigMF Sink after the PlutoSDR Source makes such a recording.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L19-ais-tx.grc" download>L19-ais-tx.grc</a>: the simulated AIS transmitter. Writes `L19-ais-sim.sigmf-data` and `.sigmf-meta`, 4 s (3 MB) of four ships on both channels at 96 kS/s, then stops. No hardware needed.
- <a class="doc-link" href="../../grc/L19-ais-sim.sigmf-data" download>L19-ais-sim.sigmf-data</a> and <a class="doc-link" href="../../grc/L19-ais-sim.sigmf-meta" download>L19-ais-sim.sigmf-meta</a>: the same recording, ready to download, labeled Simulated.
- <a class="doc-link" href="../../grc/L19-ais-tx-pluto.grc" download>L19-ais-tx-pluto.grc</a>: the same transmitter, sent from a PlutoSDR at 915 MHz into a cable, or, if I say so, over the air at 915 MHz at low power. Runs until you stop it. Needs a PlutoSDR.
- <a class="doc-link" href="../../grc/L19-ais-rx.grc" download>L19-ais-rx.grc</a>: the two-channel receiver, with the waterfall, the demodulator plot, the AIS Decoder, the Added noise and Squelch sliders, and a disabled PlutoSDR Source, Low Pass Filter, and AGC for a radio.

Put the receiver and the recording in one folder; GRC runs a flowgraph from its own folder. Each `.sigmf-data` file is complex float samples (cf32), as its `.sigmf-meta` says, so the SigMF Source's type is complex float. The two decoders' Embedded Python Blocks are saved inside the `.grc` files.

**What this lesson follows.** The topics and their order come from the slides. The hands-on steps follow the documentation of the blocks and tools:

- <a class="doc-link" href="../../legacy/L36-ais.pdf" target="_blank" rel="noopener">AIS slides (PDF)</a>
- <a href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">GNU Radio wiki, Embedded Python Block</a>, and the wiki pages of Frequency Xlating FIR Filter, Quadrature Demod, Symbol Sync, and Binary Slicer. Lesson 8 used the same FM demodulation for FSK, and Lesson 9 introduced Symbol Sync.
- <a href="https://pysdr.org/content/digital_modulation.html" target="_blank" rel="noopener">PySDR, Digital Modulation</a>: FSK and its relatives, including GMSK.
- <a href="https://github.com/bistromath/gr-ais" target="_blank" rel="noopener">gr-ais</a>, <a href="https://github.com/daniestevez/gr-satellites" target="_blank" rel="noopener">gr-satellites</a>, and <a href="https://github.com/M0r13n/pyais" target="_blank" rel="noopener">pyais</a>.
- <a href="https://gpsd.gitlab.io/gpsd/AIVDM.html" target="_blank" rel="noopener">AIVDM/AIVDO protocol decoding</a>, by Eric Raymond: every message type, field by field.
::::

::::{frame} Summary
:class: read-only

AIS sends HDLC frames at 9600 b/s on two VHF channels with GMSK. The receiver shifts each channel to 0 Hz, FM-demodulates it, recovers the timing, undoes NRZI, finds the flags, removes stuffed 0s, and checks the CRC.

| Idea | What to know | In GNU Radio |
| :-- | :-- | :-- |
| AIS | ships report identity and position on VHF | two chains, one per channel |
| Channels | A at 161.975 MHz, B at 162.025 MHz | Frequency Xlating FIR Filter at ±25 kHz |
| Slots | 26.67 ms, 256 bits at 9600 b/s | bursts on the waterfall |
| Burst | ramp, training, flag, message, CRC, flag | training and flag: the first 3 ms after the trigger |
| Coding | bit stuffing, NRZI | the AIS Decoder |
| GMSK | FSK at ±2.4 kHz through a Gaussian filter, BT 0.4 | Interpolating FIR Filter and Frequency Mod |
| Receiver | squelch, FM demodulator, Symbol Sync, slicer | Quadrature Demod, Symbol Sync |
| Radio | PlutoSDR at 576 kS/s, decimated by 6 | PlutoSDR Source, Low Pass Filter |
| Your own ships | sent at 915 MHz, never on the AIS channels | `L19-ais-tx-pluto.grc` |
| NMEA | `!AIVDM`, 6 bits a character | the decoder's printout, pyais |
| Noise | frames fail the CRC; the squelch opens | the Added noise and Squelch sliders |
::::

::::{frame} Preparing for Assignment 19B
:class: read-only doc-links

Part 1 of the Assignment 19B packet, the Prep, gets you ready for Assignment 19B. Do it before class, and bring it with you.

- <a class="doc-link" href="../../labs/ECE448_Lab_L18_ADSBAIS_blank.pdf" target="_blank" rel="noopener">Assignment 19B packet (PDF)</a>
::::

::::{frame} Assignment 19A: Take Out the Gaussian
:::{present}
<img src="../../viz/img/L19-two-branches.svg"
     alt="A block diagram: AIS Frames feeds two branches; on the left, the Interpolating FIR Filter and the Frequency Mod already in the flowgraph; on the right, in purple, a new Repeat and a new Frequency Mod; both branches end in a new QT GUI Frequency Sink"
     style="max-width: 600px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} <a href="../../grc/L19-ais-tx.grc" download>L19-ais-tx.grc</a> makes channel A with a Gaussian filter.
:::
:::{step} You build a <span class="q1">second branch</span> from the same levels, with no filter.
:::
:::{step} One Frequency Sink shows both spectra.
:::
:::{step} Look 25 kHz away, where the next channel would be.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your plot.
:::

The G in GMSK is one filter. This assignment shows what it does for a channel that has a neighbor. You add three blocks to the class transmitter, and you need only your laptop.

1. **Open the flowgraph.** Open `L19-ais-tx.grc` and use File, Save As to make your own copy.
2. **Let it keep running.** The Head stops the flowgraph after 4 s. Select it and press B to bypass it. Then select the SigMF Sink and press D to disable it, so you don't write over the recording.
3. **Hold the levels.** Add a **Repeat** block with Type float and Interpolation `sps`. Connect the first output of AIS Frames to it, the same output that feeds channel A's Interpolating FIR Filter. The Repeat holds each level for 10 samples, as that filter does, but it doesn't round anything.
4. **Modulate them.** Copy channel A's Frequency Mod, whose ID is `fm_a`, and paste it. Leave its Sensitivity alone, set its ID to `fm_msk`, and connect the Repeat to it. This branch is the same FSK without the Gaussian, which is called MSK.
5. **Plot both.** Add a **QT GUI Frequency Sink** with ID `spectra`, Type Complex, Number of Inputs 2, FFT Size 32768, Average Medium, Y min −140, and Y max 0. Leave its Center Frequency at 0 and its Bandwidth at `samp_rate`. Connect `fm_a` to its first input and `fm_msk` to its second. In the Config tab, set the Line 1 Label to Gaussian and the Line 2 Label to No Gaussian. `fm_a` also stays connected to the Multiply.
6. **Run it.** Wait about 15 s for the average to settle, and make the window taller if the plot is squeezed. Each spectrum covers about a third of a second, so it always has a few bursts in it. The tall line at 0 Hz is the plain carrier each branch makes between bursts, and both branches have it. A channel is 25 kHz wide, so this one ends at ±12.5 kHz, and its neighbors sit at ±25 kHz. Compare the two traces there. Then save the flowgraph.

Leave the other blocks and variables as they are. The autograder finds `fm_a`, `fm_msk`, and `spectra` by their IDs.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file. An autograder compiles it, runs it, and measures the signal from each branch. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - Two ships send in the same slot. One is a few hundred meters from you, on the next channel up, and its transmitter has lost its Gaussian filter. The other is near the horizon, on the channel you are listening to. Use your plot to explain what your receiver gets. Could a sharper filter in your receiver fix it? Say why or why not.
   - You design a new link at 9600 b/s. Its channels are 100 kHz apart, and its receivers are far away, where the signal is weak. Would you keep BT at 0.4, change it, or take the filter out? Support your answer with your plot and the AIS Bit Explorer, and say what would change your mind.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 19B decodes live aircraft and a recording of ships.
- Lesson 20 turns to QAM and OFDM.
:::

In Assignment 19B you build both lessons' receivers yourself. You build an ADS-B front end and decode the aircraft overhead, and then build an AIS receiver from an empty canvas and decode a recording of ships whose sample rate and center frequency differ from today's, so the settings are yours to work out.

Lesson 20 closes the course's signals with QAM and OFDM, which carry more bits per symbol than anything we have decoded so far.
::::
