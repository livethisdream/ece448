---
frame_view: true
---

# L11 - Out-of-Tree Modules and Custom Blocks

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">Out-of-Tree Modules and Custom Blocks</h1>

<div class="title-rule"></div>

Today we write a GNU Radio block of our own, one that turns a keyed carrier into a key, and package it as a module.

Module 5: Custom Blocks & Midterm · Lesson 11

<div class="title-hero"><img src="../../viz/img/L11-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '5'">
  <li>I can create a GNU Radio out-of-tree (OOT) module and add a custom Python block to it.</li>
  <li>I can implement a custom signal-processing block from scratch and integrate it into a GNU Radio flowgraph.</li>
</ol>
::::

::::{frame} Turn a Keyed Carrier into a Key
:::{present}
<img src="../../viz/img/L11-keyed-clean.png"
     alt="The L11 keyed-carrier flowgraph running at noise amplitude 0.1, threshold minus 10 dB, and hysteresis 3 dB: the Power plot steps between 0 dB and about minus 20 dB in the pattern of Morse ECE, with the on level dashed at minus 10 dB and the off level at minus 13 dB; the Key plot shows the detected key, which follows the keying the flowgraph sent exactly"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} A 1 kHz tone switches on and off in Morse code. It spells "ECE", in noise.
:::
:::{step} The Power plot reads 0 dB while the tone is on, and about $-20$ dB while it is off.
:::
:::{step} Our block turns that into a **key**: 1 while the carrier is on, and 0 while it is off.
:::
:::{takeaway}
No single block in GNU Radio's library makes this key, so we write one, the **Energy Detector**.
:::

The figure is today's flowgraph, `L11-keyed-carrier.grc`, running with its sliders at the noise amplitude, threshold, and hysteresis they start at: 0.1, $-10$ dB, and 3 dB. The picture shows its two plots. A 1 kHz tone at 32 kHz sampling switches on and off in the pattern of Morse code for "ECE" at 20 words per minute, so each dit lasts 60 ms, and a Noise Source adds Gaussian noise. The top plot is the signal's average power in dB, and the bottom plot compares the key our block makes with the keying the flowgraph sent, raised by 1.5 so the two traces do not overlap.

No single block in GNU Radio's library makes that key, so we write one: the **Energy Detector**. It is the first block in a module of our own, `gr-ece448`. Lesson 12 can reuse it to receive CW, and at the end of this lesson the same block keys on the bursts of a 433 MHz remote.
::::

::::{frame} A Block Several Flowgraphs Need Goes in a Module
:class: compare

:::{step} An **Embedded Python Block** keeps its code inside one `.grc` file. To reuse it, we copy and paste.
<img src="../../viz/img/L11-epy-copies.svg"
     alt="Three flowgraphs, each holding its own copy of the block code: three copies to keep the same"
     style="max-width: 520px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} An **out-of-tree (OOT) module** installs beside GNU Radio's own blocks. Every flowgraph uses the same code.
<img src="../../viz/img/L11-oot-shared.svg"
     alt="One module, gr-ece448, with one copy of the block and one test; arrows run from it to three flowgraphs"
     style="max-width: 520px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
GNU Radio's own library is the "tree", so a module we build ourselves is "out of tree". A unit test checks its code each time we build it.
:::

| | Embedded Python Block | OOT module |
| :-- | :-- | :-- |
| Code lives in | one `.grc` file | its own directory |
| Reuse | copy and paste | any flowgraph, like a stock block |
| Testing | by eye | a unit test |

Lesson 8's Text Sink is an **Embedded Python Block**: GRC saves its code inside the `.grc` file, and Lesson 10 had to paste the same code into its own flowgraph. That is the right tool for a block one flowgraph needs. A block several flowgraphs need belongs in an **out-of-tree (OOT) module**, a separate package of blocks that installs beside GNU Radio's own. GNU Radio's library is the "tree", so a module we build ourselves is "out of tree". After we install it, the block appears in GRC's library like any other block, every flowgraph uses the same code, and a unit test checks that code each time we build it.

*Follows: GNU Radio wiki, [Embedded Python Block](https://wiki.gnuradio.org/index.php/Embedded_Python_Block).*
::::

::::{frame} Make the Module with gr_modtool
:class: chain

:::{step} This makes an empty module in a new directory, `gr-ece448`.
```
gr_modtool newmod ece448
```
:::
:::{step} We go into that directory, because the next command adds to the module it is run in.
```
cd gr-ece448
```
:::
:::{step} This adds one block: a decimator, written in Python.
```
gr_modtool add -t decimator \
  -l python energy_detector
```
:::
:::{step} It asks for the block's arguments. We give each one a default value.
```
decim=32,
threshold_db=-20.0,
hysteresis_db=3.0
```
:::
:::{takeaway}
**gr_modtool** comes with GNU Radio and writes the files of a module for us.
:::

**gr_modtool** comes with GNU Radio and writes the files of a module for us. `gr_modtool newmod ece448` makes a directory named `gr-ece448` with the build files and empty folders. Inside it, `gr_modtool add` asks for the block's type and language, which the flags `-t decimator -l python` give on the command line; the `\` on the slide continues one command on the next line. It then asks for a copyright holder, the constructor's arguments, which we give as `decim=32, threshold_db=-20.0, hysteresis_db=3.0`, and whether to add a Python unit test, which we accept.

*Follows: GNU Radio wiki, [Creating Python OOT with gr-modtool](https://wiki.gnuradio.org/index.php/Creating_Python_OOT_with_gr-modtool).*
::::

::::{frame} The Module Tree: Three Files Make a Block
:::{present}
<img src="../../viz/img/L11-oot-tree.svg"
     alt="The gr-ece448 directory tree: CMakeLists.txt at the top; grc/ece448_energy_detector.block.yml; python/ece448/ with __init__.py, energy_detector.py, qa_energy_detector.py, and a CMakeLists.txt; include and lib; apps, docs, examples, and cmake. The three files of the block are bold and purple"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} <span class="q1">energy_detector.py</span> is the block.
:::
:::{step} <span class="q1">ece448_energy_detector.block.yml</span> tells GRC how to draw it.
:::
:::{step} <span class="q1">qa_energy_detector.py</span> is its unit test.
:::
:::{step} `python/ece448/CMakeLists.txt` lists the Python files to install. We check that it lists ours.
:::
:::{takeaway}
`gr_modtool add` writes the three purple files. The `include` and `lib` folders are for C++, so a Python block does not use them.
:::

`gr_modtool add` writes three files, the purple ones in the figure, and edits three more. `energy_detector.py` is the block, `qa_energy_detector.py` is its unit test, and `ece448_energy_detector.block.yml` tells GRC how to draw it. It adds an import line to `__init__.py`, so `from gnuradio import ece448` finds the block, it lists the test in `python/ece448/CMakeLists.txt`, and it adds the YAML file to `grc/CMakeLists.txt`, which installs it. The `include` and `lib` folders, and the `bindings` folder inside `python/ece448`, hold no block code in a Python-only module.

On GNU Radio 3.10.9, Ubuntu 24.04's version, `gr_modtool` misses one edit: it does not add `energy_detector.py` to the `gr_python_install(FILES ...)` line in that `CMakeLists.txt`, so the module installs without its block. Radioconda's 3.10.12 makes the edit. On either version, check that the line reads `FILES __init__.py energy_detector.py` before building.
::::

::::{frame} The Block Type Sets How Many Samples Come Out
:class: compare

:::{step} A **sync** block makes one output for each input.
<img src="../../viz/img/L11-block-sync.svg"
     alt="The sync block as input and output samples: six in on the left, a box labeled work(), and six out on the right"
     style="max-width: 300px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **decimator** makes one output for every $N$ inputs.
<img src="../../viz/img/L11-block-decimator.svg"
     alt="The decimator block as input and output samples: eight in on the left, a box labeled work(), and two out on the right"
     style="max-width: 300px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} An **interpolator** makes $N$ outputs for each input.
<img src="../../viz/img/L11-block-interpolator.svg"
     alt="The interpolator block as input and output samples: two in on the left, a box labeled work(), and eight out on the right"
     style="max-width: 300px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **general** block can use any ratio.
<img src="../../viz/img/L11-block-general.svg"
     alt="The general block as input and output samples: seven in on the left, a box labeled work(), and three out on the right"
     style="max-width: 300px; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
The Energy Detector makes one output per $N$ inputs: a decimator.
:::

GNU Radio's scheduler calls a block's `work()` function with a buffer of input samples and room for some output samples, and the block type tells it how the two counts relate. A **sync** block makes one output per input, like Multiply Const. A **decimator** makes one output per $N$ inputs, like a decimating filter, and an **interpolator** makes $N$ outputs per input, like Repeat. A **general** block reports how many inputs it used and how many outputs it made each time, which is the right type when the ratio changes, as in Correlate Access Code, which passes only the bits of a packet. Choosing the most specific type that fits lets GNU Radio manage the buffers, and the block's code stays short.
::::

::::{frame} The Energy Detector Averages, Converts to dB, and Decides
:class: figure-first

:::{present}
<img src="../../viz/img/L11-energy-steps.svg"
     alt="The Energy Detector at work on a keyed tone in noise, in four plots. The samples, with one run of N shaded in purple; the average power, with the one output that run gives in purple; the power in dB, with the on level dashed in purple above the off level dashed in teal; and the key, which is 1 while the tone is on"
     style="max-width: 1150px; max-height: 32vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We average the power over <span class="q1">each run of $N$ samples</span>.
$$P = \frac{1}{N}\sum_{n=1}^{N}\lvert x[n]\rvert^2$$
:::
:::{step} We convert it to dB. That is the block's first output.
$$P_\text{dB} = 10\log_{10}P$$
:::
:::{step} The key is the second output. It turns on above the <span class="q1">on level</span>, the threshold, and off below the <span class="q2">off level</span>.
:::
:::{takeaway}
The off level is the threshold minus the **hysteresis**. With $N = 32$ at 32 kHz, the block makes one output per millisecond.
:::

For each run of $N$ input samples, the block averages the magnitude squared, which is the average power, and outputs it in dB on its first output. A tone of amplitude 1 reads 0 dB, and with the carrier off the output sits at the noise floor, which the Power plot shows. The second output is the key. It switches to 1 when the power rises above the threshold, and back to 0 only when the power falls below the threshold minus the **hysteresis**. With $N = 32$ at 32 kHz, the block makes one output per millisecond.

Each output covers $N$ samples, so the outputs are $N/f_s$ apart:

$$\frac{N}{f_s} = \frac{32}{32000} = 1\ \text{ms}$$
::::

::::{frame} The work() Function Makes One Output per Row
:::{present}
<img src="../../viz/img/L11-reshape.svg"
     alt="A stream of 24 samples cut into three rows of eight, one color a row. An arrow marked average runs from each row to one output, so three rows give three outputs"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We line up the inputs as $n$ rows of $N$ samples.
```python
x.reshape(n, self.decim)
```
:::
:::{step} We average each row's power and convert it to dB.
```python
10 * np.log10(np.mean(
    x.real**2 + x.imag**2, axis=1))
```
:::
:::{step} We turn the key on, or off, for each power `p`.
```python
if (self.key == 0.0 and
    p > self.threshold_db):
    self.key = 1.0
```
:::
:::{takeaway}
GNU Radio calls `work()` again and again. The key is in `self`, so the next call starts where this one stopped.
:::

The whole function:

```python
def work(self, input_items, output_items):
    n = len(output_items[0])
    x = input_items[0][:n * self.decim].reshape(n, self.decim)
    power_db = 10 * np.log10(
        np.mean(x.real**2 + x.imag**2, axis=1) + 1e-12)
    for i, p in enumerate(power_db):
        if self.key == 0.0 and p > self.threshold_db:
            self.key = 1.0
        elif (self.key == 1.0 and
              p < self.threshold_db - self.hysteresis_db):
            self.key = 0.0
        output_items[1][i] = self.key
    output_items[0][:] = power_db
    return n
```

GNU Radio hands `work()` room for `n` outputs on each output port, and because the block is a decimator, exactly `n * decim` inputs. The `reshape` lines the inputs up as `n` rows of `decim` samples, so NumPy averages each row in one call, and the small `1e-12` keeps the log finite when a run is all zeros. The loop runs once per output, not once per input, and `self.key` carries the key's state from one call to the next. The constructor, in the same file, calls `gr.decim_block.__init__` with `in_sig=[np.complex64]`, `out_sig=[np.float32, np.float32]`, and `decim=decim`, and stores the three arguments. Two short methods, `set_threshold_db` and `set_hysteresis_db`, let a slider change the levels while the flowgraph runs.
::::

::::{frame} The Block's YAML File Tells GRC How to Draw It
:class: compare

:::{step} The label and category put the block in the library.
```yaml
label: Energy Detector
category: '[ECE 448]'
```
<img src="../../viz/img/L11-grc-library.png"
     alt="GRC's block library: a category ECE 448 holds one block, Energy Detector"
     style="max-width: 300px; width: auto; display: block; margin: 0 auto;">
:::
:::{step} Each parameter, input, and output has an entry.
```yaml
outputs:
- label: power
  dtype: float
```
<img src="../../viz/img/L11-grc-block.png"
     alt="The Energy Detector on the GRC canvas: a complex input, three parameters, Samples Averaged 32, Threshold minus 10 dB, and Hysteresis 3 dB, and two float outputs, power and key"
     style="max-width: 300px; width: auto; display: block; margin: 0 auto;">
:::
:::{step} A callback lets a slider change the running block.
```yaml
callbacks:
- set_threshold_db(
    ${threshold_db})
```
<img src="../../viz/img/L11-threshold-slider.png"
     alt="The Threshold (dB) slider of the running flowgraph, at minus 10"
     style="max-width: 300px; width: auto; display: block; margin: 0 auto;">
:::
:::{takeaway}
GRC never reads the Python file. It reads this one, `grc/ece448_energy_detector.block.yml`.
:::

The lines that connect the file to our Python:

```yaml
id: ece448_energy_detector
label: Energy Detector
category: '[ECE 448]'
templates:
  imports: from gnuradio import ece448
  make: ece448.energy_detector(${decim},
    ${threshold_db}, ${hysteresis_db})
  callbacks:
  - set_threshold_db(${threshold_db})
  - set_hysteresis_db(${hysteresis_db})
```

GRC never reads the Python file. It reads `grc/ece448_energy_detector.block.yml`, which names the block, puts it in an "ECE 448" category, and gives the line of Python that GRC writes into the flowgraph's generated script: the `make` template, with each `${...}` replaced by the value in the block's properties dialog. The `callbacks` let GRC call the setters when a slider moves. Below this, the file lists the three parameters with their labels, types, and defaults, the complex input, and the two float outputs, `power` and `key`. The template from `gr_modtool` has placeholders for each, and the download has the finished file.
::::

::::{frame} Test the Block on Inputs We Know the Answer To
:::{present}
<img src="../../viz/img/L11-hysteresis.svg"
     alt="Eight powers in dB, minus 30, minus 19, minus 21, minus 22, minus 24, minus 21, minus 19, and minus 25, against the on level at minus 20 in purple and the off level at minus 23 in teal. Below, the key: 0, 1, 1, 1, 0, 0, 1, 0"
     style="max-width: 600px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We send in eight powers, one for each output.
```python
[-30, -19, -21, -22,
 -24, -21, -19, -25]
```
:::
:::{step} At $-19$ dB the key turns on, above the <span class="q1">on level</span>. It stays on at $-21$ and $-22$.
:::
:::{step} At $-24$ dB it turns off, below the <span class="q2">off level</span>. At $-21$ it stays off.
:::
:::{step} The test passes only if the key is exactly this.
```python
[0, 1, 1, 1, 0, 0, 1, 0]
```
:::
:::{takeaway}
The same power, $-21$ dB, gives a 1 or a 0. It depends on what the key was before, and that is hysteresis.
:::

The test in the figure is one method of `qa_energy_detector.py`:

```python
def test_002_hysteresis(self):
    p_db = np.array([-30, -19, -21, -22, -24, -21, -19, -25])
    x = (10 ** (p_db / 20)).astype(np.complex64)
    power, key = self.run_detector(x, 1, -20.0, 3.0)
    self.assertFloatTuplesAlmostEqual(power, p_db, 4)
    self.assertFloatTuplesAlmostEqual(
        key, [0, 1, 1, 1, 0, 0, 1, 0])
```

`qa_energy_detector.py` builds a small flowgraph, a Vector Source into the block and two Vector Sinks out of it, runs it, and compares the outputs with the expected values. In this test each output averages one sample, so the powers are the inputs in dB. The key turns on at $-19$ dB, above the $-20$ dB threshold, stays on through $-21$ and $-22$ dB, and turns off at $-24$ dB, below $-23$ dB. The file holds four tests: the block constructs, three amplitudes give 0, $-20$, and $-40$ dB, the hysteresis case above, and a keyed tone in noise 30 dB down that must give a key of exactly 50 outputs on and 50 off, five times.
::::

::::{frame} Build, Test, and Install the Module
:class: chain

:::{step} We build in a folder of its own, so the module's own files stay as they are.
```
mkdir build && cd build
```
:::
:::{step} **CMake** finds radioconda's GNU Radio, and installs into the same place.
```
cmake -G Ninja \
  -DCMAKE_INSTALL_PREFIX=${CONDA_PREFIX} \
  -DCMAKE_PREFIX_PATH=${CONDA_PREFIX} ..
```
:::
:::{step} We build, and `ctest` runs the unit test before we install anything.
```
cmake --build .
ctest --output-on-failure
```
:::
:::{step} We install, then restart GRC so it reloads its block library.
```
cmake --install .
```
:::
:::{takeaway}
CMake needs a C++ compiler. A Windows laptop without one uses WSL2 or an Embedded Python Block.
:::

A Python-only module has nothing to compile, but **CMake** still copies its files to the right places, and `ctest` runs its tests against the build directory. `CMAKE_PREFIX_PATH` tells CMake to find the radioconda environment's GNU Radio, and `CMAKE_INSTALL_PREFIX` installs into the same environment, so the block goes where that GNU Radio looks: the Python file under its `site-packages/gnuradio/ece448/`, and the YAML file under `share/gnuradio/grc/blocks/`. These steps build, test, and install the module under GNU Radio 3.10.12 from conda-forge on Linux, and under Ubuntu's 3.10.9 with `make` in place of Ninja. A passing `ctest` prints `100% tests passed, 0 tests failed out of 1`: its one entry runs the four test methods in `qa_energy_detector.py`. Restart GRC after installing so it reloads its block library. The next frame, "On Your Laptop", says what each kind of laptop needs first.

*Follows: GNU Radio wiki, [Creating Python OOT with gr-modtool](https://wiki.gnuradio.org/index.php/Creating_Python_OOT_with_gr-modtool).*
::::

::::{frame} On Your Laptop
:class: read-only



Every radioconda install has `gr_modtool`. CMake and its compiler take one more step.

Radioconda installs GNU Radio from conda-forge, and its `gnuradio-core` package includes `gr_modtool` on Linux, macOS, and Windows, where it is `gr_modtool.exe`. Radioconda has no CMake and no compiler, and the `project()` line of a module's top-level `CMakeLists.txt` declares C and C++, so CMake stops at that line without a compiler, even when the module has no C++. The package `gnuradio-build-deps`, installed with `conda install -c conda-forge gnuradio-build-deps`, adds CMake, Ninja, and a compiler. On Linux that compiler is complete. On macOS the conda compiler does not include Apple's SDK, which `xcode-select --install` provides; we have not tested this route on a Mac. On Windows, conda-forge's `gnuradio-build-deps` pulls in `vs2022_win-64`, which only locates an existing Visual Studio 2022 installation, so a Windows laptop also needs Microsoft's Visual Studio 2022 Build Tools, a large separate install; we have not tested this route either.

A Windows laptop without them has two other routes. The first is WSL2 with Ubuntu 24.04: inside it, `sudo apt install gnuradio-dev cmake g++` installs GNU Radio 3.10.9 and a compiler, the module builds exactly as on Ubuntu, and WSLg runs GRC in a window; we have tested the Ubuntu 24.04 route but not WSL itself. The second needs nothing installed: `L11-keyed-carrier-epy.grc` has the same `energy_detector` class pasted into an Embedded Python Block, renamed `blk`, and runs identically. The block's code, its tests, and its YAML file move into a module unchanged on any Linux or macOS machine, such as a teammate's in the lab.
::::

::::{frame} Use the Block Like Any Other
:class: figure-first

:::{present}
<img src="../../viz/img/L11-grc-keyed.png"
     alt="The L11 keyed-carrier flowgraph in GNU Radio Companion: a Vector Source of the Morse pattern, Repeat, Float To Complex, and Multiply with a Signal Source make the keyed tone; a Noise Source and Add put it in noise; a Throttle feeds the Energy Detector block, with Samples Averaged 32, Threshold minus 10 dB, and Hysteresis 3 dB; its power output goes to a time sink with two Constant Sources for the levels, and its key output goes to a second time sink beside the sent keying from Keep 1 in N and Add Const"
     style="max-width: 1150px; max-height: 36vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} The first blocks build the test signal: a Morse pattern keys a 1 kHz tone, and a Noise Source adds noise.
:::
:::{step} Our Energy Detector takes the complex samples. We drag it in from the library, under **ECE 448**.
:::
:::{step} Its `power` output goes to one plot, with the two levels. Its `key` output goes to the other, beside the keying we sent.
:::

Once installed, the Energy Detector is an ordinary block: you search for it in GRC's block library, drag it onto the canvas, and set its three parameters in its properties dialog, here with the sliders `threshold` and `hyst` as values. The rest of the flowgraph builds the test signal. A **Vector Source** holds the Morse pattern, one entry per 60 ms unit, and a **Repeat** holds each entry for 1920 samples; multiplying by a 1 kHz **Signal Source** keys the tone. A **Keep 1 in N** with $N = 32$ brings the sent keying down to the detector's 1 kHz output rate for the comparison plot. The figure leaves out the variables and sliders and moves the blocks closer together.
::::

::::{frame} A Threshold on the Noise Floor Makes the Key Chatter
:::{present}
<img src="../../viz/img/L11-keyed-chatter.png"
     alt="The L11 flowgraph at noise amplitude 0.3, threshold minus 10 dB, and hysteresis 0: the noise floor of the Power plot sits right on the threshold line near minus 10 dB, and the detected key switches on and off rapidly through every gap in the keying"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We raise the noise amplitude to 0.3. The floor rises to about $-10.5$ dB, and the threshold is at $-10$ dB.
:::
:::{step} With no hysteresis, noise crosses the threshold again and again, so the key **chatters** through every gap.
:::
:::{step} With 3 dB of hysteresis, the key stays on instead. The floor rarely falls below $-13$ dB to turn it off.
:::
:::{takeaway}
Hysteresis alone does not fix a threshold in the wrong place. We move the threshold first.
:::

At a noise amplitude of 0.3, the Power plot shows the noise floor near $-10.5$ dB, right at the $-10$ dB threshold. With no hysteresis, every averaged output that crosses the line flips the key, so the key **chatters** through every gap, and a Morse decoder downstream would read each flip as a dit. Adding 3 dB of hysteresis with the threshold where it is makes things worse: the key turns on and then rarely falls below $-13$ dB, so it stays on nearly all the time, and the threshold must move up before hysteresis can help.
::::

::::{frame} Setting the Levels Between the Floor and the Signal
:::{present}
<img src="../../viz/img/L11-keyed-fixed.png"
     alt="The L11 flowgraph at noise amplitude 0.3 with the threshold raised to minus 5 dB and hysteresis 3 dB: the on level at minus 5 dB and the off level at minus 8 dB both sit between the noise floor near minus 10.5 dB and the carrier near 0 dB, and the detected key follows the sent keying exactly"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} We read two powers off the plot: about 0 dB with the carrier on, and about $-10.5$ dB with it off.
:::
:::{step} We put the threshold at $-5$ dB, about halfway between them.
:::
:::{step} We set the hysteresis a little wider than the ripple on the floor. At 3 dB, the off level is $-8$ dB.
:::
:::{takeaway}
With both levels inside the gap, the key follows the keying we sent.
:::

Read the two levels off the Power plot: with the carrier on, the power sits just above 0 dB, and with it off, near $-10.5$ dB. Raising the threshold to $-5$ dB puts the on level at $-5$ dB and the off level at $-8$ dB, both well inside that 11 dB gap, and the key follows the keying exactly. A good rule is to set the threshold about halfway between the floor and the signal on the plot, and the hysteresis a little larger than the floor's ragged up-and-down, so noise near the threshold cannot switch the key.
::::

::::{frame} Timing the Key Tells a Dit from a Dah
:class: figure-first

:::{present}
<img src="../../viz/img/L11-key-timing.svg"
     alt="The Morse ECE key at 1000 samples per second: a label over each mark gives its length, 60 samples for a dit in teal and 180 for a dah in purple; a bar marks the 120-sample boundary between them; a dashed line through the first dah marks where one call of work() ends, with self.run at 90"
     style="max-width: 1150px; max-height: 28vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A second block, the **Key Timer**, counts how many key samples each level lasts.
```python
self.run += 1
```
:::
:::{step} When a **mark**, a run of 1s, ends, it turns the count into milliseconds.
```python
1000 * self.run
    / self.rate
```
:::
:::{step} A mark can start in one call of `work()` and end in the next, so the count stays in `self`.
:::
:::{takeaway}
A <span class="q2">dit</span> is 60 samples and a <span class="q1">dah</span> is 180. A boundary halfway between, at 120, tells them apart.
:::

The key carries its meaning in how long each level lasts. The **Key Timer** is a sink block, a sync block with inputs and no outputs, made with `gr_modtool add -t sink`; its constructor passes `in_sig=[np.float32]` and `out_sig=None`, and stores its one argument, the key's sample rate, as `self.rate`. Its `work()` counts how many key samples each level holds, and when a **mark**, a run of 1s, ends, it converts the count to milliseconds and keeps it. The level and the count live in `self`, because a mark can start in one call of `work()` and end in the next, and GNU Radio hands `work()` whatever samples have arrived.

```python
def work(self, input_items, output_items):
    for k in input_items[0]:
        if k == self.state:
            self.run += 1                  # the level holds
            continue
        if self.state == 1.0:              # a mark just ended
            self.marks.append(1000 * self.run / self.rate)
        self.state, self.run = k, 1
    return len(input_items[0])
```

On the Energy Detector's key, at 1000 samples per second, 20 words per minute gives every dit 60 key samples, 60 ms, and every dah 180, so a boundary at 120 samples, halfway between, tells one from the other. A method `last_mark()` returns the newest mark. A Function Probe block reads it: its Block ID names the block and its Function Name names the method, and a QT GUI Label shows the value. The Text Sink inside the Lesson 8 and Lesson 10 flowgraphs reaches its Received label the same way. `L11-keyed-carrier-epy.grc` runs the Key Timer as an Embedded Python Block, with its Last mark label under the plots.
::::

::::{frame} Energy Detector Explorer
:class: viz-frame

:::{depth}
The top panel is the detector's power output for one sending of "ECE", and the bottom panel compares the key with the keying the flowgraph sent, shaded gray where they differ. It starts where the chatter screenshot did: noise amplitude 0.3, threshold $-10$ dB, no hysteresis. Raise the threshold to $-5$ dB and add 3 dB of hysteresis, and the key changes 11 times, as the keying does. Then change the samples averaged. Averaging 8 samples gives a ragged floor and a 0.25 ms output; averaging 64 gives a smoother floor and a 2 ms output, and a dit is still 30 outputs long.
:::

:::{present}
<iframe src="../../viz/energy-detector.html"
        width="100%" height="510"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Energy detector explorer: the power output and the key for Morse ECE in noise, as the noise amplitude, the threshold, the hysteresis, and the number of samples averaged change">
</iframe>
:::
::::

::::{frame} How Many Samples to Average
:class: read-only

The power of one noise sample jumps around a lot, so a single sample tells us little. Averaging more samples smooths it: in the explorer above, 8 samples give a ragged floor that wanders a dB or two, and 64 give a floor that barely moves. A smoother floor lets the threshold and hysteresis sit closer to the noise.

Averaging more samples takes more time: each output covers $N/f_s$ seconds, and an edge in the keying can land anywhere inside one output. At 32 kHz, $N = 32$ gives 1 ms outputs. A dit at 20 words per minute is 60 ms, so it spans 60 outputs, and even $N = 64$, 2 ms, leaves 30 outputs per dit. A faster signal needs a shorter average: the 433 MHz remotes below send pulses a few hundred microseconds long, so their flowgraph averages 4 samples at 128 kHz, about 31 $\mu$s per output.
::::

::::{frame} The Same Block Keys on a 433 MHz Remote
:class: figure-first

:::{present}
<img src="../../viz/img/L11-grc-ook.png"
     alt="The L11 PlutoSDR flowgraph in GNU Radio Companion: a PlutoSDR Source at 1.024 MS/s tuned to 433.72 MHz with manual gain, a Frequency Xlating FIR Filter that shifts 200 kHz and decimates by 8 to 128 kHz, the Energy Detector averaging 4 samples, a Multiply Const of 20 and an Add Const of minus 60 that draw the key at minus 60 dB when off and minus 40 dB when on, a time sink of power, key, and threshold, a frequency sink, and a waterfall sink"
     style="max-width: 1150px; max-height: 36vh; width: 100%; object-fit: contain; display: block; margin: 0 auto;">
:::
:::{step} Many remotes and sensors use **on-off keying** (OOK): a burst of carrier is a 1, and silence is a 0.
:::
:::{step} The PlutoSDR tunes 200 kHz below 433.92 MHz, away from the spike at its center. The filter shifts the signal back to 0 Hz.
:::
:::{step} The Energy Detector averages only 4 samples, because the pulses are a few hundred microseconds long.
:::
:::{takeaway}
Find the bursts on the waterfall, set the threshold halfway up them, and press the remote. The key traces each burst.
:::

On-off keying sends a 1 as a burst of carrier and a 0 as silence, the same signal as today's keyed tone, only faster. Weather sensors, doorbells, and some remotes in the U.S. use on-off keying at 433.92 MHz, as low-power unlicensed devices under FCC Part 15. `L11-ook-pluto.grc` tunes the PlutoSDR 200 kHz below 433.92 MHz at 1.024 MS/s, so the signal stays clear of the radio's center, where the Pluto removes its own DC offset and a small spike can remain. A Frequency Xlating FIR Filter shifts the signal to 0 Hz and decimates to 128 kHz, and the Energy Detector runs with $N = 4$.

First find the bursts: run the flowgraph, press the remote, and each press paints a short streak on the waterfall. The Pluto's gain is manual, from the RX gain slider, because an automatic gain would ramp up between bursts and move the floor under the threshold. The time sink draws the key at $-60$ dB when it is off and $-40$ dB when it is on, so it shares the power plot's axis. Set the threshold halfway between the floor and the burst level on the power plot, press a remote nearby, and the key traces its bursts. Optional: `rtl_433`, a ready-made decoder for hundreds of these devices, names the device and prints what it sent, the same job done by someone else's block; it runs on an RTL-SDR, or on the Pluto through SoapySDR.

The flowgraph only receives. This page has not run it, because it needs a PlutoSDR and a remote, so the figure shows the flowgraph in GRC, not a capture. It leaves out the variables and moves the blocks closer together.
::::

::::{frame} Downloads
:class: read-only doc-links

- <a class="doc-link" href="../../grc/L11-gr-ece448.zip" download>L11-gr-ece448.zip</a>: the `gr-ece448` module, with the Energy Detector, its YAML file, and its unit test. Its `README.md` lists the build steps.
- <a class="doc-link" href="../../grc/L11-keyed-carrier.grc" download>L11-keyed-carrier.grc</a>: Morse "ECE" as a keyed carrier in noise, through the installed Energy Detector, with noise, threshold, and hysteresis sliders. Needs `gr-ece448` installed; no hardware.
- <a class="doc-link" href="../../grc/L11-keyed-carrier-epy.grc" download>L11-keyed-carrier-epy.grc</a>: the same flowgraph with the Energy Detector in an Embedded Python Block, plus the Key Timer and its Last mark label. Needs nothing installed.
- <a class="doc-link" href="../../grc/L11-ook-pluto.grc" download>L11-ook-pluto.grc</a>: the Energy Detector on a PlutoSDR at 433.92 MHz, for OOK remotes, with a waterfall to find the bursts. Needs `gr-ece448` and a PlutoSDR; receive only.

Unzip the module, then follow its `README.md` from the radioconda prompt. Open a `.grc` file from GRC's File menu, or run `gnuradio-companion L11-keyed-carrier.grc`.

Tutorials this lesson follows, on the GNU Radio wiki:

- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Creating_Your_First_Block" target="_blank" rel="noopener">Creating Your First Block</a>
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Embedded_Python_Block" target="_blank" rel="noopener">Embedded Python Block</a>
- <a class="doc-link" href="https://wiki.gnuradio.org/index.php/Creating_Python_OOT_with_gr-modtool" target="_blank" rel="noopener">Creating Python OOT with gr-modtool</a>
::::

::::{frame} Summary
:class: read-only

A block several flowgraphs need belongs in an out-of-tree module: `gr_modtool` writes the files, we write `work()`, the YAML file, and a unit test, and CMake builds, tests, and installs it.

| Idea | What it is | Detail to remember |
| :-- | :-- | :-- |
| Embedded Python Block | a block saved inside one `.grc` | right for one flowgraph |
| OOT module | a package of blocks installed beside GNU Radio | `gr_modtool newmod`, then `add` |
| Block types | sync, decimator, interpolator, general | 1:1, $N$:1, 1:$N$, any ratio |
| Block files | `.py`, `.block.yml`, `qa_*.py` | check `gr_python_install` on 3.10.9 |
| Build | CMake, `ctest`, install | install into the radioconda environment |
| Energy Detector | average power in dB, keyed with hysteresis | read the floor off the Power plot |
| Levels | threshold halfway, hysteresis above the floor's ragged edge | more samples: smoother floor, coarser timing |
| Windows | CMake needs Visual Studio 2022 Build Tools | fallbacks: WSL2 Ubuntu, then an Embedded Python Block |
::::

::::{frame} Preparing for the Lab
:class: read-only doc-links

Part 1 of the L11 Lab packet is two entries in Table A, worked out before the lab period. A step of the lab uses each one:

| Part 1 entry | Method | Used in |
| :-- | :-- | :-- |
| The first bit of every printable ASCII character | Lesson 10's "Text to Bits": ASCII runs from 0 to 127 | Step 4 |
| What your block keeps in `self` between calls of `work()` | "The work() Function Makes One Output per Row" and "Timing the Key Tells a Dit from a Dah" | Step 6 |

- <a class="doc-link" href="../../labs/ECE448_Lab_L11_CustomBlock_blank.pdf" target="_blank" rel="noopener">L11 Lab packet (PDF)</a>
- <a class="doc-link" href="../L11-lab-custom-block/index.html">L11 Lab page</a>
::::

::::{frame} Assignment: Make the Threshold Follow the Noise
:::{present}
<img src="../../viz/img/L11-gain-low.png"
     alt="The class flowgraph with a Receiver gain slider added, set to minus 20 dB. The Power plot shows the signal at minus 20 dB and the floor at minus 40 dB, both below the on level at minus 10 dB and the off level at minus 13 dB. The detected key stays at 0 while the sent key spells ECE"
     style="max-width: min(540px, 100%); max-height: min(50vh, 68vw); width: auto; display: block; margin: 0 auto;">
:::
:::{step} Add a **Receiver gain** slider to <a href="../../grc/L11-keyed-carrier-epy.grc" download>L11-keyed-carrier-epy.grc</a>. At $-20$ dB the whole signal drops below both levels, and the key stays at 0.
:::
:::{step} Change the Energy Detector so it estimates the noise floor from the smallest recent power.
:::
:::{step} Measure the threshold up from that floor, in dB.
:::
:::{step} Check that the key matches the sent keying at gains of $-20$, 0, and $+20$ dB.
:::
:::{takeaway}
Upload your `.grc` to the autograder, then answer two questions about your block.
:::

This assignment changes the block from class. It needs only your laptop, and no compiler, because the block is an Embedded Python Block.

A fixed threshold works until the receiver's gain changes. Then the signal and the floor move together on the Power plot, and the threshold stays where it was. The distance from the floor to the signal does not change, so a threshold measured up from the floor keeps working.

1. **Open the flowgraph.** Open `L11-keyed-carrier-epy.grc` and use File, Save As to make your own copy. Run it once to see the key follow the keying, then stop it.
2. **Add the gain.** Add a QT GUI Range: ID `gain_db`, Label Receiver gain (dB), Default Value 0, Start $-20$, Stop 20, Step 1. Add a Multiply Const, from Math Operators in the block library, with IO Type complex and Constant `10**(gain_db/20)`. Put it between the Add block and the Throttle, so it changes the signal and the noise together, as a receiver's gain does. Set Y min to $-60$ and Y max to 30 on the time sink named Power, so the plot has room.
3. **See the problem.** Run it, and move the gain slider, which appears below the plots, to $-20$ dB and then to $+20$ dB. Compare the detected key with the sent keying at each one, and work out from the Power plot why it is wrong.
4. **Change the block.** Double-click the Energy Detector and press **Open in Editor**. The change is about five lines, in three places:
   - In `__init__()`, make a place in `self` to keep the newest power outputs from one call of `work()` to the next.
   - In `work()`, after the line that computes `power_db` and before the loop, add this call's outputs to the ones you kept, and drop the oldest. The smallest one left is your estimate of the noise floor. You choose how many to keep, so look at the lengths in "Timing the Key" before you pick a number.
   - In the loop, compare each power with levels measured up from your floor, instead of with `self.threshold_db` alone.

   Save the file. If GRC marks the block in red, open its properties and read the error.
5. **Change the slider to match.** `threshold` now means dB above the floor, so give that slider the Label Above floor (dB), Default Value 10, Start 0, and Stop 30. The two dashed lines on the Power plot still draw the slider's own value, so they no longer mark the levels your block uses.
6. **Check it.** With the noise at 0.1, the threshold at 10, and the hysteresis at 3, run at gains of $-20$, 0, and $+20$ dB. The key should match the sent keying at all three. It may take a moment to recover after you move the slider, but no more than 3 s.

Keep the IDs `gain_db`, `noise`, `threshold`, and `hyst` on the four sliders and `epy_block_0` on the Energy Detector, and keep its two outputs in order, because the autograder finds them by name.

The assignment is two submissions on Gradescope:

1. **Build** (30 points). Save the flowgraph and upload the `.grc` file. An autograder compiles it, runs it, moves your gain slider, and tells you whether the key matched the sent keying. Submit as many times as you like before the deadline.
2. **Explain** (70 points). Answer each question in a few sentences, and include a documentation statement that covers both submissions.
   - Describe a signal that would fool your estimate of the noise floor. What would the key do, and what would you change in your block? Say what that change makes worse.
   - Your new detector is an Embedded Python Block, and the one in `gr-ece448` still has a fixed threshold. Would you leave yours where it is or build it into the module? Say what would change your mind, and what a unit test for it should check.

**Generative AI: Level 3** (syllabus, Generative AI). Build the flowgraph, write the code, and write the answers yourself. You may then ask an AI tool for feedback, such as help finding a bug, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- The L11 Lab writes the block that reads a recorded key, and the encoder that sends your own line in the same code.
- Lesson 12 receives Morse code from the timing of its key.
:::

Today we wrote a block, gave it a YAML file and a unit test, and installed it as a module. In the L11 Lab you write the block that reads a recorded key whose bits are in the lengths of its levels, not in samples at a fixed rate, and the encoder that sends your own line in the same code. Lesson 12, on CW, receives Morse code, whose receiver tells a dit from a dah by the timing of the key, as the Key Timer does.
::::
