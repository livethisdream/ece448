---
frame_view: true
---

# L10 - ASCII over PAM

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">ASCII over PAM</h1>

<div class="title-rule"></div>

Today we send a line of text over Lesson 9's PAM link and turn the received samples back into text.

Module 4: Digital Modulation · Lesson 10

<div class="title-hero"><img src="../../viz/img/L10-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '4'; counter-reset: lo 3">
  <li>I can implement a PAM link that transmits and receives ASCII text end-to-end.</li>
</ol>
::::

::::{frame} Send a Line of Text over PAM
:class: figure-first

:::{present}
<img src="../../viz/img/L10-link-plots.png"
     alt="The plots and labels of the L10 link flowgraph at noise amplitude 0.3, a 500 ppm clock error, and the matched filter on: the receive-filter eye is open, the Symbol Sync output sits in two tight bands at plus and minus 1, and the labels read Received: USAFA ECE 448: ASCII over PAM., and 237 correct of 237 received in 21 s"
     style="max-width: 1000px; max-height: 40vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Lesson 9's receiver ends with one sample per symbol, near $+1$ or $-1$, on the right-hand plot.
:::
:::{step} Today's transmitter turns text into bytes, bytes into bits, and bits into packets.
:::
:::{step} Today's receiver turns each sample into a bit, finds the start of each packet, and prints the text.
:::
:::{takeaway}
`L10-pam-link.grc` holds the whole link. At this noise setting every line arrives.
:::

Lesson 9 built everything between the symbols and the samples. This lesson adds the two ends, in the order of the 2025 reading, Mathys's "Motivating Undergraduate Communication Theory Using GNU Radio", linked under Downloads: text to bits, in packets that replace the reading's hand-set delay; bits to a waveform; the receiver; the waveform through noise; and the matched filter that cleans it up. At the transmitter, text becomes bytes, bytes become bits, and the bits go out in **packets**. At the receiver, a slicer turns each sample back into a bit, and the receiver searches the bits for the start of each packet before it turns them back into text.

The whole window of `L10-pam-link.grc` has two sliders and a switch above those plots, and we use all three today:

<img src="../../viz/img/L10-link-clean.png"
     alt="The whole window of L10-pam-link.grc: sliders for Noise amplitude, at 0.3, and Clock error (ppm), at 500; a Matched filter switch, on; the receive-filter eye and the Symbol Sync output; and the Received and Lines labels"
     style="max-width: 620px; width: 100%; display: block; margin: 1rem 0;">
::::

::::{frame} Text to Bits
:class: figure-first

:::{present}
<img src="../../viz/img/L10-ascii-bits.svg"
     alt="The characters U, S, and A as ASCII bytes 0x55, 0x53, and 0x41, then as their 24 bits, most significant bit first, then as 2-PAM levels: plus 1 for each 1 and minus 1 for each 0"
     style="max-width: 1000px; max-height: 39vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **ASCII** gives each character one byte. 'U' is 0x55.
:::
:::{step} **Unpack K Bits** splits each byte into 8 bits, most significant bit first.
:::
:::{step} **Chunks to Symbols** maps each 1 to $+1$ and each 0 to $-1$, as in Lesson 9.
:::
:::{takeaway}
Our line is 30 characters and a newline: 31 bytes, or 248 bits.
:::

**ASCII** assigns each letter, digit, and punctuation mark a number from 0 to 127, and a computer stores each one in a byte. The figure starts with 'U', which is 0x55, or 01010101 in binary. In GNU Radio, the Python expression `list(msg.encode()) + [10]` in a **Vector Source** turns the message into its bytes and adds a newline, byte 10, to mark the end of the line.

**Unpack K Bits** with K = 8 splits each byte into 8 bits, most significant bit (MSB) first, and **Chunks to Symbols** maps each bit to a level, 0 to $-1$ and 1 to $+1$, as in Lesson 9. The same text goes out as 4-PAM with Unpack K Bits at K = 2 and a four-level table, two bits per symbol. Our message, `USAFA ECE 448: ASCII over PAM.`, is 30 characters, so with the newline it is 31 bytes, or 248 bits. At 4 kbaud that is 62 ms of signal.
::::

::::{frame} One Bit Late Ruins the Text
:class: compare

:::{step} Grouped from the first bit, the bytes are 'U', 'S', 'A'.
<img src="../../viz/img/L10-slip-right.svg"
     alt="The bits of U, S, A grouped into bytes starting at the first bit: 0x55, 0x53, 0x41, which read USA">
:::
:::{step} Grouped from one bit later, the same bits give three bytes that are not ASCII characters.
<img src="../../viz/img/L10-slip-late.svg"
     alt="The same bits grouped into bytes starting one bit late: 0xAA, 0xA6, and 0x82, none of which is an ASCII character">
:::
:::{takeaway}
Nothing in the bits marks where a byte starts, so the transmitter sends a pattern the receiver knows ahead of the text.
:::

The receiver's slicer outputs one bit per symbol, but nothing in the bit stream marks where a byte begins. A receiver that starts listening in the middle of the message, or whose timing slips and drops or repeats a bit, has to guess. The figures show what a wrong guess does. Grouped from the first bit, the 24 bits read "USA"; grouped from one bit later, they read 0xAA, 0xA6, and 0x82, which are not ASCII characters. The last of those bytes borrows its final bit from the next character.

The same problem appears with any serial data, and the solution is also the same: the transmitter sends a known pattern before the data, and the receiver looks for that pattern. When it finds the pattern, it knows exactly where the first byte of the data starts.
::::

::::{frame} An Access Code Starts a Packet
:class: figure-first

:::{present}
<img src="../../viz/img/L10-packet.svg"
     alt="One packet to scale: a 64-bit access code taking 16 ms, a 32-bit header taking 8 ms, and a 248-bit payload of 31 bytes of text taking 62 ms"
     style="max-width: 1000px; max-height: 26vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The <span class="q1">access code</span> is a fixed pattern of 64 bits that the receiver knows in advance.
:::
:::{step} The <span class="q2">header</span> holds the text's length in bytes, 31, as a 16-bit number sent twice.
:::
:::{step} Each byte of text is 8 bits, so the packet's length in bits is
$$\begin{aligned} & 64 + 32 + 8(31) \\ & = 344 \end{aligned}$$
:::
:::{step} At 4 kbaud, one bit per symbol, that takes
$$\tfrac{344}{4000} = 86\ \text{ms}$$
:::
:::{takeaway}
Of the 344 bits, 248 are text, which is 72%. A longer line spreads the same 96 extra bits over more text.
:::

We send each line of text as a **packet**, the same format the L8 link used. A packet starts with a 64-bit **access code**, a fixed pattern the receiver knows in advance. Then comes a 32-bit **header** that holds the payload length in bytes as a 16-bit number, sent twice so the receiver can check it. The **payload**, the line of text, comes last.

The header and access code add 96 bits to our 248, so one packet is 344 bits and takes 86 ms at 4 kbaud. The link sends 11.6 packets a second, and 72% of the bits it sends are text. A longer line spreads the same 96 bits over more text, and a 200-byte payload raises that share to 94%.
::::

::::{frame} Build the Packet
:class: figure-first

:::{present}
<img src="../../viz/img/L10-grc-tx.png"
     alt="The L10 transmitter in GNU Radio Companion: a Vector Source feeds Stream to Tagged Stream, which feeds the Protocol Formatter and the Tagged Stream Mux; the mux feeds Unpack K Bits and Chunks to Symbols; then a Throttle, an Interpolating FIR Filter with tx_taps, and a QT GUI Time Sink"
     style="max-width: 1200px; max-height: 40vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Stream to Tagged Stream** cuts the repeating message into lines and tags each one with its length.
:::
:::{step} **Protocol Formatter** writes the access code and header. **Tagged Stream Mux** puts them in front of the line.
:::
:::{step} From Unpack K Bits on, this is Lesson 9's transmitter, with RRC pulses.
:::

The packet blocks work on **tagged streams**: each run of bytes that belongs together carries a tag named `packet_len` at its first byte, holding its length. **Stream to Tagged Stream** cuts the repeating message into 31-byte lines and tags each one. The **Protocol Formatter** reads each line's length and writes the 12-byte access code and header for it, using the format object `digital.header_format_default(digital.packet_utils.default_access_code, 0)` stored in the variable `hdr`. The **Tagged Stream Mux** sends the header, then the line.

From Unpack K Bits on, the transmitter is Lesson 9's: 2-PAM levels, a Throttle at the 4 kbaud symbol rate, and an Interpolating FIR Filter with the same RRC taps, $\alpha = 0.35$, `sps` = 8, and 32 kHz sampling. The picture leaves out a second branch of `L10-pam-tx.grc`, which holds each bit for 8 samples, the rectangular pulse of Lesson 9, so the time sink can show the rectangular and the RRC waveform of the same bits together. Lesson 9's spectra of the two pulses show why the link sends the RRC one.
::::

::::{frame} Read One Packet
:::{present}
<img src="../../viz/img/L10-tx-packet.png"
     alt="The L10 transmitter's time sink, triggered on the packet_len tag, shows the first 28 ms of one packet, the held bits in red and the RRC-shaped signal in blue; the access code's pattern fills the first 16 ms, the header holds at minus 1 from about 15.5 to 18.75 ms, rises for 5 bits, holds low again from 20 to 22.75 ms, rises for 5 bits, and the payload begins at 24 ms with 0 1 0 1 0 1 0 1"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The first 16 ms are the access code, 64 bits of 0.25 ms each.
:::
:::{step} From 16 to 24 ms the header says 31 twice. In 16 bits, 31 is eleven 0s, then five 1s.
:::
:::{step} At 24 ms the text starts with 'U', which alternates 0 and 1.
:::
:::{takeaway}
Run `L10-pam-tx.grc` to see it. The blue RRC signal overshoots the red bits, and the receiver's matched filter fixes that.
:::

The time sink triggers on the `packet_len` tag, so every sweep starts at the first bit of a packet and shows its first 112 bits, 28 ms. The first 64 bits are the access code, `10101100 11011101 ...`. The header follows at 16 ms: 31 is `0000000000011111` in 16 bits, so the signal sits at $-1$ for 11 bits and at $+1$ for 5, and then repeats. The payload starts at 24 ms with 'U', 01010101, and 'S', 01010011.

The blue RRC signal sits near $\pm 1$ in the middle of each bit but misses it by as much as 0.4, because one RRC filter alone leaves some ISI, as Lesson 9's transmit eye showed. The receiver's matched filter removes that ISI at the sampling instants.
::::

::::{frame} Packet Timing
:class: read-only

At $R_s = 4$ kbaud with one bit per symbol, each bit lasts 0.25 ms. For a payload of $N$ bytes, a packet holds

$$n = 64 + 32 + 8N \text{ bits}$$

and lasts $n/R_s$. Our line has $N = 31$:

$$\begin{aligned}
n &= 64 + 32 + 8 \times 31 \\
  &= 344 \text{ bits}, \\
T &= \frac{344}{4000\text{ baud}} = 86 \text{ ms}.
\end{aligned}$$

| Payload | Bits per packet | Packet time | Packets per second | Text share |
| :-- | :-: | :-: | :-: | :-: |
| 1 byte (just a newline) | 104 | 26 ms | 38.5 | 8% |
| 31 bytes (our line) | 344 | 86 ms | 11.6 | 72% |
| 200 bytes | 1696 | 424 ms | 2.36 | 94% |

The share of text grows with the payload, but a longer packet also has more bits that can go wrong, and the line counts as correct only if every bit is right. A longer line therefore starts to break at a lower noise setting than a short one.
::::

::::{frame} The PAM Text Receiver
:class: figure-first

:::{present}
<img src="../../viz/img/L10-grc-rx.png"
     alt="The channel and receiver of the L10 link flowgraph in GNU Radio Companion. Top row: the transmitter's Interpolating FIR Filter, a Fractional Resampler for the clock error, and an Add with a Noise Source. Bottom row: a Decimating FIR Filter as the matched filter, Symbol Sync, Binary Slicer, Correlate Access Code - Tag Stream, Repack Bits, and a Text Sink"
     style="max-width: 1200px; max-height: 43vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The top row is Lesson 9's channel: a clock error and noise.
:::
:::{step} The matched filter and Symbol Sync are Lesson 9's receiver, one sample out per symbol.
:::
:::{step} The slicer turns each sample into a bit, as in Lesson 8. The next block finds the packet.
:::
:::{step} **Repack Bits** collects 8 bits into each byte, and the Text Sink shows the line.
:::

The channel is Lesson 9's: a **Fractional Resampler** with ratio $1 + \text{ppm} \times 10^{-6}$ models the receiver's clock error, and a **Noise Source** adds Gaussian noise of a chosen amplitude. The receiver starts with Lesson 9's matched filter, `rx_taps` in a Decimating FIR Filter, and Lesson 9's **Symbol Sync**: Gardner detector, `sps` = 8, loop bandwidth 0.045, one sample out per symbol.

The rest comes from the L8 link. The **Binary Slicer** outputs a 1 for a sample above zero and a 0 below, the decision threshold of Lesson 9's Part 1. **Correlate Access Code - Tag Stream** finds each packet and passes on its payload bits. **Repack Bits** collects 8 bits at a time, MSB first, back into bytes, and the **Text Sink**, an Embedded Python Block from Lesson 8, displays each line and counts the correct ones.
::::

::::{frame} Search for the Access Code
:::{present}
<img src="../../viz/img/L10-search.svg"
     alt="How many of 64 bits match the access code at each start position, over the bits of the class packets with no noise: the count stays between about 23 and 42 everywhere except at the packet's first bit, where it jumps to 64, above the dashed line at 62"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The block compares the last 64 bits it received with the access code, once for every new bit.
:::
:::{step} Most of the time about 32 of them match by chance.
:::
:::{step} When 62 or more match, <span class="q1">a packet starts here</span>. The code gets through with one or two wrong bits.
:::
:::{step} The block reads the length from the header and passes on that many bytes.
:::
:::{takeaway}
Now every byte starts at the right bit. If the header's two lengths disagree, the block drops the packet.
:::

**Correlate Access Code - Tag Stream** keeps the last 64 bits it has received and compares them with the access code after every new bit. While it is searching, the 64 bits are mostly unrelated to the code, and about 32 of them match by chance. When the real access code arrives, all 64 match, less any bit errors. The block declares a packet when no more than 2 bits differ, its **threshold**, so a packet still gets through with one or two errors in its access code.

The block then reads the next 32 bits as the header. If the two copies of the length agree, it passes that many bytes, as $8N$ bits for a payload of $N$ bytes, to Repack Bits, with a `packet_len` tag at the first one, and goes back to searching. If they disagree, it drops the packet. Random bits almost never come within 2 bits of a 64-bit code, so a threshold of 2 lets damaged packets through without letting noise start false ones.
::::

::::{frame} PAM Packet Explorer
:class: viz-frame

:::{depth}
The explorer's SNR slider is in dB, so higher means less noise, the opposite direction to the flowgraph's noise amplitude. The left panel shows the slicer input for one packet and the 40 bits before it, one dot per bit, purple for the access code, teal for the header, and navy for the payload; a ring with a cross in it marks a wrong decision. The right panel shows how many of the 64 access-code bits match at each start position, with the threshold of 62 dashed. Start at 12 dB: the search finds the packet at bit 40 and the text arrives. Lower the SNR until crossed rings appear and the wrong-characters count climbs, then press "new noise" to draw again; keep lowering it until the search no longer finds the packet at all. Switch to "inverted": every bit flips, the match count drops to zero at the packet, and nothing arrives. Switch to "read LSB first": the packet arrives, but the text is unreadable.
:::

:::{present}
<iframe src="../../viz/pam-packet.html"
        width="100%" height="450"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="PAM packet explorer: one packet of text as noisy slicer samples, the access-code search across the bit stream, the bit errors, and the decoded text, as the SNR, the polarity, and the receiver's bit order change">
</iframe>
:::
::::

::::{frame} The Matched Filter Saves Text
:class: compare

:::{step} Noise at 0.4, matched filter off: the eye is a tangle, the symbols scatter, and fewer than half the received lines are correct.
<img src="../../viz/img/L10-link-mf-off.png"
     alt="The L10 link at noise amplitude 0.4 with the matched filter off: the receive-filter eye is a tangle of jagged traces with almost no opening, the Symbol Sync output is scattered between minus 2 and plus 2 with several samples near zero, and the labels read USAFA UCE 44x: ASCII over PAM. and 123 correct of 282 received in 29 s">
:::
:::{step} The same noise, matched filter on: the eye opens, the symbols pull back to $\pm 1$, and every line is correct.
<img src="../../viz/img/L10-link-mf-on.png"
     alt="The same link and the same noise with the matched filter on: the eye is open, the Symbol Sync output sits in two bands at plus and minus 1, and the labels read USAFA ECE 448: ASCII over PAM. and 237 correct of 237 received in 21 s">
:::
:::{takeaway}
The signal fills a few kilohertz of the 32 kHz span. The filter keeps that band and removes the rest of the noise.
:::

The flowgraph's **Matched filter** switch, set to off, replaces the receive RRC with a filter that passes every sample unchanged, so Symbol Sync and the slicer see the raw received signal, the way the first receiver in the reading sampled it. Set the noise to 0.4 and watch. The eye display is a tangle, the Symbol Sync output, which is the 2-PAM constellation drawn against time, scatters toward zero, and characters go wrong: a sample on the wrong side of zero is a wrong bit, and in the first screenshot 'E' became 'U' and '8' became 'x', one wrong bit in each.

Watch the Lines label too. The correct count falls behind the received count, and the received count grows more slowly than the link sends, because a line that loses a bit in the access code or the header may never reach the receiver as a line at all.

Switch the matched filter back on at 0.4, and the eye opens, the symbols pull back into two bands at $\pm 1$, and every line arrives: at 0.4 the filter turns a link that loses most lines into one that loses none. The signal sits in a few kilohertz of the 32 kHz the samples represent, and the filter, matched to the transmitted pulse, keeps that band and throws the rest of the noise away.
::::

::::{frame} Enough Noise Breaks the Text
:class: figure-first

:::{present}
<img src="../../viz/img/L10-link-noisy.png"
     alt="The L10 link at noise amplitude 1.0 with the matched filter on: the receive-filter eye is mostly closed, the Symbol Sync output spreads between about minus 1.8 and plus 2 with a few samples near zero, and the labels read USAFA ECE 448: ASCII ovev PAM. and 102 correct of 219 received in 21 s"
     style="max-width: 1000px; max-height: 40vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We leave the matched filter on and raise the noise to 1.0.
:::
:::{step} The eye fills in and the two bands spread toward 0. A sample that crosses 0 is a wrong bit.
:::
:::{step} One wrong bit changes one character. Here 'r' became 'v'.
:::
:::{takeaway}
A line is correct only if all of its bits are, so whole lines fail soon after the first bits do.
:::

Now set the noise to 1.0 and watch the same three displays. The eye fills in, the bands spread, and characters start to go wrong again: in the screenshot, at 1.0, 'r', 01110010, became 'v', 01110110, one wrong bit. A line counts only if every bit of its header and payload is right, and a wrong bit in the header, or more than two in the access code, loses the whole line, so once single bits start to go wrong, whole lines go wrong quickly, and soon no line arrives intact.
::::

::::{frame} Symbol Sync Fixes Clock Error
:class: compare

:::{step} At a clock error of 500 ppm, the eye is open and the symbols sit at $\pm 1$.
<img src="../../viz/img/L10-link-clock-500.png"
     alt="The L10 link at noise amplitude 0.3 and a 500 ppm clock error: an open eye, two tight bands at plus and minus 1, and 242 correct of 242 received in 21 s">
:::
:::{step} At 10,000 ppm, a 1% error, the eye smears, but the symbols stay at $\pm 1$ and nearly every line arrives.
<img src="../../viz/img/L10-link-clock.png"
     alt="The same link at a 10,000 ppm clock error: the receive-filter eye smears across the display because the eye sink assumes exactly 8 samples per symbol, but the Symbol Sync output stays in tight bands at plus and minus 1, and the labels show 232 correct of 234 received in 21 s">
:::
:::{takeaway}
The eye sink assumes exactly 8 samples per symbol. Symbol Sync measures it. Two crystals of 20 ppm each differ by at most 40 ppm, so noise sets the limit.
:::

The clock-error slider sets how far the receiver's sample clock is from the transmitter's. At 10,000 ppm, a 1% error, the eye sink smears across the display, because it assumes exactly 8 samples per symbol and each symbol now spans 1% fewer. Symbol Sync tracks the difference, and its output stays at $\pm 1$ and nearly every line arrives intact.

Measured over thousands of packets at a noise amplitude of 0.3, a link that starts cold loses fewer than 1 line in 100 up to 10,000 ppm and a few percent, up to about 10%, from 15,000 to 25,000 ppm; started at 30,000 ppm it often fails to lock, and at 40,000 ppm it never does. Raised a step at a time while the loop is locked, the same link follows the error to 40,000 ppm and beyond, a 4% error, and loses only a few percent of its lines. Two crystals accurate to 20 ppm each can differ by 40 ppm, 250 times smaller than 10,000 ppm, so with Symbol Sync in the receiver, clock error does not limit this link, and noise sets the limit instead.
::::

::::{frame} Both Ends Must Agree
:class: compare

:::{step} **Polarity inverted.** Every bit flips, 0 of the 64 match, and nothing arrives.
<img src="../../viz/img/L10-fail-polarity.svg"
     alt="The first eight bits of the access code as sent, 1 0 1 0 1 1 0 0, and as received with the polarity inverted, 0 1 0 1 0 0 1 1: all eight differ">
:::
:::{step} **Bit order reversed.** The packets arrive, but every byte reads backward: 'U' becomes 0xAA.
<img src="../../viz/img/L10-fail-order.svg"
     alt="The letter U as sent, 0 1 0 1 0 1 0 1, and as read least significant bit first, 1 0 1 0 1 0 1 0, which is 0xAA: all eight differ">
:::
:::{step} **Wrong access code.** The receiver waits for a pattern that never comes. Nothing arrives.
<img src="../../viz/img/L10-fail-code.svg"
     alt="The first eight bits of the access code as sent, 1 0 1 0 1 1 0 0, over a different code the receiver expects, 0 1 1 0 1 0 0 1: four of the eight differ">
:::

Every setting at the transmitter has a partner at the receiver, and the link works only when each pair agrees. The table lists four ways it can fail.

| Receiver setting | Result |
| :-- | :-- |
| Polarity inverted | no packets: 0 of 64 bits match |
| LSB first | packets arrive, text unreadable |
| Wrong `sps` | no packets |
| Wrong access code | no packets |

An inverted signal turns every 1 into a 0, so the access code never matches and nothing arrives; this happens on a real radio, where the carrier phase can flip the sign, and Assignment 10B handles it. Reading bytes LSB first finds every packet but reverses every byte, so 'U', 01010101, becomes 10101010, 0xAA. A wrong `sps` or access code stops the search entirely. Try the first two in the explorer above. The transmitter's levels must match too: send unipolar levels, `[0, 1]`, instead of $\pm 1$, and the 0 level sits on the slicer's threshold, so noise decides those bits at random and no packet is found.
::::

::::{frame} Send It Through a PlutoSDR
:class: figure-first

:::{present}
<img src="../../viz/img/L10-grc-pluto.png"
     alt="The radio blocks of Assignment 10B's flowgraph in GNU Radio Companion. Top row: a Rational Resampler by 32 feeds the PlutoSDR Sink at 915 MHz; the PlutoSDR Source at 915 MHz feeds a Rational Resampler down by 32 and an AGC2. Bottom row: the matched filter, Symbol Sync, Costas Loop, Complex To Real, a Multiply Const for the polarity, and the Binary Slicer"
     style="max-width: 1200px; max-height: 45vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The radio needs a faster stream, so we resample by 32 on the way out and back on the way in.
$$\small 32\ \text{kHz} \times 32 = 1.024\ \text{MS/s}$$
:::
:::{step} The **AGC** scales whatever arrives to one level, strong or weak.
:::
:::{step} The **Costas Loop** removes the carrier's phase. The Multiply Const after it is the Polarity switch.
:::

Assignment 10B moves this link onto a PlutoSDR. The transmit half ends at a PlutoSDR Sink at 915 MHz instead of the resampler, and the receive half starts at a PlutoSDR Source, with the same matched filter, Symbol Sync, slicer, and access-code search. A 32 kHz baseband stream is too slow for the radio, so a Rational Resampler raises it by 32, to 1.024 MS/s, on the way out and lowers it again on the way in.

An **AGC** (automatic gain control) scales whatever arrives to a fixed level, so the constellation keeps its size whether the signal is strong or weak. Too weak a signal sinks toward the noise floor, and the AGC raises the noise with it; too strong a signal drives the Pluto's samples to their limit of ±1, where the tops flatten, which is **clipping**.

A radio also adds something the simulation did not have: the carrier's phase at the receiver is unknown. A **Costas Loop**, which Lesson 15 explains, locks to it, but it can lock upside down, which inverts every bit, so the Assignment 10B flowgraph has a polarity switch. In class we transmit only at 915 MHz, into a cable that runs straight from TX to RX, or at low power over the air when I say so. Nothing in this lesson transmits.
::::

::::{frame} Carrier Recovery
:class: compare

:::{step} An unknown carrier phase tilts the two clusters. The loop turns them onto the axis, and the line arrives.
<img src="../../viz/img/L10-carrier-up.png"
     alt="Simulated: L10-pam-sim.grc at Polarity normal with both ends on one frequency. Before carrier recovery, two clusters on a tilted line; after it, two clusters on the in-phase axis. The labels read USAFA ECE 448: ASCII over PAM. and 131 correct of 131 received in 12 s">
:::
:::{step} From another start, the plots look the same, but the loop locked upside down. Nothing arrives until we switch Polarity.
<img src="../../viz/img/L10-carrier-down.png"
     alt="Simulated: another run of the same flowgraph from a different start phase. The two constellations look the same as in the first run, but the labels read waiting for a packet and 0 correct of 0 received in 12 s">
:::
:::{takeaway}
A 2-PAM symbol and its negative look alike to the loop, so it settles on either one.
:::

The figures come from running `L10-pam-sim.grc`, Assignment 10B's link with a simulated channel in place of the radio, at Polarity normal. Each one shows the constellation after Symbol Sync, the constellation after the Costas Loop, and whether the line arrived. With the transmitter and receiver on one frequency, the carrier phase between them is a fixed, unknown angle, so the two clusters sit on a line tilted by that angle, and the Costas Loop measures the angle and turns the line onto the I axis.

A 2-PAM symbol and its negative look alike to the loop, so it settles on whichever direction along the axis the start phase is nearer. The two runs differ only in that start phase: the constellations look the same, but the second run locked upside down and nothing arrives until the Polarity switch flips it. Each start draws a new phase, so about half of them come out upside down.
::::

::::{frame} A Frequency Offset Spins It
:::{present}
<img src="../../viz/img/L10-carrier-offset.png"
     alt="Simulated results from L10-pam-sim.grc at Polarity normal, in two columns, with rows for the spectrum, the constellation before the Costas Loop, and the constellation after it. 300 Hz apart: the spectrum is centered 300 Hz above 0, a ring before the loop, two clusters on the I axis after it, and the line arrives. 1.1 kHz apart: the spectrum is centered 1.1 kHz above 0, a ring before and after the loop, and nothing arrives"
     style="max-width: 520px; max-height: min(66vh, 46vw); object-fit: contain; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} With the two ends 300 Hz apart, the clusters turn a little further every symbol and draw a ring.
$$360^\circ \times \tfrac{300}{4000} = 27^\circ$$
:::
:::{step} The loop follows 27° a symbol, so the clusters come back.
:::
:::{step} At 1.1 kHz it does not. The ring stays, and nothing arrives.
$$360^\circ \times \tfrac{1100}{4000} = 99^\circ$$
:::
:::{step} We read the <span class="q1">signal's center</span> off the spectrum and tune the receiver up by the same amount.
:::

An offset between the two ends turns the line a little further every symbol. At 4 kbaud, 300 Hz turns it each symbol by

$$360^\circ \times \frac{300\text{ Hz}}{4000\text{ baud}} = 27^\circ,$$

so the dots trace a ring. The loop follows an offset of a few hundred hertz and the dots return to the axis. At 1.1 kHz, $99^\circ$ a symbol, the loop no longer follows, the constellation after the loop is still a ring, and no packet arrives. An offset of a few kilohertz also moves the 5.4 kHz signal partly out of the matched filter's band of Lesson 9, so less of it reaches Symbol Sync at all. The receiver then has to move to the transmitter's frequency. The spectrum shows how far: the purple line marks the signal's center, 1.1 kHz above 0 in the second column, and a signal at $+\delta$ needs the receiver tuned up by $\delta$, which brings it back to 0.
::::

::::{frame} Downloads and Sources
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L10-pam-tx.grc" download>L10-pam-tx.grc</a>: a line of text as packets, shown as bits and as the RRC-shaped signal from the first bit of each packet. No hardware needed.
- <a class="doc-link" href="../../grc/L10-pam-link.grc" download>L10-pam-link.grc</a>: the whole text link, with noise and clock-error sliders, a matched-filter switch, the receive-filter eye, the Symbol Sync output, and the received text. No hardware needed.
- <a class="doc-link" href="../../grc/L10-pam-raw.grc" download>L10-pam-raw.grc</a>: the link with no access code and no header, and a Bit offset slider. Each run starts listening at a random bit; step the offset until the Received bytes label reads as text, then restart the flowgraph and find the new offset. No hardware needed.

Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L10-pam-link.grc` from the radioconda prompt. The link's Text Sink is an Embedded Python Block, saved inside the `.grc` file. The Assignment 10B page has the PlutoSDR version of the link.

This lesson follows the 2025 reading for its topics, <a class="doc-link" href="../../legacy/L14-ascii-pam.pdf" target="_blank" rel="noopener">Mathys (2016), Motivating Undergraduate Communication Theory Using GNU Radio</a>, and these pages for the hands-on steps:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Packet_Communications" target="_blank" rel="noopener">GNU Radio wiki: Packet Communications</a>: Stream to Tagged Stream, Protocol Formatter, and Correlate Access Code - Tag Stream.
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Guided_Tutorial_PSK_Demodulation" target="_blank" rel="noopener">GNU Radio wiki: Guided Tutorial, PSK Demodulation</a>: the RRC filters and Symbol Sync the link reuses from Lesson 9.
- <a class="doc-link" href="https://pysdr.org/content/pulse_shaping.html" target="_blank" rel="noopener">PySDR: Pulse Shaping</a>: what the matched filter does to the noise.
::::

::::{frame} Summary
:class: read-only

Each line goes out as bits in a packet behind an access code. The receiver slices each symbol, finds the access code, and reads the bytes. The matched filter keeps the text alive in noise.

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| ASCII | one byte per character | 'U' = 0x55 = 01010101 |
| Bit order | Unpack K Bits and Repack Bits, MSB first | both ends must agree |
| Packet | access code, header, payload | 64 + 32 + $8N$ bits |
| Our line | 31 bytes with the newline | 344 bits, 86 ms at 4 kbaud |
| Access-code search | at most 2 of 64 bits wrong | about 32 match by chance |
| Noise | closes the eye, spreads the symbol bands, breaks the text | whole lines fail soon after single bits do |
| Matched filter | the receive RRC | keeps the text alive at noise that breaks it without |
| Clock error | Symbol Sync tracks it | locks from a cold start to about 25,000 ppm |
| Polarity | an inverted link finds no packets | the Costas Loop can flip it |
| Carrier offset | turns the constellation into a ring | the loop follows a few hundred hertz; retune beyond that |
::::

::::{frame} Preparing for Assignment 10B
:class: read-only doc-links

Part 1 of the Assignment 10B packet is a line of text of your own and two predictions, worked out before class. A step of Assignment 10B uses each one:

| Part 1 entry | Method on this page | Used in |
| :-- | :-- | :-- |
| Table A: your line, on one line | "Text to Bits" | Step 2 |
| Table B: how many of four restarts need Polarity inverted | "Carrier Recovery" | Step 6 |
| Table B: the RX tuning that brings the line back | "A Frequency Offset Spins It" | Step 9 |

- <a class="doc-link" href="../../labs/ECE448_Lab_L10_PAMLink_blank.pdf" target="_blank" rel="noopener">Assignment 10B packet (PDF)</a>
- <a class="doc-link" href="../L10-lab-pam-link/index.html">Assignment 10B page</a>
::::

::::{frame} Assignment 10A: A Private Channel
:::{present}
<img src="../../viz/img/L10-grc-code.png"
     alt="The parts of L10-pam-link.grc the assignment changes, in GNU Radio Companion: the msg and hdr Variables, and the Correlate Access Code - Tag Stream block after the Binary Slicer"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Put a line of your own in <a href="../../grc/L10-pam-link.grc" download>L10-pam-link.grc</a> and get it back.
:::
:::{step} Write an access code of your own, 64 bits long, and put it at both ends.
:::
:::{step} Put the class code back at the receiver only. Run it and see what arrives.
:::
:::{step} Put your own code back at the receiver, check that the line arrives, and save.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about access codes and silent receivers.
:::

This assignment gives the link from class an access code that only your receiver knows. It needs only your laptop.

1. **Send your own line.** Open `L10-pam-link.grc` and use File, Save As to make your own copy. Change the value of the `msg` Variable to a line of your own, 20 to 40 characters long, plain letters, numbers, and punctuation, inside the quotes. Run it, leave the sliders where they start, and check that the **Received** label shows your line.
2. **Write your own access code.** Add a Variable block with the ID `my_code`. Its value is 64 ones and zeros in an irregular order, as text in quotes. Type them as eight groups of eight, each in its own quotes with a space between groups, `'........' '........'` and so on; Python joins the groups into one piece of text. Count them: with more than 64, GRC marks `hdr` in red, and with fewer, nothing arrives.
3. **Put it at both ends.** The class code is named `digital.packet_utils.default_access_code`, and it appears in two places. At the transmitter, open the `hdr` Variable and replace that name with `my_code`, and keep the rest of the expression. At the receiver, open the Correlate Access Code - Tag Stream block and set its Access Code to `my_code`, with no quotes. Run it. Your line should arrive, and the **Lines** label should count every one as correct.
4. **Lock yourself out.** Set the Access Code in the Correlate Access Code - Tag Stream block back to `digital.packet_utils.default_access_code`, and leave the transmitter alone. Run it for 20 s, and look at the two labels and the two plots.
5. **Restore it and save.** Set the Access Code to `my_code` again, run it once more to check that your line arrives, and save. The autograder looks for `msg` and `my_code` by name, so type both exactly as shown.

The assignment is two submissions on Gradescope, each graded 1 or 0:

1. **Build.** Upload the `.grc` file. An autograder compiles it, runs it, and tells you whether your line arrived behind your own access code. You earn the 1 when every check passes, and you can submit as many times as you like before the deadline.
2. **Explain.** Answer each question in a few sentences, and include a documentation statement that covers both submissions. You earn the 1 when both answers show that you understand it, and you may revise them after my feedback.
   - An access code of `10` repeated 32 times is easy to remember. What would this receiver do with it, and what would happen to your text? Use the figures in "One Bit Late Ruins the Text" in your answer.
   - Your receiver prints nothing at all. Name two different faults that would look the same in the **Received** label. Which plot tells them apart, and what would it show for each?

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Assignment 10B sends your line through a PlutoSDR and fixes what the radio does to it.
- Lesson 11 writes a custom block like the Text Sink.
:::

Assignment 10B is the hands-on version of this lesson. You send your own line through a PlutoSDR at 915 MHz with this link, and you fix what a real radio does to it: a Costas Loop that locks upside down, an oscillator error between the two ends, and a signal too weak or too strong.

Module 5 starts with Lesson 11, on out-of-tree modules and custom blocks. The Text Sink that displayed every line today is a small Python block, and Lesson 11 shows how to write one, package it, and use it like any other block in GRC.
::::
