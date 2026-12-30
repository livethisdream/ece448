---
frame_view: true
---

# L18 - ADS-B

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">ADS-B</h1>

<div class="title-rule"></div>

Today we read the messages that aircraft overhead send, from pulses at 1090 MHz to a callsign.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 18

<div class="title-hero"><img src="../../viz/img/L18-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 6">
  <li>I can receive and decode ADS-B messages from aircraft transponders.</li>
</ol>
::::

::::{frame} Aircraft Overhead
:::{present}
<img src="../../viz/img/L18-run.png"
     alt="L18-adsb-rx.grc running on the simulated recording, labeled SIMULATED: the Messages label reads 1381 bursts found, 1265 decoded; a 20 ms plot of power shows two short spikes of different heights above a flat floor; the Aircraft label lists four aircraft, ECE448, SKW3301, N731RG, and FALCON21, each with altitude, speed, track, and latitude and longitude near Colorado Springs"
     style="max-width: min(540px, 100%); max-height: min(58vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Aircraft announce who and where they are, several times a second, at 1090 MHz.
:::
:::{step} Each spike is one message, 120 µs long.
:::
:::{step} **gr-adsb**, a GNU Radio module, reads each one and fills the table.
:::
:::{takeaway}
Today we build these messages, read what is in one, and then point the receiver at the sky.
:::

Every airliner over Colorado Springs announces its identity, altitude, position, and velocity several times a second on 1090 MHz, and a PlutoSDR at a window can hear them. The figure is today's receiver, `L18-adsb-rx.grc`, playing a simulated recording of four aircraft near USAFA. Each spike in the plot is one message, 120 µs long, and the table below it fills in as **gr-adsb**, GNU Radio's ADS-B module, decodes each message. The figure leaves out the sliders and a second plot, which zooms in on one message. To see it run, run `L18-adsb-tx.grc` first, which writes the recording, and then `L18-adsb-rx.grc`.

After a first look on the air, the topics and their order follow the 2025 slides: what ADS-B is, its pulses, a generator that builds them, the message, and the tools that decode it. We build the generator in GNU Radio, decode it with gr-adsb's blocks, then point the receiver at the sky.
::::

::::{frame} ADS-B Grew Out of Mode S
:class: compare

:::{step} **Mode S**: a radar asks at 1030 MHz, and the aircraft answers at 1090 MHz.
<img src="../../viz/img/L18-modes-s.svg"
     alt="A radar on the ground asks an aircraft at 1030 MHz, and the aircraft answers the radar at 1090 MHz"
     style="max-width: 460px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **ADS-B**: the aircraft sends on its own, about twice a second. Anyone can listen.
<img src="../../viz/img/L18-modes-adsb.svg"
     alt="One aircraft sends at 1090 MHz to a control tower, to your Pluto, and to another aircraft at once, and no one asks it"
     style="max-width: 460px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The usual ADS-B message is a 112-bit **extended squitter**, and its format number is 17.
:::

**Automatic Dependent Surveillance–Broadcast** (ADS-B) lets an aircraft tell everyone around it where it is. "Automatic" means no one has to ask, "dependent" means the position comes from the aircraft's own GPS, and "broadcast" means anyone can listen: air traffic control, other aircraft, and us.

It grew out of **Mode S** (Mode Select), the transponder system that answers a secondary radar's interrogation on 1030 MHz with a reply on 1090 MHz. Mode S defines many message formats, and ADS-B adds one more: an **extended squitter**, a 112-bit message the transponder sends without being asked. Its Downlink Format (DF) number is 17; DF 18 is the same message from a device that is not a transponder, such as a ground vehicle. In the US, small aircraft below 18,000 ft may instead use **UAT** on 978 MHz, a different waveform that this lesson does not cover. The 1090 MHz Riddle, by Junzi Sun, is the reference the slides use for every detail of the message.
::::

::::{frame} Find It on the Air
:::{present}
<img src="../../viz/img/L18-swap-source.png"
     alt="The left side of L18-adsb-rx.grc in GNU Radio Companion: a SigMF Source and a Throttle, enabled, and below them a PlutoSDR Source at 1.09 GHz and an AGC3, both gray because they are disabled; all of them lead to one Add block, with a Noise Source"
     style="max-width: min(540px, 100%); max-height: min(58vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We select the SigMF Source and the Throttle and press D. They turn gray.
:::
:::{step} We select the PlutoSDR Source and the AGC and press E. They come on.
:::
:::{step} With the Pluto at a window, we run it. Spikes appear, and the table fills.
:::
:::{takeaway}
Nothing else changes. The rest of the flowgraph reads the radio the same way it read the recording.
:::

The first look uses the same flowgraph as the rest of the lesson, with the PlutoSDR in place of the recording:

1. Open `L18-adsb-rx.grc`, select the SigMF Source and the Throttle, and press D to disable both. Select the gray PlutoSDR Source and AGC and press E to enable them. The Pluto's URI is `ip:192.168.2.1`, its center frequency is the variable `fc`, 1090e6, and it samples at 2 MS/s. The **AGC** scales the signal so the strongest recent pulses reach a power near 1, whatever the gain and the distance, so the plots and the Framer threshold keep their meaning.
2. Put the Pluto's antenna on its RX port and the Pluto at a window, and run the flowgraph.
3. Watch the 20 ms plot. ADS-B is not a steady carrier: it is short spikes of power, scattered in time, more of them when aircraft are close. Each one is a message.
4. Watch the Aircraft label. Each aircraft appears once gr-adsb has decoded a message from it, and its position appears once it has decoded an even and an odd position message, as Three Kinds of Message explains.

If nothing appears in a few minutes, raise the Pluto RX gain slider and try another window. Set the Framer Threshold, near the end of the lesson, sets the gain and the Framer threshold.
::::

::::{frame} Position Carries the Bit
:class: figure-first

:::{present}
<img src="../../viz/img/L18-ppm.svg"
     alt="The Mode S preamble and five data bits as 0.5 microsecond pulses: preamble pulses start at 0, 1, 3.5, and 4.5 microseconds within 8 microseconds; then the bits 1, 0, 0, 0, 1, each 1 microsecond long, where a 1, in purple, has its pulse in the first half and a 0, in teal, in the second half"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Four pulses, always at the same times, mark the start of a message. This is the **preamble**.
:::
:::{step} Then come 112 bits, 1 µs each. A <span class="q1">1</span> puts its pulse in the first half and a <span class="q2">0</span> in the second.
:::
:::{step} The receiver compares the two halves. It never needs to know how strong the aircraft is.
:::
:::{takeaway}
This is **pulse-position modulation** (PPM). A whole message lasts $8 + 112 = 120$ µs.
:::

ADS-B turns the carrier on and off, which is amplitude modulation, and the bit lives in *where* the 0.5 µs pulse sits within its 1 µs: a 1 puts the pulse in the first half and a 0 in the second. That is **pulse-position modulation** (PPM), and it sends 1 million bits a second. Every bit holds exactly one pulse, so a receiver decides each bit by comparing the two halves, and it never needs to know how strong the aircraft is.

Each message starts with an 8 µs **preamble** of four pulses, at 0, 1.0, 3.5, and 4.5 µs, which no run of data bits can imitate. The 112 bits follow, so a whole message lasts 120 µs. At 2 MS/s every half bit is one sample, which we call a **chip**: the preamble is 16 chips and the message 224.
::::

::::{frame} Message Explorer
:class: viz-frame

:::{depth}
The explorer draws three real messages as the chips a receiver sees at 2 MS/s: the identification message from Sun's book, and a position and a velocity message from today's generator. The receiver compares the two chips of each bit, and the parity check decides whether to keep the message. Start with the first 16 bits and watch each bit's pulse sit in one half of its microsecond. Then raise the noise until a pulse in the wrong half wins, a bit turns purple, and the parity fails.
:::

:::{present}
<iframe src="../../viz/adsb-ppm.html"
        width="100%" height="473"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="ADS-B message explorer: the preamble and pulse-position chips of a Mode S message, its five fields, and whether its parity passes as noise rises">
</iframe>
:::
::::

::::{frame} Build Four Aircraft
:class: figure-first

:::{present}
<img src="../../viz/img/L18-chain-tx.png"
     alt="The generator in GNU Radio Companion: ADS-B Out, a Head of 1 million samples, Float To Complex, a Multiply by a 75 kHz Signal Source, an Add with a Noise Source, a Throttle, and a SigMF Sink at 2 MS/s and 1.09 GHz"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **ADS-B Out** block writes the pulses of four simulated aircraft near USAFA.
:::
:::{step} **Multiply** puts them on a carrier, 75 kHz from the center.
:::
:::{step} **Add** mixes in noise.
:::
:::{step} The **SigMF Sink** records half a second, about 75 messages. Nothing transmits.
:::

<img src="../../viz/img/L18-grc-tx.png"
     alt="GNU Radio Companion with L18-adsb-tx.grc open: the ADS-B Out embedded block, a Head of 1 million samples, Float To Complex, a Multiply by a 75 kHz Signal Source, an Add with a Noise Source, a Throttle, and a SigMF Sink writing L18-adsb-sim.sigmf-data, with a Complex to Mag feeding a triggered QT GUI Time Sink"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The slides build their test signal in steps: PPM, then AM on a carrier, then noise. `L18-adsb-tx.grc` does the same in GNU Radio. The **ADS-B Out** block is an Embedded Python Block, the kind the L11 lesson built, and it writes the chips of every message for four simulated aircraft near USAFA. Float To Complex and a Multiply put those chips on a carrier 75 kHz from the center, the Noise Source adds noise, and a **SigMF Sink** writes 0.5 s to `L18-adsb-sim.sigmf-data` with its sample rate and the 1090 MHz center frequency in `L18-adsb-sim.sigmf-meta`, whose description says Simulated.

The slide shows the main chain, with its blocks moved closer together. The aircraft send ten or more times as often as real ones do, so the half second holds about 75 messages. Nothing transmits: the last block is a file sink. A second flowgraph, `L18-adsb-tx-pluto.grc`, sends the same aircraft from a PlutoSDR at 915 MHz into a cable instead, never at 1090 MHz; Fly Your Own at 915 MHz uses it.
::::

::::{frame} Inside the ADS-B Out Block
:::{present}
```python
# the preamble, 16 chips
out = [1,0,1,0,0,0,0,1,
       0,1,0,0,0,0,0,0]

for x in bits:     # 112 bits
    if x:
        out += [1, 0]
    else:
        out += [0, 1]
```
:::
:::{step} At 2 MS/s, each half of a bit is one sample. We call it a **chip**.
:::
:::{step} The preamble is 16 chips, with a 1 for each of its four pulses.
:::
:::{step} Every bit adds two chips: `1, 0` for a 1 and `0, 1` for a 0.
:::
:::{takeaway}
A message is $16 + 2 \times 112 = 240$ chips. To fly a fifth aircraft, add it to the `AIRCRAFT` list in the same block.
:::

The slides' fourth objective is to develop a PPM modulation block, and the code above is the heart of ours, written out over more lines: the preamble's 16 chips, then two chips for each of the 112 bits. Around it, the block builds each message from the aircraft list at the top of its code, using the encodings the next two frames describe, and computes the 24 parity bits from the first 88. It then places each message at a random time, so messages from different aircraft sometimes overlap, as they do in the sky.

Double-click the block in GRC and choose Open in Editor to see all of it. The list `AIRCRAFT` holds each aircraft's address, callsign, position, altitude, speed, and heading; add a fifth aircraft there, run the generator, and the receiver shows it.
::::

::::{frame} 112 Bits in Five Fields
:class: figure-first

:::{present}
<img src="../../viz/img/L18-frame.svg"
     alt="The 112 bits of a DF17 message as five fields, not to scale: DF 5 bits, CA 3 bits, ICAO 24 bits, ME 56 bits, and PI 24 bits, with the example 8D4840D6202CC371C32CE0576098 split under them as 8D, 4840D6, 202CC371C32CE0, and 576098"
     style="max-width: 1150px; max-height: 36vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **DF** 17 says this is ADS-B. **CA** says what the transponder can do.
:::
:::{step} <span class="q1">ICAO</span> is the aircraft's address. No two aircraft share one.
:::
:::{step} <span class="q2">ME</span> is the message itself: a callsign, a position, or a velocity.
:::
:::{step} **PI** is **parity**: 24 bits computed from the other 88.
:::
:::{takeaway}
The receiver computes the parity again. If one bit arrived wrong, the two disagree, and the message is dropped.
:::

| Bits | Field | What it holds |
| :-- | :-- | :-- |
| 1–5 | DF | Downlink Format: 17 for ADS-B |
| 6–8 | CA | transponder capability |
| 9–32 | ICAO | the aircraft's address, unique worldwide |
| 33–88 | ME | the message: identity, position, or velocity |
| 89–112 | PI | parity |

The slides' example, `8D4840D6202CC371C32CE0576098`, comes from Sun's book. Its first byte, 8D, is DF 17 and CA 5; the aircraft's address is 4840D6; and its ME field decodes to the callsign KLM1023. The parity bits are computed from the first 88 with a fixed 25-bit generator, and the receiver repeats that calculation: if a single bit arrived wrong, the result disagrees and the message is dropped. gr-adsb's Decoder does this for us.
::::

::::{frame} Three Kinds of Message
:class: compare

:::{step} **Identification** carries the callsign, up to eight characters.
<img src="../../viz/img/L18-me-ident.svg"
     alt="An identification message: type 1 to 4, category, and a callsign of eight 6-bit characters"
     style="max-width: 330px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Position** carries the altitude and where the aircraft is.
<img src="../../viz/img/L18-me-position.svg"
     alt="A position message: type 9 to 18, altitude, and latitude and longitude"
     style="max-width: 330px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Velocity** carries its speeds east and north, and its climb.
<img src="../../viz/img/L18-me-velocity.svg"
     alt="A velocity message: type 19, east and north speeds, and climb rate"
     style="max-width: 330px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The first 5 bits of the ME field are its <span class="q1">type code</span>, which says how to read the rest.
:::

| Type code | Message |
| :-: | :-- |
| 1–4 | identification: callsign |
| 9–18 | airborne position, barometric altitude |
| 19 | velocity: speed, track, climb rate |

The first 5 bits of the ME field are its **type code**, which says how to read the other 51. An **identification** message carries 3 bits for the category of aircraft, such as light or heavy, and then the callsign as eight 6-bit characters. An **airborne position** message carries the altitude in 25 ft steps and a compressed latitude and longitude. A **velocity** message carries the east and north speeds, from which the decoder finds ground speed and track, and the climb rate. Sun's book lists every type code; these three are the ones gr-adsb's table shows.

Position takes a little care. To fit in 34 bits, it is sent in **Compact Position Reporting** (CPR), which gives the position within one of many zones but not which zone. Aircraft alternate two zone sizes, called even and odd, and a receiver either pairs an even and an odd message or uses a reference position it already knows within 180 nautical miles. gr-adsb pairs them: once it holds an even and an odd message from the same aircraft, received within 30 s of each other, it works out the zone and the position, wherever the receiver is. That is why an aircraft's position appears a moment after its callsign.
::::

::::{frame} The Receiver Needs Only Power
:::{present}
<img src="../../viz/img/L18-one-message.png"
     alt="The triggered plot in L18-adsb-rx.grc, labeled SIMULATED: 60 microseconds of power, with the four preamble pulses first and then the first bits of one message as narrow pulses, and dashed lines at the trigger, a power of 0.3"
     style="max-width: min(540px, 100%); max-height: min(58vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The timing of the pulse carries the bit, so we can drop the phase.
:::
:::{step} **Complex to Mag^2** gives the power of each sample.
$$I^2 + Q^2$$
:::
:::{step} A **triggered** Time Sink waits for the power to cross 0.3, then holds one message still.
:::
:::{takeaway}
The first four pulses are the preamble. The bits follow, one pulse each.
:::

<img src="../../viz/img/L18-grc-rx.png"
     alt="GNU Radio Companion with L18-adsb-rx.grc open: a SigMF Source and a Throttle, a disabled PlutoSDR Source and AGC3, and a Noise Source with its Added noise slider, into an Add, then Complex to Mag^2 feeding two QT GUI Time Sinks and gr-adsb's ADS-B Framer, ADS-B Demod, and ADS-B Decoder in a row; the Demod's and Decoder's message outputs go to an Aircraft Table block, and Function Probes and QT GUI Labels show its counts and table"
     style="max-width: 820px; width: 100%; display: block; margin: 0 auto 12px;">

The receiver is short, because PPM needs only the size of each sample, not its phase. The SigMF Source plays the recording and the Throttle paces it at 2 MS/s; for live signals, the PlutoSDR Source and the AGC replace both. An Add mixes in noise from the **Added noise** slider. **Complex to Mag^2** gives each sample's power, $I^2 + Q^2$, which is the pulse train; gr-adsb's examples use power rather than magnitude, so we do too.

Two QT GUI Time Sinks show it, side by side in the running window. The left one runs freely over 20 ms, so each message is a spike. The right one is **triggered**: it waits until the power crosses 0.3, then freezes 60 µs starting just before that point, so we see the preamble's four pulses and the first bits of one message, as on the slide. The three gr-adsb blocks, under ADS-B in GRC's block list, decode it; radioconda installs them as the package `gnuradio-adsb`.
::::

::::{frame} gr-adsb Reads the Messages
:class: figure-first

:::{present}
<img src="../../viz/img/L18-chain-rx.png"
     alt="The end of L18-adsb-rx.grc in GNU Radio Companion: an ADS-B Framer with a detection threshold of 10m, an ADS-B Demod, and an ADS-B Decoder with Error Correction None, joined to an Aircraft Table by dashed message connections"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The **Framer** looks for the four preamble pulses, with quiet between them.
:::
:::{step} The **Demod** compares the two chips of each bit. The larger one is the pulse.
:::
:::{step} The **Decoder** checks the parity, then reads the fields.
:::
:::{step} Our **Aircraft Table** shows what the Decoder sends it.
:::

Each gr-adsb block does one step. The **ADS-B Framer** watches for power above its **Detection Threshold**, set by the Framer threshold slider. At each pulse it checks the next 16 chips against the preamble: chips 0, 2, 7, and 9 must be more than half as strong as the first pulse and the others weaker. A match gets a tag that marks the start of a burst. The **ADS-B Demod** reads the 112 chip pairs after each tag, calls a bit a 1 when the first chip of its pair is larger, and sends the bits on as a message. The **ADS-B Decoder** checks the parity and drops a message that fails; its Error Correction is set to None, so it does not try to repair one. It then reads the extended-squitter fields (DF 17, and DF 18 from devices that are not transponders) and keeps a list of aircraft.

With its Print Level set to Verbose, the Decoder prints every field of every message in the GRC console, for example `Callsign: KLM1023`; on the air the console fills quickly, so read the table. The console's Heading is measured counterclockwise from east, and the Aircraft Table turns it into a compass track, the number a flight tracker shows. The Decoder's Brief setting draws a live table in a terminal window instead, which GRC's console cannot show. Our **Aircraft Table** block decodes nothing; it shows what the Decoder sends it. The Messages label counts the bursts the Demod found and the messages the Decoder decoded into an identity, a position, or a velocity, and both start over when a slider moves.

The slides list three tools, and one of them, **gr-adsb**, by Matt Hostetter, is what we use: an out-of-tree GNU Radio module that radioconda packages as `gnuradio-adsb`. On the recording it lists all four aircraft with the callsigns, altitudes, speeds, tracks, and positions in the generator's `AIRCRAFT` list. **gr-air-modes**, by Nick Foster, is the other GNU Radio module for Mode S; its `modes_rx` program decodes from a radio and can feed a map, and we name it here so you know it when you see it. Optional: outside GNU Radio, dump1090 and SDRangel, the slides' other two tools, decode ADS-B, and SDR Flex or GQRX with an RTL-SDR gives the same first look as the Pluto.
::::

::::{frame} Noise Hides Weak Aircraft
:class: compare

:::{step} With no added noise, all four aircraft are in the table.
<img src="../../viz/img/L18-run.png"
     alt="L18-adsb-rx.grc running on the simulated recording, labeled SIMULATED: the Messages label reads 1381 bursts found, 1265 decoded; a 20 ms plot of power shows two short spikes of different heights above a flat floor; the Aircraft label lists four aircraft, ECE448, SKW3301, N731RG, and FALCON21, each with altitude, speed, track, and latitude and longitude near Colorado Springs"
     style="max-width: min(470px, 100%); max-height: min(46vh, 52vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} At 0.15, only the two strongest stand clear of the noise.
<img src="../../viz/img/L18-run-noise.png"
     alt="The same flowgraph with the added noise at 0.15, labeled SIMULATED: the noise fills the bottom of the 20 ms plot, with peaks above 0.2 and two spikes well above it; the Messages label reads 131 bursts found, 26 decoded; the table lists only ECE448 and FALCON21"
     style="max-width: min(470px, 100%); max-height: min(46vh, 52vw); width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
Raise the Framer threshold to 0.1, above most of the noise, and the strong two decode about twenty times as often.
:::

The figure raises the added noise to 0.15. The floor of the 20 ms plot climbs until only the two strongest aircraft stand clearly above it. The weaker two still send, but a noise peak now beats a pulse in some chip pair of almost every message, the parity fails, and they drop out of the table. Even the strong two decode less often: the Framer's threshold, 0.01, is now below the noise, so the Framer sees pulses everywhere and finds fewer real preambles.

Now raise the Framer threshold to 0.1, above most of the noise and below the strong pulses. The two strong aircraft then decode about twenty times as often, and the weak two stay gone, because their pulses no longer stand above the threshold. A real receiver sees the same thing with distance. A nearby aircraft decodes cleanly, a distant one decodes only now and then, and one past the horizon not at all.
::::

::::{frame} Set the Framer Threshold
:::{present}
<img src="../../viz/img/L18-threshold.svg"
     alt="A sketch of 20 ms of received power: noise along the bottom, four pulses of different heights, and the Framer threshold, a purple line, above the noise and below the shortest pulse"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We start the Pluto RX gain near 50 dB. The AGC brings the strongest pulses near 1.
:::
:::{step} We put the <span class="q1">threshold</span> above the noise and below the spikes.
:::
:::{step} If many bursts are found but few decode, it is too low.
:::
:::{step} If weak aircraft never appear, it is too high.
:::

With the PlutoSDR Source and AGC enabled and `fc` at 1090e6, start the Pluto RX gain near 50 dB. The AGC brings the strongest pulses near a power of 1. Read the noise floor on the 20 ms plot and set the Framer threshold above it and below the spikes; if the Messages label counts bursts but few decode, the threshold is too low, and if weak aircraft never appear, it is too high. Live traffic needs a trigger level of its own: lower the right-hand time sink's trigger level, in its settings, until it freezes on preambles and not on noise. A quarter wavelength at 1090 MHz is about 6.9 cm, so a small antenna works, and a window facing the approach to Colorado Springs or Denver works best.
::::

::::{frame} Fly Your Own at 915 MHz
:class: figure-first

:::{present}
<img src="../../viz/img/L18-chain-pluto.png"
     alt="The main chain of L18-adsb-tx-pluto.grc in GNU Radio Companion: ADS-B Out, Float To Complex, a Multiply by a 75 kHz Signal Source, a Multiply Const of 0.5, and a PlutoSDR Sink at 915 MHz and 2 MS/s with 60 dB of TX attenuation"
     style="max-width: 1150px; max-height: 33vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The generator's aircraft leave a Pluto at 915 MHz, into a cable.
:::
:::{step} In `L18-adsb-rx.grc`, we set `fc` to 915e6 and enable the PlutoSDR Source and AGC. The four aircraft fill the table.
:::
:::{step} We never set the TX attenuation below 30 dB.
:::
:::{takeaway}
We never transmit on 1090 MHz. Aircraft depend on it to avoid each other, and nothing in a message proves who sent it.
:::

<img src="../../viz/img/L18-grc-tx-pluto.png"
     alt="GNU Radio Companion with L18-adsb-tx-pluto.grc open: the ADS-B Out embedded block, Float To Complex, a Multiply by a 75 kHz Signal Source, a Multiply Const of 0.5, and a PlutoSDR Sink at 915 MHz with its TX attenuation from a slider that runs from 30 to 89 dB, default 60, with a Complex to Mag feeding a QT GUI Time Sink"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto 12px;">

We never transmit on 1090 MHz. `L18-adsb-tx-pluto.grc` sends the generator's aircraft from a PlutoSDR at 915 MHz instead, into a cable from the Pluto's TX port to a Pluto's RX port: its own, or a second Pluto's. Or, if I say so, it goes over the air at 915 MHz at low power. Run it, set `fc` in `L18-adsb-rx.grc` to 915e6, and run the receiver with its PlutoSDR Source and AGC enabled; the generator's aircraft fill the table at the default settings. With two Plutos on one laptop, give each flowgraph its Pluto's `usb:` URI, as Lesson 17 does. On one Pluto, the transmitter and receiver share one sample-rate clock, so keep both at 2 MS/s, start the transmitter first, and expect a brief glitch when the receiver starts. Never set TX attenuation below 30 dB or change the slider's range.

Anyone may receive ADS-B. Transmitting it is another matter: 1090 MHz carries the replies that air traffic control and collision-avoidance systems depend on, and nothing in a message proves who sent it, which is why false targets are a research topic (the Magazu AFIT thesis linked below).
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L18-adsb-tx.grc" download>L18-adsb-tx.grc</a>: the ADS-B Out generator. Writes `L18-adsb-sim.sigmf-data` and `.sigmf-meta`, 0.5 s (8 MB) of four simulated aircraft at 2 MS/s, then stops. Run it once. No hardware needed.
- <a class="doc-link" href="../../grc/L18-adsb-tx-pluto.grc" download>L18-adsb-tx-pluto.grc</a>: the same generator, sent from a PlutoSDR at 915 MHz into a cable, or, if I say so, over the air at 915 MHz at low power. Runs until you stop it. Needs a PlutoSDR.
- <a class="doc-link" href="../../grc/L18-adsb-rx.grc" download>L18-adsb-rx.grc</a>: the receiver, with the pulse plots, gr-adsb's Framer, Demod, and Decoder, the Aircraft Table, the Added noise and Framer threshold sliders, and a disabled PlutoSDR Source and AGC for live signals. Needs gr-adsb, which radioconda includes.
- <a class="doc-link" href="../../notebooks/L18-read-a-callsign.ipynb" download>L18-read-a-callsign.ipynb</a>: the notebook for Assignment 18. Needs only Python.

Put the flowgraphs in one folder and run the generator first; GRC runs a flowgraph from its own folder, so the receiver finds the recording there. The ADS-B Out and Aircraft Table blocks are Embedded Python Blocks saved inside the `.grc` files. If GRC marks the ADS-B blocks red, gr-adsb is missing: in the radioconda prompt, `mamba install gnuradio-adsb`, then restart GRC. GRC 3.10 marks the SigMF Source (Minimal) and SigMF Sink (Minimal) blocks as deprecated and shows a warning when the flowgraph loads; the warning is expected and harmless, and both blocks work.

**What this lesson follows.** The topics and their order come from the slides. The hands-on steps follow the references the slides list and the documentation of the tools:

- <a class="doc-link" href="../../legacy/L35-adsb.pdf" target="_blank" rel="noopener">ADS-B slides (PDF)</a>
- <a class="doc-link" href="../../legacy/refs/1090_Riddle.pdf" target="_blank" rel="noopener">The 1090 Megahertz Riddle, Junzi Sun (PDF)</a>: the message, the type codes, the parity, and CPR. The slides also cite the DRWXR and HABR ADS-B decoding write-ups, which cover the same ground as Sun's book and are not repeated here. Sun's earlier version is the <a class="doc-link" href="../../legacy/refs/adsb-decode-guide.pdf" target="_blank" rel="noopener">ADS-B Decoding Guide (PDF)</a>.
- <a class="doc-link" href="../../legacy/refs/adsb_magazu_usaf.pdf" target="_blank" rel="noopener">Magazu, AFIT thesis on ADS-B false targets (PDF)</a>: why ADS-B is open to spoofing.
- <a href="https://github.com/mhostetter/gr-adsb" target="_blank" rel="noopener">gr-adsb and its README</a>, the module our receiver uses, with its example flowgraphs, and <a href="https://github.com/bistromath/gr-air-modes" target="_blank" rel="noopener">gr-air-modes</a>, the other GNU Radio module.
- <a href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">GNU Radio wiki, Embedded Python Block</a>, for the ADS-B Out and Aircraft Table blocks, and the wiki pages of the other blocks, which have the same names as the blocks, including PlutoSDR Source and PlutoSDR Sink.
::::

::::{frame} Summary
:class: read-only

ADS-B sends 112-bit messages on 1090 MHz as pulses: each bit is one 0.5 µs pulse in the first or second half of its microsecond. The receiver finds the preamble, compares chip pairs, and keeps messages whose parity checks.

| Idea | What to know | In GNU Radio |
| :-- | :-- | :-- |
| ADS-B | Mode S extended squitter, DF 17, 1090 MHz | the PlutoSDR Source at 1090 MHz |
| PPM | 1 µs a bit; a 1 is pulse then quiet | 2 MS/s: two chips a bit |
| Preamble | pulses at 0, 1.0, 3.5, 4.5 µs | the ADS-B Framer and its threshold |
| Message | DF, CA, ICAO, ME, PI: 112 bits | the ADS-B Demod and Decoder |
| Type code | 1–4 callsign, 9–18 position, 19 velocity | the Aircraft Table |
| Parity | 24 bits; a failed message is dropped | the Messages label |
| Noise | weak aircraft drop out first | the Added noise slider |
| Your own aircraft | sent at 915 MHz, never 1090 | `L18-adsb-tx-pluto.grc` |
| Modules | gr-adsb, gr-air-modes | `gnuradio-adsb` in radioconda |
::::

::::{frame} Preparing for Assignment 19B
:class: read-only doc-links

Part 1 of the Assignment 19B packet, the Prep, prepares you for Assignment 19B. Do it before class and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L18_ADSBAIS_blank.pdf" target="_blank" rel="noopener">Assignment 19B packet (PDF)</a>
::::

::::{frame} Assignment 18: Read a Callsign
:class: figure-first

:::{present}
<img src="../../viz/img/L18-character.svg"
     alt="The first six hex digits of the class message's ME field, 202CC3, written as 24 bits and grouped: 00100 is type code 4, 000 is the category, 001011 is 11, which is K, and 001100 is 12, which is L, and so on"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} In class, gr-adsb read the callsigns. In <a href="../../notebooks/L18-read-a-callsign.ipynb" download>the notebook</a>, you write that step.
:::
:::{step} Read the <span class="q1">type code</span>. Only 1 to 4 have a callsign.
:::
:::{step} Read eight <span class="q2">characters</span>, 6 bits each, and look each one up in the table you are given.
:::
:::{step} Return the address and the callsign.
:::
:::{takeaway}
Upload the notebook to the autograder, then answer two questions about what a message proves.
:::

In class, gr-adsb's Decoder did this for every message the Demod handed it: it checked the parity, read the type code, and turned an identification message into the callsign in our table. In this assignment you write the reading step, one Python function of about 15 lines. You do not need GNU Radio or a PlutoSDR for it, and every message you get has already passed its parity check.

- <a class="doc-link" href="../../notebooks/L18-read-a-callsign.ipynb" download>L18-read-a-callsign.ipynb</a>: open it in your own Jupyter setup. It needs only Python, with nothing to install.
- <a href="https://colab.research.google.com/github/livethisdream/ece448/blob/main/book/extras/notebooks/L18-read-a-callsign.ipynb" target="_blank" rel="noopener">Open it in Google Colab</a> if your setup is not working. Save a copy there before you close it.

1. **Start from the message as bits.** The function is `read_callsign(message)`, and `message` is 28 hex digits, such as `'8D4840D6202CC371C32CE0576098'`. Its first line is done for you: it turns the message into a string of 112 characters, each `0` or `1`.
2. **Read the type code.** It is bits 33 to 37, the first five bits of the ME field. If it is not 1, 2, 3, or 4, the message has no callsign, so return `None`.
3. **Read the address.** It is hex digits 3 to 8 of the message, just as they are written.
4. **Read the characters.** Skip the three category bits. The next 48 bits are eight characters, 6 bits each. Each 6 bits is a number from 0 to 63, and the table `CHARS` in the notebook turns that number into a letter, a digit, or a space. In the figure, 11 is K and 12 is L.
5. **Return both.** A short callsign has spaces after it, so take those off. Return two strings, the address in capitals and then the callsign: `return address, callsign`. For the message above, that is `('4840D6', 'KLM1023')`.
6. **Read the rest.** The notebook has six more messages from three simulated aircraft. Three of them carry a callsign, and the other three should give `None`.

Keep the function's name, `read_callsign`, because the autograder finds it by name.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Save the notebook and upload the `.ipynb` file. An autograder hands `read_callsign` these messages and others like them, from more aircraft and with other type codes. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - Your function never checks the parity. Suppose noise flips one bit of an identification message on its way to you. Describe one flip that you would notice in what your function returns, and one that you would not. What does that tell you about where the parity check belongs in the receiver?
   - A message passes its parity check, and your function returns an address and a callsign. What do you now know about who sent it, and what don't you know? You have only your own Pluto at one window. Describe something you could watch over the next few minutes that would make you trust the message more, or less, and say how someone could still fool you.

**Generative AI: Level 3** (syllabus, Generative AI). Write the code and the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Lesson 19 decodes AIS, the ships' version of ADS-B.
- Assignment 19B decodes live aircraft and a recording of ships.
:::

Today we built ADS-B messages as pulses, received them as power with a triggered plot, and decoded them with gr-adsb, whose blocks find the preamble, compare chip pairs, and check the parity. Lesson 19 turns to **AIS**, which does the same job for ships on VHF, with FM in place of pulses and a CRC in place of Mode S parity.

Assignment 19B follows Lesson 19. You build an ADS-B receiver on the PlutoSDR yourself with gr-adsb, decode the aircraft overhead and compare them with a public flight tracker, then build an AIS receiver and decode a recording of ships.
::::
