---
frame_view: true
---

# Assignment 11 — Signal Gate

::::{frame}
:class: title-frame

<h1 class="frame-title">Signal Gate</h1>

<div class="title-rule"></div>

Write a block that passes a signal when one is there, and outputs zeros when it isn't.

Module 5: Custom Blocks & Midterm · Assignment 11
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '5'">
  <li>I can create a GNU Radio out-of-tree (OOT) module and add a custom Python block to it.</li>
  <li>I can implement a custom signal-processing block from scratch and integrate it into a GNU Radio flowgraph.</li>
</ol>
::::

::::{frame} Your Job
:::{present}
<img src="../../viz/img/L11-lab-job.svg"
     alt="A keyed tone with noise around it goes into a box marked your gate, in purple. The same tone comes out, with a flat line at zero where there was only noise."
     style="max-width: 900px; width: 100%; display: block; margin: 0 auto;">
:::
:::{present}
- The Energy Detector tells us when a signal is there.
- Write a <span class="q1">gate</span> that uses that decision on the signal itself.
- Then put it in a module of your own.
:::

Start from the Energy Detector we wrote in class. It already measures the power and decides on or off, but it never passes the signal along.

One thing changes. The Energy Detector is a decimator: it takes in many samples and makes one output. Your gate is a sync block. A complex sample goes in, and a complex sample comes out, at the same rate. The next block in a receiver then gets the same signal it always did, without the noise in between.

GNU Radio has a block that does nearly this job, the **Power Squelch**, and we use it in Lesson 19. Run it beside yours if you want something to compare with.
::::

::::{frame} What You Start With
:::{present}
<img src="../../viz/img/L11-gate-start.png"
     alt="The starter flowgraph running. The top plot has three traces: In, a keyed tone in noise; Sent, the keying; and Out, which matches In. The lower plot is the power, about 1 dB in the marks and minus 6 dB between them, with the on level and the off level between the two."
     style="max-width: min(560px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{present}
- `L11-gate.grc` sends "ECE" in noise.
- Its Signal Gate only copies In to Out, for now.
- You write its `work()`.
:::

The Signal Gate is an Embedded Python Block. It already has the Energy Detector's three settings: the number of samples to average, the threshold, and the hysteresis. The sliders at the top of the window set the last two. When your gate works, Out goes flat between the marks.

The Power plot comes from the Energy Detector itself, so you can see the two levels against the signal and the noise. They open at values that work.
::::

::::{frame} Checkpoints
:::{present}
1. **The gate works** in `L11-gate.grc`. Out has every mark, and a flat line between them.
2. **The gate is yours to reuse.** It runs from your own module, `gr-gate`, and passes a short test you wrote.
:::

Finish the first checkpoint before you start the second. A block is much quicker to fix inside GRC than inside a module.

For the second, your test needs to check two things: zeros come out when only noise goes in, and the signal comes out when a signal goes in. Then swap your module's block into `L11-gate.grc` and run it again. The next frame has the commands.
::::

::::{frame} Making the Module
:class: read-only

Lesson 11 has the details. This is the short version, from the radioconda prompt.

1. **Make the module and the block.** Answer the questions it asks, and say yes to the Python QA code, which is your test.

    ```sh
    gr_modtool newmod gate
    cd gr-gate
    gr_modtool add -t sync -l python signal_gate
    ```

    When it asks for the argument list, give it this:

    ```python
    avg=128, threshold_db=-2.5, hysteresis_db=1.5
    ```
2. **Fill in the three files.** Your class goes in `python/gate/signal_gate.py`, renamed from `blk` to `signal_gate`. Your test goes in `python/gate/qa_signal_gate.py`. The labels, parameters, ports, and callbacks go in `grc/gate_signal_gate.block.yml`.
3. **Check the file list.** Open `python/gate/CMakeLists.txt` and find the `gr_python_install` line. It has to read `FILES __init__.py signal_gate.py`. Some versions of GNU Radio leave your file out.
4. **Build, test, and install.**

    ```sh
    mkdir build && cd build
    cmake -G Ninja \
      -DCMAKE_INSTALL_PREFIX=${CONDA_PREFIX} \
      -DCMAKE_PREFIX_PATH=${CONDA_PREFIX} ..
    cmake --build .
    ctest --output-on-failure
    cmake --install .
    ```

    On Ubuntu's own GNU Radio, use `cmake ..`, `make`, `ctest --output-on-failure`, and `sudo make install`.
5. **Restart GRC.** It reads its list of blocks only when it starts.

These problems can take an evening to find:

- **The test passes, but the flowgraph stops with `ModuleNotFoundError`.** Your file is missing from the list in step 3. The test uses the build folder, so it can't catch this.
- **You fixed the code, and nothing changed.** Run `cmake --build .` again before `ctest`, and install again before you run GRC.
- **The test ends in `Segmentation fault`.** Give your block a name before you connect it: `gate = signal_gate(...)`, then connect `gate`. Without the name, Python deletes the block while GNU Radio is still using it.
- **The block isn't in GRC's list.** Restart GRC, and start it from the same prompt you installed from.
- **The sliders do nothing.** The YAML file needs a callback for each one, and your class needs the function that the callback calls.
- **You have Windows and no WSL2.** The build needs a compiler. Do the first checkpoint on your laptop. Then build your module on another cadet's Linux, Mac, or WSL2 laptop, and say so in your documentation statement.
::::

::::{frame} What You Turn In
:::{present}
A report, with your flowgraph and your module:

1. **The gate**, and how it works.
2. **The proof**: both checkpoints.
3. **What didn't work**.
4. **One dit**: what your gate does to it.
:::

Write it for an engineer who uses GNU Radio but has never written a block.

1. **The gate.** Follow the signal through your `work()`, from the samples that come in to the samples that go out. Say what your block has to remember from one call of `work()` to the next, and why.
2. **The proof.** Show the running flowgraph with your gate in it, the `ctest` output, and the flowgraph again with the block from your module. Say what your test checks.
3. **What didn't work.** Describe at least one wrong turn and how you found out.
4. **One dit.** Zoom in on a single dit until you can see where it starts and ends in all three traces. Compare Out with In and Sent, and explain each difference you find. Then suppose the next block needs the whole dit, and nothing but the dit. Describe how you would change your gate, and what that change does to the rest of the receiver.

Attach your `.grc` file and a zip of your `gr-gate` folder, without its `build` folder. End with a documentation statement. The assignment is graded 1 or 0. It earns the 1 when all four parts are there and your evidence supports what you say, and you may revise it after my feedback.
::::

::::{frame} If You're Stuck
:class: read-only

Try a problem on your own before you read its hint.

- **I don't know where to start.** Make `work()` output all zeros, and check that Out goes flat. Then pass the signal only when the power is high. The Energy Detector's `work()` shows how to measure the power and how to use the two levels.
- **I pasted in the Energy Detector, and GRC won't run.** It outputs floats, one for every 128 samples. The gate has to output complex samples, one for each sample that comes in.
- **`reshape` stops with an error.** GNU Radio gives `work()` whatever number of samples is ready, and that number may not divide by 128. Either keep a running average that you update with every sample, or look up `set_output_multiple()`.
- **Out comes in tiny pieces.** The power of one noise sample jumps around a lot. Look at how many samples you use for each decision.
- **Out opens and closes in the wrong places, and they change every time.** A call of `work()` can end anywhere, even in the middle of a mark. Look for something in a local variable that belongs in `self`.
- **Out is always open, or never opens.** Look at the Power plot. The on level and the off level both have to sit between the marks and the noise. If you moved the noise slider, move them too.
- **Out has junk in it where it should be flat.** GNU Radio reuses the output's memory. Set every output sample, including the zeros.
- **How do I zoom in?** Drag a box around one dit on the In and Out plot. Middle-click the plot and choose Stop to freeze it first.
::::

::::{frame} Brief
:class: read-only doc-links

**Generative AI: Level 3** (syllabus, Generative AI). Write the block, the test, and the report yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.

- <a class="doc-link" href="../../labs/ECE448_Lab_L11_CustomBlock_blank.pdf" target="_blank" rel="noopener">Assignment 11 brief (PDF)</a>: this page on one sheet.
- <a class="doc-link" href="../../grc/L11-gate.grc" download>L11-gate.grc</a>: the starter flowgraph, with the Signal Gate's `work()` for you to write. No hardware needed.
- <a class="doc-link" href="../../grc/L11-gr-ece448.zip" download>L11-gr-ece448.zip</a>: the module from class, with the Energy Detector, its YAML file, and its test.
- GNU Radio wiki: <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>.
::::

::::{frame} What's Next
:::{present}
- Lesson 12 receives Morse code.
- Its assignment is another block: one that turns the key into text.
:::

Turn in your report before Lesson 12, and keep your module. The block you write for Assignment 12 also makes its decisions as the samples come in, and it also has to remember things from one call of `work()` to the next.
::::
