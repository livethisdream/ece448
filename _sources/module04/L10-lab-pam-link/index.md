---
frame_view: true
---

# Assignment 10 — PAM, End to End

::::{frame}
:class: title-frame

<h1 class="frame-title">PAM, End to End</h1>

<div class="title-rule"></div>

Get your own line across a PAM link, then change the link to see what its text depends on.

Module 4: Digital Modulation · Assignment 10
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '4'; counter-reset: lo 3">
  <li>I can implement a PAM link that transmits and receives ASCII text end-to-end.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L10-lab-job.svg"
     alt="A loop in five boxes. Your line goes into a PAM transmitter, then a channel with delay and noise, then a PAM receiver, and your line comes out. In purple, what you change: the pulse and the levels at both the transmitter and the receiver, and the delay and noise in the channel"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
1. Get your line across in a software loopback.
2. <span class="q1">Change</span> the delay, the levels, and the pulse.
3. Send your line through your PlutoSDR.
:::

In class we built the PAM transmitter in `L10-pam-tx.grc` and followed a line of text through the receiver. Now build the whole link for yourself. Start from the transmitter, add noise and the receiver, and send a line of your own. `L10-pam-link.grc` is there to compare with when yours doesn't work.

Once the text arrives, you have a link worth experimenting on. Investigate three things: delay, the number of levels, and the shape of the pulse. For each one, write down what you expect before you run it, then change one thing at a time and explain what you see. You don't need tables of readings. Show the eye and the text, before and after.

You have three checkpoints:

1. **Your line loops back in software**, at the noise setting the class link starts with, 0.3.
2. **Your line arrives over 4-PAM**, at both ends of the same link.
3. **Your line arrives through your PlutoSDR**, by cable, with a pulse other than the root-raised cosine.
::::

::::{frame} Investigate the Delay
:::{present}
<img src="../../viz/img/L10-lab-delay.svg"
     alt="The same row of bits, 1 0 1 1 0, drawn three times over a grid of symbols: as sent; delayed by 3 samples, in purple, so each bit straddles two symbols; and delayed by 8 samples, in purple, so each bit lands one whole symbol late"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Take out Symbol Sync and the access code.
- Set two delays by hand until your text reads.
- Put each block back. **Which delay did it replace?**
:::

The link in Mathys's paper has no Symbol Sync and no access code, so someone has to set two delays by hand. A **sample delay**, 0 to 7 samples, picks the moment inside each symbol to sample. A **symbol delay**, 0 to 7 bits, finds where each character starts.

Build that receiver first. Start from `L10-pam-raw.grc`, which has no access code. Its Bit offset slider is the symbol delay. Replace Symbol Sync with a **Delay** block, set by a slider of your own, and a **Keep 1 in N** block that takes every eighth sample. Then find the settings that make your line readable.

Now put Symbol Sync back, and see which slider you no longer need. Do the same with the access code, in the link you built. Finish by putting a Delay block in the channel of that link and trying delays of 3 samples and of 8. Explain why your text doesn't care, and when a link would still need a delay set by hand.
::::

::::{frame} Investigate the Levels
:::{present}
<img src="../../viz/img/L09-pam-levels.svg"
     alt="Eight bits, 1 0 1 1 0 0 1 0, sent as 2-PAM with eight pulses at two heights, and as 4-PAM with four pulses at four heights"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Send the same line as 4-PAM, at the same average power.
- Raise the noise on 2-PAM and on 4-PAM.
- Which loses the text first, and what did 4-PAM buy you?
:::

In Assignment 9 you put four levels into Chunks to Symbols and watched the eye. This time the text has to come out the other end, so both ends of the link change. The transmitter has to take the bits two at a time, and the receiver has to tell four levels apart and turn each one back into two bits.

Compare the two links at the same noise setting, by their eyes and by the Received and Lines labels. The Lines label counts lines, and a line is wrong if a single bit in it is wrong.
::::

::::{frame} Investigate the Pulse
:class: figure-first

:::{present}
<img src="../../viz/img/L10-lab-pulses.svg"
     alt="Four pulses in purple, each drawn over a grid marked in symbols: a rectangle one symbol long, a triangle one symbol long, a triangle two symbols long, and a root-raised cosine that ripples across many symbols"
     style="max-width: 940px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Match the receive filter to each <span class="q1">pulse</span>.
:::
:::{step} Try all four with 2-PAM, then 4-PAM.
:::
:::{step} One breaks the link. **Which, and why?**
:::

The matched filter is the pulse itself, reversed in time, so every new pulse needs a new receive filter. Mathys's paper, our reading for Lesson 10, does this with a rectangle and a root-raised cosine. Add two triangles. In a variable named `pulse`, with 8 samples per symbol:

| Pulse | `pulse` |
| :-- | :-- |
| Rectangle | `[1]*sps` |
| Triangle, one symbol | `[1, 2, 3, 4, 4, 3, 2, 1]` |
| Triangle, two symbols | `[1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1]` |
| Root-raised cosine | the `firdes` expression now in `tx_taps` |

These two variables give every pulse the same power, and build the filter that matches it:

- `tx_taps`: `[x*(sps/sum(p*p for p in pulse))**0.5 for x in pulse]`
- `rx_taps`: `[x/sps for x in tx_taps[::-1]]`

Look at the eye for each pulse, and at the transmitted spectrum with a QT GUI Frequency Sink. Then try a receive filter that doesn't match the pulse you sent, and see what the match was doing for you.
::::

::::{frame} What You Turn In
:::{present}
A report, with your flowgraphs:

1. **The link**, end to end.
2. **Three investigations**: delay, levels, pulse.
3. **The radio**: your line, received.
4. **What didn't work**.
5. **Your pick**: levels and pulse for a real link.
:::

Write it for an engineer who knows GNU Radio but has never built a PAM link.

1. **The link.** Follow one character of your line through your 4-PAM link, from ASCII to levels and back to ASCII. Say what each block does to it.
2. **Three investigations.** For each one, give what you expected, what you saw, and why it happened. Show the eye and the Received label for every claim. For the pulses, explain what the one that breaks the link does wrong that the other three do not.
3. **The radio.** Show a screenshot of your line arriving through the PlutoSDR, and say which pulse you used.
4. **What didn't work.** Describe at least one wrong turn, and how you found out.
5. **Your pick.** You have a crowded band and a receiver at the edge of its range. Choose the number of levels and the pulse, and defend both. Then change one fact about the situation so that a different choice wins.

Attach your `.grc` files, and include a screenshot of each flowgraph. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when you reach all three checkpoints, all five parts are there, and your evidence supports what you say. You may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **Nothing arrives on the first run.** Work forward from the transmitter with a plot after each block, and compare with the same point in `L10-pam-link.grc`. The first plot that differs is where to look.
- **The Text Sink isn't in GRC's library.** It is an Embedded Python Block saved inside the class flowgraph. Open that flowgraph beside yours, and copy and paste the block.
- **The count is always 0 correct, but the line looks right.** The Text Sink compares each line with its Expected field. Set that field to `msg`.
- **My 4-PAM transmitter sends the wrong symbols.** Each byte holds four 2-bit symbols. **Repack Bits**, from 8 bits to 2, takes them apart in order. The access code and header go through it too.
- **The Binary Slicer gives me only two values.** It knows only one threshold, at zero. Scale and shift the samples so your four levels land on 0, 1, 2, and 3, and **Float To UChar** rounds each one to the nearest. Noise can push a sample past the ends, so think about what should happen to a 3.6. Then turn each 2-bit symbol back into bits, in the order you sent them.
- **I can't see why one pulse breaks the link.** Turn the noise to 0. If the eye still doesn't open, noise isn't the problem. Look at where each pulse is after the matched filter when its neighbors are being sampled. The paper gives the rule in its Act 4.
- **The text never reads with both delays by hand.** Both have to be right at the same time. Hold the sample delay still and try all eight bit offsets, then move the sample delay by 2 and try them again. The eye shows you where to sample.
- **Nothing arrives through the PlutoSDR.** Switch **Polarity**. The Costas Loop can lock upside down, as we saw in Lesson 10, and it can do so again each time you start.
::::

::::{frame} By Cable
:::{present}
- One Pluto: TX port to RX port, by cable.
- 915 MHz, and no antenna.
- Attenuation: start at 60 dB, never below 30 dB.
- Transmit only while I am in the room.
:::

1. **Connect the cable.** With the Pluto unplugged, connect its TX port to its RX port with a short SMA cable.
2. **Change two things in `L10-pam-pluto.grc`.** Put your own line in `msg`, and your pulse and its matched filter in `tx_taps` and `rx_taps`. Leave the **Pluto TX attenuation** slider as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm. Leave **TX oscillator** on exact.
3. **Finish safely.** Stop the flowgraph and unplug the Pluto before you disconnect the cable.

If your PlutoSDR doesn't work, use `L10-pam-sim.grc`, the same link with a simulated radio, and say so in your report. Then bring me the Pluto.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L10_PAMLink_blank.pdf" target="_blank" rel="noopener">Assignment 10 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L10-pam-tx.grc" download>L10-pam-tx.grc</a>: the class transmitter you start from.
- <a class="doc-link" href="../../grc/L10-pam-link.grc" download>L10-pam-link.grc</a>: the class link, to compare with.
- <a class="doc-link" href="../../grc/L10-pam-raw.grc" download>L10-pam-raw.grc</a>: the class link without an access code.
- <a class="doc-link" href="../../grc/L10-pam-pluto.grc" download>L10-pam-pluto.grc</a>: the link on one PlutoSDR.
- <a class="doc-link" href="../../grc/L10-pam-sim.grc" download>L10-pam-sim.grc</a>: the same link with a simulated radio.
- <a class="doc-link" href="../../legacy/L14-ascii-pam.pdf" target="_blank" rel="noopener">Mathys (2016)</a>: the reading. Act 1 has the symbol delay, Act 2 has the pulses and the sample delay, and Act 4 has the matched filter.
::::

::::{frame} What's Next
:::{present}
- Lesson 11 writes a block of our own.
- The Text Sink that shows your line is one.
:::

Turn in your report before Lesson 11. The Text Sink that displayed your line is a small Python block, and Lesson 11 shows how to write one and add it to GNU Radio.
::::
