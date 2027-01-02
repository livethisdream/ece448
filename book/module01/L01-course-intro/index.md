---
frame_view: true
---

# L1 - Course Introduction

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">Course Introduction</h1>

<div class="title-rule"></div>

Today we turn on a light with software, tour the radio spectrum, and see what you will build this semester.

Module 1: Foundations of Detection & Link Budgets · Lesson 1

<div class="title-hero"><img src="../../viz/img/L01-hero.svg" alt=""></div>
::::

::::{frame} Turn On the Light
:::{present}
<img src="../../viz/img/L01-light.svg"
     alt="Two rows. In the first, the fan's remote sends a burst of pulses and the fan's light comes on. In the second, a laptop and a PlutoSDR send the same burst, and the light comes on again"
     style="max-width: 620px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} I press a button on the fan's remote. It sends a <span class="q1">burst</span> of radio pulses, and the light comes on.
:::
:::{step} I put the remote away and run a program. A small radio, the **PlutoSDR**, sends the <span class="q1">same burst</span>.
:::
:::{step} The light answers again. The fan checks only the pulses, and the pulses match.
:::
:::{takeaway} In Assignment 17, you build this transmitter yourself.
:::

The remote is a transmitter that does one thing: each button sends its own pattern of short radio pulses, and the receiver in the fan compares what it hears with the patterns it knows. Nothing in the pattern says which transmitter sent it. To build a second transmitter, we need to know only three things about the signal: its frequency, how the pulses carry the bits, and which bits belong to which button.

In Lesson 17 we find all three from a recording, with no manual, and then you build the transmitter in GNU Radio. The fan in our classroom is the only real device we transmit to, at very low power. Everything else you transmit in this course goes into a cable, or, if I say so, over the air at 915 MHz at low power.
::::

::::{frame} Tour the Spectrum
:class: figure-first

:::{present}
<img src="../../viz/img/L01-tour-map.svg"
     alt="A frequency axis from 70 MHz to 6 GHz, the range of the PlutoSDR, with seven numbered stops: 1 FM near 100 MHz, 2 weather radio near 162 MHz, 3 remotes near 434 MHz, 4 cellular at 751 MHz, 5 aircraft at 1090 MHz, 6 GPS at 1575 MHz, and 7 Wi-Fi at 2437 MHz"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} One PlutoSDR reaches all seven <span class="q1">stops</span>.
:::
:::{step} We change one number, the center frequency, to move between them.
:::
:::{step} At each stop, tell me what you see before I name it.
:::

Think about the last hour. Cellular data, Wi-Fi, Bluetooth earbuds, a car key fob, a badge, and GPS on your phone are all radio links, and aircraft overhead have been reporting their positions the whole time. We cannot hear any of it because our ears respond to sound, not to radio waves. A receiver and a screen let us look.

| Stop | We tune to | What to look for | When we build it |
| :-- | :-- | :-- | :-- |
| 1. Broadcast FM | 100.1 MHz | several stations, always on, each about 200 kHz wide | Lesson 7 |
| 2. NOAA weather radio | 162.475 MHz | one narrow line, a voice that never stops | |
| 3. Remotes | 433.72 MHz | nothing, until someone presses a button | Lessons 11 and 17 |
| 4. Cellular | 751 MHz | one signal wider than the screen | |
| 5. Aircraft | 1090 MHz | short streaks all the way across | Lesson 18 |
| 6. GPS | 1575.42 MHz | only noise | |
| 7. Wi-Fi and Bluetooth | 2437 MHz | bursts of several widths that come and go | Lesson 20 |

We tune 200 kHz below the remotes because the PlutoSDR draws a small spike of its own at the exact frequency it receives. Lesson 5 explains it.
::::

::::{frame} Read the Screen
:::{present}
<img src="../../viz/img/L01-tour-window.jpg"
     alt="SDR Flex at 100.1 MHz, labeled Simulated. The spectrum on top shows three FM stations as bumps, and the waterfall below shows the same three as vertical stripes. The middle station is selected, and a menu beside it lists what to do with it, including WBFM broadcast"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **spectrum** on top shows how strong the signal is at each frequency, right now.
:::
:::{step} The **waterfall** below shows the same thing over the last few seconds, with color for strength.
:::
:::{step} Drag across a station, pick a receiver from the menu, and we hear it.
:::

The program is <a class="doc-link" href="https://livethisdream.github.io/sdr-flex/" target="_blank" rel="noopener">SDR Flex</a>, which I wrote for looking at signals. Each station is a bump on the spectrum and a stripe on the waterfall, and the strongest one is the tallest bump. Almost every receiver you build this semester starts with these two displays.

When we drag across a station and pick **WBFM broadcast**, SDR Flex connects three steps that turn that slice of spectrum into sound. Those steps run in **GNU Radio**, and a chain of them is called a **flowgraph**. In Lesson 7 you build the FM flowgraph yourself.

Some signals are too short for the waterfall. An aircraft message lasts about a ten-thousandth of a second, and the waterfall skips most of them. In class we switch to the **whole** view, where each row keeps the strongest thing that happened in its slice of time:

<img src="../../viz/img/L01-tour-aircraft.jpg"
     alt="Simulated whole view at 1090 MHz: dozens of thin horizontal streaks, one for each group of aircraft messages"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">

You can take the same tour from your room. Once you have installed GNU Radio in Lesson 5, run <a class="doc-link" href="../../grc/L01-spectrum-tour.grc" download>L01-spectrum-tour.grc</a> with your own PlutoSDR. It shows the same spectrum and waterfall, and its bottom plot of strength against time catches the aircraft:

<img src="../../viz/img/L01-tour-grc.png"
     alt="The spectrum tour flowgraph running in GNU Radio at stop 1, labeled Simulated. The Spectrum and Waterfall plots show three FM stations, and the Peak amplitude plot below shows a steady level over 200 ms"
     style="max-width: 640px; width: 100%; display: block; margin: 0 auto;">
::::

::::{frame} Steady, Bursty, or Hidden
:class: compare

:::{step} A **steady** signal is a stripe. FM stations never stop transmitting.

<img src="../../viz/img/L01-tour-steady.jpg"
     alt="Simulated waterfall at 100.1 MHz: three solid vertical stripes, one for each FM station">
:::
:::{step} A **bursty** signal is a row of streaks. A remote transmits only while someone presses it.

<img src="../../viz/img/L01-tour-bursts.jpg"
     alt="Simulated waterfall near 433.92 MHz: short horizontal streaks at one frequency, with gaps between them">
:::
:::{step} A **hidden** signal looks like noise. GPS is there, but it arrives weaker than the noise.

<img src="../../viz/img/L01-tour-hidden.jpg"
     alt="Simulated waterfall at 1575.42 MHz: speckled noise and no visible signal">
:::
:::{takeaway} How a signal looks over time is the first clue to what it is.
:::

Your phone receives GPS anyway, because it knows each satellite's code and adds up thousands of samples against that code until the signal rises out of the noise. So an empty waterfall does not mean an empty band. Lesson 17 uses these same clues, along with the signal's frequency and width, to identify a signal no one has told us about.
::::

::::{frame} Why Software?
:class: figure-first

:::{present}
<img src="../../viz/img/L01-two-radios.svg"
     alt="Two receivers. The hardware radio runs from an antenna through a front end, a filter, a demodulator, and a decoder, each its own circuit, to one job. The software radio runs from an antenna through a front end and an ADC into one block of software that filters, demodulates, and decodes, drawn in teal, to any job"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A traditional radio builds each part as a circuit, so a new job needs new hardware.
:::
:::{step} A **software defined radio** (SDR) turns the signal into numbers early. <span class="q2">Software</span> does the rest.
:::
:::{step} A new job needs only new <span class="q2">software</span>.
:::
:::{takeaway} The tour used one radio for seven kinds of signal because only the software had to change.
:::

Every radio has a **front end**, the amplifiers and filters that prepare the weak signal from the antenna. In a traditional radio, circuits then select one channel, recover the message (the **demodulator**), and turn it into sound or data (the decoder). The factory tunes them for one job, such as broadcast FM.

An SDR puts an **analog-to-digital converter** (ADC) as close to the antenna as it can. To transmit, it puts a digital-to-analog converter (DAC) there. Everything between the converter and the user runs as software. With the right flowgraph, the same PlutoSDR is an FM radio, an aircraft receiver, a spectrum analyzer, or the remote for a ceiling fan. Lesson 4 opens the box and follows a signal through it.
::::

::::{frame} Why This Matters to You
:::{present}
| Mission | What software radios do there |
| :-- | :-- |
| Communications | tactical radios, data links, SATCOM |
| Electronic warfare | direction finding, jamming, protection |
| Signals intelligence | collection and analysis |
| Radar | cognitive and adaptive radar |
| Test | spectrum monitoring, waveform checks |
:::

Modern militaries use software radios because they can change what a radio does without replacing it. When a new signal appears, a software update can teach a fielded radio to handle it. The PlutoSDR you will use is a smaller relative of the radios on aircraft, on satellites, and in electronic warfare pods.

By the end of this course you will have built receivers and transmitters for real signals, the same class of software that runs on systems you may one day operate, specify, or defend against. ECE 444 covers the antennas and the beamforming side of radar.
::::

::::{frame} What You Will Build
:::{present}
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px 12px;">
<div style="text-align: center;"><img src="../../viz/img/L07-wbfm-rx.png" alt="The Lesson 7 FM receiver running: the received band, the demodulated signal, and the audio, labeled Simulated" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">FM radio, Lesson 7</div></div>
<div style="text-align: center;"><img src="../../viz/img/L10-link-clean.png" alt="The Lesson 10 link running: an eye diagram, two rows of received points, and the line of text it received" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Text over a cable, Lesson 10</div></div>
<div style="text-align: center;"><img src="../../viz/img/L16-link-clean.png" alt="The Lesson 16 link running: short dashes hop among eight channels, and the receiver lines them up" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Frequency hopping, Lesson 16</div></div>
<div style="text-align: center;"><img src="../../viz/img/L17-run.png" alt="The Lesson 17 flowgraph reading the pulses of a remote, labeled Simulated" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Remotes, Lesson 17</div></div>
<div style="text-align: center;"><img src="../../viz/img/L18-run.png" alt="The Lesson 18 receiver running, labeled Simulated: aircraft pulses above a list of four aircraft with altitude, speed, and position" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Aircraft, Lesson 18</div></div>
<div style="text-align: center;"><img src="../../viz/img/L19-ais-burst.png" alt="The start of one ship message in the Lesson 19 receiver, labeled Simulated" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Ships, Lesson 19</div></div>
</div>
:::

These are windows from the flowgraphs of this course. Each one starts as an empty canvas in GNU Radio and ends up receiving a station, a line of text, a button press, or a position report. Lesson 20 adds the signal that Wi-Fi and cellular use.

ECE 447 teaches the theory behind these systems: the math of modulation, coding, and channel capacity. This course uses only as much theory as the radio needs. We turn the noise up and see what happens to the signal, and you build the receiver instead of drawing its block diagram.

I issue each of you a **PlutoSDR**, which transmits and receives from 70 MHz to 6 GHz in the mode we use. **GNU Radio** is the free software that runs it.
::::

::::{frame} Two Ideas to Keep
:class: compare

:::{step} **A signal is a list of numbers.** Once we have the numbers, a program can do the rest.

<img src="../../viz/img/L01-samples.svg"
     alt="A smooth wave with 17 evenly spaced dots on it, above the first five of those values: 0.00, 0.52, 0.81, 0.79, 0.50">
:::
:::{step} **Real radios are messy.** What <span class="q1">arrives</span> is weaker, late, and noisy, and your receiver has to cope.

<img src="../../viz/img/L01-messy.svg"
     alt="The sent wave, dashed gray, with the received samples in purple: smaller, slightly late, and scattered by noise">
:::

The radio measures the signal millions of times a second, and each measurement is a **sample**. GNU Radio receives the stream of samples, and every block in a flowgraph does arithmetic on it. In practice each sample is a pair of numbers, which Lesson 4 explains.

The second idea is where the work is. Noise, a transmitter and a receiver whose clocks disagree, and echoes off buildings all change the signal on its way. A flowgraph that works perfectly in simulation often fails on its first try over a real radio, and finding out why is much of what you will learn here.
::::

::::{frame} Course Roadmap
:::{present}
| Module | What we do |
| :-: | :-- |
| 1 | Link budgets and signal space |
| 2 | SDRs and GNU Radio |
| 3 | AM and FM |
| 4 | Digital: FSK and PAM |
| 5 | Custom blocks, midterm |
| 6 | Real signals and reverse engineering |
| 7 | QAM, OFDM, final project |
:::

The course has seven modules and twenty lessons. Modules 1 and 2 give you the tools, Modules 3 and 4 build the basic kinds of modulation, and Modules 5 and 6 use them on real signals. Module 7 ends with a final project that you define. The [syllabus](../../syllabus.md) has the full schedule.
::::

::::{frame} How You Are Graded
:::{present}
| Component | Weight | What it is |
| :-- | :-: | :-- |
| Final project | 40% | a radio you choose and build |
| Assignments | 25% | one per lesson, graded 1 or 0 |
| Engagement | 20% | EI, peer review, improving the course |
| Midterm | 15% | a fox hunt and a capture-the-flag |
:::

Every lesson after this one has one assignment. You finish what we started in class, change it, or build the other half of it. A 1 means you have mastered it. A 0 means not yet: you may use the feedback to revise it, unless the work is blank, incomplete, or significantly late.

The midterm is individual and take-home. In the fox hunt you find a hidden 915 MHz transmitter with your PlutoSDR, and in the capture-the-flag you decode recordings of unknown signals. For the final project you write your own success criteria. The [syllabus](../../syllabus.md) has the details.
::::

::::{frame} Using Generative AI
:::{present}
| Work | USAFA level | What you may do |
| :-- | :-: | :-- |
| Studying | no limit | Ask AI to explain any topic |
| Assignments, midterm | 3 | Do the work yourself, then ask AI for feedback |
| Final project | 4 | Draft with AI, then test, revise, and explain |
:::

I am pro-AI. I highly encourage you to use generative AI to learn the material outside your graded work, for example to explain a topic or a block that is unclear. Check what it tells you against the lesson and your own flowgraph, because these tools often get RF problems and GNU Radio flowgraphs wrong.

On graded work, USAFA defines seven levels of use, from Level 0, no AI in any manner, to Level 6, unrestricted. Each assignment states its level in its instructions. At Level 3 you do the work yourself, then may ask AI for feedback on it and make your own corrections. At Level 4 AI may also help draft the work, and you must be able to explain every block and every line of it. Name any AI tool you used, and how you used it, in your Documentation statement. The [syllabus](../../syllabus.md) lists all seven levels.
::::

::::{frame} Radios, Radar, and High Power
:::{present}
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px 12px;">
<div style="text-align: center;"><img src="../../viz/img/L01-photo-duty-stations.jpg" alt="Map of duty stations: USAFA in Colorado, Kirtland AFB in New Mexico, Wright-Patterson AFB in Ohio, and Hanscom AFB in Massachusetts" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Where I have been stationed</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-nr-ots.jpg" alt="Neil Rogers at Officer Training School" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Officer Training School</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-ads2.jpg" alt="The Active Denial System 2 on its truck" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Active Denial System 2</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-ig-team.jpg" alt="Five Airmen of the 379th AEW on deployment" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Deployed with the 379th AEW</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-e8c.jpg" alt="An E-8C Joint STARS in flight" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">E-8C Joint STARS</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-rogers-uas-lab.jpg" alt="Neil Rogers in the UAS lab at USAFA" style="height: min(22vh, 24vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Academy Center for UAS Research</div></div>
</div>
:::

I retired from the Air Force as a lieutenant colonel. My degrees are a BS from TU and an MSEE and a PhD from AFIT. I was stationed at Kirtland AFB with AFRL Directed Energy, where I was the section chief for Active Denial and High-Power Sources; at Wright-Patterson AFB with NASIC and twice with AFIT; at Hanscom AFB with AFLCMC; and here in DF. I directed the Academy Center for UAS Research through 2025.
::::

::::{frame} What I Do Now
:::{present}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 12px;">
<div style="text-align: center;"><img src="../../viz/img/L01-photo-usafa-retirement.jpg" alt="Neil Rogers in service dress among cadets, holding a sign that reads Congrats, No More Blues" style="height: min(44vh, 40vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Retired from active duty</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-nr-adi.jpg" alt="Neil Rogers at an Analog Devices booth" style="height: min(44vh, 40vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Now at Analog Devices</div></div>
</div>
:::

I hold the Erdle Chair here at USAFA, and I am a field applications engineer at **Analog Devices**. I work with the team that designs the **ADALM-PLUTO**, the radio you will use in this course. When your PlutoSDR does something strange, tell me, because I can ask the people who built it.
::::

::::{frame} Off the Clock
:::{present}
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px 12px;">
<div style="text-align: center;"><img src="../../viz/img/L01-photo-fam-newhouse.jpg" alt="The Rogers family in their new house" style="height: min(38vh, 30vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Four kids, 11 to 17, and a house to fix up</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-cf-dying.jpg" alt="Neil Rogers flat on the gym floor after a CrossFit workout" style="height: min(38vh, 30vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">CrossFit</div></div>
<div style="text-align: center;"><img src="../../viz/img/L01-photo-trace-guitar.jpg" alt="Neil Rogers playing guitar on stage" style="height: min(38vh, 30vw); width: 100%; object-fit: contain; display: block; margin: 0 auto;"><div style="font-size: 0.8em; line-height: 1.25; margin-top: 5px;">Guitar with the band at Trace, my church</div></div>
</div>
:::
::::

::::{frame} How We Work Together
:::{present}
- **We are learning this together.** I will say when I don't know.
- **Mistakes are part of learning.** Make them here.
- **Ask questions.** No question is dumb.
- **Your turn:** your name, your career plans, and a signal you want to decode.
:::

If something does not make sense to you, it probably does not make sense to someone else in the room either, so ask. When you introduce yourself, tell us too whether you have worked with radios, signal processing, or programming before. Any answer is fine, including none.
::::

::::{frame} How to Use This Site
:class: figure-first

:::{present}
<picture>
<source srcset="../../viz/img/L01-site-bar-dark.png" media="(prefers-color-scheme: dark)">
<img src="../../viz/img/L01-site-bar-light.png"
     alt="The bar at the bottom of every lesson. From left to right it reads ECE 448, present, tools, and the slide number"
     style="max-width: 760px; width: 100%; display: block; margin: 0 auto;">
</picture>
:::
:::{step} **read** shows the whole lesson as one page. **present** shows one slide at a time.
:::
:::{step} **tools** has a pen for writing on the slides. Export your ink before you close the tab.
:::
:::{step} The **slide number** opens a list of every slide and every lesson.
:::
:::{takeaway} Press **?** on any page for help.
:::

The bar is at the bottom of every lesson. Study in **read**, because **present** leaves out most of the explanation. Press <kbd>P</kbd> to switch between them. On a phone, open the help from the **ECE 448** menu at the left of the bar.

The pen works in **present** with a mouse, a finger, or a stylus. Press <kbd>W</kbd> to turn it on, <kbd>1</kbd> to <kbd>4</kbd> to pick a color, <kbd>E</kbd> to erase, and <kbd>B</kbd> for a blank board. Your ink stays in your own browser tab, so nobody else sees it, and it is gone when you close the tab. Press <kbd>X</kbd> first to save the slides with your ink as a PDF.

To print, use **present** for the slides, one to a page, and **read** for the whole lesson.
::::

::::{frame} Join Our Discord
:::{present}
- I will share the invite in class.
- **Set your nickname to your actual name**, so we all know who is talking.
:::

To change your nickname, open our server in Discord, click the server's name, and choose **Edit Server Profile**. On a phone, tap the server's name first. Type your name under **Server Nickname** and save. It changes only in our server, so your name everywhere else on Discord stays the same.
::::

::::{frame} What's Next
:::{present}
- Lesson 2 asks whether a signal will arrive strong enough to use.
- It also has your first assignment.
:::

There is no assignment for this lesson. Before Lesson 2, read the [syllabus](../../syllabus.md), and count the radio links you use in one day. Bring the one you would most like to take apart.
::::
