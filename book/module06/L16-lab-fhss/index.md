---
frame_view: true
---

# Assignment 16 — Hunt the Hopper

::::{frame}
:class: title-frame

<h1 class="frame-title">Hunt the Hopper</h1>

<div class="title-rule"></div>

Build a jammer that beats the hopping link, then change the link to beat your jammer.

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
     alt="Top row: the class link, then your jammer, in purple, which finds each hop, then its text stops. Bottom row: the link plus your escape, in purple, then your jammer, which now misses, then its text gets through."
     style="max-width: 940px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- In class, hopping beat a jammer stuck on one channel.
- Change sides: build a <span class="q1">jammer</span> that finds each hop and jumps on it, until the link's text stops.
- Then change the link so its text gets past your own jammer.
:::

In class the hopping link won: a jammer parked on one channel took only 1 hop in 8. Today you take the other side, and then take it back.

First, **attack**. Build a jammer that listens to the link, finds the channel it is on right now, and puts a tone there before the packet gets through. Follow the hops and the link stops; that is a **follower**, and it is what hopping is really up against. Then, **escape**: change the transmitter and receiver, keeping the hopping, so the text gets through your own follower again. The idea you are looking for is a race, between how fast your jammer finds a hop and how long the link stays on it.

Build the attack in `L16-fhss-link.grc`, with no radio, then prove both halves through the cable, as On the Air says. The whole class flowgraph, Hop Sync included, is yours to use and to change.
::::

::::{frame} The Rules of the Fight
:::{present}
- Your jammer is no stronger than the link's own signal.
- It switches on only after the link has locked.
- One transmitter: the jammer rides out with the link, so it hears the hops perfectly.
:::

Three rules keep this a fair fight rather than brute force, and your report has to stay inside them.

Your jammer's tone is no stronger than the link's signal, so you cannot simply drown the whole band; a jammer that beats the link with less power than the link uses is the interesting one. It stays off until the Receiver label reads "locked", so you are jamming a working link, not stopping it from ever starting. And because you have one PlutoSDR, your jammer reads the link's transmit stream inside the flowgraph and its tone leaves the same antenna port. That gives it perfect ears, better than a real jammer across the room would have; say so in your report, and say what a real jammer would lose.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraphs:

1. **The jammer**, and how fast it finds a hop.
2. **The attack**: the text, before and after.
3. **The escape**: your change, and why.
4. **What didn't work**.
5. **The rematch**.
:::

Write it for an engineer who runs a hopping link and wants to know whether hopping is enough.

1. **The jammer.** Follow the signal through it: how it finds the hop the link is on, and how long that takes. Give the hop time it has to beat.
2. **The attack.** Show the Received label with your jammer off and then on, and the Packets label for each. The text has to stop.
3. **The escape.** Name the one change you made to the link, and keep it modest. Explain why it gets the text past a follower that still hears every hop, and show the Received and Packets labels with the jammer on.
4. **What didn't work.** Describe at least one attack or escape that failed, and how you found out.
5. **The rematch.** What would your jammer need to beat the escape? And for each step your escape took, what did the link give up to take it?

Attach your `.grc` files, and include a screenshot of each. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all five parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start on the jammer.** You already have a block that turns a signal into its frequency, and one that turns a frequency into a tone. Put them back to back and you have a follower.
- **My jammer is always one hop behind.** It is: it hears a hop, then acts. Measure that delay against the 240 ms hop. A shorter measurement is a faster jammer.
- **My jammer lands near the hop but not on it.** Check the frequency it measures against the hop's actual channel. A wide measurement window averages across a hop boundary.
- **My jammer kills the link, but only with more power than the link uses.** That breaks the power rule. Make it land more exactly, or act sooner, instead of louder.
- **I can't get the text through my own jammer.** A follower chases one thing. Give it two to chase, or leave each hop before it arrives. Each has a downside; work out what it is.
- **My escape works with the jammer off but not on.** Then it is not beating the jammer, only the noise. Turn the jammer on while you tune it.
::::

::::{frame} On the Air
:::{present}
- Pluto to Pluto's own RX, by cable, at 915 MHz.
- Start at 60 dB of attenuation. Never below 30 dB.
- Jam only into the cable, never over the air.
:::

Develop with no radio in `L16-fhss-link.grc`. For the proof, run `L16-fhss-pluto.grc` with your jammer and escape added, transmitting from the Pluto's TX port through a cable into its own RX port, with no antenna. Transmit only while I am in the room.

Use the TX attenuation slider as it is, from 30 to 89 dB, starting at 60. A Pluto's input is rated to only a few dBm. Never jam over the air, not even at low power: deliberately interfering with a radio link is a federal crime, and the cable keeps your jammer where it belongs.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L16_FHSS_blank.pdf" target="_blank" rel="noopener">Assignment 16 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L16-fhss-link.grc" download>L16-fhss-link.grc</a>: the whole link, no radio, where you build and test the attack and the escape.
- <a class="doc-link" href="../../grc/L16-fhss-pluto.grc" download>L16-fhss-pluto.grc</a>: the same link on one PlutoSDR, for the cable proof. Needs a PlutoSDR.
::::

::::{frame} What's Next
:::{present}
- Lesson 17 starts from a signal nobody has described to us.
- We work out its modulation, its symbol rate, and its bits.
:::

Turn in your report before Lesson 17. You have now built both ends and the jammer between them. In Lesson 17 we meet a signal with no flowgraph at all, and work out what it is.
::::
