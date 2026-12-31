---
frame_view: true
---

# Assignment 17 — RF Reverse Engineering

::::{frame}
:class: title-frame

<h1 class="frame-title">RF Reverse Engineering</h1>

<div class="title-rule"></div>

Build the transmitter that speaks our fan's language, and put it on the air.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 17
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 5">
  <li>I can perform RF reverse engineering on an unknown signal: identify its modulation, symbol rate, and payload structure, and transmit a signal its receiver accepts.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L17-lab-job.svg"
     alt="Four boxes in a row: the protocol from class, your encoder, a PlutoSDR that transmits, and a second PlutoSDR that receives, with a cable between the two radios. An arrow leads from the second PlutoSDR to a box that reads: matches the remote?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- We decoded the fan remote. Now send what it sends.
- Build an <span class="q1">encoder</span> for its buttons.
- Transmit, and prove it matches the remote.
- Bonus: turn on the light.
:::

In class we took the Hunter remote for our classroom's ceiling fan from a capture to bits. You leave class with its protocol: the carrier, the chip length, how chips make a bit, and the word for each button. In the assignment you build the other half, a flowgraph that turns a button into that same signal and puts it on the air.

Build the encoder yourself from standard blocks. The lesson's encoder sends a different remote's signal, so it shows you one way to do the job, but its settings won't work here. Don't use the hier block in `L17-encoder.grc`.

Your encoder should do two things the remote does. It sends any button you choose, and it sends one press and then goes quiet. How you get there is up to you.
::::

::::{frame} The Capture
:class: read-only

I will post the capture here before class. It is the one we decode in class, a SigMF pair named `L17-hunter-remote.sigmf-data` and `L17-hunter-remote.sigmf-meta`. Keep the two files in the same folder as your flowgraph. You need it for comparison: open it in `L17-chips.grc`, and its lines of chips are what your encoder has to match.
::::

::::{frame} What You Turn In
:::{present}
A report, with your flowgraphs:

1. **The protocol** you built to.
2. **The encoder**, block by block.
3. **The proof**: your chips beside the remote's.
4. **What didn't work**.
5. **The weakness**: why the fan obeys you.
:::

Write it for an engineer who has never seen this remote and wants to build one that works the same fan.

1. **The protocol.** Give everything a transmitter has to get right. We worked it out together, so state it and don't re-derive it.
2. **The encoder.** Follow one button through your flowgraph, from its bits to the antenna port, and say what each block does. Explain how it sends one press and stops.
3. **The proof.** Send your signal from one PlutoSDR to another at 915 MHz, and show the chips that arrive beside the capture's, for at least two buttons. Compare the pause between frames too.
4. **What didn't work.** Describe at least one wrong turn and how you found out.
5. **The weakness.** Explain why a fan would obey a transmitter it has never met. Then propose a change to the remote and the fan that would stop you, and describe how you might attack your own design.

Attach your `.grc` files, and include a screenshot of each flowgraph in the report. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all five parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Get one frame of one button right with no radio. Save it with a SigMF Sink, open it in `L17-chips.grc`, and compare it with the capture. Add the rest after that works.
- **My chips don't match the capture's.** Compare the two lines from left to right, and find the first chip that differs. A pattern that is wrong in every bit is a different problem from one that is wrong in one place.
- **Every chip is right, but the timing is off.** Work out the samples per chip again at your flowgraph's sample rate. It has to be a whole number, so some sample rates suit this remote better than others.
- **It never stops sending.** Look for a block that passes a fixed number of samples and then ends the stream. Then count how many samples one press takes.
- **It worked in simulation, but not on the radio.** Changing the sample rate changes every length you counted in samples. Then look at the receiving side: two Plutos' clocks can disagree by several kilohertz, so read the offset off the spectrum.
- **The end of the press never arrives.** The PlutoSDR Sink sends its samples a full buffer at a time, so a last, part-full buffer may never go out. Give it some quiet to send after the press.
::::

::::{frame} On the Air
:::{present}
- Everyone: Pluto to Pluto, by cable, at 915 MHz.
- Bonus: the fan **in our classroom**, nowhere else.
- Start at 60 dB of attenuation. Never go below 30 dB.
- Stop when the light responds.
:::

Transmit only while I am in the room.

1. **Connect the cable.** With both radios unplugged, connect one PlutoSDR's TX port to a second one's RX port with a short SMA cable, and no antenna.
2. **Copy the slider.** Use the `tx_atten` slider from `L17-fan-tx-pluto.grc` as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm, and the fan doesn't need more.
3. **Send and record.** Send your encoder at 915 MHz, and record it on the second Pluto with `L17-capture.grc`. Open that recording in `L17-chips.grc`. This is the proof for your report.
4. **Bonus: the fan.** Once your chips match, stop the flowgraph, connect the antenna, and set the frequency to the remote's carrier. Start at 60 dB from a few meters away, and lower the attenuation a little at a time until the light responds. Stop the flowgraph as soon as it does.
5. **Put it back.** Set your flowgraph to 915 MHz again before you save it.

The remote's frequency is an FCC Part 15 frequency, not an ISM band. You may send on it only to our classroom's fan, not in your room, at home, or at another fan.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L17_RFReverseEngineering_blank.pdf" target="_blank" rel="noopener">Assignment 17 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L17-sigmf-view.grc" download>L17-sigmf-view.grc</a> and <a class="doc-link" href="../../grc/L17-chips.grc" download>L17-chips.grc</a>: the viewer and the Chip Reader from the lesson, to check your signal.
- <a class="doc-link" href="../../grc/L17-fan-tx-pluto.grc" download>L17-fan-tx-pluto.grc</a> and <a class="doc-link" href="../../grc/L17-capture.grc" download>L17-capture.grc</a>: the lesson's transmitter, for its attenuation slider, and the recorder.
::::

::::{frame} What's Next
:::{present}
- Lesson 18 receives ADS-B from aircraft at 1090 MHz.
- Its format is a public standard, so the work is the receiver.
:::

Turn in your report before Lesson 18. Aircraft and ship transponders publish their formats, so Lessons 18 and 19 skip the detective work, and we go straight to building receivers.
::::
