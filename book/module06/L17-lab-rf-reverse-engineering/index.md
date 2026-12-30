---
frame_view: true
---

# L17 Lab — RF Reverse Engineering

::::{frame}
:class: title-frame

<h1 class="frame-title">RF Reverse Engineering</h1>

<div class="title-rule"></div>

Reverse-engineer an unknown signal from capture to payload.

Module 6: Waveform Applications & RF Reverse Engineering · L17 Lab
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 5">
  <li>I can perform RF reverse engineering on an unknown signal: identify its modulation, symbol rate, and payload structure.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L17-lab-job.svg"
     alt="A capture leads to the protocol. The protocol leads to a decoder, which names the button, and to an encoder, which sends it. An arrow from the encoder to the decoder is labeled test."
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Here is a capture of our classroom's fan remote. Sort out the protocol.
- Build a <span class="q2">decoder</span> that names the button.
- Build an <span class="q1">encoder</span> that sends one.
- Bonus: turn on the light.
:::

The capture is a real recording of the Hunter remote that works the ceiling fan in our classroom. It isn't the Simulated remote from Lesson 17, so its carrier, timing, and bits are its own. You know the method from the lesson, and how you get through it is up to you. Start from any flowgraph we have used in this course, or from an empty one.

The decoder and encoder run on your laptop and transmit nothing. They also check each other: when your decoder reads your encoder's signal, and the chips match the capture, you have the protocol right.
::::

::::{frame} The Capture
:class: read-only

I will post the capture here before the lab. It is a SigMF pair, `L17-hunter-remote.sigmf-data` and `L17-hunter-remote.sigmf-meta`. Keep the two files in the same folder as your flowgraph. The meta file gives the sample rate, the center frequency, and the order I pressed the buttons in. It doesn't describe the signal.

A real capture isn't as clean as a Simulated one. Expect other signals in the band, and pulses that are not all the same height.
::::

::::{frame} What You Turn In
:::{present}
A three-page report, with your flowgraphs attached:

1. **The protocol**, and how you know.
2. **The decoder**, naming every button.
3. **The encoder**, read by your decoder.
4. **What didn't work**.
5. **The weakness**: why does the fan obey you?
:::

Write it for an engineer who has never seen this remote and wants to build one that works the same fan.

1. **The protocol.** Give the carrier, the modulation, the chip length, how chips make a bit, and what each part of a frame does. For each one, show the evidence: a plot, a line of chips, or two buttons side by side. If you aren't sure of something, say so, and say what capture would settle it.
2. **The decoder.** Show it naming every button in the capture, in order.
3. **The encoder.** Show your decoder reading its signal, and its chips beside the capture's.
4. **What didn't work.** Describe at least one wrong turn and how you found out.
5. **The weakness.** Explain why a fan would obey a transmitter it has never met. Then propose a change to the remote and the fan that would stop you, and describe how you might attack your own design.

Attach your `.grc` files, and include a screenshot of each flowgraph in the report. End with a documentation statement. The lab is graded 1 or 0. It earns the 1 when all five parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I can't tell which signal is the remote.** A remote is only on while a button is down. Watch the waterfall for a signal that starts and stops, and count its presses against the list in the meta file.
- **The pulses look ragged or weak.** Check the sample rate first, then the carrier offset, then the threshold. Do them in that order, because each one depends on the one before.
- **The lines of chips change from burst to burst.** The chip length is probably a little off. Measure across several pulses, not one, and divide.
- **The chips don't fall into groups.** Try a different group size. Then remember what the Chip Reader can't see: a line starts at the first on chip and ends at the last one, so any off chips at either end are missing.
- **I have bits, but I don't know what they mean.** Write one frame of each button in a column, one above the other. Bits that never change and bits that change do different jobs.
- **My decoder works on the capture but not on my encoder.** Compare the two lines of chips from left to right, and find the first one that differs. Then compare the pauses between frames.
::::

::::{frame} Bonus: Turn On the Light
:::{present}
- Test through a cable at 915 MHz first.
- Then send your Light command to the fan **in our classroom**, and nowhere else.
- Start at 60 dB of attenuation. Never go below 30 dB.
- Stop as soon as the light responds.
:::

Transmit only while I am in the room.

1. **Cable first.** With both radios unplugged, connect one PlutoSDR's TX port to a second one's RX port with a short SMA cable, and no antenna. Send your encoder at 915 MHz with the TX attenuation at 60 dB, and record it on the second Pluto with `L17-capture.grc`. Your decoder should name the button.
2. **Copy the slider.** Use the `tx_atten` slider from `L17-fan-tx-pluto.grc` as it is, from 30 to 89 dB. A Pluto's input is rated to only a few dBm, and the fan doesn't need more.
3. **Then the fan.** Stop the flowgraph, connect the antenna, and set the frequency to the remote's carrier. Start at 60 dB from a few meters away, and lower the attenuation a little at a time until the light responds. Stop the flowgraph as soon as it does.
4. **Put it back.** Set your flowgraph to 915 MHz again before you save it.

The remote's frequency is an FCC Part 15 frequency, not an ISM band. You may send on it only to our classroom's fan, not in your room, at home, or at another fan.
::::

::::{frame} Lab Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, take the measurements, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L17_RFReverseEngineering_blank.pdf" target="_blank" rel="noopener">L17 Lab brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L17-sigmf-view.grc" download>L17-sigmf-view.grc</a> and <a class="doc-link" href="../../grc/L17-chips.grc" download>L17-chips.grc</a>: the viewer and the Chip Reader from the lesson.
- <a class="doc-link" href="../../grc/L17-fan-tx-pluto.grc" download>L17-fan-tx-pluto.grc</a> and <a class="doc-link" href="../../grc/L17-capture.grc" download>L17-capture.grc</a>: the transmitter and the recorder, for the bonus.
::::

::::{frame} What's Next
:::{present}
- Lesson 18 receives ADS-B from aircraft at 1090 MHz.
- Its format is a public standard, so the work is the receiver.
:::

Turn in your report before Lesson 18. Aircraft and ship transponders publish their formats, so Lessons 18 and 19 skip the detective work. The first steps are the same: find the carrier on a waterfall, and identify the modulation before you build anything.
::::
