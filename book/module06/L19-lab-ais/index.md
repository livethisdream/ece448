---
frame_view: true
---

# Assignment 19 — Find the Ships

::::{frame}
:class: title-frame

<h1 class="frame-title">Find the Ships</h1>

<div class="title-rule"></div>

Build an AIS receiver for a recording you have not seen, and list every ship in it.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 19
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 7">
  <li>I can receive and decode AIS messages from marine vessels.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L19-lab-job.svg"
     alt="A waterfall of the new recording, labeled Simulated, with short bursts in two columns. An arrow leads from it to a box that reads: your receiver, in purple, and then to a box that reads: every ship?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Here is a new recording, from another harbor.
- The class settings don't fit it. Work out the ones that do.
- Build the <span class="q1">receiver</span>, and list every ship.
:::

In class we decoded four ships off Norfolk. This recording comes from a different harbor, at a different sample rate and a different center frequency. It runs for 5 seconds and then repeats.

Start from an empty canvas. You may copy the AIS Decoder, with its Function Probes and its labels, from `L19-ais-rx.grc`. The chain in front of it, from the recording to the bits on both channels, is yours to build and to set. How you get there is up to you.

The recording is simulated, made by a GNU Radio flowgraph and not captured from an antenna. Nothing in this assignment transmits. Never transmit on the AIS channels, because ships use them to avoid each other.
::::

::::{frame} What You Turn In
:::{present}
A two-page report, with your flowgraph:

1. **The receiver**, and how you found its settings.
2. **The ships**, and how you know you have them all.
3. **What didn't work**.
4. **The sharing**: two channels, and nobody in charge.
:::

Write it for an engineer who has a recording from some other harbor and wants to build a receiver for it.

1. **The receiver.** Follow one burst from the recording to the bits, and say what each block does to it. Show how you worked out every setting that differs from the class receiver's.
2. **The ships.** Name the harbor. List every ship with its name, its number, its flag, where it is, how fast it is moving, and where it is going. Then give the evidence that you found them all.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **The sharing.** Dozens of ships share these two channels, and no controller tells them when to send. Explain how that works. Then suppose one ship's clock is off by half a slot: say what goes wrong, for that ship and for the others, and who would notice.

Attach your `.grc` file, and include a screenshot of the flowgraph and one of the running window. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Open the recording's `.sigmf-meta` file in a text editor. Then put the recording on a waterfall that shows the true frequencies, and find the two channels.
- **I see bursts, but nothing decodes.** Look at the output of your FM demodulator during one burst. If you can't see the training bits, the problem is before the demodulator. If you can, count the samples in one bit.
- **Many frames fail the CRC.** Look at the demodulator between bursts. Noise there throws the timing off for the next burst.
- **I get ships with no names.** A name and a position come in different messages, and a name takes a longer one. Ask which of those messages you are losing, and why.
- **I don't know how to prove I found them all.** Change the squelch, and watch who comes and goes. Compare the bursts you can see with the frames you decode.
- **Where do I find the flag and the destination?** The flag is in the ship's number. The destination prints in the GRC console, not in the table.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraphs, write the code, and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L19_AIS_blank.pdf" target="_blank" rel="noopener">Assignment 19 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L19-lab-ais.sigmf-data" download>L19-lab-ais.sigmf-data</a> and <a class="doc-link" href="../../grc/L19-lab-ais.sigmf-meta" download>L19-lab-ais.sigmf-meta</a>: the new recording, 7.7 MB. Keep the two files in the same folder as your flowgraph.
- <a class="doc-link" href="../../grc/L19-ais-rx.grc" download>L19-ais-rx.grc</a>: the class receiver, for its AIS Decoder, Function Probes, and labels.
- <a href="https://www.itu.int/en/ITU-R/terrestrial/fmd/Pages/mid.aspx" target="_blank" rel="noopener">ITU table of Maritime Identification Digits</a>: which country each number belongs to.
::::

::::{frame} What's Next
:::{present}
- Lesson 20 turns to QAM and OFDM.
- They carry more bits in each symbol than anything we have decoded so far.
:::

Turn in your report before Lesson 20, and keep your flowgraph. On a coast, the same receiver runs on your PlutoSDR, and it could start a final project.
::::
