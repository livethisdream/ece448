---
frame_view: true
---

# Assignment 18 — Track Aircraft

::::{frame}
:class: title-frame

<h1 class="frame-title">Track Aircraft</h1>

<div class="title-rule"></div>

Build a receiver that lists the aircraft overhead, and check it against a public flight tracker.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 18
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 6">
  <li>I can receive and decode ADS-B messages from aircraft transponders.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L18-lab-job.svg"
     alt="Two aircraft send at 1090 MHz to a PlutoSDR. An arrow leads from the PlutoSDR to a box that reads: your receiver, in purple, then to: your aircraft, and then to a box that reads: matches the tracker?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Build an ADS-B <span class="q1">receiver</span> on your PlutoSDR.
- Point it at the sky, and list the aircraft you hear.
- Check your list against a public flight tracker.
:::

In class we read a simulated recording of four aircraft. In this assignment you listen to the real ones over Colorado Springs.

Start from an empty canvas. You may copy the Aircraft Table, with its Function Probes and its labels, from `L18-adsb-rx.grc`, and gr-adsb's three blocks do the decoding. The chain in front of them, from the antenna to the pulses, is yours to build and to set. How you get there is up to you.

Let it run for at least 10 minutes with a view of the sky, and look up your aircraft on a tracker, such as ADS-B Exchange or FlightAware, while they are still flying.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraph:

1. **The receiver**, block by block.
2. **The aircraft**, beside the tracker's.
3. **What didn't work**.
4. **The trust**: when would you believe a position?
:::

Write it for an engineer who has a PlutoSDR and has never seen an ADS-B receiver.

1. **The receiver.** Follow one message from the antenna to your table, and say what each block does to it. Say how you chose the RX gain and the Framer threshold.
2. **The aircraft.** List up to five aircraft you decoded, with the tracker's values beside yours and a screenshot of your running window. Explain where the two disagree, and why the tracker shows aircraft that you never heard.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **The trust.** Anyone can hear these messages, and nobody signs them. A new aircraft appears in your table, close and low. With only your own receiver, say what you could check before you believed its position, and how a careful forger would pass your check.

Attach your `.grc` file, and include a screenshot of the flowgraph in the report. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Leave gr-adsb out at first. Get the PlutoSDR's power onto a Time Sink, and look for short spikes over about 20 ms. Add the decoder after you can see messages.
- **I see no spikes.** Move the antenna to a window or outside before you change anything else, because these signals don't bend around a building. Then raise the RX gain.
- **It finds bursts, but almost none decode.** Look at where the Framer threshold sits on your power plot, compared with the noise between messages. Your AGC changes that noise level, so the class setting may be wrong for your signal.
- **An aircraft has no position, or no callsign.** They come in different messages. Think about how many messages a position takes, and wait.
- **The table stays empty, but the console prints aircraft.** GRC may have renamed the table when you pasted it. The Function Probes look for it by name.
- **Every aircraft is a little behind the tracker, or ahead of it.** Work out how far an airliner flies in 20 seconds.
- **I hear no aircraft at all.** On the Air, below, has two ways to finish.
::::

::::{frame} On the Air
:::{present}
- **Receive only** at 1090 MHz. Never transmit there.
- No aircraft today? Use the class recording.
- Or fly your own, by cable, at 915 MHz.
:::

Aircraft avoid each other with the messages at 1090 MHz, so nothing in this course transmits there.

If no aircraft decode from two different places, finish with one of these, and say in your report which one you used. Compare your table with the `AIRCRAFT` list in the generator instead of the tracker.

- **The recording.** Run `L18-adsb-tx.grc` once to write it. Then put a SigMF Source and a Throttle in place of your PlutoSDR Source, and leave the rest of your receiver as it is.
- **Your own aircraft.** Add an aircraft to the `AIRCRAFT` list in `L18-adsb-tx-pluto.grc`, and send it at 915 MHz while I am in the room. Connect one PlutoSDR's TX port to a second one's RX port with a short SMA cable, and no antenna. Start at 60 dB of TX attenuation, and never go below 30 dB. Use two Plutos: on one, the receiver may sample every pulse near its edge, and then nothing decodes.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L18_ADSB_blank.pdf" target="_blank" rel="noopener">Assignment 18 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L18-adsb-rx.grc" download>L18-adsb-rx.grc</a>: the class receiver, for its Aircraft Table, Function Probes, and labels.
- <a class="doc-link" href="../../grc/L18-adsb-tx.grc" download>L18-adsb-tx.grc</a> and <a class="doc-link" href="../../grc/L18-adsb-tx-pluto.grc" download>L18-adsb-tx-pluto.grc</a>: the simulated aircraft, for a day with none overhead.
::::

::::{frame} What's Next
:::{present}
- Lesson 19 receives AIS, the ships' version of ADS-B.
- It uses FM in place of pulses, so its receiver needs a demodulator.
:::

Turn in your report before Lesson 19, and keep your flowgraph. A live map of local aircraft could be a final project.
::::
