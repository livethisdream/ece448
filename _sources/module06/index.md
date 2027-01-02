---
frame_view: true
nav: Waveform Applications & RF Reverse Engineering
---

# Module 6 — Waveform Applications & RF Reverse Engineering

::::{frame}
:class: title-frame

<h1 class="frame-title">Waveform Applications &amp; RF Reverse Engineering</h1>

<div class="title-rule"></div>

Real signals, real decoders: CW to AIS, and the unknown signal in between.

Module 6 · Lessons 12–19
::::

::::{frame} The Big Picture
CW, DTMF, HD Radio, mPSK, frequency hopping, ADS-B, and AIS, each built or decoded in GNU Radio, plus the workflow for taking an unknown signal from spectrum to bits.
::::

::::{frame} Learning Objectives (6.1-6.4)

<ol class="lo-list" style="--module: '6'">
  <li>I can transmit and receive CW (Morse) using GNU Radio and decode a received CW stream.</li>
  <li>I can send DTMF tones and decode them from a captured audio signal.</li>
  <li>I can describe how HD Radio works and demodulate an HD Radio signal.</li>
  <li>I can implement an mPSK modulator and demodulator (BPSK, QPSK, 8PSK) and recover carrier and symbol timing.</li>
</ol>
::::

::::{frame} Learning Objectives (6.5-6.8)

<ol class="lo-list" style="--module: '6'; counter-reset: lo 4">
  <li>I can implement FHSS transmission and reception, including hop-sequence synchronization.</li>
  <li>I can perform RF reverse engineering on an unknown signal: identify its modulation, symbol rate, and payload structure, and transmit a signal its receiver accepts.</li>
  <li>I can receive and decode ADS-B messages from aircraft transponders.</li>
  <li>I can receive and decode AIS messages from marine vessels.</li>
</ol>
::::

::::{frame} In This Module (1 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L12-cw/index.html">
    <span class="mt-kind">Lesson · L12</span>
    <h2>CW</h2>
    <p>Send and decode Morse code in GNU Radio. Objective 6.1.</p>
  </a>
  <a class="mt-card mt-lesson" href="L12-lab-cw/index.html">
    <span class="mt-kind">Assignment 12</span>
    <h2>CW</h2>
    <p>Transmit, receive, and decode CW. Objective 6.1.</p>
  </a>
  <a class="mt-card mt-lesson" href="L13-dtmf/index.html">
    <span class="mt-kind">Lesson · L13</span>
    <h2>DTMF</h2>
    <p>Detect DTMF tones in a captured audio signal. Objective 6.2.</p>
  </a>
</div>
::::

::::{frame} In This Module (2 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L13-lab-dtmf/index.html">
    <span class="mt-kind">Assignment 13</span>
    <h2>Dial by Radio</h2>
    <p>Build a transmitter that dials a number over the radio. Objective 6.2.</p>
  </a>
  <a class="mt-card mt-lesson" href="L14-hd-radio/index.html">
    <span class="mt-kind">Lesson · L14</span>
    <h2>HD Radio</h2>
    <p>How HD Radio hides OFDM sidebands beside an FM station, and how to demodulate them. Objective 6.3.</p>
  </a>
  <a class="mt-card mt-lesson" href="L14-lab-hd-radio/index.html">
    <span class="mt-kind">Assignment 14</span>
    <h2>HD Radio</h2>
    <p>Find and demodulate an HD Radio signal. Objective 6.3.</p>
  </a>
</div>
::::

::::{frame} In This Module (3 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L15-mpsk/index.html">
    <span class="mt-kind">Lesson · L15</span>
    <h2>mPSK</h2>
    <p>BPSK, QPSK, and 8PSK in GNU Radio, with carrier and symbol-timing recovery. Objective 6.4.</p>
  </a>
  <a class="mt-card mt-lesson" href="L15-lab-mpsk/index.html">
    <span class="mt-kind">Assignment 15</span>
    <h2>Read an Unknown Signal</h2>
    <p>Work out what a PSK signal is, build the receiver, and read its message. Objective 6.4.</p>
  </a>
  <a class="mt-card mt-lesson" href="L16-fhss/index.html">
    <span class="mt-kind">Lesson · L16</span>
    <h2>Frequency Hopping</h2>
    <p>An FHSS transmitter and receiver that stay on the same hop sequence. Objective 6.5.</p>
  </a>
</div>
::::

::::{frame} In This Module (4 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L16-lab-fhss/index.html">
    <span class="mt-kind">Assignment 16</span>
    <h2>Hunt the Hopper</h2>
    <p>Build a simulated interferer that stops the hopping link, then change the link to get past it. Objective 6.5.</p>
  </a>
  <a class="mt-card mt-lesson" href="L17-rf-reverse-engineering/index.html">
    <span class="mt-kind">Lesson · L17</span>
    <h2>RF Reverse Engineering</h2>
    <p>Take an unknown signal from spectrum to bits with a PlutoSDR and GNU Radio. Objective 6.6.</p>
  </a>
  <a class="mt-card mt-lesson" href="L17-lab-rf-reverse-engineering/index.html">
    <span class="mt-kind">Assignment 17</span>
    <h2>RF Reverse Engineering</h2>
    <p>Build an encoder for the classroom's fan remote and put it on the air. Objective 6.6.</p>
  </a>
</div>
::::

::::{frame} In This Module (5 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L18-adsb/index.html">
    <span class="mt-kind">Lesson · L18</span>
    <h2>ADS-B</h2>
    <p>Receive and decode aircraft ADS-B messages at 1090 MHz. Objective 6.7.</p>
  </a>
  <a class="mt-card mt-lesson" href="L18-lab-adsb/index.html">
    <span class="mt-kind">Assignment 18</span>
    <h2>Track Aircraft</h2>
    <p>Build an ADS-B receiver on the PlutoSDR and list the aircraft overhead. Objective 6.7.</p>
  </a>
  <a class="mt-card mt-lesson" href="L19-ais/index.html">
    <span class="mt-kind">Lesson · L19</span>
    <h2>AIS</h2>
    <p>Receive and decode AIS messages from ships. Objective 6.8.</p>
  </a>
</div>
::::

::::{frame} In This Module (6 of 6)

<div class="module-toc">
  <a class="mt-card mt-lesson" href="L19-lab-ais/index.html">
    <span class="mt-kind">Assignment 19</span>
    <h2>Find the Ships</h2>
    <p>Build an AIS receiver for a new recording and list the ships in it. Objective 6.8.</p>
  </a>
</div>
::::
