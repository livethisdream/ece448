---
frame_view: true
---

# L16 - Frequency Hopping

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">Frequency Hopping</h1>

<div class="title-rule"></div>

Today we send each packet on a new channel, and keep a receiver on the same hops.

Module 6: Waveform Applications & RF Reverse Engineering · Lesson 16

<div class="title-hero"><img src="../../viz/img/L16-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 4">
  <li>I can implement FHSS transmission and reception, including hop-sequence synchronization.</li>
</ol>
::::

::::{frame} A Link That Hops
:::{present}
<img src="../../viz/img/L16-link-jam.png"
     alt="The L16 link flowgraph running with the Jammer amplitude slider at 3: the Received band waterfall shows short dashes stepping among eight channels from minus 35 to plus 35 kHz and a solid vertical jammer line at plus 5 kHz; the labels read Packets 86 correct of 99 sent in 24 s (87%) and Received USAFA ECE 448"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} The transmitter sends one packet, then moves to another channel. Each dash is one **hop**.
:::
:::{step} The solid line at +5&nbsp;kHz is a **jammer**, a strong tone parked on one channel.
:::
:::{step} Only the hops on that channel are lost, 1 in 8. The rest of the packets arrive.
:::
:::{takeaway}
This is **frequency-hopping spread spectrum**, FHSS. The receiver follows because it knows the order of the channels.
:::

Open `L16-fhss-link.grc`, run it, and set the Jammer amplitude slider to 3. The figure is part of that window. The transmitter is Lesson 8's FSK modem sending Lesson 8's packets, one packet per hop, on a new channel every 240 ms. On the Received band waterfall, the signal is a trail of short dashes stepping around eight channels, and the jammer is the solid line at +5 kHz.

The window's other waterfall, After Hop Sync, shows the output of the receiver's **Hop Sync** block. There the signal stands still at 0 Hz, and the jammer is the one that hops. Watch the Packets label: about 88% of the packets arrive, because only the hops on the jammer's channel, 1 in 8, are lost.

We build the hopping transmitter first, then a receiver that finds the hops and follows them, and then we jam the link.
::::

::::{frame} Who Uses Frequency Hopping
:class: compare

:::{step} **Bluetooth Classic** uses 79 channels and hops up to 1600 times a second.
<img src="../../viz/img/L16-who-bluetooth.svg"
     alt="20 ms of Bluetooth hopping: 32 short dashes, each 625 microseconds long, scattered over the channels"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **SINCGARS**, the Army's VHF radio, uses 2320 channels and hops about 100 times a second.
<img src="../../viz/img/L16-who-sincgars.svg"
     alt="20 ms of SINCGARS hopping: two dashes, each 10 ms long, on two channels"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **ISM-band hoppers** at 915&nbsp;MHz use at least 50 channels and hop at least every 0.4&nbsp;s.
<img src="../../viz/img/L16-who-ism.svg"
     alt="20 ms of a slow ISM-band hopper: one line on one channel for the whole 20 ms"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Interference on one channel takes only the hops that land there. A listener without the sequence hears short bursts scattered across the band.
:::

The three pictures show the same 20 ms, with the hop times to scale and the channels drawn in a made-up order. Interference on one channel, from a microwave oven, a Wi-Fi network, or a jammer, takes from a hopping link only the hops that land there, and a listener without the sequence hears only short bursts scattered across the band.

Bluetooth Classic hops among 79 channels 1 MHz apart at 2.4 GHz, in 625 µs slots, and its **adaptive frequency hopping** (AFH) drops channels that stay busy. SINCGARS, the Army's VHF-FM radio, hops among up to 2320 channels 25 kHz apart and takes its sequence from a security key and the time of day. Unlicensed hoppers at 915 MHz follow FCC Part 15.247: a pseudo-random sequence that uses every channel equally, at least 50 channels for a narrowband signal, and an average of no more than 0.4 s on any one channel within a 20 s period.
::::

::::{frame} Hop the Transmitter
:class: figure-first

:::{present}
<img src="../../viz/img/L16-grc-tx.png"
     alt="Part of the L16 transmitter flowgraph in GNU Radio Companion. Top row: a four-input Tagged Stream Mux, Unpack K Bits, Chunks to Symbols, Repeat by 128, and Frequency Mod. Bottom row: a Vector Source of hop frequencies, a Repeat of 30.72k, and a VCO. A Multiply combines the two rows"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The top row is Lesson 8's FSK transmitter, sending Lesson 8's packets.
:::
:::{step} A **Vector Source** lists the hop frequencies, and a **Repeat** holds each one for a hop.
:::
:::{step} The **VCO** turns each frequency into a tone. This row is the **hop synthesizer**.
:::
:::{step} The **Multiply** moves the FSK signal to the tone's frequency, a new one every hop.
:::

Open `L16-fhss-tx.grc`. The top row is Lesson 8's FSK transmitter, 1000 baud with a 1 kHz deviation, running at 128 kHz so the hops have room. Its **Tagged Stream Mux** now has four inputs: 2 guard bytes, the access code and header from the **Protocol Formatter**, the line `USAFA ECE 448`, and 2 more guard bytes. The figure leaves out the blocks that build those four inputs, the Throttle, the plots, and the variables, and it moves the blocks closer together.

The bottom row is the hop synthesizer. The Vector Source lists the hop frequencies, the Repeat holds each one for 30,720 samples, one hop, and the **VCO** with sensitivity $2\pi$ turns each value into a tone at that many hertz. The Multiply moves the FSK signal to that tone's frequency, which is the frequency shift of the GNU Radio wiki's Frequency Shifting tutorial, done once per hop.

*Follows: GNU Radio wiki, [Frequency Shifting](https://wiki.gnuradio.org/index.php?title=Frequency_Shifting).*
::::

::::{frame} Send One Packet per Hop
:class: figure-first

:::{present}
<img src="../../viz/img/L16-hop-frame.svg"
     alt="One hop of the L16 link to scale: 16 guard bits, a 64-bit access code, a 32-bit header, a 112-bit payload of USAFA ECE 448, and 16 more guard bits, 240 bits or 240 ms at 1000 baud"
     style="max-width: 1150px; max-height: 38vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The packet and the hop are the same length, so no packet is split across two channels.
:::
:::{step} The **guard bits** at each end carry no data.
:::
:::{step} A receiver that changes channel a few milliseconds early or late loses only guard bits.
:::

The packet and the hop are the same length, 240 bits, so no packet is ever split across two channels; Bluetooth does the same, one packet per hop. The payload is the 13 characters of `USAFA ECE 448` and a newline, 112 bits. The guard bits at each end, the pattern 01010101, carry no data. A receiver that changes channel a few milliseconds early or late loses only guard bits, and the Timing Error frame below shows how far that goes.
::::

::::{frame} A Key Sets the Order
:::{present}
<img src="../../viz/img/L16-tx-hops.png"
     alt="The L16 transmitter running: the label reads Hop sequence 7 2 0 6 4 1 3 5; the Transmitted band waterfall shows dashes stepping among eight channels from minus 35 to plus 35 kHz; the Hop frequency plot shows a staircase over 4 s that holds each frequency for 240 ms and repeats after eight steps"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Channel $k$, from 0 to 7, has its own frequency, 10&nbsp;kHz from the next.

$$f^{}_k = 10\text{ kHz} \times (k - 3.5)$$
:::
:::{step} A **key** seeds a random shuffle of the eight channels. This is the **hop sequence**.
:::
:::{step} Key 448 gives 7, 2, 0, 6, 4, 1, 3, 5. Channel 7 is at +35&nbsp;kHz, and channel 2 is at −15&nbsp;kHz.
:::
:::{step} After eight hops, one **cycle**, the sequence repeats.
:::
:::{takeaway}
The shuffle visits each channel once per cycle. A receiver with the same key makes the same list.
:::

Channel $k$, for $k = 0$ to 7, sits at

$$f^{}_k = 10\text{ kHz} \times (k - 3.5),$$

so channel 0 is at −35 kHz and channel 7 at +35 kHz, far enough apart that the 4 kHz-wide FSK signals do not overlap. Run `L16-fhss-tx.grc` and watch: the waterfall shows the dashes stepping around the band, and the time sink shows the hop frequency as a staircase. The variable `seq`, `np.random.default_rng(key).permutation(8)`, is the hop sequence, a shuffled list of the 8 channels set by the key. Key 448 gives 7, 2, 0, 6, 4, 1, 3, 5; drag the Hop key slider and the staircase changes order.

A shuffled list uses each channel exactly once per cycle of 8 hops, which meets Part 15's equal-use rule and makes sync simple, as we use when the receiver looks for hop 0. Real systems use far longer sequences; Bluetooth's takes about 23 hours to repeat. The waterfall's time axis is only approximate, because the GUI scrolls one row per display update; on it, an 8-hop cycle of 1.92 s spans about 1.5 s. Read times from the staircase instead.
::::

::::{frame} Each Hop Lasts 240 ms
:class: chain

:::{step} A hop of $n$ bits at $R^{}_s$ baud lasts $n/R^{}_s$ seconds.

$$\begin{aligned} T^{}_\text{hop} &= \frac{n}{R^{}_s} = \frac{240}{1000} \\ &= 240\text{ ms} \end{aligned}$$
:::
:::{step} At 128&nbsp;kHz, the Repeat block holds each frequency for this many samples.

$$128{,}000 \times 0.240 = 30{,}720$$
:::
:::{step} The hop rate is one over the hop time.

$$\frac{1}{0.240\text{ s}} = 4.17\text{ hops/s}$$
:::
:::{step} A cycle visits all $N$ channels.

$$\begin{aligned} T^{}_\text{cycle} &= N\ T^{}_\text{hop} \\ &= 8 \times 0.240 = 1.92\text{ s} \end{aligned}$$
:::
:::{takeaway}
Our link hops slowly so that the waterfall can show each hop. The blocks are the same at any hop rate.
:::

At $R^{}_s = 1000$ baud, a hop of $n = 240$ bits lasts 240 ms, and the 128 kHz flowgraph holds each hop frequency for 30,720 samples. That is 4.17 hops a second, and one cycle of 8 channels takes 1.92 s.

| | L16 link | Bluetooth Classic | SINCGARS |
| :-- | :-: | :-: | :-: |
| Channels | 8 | 79 | up to 2320 |
| Spacing | 10 kHz | 1 MHz | 25 kHz |
| Hop rate | 4.17 hops/s | up to 1600 hops/s | about 100 hops/s |
| Time on one hop | 240 ms | 625 µs | about 10 ms |

Our link hops slowly so that the waterfall can show each hop; the blocks and the synchronization problem are the same at any hop rate.
::::

::::{frame} FHSS Explorer
:class: viz-frame

:::{depth}
Each column is one hop. The filled cell is the transmitter's channel and the teal box the receiver's; a navy cell is a delivered hop and a gray one is lost. The purple band is the jammer. Start with 8 channels and 1 jammed channel: 1 hop in 8 is lost. Widen the jammer or reduce the channels and watch the delivered fraction fall with the share of hops that land on jammed channels. Set the receiver offset to +1: the box is always one step ahead, and nothing arrives. Then press the acquire button: the receiver waits on the sync channel, in teal on the axis, and locks when the transmitter arrives there. Move the jammer onto the sync channel, and the receiver never locks.
:::

:::{present}
<iframe src="../../viz/fhss-explorer.html"
        width="100%" height="485"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="FHSS explorer: a hop sequence on a grid of channel against hop, the receiver's channel on each hop, and a jammer, with the delivered fraction as the channels, the jammer, the receiver's offset, and the key change">
</iframe>
:::
::::

::::{frame} Hop the Receiver Too
:class: figure-first

:::{present}
<img src="../../viz/img/L16-grc-rx.png"
     alt="Part of the L16 receiver in GNU Radio Companion: a Virtual Source feeds Hop Sync, whose parameters include the sequence 7, 2, 0, 6, 4, 1, 3, 5; Hop Sync feeds a Low Pass Filter that decimates by 4 and then a Quadrature Demod; a dashed message line runs from the Text Sink back to Hop Sync; two Waterfall Sinks show the band before and after Hop Sync"
     style="max-width: 1150px; max-height: 40vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} **Hop Sync** has the same hop sequence. It undoes each hop, so the signal comes out at 0&nbsp;Hz.
:::
:::{step} The **Low Pass Filter** keeps ±2&nbsp;kHz and removes the other seven channels.
:::
:::{step} From the **Quadrature Demod** on, this is Lesson 8's FSK receiver.
:::
:::{step} The **Text Sink** tells Hop Sync each time a packet arrives. That is the dashed line.
:::

Open `L16-fhss-link.grc`. The top half is the transmitter you just ran, then a channel: a **Delay** for a path delay the receiver does not know, a **Noise Source**, and the jammer, a **Signal Source** at the center of one channel.

The receiver starts with Hop Sync, an Embedded Python Block. It multiplies the band by a tone at minus the current hop frequency, which **de-hops** it: every hop comes out at 0 Hz. The Low Pass Filter keeps ±2 kHz and decimates by 4, which removes the other seven channels, and from the Quadrature Demod on, the receiver is Lesson 8's. The Text Sink sends a message out its `pkt` port each time a packet arrives, and the dashed line back to Hop Sync carries it. The figure leaves out the blocks between the Quadrature Demod and the Text Sink, and it moves the rest closer together.

*Follows: GNU Radio wiki, [Embedded Python Block](https://wiki.gnuradio.org/index.php/Embedded_Python_Block) and [Message Passing](https://wiki.gnuradio.org/index.php/Message_Passing).*
::::

::::{frame} Undo Each Hop
:::{present}
<img src="../../viz/img/L16-link-clean.png"
     alt="The L16 link with no jammer: the Received band waterfall shows the hopping dashes; the After Hop Sync waterfall below it shows one steady vertical trace at 0 Hz; the Packets label reads 82 correct of 82 sent in 20 s (100%)"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} On hop $k$, the transmitter multiplies the FSK signal $x(t)$ by a tone at $f^{}_k$.

$$x(t)\ e^{j2\pi f^{}_k t}$$
:::
:::{step} Hop Sync multiplies by a tone at $-f^{}_k$.

$$x(t)\ e^{j2\pi f^{}_k t}\ e^{-j2\pi f^{}_k t}$$
:::
:::{step} The two tones cancel, so the signal is back at 0&nbsp;Hz on every hop.

$$= x(t)$$
:::
:::{takeaway}
The dashes line up into one steady trace, and with no jammer every packet arrives.
:::

Run it with the sliders at their defaults. The Receiver label reads "locked" within a fraction of a second, and the After Hop Sync waterfall shows one steady trace at 0 Hz: the transmitter multiplied by $e^{j2\pi f^{}_k t}$ on hop $k$, Hop Sync multiplies by $e^{-j2\pi f^{}_k t}$, and the two cancel. Every packet arrives.

Now drag the Noise amplitude slider up and watch the Packets label: at 1 every packet arrives, at 2 a few are lost, and at 2.5 about a third are. After the Low Pass Filter the receiver sees what Lesson 8's receiver saw, so noise affects it the same way. FSK suits a hopper because the Quadrature Demod needs no carrier phase, so a phase jump at a hop boundary does no harm.
::::

::::{frame} Wait for Hop 0
:class: figure-first

:::{present}
<img src="../../viz/img/L16-acquire.svg"
     alt="Fourteen hops on a grid of channel against hop: the transmitter's channels, filled, step through the sequence; the receiver, a dashed teal box, stays on channel 7 for five hops; when the transmitter arrives on channel 7 for hop 0, the box becomes solid and follows the transmitter on every hop after that"
     style="max-width: 1150px; max-height: 40vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The receiver knows the order, but not which hop the transmitter is on.
:::
:::{step} It parks on the <span class="q2">**sync channel**</span>, the channel of hop 0, and measures the power there.
:::
:::{step} The power jumps when hop 0 arrives. The receiver locks, and hops from then on.
:::
:::{step} The wait is at most one cycle, 1.92&nbsp;s.
:::

That lock at startup is Hop Sync finding the hops. A receiver with the key still does not know which hop the transmitter is on or when it began, because the path delay is unknown, and on a radio so is the USB latency. We use **sync on a known hop**: Hop Sync parks on the sync channel, `seq[0]`, channel 7 for key 448. The sequence visits each channel once per cycle, so the transmitter appears there only on hop 0. When the power on channel 7 jumps to four times its recent average, hop 0 has begun; Hop Sync takes that instant as its hop boundary and hops from then on. It waits at most one cycle, 1.92 s.

After that, Hop Sync hops on its own count of samples; the packets only stop it from parking again. That leaves two weak points. A jammer on the sync channel keeps a receiver from locking, as the Jammer Sweep frame describes. And the timing never follows clock drift: harmless on one Pluto, whose transmitter and receiver share a clock, but between two radios a few parts per million apart, the hop boundaries would slowly drift out of the guard time. A start-of-hop marker alone would give timing but not the hop number, and time of day, which SINCGARS uses, needs a shared clock.
::::

::::{frame} Lose Sync and Find It Again
:::{present}
<img src="../../viz/img/L16-link-resync.png"
     alt="The L16 link after the Path delay slider moved from 100 to 400 ms: the After Hop Sync waterfall shows the steady trace at 0 Hz, then a stretch where the signal appears at scattered frequencies, then the steady trace again; the labels read Receiver locked and Packets 25 correct of 41 sent in 10 s (61%)"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We move the Path delay slider from 100 to 400&nbsp;ms, so every hop arrives 300&nbsp;ms later.
:::
:::{step} The receiver is now more than a hop early. The trace breaks up, and packets stop.
:::
:::{step} After about 10 hops with no packet, Hop Sync parks on the sync channel again.
:::
:::{step} Hop 0 comes around, and the trace returns to 0&nbsp;Hz.
:::
:::{takeaway}
The receiver needs no help to recover. Here it lost 16 packets, about 4&nbsp;s of the link.
:::

While the link runs, drag the Path delay slider from 100 to 400 ms, as if the buffering between two radios had changed. Watch the After Hop Sync waterfall: the steady trace breaks up into scattered dashes, because the receiver's hop boundaries are now 300 ms, more than a hop, off. The Receiver label goes back to "searching" after more than 9 hops with no packet, and when hop 0 next reaches the sync channel it locks again and the trace returns. In the figure the Packets label shows 25 of 41 packets since the slider moved: the receiver lost 16 hops, about 4 s. Your count depends on where in the cycle you move the slider.
::::

::::{frame} One Hop Off Gets Nothing
:::{present}
<img src="../../viz/img/L16-link-offset.png"
     alt="The L16 link with the Receiver hop offset at plus 1: the After Hop Sync waterfall shows dashes scattered across the band and none at 0 Hz; the labels read Receiver locked and Packets 0 correct of 101 sent in 24 s (0%)"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We set the Receiver hop offset to +1, so the receiver is always one hop ahead.
:::
:::{step} It tunes to the next channel while the transmitter is still on this one.
:::
:::{step} The signal lands somewhere new every hop, and never at 0&nbsp;Hz, where the filter is.
:::
:::{takeaway}
Not one packet in 101 arrives. Both ends need the same sequence and the same place in it.
:::

Set the Receiver hop offset slider to +1. Hop Sync now tunes to `seq[k+1]` while the transmitter is on `seq[k]`. Watch the After Hop Sync waterfall: the steady trace is gone, and the signal lands at the difference between two channels, a different place every hop, never inside the Low Pass Filter. The Packets label stays at 0, because consecutive entries of a shuffled list are never the same channel. Try −1 and +2: still nothing.

Hop Sync keeps parking and relocking, but it applies the offset after every lock, so it never recovers. A receiver with the right timing on the wrong hop receives nothing, while a fixed receiver parked on any one channel would still catch 1 packet in 8.
::::

::::{frame} Timing Error
:class: read-only

The Receiver timing error slider shifts every hop boundary of the receiver by a fixed time after it locks; a positive error means the receiver changes channel late. We measured the link headless, without the Throttle, at noise amplitude 1: three runs of 120 hops at each setting.

| Timing error | Delivered | What the receiver misses |
| :-: | :-: | :-- |
| −24 ms | 0% | the trailing guard and the whole newline |
| −20 ms | 5% | the trailing guard and 4 bits of the newline |
| −17 ms | 45% | the trailing guard and the first bit of the newline |
| −16 to +18 ms | 100% | only guard bits |
| +20 ms | 68% | the leading guard and 4 bits of the access code |
| +24 ms | 16% | the leading guard and 8 bits of the access code |

The window runs from −16 to +18 ms, about the 16 ms of guard at each end, a little further on the late side because the access-code search accepts up to 2 wrong bits. More guard bits widen the window but leave less of each hop for data.
::::

::::{frame} Jam One Channel
:class: compare

:::{step} On most hops, Hop Sync moves the <span class="q1">jammer</span> away from 0&nbsp;Hz, and the filter removes it.
<img src="../../viz/img/L16-jam-miss.svg"
     alt="The spectrum after Hop Sync on a hop to channel 2: the signal is inside the filter at 0 Hz, and the jammer, in purple, is far to the right, outside the filter"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} On the hop to channel 4, the <span class="q1">jammer</span> lands on the signal, and the packet is lost.
<img src="../../viz/img/L16-jam-hit.svg"
     alt="The spectrum after Hop Sync on a hop to channel 4: the jammer, in purple and taller than the signal, is at 0 Hz inside the filter"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} That is 1 hop in 8. The other 7 packets arrive.
<img src="../../viz/img/L16-jam-cycle.svg"
     alt="One cycle of 8 hops, channel against hop: the hop on channel 4 sits on the jammer's purple band, and the other seven are clear of it"
     style="max-width: 320px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
A stronger jammer takes no more packets, because it is still on only one channel. To take every hop, it must cover all eight.
:::

Set the Jammer amplitude to 3, three times the signal's amplitude, on channel 4. Watch the After Hop Sync waterfall: Hop Sync shifts the jammer along with the band, so it lands somewhere new every hop, usually outside the Low Pass Filter. On the hop to channel 2, for example, Hop Sync shifts the band up by 15 kHz, and the jammer moves from +5 to +20 kHz. Only on the hop to channel 4 does it land at 0 Hz and capture the Quadrature Demod. Watch the Packets label settle near 88%, 7 hops in 8.

Now drag the amplitude up to 10. The Packets label hardly moves: once the jammer takes the hops on its own channel, more power takes no more. Then set the amplitude to 0.5, and every packet arrives again.
::::

::::{frame} Jammer Sweep
:class: read-only

We measured the link headless at noise amplitude 1, with two noise seeds at each setting: 320 hops when hopping over 8 channels, and 160 when the transmitter and receiver stay on one channel with the jammer on it.

| Jammer amplitude | One fixed channel | Hopping, 8 channels |
| :-: | :-: | :-: |
| 0.5 | 100% | 100% |
| 1 | 0% | 88% |
| 3 | 0% | 88% |
| 10 | 0% | 88% |

A jammer as strong as the signal stops a fixed-channel link completely, while the hopping link still delivers 7 packets in 8. To take every hop, the jammer has to cover all 8 channels with the same strength on each. Spreading one tone's power over 8 channels did nothing: eight weaker tones, of amplitude 0.354, whose powers add up to one tone of amplitude 1, blocked no packets. Eight tones of amplitude 1 took every hop.

The sync channel is the weak point. With the jammer on channel 7 from the start, Hop Sync never saw the power jump and never locked. Turned on after the receiver locked, the same jammer took only its 1 hop in 8, but a receiver that later lost lock would park on the jammed channel and never lock again. A real system protects acquisition too; Assignment 16B asks how.
::::

::::{frame} Hop with a PlutoSDR
:class: figure-first

:::{present}
<img src="../../viz/img/L16-grc-radio.png"
     alt="Two parts of the L16 PlutoSDR flowgraph in GNU Radio Companion. Transmit: a Rational Resampler up by 8, and a PlutoSDR Sink at 915 MHz and 1.024 MS/s. Receive: a PlutoSDR Source at 915 MHz, a Rational Resampler down by 8, an AGC3, and Hop Sync"
     style="max-width: 1150px; max-height: 34vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Assignment 16B sends this link from the Pluto's TX port to its RX port, by cable.
:::
:::{step} Rational Resamplers take the 128&nbsp;kHz stream up to 1.024&nbsp;MS/s and back down.
:::
:::{step} An **AGC** holds the received level steady, and Hop Sync finds the radio's delay.
:::
:::{step} All eight channels fit inside the Pluto's sample rate, so the radio never retunes.
:::

Assignment 16B moves this link onto a PlutoSDR at 915 MHz. The transmit half ends at a PlutoSDR Sink instead of the channel, with a jammer tone added in software before it, and the receive half starts at a PlutoSDR Source, with the same Hop Sync and FSK receiver. As in L10 and L12, a Rational Resampler raises the 128 kHz stream by 8, to 1.024 MS/s, on the way out and lowers it on the way in, and an **AGC** holds the received level steady. The radio adds a delay of its own between the TX and RX ports, which Hop Sync finds the same way it finds the simulated path delay.

All eight channels lie within ±40 kHz, inside the 1.024 MS/s the Pluto samples, so the hopping happens in software and the Pluto's own synthesizer never changes frequency. A hopper whose channels span more than its sample rate, such as SINCGARS over 58 MHz, retunes its synthesizer at every hop, and the time the synthesizer takes to settle limits its hop rate.

In class we transmit only into a cable, into a shielded enclosure, or at very low power in an ISM band, and only when the lesson says to. Nothing in this lesson transmits; Assignment 16B transmits from the Pluto's TX port through a cable into its own RX port. We have run the PlutoSDR flowgraph only in simulation, with a model of the cable in place of the radio, so Assignment 16B is its first run on hardware. The figure shows the blocks around the PlutoSDR Sink and Source and leaves out the rest.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L16-fhss-tx.grc" download>L16-fhss-tx.grc</a>: the hopping FSK transmitter, with a slider for the hop key, a waterfall, and the hop frequency over time. No hardware needed.
- <a class="doc-link" href="../../grc/L16-fhss-link.grc" download>L16-fhss-link.grc</a>: the whole link, with sliders for the noise, the jammer, the path delay, and the receiver's hop offset and timing error, waterfalls before and after Hop Sync, and the received text. No hardware needed.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L16-fhss-link.grc` from the radioconda prompt. Hop Sync and the Text Sink are Embedded Python Blocks, saved inside the `.grc` file; double-click one and choose Open in Editor to read its code. The number of channels, `nch`, the guard bytes, `guard`, and the receiver's key, `rx_key`, are variables you can edit on the canvas. The Assignment 16B page has the PlutoSDR version of the link.

The GNU Radio wiki has no frequency-hopping tutorial, so this lesson follows the tutorials whose blocks it uses:
- <a href="https://wiki.gnuradio.org/index.php?title=Frequency_Shifting" target="_blank" rel="noopener">Frequency Shifting</a>, for the hop synthesizer and de-hopper: multiply by a complex tone.
- <a href="https://wiki.gnuradio.org/index.php?title=Simulation_example:_FSK" target="_blank" rel="noopener">Simulation example: FSK</a> and <a href="https://wiki.gnuradio.org/index.php/Packet_Communications" target="_blank" rel="noopener">Packet Communications</a>, for Lesson 8's modem and packets.
- <a href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>, <a href="https://wiki.gnuradio.org/index.php/Message_Passing" target="_blank" rel="noopener">Message Passing</a>, and <a href="https://wiki.gnuradio.org/index.php/Stream_Tags" target="_blank" rel="noopener">Stream Tags</a>, for Hop Sync, the Text Sink's `pkt` messages, and the `packet_len` tags.
::::

::::{frame} Summary
:class: read-only

A hopper sends each packet on a new channel in a keyed order. A receiver with the key and hop timing de-hops it. A narrowband jammer takes only its own channel's hops, and a receiver one hop off gets nothing.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| FHSS | each packet on a new channel, in a keyed order | 8 channels, 10 kHz apart |
| Hop | one packet: guard, access code, header, payload, guard | 240 bits, 240 ms |
| Hop synthesizer | Vector Source, Repeat, VCO, Multiply | 30,720 samples a hop |
| Hop sequence | a permutation of the channels, set by the key | 7 2 0 6 4 1 3 5 for key 448 |
| De-hopping | multiply by the conjugate hop tone | signal back at 0 Hz |
| Sync on a known hop | park on `seq[0]`, lock when the power jumps | at most one cycle, 1.92 s |
| Sync error | off by one hop | 0 packets |
| Timing error | absorbed by the guard bits | −16 to +18 ms |
| Narrowband jammer | takes the hops on its channel | 1 hop in 8 lost |
::::

::::{frame} Preparing for Assignment 16B
:class: read-only doc-links

Part 1 of the Assignment 16B packet, the Prep, prepares you for Assignment 16B. Do it before class and bring it to class.

- <a class="doc-link" href="../../labs/ECE448_Lab_L16_FHSS_blank.pdf" target="_blank" rel="noopener">Assignment 16B packet (PDF)</a>
::::

::::{frame} Assignment 16A: Dodge the Jammer
:::{present}
<img src="../../viz/img/L16-jammed-sequence.svg"
     alt="One cycle of the hop sequence, channel against hop: seven hops are filled, a purple band marks a jammer on channel 2, and the hop on that channel is an empty box with a question mark"
     style="max-width: 560px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Park the <span class="q1">jammer</span> on one channel of <a href="../../grc/L16-fhss-link.grc" download>L16-fhss-link.grc</a>, and count the packets you lose.
:::
:::{step} Write a new hop sequence that never uses that channel.
:::
:::{step} Change the transmitter first and watch the Packets label. Then change the receiver to match.
:::
:::{step} Make the receiver lose sync, and check that it finds hop&nbsp;0 again.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your link.
:::

Bluetooth drops channels that stay busy, and today's link doesn't. This assignment changes the hop sequence so that the jammer hits nothing. It takes two edited variables and no new blocks, and it needs only your laptop.

1. **Open the flowgraph.** Open `L16-fhss-link.grc` and use File, Save As to make your own copy. Run it with the sliders at their defaults until the Packets label shows that nearly every packet arrives, then stop it.
2. **Jam a channel.** Choose a channel from 0 to 6. Leave out channel 7, because it is the sync channel for key 448. Double-click the QT GUI Range `jam_ch` and set its Default Value to your channel, and set the Default Value of `jam_amp` to 3. Run it for 30 s. The Packets label should settle a little under 88%, about 7 packets in 8. Then stop it.
3. **Write a new sequence.** The variable `seq` holds the order of the channels, and `hop_f` turns it into the frequencies for the Vector Source. For key 448 it is `[7, 2, 0, 6, 4, 1, 3, 5]`. Decide what your sequence does on the hop that used your jammed channel. Your sequence must never visit that channel, and it must still visit each of the other seven. Don't use the same channel twice in a row, because the receiver can get stuck there after it loses sync. Set the value of `seq` to your new list. A real radio cannot read the jammer's slider, so don't use `jam_ch` in it.
4. **Run it with only the transmitter changed.** The receiver's list is a separate variable, `rx_seq`, which goes to Hop Sync, and it still holds the old order. Run it for 30 s and write down what the Packets label says. You need it for the second question. Then stop it.
5. **Change the receiver.** Set `rx_seq` so that the receiver hops with the transmitter, and run it again. The count of correct packets should now keep up with the count sent. It stays a few behind, because the first packets are sent before the receiver locks, but it should not fall further behind.
6. **Make it lose sync.** Move the Path delay slider to 400 ms and wait. The receiver loses some packets, parks, and locks again, as it did in class, which can take 10 s. After that, the correct count should rise as fast as the count sent. Try 600 and 800 ms too. If the receiver locks but most packets are still lost, read "Wait for Hop 0" again and check your sequence against it. Then save the flowgraph.

Leave the other blocks and variables as they are. The autograder finds `seq`, `rx_seq`, `jam_ch`, `jam_amp`, `delay_ms`, and the blocks `hop_sync` and `text_sink` by name.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file. An autograder compiles it, runs it with your jammer on, makes the receiver lose sync, and tells you how many packets arrived. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - You knew which channel was jammed, because you put the jammer there. A real receiver has to find out. What could your receiver count, hop by hop, to find the jammed channel? Name something other than a jammer that also makes packets go missing, and say how you would tell the two apart from that count.
   - In step 4 only the transmitter changed. Say what the Packets label showed, and use the two sequences to explain it. Now suppose the transmitter has to send its new sequence to the receiver over this same link, while the jammer is on. Describe how you would make the change so the two ends stay together, and say what your link does if the receiver never hears the news.

**Generative AI: Level 3** (syllabus, Generative AI). Change the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 16B builds a hopper and a de-hopper, measures jamming and sync, and runs the link on a PlutoSDR.
- Lesson 17 takes an unknown signal from spectrum to bits.
:::

Assignment 16B is the hands-on version of this lesson. You build a hop synthesizer and a de-hopper from standard blocks on an empty canvas, measure how many packets get through as the jammer, the number of channels, and the receiver's timing change, and then send the hopping link through a PlutoSDR and a cable.

Lesson 17 turns to RF reverse engineering: capturing an unknown signal and working out its modulation, its symbol rate, and its bits. A hopper is one of the harder signals to reverse engineer, because a receiver parked on one channel sees only one hop in $N$.
::::
