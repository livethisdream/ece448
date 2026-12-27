---
frame_view: true
---

# L2 - Noise Figure and Link Budget

::::{frame}
:class: title-frame title-art

<h1 class="frame-title">Noise Figure and Link Budget</h1>

<div class="title-rule"></div>

Today we add every gain and loss between two radios and compare what arrives to the noise floor.

Module 1: Foundations of Detection & Link Budgets · Lesson 2

<div class="title-hero"><img src="../../viz/img/L02-hero.svg" alt=""></div>
::::

::::{frame} Learning Objectives

<ol class="lo-list" style="--module: '1'">
  <li>I can define noise figure and explain how each stage of a receiver chain, the first above all, sets the system's noise performance.</li>
  <li>I can compute a link budget for a specified geometry, transmitter, and antenna configuration, and compare it with the signal an SDR shows.</li>
</ol>
::::

::::{frame} Will the Link Close?
:class: figure-first

:::{present}
<img src="../../viz/img/L02-levels.svg"
     alt="Level diagram of a radio link. The level leaves the transmitter, rises at the transmit antenna, falls a long way over the path, and rises again at the receive antenna. The gap from the noise floor up to the weakest signal the receiver can use is the SNR it needs, and the gap from there up to the received level is the margin"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} A **link budget** follows the signal level from the transmitter to the receiver, in dB.
:::
:::{step} The link **closes** when the received power clears the noise floor by the SNR the modem needs.
:::
:::{step} The extra above that is the **margin**.
:::

Lesson 1 introduced the radios we will use all semester. Before we build anything with them, we need a way to answer the first question of any wireless design: will the signal arrive strong enough to decode? A **link budget** answers it. We start with the transmitter power, add every gain and subtract every loss between the two antennas, and compare what arrives with the receiver's **noise floor**. If the received power clears the floor by the signal-to-noise ratio (SNR) the demodulator needs, the link **closes**, and whatever is left over is the **margin**.

The figure follows the level through one link. Each antenna raises it a little, and the path takes away far more than every other entry combined. Every level on it is something we can look up, measure, or compute, and that is the point of the method: a link budget turns "will it work?" into arithmetic we can check before we transmit. The drone link near the end of this lesson puts the numbers on this picture.
::::

::::{frame} The Spectrum Is Allocated
:class: figure-first

:::{present}
<img src="../../viz/img/L02-us-allocation-chart.png"
     alt="The US frequency allocation chart: every band from 3 kHz to 300 GHz drawn as a colored bar for its assigned services, such as broadcasting, mobile, fixed, aeronautical, maritime, radar, amateur, and satellite"
     style="max-width: 900px; max-height: 54vh; width: 100%; display: block; margin: 0 auto;">
:::
:::{takeaway}
Every band from 3 kHz to 300 GHz has assigned services. Each color is one service, and most bands carry several.
:::

The chart shows every allocation in the United States, from 3 kHz at the top left to 300 GHz at the bottom right, with each colored block a service such as broadcasting, mobile, aeronautical navigation, or radar. The version here is the 2003 edition; the current edition and its legend are on the <a href="https://www.ntia.gov/page/united-states-frequency-allocation-chart" target="_blank" rel="noopener">NTIA allocation chart page</a>. Two things stand out. Almost no band is empty, and most bands are shared by several services. That density is why so much of this course is about finding, identifying, and separating signals rather than generating them.
::::

::::{frame} Who May Transmit Where
:class: figure-first

:::{present}
<img src="../../viz/img/L02-ism-bands.svg"
     alt="The US ISM bands at 6.78, 13.56, 27.12, and 40.68 MHz and at 915, 2450, and 5800 MHz on a log frequency axis, with the tuning range of the course PlutoSDR, 70 MHz to 6 GHz in extended-frequency mode, and 325 MHz to 3.8 GHz as shipped"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The FCC and NTIA allocate every band, and most require a license.
:::
:::{step} The **ISM** bands (915 MHz, 2.4 GHz, 5.8 GHz) allow low‑power unlicensed use, so Wi‑Fi, Bluetooth, and most drones live there.
:::
:::{step} Receiving is unrestricted. Transmitting is not: we transmit only at 915 MHz, and only when the lesson says to.
:::

In the United States the FCC (and the NTIA, for federal users) allocates the radio spectrum, and the allocation chart shows who holds each band. Almost all of it requires a license to transmit. The exceptions that matter most in this course are the **industrial, scientific, and medical (ISM)** bands. Part 15 of the FCC rules lets anyone transmit there at low power without a license, provided they accept interference from everyone else, and that is why Wi-Fi, Bluetooth, and most hobby drones share 915 MHz, 2.4 GHz, and 5.8 GHz.

Two rules govern what we do with the SDRs. Receiving is unrestricted: we can tune anywhere the hardware reaches and look at whatever is there, which is most of this course. Transmitting is not: in class, cadets transmit at 915 MHz into a cable through a 30 dB attenuator, or, if I say so, over the air at low power, and only when the lesson says to. The figure shows where the ISM bands fall against the PlutoSDR's tuning range. In the course's extended-frequency mode it covers all three of the common ISM bands and can transmit in them; as shipped it would miss 5.8 GHz.
::::

::::{frame} The Friis Equation Gives the Received Power
:::{present}
<img src="../../viz/img/L02-friis.svg"
     alt="A transmitting antenna with power Pt and gain Gt sends a wave to a receiving antenna with gain Gr and power Pr at a distance R. The wavefronts between them grow longer and fainter with distance, labeled the same power on a larger sphere. The receiving antenna has an area proportional to wavelength squared"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} We check **line of sight** first. If terrain, buildings, or the curve of the Earth block the path, nothing else in the budget matters.
:::
:::{step} With a clear path, the power, the antenna gains, the wavelength, and the distance set the received power.
:class: result
$$P_r = \frac{P_t\ G_t\ G_r\ \class{q2}{\lambda^2}}{\class{q1}{(4\pi R)^2}}$$
:::
:::{step} The $\class{q1}{(4\pi R)^2}$ is the power spreading over a growing sphere.
:::
:::{step} The $\class{q2}{\lambda^2}$ appears because an antenna of fixed gain has a receiving area proportional to $\class{q2}{\lambda^2}$.
:::
:::{takeaway}
This is spreading, not absorption: free space absorbs nothing.
:::

Every wireless link depends on the same few factors, and the first one to check is **line of sight**: if the path is blocked by terrain, buildings, or the curve of the Earth, nothing else in the budget matters. With a clear path, four things set how much power arrives: the power transmitted, the gains of the two antennas, the wavelength, and the distance.

The **Friis transmission equation** puts them together. $P_r$ is the power the receiving antenna collects and $P_t$ the power the transmitter delivers to its antenna, both in watts. $G_t$ and $G_r$ are the antenna gains, $\lambda$ is the wavelength, and $R$ is the distance between the antennas. The $(4\pi R)^2$ is the power spreading over a growing sphere. The $\lambda^2$ appears because an antenna of fixed gain has an effective receiving area proportional to $\lambda^2$, so the same antenna collects less power at a higher frequency. That is spreading, not absorption: free space absorbs nothing.
::::

::::{frame} Decibels Turn Products into Sums
:::{present}
<img src="../../viz/img/L02-dbm-scale.svg"
     alt="A scale of power in watts beside the same powers in dBm. 120 watts, a transmitter, is plus 50.8 dBm, 1 watt is plus 30, 1 milliwatt is 0, 1 microwatt is minus 30, 1 nanowatt is minus 60, and 1 picowatt, a receiver, is minus 90"
     style="max-width: 520px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} In decibels a power ratio of two is 3 dB, and a ratio of ten is 10 dB.
$$10\log_{10}\frac{P_2}{P_1}$$
:::
:::{step} **dBm** is power relative to 1 mW.
$$\begin{aligned} \class{q1}{P_t} &= 10\log_{10}\frac{120\ \text{W}}{1\ \text{mW}} \\ &= 10\log_{10}(120{,}000) \\ &= \class{q1}{50.8\ \text{dBm}} \end{aligned}$$
:::
:::{step} **dBi** is gain relative to an isotropic antenna, one that radiates equally in every direction.
$$\begin{aligned} G_t &= 1201.2 \to 30.8\ \text{dBi} \\ G_r &= 281.5 \to 24.5\ \text{dBi} \end{aligned}$$
:::
:::{takeaway}
In dB, watts and picowatts fit on one scale, and a product of gains becomes a sum.
:::

A link budget multiplies a long chain of gains and losses, and the numbers span many orders of magnitude: a transmitter puts out watts, and a receiver collects picowatts. Decibels turn those products into sums and keep the numbers readable. A power ratio in decibels is $10\log_{10}(P_2/P_1)$, so a factor of two is 3 dB and a factor of ten is 10 dB.

An absolute power takes a reference: **dBm** is power relative to 1 mW, so 120 W is $10\log_{10}(120{,}000) = 50.8$ dBm, and 1 W is $+30$ dBm. **dBi** is antenna gain relative to an isotropic antenna, one that radiates equally in every direction. The table converts the system in the Friis example on the next slide; with every quantity in dB, the received power is the transmitter power plus the gains minus the losses.

| Parameter | Linear | dB |
| :-- | :-- | :-- |
| $P_t$ | 120 W | $50.8$ dBm |
| $G_t$ | 1201.2 | $30.8$ dB |
| $G_r$ | 281.5 | $24.5$ dB |
::::

::::{frame} The Friis Equation in Decibels
:class: chain

:::{step} We take $10\log_{10}$ of both sides, which turns the product into a sum.
$$\begin{aligned} P_r = {} &P_t + G_t + G_r \\[-3pt] &+ 20\log_{10}(\lambda/4\pi R) \end{aligned}$$
:::
:::{step} The last term is a loss, so we flip its fraction and name it the **free-space path loss** $L_p$.
$$\begin{aligned} P_r &= P_t + G_t + G_r - L_p \\[-3pt] L_p &= 20\log_{10}(4\pi R/\lambda) \end{aligned}$$
:::
:::{step} We write $\lambda = c/f$, which separates the frequency, the distance, and the constants.
$$\begin{aligned} L_p = {} &20\log_{10} f + 20\log_{10} R \\[-3pt] &+ 20\log_{10}(4\pi/c) \end{aligned}$$
:::
:::{step} With $f$ in hertz and $R$ in meters, the constant is $-147.55$ dB.
:class: result
$$\begin{aligned} L_p = {} &20\log_{10} f \\[-3pt] &+ 20\log_{10} R - 147.55 \end{aligned}$$
:::
:::{takeaway}
At 3.7 GHz over 80 km, $L_p = 191.4 + 98.1 - 147.55 = 141.9$ dB. The system of the last slide receives $50.8 + 30.8 + 24.5 - 141.9 = -35.8$ dBm.
:::

Taking $10\log_{10}$ of both sides of the Friis equation turns the product into the sum $P_r = P_t + G_t + G_r - L_p$, with the wavelength and distance factor collected into the **free-space path loss** $L_p$. Writing $\lambda = c/f$ with the frequency in hertz and the distance in meters collects every constant into the $-147.55$ dB term, $20\log_{10}(4\pi/c)$, which is the form to use with a calculator:

$$\begin{aligned} L_p = {} &20\log_{10} f_\text{Hz} \\ &+ 20\log_{10} R_\text{m} - 147.55 \end{aligned}$$

For the system in the table, at 3.7 GHz over 80 km, the path loss is $191.4 + 98.1 - 147.55 = 141.9$ dB. The received power is then $50.8 + 30.8 + 24.5 - 141.9 = -35.8$ dBm. Every link budget in this course is this sum, with more terms for the losses a real link adds.
::::

::::{frame} Doubling the Distance Adds 6 dB of Path Loss
:::{present}
<img src="../../viz/img/L02-path-loss.svg"
     alt="Free-space path loss against distance from 0.5 to 30 km for 915 MHz, 2.45 GHz, and 5.8 GHz: three parallel lines on a logarithmic distance axis. At 3 km they read 101.2, 109.8, and 117.3 dB. A step on the top line shows that doubling the distance adds 6 dB"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Path loss grows as $20\log_{10} R$, so doubling the distance adds the same amount anywhere on the line.
$$\begin{aligned} &20\log_{10}(2R) \\ &= 20\log_{10}R + \class{q1}{6\ \text{dB}} \end{aligned}$$
:::
:::{step} Ten times the distance adds 20 dB.
$$\begin{aligned} &20\log_{10}(10R) \\ &= 20\log_{10}R + 20\ \text{dB} \end{aligned}$$
:::
:::{step} Frequency behaves the same way with fixed-gain antennas, so each doubling of frequency adds 6 dB too.
:::
:::{takeaway}
At 3 km a 915 MHz link loses 8.6 dB less than a 2.45 GHz link, so at the same power and gain it reaches farther.
:::

Path loss grows as $20\log_{10} R$, so every doubling of distance adds 6 dB, and every factor of ten adds 20 dB. The frequency term behaves the same way with fixed-gain antennas. The table gives the path loss at 3 km for the three common ISM bands, the points marked on the figure.

| 3 km at | Path loss |
| :-- | :-- |
| 915 MHz | 101.2 dB |
| 2.45 GHz | 109.8 dB |
| 5.8 GHz | 117.3 dB |

That is why a 915 MHz telemetry radio outranges a 2.4 GHz radio at the same power and antenna gain: at 3 km the 915 MHz link loses 8.6 dB less.
::::

::::{frame} Gain Depends on Direction
:class: compare

:::{step} Seen from the side, an omnidirectional whip radiates toward the horizon and not straight up or down.
<img src="../../viz/img/L02-ant-vertical.svg"
     alt="Vertical cut of an omnidirectional antenna's gain pattern in dB: a figure eight, strongest toward the horizon, with nulls straight up and straight down">
:::
:::{step} Seen from above, the same whip radiates equally in every horizontal direction.
<img src="../../viz/img/L02-ant-horizontal.svg"
     alt="Horizontal cut of the same antenna's gain pattern in dB: a circle, equal in every horizontal direction">
:::
:::{step} A directional antenna puts its **gain** into one beam. At the edge of its **beamwidth** the gain is 3&nbsp;dB lower.
<img src="../../viz/img/L02-ant-directional.svg"
     alt="Gain pattern of a directional antenna in dB: one narrow main beam with its half-power edges, 3 dB below the peak, marked 10 degrees either side, for a 20 degree beamwidth">
:::
:::{takeaway}
The datasheet gives the gain at the peak of the beam. A drone that banks points its beam away and loses several dB.
:::

An antenna turns the voltages and currents in a circuit into a radiated wave, and back again, and it comes in many forms: wire dipoles, horns, parabolic dishes, slotted waveguides, and phased arrays. A good one does two jobs: it sends energy in the directions we want and suppresses it elsewhere, and it moves as much power as possible between the circuit and space. **Directivity** measures the first, how much stronger the radiation is in the best direction than on average. **Gain** is directivity times efficiency, quoted in dBi against an isotropic antenna, and it is the number that goes in the Friis equation.

The panels show the two kinds the course uses, as gain in dB relative to the peak, with a ring every 10 dB. An omnidirectional antenna, like the whip on an SDR, radiates equally in every horizontal direction but not straight up or down. A directional antenna puts its gain into one beam. The gain on a datasheet is the peak, along that beam, and the **beamwidth** is the angle between the points where the pattern falls 3 dB below the peak. A drone that banks, a handheld radio held sideways, or two linear antennas at right angles to each other can each lose several dB, so a budget either assumes the worst orientation or states the one it assumes. Every cable, connector, and filter between the radio and its antenna also subtracts its **insertion loss**; a few meters of thin coax at 2.4 GHz loses a dB or more.
::::

::::{frame} Every Stage Lowers the SNR
:::{present}
<img src="../../viz/img/L02-noise-figure.svg"
     alt="Two spectra on the same scale, a signal peak over noise. Out of the stage both the peak and the noise are higher, but the noise has risen more, so the SNR out is smaller than the SNR in"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The **signal-to-noise ratio** compares the signal power to the noise power.
$$\text{SNR} = \frac{P_\text{sig}}{P_\text{noise}}$$
:::
:::{step} A stage raises the signal and the noise together, and it adds a little noise of its own, so the SNR falls.
:::
:::{step} The **noise figure** says by how many dB.
:class: result
$$\text{NF} = 10\log_{10}\frac{\class{q1}{\text{SNR}_\text{in}}}{\class{q2}{\text{SNR}_\text{out}}}$$
:::
:::{step} A cable's noise figure equals its loss, and a good **low-noise amplifier (LNA)** is near 1 dB.
:::
:::{takeaway}
A perfect, noiseless stage has a noise figure of 0 dB. Typical receivers fall between 2 and 8 dB.
:::

The **signal-to-noise ratio** (SNR) is the signal power over the noise power, and it is the one noise number this course uses. It decides whether a receiver can decode: Lesson 3 shows what a digital signal looks like as the SNR falls, and every lab after that turns a noise slider and watches.

Every stage of a receiver adds a little noise of its own, so the SNR always gets worse on the way through. In the figure an amplifier raises the signal by its gain, but the noise rises by more, because the amplifier's own noise adds to the noise it amplified. The **noise figure** NF says by how much, in dB: it is the SNR at a stage's input over the SNR at its output. A perfect, noiseless stage has NF $= 0$ dB, and typical receivers fall between 2 and 8 dB. Two cases are worth knowing. A passive loss at room temperature, a cable or a filter, has a noise figure equal to its loss: 3 dB of coax lowers the SNR by 3 dB. A **low-noise amplifier (LNA)** is built to add as little noise as possible while it raises the signal, and a good one is near 1 dB. A general-purpose SDR front end trades noise performance for frequency coverage and usually lands at several dB.
::::

::::{frame} The First Stage Sets the Noise Figure
:class: figure-first

:::{present}
<img src="../../viz/img/L02-cascade.svg"
     alt="An antenna feeding three stages in a row, with noise factors F1, F2, F3 and gains G1, G2, G3. An arrow into each stage stands for the noise it adds: the first adds in full, the second is smaller, divided by G1, and the third is smallest, divided by G1 G2"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The first stage's noise factor counts in full.
$$\class{q1}{F_1}$$
:::
:::{step} The gain ahead of the second stage divides its extra noise.
$$\frac{\class{q1}{F_2 - 1}}{\class{q2}{G_1}}$$
:::
:::{step} Both gains ahead of the third stage divide its extra noise.
$$\frac{\class{q1}{F_3 - 1}}{\class{q2}{G_1 G_2}}$$
:::
:::{step} Their sum is the noise factor of the chain.
:class: result
$$\begin{aligned} F = {} &F_1 + \frac{F_2 - 1}{G_1} \\ &+ \frac{F_3 - 1}{G_1 G_2} + \cdots \end{aligned}$$
:::
:::{takeaway}
Here $F$ and $G$ are linear ratios, not dB. Behind a 20 dB LNA, a stage's noise counts one hundred times less.
:::

A receiver is a chain of stages, and the formula on the slide combines their noise factors $F_n$, the noise figures as linear ratios, and their linear gains $G_n$ into the noise factor of the whole chain:

$$\begin{aligned} F = {} &F_1 + \frac{F_2 - 1}{G_1} \\ &+ \frac{F_3 - 1}{G_1 G_2} + \cdots \end{aligned}$$

Each stage after the first contributes its extra noise divided by all of the gain ahead of it, so behind a 20 dB LNA a stage's noise counts one hundred times less than it would at the antenna. The first stage sets the floor, so it should have a low noise figure and enough gain to make everything after it unimportant.
::::

::::{frame} The LNA Goes First
:class: compare

:::{step} The LNA's gain divides all the noise after it.
<img src="../../viz/img/L02-cascade-a.svg"
     alt="Antenna, LNA, cable, SDR. A bar shows the noise factor: almost all of it is the first stage, the LNA">

$$\begin{aligned} F &= \class{q1}{1.259} + \class{q2}{\frac{0.995}{100} + \frac{5.31}{50.1}} \\ &= 1.375 \ \to\ 1.4\ \text{dB} \end{aligned}$$
:::
:::{step} A cable ahead of the LNA counts in full.
<img src="../../viz/img/L02-cascade-b.svg"
     alt="Antenna, cable, LNA, SDR. The noise factor bar is about twice as long, most of it the cable">

$$\begin{aligned} F &= \class{q1}{1.995} + \class{q2}{\frac{0.259}{0.501} + \frac{5.31}{50.1}} \\ &= 2.618 \ \to\ 4.2\ \text{dB} \end{aligned}$$
:::
:::{step} With no LNA, no gain divides the SDR's noise.
<img src="../../viz/img/L02-cascade-c.svg"
     alt="Antenna, cable, SDR. The noise factor bar is about nine times as long as with the LNA at the antenna, and most of it is the SDR">

$$\begin{aligned} F &= \class{q1}{1.995} + \class{q2}{\frac{5.31}{0.501}} \\ &= 12.59 \ \to\ 11.0\ \text{dB} \end{aligned}$$
:::
:::{takeaway}
The LNA belongs at the antenna: any loss ahead of it adds to the noise figure dB for dB.
:::

The three panels show what that means in practice, with the noise factor of each chain drawn to one scale. The parts are an LNA with NF 1 dB and 20 dB of gain, 3 dB of coax, and an SDR with NF 8 dB. The formula needs them as linear ratios:

| Part | Noise factor $F$ | $F - 1$ | Gain $G$ |
| :-- | :-- | :-- | :-- |
| LNA | $10^{0.1} = 1.259$ | $0.259$ | $10^{2} = 100$ |
| Coax | $10^{0.3} = 1.995$ | $0.995$ | $10^{-0.3} = 0.501$ |
| SDR | $10^{0.8} = 6.310$ | $5.310$ | not needed |

The same three parts give a system noise figure of 1.4 dB with the LNA at the antenna, 4.2 dB with the cable ahead of the LNA, and 11.0 dB with no LNA at all. In the first two arrangements the gain ahead of the SDR is $100 \times 0.501 = 50.1$. Any loss in front of the first amplifier adds to the noise figure dB for dB, because nothing ahead of it divides it down, which is why the LNA belongs at the antenna.
::::

::::{frame} Bandwidth and Noise Figure Raise the Noise Floor
:class: figure-first

:::{present}
<img src="../../viz/img/L02-noise-floor.svg"
     alt="An axis from minus 180 to minus 100 dBm. The noise in 1 Hz at 290 K sits at minus 174. An arrow adds 60 dB for 1 MHz of bandwidth and reaches minus 114, and a second arrow adds a 7 dB noise figure and reaches the noise floor at minus 107"
     style="max-width: 1100px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} **Thermal noise** is $kTB$. At 290 K that is $-174$ dBm in each hertz.
$$\begin{aligned} kT &= 1.38\times10^{-23} \times 290 \\ &= 4.0\times10^{-21}\ \text{W/Hz} \end{aligned}$$
:::
:::{step} The noise grows with the bandwidth the receiver lets through, here 1 MHz.
$$\class{q1}{10\log_{10}10^6 = 60\ \text{dB}}$$
:::
:::{step} The receiver's **noise figure**, here 7 dB, adds on top, and the sum is the **noise floor**.
:class: result
$$\begin{aligned} N_\text{floor} = {} &{-174} + \class{q1}{10\log_{10}B} \\ &+ \class{q2}{\text{NF}} \\ = {} &{-174} + \class{q1}{60} + \class{q2}{7} \\ = {} &{-107.0}\ \text{dBm} \end{aligned}$$
:::
:::{takeaway}
Halving the bandwidth lowers the floor by 3 dB, which is one reason narrowband signals such as CW reach so far.
:::

Where does the noise come from? Electrons moving at random in every resistor produce **thermal noise**, a noise power $kTB$ in a bandwidth $B$, where $k = 1.38\times10^{-23}$ J/K is Boltzmann's constant and $T$ is the temperature. At the standard 290 K, $kT = 4.0\times10^{-21}$ W, or $-174$ dBm, in each hertz, the number to remember. **Shot noise**, from current flowing through semiconductor junctions, and smaller sources such as generation-recombination, temperature-fluctuation, and quantum noise add to it; a receiver lumps them all into one **noise temperature**, the $T$ that would give the same $kTB$.

The noise a receiver sees grows with the bandwidth it lets through, and its own noise figure adds on top, so its **noise floor** in dBm is the sum on the slide:

$$N_\text{floor} = -174 + 10\log_{10}B + \text{NF}$$

For example, 1 MHz of bandwidth and a 7 dB noise figure put the floor at $-174 + 60 + 7 = -107.0$ dBm. Narrowing the bandwidth lowers the floor, 3 dB for every halving, which is one reason narrowband signals such as CW reach so far.
::::

::::{frame} The Atmosphere Adds Little Below 10 GHz
:::{present}
<img src="../../viz/img/L02-atmosphere.svg"
     alt="Sea-level attenuation from 1 to 350 GHz on log axes. Below 6 GHz, where the course SDRs work, oxygen and water vapor each absorb less than 0.01 dB per km. Water vapor peaks near 22 and 183 GHz, and oxygen peaks at 15 dB per km near 60 GHz"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Below 6 GHz, where our SDRs work, the clear atmosphere absorbs less than 0.01 dB/km.
:::
:::{step} Oxygen absorbs about 15 dB/km near 60 GHz, and water vapor peaks near 22 and 183 GHz.
:::
:::{step} Rain, foliage, walls, and people add loss at any frequency. A couple of walls can take 10 dB or more.
:::
:::{takeaway}
These losses are hard to predict exactly, which is one reason a link budget carries margin.
:::

Free space absorbs nothing, but the atmosphere does, and how much depends on frequency. The chart is the clear-air absorption at sea level from the ITU-R model. Below 6 GHz, which covers every band our SDRs reach, the clear atmosphere is nearly transparent: less than 0.01 dB/km. Above that, water vapor adds loss, and near 60 GHz oxygen absorbs about 15 dB/km. Rain, foliage, walls, and people in the path add loss at any frequency, and an indoor Wi-Fi budget can lose 10 dB or more through a couple of walls. These losses are hard to predict exactly, which is one reason a link budget carries margin.
::::

::::{frame} SNR and Margin
:::{present}
<img src="../../viz/img/L02-margin.svg"
     alt="Three levels: the received power at the top, the sensitivity below it, and the noise floor at the bottom. The gap from the noise floor to the received power is the SNR, and the gap from the sensitivity to the received power is the margin"
     style="max-width: 540px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} The received SNR is the received power minus the noise floor, both in dBm.
$$\class{q1}{\text{SNR}} = P_r - N_\text{floor}$$
:::
:::{step} The **sensitivity** $P_\text{sens}$ is the weakest signal the receiver can use, and its datasheet quotes it in dBm.
:::
:::{step} The **margin** is how far the received power sits above the sensitivity.
$$\class{q2}{\text{margin}} = P_r - P_\text{sens}$$
:::
:::{step} Fading, a bad antenna angle, or a wet radome each take a few dB, so we design for about 10 dB of margin.
:::
:::{takeaway}
The link closes when received power clears the floor by the SNR the receiver needs. Path loss sets the size of the problem, and the first stage sets the floor.
:::

The received SNR is the received power minus the noise floor, both in dBm. Every receiver needs some minimum SNR to decode reliably, and that sets its **sensitivity**, the weakest signal it can use, which radio datasheets quote directly in dBm. The **margin** is how far the received power sits above the sensitivity.

A link with 0 dB of margin works only on a good day. Fading, a bad antenna angle, a wet radome, or a warmer receiver all take a few dB at unpredictable times, so a typical design goal is about 10 dB of margin.

The whole lesson comes to this: a link closes when the received power clears the noise floor by the SNR the receiver needs. Path loss sets the size of the problem, and the first stage of the receiver sets the floor.
::::

::::{frame} Example Problem: A Drone Link
:::{present}
Does a $2.45\ \text{GHz}$ drone link close over $3\ \text{km}$ with at least $10\ \text{dB}$ of margin?

| | Radio | Antenna | Cable |
| :-- | :-- | :-- | :-- |
| Transmitter | $630\ \text{mW}$ | $4\ \text{dBi}$ | $1.5\ \text{dB}$ |
| Receiver | $-93\ \text{dBm}$ sensitivity | $1\ \text{dBi}$ | $1.5\ \text{dB}$ |

The drone may bank to the edge of its antenna's $20^\circ$ beamwidth.
:::

:::{admonition} Example problem — solution
:class: tip
From the 2025 slides. The goal is at least 10 dB of margin.

| Parameter | Value |
| :-- | :-- |
| $P_t$ | 630 mW |
| $P_{rx,\text{min}}$ (sensitivity) | $-93$ dBm |
| $G_{tx}$ | 4 dBi |
| $G_{rx}$ | 1 dBi |
| $f$ | 2.45 GHz |
| $R_\text{max}$ | 3 km |
| Max bank angle (HPBW) | $20^\circ$ |
| Insertion loss (radio to antenna) | 1.5 dB each side |

The 20° is the drone antenna's half-power beamwidth, and the bank is limited so the ground station stays at its edge, which costs 3 dB.

| Quantity | Work | Result |
| :-- | :-- | :-- |
| Transmit power | $10\log_{10}(630)$ | $28.0$ dBm |
| EIRP | $28.0 - 1.5 + 4.0$ | $30.5$ dBm |
| Path loss | $20\log_{10}(2.45\times10^9) + 20\log_{10}3000 - 147.55$ | $109.8$ dB |
| Received | $30.5 - 109.8 - 3.0 + 1.0 - 1.5$ | $-82.8$ dBm |
| Margin | $-82.8 - (-93)$ | $10.2$ dB |

The link meets the 10 dB goal. The effective isotropic radiated power, **EIRP**, is the transmit power plus the antenna gain minus the transmit-side losses, the power an isotropic antenna would need to produce the same signal along the beam; regulators limit it in the ISM bands.

The figure is the level diagram from the start of the lesson with these numbers on it. The path takes almost 110 dB, far more than every other entry combined, and the signal still arrives 10.2 dB above what the receiver needs.

<img src="../../viz/img/L02-link-ledger.svg"
     alt="Level diagram of a 2.45 GHz drone link: 28.0 dBm leaves the transmitter, the 3 km path removes 109.8 dB, and minus 82.8 dBm reaches the receiver, 10.2 dB above the receiver's minus 93.0 dBm datasheet sensitivity"
     style="max-width: 720px; width: 100%; display: block; margin: 0 auto;">
:::
::::

::::{frame} Link Budget Explorer
:class: viz-frame

:::{depth}
The widget starts on the drone link above. The four steps are the transmitter, the level after the transmit antenna, the level after the path, and the receiver input after the remaining losses; the dashed gray line is the noise floor and the dotted navy line is the sensitivity. The path is purple and the margin is teal. The widget builds the sensitivity from a bandwidth, a noise figure, and a required SNR; the drone preset is set to match the datasheet's $-93$ dBm. Drag the distance to 6 km and watch the margin drop by 6.0 dB. Raise the bandwidth to 20 MHz and watch the floor rise by 13 dB, so a wideband link loses range for the same power. Then try the two other presets. The Wi-Fi link loses 10 dB to walls and needs 25 dB of SNR for a fast modulation, so it has little margin even at 50 m. The GPS link arrives about 18 dB *below* the noise floor; a GPS receiver still works because it correlates the signal against a code it already knows, which pulls the signal back out of the noise.
:::

:::{present}
<iframe src="../../viz/link-budget.html"
        width="100%" height="484"
        style="border: 1px solid #cddce9; border-radius: 6px;"
        loading="lazy"
        title="Link budget explorer: transmitter power, frequency, distance, antenna gains, losses, bandwidth, noise figure, and required SNR, with the level diagram, the noise floor, and the margin">
</iframe>
:::
::::

::::{frame} Reading SNR on an SDR
:class: compare

:::{step} We tune the PlutoSDR flowgraph to 99.9 MHz, with the gain on Manual at 40 dB.
<img src="../../viz/img/L02-grc-fm.png"
     alt="Part of the Lesson 5 FM flowgraph in GNU Radio Companion: a PlutoSDR Source at 2.4 MS/s with manual gain, feeding a QT GUI Sink">
:::
:::{step} We read the station's peak and the floor beside it, and subtract to get the SNR.
<img src="../../viz/img/L02-snr-read.svg"
     alt="Simulated spectrum of one FM station at 99.9 MHz, about 200 kHz wide, over a flat noise floor. The gap from the floor to the peak is marked as the SNR">
:::
:::{step} We change the sink's FFT Size from 2048 to 4096, and the floor drops 3 dB.
<img src="../../viz/img/L02-fft-size.svg"
     alt="Simulated spectrum of the same station at FFT sizes 2048 and 4096. At 4096 both the station and the noise floor are 3 dB lower">
:::
:::{takeaway}
The axis is in dBFS with an offset, not dBm. An SNR is the difference of two levels on one axis, so it needs no calibration.
:::

This is a demo I run, with background from PySDR's *Noise and dB* chapter; cadets run the same flowgraph themselves once the Lesson 5 install is done. It is `L05-fm-spectrum.grc`, a PlutoSDR Source feeding GNU Radio's spectrum display:

1. Run it with the center frequency at 99.9 MHz (or any local station) and the gain slider at 40 dB. The PlutoSDR Source's gain mode is Manual, so its AGC does not move the levels while we read them.
2. Read the station's peak and the floor beside it. The difference is the SNR. Tune a weak station and compare.
3. In the sink's FFT Size menu, go from 2048 to 4096. The floor drops 3 dB.

The vertical axis is in decibels relative to the full scale of the analog-to-digital converter, **dBFS**, offset by a fixed amount the sink adds, not in dBm. Turning it into dBm takes a calibration against a known source, but an SNR does not need one: it is the difference between two levels on the same axis. In step 3 each FFT bin gets half as wide and holds half the noise, so the floor drops 3 dB. A 200 kHz FM station spans many bins, so its level drops 3 dB too and the displayed SNR stays the same; a narrow carrier, all in one bin, would stay where it was and its SNR would rise. The two spectra on the slide are simulated.
::::

::::{frame} Sources
:class: read-only doc-links

This lesson follows Dr. Rogers's 2025 slides, <a href="../../legacy/L02-noise-figure-link-budget.pdf" target="_blank" rel="noopener">Link Budget</a>, for its topics, order, and worked examples. Background reading:

- PySDR, <a href="https://pysdr.org/content/noise.html" target="_blank" rel="noopener">Noise and dB</a>: decibels, noise power, and SNR.
- PySDR, <a href="https://pysdr.org/content/link_budgets.html" target="_blank" rel="noopener">Link Budgets</a>: path loss, noise figure, and an end-to-end budget.

The hands-on step, reading SNR off a spectrum display, is a demo I run with the Lesson 5 PlutoSDR flowgraph, `L05-fm-spectrum.grc`, which cadets repeat from Lesson 5.
::::

::::{frame} Summary
:class: read-only

| Idea | What it is | Number to remember |
| :-- | :-- | :-- |
| Friis | $P_r = P_t + G_t + G_r - L_p$ | check line of sight first |
| Path loss | $20\log_{10}f + 20\log_{10}R - 147.55$ | $+6$ dB per doubling of $R$ or $f$ |
| Antenna gain | directivity $\times$ efficiency, in dBi | 3 dB down at the beamwidth edge |
| Noise figure | $\text{SNR}_\text{in}/\text{SNR}_\text{out}$ in dB | LNA about 1 dB; passive loss NF $=$ loss |
| Cascade | $F_1 + (F_2 - 1)/G_1 + \cdots$ | the first stage dominates |
| Thermal noise | $kTB$ at 290 K | $-174$ dBm/Hz |
| Noise floor | $-174 + 10\log_{10}B + \text{NF}$ | $-114$ dBm in 1 MHz before NF |
| Sensitivity | floor $+$ required SNR | from the radio's datasheet |
| Margin | received $-$ sensitivity | design for about 10 dB |
::::

::::{frame} Assignment: The Drone Link at 915 MHz
:::{present}
<img src="../../viz/img/L02-assignment.svg"
     alt="A ground station antenna on the left and two drones to its right. The near drone is 3 kilometers away, the link from class. The far drone is at an unknown distance R, drawn in purple, where the margin is 10 dB. Both links are at 915 MHz"
     style="max-width: 560px; width: 100%; display: block; margin: 0 auto;">
:::
:::{step} Move the class drone link to 915 MHz. Change nothing else, and find the margin at 3 km.
:::
:::{step} Find the distance $\class{q1}{R}$ where the margin falls to 10 dB.
:::
:::{step} Explain why the lower frequency changes the received power, even though the antenna gains are the same.
:::
:::{step} Set the Link Budget Explorer to your link and compare its margin with yours.
:::
:::{takeaway}
Turn in your budget with one line per entry, your $R$, and your explanation.
:::

This assignment changes one thing in the example problem, the frequency. Use the same radios, antenna gains, and cable losses, and keep the 3 dB for the drone at the edge of its beam. Assume a clear line of sight at every distance.

1. **The budget.** Write the budget at 915 MHz and 3 km in a table like the one in the solution above, with the work for each entry, and find the margin.
2. **The distance.** Find the distance where the margin falls to 10 dB. The transmitter, the gains, and the losses do not change with distance, so only the path loss can use up the extra margin.
3. **The reason.** In two or three sentences, explain why the received power changes with frequency when the gains stay the same. The Friis frame has what you need.
4. **The check.** In the Link Budget Explorer, start from the drone preset and set the frequency and distance to yours. If its margin and yours differ by more than about 0.2 dB, find out why.

Do the work by hand or in Python, and include a documentation statement.

**Generative AI: Level 3** (syllabus, Generative AI). Work the budget and write the explanation yourself. You may then ask an AI tool to check your work or point out a mistake, and make your own fixes. Name the tool and what it did in your documentation statement.
::::

::::{frame} What's Next
:::{present}
- Lesson 3 shows what a digital signal looks like as the SNR falls.
- Lesson 4 opens the SDR and its front end, where the noise figure is set.
:::

Today we took the receiver's sensitivity from its datasheet, the $-93$ dBm in the drone example, and that number rests on the SNR the receiver needs. Lesson 3 shows what that SNR protects. A digital modulation places its symbols at points, and the noise floor we computed today spreads each received symbol into a cloud around its point. Turn the noise up and the clouds grow until samples land in a neighbor's region; the SNR a radio needs is whatever keeps that from happening too often.

Lesson 4 then opens the SDRs themselves: the RF front end, the mixer and filters, and the analog-to-digital converter, which together set the noise figure, the bandwidth, and the dynamic range we used in today's budget. Before the next lesson, be able to compute a free-space path loss and a noise floor to within a dB, since every lab in this course starts by checking that the signal is there on the display.
::::
