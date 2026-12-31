---
frame_view: true
---

# Assignment 16 — Hunt the Hopper

::::{frame}
:class: title-frame

<h1 class="frame-title">Hunt the Hopper</h1>

<div class="title-rule"></div>

Build an interferer that stops the hopping link, then change the link to get past it.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 16
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 4">
  <li>I can implement FHSS transmission and reception, including hop-sequence synchronization.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L16-lab-job.svg"
     alt="Top row: the class link, then your interferer, in purple, which finds each hop, then its text stops. Bottom row: the link plus your escape, in purple, then your interferer, which now misses, then its text gets through."
     style="max-width: 940px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- In class, hopping beat interference stuck on one channel.
- Change sides: build a <span class="q1">interferer</span> that finds each hop and jumps on it, until the link's text stops.
- Then change the link so its text gets past your own interferer.
:::

In class the hopping link won: a jammer parked on one channel took only 1 hop in 8. In this assignment you take the other side, and then you switch back. Here we call it an **interferer**. It is simulated, for educational purposes only.

First, build an interferer that listens to the link, finds the channel it is on right now, and puts a tone there before the packet gets through. It is called a **follower**, and it stops the link. Then **escape**: change the link, but keep it hopping, so that its text gets past your own follower. Think about how long your interferer takes to find a hop, how long the link stays there, and what the interferer is listening for.

Build both halves in `L16-fhss-link.grc`, with no radio, then prove them through a cable. The whole class flowgraph, Hop Sync included, is yours to use and to change.
::::

::::{frame} The Rules
:::{present}
- The interferer is **simulated, for educational purposes only**.
- It is no stronger than the link's own signal.
- It switches on only after the link has locked.
:::

The interferer is a few blocks in your flowgraph, not a second radio. It adds its tone to the link's signal in software, and the sum goes from your Pluto into a cable and straight back. Nothing goes over the air.

Its tone is no stronger than everything the link sends, so you can't win by drowning the whole band. It stays off until the Receiver label reads "locked", so you interfere with a working link and don't just stop it from starting.

Your interferer reads the link's signal inside the flowgraph, so it hears every hop perfectly. An interferer across the room would not. Say in your report what it would lose.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraphs:

1. **The interferer**, and how fast it finds a hop.
2. **The interference**: the text, before and after.
3. **The escape**: your change, and why.
4. **What didn't work**.
5. **The rematch**.
:::

Write it for an engineer who runs a hopping link and wants to know whether hopping is enough.

1. **The interferer.** Follow the signal through it: how it finds the hop the link is on, and how long that takes. Give the hop time it has to beat.
2. **The interference.** Show the Received label with your interferer off and then on, and the Packets label for each. The text has to stop.
3. **The escape.** Name the one change you made to the link, and keep it modest. Explain why it gets the text past a follower that still hears every hop, and show the Received and Packets labels with the interferer on.
4. **What didn't work.** Describe at least one interferer or escape that failed, and how you found out.
5. **The rematch.** What would your interferer need to beat the escape? And for each step your escape took, what did the link give up to take it?

Attach your `.grc` files, and include a screenshot of each. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all five parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start on the interferer.** You already have a block that turns a signal into its frequency, and one that turns a frequency into a tone. Put them back to back and you have a follower.
- **My interferer is always late to the hop.** It has to be: it hears a hop, then acts. Compare that delay with the 240 ms hop. A shorter measurement is a faster interferer.
- **My interferer lands near the hop but not on it.** Check the frequency it measures against the hop's actual channel. A wide measurement window averages across a hop boundary.
- **My interferer kills the link, but only with more power than the link uses.** That breaks the power rule. Make it land more exactly, or act sooner, instead of louder.
- **I can't get the text through my own interferer.** A follower chases one thing. Give it two to chase, or leave each hop before it arrives. Each has a downside; work out what it is.
- **My escape keeps the link from locking.** Hop Sync waits for power to appear on the channel of hop 0. Something you added may be landing there first.
- **The text is wrong through the cable, even with the interferer off.** The receiver may be overloaded. Lower the RX gain.
- **My escape works with the interferer off but not on.** Then it is not beating the interferer, only the noise. Turn the interferer on while you tune it.
::::

::::{frame} By Cable Only
:::{present}
- One Pluto: its TX port to its own RX port, by cable, with no antenna.
- 915 MHz. Start at 60 dB of attenuation, never below 30 dB.
- Nothing goes over the air, at any power.
:::

1. **Build it with no radio.** Get both halves working in `L16-fhss-link.grc` first.
2. **Connect the cable.** With the Pluto unplugged, connect its TX port to its RX port with a short SMA cable.
3. **Run the proof.** Add your interferer and your escape to `L16-fhss-pluto.grc`, before the signal reaches the PlutoSDR Sink. Leave the TX attenuation slider as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm. Transmit only while I am in the room.
4. **Finish.** Stop the flowgraph and unplug the Pluto before you disconnect the cable.

Never run an interferer over the air, not even at low power. Interfering with a radio link on purpose is a federal crime.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L16_FHSS_blank.pdf" target="_blank" rel="noopener">Assignment 16 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L16-fhss-link.grc" download>L16-fhss-link.grc</a>: the whole link, no radio, where you build and test both halves.
- <a class="doc-link" href="../../grc/L16-fhss-pluto.grc" download>L16-fhss-pluto.grc</a>: the same link on one PlutoSDR, for the cable proof. Needs a PlutoSDR.
::::

::::{frame} What's Next
:::{present}
- Lesson 17 starts from a signal nobody has described to us.
- We work out its modulation, its symbol rate, and its bits.
:::

Turn in your report before Lesson 17. You have now worked both sides of a hopping link. In Lesson 17 we meet a signal with no flowgraph at all, and work out what it is.
::::
