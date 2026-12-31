---
frame_view: true
---

# Assignment 15 — Read an Unknown Signal

::::{frame}
:class: title-frame

<h1 class="frame-title">Read an Unknown Signal</h1>

<div class="title-rule"></div>

Work out what a PSK signal is, build the receiver for it, and read its message.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 15
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 3">
  <li>I can implement an mPSK modulator and demodulator (BPSK, QPSK, 8PSK) and recover carrier and symbol timing.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L15-lab-job.svg"
     alt="A spectrum with one signal standing above the noise, away from the center, labeled an unknown PSK signal and Simulated. An arrow leads from it to a box that reads: your receiver, in purple, and then to a box that reads: the message?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Someone is sending a message over and over in PSK.
- Work out what the signal is.
- Build the <span class="q1">receiver</span>, and read the message.
:::

In class we built both ends of the link, so the receiver already had every setting it needed. This time you have only a recording. It runs for 5 seconds and then repeats.

Start from an empty canvas. You may copy the blocks that turn symbols into text from `L15-psk-link.grc`: the Constellation Decoder, everything after it, the variables they use, and the Function Probes and labels that show the text. The chain in front of them, from the recording to clean clusters, is yours to build and to set. How you get there is up to you.

The recording is simulated, made in software and not captured from an antenna. Nothing in this assignment transmits.
::::

::::{frame} What I Can Tell You
:::{present}
| | Class link | This signal |
| :-- | :-- | :-- |
| Modulation | QPSK | BPSK, QPSK, or 8PSK? |
| Symbol rate | 4,000 baud | ? |
| Carrier | 0 Hz | ? |
| RRC roll-off | 0.35 | 0.25 |
| Gray map, differential coding | on | on |
| Packet format | L10's | the same |
:::

The three question marks are yours to find. You could not be expected to guess the last three rows, so I give you those. The recording's sample rate and center frequency are in its `.sigmf-meta` file.

The bits use the class link's Gray map and differential coding for whichever modulation you find, so `M` still sets both. Each packet carries the whole message, which is several lines long. The Text Sink shows it in the Received label. In the copy you make, set the Text Sink's `Expected` to `''` and its `Settings` to `None`. Its count of correct lines means nothing here, because it doesn't know what the message should say.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraph:

1. **The signal**, and how you know what it is.
2. **The receiver**, and the message.
3. **What didn't work**.
4. **The redesign**: a transmitter that helps its receiver.
:::

Write it for an engineer who has a different PSK recording and wants to read it.

1. **The signal.** Give its modulation, its symbol rate, and how far off-center it sits. Show the plot that told you each one, and say what the plot looks like when you guess wrong.
2. **The receiver.** Follow the signal from the recording to the text, and say what each block undoes. Then give the message, word for word.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **The redesign.** Your receiver had to work out the timing, the carrier, and the phase on its own. Suppose you could change the transmitter. Say what you would have it send to make the receiver's job easier, and what the link gives up for that. Then say what the receiver would still have to work out for itself, and why.

Attach your `.grc` file, and include a screenshot of the flowgraph and one of the running window. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Put the recording on a Frequency Sink at its own sample rate. You can see where the signal is and how wide it is, and Lesson 15 has the equation that ties the width to the symbol rate.
- **The constellation is a blob in the middle.** The matched filter passes only what is near 0 Hz. Look at the spectrum that goes into it.
- **The clusters never tighten.** Suspect the symbol rate. Reading a width off the spectrum is good to several percent, and Symbol Sync can need better than that. Most radios use a standard rate, so look for one near your reading. To check it, send the tuned signal through a Complex to Mag^2 block and a Frequency Sink, and look for a thin line at the symbol rate.
- **GRC rejects my filter taps.** The number of taps has to be a whole number, so put `int()` around it.
- **The Costas Loop's output is a ring.** Either the carrier is still too far off or the loop's order is wrong. Change one at a time.
- **I count more clusters than the order I set.** Two different mistakes do that, and Lesson 15 showed one of them. Ask what you could change in the receiver that would tell them apart.
- **The clusters look perfect, but no text arrives.** If the carrier is off by the right amount, every symbol turns by exactly one point, and the constellation looks fine. Check that your tuned spectrum is centered on 0 Hz. Then check each block after the Costas Loop.
- **The text stops for a moment every 5 seconds.** The recording starts over, and both loops have to lock again.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L15_MPSK_blank.pdf" target="_blank" rel="noopener">Assignment 15 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L15-unknown-psk.sigmf-data" download>L15-unknown-psk.sigmf-data</a> and <a class="doc-link" href="../../grc/L15-unknown-psk.sigmf-meta" download>L15-unknown-psk.sigmf-meta</a>: the recording, 8 MB. Keep the two files in the same folder as your flowgraph.
- <a class="doc-link" href="../../grc/L15-psk-link.grc" download>L15-psk-link.grc</a>: the class link, for its Constellation Decoder and the blocks after it.
::::

::::{frame} What's Next
:::{present}
- Lesson 16 hops the carrier from channel to channel.
- The receiver has to follow it, many times a second.
:::

Turn in your report before Lesson 16, and keep your flowgraph. Lesson 17 starts from a signal you know even less about.
::::
