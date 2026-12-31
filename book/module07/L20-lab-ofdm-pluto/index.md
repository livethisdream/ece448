---
frame_view: true
---

# Assignment 20 — OFDM on the Pluto

::::{frame}
:class: title-frame

<h1 class="frame-title">OFDM on the Pluto</h1>

<div class="title-rule"></div>

Take the class's OFDM link out of simulation, and send your own message through a real radio.

Module 7: Final Project · Assignment 20
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '7'">
  <li>I can describe QAM and OFDM and identify use cases for each.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L20-lab-job.svg"
     alt="Top row: an OFDM transmitter, a dashed gray box that reads simulated channel, and an OFDM receiver. Nothing connects to the dashed box. In purple, an arrow leads down from the transmitter to a PlutoSDR TX, a cable at 915 MHz runs to a PlutoSDR RX, and an arrow leads up to the receiver"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Take out the simulated channel.
- Put in <span class="q1">your PlutoSDR and a cable</span>.
- Send your own message, and get it back.
- Work out why it doesn't arrive at first.
:::

In class, `L20-ofdm-link.grc` sent a line of text over OFDM, and the channel between the transmitter and the receiver was a block in the same flowgraph. In this assignment you replace that channel with hardware. Take out the Channel Model, the Throttle, and the sliders that belong to them. Put in a PlutoSDR Sink and a PlutoSDR Source, and connect your Pluto's TX port to its own RX port with a cable. Change the text to a message of your own.

The job is done when your message arrives, line after line, and the Lines label agrees. It probably won't on the first run. The Pluto does several things to a signal that the Channel Model did not, and finding them is most of the work.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraph:

1. **The link**: what you put in, and why.
2. **The proof**: your message, received.
3. **What didn't work**: each problem and its cause.
4. **The guard**: on a cable, and outdoors.
:::

Write it for an engineer who has the class flowgraph running and wants to put it on a Pluto.

1. **The link.** Follow the signal from the last block of the transmitter to the first block of the receiver. Say what each block between them does, and why you chose its settings.
2. **The proof.** Show a screenshot of the running flowgraph with your message in it, the Lines label, the received spectrum, and the points after the equalizer. State your TX attenuation and RX gain.
3. **What didn't work.** For each problem you met, say what you saw, what you thought it was, and what turned out to be the cause.
4. **The guard.** Your cable has no echoes. Shorten the guard, see how short it can get before the message breaks, and explain what the guard was still doing for you. Then suppose you sent this link between two Plutos at opposite ends of the parade field. Say what you would change first, and why.

Attach your `.grc` file, and include a screenshot of the flowgraph in the report. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Open `L15-psk-pluto.grc` beside the class flowgraph. It is a different signal on the same radio, and you can copy its two Pluto blocks and their sliders.
- **The Text Sink turned red.** Its Settings field still lists the sliders you deleted. List your new ones there.
- **I don't know what sample rate to use.** The class flowgraph makes 100,000 samples per second. Our Pluto flowgraphs run the radio at about 1 million. Look at how Lesson 15's gets from one rate to the other, on both sides of the radio.
- **The text arrives with wrong characters, and the points after the equalizer smear into streaks.** Look at the signal you hand to the PlutoSDR Sink with a QT GUI Time Sink. The Sink cannot send a value beyond ±1, and when many subcarriers line up, OFDM has tall peaks.
- **The spectrum looks right except for a spike in the middle, and no packet arrives.** We met that spike in Lesson 5. The receiver finds a packet by comparing the two halves of the preamble, and a constant added to both halves spoils the comparison. Look at which subcarrier our signal leaves empty.
- **The window freezes, and the console says "Buffer too small for min_noutput_items."** The receiver read a wrong packet length, and one of its blocks quit. Moving a slider won't bring it back, so stop the flowgraph and run it again. If it happens every time, look for another block that puts a `packet_len` tag on your samples.
- **The points before the equalizer are one dot.** Your signal arrives much weaker than the simulated one did. Decide whether that matters by looking at the points after the equalizer.
- **The spectrum is barely above the noise, or the whole spectrum rises and spreads.** The first signal is too weak and the second is overloading the receiver. Change the RX gain.
::::

::::{frame} On the Air
:::{present}
- One Pluto: its TX port to its own RX port, by cable.
- 915 MHz, and no antenna.
- Attenuation: start at 60 dB, never below 30 dB.
- Transmit only while I am in the room.
:::

1. **Connect the cable.** With the Pluto unplugged, connect its TX port to its RX port with a short SMA cable.
2. **Copy the slider.** Use the `tx_atten` slider from `L15-psk-pluto.grc` as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm.
3. **Finish safely.** Stop the flowgraph and unplug the Pluto before you disconnect the cable.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L20_OFDMPluto_blank.pdf" target="_blank" rel="noopener">Assignment 20 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L20-ofdm-link.grc" download>L20-ofdm-link.grc</a>: the class flowgraph you start from.
- <a class="doc-link" href="../../grc/L15-psk-pluto.grc" download>L15-psk-pluto.grc</a>: Lesson 15's link on one Pluto, for its Pluto blocks and sliders.
::::

::::{frame} What's Next
:::{present}
- This is the last assignment.
- Next is the final project, a signal of your own choice.
:::

Turn in your report before our first project day. The rest of the course is your final project, and taking a simulated flowgraph to a radio, as you did here, is a step most projects need.
::::
