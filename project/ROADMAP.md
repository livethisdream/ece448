# ECE 448 roadmap

Last updated 2026-12-26. Read with ECE 444's `project/ROADMAP.md`, whose
working rules apply here.

## Course philosophy (Neil, 2026-10-17)

**This is an applications course. Teach only enough theory to get by.**

**Watch what the signal does; don't calculate it** (Neil, 2026-10-21). We use
real radios to observe effects and, when it helps, tie them back to theory.
This is the line the landing page, syllabus, and Lesson 1 use.

Every lesson exists to get a real signal built, received, or decoded in
GNU Radio. Theory earns a place only when the application needs it, and only
as much as the application needs. Write lesson pages, slides, and lab
packets with these rules in mind:

- **Start with the signal, not the math.** Open with what the cadet will
  build or decode and why it matters. Bring in theory when the flowgraph
  needs it.
- **No derivations for their own sake.** State the result, say what it means
  for the flowgraph (a block parameter, a sample rate, a filter length), and
  move on. ECE 447 is the course that derives things.
- **Do more than you explain.** Most of each period goes to flowgraphs,
  captures, and live demos. A slide of equations needs a demo or a block
  diagram right after it.
- **Assess what cadets can build.** Labs, the midterm, and the final project
  grade working flowgraphs and decoded signals. Proofs are not graded.

### Sources and noise (Neil, 2026-10-21)

**The point is to build flowgraphs and modulate and demodulate signals,
not to calculate BER or probability of error.** About half the class has no
communications background. The rules below override anything in a lesson
written before this date.

- **Sources, in order.** (1) Neil's 2025 slides for the lesson, in
  `book/extras/legacy/`; they are the primary source, and a lesson keeps
  their topics and order. (2) The GNU Radio wiki and its tutorials
  (wiki.gnuradio.org). (3) PySDR (pysdr.org). Material from none of these
  stays out unless a flowgraph needs it to set a block parameter.
- **Noise is something to watch, not to calculate.** Show what happens as
  noise goes up: the constellation spreads, the eye closes, the text breaks,
  the audio hisses. No Eb/N0, no BER or Pe formulas, no Q-functions, no
  error-rate curves against theory. The one noise number the course uses is
  SNR as the SDR display shows it (Lesson 2), and only where a slider or a
  display needs it.
- **Labs observe; they do not predict from formulas.** Part 1, Predict, may
  ask for a block setting (a sample rate, a decimation, a filter cutoff), a
  quick arithmetic step a flowgraph needs, or what a display will show. It
  does not ask cadets to predict error rates, SNR tables, or loop limits.
  Part 2, Measure, turns a slider and records what the cadet sees; Part 3,
  Analyze, asks open questions about what changed and why, in words. (Part
  names from 2026-11-21; see "Labs follow 444's lab rules" under Settled.)
- **No practice sets** (Neil, 2026-11-21). The lab packet is the homework.
- **Deckless lessons** (L5, L8, L11, L12, L15, L16 and later ones without a
  2025 deck) follow the GNU Radio tutorials and PySDR for scope, and stay at
  the level of the lessons that do have decks.

### How Neil teaches it (2026-10-21)

Neil taught 2025 by walking through the GNU Radio tutorials
(wiki.gnuradio.org) with GNU Radio Companion or GQRX on screen the whole
period. That is why several lessons have no 2025 deck: the tutorials were
the material. A lesson is a guided walkthrough, not a chapter.

- **Name the tutorial.** Each lesson lists the GNU Radio wiki tutorial
  pages it follows (and PySDR chapters, if any) and follows their sequence.
  Where a lesson has a 2025 deck, the deck sets the topics and the tutorials
  supply the hands-on steps.
- **The page is a demo script.** Frames walk through what to build, run, and
  watch in GRC or GQRX, in the order Neil does it live. Explanation is the
  minimum needed to know what to look at.
- **The PlutoSDR is the radio, and GNU Radio is the tool** (Neil,
  2026-10-29). This rule outranks the SDR Flex bullet below.
  - Every receive and transmit path a lesson or lab uses is a GNU Radio
    flowgraph with a PlutoSDR Source or Sink (`soapy_plutosdr_*` or
    `iio_pluto_*`).
  - **Pluto URI:** course flowgraphs use `ip:192.168.2.1` (Neil,
    2026-10-29), not a blank URI. Windows (with ADI's driver) and Linux
    reach it as is; macOS does not support the Pluto's default RNDIS USB
    mode, so L5 tells Mac users to switch the Pluto to NCM or use the
    `usb:` URI from `iio_info -s`. Two Plutos on one laptop (L17) use
    `usb:` URIs.
  - The course Plutos run in extended-frequency (AD9364) mode, 70 MHz to
    6 GHz, so FM broadcast, HD Radio, and AIS are in range. A Pluto
    streams a few MS/s continuously over USB 2.0, so wider signals are
    captured in bursts.
  - Where GNU Radio has a module for a signal, the lesson uses it:
    gr-adsb (`gnuradio-adsb`, shipped in radioconda) for ADS-B, with
    gr-air-modes named as the other module.
  - **HD Radio is gr-hdradio** (Neil, 2026-11-06): the course's own
    module, `livethisdream/gr-hdradio`, Python blocks over libnrsc5 (HD
    Radio Receiver, HD Radio Decoder, HD File Sink). Pick any sample rate
    and any programs; the files a station sends come out as PDUs.
    nrsc5 is not on conda-forge, so radioconda does not ship it;
    `scripts/install_nrsc5.sh` in gr-hdradio builds it from a pinned
    master commit, because only master takes complex float input
    (v3.2.0 has no `--iq-input-format cf32`). The session hook builds
    both here.
  - **Every cadet is issued a PlutoSDR**, and every lesson and lab is
    written for it. Other radios are not banned, but no lesson names,
    requires, or is written around one (no HackRF, no ADALM-PHASER); an
    RTL-SDR appears at most as one optional line. Lesson threads never
    add hardware Neil has not named. SDR Flex is
    an optional quick look. GQRX, dump1090, and other apps appear only as
    optional extras.
  - **URH is out** (Neil, 2026-10-29): it is end of life and does not
    work. L17's analysis is done in GNU Radio.
  - **Synthesized signals go out at 915 MHz or as recordings** (Neil,
    2026-10-29). A signal the course generates (ADS-B, AIS, FSK, PSK,
    CW, hopping, a simulated remote) is never sent on its real
    frequency: it is recorded as SigMF, or transmitted at 915 MHz, either
    into a cable or over the air at low power, as Neil chooses for that lab.
    **No inline attenuator** (Neil, 2026-12-28: "We don't need those and I
    don't have that many"): the cable goes straight from TX to RX, and every
    transmitting flowgraph's TX attenuation starts at 60 dB and stops at
    30 dB, which keeps the RX input below its few-dBm limit. Live
    reception of real signals on their own frequencies (FM, HD Radio,
    ADS-B aircraft) is unchanged.
- **SDR Flex is an explore tool** (Neil, 2026-10-21; narrowed 2026-10-29
  by the rule above). Neil's own
  `livethisdream/sdr-flex` starts at the spectrum and builds a GNU Radio
  flowgraph behind each drag, demodulator, and decoder, so a lesson can show
  cadets the flowgraph they just made. Use it for receive-and-explore steps
  (a band, an unknown signal, HD Radio, ADS-B, AIS, L17's reverse
  engineering).
  - **Which version.** The full version (Docker image, or the server against
    the cadet's own GNU Radio) carries the external decoders (rtl_433,
    dump1090, direwolf, and others) and live radios. The browser version
    (livethisdream.github.io/sdr-flex) needs no install but lacks those
    decoders; use it only for steps that work on its example captures or
    the client-side decoders.
  - **Write explore steps as actions** (tune, select a signal, demodulate,
    attach a decoder). The GNU Radio flowgraph is the path every cadet
    takes; SDR Flex is optional.
  - **Go/no-go: first week of January 2027.** Neil is testing it on macOS
    and Windows (outside WSL it is untested, and the image is amd64 only).
    Until then no lab *requires* SDR Flex; after it, the Integrator makes
    SDR Flex the only named tool or leaves GQRX as written.

This rule is meant to stand out. ECE 444's conventions (shell, voice,
budgets, checks) still apply. Where 444 would put a derivation on screen,
448 puts a flowgraph there.

## Settled (Neil, 2026-10-17)

- **Seven modules approved** (lesson list below).
- **The midterm is a CTF** (Neil, 2027-01-01), which may include a fox hunt.
- **Drop the 2025 "Theory Project"** (nobody remembers what it covered).
  L2–L3 got ordinary practice sets, like every other lesson then; practice
  sets were retired on 2026-11-21.

- **mPSK is its own lesson** (L15, about two periods), using the GNU Radio
  tutorial in `ECE448-faculty/L19_MPSK`. It wasn't on the 2025 schedule.

- **Teach it the way ECE 444 is taught**: same site, shell, voice, and checks.
  Keep L01 and the decisions in `ECE448_PROJECT.md`. Spring 2027.
- **Keep the old site's seven modules, and fit in every 2025 lesson.**
  Lessons are numbered by topic (the ECE 444 rule: lessons are topics, not
  periods), so periods that repeat a topic merge into one lesson. Flex days,
  project days, and the midterm are calendar entries, not numbered lessons.
- **The 2025 per-signal projects become ECE 444-style lab packets.** Each
  packet is a child page `LNN-lab-<slug>` titled "LNN Lab — <Topic>". It has
  three parts and one submission, which is one Gradescope assignment. The
  parts were Pre-Lab, Bench, and Writeup; from 2026-11-21 they are Predict,
  Measure, and Analyze (below).
- **Grades use the 2025 weights**: Final Project 40%, Assignments
  25%, Engagement 20%, Midterm 15%. Assignments are graded 1 or 0
  and count with the labs (Neil, 2026-12-29).
- **Objectives** are the two-level "I can…" list (module.N). Neil reviews
  them before anything is scaffolded.

- **SigMF is the preferred data format** (Neil, 2026-10-23). A recording a
  cadet downloads, or one a lab has them make, is a SigMF pair: the samples in
  `<name>.sigmf-data` and the sample rate, center frequency, and datatype in
  `<name>.sigmf-meta`. The data file is raw samples, so a File Source reads it
  with the type the meta file names. Converted 2026-11-06: the L5 Lab
  recording (`fm_capture`, a SigMF Sink, read by L7's SigMF Source) and L14's
  test file and lab capture. L14's are `cu8`, which GNU Radio 3.10's SigMF
  blocks do not take, so a File Sink or byte File Source handles the samples
  and `L14-hd-test-tx.grc`'s `write_meta` snippet writes the meta file.

- **Midterm (Neil, 2026-11-01; changed 2027-01-01).** Individual and take
  home, one PDF. The CTF is the only midterm, here and in the University of
  Tulsa course. A fox hunt may be one of its challenges, not a part of its own.
  - **Fox hunt:** the fox sends at 915 MHz over the air at low power. It
    might be a PlutoSDR or one of Neil's LoRa radios, so the page
    says "a PlutoSDR or a LoRa radio", names no model, and gives no LoRa
    setting beyond 915 MHz. Cadets hunt with their own PlutoSDR and their
    own antennas or the Pluto's; no directional antenna is issued.
    `MT-foxhunt.grc` is the receiver (spectrum, waterfall, channel power in
    dBFS, ADC level). Objective 5.3 now reads "using a PlutoSDR, an antenna,
    and GNU Radio".
  - **CTF:** a set of SigMF recordings of unknown signals, released by
    Neil; cadets find, identify, demodulate, and decode each to a flag
    worth points, with a writeup per flag. The set will be a subset of an
    existing public CTF (Neil, 2027-01-01), **not yet picked**; the public page lists no
    signals, points, or recordings. A practice set (generator, flags,
    solutions) is private, in `ECE448-faculty`.
  - **Grade:** the number of flags and the quality of the report (Neil,
    2027-01-01). The split is not set. A flag counts only with a writeup.

- **Final project (Neil, 2026-11-05).** Individual; every milestone is
  turned in on Gradescope, and outside help is documented as usual.
  - **GNU Radio is encouraged, not required.** Any SDR software may carry
    the radio path; GNU Radio is the course tool and the recommended route,
    and the PlutoSDR is still the radio. Objective 7.3 now reads "using an
    SDR, preferably with GNU Radio".
  - **Levels set the grade.** The proposal defines A, B, and C levels; the
    final report and live demonstration show which one was reached, and
    that level sets the final-project grade, on top of the five binary
    milestone checkpoints. The grade for each level is TBD; the page says
    Neil gives it in class.
  - **Milestones:** Proposal, Background Research, Design Description,
    Prototype Update, Final Report and Presentation; dates are "on the
    course schedule".
  - **Ideas:** no FPV jammer (the FPV detector stays, receive only); Meteor-M
    LRPT replaces NOAA APT, whose satellites were retired in 2025; the ADS-B
    generator transmits at 915 MHz only.
  - The final project's legacy deck is set to `[]`; the page covers it.

- **Labs are puzzles: build it, recover it (Neil, 2026-11-26 and 11-27).**
  This rule leads every lab rule below it; where a 444 lab rule pulls toward
  measurement, this one wins. Neil: "The point of the class is not to measure
  every little dB of SNR or bandwidth. It's to see how modulated signals are
  built and how to recover them." And: "It's a class of puzzles and thinking,
  not a traditional comms class." On L8: "the lab is simple: write a decoder
  to recover the message. We build the encoder and modulator in class, they
  demodulate and decode."
  - **The goal is a recovered message** (audio, text, bits) or a working link,
    or a transmitted signal that a given receiver decodes, never a reading. A lab is a puzzle with that goal: often a recording whose
    settings the cadet works out from the spectrum and the waveform (the L8
    Lab's `L08-lab-unknown`, recorded by Neil), or a signal that will not
    decode until the cadet finds out why.
  - **The lab builds whichever half the class did not, or both** (Neil, 2026-11-28:
    "Sometimes the lab will be the 'build the transmitter' part of the
    puzzle"). Most often the class builds the encoder and modulator and the
    lab has the cadet build the demodulator and decoder that undo them. Just
    as often the other way: the class or a provided receiver fixes what must
    arrive, and the lab has the cadet build the transmitter that a given
    receiver decodes (a known flowgraph, Neil's receiver, a classmate's, or
    an off-the-shelf decoder). Or both (Neil, 2026-11-28: "it might be both
    ... we might discuss the principles of a signal chain and then build the
    tx and rx chain"): the lesson discusses how the chain works, and the lab
    has the cadet build the transmitter and the receiver end to end. Every
    way, the goal is the same: a message that comes through. **Vary the
    shape across the term** (Neil, 2026-11-28: "I like to give them
    variety"): no long run of labs with the same half to build. The plan,
    lab by lab (Neil, 2026-11-28; a lab session follows its row):

    | Lab | Shape | The puzzle |
    | :-- | :-- | :-- |
    | L5 First flowgraphs | Both | build a tone source and an FM receiver; hear a station |
    | L6 AM | Both | build the AM, DSB-SC, and SSB transmitters and their receivers; recover the message |
    | L7 AM/FM receivers | Receiver | get audio and the station name out of broadcast FM |
    | L8 FSK | Receiver | decode Neil's recording, tones and baud unknown |
    | L10 PAM | Both, end to end | get your own line across the PAM link in software, investigate delay, 2-PAM against 4-PAM, and four pulses with their matched filters (rectangle, two triangles, RRC), then send it over a cable loopback (Neil, 2026-12-31: "The PAM assignment was to get it working end-to-end over a loopback"; "an investigation of some of the relevant factors... Delay, noise tolerance vs pam levels"; "different kinds of matched filters... triangle should work too") |
    | L11 Custom block | Both | write a signal detect gate, first as an Embedded Python Block and then in a module (Neil, 2026-12-31: "a simple on ramp. Going into a made up protocol seems like a lot for a first cut at a custom block") |
    | L12 CW | Receiver | write the CW decoder, then copy your own line through a PlutoSDR (Neil, 2026-12-29: "I was thinking just build a decoder") |
    | L13 Dial by Radio | Transmitter | dial a number once per press over narrowband FM, and read it back on the class receiver |
    | L14 HD Radio | Receiver | demodulate one digital subcarrier of KUT, then find a live station's sidebands |
    | L15 Read an Unknown Signal | Receiver | work out a PSK recording's modulation, symbol rate, and carrier, and read its message |
    | L16 Hunt the Hopper | Both | build a follower interferer that stops the hopping link, then change the link to get past it; simulated in software and proved over a cable loopback, never over the air (Neil, 2026-12-31: "The Interferer is simulated for educational purposes only") |
    | L17 Reverse engineering | Transmitter | the class decodes three real recordings of a Hunter remote together (one button, three address settings); Neil gives each cadet the address and command (Neil, 2027-01-02: "for the assignment, i'll give the students the address and command"), and the lab builds the encoder that sends them to a second Pluto (Neil, 2026-12-30: "The idea is not to decode, but to encode and transmit. We'll do the decode in class"); bonus, turn the light on, sent on the fan's own frequency at very low power, in the classroom and nowhere else: the one exception to the 915 MHz rule (Neil, 2026-12-29) |
    | L18 Track Aircraft | Receiver | build the ADS-B receiver and list the aircraft overhead |
    | L19 Find the Ships | Receiver | work out a new AIS recording's settings and list its ships |
    | L20 OFDM on the Pluto | Both | move the class OFDM link from a simulated channel to a PlutoSDR and a cable |
  - **Guided steps toward the goal**, with checkpoints ("you should now see two
    clusters"), not a recipe of readings. Steps say what to build and what to
    look for; the thinking is the cadet's.
  - **Predict means reason, not compute a number:** what kind of signal is
    this, what will the spectrum or constellation look like after this block,
    which receiver block undoes which transmitter step. Predict First widgets
    ask that, never "how many dB".
  - **Impairments are puzzles to diagnose and fix** (an offset, a phase flip, a
    wrong rate, a missing filter), not parameters to sweep and tabulate. No
    SNR, bandwidth, or threshold sweeps.
  - **The packet records the thinking:** the settings the cadet worked out, a
    screenshot at each checkpoint, the recovered message, and two or three
    Part 3 prompts on how the chain works and why each fix worked. A table
    holds only what the cadet had to work out (tones, baud, a gain) or the
    message itself. The lean shape, the procedure box, and the documentation
    statement still hold.
  - **Departure from 444:** 444's packets are measurement-centered
    (predicted beside measured) because 444 is a measurement course. 448
    keeps the shape and the macros but not the measurement focus.
  - **Everything is an assignment** (Neil, 2026-12-30: "Labs and assignments
    are kind of the same thing for this class"; "Let's just call everything an
    assignment"). A cadet never reads "lab". **One assignment per lesson, with the
    lesson's number** (Neil, 2026-12-30, on 19A and 19B: "Feels like we just
    miscounted. Let's do it right"). L2-L20 have one each, and there are no
    letters. Where a lesson had both, the one that builds or recovers the whole
    signal stayed; the smaller one came off. **An assignment is about the
    signal, never a niche detail of it** (Neil, same day: "focusing on niche
    aspects of those signals, which isn't the intent of the course"). Each
    counts once in the 25%. File names and URLs keep "lab".
  - **Structure comes off in stages** (Neil, 2026-12-30: the L17 Lab was
    "overstructured. In the past, I said 'here's a capture, sort out the
    protocol, create an encoder/decoder, turn on the light (maybe as a bonus).
    Your deliverable is a report that describes your work and includes the
    flowgraph'"; "stages sounds right"). L5-L8 stay guided. L10-L11 give a
    goal and a few checkpoints, with no block-by-block steps. L12-L20 are a
    one-page brief and a report, graded 1 or 0 against the brief's short list:
    no Part 1, no tables, no steps, hints on the page under "If You're Stuck".
    **No page or sentence count on an open report, the midterm, or the final
    project** (Neil, 2026-12-31: "It'll take as many as needed"). The earlier,
    more structured assignments are fill-in, so they may set a length.
    Safety rules for transmitting stay as steps. The L17 Lab is the model;
    the rest of 12 to 20 follow it since 2026-12-31. Where this conflicts with a lab rule
    below, this wins for an open lab.
  - **Labs to bring in line:** L8's offset-limit steps become a diagnose-and-fix
    step; L10 is PAM end to end (rewritten 2026-12-31); L5-L7 get a light pass; L11-L18
    are written to this rule from the start.
- **Labs follow 444's lab rules; no practice sets (Neil, 2026-11-21).** ECE
  444 settled its lab rules between 2026-11-08 and 11-17 (its CLAUDE.md,
  ROADMAP §4 "Lessons are topics" through "The lean shape", COURSE_SPEC §M5,
  VOICE.md 27-43, and the write-lesson skill). They apply here as adapted
  below; VOICE.md 27-43 and `.claude/skills/write-lesson/SKILL.md` carry
  them. Neil, on practice sets: "I don't really need practice sets. The labs
  are the main thing."
  - **A lesson prepares for its lab.** It works every method Part 1 needs,
    with a worked example on the page or a one-line recap linking the lesson
    that worked it, and it never prints a value that equals an answer-key
    value. Its worked examples, figures, and widget defaults use settings the
    lab does not use. This merges 444's rule with 448's of 2026-10-21 ("No
    public page prints a lab answer"). A 448 lesson is still presented in
    class within `BEATS` (20), unlike a 444 Module 3 lesson, which is a
    reading page.
  - **Preparing for the Lab.** A lesson with a lab ends its content with a
    read-only "Preparing for the Lab" frame that points to Part 1 of its
    lab's packet; until a module session reworks that lab, it points to the
    current packet's Pre-Lab. A reworked lesson's frame maps each Part 1
    item to the step that checks it, as 444's L21 does. A lesson without a
    lab has no such frame and no Practice frame.
  - **The lab page has cadets predict first.** It presents, in order: the
    title; the objectives; **The Big Picture**, which lists what is measured
    by what is set or switched, with step ranges and no outcomes, expected
    traces, or predicted numbers; **Predict First**, a widget that hides its
    answer until the cadet commits and asks, and hides it again on any
    change; then **one beat per procedure block**, three or four bullets of
    what the cadet does, with the numbered steps and entry boxes in the
    frame's read-mode text. Equipment and setup folds into the first block.
    `LAB_BEATS` in `scripts/verify/budgets.py` is 10, as a ceiling, not a
    target ("Visuals are always better"). Read-only after the procedure:
    **No Hardware?** (448's version: the SigMF recording or the simulated
    flowgraph a cadet uses without a working PlutoSDR or signal), **Your
    Part 2 Entries**, **Lab Packet**, **For Part 3** (only what the analysis
    asks for), and a one-line **What's Next**. No step states a value Part
    1 predicts; it says to compare with the prediction. **No teaching on the
    lab page**: a frame that explains goes in the lesson, or goes. Every
    entry box's label reads `Step N: what it is (unit)`.
  - **One packet, one submission, one Gradescope assignment**, in three
    parts that replace Pre-Lab, Bench, and Writeup. "Bench" never appears
    where a cadet reads it (VOICE.md 28).
    - *Part 1, Predict*: individual, before the period. The Predicted cell of
      every quantity Part 2 measures, with the work shown for one row of each
      table. It gives only what a cadet cannot be expected to know, states no
      result, and lists no steps. Every Part 1 item sets up a prediction, a
      setting, or a step that Part 2 uses; anything else comes out.
    - *Part 2, Measure*: in class, on the cadet's own PlutoSDR. The Measured
      cells of the same tables, and no prose questions.
    - *Part 3, Analyze*: after the lab. Two or three open prompts about what
      this lab measured. None names the finding, its direction, or its cause,
      and none would fit another lab unchanged (VOICE.md 43). The first page
      says an answer is graded on a claim, the evidence, the reasoning, and
      the uncertainty; the key lists what a strong answer notices, not one
      model paragraph.
    - **The lean shape**: about four pages. Predicted sits beside measured:
      each table appears once, with a Predicted and a Measured column per
      quantity, or a Predicted row directly above the Measured row where
      pairs do not fit. A predicted cell is shaded with a gray box drawn
      inside the cell, never `\cellcolor` (which covers the rules, so a run
      of predicted cells reads as one gray block on screen), and is named
      `p1.<the Part 2 field name>`; a cell with no prediction shows a dash.
      Boxes line up (VOICE.md 34). The macros are not in `latex/` yet; the
      first module session to rework a packet adds them in one shared file.
      444's L21 blank packet is the worked example of the shape.
    - **The procedure at a glance** (Neil, 2026-11-22: the packet should not
      depend on the lab page to make sense, "that way you can read the lab
      packet and still have an idea of what the flow is"). Page 1 carries a
      framed `procbox` (`latex/ece448_labpacket.tex`) listing the lab page's
      procedure blocks, one line each with their step ranges: what is built,
      received, or measured, and with which flowgraph. It is the flow, not the
      steps, and states no value Part 1 predicts; the lab page keeps the full
      procedure. The L5 packet is the worked example.
    - **The documentation statement closes the packet** (Neil, 2026-11-22):
      `\docstatement` (`latex/ece448_labpacket.tex`) puts a framed
      Documentation box with a fillable field at the bottom of the last page,
      per the Dean's documentation policy ("Documentation: None" if no help).
      It is the packet's last line, after Part 3.
    - **Few measured cells: the forest, not the trees** (Neil, 2026-11-21:
      "we don't have too many 'measure this...' cells in the labs. When they
      do that, they miss the forest for the trees"). A lab records only the
      readings its Part 3 prompts and its one or two big ideas need, usually
      a handful per run, not every value a step shows. A screenshot of the
      whole picture beats a column of numbers read off it; a step that only
      gets the cadet to the next one asks for no entry. Before adding a
      cell, name the Part 3 prompt or the comparison that uses it; if none
      does, cut it. Fewer cells also mean fewer predictions in Part 1.
    - **No invented people and no invented readings** (VOICE.md 41). The
      data is the cadet's own. A real classmate in the room, as in L5's and
      L7's fallback pairing or L12's hand-keyed message, is not an invented
      person, but no problem hands the cadet someone else's readings.
  - **A provided block is taught to the depth of what to expect** (444,
    Neil, 2026-11-17: "enough to know what to expect, but not enough to be
    able to implement the algorithms on their own"). For gr-adsb,
    gr-hdradio, gr-rds, and any other out-of-tree or library block a lab
    hands the cadet: its purpose, its place in the chain, a before-and-after
    picture, and what each control does, with only the relations Part 1
    uses, and no walk through its source. L11 is the exception by subject:
    there the cadet writes the block.
  - **Answers stay as 448 has them.** Packet `.tex` sources are public in
    `latex/`, and their answers come from
    `ECE448-faculty/lab-keys/src/*_solutions.tex` through `\keysol`
    (CLAUDE.md, "Public repo"). 444 differs: its packet sources live in its
    faculty repo, because each holds its solutions inline. Do not move 448's.
  - **448's own rules still hold**: the PlutoSDR only; 915 MHz, by cable
    with TX attenuation at 30 dB or more, or at low power over the air, for anything
    the course transmits; SigMF; the three flowgraph steps (normalize,
    compile, run); an applications course, with no Eb/N0, BER, or
    probability-of-error math; first person; never MATLAB.
  - **Practice sets are retired.** No lesson links one. L5-L8 and L10-L19
    carry the Preparing for the Lab frame (L18 and L19 both point to the
    L18–L19 Lab, whose Pre-Lab covers both). L2, L3, L4, L9, and L20 lost
    their Practice frame, and L1 never had one. The practice sources in
    `latex/` and the PDFs in `book/extras/practice/` stay in the repo,
    unlinked, as in 444. `mech_check.sh` no longer builds or checks a
    practice set; its gate 7 now checks that a lesson with a lab links its
    committed packet from a Preparing for the Lab frame, and that no lesson
    links a practice PDF. The syllabus no longer counts practice problems
    toward engagement.
  - **Labs still to rework**, one module session each, in this order. Each
    one: the lab page to the predict-first shape with a Predict First
    widget, the packet to the lean shape with Predict / Measure / Analyze,
    the lesson's Preparing for the Lab frame pointed at Part 1, every
    "bench" out of the lab page, the packet, and the lesson, and the
    lesson's worked examples checked against Part 1.
    - Module 2: L5 Lab.
    - Module 3: L6 Lab, L7 Lab.
    - Module 4: L8 Lab, L10 Lab.
    - Module 5: L11 Lab.
    - Module 6: L12 Lab, L13 Lab, L14 Lab, L15 Lab, L16 Lab, L17 Lab, and
      the L18–L19 Lab.

### The ECE 343 lesson format (Neil, 2026-12-26)

448's site follows ECE 343: step frames, the takeaway bar, four layouts, a
title page with a hero figure, and the pen. `CLAUDE.md`, "Converting a
lesson", holds the rules. The decisions specific to 448:

- **Assignments, not problems.** "There won't be many practice problems here -
  every lesson will bring an assignment associated with finishing what we
  started, or modifying it." So 448 has no solution-release machinery. The
  assignment is a step frame just before "What's Next", titled "Assignment:
  ...", and it asks only for what the cadets can do by that lesson: no
  decoding a PSK signal in L3 ("that's like end of course stuff"), and no
  GNU Radio or radioconda before L5. Python work is a Jupyter notebook under
  `book/extras/notebooks/` that needs only NumPy and Matplotlib, since cadets
  bring their own Jupyter setup (Neil, 2026-12-27). Worked answers go in
  `ECE448-faculty/assignments/`, never here.
- **Build and Explain** (Neil, 2026-12-28 and 29): "any assignment we send out
  as a Jupyter notebook ends up being a good candidate for autograder", GRC
  files too, "I would want to pair that with some critical thinking
  questions." Each assignment is two Gradescope submissions. Each is graded 1
  or 0, with no point values on a page (Neil, 2026-12-29). *Build*: the cadet
  uploads the `.ipynb` or `.grc` and an autograder answers
  at once, without giving away the target. *Explain*: two critical
  thinking questions that the file cannot answer, graded by Neil, with the
  documentation statement. Autograders and their tests live in
  `ECE448-faculty/autograders/`, never here. Any name an autograder depends on
  (a cell, a block ID) is stated in the assignment. L3 and L5 are the pilot;
  the other lessons follow once Neil has tried them in Gradescope.
- **Generative AI levels** (Neil, 2026-12-27), from the Dean of Faculty's
  seven levels (July 2025), as in ECE 343: lesson assignments, labs, and the
  midterm are Level 3; the final project is Level 4. Every assignment, lab
  page, and packet states its level (`latex/ece448_genai.tex` for packets),
  and `book/syllabus.md` section 8 holds the table. A new assignment states
  its level in the same words.
- **Math.** Every step of the math already in a lesson is shown; no derivation
  is added.
- **Screenshots.** "Real GNURadio screenshots are important": they stay, in GNU
  Radio's own colors.
- **Old decks** leave the lesson pages and stay on the Materials page.
- **Labs** take the shell, title page, and colors only.
- **Order.** L2 and L3 are the pilot. After Neil has looked at them, L1 and the
  rest follow about three at a time, one PR a batch.

## Lesson list (approved by Neil, 2026-10-17)

Neil, 2026-10-17: keep the seven-module structure from the old site
syllabus, and make sure it holds every lesson from the 2025 list. Lessons
are numbered by topic. Each "(LAB)" period in the old schedule becomes a
lab under its lesson.

| Module | Lessons and labs |
| :-- | :-- |
| 1 · Foundations of Detection & Link Budgets | L1 Course Introduction · L2 Noise Figure and Link Budget · L3 Signal Space |
| 2 · SDR & GNU Radio Foundations | L4 SDR Introduction · L5 GNU Radio Introduction → L5 Lab |
| 3 · Analog Modulation | L6 AM Simulation → L6 Lab · L7 AM and FM Receivers (incl. broadcast FM and RDS) → L7 Lab |
| 4 · Digital Modulation | L8 FSK → L8 Lab · L9 PAM Theory · L10 ASCII over PAM → L10 Lab |
| 5 · Custom Blocks & Midterm | L11 Out-of-Tree Modules and Custom Blocks → L11 Lab · Midterm (CTF, calendar) |
| 6 · Waveform Applications & RF Reverse Engineering | L12 CW → L12 Lab · L13 DTMF → L13 Lab · L14 HD Radio → L14 Lab · L15 mPSK (about 2 periods) → L15 Lab · L16 Frequency Hopping → L16 Lab · L17 RF Reverse Engineering (PlutoSDR, GNU Radio, remotes) → L17 Lab · L18 ADS-B · L19 AIS → L18–L19 Lab ADS-B/AIS |
| 7 · Final Project | L20 QAM and OFDM · project days and presentations (calendar) |

## Objectives

Use the seven-module objectives already in `book/syllabus.md` (1.1–7.4),
since they follow this structure. Two changes:

- **3.3** also covers RDS.
- **6.4** (mPSK) adds carrier and symbol-timing recovery.
- **5.3–5.4** become the midterm: a fox hunt and a CTF.

## Open

- Spring 2027 meeting periods and calendar dates.

## Status (2026-10-17)

- **Shell ported.** The site runs on ECE 444's shell (by way of ECE 343):
  frame pages, the bottom bar, the verify scripts, and the voice and review
  skills. `scripts/scaffold_lessons.py` holds the manifest. All 20 lessons,
  13 labs, the midterm, and the final project have generated pages, linking
  their legacy slides where those exist. `jupyter-book build --all` runs with
  no warnings, and `check_shell`, `check_frames`, and `check_bar` pass.
- **L1 rebuilt** (Neil, 2026-12-31: "I want a good hook, with a 'why' and a
  'what'", and "I like a spectrum tour too"). It opens with the classroom fan
  (a remote, then a PlutoSDR, turn on its light), tours seven bands in
  SDR Flex (Neil, 2027-01-01; his demo only, with `L01-spectrum-tour.grc` as the
  backup and as the cadets' own tour after Lesson 5), then why software radios, what the course builds,
  and who Neil is. The demo setup is in `ECE448-faculty/lesson-notes/`.
- **L01 converted** to a frame page. Its deck now loads its images, and its
  schedule matches the new lesson list.
- The syllabus, landing page, and materials page are rewritten for the seven
  modules, the 2025 weights, the lab packets, and the fox-hunt-and-CTF
  midterm. The applications-first philosophy is stated in the syllabus and on
  the landing page.

## Trial lessons (master thread, before lesson threads start)

- **L2 done (2026-10-18).** Frame page (18/20 beats), deck (19 slides), three
  figures from `scripts/graphics/l02_figures.py`, the `link-budget.html`
  widget (drone, Wi-Fi, and GPS presets), and a 5-question practice set.
  `mech_check.sh 02 noise-figure-link-budget` passes with 0 failures.
- **L3 done (2026-10-18).** Frame page (16/20 beats), deck (17 slides), five
  figures from `scripts/graphics/l03_figures.py`, the
  `constellation-explorer.html` widget (live symbols through noise, measured
  against predicted BER), and a 5-question practice set. It closes L2's open
  question: the drone's 14 dB is QPSK at $10^{-5}$ plus a real-receiver
  allowance. `mech_check.sh 03 signal-space` passes with 0 failures.
- **Phone-width math (2026-10-18).** Neil found L2 equations scrolling on his
  phone. `scripts/verify/check_math.py` now gates every lesson at 320, 360,
  and 390 px, and it caught one L3 equation before it shipped.
- **L5 and the L5 Lab done (2026-10-18).** The first flowgraph lesson: two
  `.grc` files and a Python IQ script under `book/extras/grc/`, real GRC and
  QT GUI screenshots taken from GNU Radio 3.10.9 running under Xvfb, a
  sampling-wheel widget for complex sampling and aliasing, a simulated FM-band
  figure labeled as simulated, a short practice set, and the first lab packet
  (Pre-Lab, Bench, Writeup). The FM flowgraph needs an RTL-SDR, so it is
  compiled but not run. `mech_check.sh 05 gnu-radio-intro` passes.
- **Beat budgets.** `scripts/verify/budgets.py` had carried ECE 444's
  per-lesson exceptions, which let 448's L05-L14 run to 30 beats. They are
  gone; every 448 lesson is held to 20.
- What L2 settled for the lesson threads:
  - The practice harness is in `latex/` (ported from 444). It needs
    `livethisdream/latex-tools` attached and TeX Live installed (the session
    hook does both).
  - A lesson that serves two objectives puts one `Learning Objective M.N:`
    line per objective in its practice banner, which is what `mech_check`
    looks for.
  - Every lesson ends its content with an application frame that says how
    the idea shows up on the SDR (for L2, reading SNR off a dBFS display).
    This is the applications-first rule made concrete.
  - Once a lesson is converted, its manifest entry gets `[]` for decks. The
    legacy PDF stays listed on the materials page.

## Lesson threads, first batch (2026-10-19)

- **L6, L8, and L9 done** in three overnight lesson threads (PRs #9, #11,
  #10), merged together after one Integrator review round. Each thread passed
  its own checklist, and an independent review still found about a dozen
  items per lesson, including one real technical error apiece (L6's
  overmodulation threshold, L8's claim about the I trace, L9's matched-filter
  gain). **Keep the Integrator review pass for every batch:** a reviewer per
  lesson recomputes every number and re-runs the flowgraphs before anything
  merges.
- **Lab KEYs.** Lesson threads cannot attach `ECE448-faculty`. The Integrator
  builds each lab's KEY from the reviewed head and opens the faculty PR, which
  merges with the lesson PR.
- **Tooling the threads asked for**, now in `scripts/grc/`: `grc_shot.py`
  takes `--size WxH`, finds a flowgraph's embedded Python blocks, and runs
  Audio Sinks on ALSA's null device; `grc_canvas.sh` sets GRC's window size
  in `grc.conf`, because bare Xvfb cannot resize it.
- L6 and L9 now have `[]` for decks; their legacy PDFs stay on the materials
  page.

## Lesson threads, second batch (2026-10-19)

- **L4, L7, and L10 done** (PRs #13, #14, #16). The threads now ran their own
  reviewer before opening a PR, and the Integrator review still found real
  errors: L4 quoted the PlutoSDR's burst rate as a streaming rate and claimed
  one receiver chain for all four radios; L7 had the de-emphasis mismatch
  backwards and no build-it-yourself part in its lab; L10 cabled the
  PlutoSDR's TX straight to its RX with no attenuator and leaked its pre-lab
  answers onto the lesson page. Keep both review passes.
- **Lab rules from this batch:** every lab has a build-from-an-empty-canvas
  part; the lesson page never prints the numbers its lab asks cadets to
  predict; any TX-to-RX cable carries an inline attenuator (superseded 2026-12-28:
  TX attenuation at 30 dB or more, no inline attenuator); anything only
  simulated says so.
- **Bench checks for Neil** before the labs run: the L7 receivers on a live
  station, and the L10 PlutoSDR cable link across 30-89 dB TX attenuation,
  with no inline attenuator, including whether zero-IF DC tracking biases
  long runs of zeros.
- **gr-rds** is in the session hook; L7's RDS flowgraphs need it.

## Lesson threads, third batch (2026-10-20)

- **L11, L12, and L13 done** (PRs #18, #20, #19). Each thread ran two or three
  reviewers of its own, and the Integrator review still found blocking items:
  L11 called 433.92 MHz an ISM band and printed Pre-Lab answers; L12's
  PlutoSDR path would have reached the receiver about 40 dB below what its
  controls could show; L13 shipped a 6.9 MB vector spectrogram and a public
  script that printed the KEY's tables.
- **More rules:** a figure with more than a few thousand marks is rasterized
  (`rasterized=True`, about 150 dpi) and stays under about 100 KB; a
  downloadable script never prints a lab's answers; a PlutoSDR flowgraph
  that runs through a cable carries an AGC, as L10's and L12's do.
- **Lab keys and reference code** now live in `ECE448-faculty`:
  `lab-keys/` for the KEY PDFs and `lab-solutions/` for code a cadet writes
  (L11's Key Timer) or a full script whose public copy was trimmed (L13).
- **L11 Windows route:** WSL2 with Ubuntu 24.04 first, then an Embedded
  Python Block, then a teammate's laptop. Open for Neil.
- **Bench checks for Neil:** L12's PlutoSDR cable link across 30-89 dB, and
  the finished Assignment 13 flowgraph on a Pluto.
- **Next batch:** L14 to L16.

## Lesson threads, fourth batch and fidelity passes (2026-10-21)

- **L14, L15, and L16 done** (PRs #22, #24, #23). Four fidelity passes took L2
  to L13 back to the 2025 slides under "Sources and noise" (PRs #27, #29, #28,
  #26). The site now has no Eb/N0, BER, or Q-function anywhere a cadet sees it.
- **Lab answers are private** (Neil, 2026-10-21). Every lab packet prints its
  answers through `\keysol{<id>}`. The values live in
  `ECE448-faculty/lab-keys/src/*_solutions.tex`, `latex/build_lab.sh` reads
  them through `KEYDIR` (default: a sibling clone of the faculty repo), and a
  KEY build without them stops with an error. `*_solutions.tex` is
  gitignored here. Answers from before the split are still in this repo's git
  history.
- **No public page prints a lab answer.** That covers lesson and lab pages,
  decks, practice sets and their solutions, widgets, and `.grc` descriptions.
  A lab uses inputs of its own, so its answers differ from the lesson's worked
  examples, and lesson demos run at settings the lab does not use. "Expected
  Numbers" frames are gone.
- **Bench checks for Neil:** the KEY values marked as estimates in PR #29
  (L5 to L8, notably L7's click onsets), L15's PlutoSDR link and zero-IF DC
  tracking, and L14 on a live HD station with nrsc5.
- **Settled after the batch** (Neil, 2026-10-29): objective 6.4 drops "verify
  constellation behavior against theory"; the legacy HD Radio deck is the one
  he taught from; the L13 answer left in public history is not worth a new
  capture (regenerate only if L13's lab is reworked for another reason).

## Lesson threads, fifth batch (2026-10-29)

- **L17, L18-L19, and L20 done** (PRs #35, #37, #36). L1-L20 are converted.
- **Simulated signals, real ones where they exist.** L17's demo and lab
  devices are simulated remotes; the lab adds a graded receive-only capture of
  a real remote the cadet owns. ADS-B is live at USAFA; AIS is a simulated
  two-channel recording, because no ships are in range. Every handed-out
  recording is SigMF, and each lab recording comes from a private generator in
  `ECE448-faculty/lab-solutions/` that reproduces it byte for byte.
- **Generators that could transmit say they must not.** 1090 MHz (ADS-B) and
  161.975/162.025 MHz (AIS) carry safety-of-life traffic; their flowgraphs
  write files only, and their descriptions say never to connect a transmitter.
- **Bench checks for Neil** (updated for the Pluto sweep, 2026-10-29):
  L17's two-Pluto link at 915 MHz (cable only) read in
  `L17-chips.grc`, and `L17-explore-pluto.grc` live at 433.72 and
  314.8 MHz; L20's `L20-band-pluto.grc` bursts at 20 MS/s on Wi-Fi
  (2.437 GHz) and LTE (729-756 MHz); live ADS-B on a Pluto with gr-adsb.
- **L17 over-the-air fan demo** (Neil, 2026-10-29): L17 closes with a
  demo by Neil that operates the classroom's Hunter fan over the air, at
  very low power and a few meters away, from Neil's own encoder flowgraph
  (`ECE448-faculty/L20_Remotes`). **The classroom fan is the one exception to
  the 915 MHz rule** (Neil, 2026-12-29: "they can transmit on the actual fan
  in the classroom, but nowhere else"): a cadet's own flowgraph may turn the
  fan's light on, transmitting on the fan remote's own frequency, at very
  low power and a few meters away. Every other
  course-generated signal, in L17 too, stays at 915 MHz.
- **Open for Neil:** whether to publish the third-party AIS recording
  ("bebau") from the faculty repo for L19.

## Lesson threads (from L6 on)

The trial is done. From L6 on, each lesson is its own thread, and this thread
is the Integrator, as in ECE 444 (`project/ROADMAP.md` sections 1-3 there).

**A lesson thread for lesson NN may edit only:**

| What | Path |
| :-- | :-- |
| the lesson page and its lab page | `book/moduleMM/LNN-*/index.md` |
| its lab packet | `latex/ECE448_Lab_LNN_*.tex` and the blank PDF in `book/extras/labs/`; the KEY to `ECE448-faculty/lab-keys/` |
| its figures | `book/extras/{viz/img,slides/fig,slides/img/NN-*}/LNN-*` and `scripts/graphics/lNN_figures.py` |
| its flowgraphs and scripts | `book/extras/grc/LNN-*` |
| a widget only it uses | `book/extras/viz/<widget>.html` |

Everything else, including the manifest, the syllabus, the module pages, the
shell, `scripts/verify/`, and this file, belongs to the Integrator; a lesson
thread lists what it needs under "For the Integrator" in its PR body.

**Every lesson PR carries, before it opens:**

1. A step-frame page ("The ECE 343 lesson format") within the budgets, opening from the
   signal and closing with an application frame on the SDR or in GNU Radio.
2. Where the lesson has a lab, the packet. No deck (retired 2026-12-26) and
   no practice set (retired 2026-11-21).
3. Every flowgraph normalized, compiled, and, if it needs no hardware, run
   for its screenshots (CLAUDE.md, "Flowgraphs").
4. `mech_check.sh NN <slug>` with 0 failures, which includes the phone-math
   gate, and `check_grc.py`, `check_shell.py`, and `check_frames.py` passing.
5. A voice pass against `VOICE.md`: no fragments, no money metaphors, no
   passive tells, American spelling.

**Branches.** Each thread branches from current `main` as
`claude/lNN-<slug>`, opens one PR, and does not merge it.

## Next

1. Rebuild the legacy slides as frame lessons, one lesson at a time, in
   teaching order, starting with L2. Theory stays minimal (see Course
   philosophy above).
2. Lab packets, one per lab, before each lab runs.
3. Midterm (fox hunt and CTF) and final project packets, in
   `ECE448-faculty` where they carry answers.
