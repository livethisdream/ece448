---
frame_view: true
---

# Assignment 13 — Dial by Radio

::::{frame}
:class: title-frame

<h1 class="frame-title">Dial by Radio</h1>

<div class="title-rule"></div>

Build a transmitter that dials a number over the radio, and read the number back.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 13
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 1">
  <li>I can send DTMF tones and decode them from a captured audio signal.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L13-lab-job.svg"
     alt="Six boxes in a loop. Along the top, a number and a Dial button lead to your transmitter, in purple, and then to the PlutoSDR's TX port. A cable at 915 MHz leads down to the PlutoSDR's RX port. Along the bottom, the class receiver leads to the Digits label. A dashed arrow leads from the label back up to the number, marked: the same?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- The receiver from class is waiting for a call.
- Build the <span class="q1">transmitter</span>: narrowband FM, at 915 MHz.
- Type a number and press Dial. It goes out once.
- Read it in the Digits label.
:::

In class, `L13-nfm-pluto.grc` listened for DTMF on a narrowband FM channel, the way a repeater does, but we had nothing to call it with. In this assignment you build the other half of the link: a flowgraph takes the number you type, turns it into tones, puts them on an FM carrier, and sends them from your PlutoSDR. Only one flowgraph can stream from a Pluto at a time, so add your transmitter to the receiver's flowgraph.

One press of Dial sends the number one time, whether you tap the button or hold it down. Between calls the transmitter sends no tones.

You may copy any block from any class flowgraph. The receiver needs only a new channel. The DTMF Dialer in `L13-dtmf-link.grc` is a good place to start, but it dials without stopping, so change it or write your own. No class flowgraph turns audio into narrowband FM for the Pluto. That part, with its settings, is yours.
::::

::::{frame} What You Turn In
:::{present}
A report, with your flowgraph:

1. **The transmitter**, and why you chose its settings.
2. **The proof**: two numbers, sent by radio.
3. **What didn't work**.
4. **The repeater**: who else could dial it?
:::

Write it for an engineer who knows GNU Radio but not DTMF.

1. **The transmitter.** Follow one key from the Number box to the TX port, and say what each block does to it. Explain how the receiver decided your settings: the tone and gap lengths, the level of the tones, the deviation, and each sample rate. Say how your dialer knows to send the number only once.
2. **The proof.** Dial two different numbers without stopping the flowgraph, each at least seven digits long and with the same digit twice in a row somewhere. Show a screenshot after each call, with the Number box, the Digits label, and the Numbers label, which should count one more.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **The repeater.** Suppose an amateur repeater shuts down when it hears the right DTMF code on its input. Who else could shut it down, and what would they need? Describe a change to the system that would stop them, and what it would ask of the people who are allowed to use it. Then explain why DTMF sends two tones for each key, when 16 single tones would have been simpler. The same repeater carries voices all day.

Attach your `.grc` file, and include a screenshot of the flowgraph. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Get the class's dialer onto the air first, repeating its number, and read it in the Digits label. Then make it dial once.
- **I don't know which block makes the FM.** The receiver uses NBFM Receive. Look for its partner in GRC's block list, and match its settings to the receiver's.
- **I see a signal in the band plot, but no digits.** Look at the Spectrum plot while you dial. If the two tones are there at the wrong frequencies, a sample rate is wrong somewhere between your dialer and the PlutoSDR Sink. If the plot is only noise or distortion, compare your deviation with the receiver's.
- **Some digits are missing, or 555 arrives as one 5.** The decoder needs time to hear each key, and time to hear that it stopped. See "40 ms to Hear Each Key" in the lesson.
- **A quick press does nothing, but a long one works.** GNU Radio calls `work()` only when it needs more samples, about once a second here. Your press may be over by then, so the block has to remember it.
- **The number arrives twice, or two calls run together.** The button is still down when the first call ends. Look for the moment it goes down, not for whether it is down.
- **The digits appear seconds after I press Dial.** Expect a few seconds. The blocks between your dialer and the radio each hold samples that are waiting their turn, and at 8 kHz a full buffer is about a second long.
- **It runs for a while, then loses a digit now and then.** Disable the Audio Sink. The sound card and the Pluto run on different clocks, and one can hold up the other.
::::

::::{frame} On the Air
:::{present}
- One PlutoSDR, its TX port to its own RX port, by cable.
- Transmit at 915 MHz, and nowhere else.
- Start at 60 dB of attenuation. Never go below 30 dB.
- Transmit only while I am in the room.
:::

1. **Connect the cable.** With the PlutoSDR unplugged, connect its TX port to its RX port with a short SMA cable, and no antenna.
2. **Set the frequency.** Type `int(915e6)` into the PlutoSDR Sink's LO Frequency yourself. Don't connect it to the Channel box, which opens on 146.52 MHz, an amateur channel. Then change the box's default to 915.
3. **Copy the slider.** Use the `tx_atten` slider from `L12-cw-pluto.grc` as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm, and the transmitter can put out more than that.
4. **Finish.** Stop the flowgraph and unplug the PlutoSDR before you disconnect the cable.

<img src="../../viz/img/L13-dial-sim.png"
     alt="A finished flowgraph running in simulation, labeled SIMULATED. The Number box and the Digits label both read 7195550199, the Numbers label reads 2 decoded in 16 s, the TX attenuation is 60 dB, and the row bins and the column bins each show ten peaks near 0.15, one for each digit"
     style="max-width: 820px; width: 100%; display: block; margin: 12px auto;">

The figure shows a working link just after its second call. It is a simulation, with a model of the cable in place of the radio, and its spectrum and waterfall plots are hidden.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L13_DTMF_blank.pdf" target="_blank" rel="noopener">Assignment 13 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L13-nfm-pluto.grc" download>L13-nfm-pluto.grc</a>: the class receiver you add your transmitter to.
- <a class="doc-link" href="../../grc/L13-dtmf-link.grc" download>L13-dtmf-link.grc</a>: for its DTMF Dialer and its Number box. It needs no hardware, so you can test your dialer here first.
- <a class="doc-link" href="../../grc/L13-dtmf-keypad.grc" download>L13-dtmf-keypad.grc</a>: for its push button.
- <a class="doc-link" href="../../grc/L12-cw-pluto.grc" download>L12-cw-pluto.grc</a>: for its PlutoSDR Sink and its TX attenuation slider.
- GNU Radio wiki: <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>.
::::

::::{frame} What's Next
:::{present}
- Lesson 14 receives HD Radio beside an FM station.
- Lesson 17 records remotes, and sends their codes again.
:::

Turn in your report before Lesson 14. HD Radio puts a digital signal on either side of an analog FM station. In Lesson 17 we come back to the question in Part 4, with the remotes that run a ceiling fan.
::::
