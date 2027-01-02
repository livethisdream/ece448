---
frame_view: true
---

# Assignment 12 — CW

::::{frame}
:class: title-frame

<h1 class="frame-title">CW</h1>

<div class="title-rule"></div>

Build a CW decoder, and use it to copy a message sent through a PlutoSDR.

Module 6: Waveform Applications & RF Reverse Engineering · Assignment 12
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '6'">
  <li>I can transmit and receive CW (Morse) using GNU Radio and decode a received CW stream.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L12-lab-job.svg"
     alt="Six boxes in a loop. Along the top, your line goes to the Morse Keyer and then to the PlutoSDR's TX port. A cable at 915 MHz leads down to the PlutoSDR's RX port. Along the bottom, the receiver passes the key to your decoder, in purple. A dashed arrow leads from your decoder back up to your line, marked: the same?"
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- In class we built the sender and followed the receiver as far as the key.
- Build the <span class="q1">decoder</span> that turns the key into text.
- Send a line of your own through a PlutoSDR, and read it back.
:::

The CW Decoder in your two flowgraphs is empty, and you write it. Everything else works already. Start in `L12-cw-link.grc`, which simulates the radio and needs only your laptop. Once your decoder copies the message there, paste its code into the empty CW Decoder in `L12-cw-pluto.grc` and send a line of your own through a real radio.

In Assignment 11 you wrote a gate that opens and closes with the signal. This block is written the same way: it takes in samples as they arrive, and it remembers what it needs from one call of `work()` to the next.
::::

::::{frame} What Your Decoder Does
:::{present}
<img src="../../viz/img/L12-assignment-start.png"
     alt="The link flowgraph running with an empty decoder. The envelope sits near 0.64 in each mark and near 0.04 in each space, the key is a clean row of short and long pulses with short and long gaps between them, and the Received label reads: listening"
     style="max-width: min(560px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{present}
- The key arrives, the red trace. Text should come out.
- It copies any line, at any speed you set.
- It ignores the short changes that noise makes.
- An autograder checks all three.
:::

The key reaches `work()` as 1s and 0s, `self.samp_rate` of them a second. Your code adds the letters to `self.out`, with one space between words. The lesson's frame "The Decoder Measures Length" gives the rules for telling a dit from a dah, a letter from a word, and a real change from noise. The block already has the table `LETTERS`, which turns a string such as `.-` into `A`, and the function `text()`, which hands the last 60 characters of `self.out` to the Received label. The rest is up to you.

**The autograder.** Upload `L12-cw-link.grc`, with your decoder in it, to Assignment 12 on Gradescope, as often as you like. Upload that one file only, not the PlutoSDR flowgraph. The autograder sends lines you haven't seen, at several speeds, with the Sender speed and the Decoder speed always the same. It also turns the noise up to 3.5 with the threshold at 0.35. It counts spaces as well as letters, and it doesn't mind if the first few letters are wrong.

It finds things by name, so keep the block's ID, `epy_block_1`, the function name `text()`, and the variables `msg`, `wpm`, `rx_wpm`, `noise`, and `thr`.
::::

::::{frame} What You Turn In
:::{present}
A report, with your flowgraphs:

1. **The decoder**, and how it works.
2. **The proof**: your own line, through the PlutoSDR.
3. **What didn't work**.
4. **The human operator**: what a person does that your block doesn't.
:::

Write it for an engineer who knows GNU Radio but not Morse code.

1. **The decoder.** Follow one letter through your code, from the key to the Received label. Say what the decoder has to remember from one call of `work()` to the next, and why.
2. **The proof.** Show a screenshot of `L12-cw-pluto.grc` with the line you typed and the same line in the Received label. Send something other than `USAFA ECE 448`.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **The human operator.** In class, noise made our decoder print `USAFS ECE 447`. A skilled operator, listening to the same signal, can often copy what a decoder like yours can't. What does the person use that your block doesn't? Pick one of those things and describe how you would build it into the decoder. Then describe a message that your new decoder would get wrong and the old one would get right.

Attach both `.grc` files, and include a screenshot of the code you wrote. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when your decoder passes every check in the autograder, all four parts are there, and your evidence supports what you say. You may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Print how long each mark and each space lasts, and nothing else. Compare the list with the red trace, and pick out the U and the S of `USAFA` by eye. Your code has to do the same.
- **The label never leaves "(listening)".** Nothing has reached `self.out`. Check that the red trace is moving, then print what `work()` receives.
- **Letters break apart at random, even with no noise.** GNU Radio hands `work()` the key in pieces, and a mark can start in one call and end in the next. Look for something you keep in a local variable that belongs in `self`, as in Lesson 11.
- **All the letters of a word run together, or the text fills with spaces.** A letter ends while the key is still up, not when the next mark starts. Check when you decide it, and how many times.
- **It copies 20 WPM and nothing else.** Look at where you work out the length of a dit. The Decoder speed slider changes `self.wpm` while the flowgraph runs.
- **It stops partway with an error.** Noise can make a pattern that is not in `LETTERS`.
- **It fails only when I turn the noise up.** Zoom in on the red trace and look for a gap in the middle of a mark, or a spike in the middle of a space. Then think about what each one does to your count, not only to your list of dits and dahs.
- **It works in the simulation, but not on the PlutoSDR.** Look at the waterfall for the broken line at +5 kHz, then at the envelope. The threshold, drawn in red there, should sit halfway between the marks and the spaces. If you see no marks, raise the RX gain a little at a time.
::::

::::{frame} On the Air
:::{present}
- One PlutoSDR, its TX port to its own RX port, by cable, at 915 MHz.
- Start at 60 dB of attenuation. Never go below 30 dB.
- Transmit only while I am in the room.
:::

1. **Connect the cable.** With the PlutoSDR unplugged, connect its TX port to its RX port with a short SMA cable, and no antenna.
2. **Leave the slider's range alone.** The TX attenuation slider in `L12-cw-pluto.grc` runs from 30 to 89 dB and starts at 60. A Pluto's input is rated to only a few dBm, and the transmitter can put out more than that.
3. **Send your line.** Type it into the Message box and press Enter. Letters, digits, and simple punctuation work. Keep it under 25 characters, so the Received label can show it whole.
4. **Finish.** Stop the flowgraph and unplug the PlutoSDR before you disconnect the cable.

<img src="../../viz/img/L12-pluto-sim.png"
     alt="L12-cw-pluto.grc run in simulation, labeled SIMULATED on the figure, with a model of the cable in place of the PlutoSDR: the waterfall shows the keyed carrier at plus 5 kHz, the envelope sits near 0.64 during marks and near 0.01 between them, the red threshold line sits halfway at 0.33, and the Received label repeats USAFA ECE 448"
     style="max-width: 720px; width: 100%; display: block; margin: 12px auto;">

The figure shows a working link. It is a simulation, with a model of the cable in place of the radio. Your levels may differ a little from these, so set the threshold from your own envelope.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Write the decoder and the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L12_CW_blank.pdf" target="_blank" rel="noopener">Assignment 12 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L12-cw-link.grc" download>L12-cw-link.grc</a>: the link from class, with an empty CW Decoder. No hardware needed.
- <a class="doc-link" href="../../grc/L12-cw-pluto.grc" download>L12-cw-pluto.grc</a>: the same link through a PlutoSDR and a cable, also with an empty CW Decoder.
- GNU Radio wiki: <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>.
::::

::::{frame} What's Next
:::{present}
- Lesson 13 decodes DTMF, two tones at a time.
- Lesson 17 receives other on-off keyed signals: remotes.
:::

Turn in your report before Lesson 13. A telephone keypad sends two tones for each key, so the receiver has to find which two of eight are present. In Lesson 17 we come back to on-off keying, because many remotes key a carrier the way today's sender does.
::::
