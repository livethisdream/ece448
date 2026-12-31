---
frame_view: true
---

# Assignment 16 — Follow the Hopper

::::{frame}
:class: title-frame

<h1 class="frame-title">Follow the Hopper</h1>

<div class="title-rule"></div>

Find the order of a hopping transmitter, and build the receiver that follows it.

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
     alt="Part of the recording's waterfall, labeled Simulated, with short dashes that jump from channel to channel. An arrow leads from it to a box that reads: your receiver, in purple, and then to a box that reads: the message?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Here is a hopper. You don't have its key.
- Find its channels, its hop time, and its order.
- Build a <span class="q1">receiver</span> that follows it, and read the message.
:::

In class both ends of the link made the same hop sequence from the same key. This recording comes from a different hopper, with different channels, a different hop time, and an order that I wrote by hand, so no key will give it to you. You have to read it from the recording.

Each hop carries one packet, and its contents are the same kind as in class: FSK at 1000 baud with a 1 kHz deviation, the same access code and header, and 2 guard bytes at each end. The message is several lines of text, spread over many packets.

Start from an empty canvas. You may copy the FSK receiver from `L16-fhss-link.grc`, from its Low Pass Filter to its Repack Bits. Don't use Hop Sync or its code. The part that finds and follows the hops is yours to build from standard blocks, and how you get there is up to you.

The recording runs for about 12 seconds. Its end joins its beginning, so the hops stay in step when it repeats. It is simulated, not captured from an antenna, and nothing in this assignment transmits.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraph:

1. **The hopper**, and how you read it.
2. **The receiver**, and how it stays in step.
3. **The message**, whole, then from one channel.
4. **What didn't work**.
5. **The protection** hopping gave.
:::

Write it for an engineer who has a recording of some other hopper and wants to follow it.

1. **The hopper.** Give its channels, its hop time, and its repeating order. Show the plots you read them from, and say how you know the order repeats.
2. **The receiver.** Follow one hop from the recording to the bits, and say what each block does to it. Explain how you lined your hops up with the transmitter's, and why they stay lined up.
3. **The message.** Give the whole text. Then keep your receiver on one channel, and show what it reads.
4. **What didn't work.** Describe at least one wrong turn and how you found out.
5. **The protection.** You read this hopper's order from a recording, with no key. Say what its hopping still protects it from, and what it doesn't. Then say what the transmitter would have to change so that you couldn't follow it, and what its own receiver would need after that change.

Attach your `.grc` file, and include a screenshot of the flowgraph and one of the running window. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all five parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Open the recording's `.sigmf-meta` file in a text editor for its sample rate. Then play the recording into a waterfall with a SigMF Source and a Throttle, and write down the channels.
- **The dashes go by too fast to read.** Play the recording slower, or plot its frequency against time. You already know a block that turns frequency into a number.
- **I can't tell which hop is first.** The order is a loop, so any hop can be first on your list. What matters is when that hop starts in the recording.
- **After my mixer, the signal still jumps around.** Look at one stretch of it. If every hop lands in the wrong place, your hops start at the wrong time. If the same hops go wrong in every cycle, look at your list.
- **It starts out steady and then breaks up.** Your hop time is a little off, and the error adds up with every hop. Measure over many hops and divide. At 1000 baud, a hop also holds a whole number of bytes.
- **The trace is steady, but nothing decodes.** The class receiver was set for a different sample rate, so check every setting that depends on it. Then check that the trace is centered on 0 Hz: the two FSK tones belong on either side of it.
- **The packets go by one at a time.** Save the bytes with a File Sink, and open the file in a text editor.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L16_FHSS_blank.pdf" target="_blank" rel="noopener">Assignment 16 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L16-unknown-hopper.sigmf-data" download>L16-unknown-hopper.sigmf-data</a> and <a class="doc-link" href="../../grc/L16-unknown-hopper.sigmf-meta" download>L16-unknown-hopper.sigmf-meta</a>: the recording, 6.2 MB. Keep the two files in the same folder as your flowgraph.
- <a class="doc-link" href="../../grc/L16-fhss-link.grc" download>L16-fhss-link.grc</a>: the class link, for its FSK receiver.
::::

::::{frame} What's Next
:::{present}
- Lesson 17 starts from a signal nobody has described to us.
- We work out its modulation, its symbol rate, and its bits.
:::

Turn in your report before Lesson 17. Here you knew the packets and had to find the hops. In Lesson 17 we work out the packets too.
::::
