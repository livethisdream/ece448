---
frame_view: true
---

# Assignment 14 — HD Radio

::::{frame}
:class: title-frame

<h1 class="frame-title">HD Radio</h1>

<div class="title-rule"></div>

Demodulate one digital subcarrier of a real station, and find HD Radio on the air.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 14
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'; counter-reset: lo 2">
  <li>I can describe how HD Radio works and demodulate an HD Radio signal.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L14-lab-job.svg"
     alt="Four stages joined by arrows: the spectrum of an HD Radio station, with one purple subcarrier marked in the upper digital sideband; a box labeled class flowgraph; a teal box labeled your blocks; and an empty constellation plot with a question mark, labeled what it sends"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- Start from the class flowgraph.
- Pull out <span class="q1">one subcarrier</span>, and plot what it sends.
- Use a few <span class="q2">standard blocks</span>.
- Then find a live station with your PlutoSDR.
:::

In class, `L14-hd-demod.grc` separated KUT into its subcarriers and plotted hundreds of them on top of one another. In the assignment you follow one. Choose a data subcarrier, and add the blocks that turn it from one point per symbol into clear clusters on a plot of its own. A slider picks the subcarrier while the flowgraph runs, and the same blocks have to work on a reference subcarrier too.

Build it from standard GNU Radio blocks, with no new Python. Everything the class flowgraph already does stays as it is.

Then go on the air. Find a local station that carries HD Radio, and show its digital sidebands with `L14-hd-find.grc` and your PlutoSDR. For a bonus, demodulate one of that station's subcarriers with your flowgraph.

Nothing in this assignment transmits.
::::

::::{frame} What You Turn In
:::{present}
A two-page report and your flowgraph:

1. **The receiver**, antenna to plot.
2. **The proof**: a data subcarrier and a reference.
3. **The live station**.
4. **What didn't work**.
5. **The edge of coverage**: analog and digital.
:::

Write it for an engineer who knows GNU Radio and has never looked at HD Radio.

1. **The receiver.** Follow your subcarrier from the station's antenna to your plot. Say what each stage does to the signal, the class's as well as yours, and why the receiver needs it.
2. **The proof.** Show your plot for one data subcarrier of KUT and for the reference nearest to it. Say what each one sends, and how the plot shows it.
3. **The live station.** Name the station and its frequency, include a screenshot of its digital sidebands, and say how you know that they are HD Radio. If you try the bonus, show that plot here.
4. **What didn't work.** Describe at least one wrong turn and how you found out.
5. **The edge of coverage.** One FM channel carries the same program, HD1, in analog and in digital at once, while HD2 is digital only. Describe what a listener hears on each one while driving out of range, and explain why. Then say what the station and its listeners gain from sending HD1 both ways.

Include a screenshot of your blocks, and end with a documentation statement. Attach your `.grc` file to the report, and also upload it to the autograder.

The assignment is graded 1 or 0. It earns the 1 when all five parts are there, your evidence supports what you say, and your flowgraph passes the autograder. You may revise it after my feedback. The bonus doesn't change the 1.
::::

::::{frame} Before You Upload
:::{present}
- Your slider's ID is `subcarrier`, and it runs from −546 to 546.
- The block that feeds your plot has the ID `compare`.
- The class blocks still run.
- The PlutoSDR Source is off.
:::

The autograder plays a station of its own through your flowgraph, moves your slider, and looks at the points that come out of `compare`. It finds your slider and that block by name, so type both IDs exactly as shown. The slider is a QT GUI Range with its Type set to int, and the plot is a QT GUI Constellation Sink. `compare` has to put out one complex point at a time, not a vector.

Leave the FFT block connected to NRSC-5 Subcarriers. If you tried the bonus, turn the File Source and the six blocks after it back on before you upload.

Upload one `.grc` file, and not the recording. The autograder tells you what it measured, you need all 30 of its points, and you can submit as many times as you like before the deadline.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Get one subcarrier out first, with its number typed into a block. For every symbol, the FFT block puts out 4096 points, one for each subcarrier, and you want one of the 4096. Add the slider after that works.
- **My arrow from the FFT block is red.** The FFT block puts out a whole symbol as one vector, and your block probably expects single points. Look for a block that changes one into the other.
- **My points are almost at zero.** You are probably reading an empty subcarrier. The FFT block has Shift set to Yes, so subcarrier 0 is in the middle of its 4096 points, not at the start.
- **My points make a ring.** The channel and the leftover tuning error turn the subcarrier's phase a little with every symbol. The references have the same problem, and "22 Spikes Are the References" in Lesson 14 shows how the class receiver removes it.
- **Every subcarrier gives me the same single cluster.** Look at what reaches the two inputs of your comparison, and ask whether they are different symbols.
- **I can't find my plot, or it is empty.** It may be below the class plots, so scroll down. The points may also be much larger than the ones in the class plots, so turn on Autoscale.
- **I see the station on the air, but no flat bands beside it.** Many stations don't carry HD Radio, so start from the station list at hdradio.com. Then move the antenna to a window, and try the gain both higher and lower.
- **Bonus: the wrong kind of subcarrier shows up.** The PlutoSDR's tuning error can move every subcarrier by the same whole number. The class flowgraph shows that number. The bonus has been run only on a simulated station, so expect to troubleshoot it.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph and write the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L14_HDRadio_blank.pdf" target="_blank" rel="noopener">Assignment 14 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L14-hd-demod.grc" download>L14-hd-demod.grc</a>: the class flowgraph you start from. Save your own copy.
- <a class="doc-link" href="https://github.com/theori-io/nrsc5/raw/master/support/sample.xz" download>sample.xz</a> and <a class="doc-link" href="../../grc/L14-kut.sigmf-meta" download>L14-kut.sigmf-meta</a>: the KUT recording from class. Unpack `sample.xz` with `xz -d` or 7-Zip, rename the result `L14-kut.sigmf-data`, and keep both files in the same folder as your flowgraph.
- <a class="doc-link" href="../../grc/L14-hd-find.grc" download>L14-hd-find.grc</a>: the finder from class, for the live station.
- <a href="https://hdradio.com/stations/" target="_blank" rel="noopener">hdradio.com station list</a>
::::

::::{frame} What's Next
:::{present}
- Lesson 15 recovers a carrier's phase and symbol timing with no prefix and no references.
- Lesson 20 returns to OFDM, with QAM on each subcarrier.
:::

Turn in your report before Lesson 15. HD Radio sends a cyclic prefix and references to help its receiver. A single mPSK carrier has neither, so Lesson 15's receiver recovers the phase and the timing from the data itself.
::::
