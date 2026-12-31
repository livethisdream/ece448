---
name: write-lesson
description: Write a new ECE 448 lesson or lab page (or rewrite most of one) to the course's voice, "why", and illustration rules from the first draft, with no review pass afterwards. Use it whenever a thread writes or rewrites a page under book/module*/, or adds so much as one frame, worked example, or paragraph to one.
argument-hint: <lesson number, e.g. 25>
---

# Write a lesson to the rules the first time

Neil, 2026-11-04: "Why do I have to do 3 separate sweeps after a lesson is
run? Why not just build those rules into the creation of lessons?" And on
2026-12-18, of the three-lens review that replaced the sweeps: "running 3
reviews is really inefficient. We should just write like that from the
beginning." So there is no review pass. Apply the rules while you write, and
read your own draft against them once before the PR (section 4). No reviewer
subagents, and no stop for Neil's pick. The sweep skills stay for pages
written before this one existed.

This covers every addition, not only whole lessons: one new frame, a worked
example, or a paragraph added to an old page is written the same way. If the
work is handed to a subagent, the subagent reads `VOICE.md` and this skill
before it writes.

The lesson is `$ARGUMENTS`. Read `CLAUDE.md` and `project/ROADMAP.md` first,
as for any work. This skill came from ECE 444, which this course follows
("Follow ECE 444" in CLAUDE.md), so its budgets, gotchas and checks are 444's.
This course's own rules, in its `CLAUDE.md` and `project/ROADMAP.md`,
override 444's where they differ. The ones that matter most here: **only
enough theory to get by** (Neil, 2026-10-17), so where 444 would put a
derivation on screen, 448 puts a flowgraph; **noise is shown, not
calculated** (no Eb/N0, BER, or probability-of-error math anywhere a cadet
sees); Neil's 2025 slides are the primary source, then the GNU Radio wiki
and tutorials, then PySDR.org.

## 1. Before you write a word

- Read `VOICE.md` in full, every time. It grows, and the newest rules (25,
  first person; 26, every sentence earns its place; 27-43, lab pages, a
  lesson's story, and packets; 44-45, step frames) are the ones most often
  missed.
- Read the earlier lessons this one builds on and note their notation and
  their flowgraphs with `grep -n`. A link to an earlier lesson names it.
- Plan the figures and widgets with the outline, not after it. Candidates,
  strongest first (the illustration sweep's list): a mechanism the reader has
  to imagine; a trade with an optimum; a number chain; a rule of thumb against
  its data; a comparison stated in prose; the lesson's central idea, if it
  has no picture. Check `book/extras/viz/` and `viz/img/` for something to
  reuse first. A widget frame is a present beat; count it in the budget
  (`scripts/verify/budgets.py`).
- Every flowgraph the page ships follows CLAUDE.md "Flowgraphs": normalize
  it, compile it with `check_grc.py`, and run it headless for its screenshot
  if it needs no hardware. The PlutoSDR is the radio and GNU Radio is the
  tool; a signal the course generates goes out at 915 MHz, never on its real
  frequency. Recordings are SigMF.

## 2. While you write

Every sentence, as you write it:

- **Earns its place.** Ask what a cadet does or understands differently
  because of it. If nothing, leave it out; if something, say that thing.
  Build anecdotes, history, asides and repeated caveats are the usual
  offenders (VOICE 26).
- **Is in voice.** Complete sentences, active voice with the agent named,
  plain verbs, no kickers, no figurative or money framing, "we" for the
  lesson's own reasoning, first person for Neil and never "the instructor",
  bold on terms not claims, Title Case frame titles that are plain and may state
  the point (VOICE 13), American spelling (VOICE.md, all of it).
- **Says where a result comes from**, as far as the flowgraph needs it: a
  block, a plot the cadet can make, or one physical reason, not a
  derivation. Define every term the course has not; grep the earlier lessons
  before calling one undefined.
- **Has its numbers recomputed.** Compute every number in Python as you
  write it, not afterwards. Past sweeps found 0.01λ that should have been
  0.15λ, and 20 dB that should have been 23.
- **Agrees with the rest of the lesson.** One value per quantity, everywhere
  it appears; a change of unit or reference (dBFS to dB relative to a peak)
  says what and why (VOICE.md 40).
- **Serves the story.** The opening frame states the lesson's one story as a
  plain outline, taken from what the cadet will see in GNU Radio; no slogan,
  no teaser, no "cannot" without its reason, and no build-up for an effect
  smaller than the spread on the cadet's own plot (VOICE.md 36-38). Radio
  words for radio things: tune, the noise floor, the constellation spreads
  (VOICE.md 39).

Every frame:

- A present block is two to four short bullets, a figure, a table, an
  equation chain, or a callout: 40 words at most, and it states the point,
  never a teaser for it. The connective prose goes outside the present
  blocks, where read mode shows it. The one exception is an `Example Problem`
  frame: its present block is the problem statement alone, with open space,
  because Neil works it by hand with the pen, and the full solution is the
  reading text below it.
- **A derivation, a method, a signal chain, or a worked example is a step
  frame** (VOICE 44 and 45). Write it as `:::{step} <one sentence saying what
  we did>` blocks, each holding what that step gives, with the result in the
  last one (`:class: result`, which keeps it at full strength and adds no
  color). The steps build one per advance in present mode. Put the figure the
  steps point at in a `:::{present}` block before them. End the frame with a
  `:::{takeaway}` where one sentence carries the result. `check_density.py`
  budgets a step frame per card: 24 words a step, 5 steps a frame, 30 words a
  takeaway. L2 and L3 are the worked examples.
- Show every step of the math the lesson already has, and add no derivation
  (Neil, 2026-12-26).
- A frame title is short, about 30 characters or fewer: "Raise the Threshold
  with Noise", not "Noise Raises the Space Level, So We Raise the Threshold"
  (Neil, 2026-12-29: "Lots of titles in that lesson are too long"). The rest
  of the thought goes in a step or the takeaway.
- The title frame holds the title, one sentence on what today is for, and the
  locator `Module N: Name · Lesson N`, with a hero figure on the right
  (`title-art`; `scripts/graphics/hero_figures.py`). No course number, no
  names. The closing frame is "What's Next".
- No frame is a title, a sentence, and an equation alone. Pair the text with a
  figure, a widget, a real screenshot, or a table.
- Pick the layout for each build (VOICE 45): steps beside a figure, `chain`
  for algebra with no figure, `compare` for two or three cases in panels,
  `figure-first` for a wide figure with captions under it. No more than two
  frames in a row share a layout.
- A figure beside a step column gets the narrow track: draw it about 6 in wide
  with 13 to 17 pt type.
- Every color, fill, bold, or box draws a distinction the cadet can name from
  the slide alone. Our figures use navy or blue for the main quantity, and
  purple, then teal, for the thing the frame points at, with `\class{q1}{}`
  and `\class{q2}{}` on the same term in the math. No amber, no red against
  blue, no green cards, no dark fills, no side stripes. A real GNU Radio
  screenshot keeps its own colors.
- A letter subscript on $f$ is upright and set low, `$f^{}_{\mathrm{LO}}$`: the
  plain `$f_{LO}$` sits almost on the baseline (Neil, 2026-12-28). The station
  or signal we are after is "desired", not "wanted".
- A non-trivial equation gets its own display line, and a derivation runs
  general to specific as one chain aligned on the equals signs.
- The frame title is a directive argument, fences nest (`::::` frame, `:::`
  inside), and the frame fits one screen in present mode.
- No math in the raw-HTML objectives list, `\vert` not `|` in table math,
  `\ ` not `\,` or `\;`, no thin spaces (CLAUDE.md gotchas).

Every lesson and lab pair has one shape (ECE 444's lab rules, brought here
on 2026-11-21; `project/ROADMAP.md`, "Labs follow 444's lab rules", has the
details). A 448 lesson is still presented in class within the lesson beat
budget; the lab follows it.

- **The lesson** teaches everything the lab tests and how to read what the
  cadet will see. A lesson with a lab ends its content with a read-only
  **Preparing for the Lab** frame that points to Part 1 of the packet and,
  once the lab is reworked, maps each Part 1 item to the step that checks
  it. A lesson without a lab has no such frame. No lesson has a practice set
  (Neil, 2026-11-21).
- **Every Part 1 method is worked on the lesson page, and no Part 1 answer
  is.** Go down Part 1 item by item: each needs a worked example of its
  method, or a one-line recap linking the lesson that worked it. Worked
  examples, figures, and widget defaults use settings the lab does not use
  (another sample rate, tone, center frequency, or recording). No page
  prints a value that equals an answer-key value.
- **A provided block is taught to what to expect** (444, Neil, 2026-11-17).
  For gr-adsb, gr-hdradio, gr-rds, and any out-of-tree or library block the
  lab hands the cadet: its purpose, its place in the chain, a
  before-and-after picture (the signal into it and what comes out), and
  what each control does. No walk through its source. L11, where the cadet
  writes the block, is the exception by subject.
- **A lab is a puzzle: build it, recover it** (Neil, 2026-11-26/27; ROADMAP
  "Labs are puzzles"). The goal is a recovered message or a working link,
  never a reading. The lab builds whichever half the class did not: usually
  the receiver, sometimes the transmitter a given receiver must decode, and
  sometimes both, the lesson covering the chain's principles and the lab
  building transmitter and receiver end to end (Neil, 2026-11-28). Vary
  the shape across labs ("I like to give them variety").
  Steps guide toward the goal with checkpoints; predictions are reasoning
  (what the signal is, what each block undoes), never dB; impairments are
  diagnosed and fixed, never swept. The packet keeps what the cadet worked
  out, a screenshot per checkpoint, the recovered message, and two or three
  prompts on how the chain works. Where any rule below pulls toward
  measuring, this one wins.
- **Never write "lab" where a cadet reads it** (Neil, 2026-12-30). A lab is
  "Assignment N", with its lesson's number. **One assignment per lesson, no
  letters, and it builds or recovers the whole signal**, never one niche detail
  of it (Neil, 2026-12-30). File names keep "lab".
- **An open lab (L12-L20) is a one-page brief and a report** (Neil,
  2026-12-30), not a packet: the goal, the capture, what to turn in, hints
  under "If You're Stuck", and the transmit rules. Never give a page or sentence
  count for the report ("It'll take as many as needed", Neil, 2026-12-31); an
  earlier, fill-in assignment may set a length. No steps, tables, Part 1, or
  Predict First widget. The L17 Lab is the model, and it overrides the packet
  rules below.
- **The lab page has cadets predict first.** Keep it as short as it can be,
  and prefer a figure or a widget to bullets ("Visuals are always better");
  `LAB_BEATS` (10) is a ceiling. It presents: title; objectives; **The Big
  Picture**, listing what is measured by what is set or switched, with step
  ranges and no outcomes, expected traces, or predicted numbers; **Predict
  First**, a widget that hides its answer until the cadet commits and asks,
  and hides it again on any change (444's `af-element-predict.html` is the
  model); then **one beat per procedure block**, each presenting three or
  four bullets of what the cadet does, with its steps and entry boxes in the
  frame's read-mode text. Equipment and setup fold into the first block. No
  step states a value Part 1 predicts; it says to compare with the
  prediction. Read-only after the procedure: **No Hardware?** (the SigMF
  recording or the simulated flowgraph a cadet uses without a working
  PlutoSDR or signal), **Your Part 2 Entries**, **Lab Packet**, **For Part
  3** (only what the analysis asks for), and a one-line **What's Next**.
  No teaching on the lab page: a frame that explains goes in the lesson, or
  goes.
- **The packet's** Part 1 produces exactly the predictions Part 2 compares
  against, and Part 3 matches For Part 3.

Every lab page (VOICE.md 27-35):

- Steps run 1 to N straight through, a few frames of them, and the opening
  frame names the parts so the structure stays in sight. No A1, A2.
- A note about a step goes in that step's frame: the command, why, and
  what to do if it looks wrong. No later paragraph that says "Step 5 is".
- Say nothing the cadet already knows: no "per" headings, no second list of
  the PlutoSDR and its cables, nothing an earlier lab already taught (the
  Pluto URI, extended-frequency mode, adding a block in GRC).
- Never "bench". A control goes by the label on the running window ("the
  Noise Voltage slider"), not its variable ID; a block by the name GRC shows.
- No dry-run anecdotes unless the cadet needs the number.
- Entry boxes at each step that takes a reading, and a Your Part 2 Entries
  frame; packet boxes 1.5 in, right-justified in the 0.42 answer column or
  in one row along the bottom of the part.
- Every entry box's label has one format, `Step N: what it is (unit)`
  (Neil, 2026-11-15, in 444: "the labels in the fillable fields vary in
  label format"). The case goes in the description, not after a comma
  ("Step 8: Mark tone level (dBFS)", not "Step 8, Mark: tone level"); every
  reading names its unit; a GNU Radio control or readout keeps the label
  the running window shows.
- Bold for control names, defined terms and step leads only; italics almost
  never.
- The PlutoSDR is the radio; anything the course transmits goes out at
  915 MHz, by cable with TX attenuation at 30 dB or more (no inline attenuator), or
  at low power over the air; recordings are SigMF; every flowgraph is normalized, compiled, and,
  without hardware, run (CLAUDE.md, "Flowgraphs").

Every lab packet and assessment (VOICE.md 41-43):

- No invented people and no invented readings: never "a classmate", "a lab
  partner", "a colleague" or "a customer" handing over data or an opinion. A
  packet's data is the cadet's own.
- "What it doesn't explain", never "what X cannot show you" or "cannot tell
  you".
- A packet is **Predict, Measure, Analyze**, one submission, one Gradescope
  assignment, about four pages. Part 1 is the Predicted cell of every
  quantity Part 2 measures; it gives only what a cadet cannot know, states
  no result, and lists no steps. Part 2 is the Measured cells, no prose.
  Part 3 is two or three open prompts about what this lab measured, graded
  on claim, evidence, reasoning, and uncertainty: none names the finding,
  its direction, or its cause, and none would fit another lab unchanged.
- **The procedure at a glance** (Neil, 2026-11-22): page 1 of the packet has a
  `procbox` listing each procedure block in one line with its step range, so
  the packet reads on its own as the lab's flow; no Part 1 value in it.
- **The documentation statement** (Neil, 2026-11-22): end the packet with
  `\docstatement`, which sits at the bottom of the last page.
- **Few measured cells** (Neil, 2026-11-21: too many "measure this" cells
  and cadets "miss the forest for the trees"). Record only what a Part 3
  prompt or a predicted-versus-measured comparison uses, usually a handful
  per run; prefer one screenshot of the whole picture to a column of numbers
  read off it; a step that only leads to the next asks for no entry. Name
  the prompt or comparison each cell serves, or cut the cell.
- Predicted sits beside measured: each table appears once, with a Predicted
  and a Measured column per quantity, or a Predicted row above the Measured
  row where pairs do not fit. Predicted cells are shaded with a gray box
  inside the cell, never `\cellcolor`; a cell with no prediction shows a
  dash; a predicted cell is named `p1.<the Part 2 field name>`.
- Answers come from `ECE448-faculty/lab-keys/src` through `\keysol`; the
  `.tex` stays public in `latex/`, and no noise math (Eb/N0, BER, error
  probability) appears in any part.

Figures and widgets as you go: generators in `scripts/graphics/` through
`apply_font_stack()`, widgets from an existing widget in `book/extras/viz/` as
the template and inside `check_widget.py`'s budgets; the illustration
sweep's "Phase 2" section has the details and the screenshot list.

## 3. Check the draft yourself

```sh
python3 scripts/verify/check_voice.py L<NN>        # 0 FAIL; read every WARN
python3 scripts/verify/check_density.py L<NN>      # beats and words
jupyter-book build book/ --all                     # 0 warnings
python3 scripts/verify/check_frames.py L<NN>       # every frame fits
scripts/verify/mech_check.sh <NN> <slug>
python3 scripts/verify/check_math.py                # no display equation scrolls at 320-390
python3 scripts/verify/check_grc.py                 # every flowgraph compiles
```

`check_voice.py` runs in CI on every page, so a FAIL there blocks the PR
anyway. A WARN on a sentence you wrote is yours to rewrite before the PR.
Compare the WARN count against `main` and say both numbers in the PR body.

## 4. Read your own draft once against the rules

Nobody reads the draft for the rules after you. Before the PR, read every
sentence you wrote, once, with `VOICE.md` and its "Self-check before
reporting" list open, then the "Look for" list in
`.claude/skills/why-sweep/SKILL.md` phase 1 and the ranking list in
`.claude/skills/illustration-sweep/SKILL.md` phase 1. Fix what you find, rerun
section 3, and look at the present-mode screenshot of every step of every
frame you wrote or changed, at 390 and 1280. Anything you could not settle
goes in the PR body as a question.

## 5. Finish

The PR body lists the open questions from section 4, the voice WARN count
before and after, every number corrected, and anything outside the lesson's
files under "For the Integrator". A lesson thread does not edit
`project/ECE448_PROJECT.md` or the ROADMAP; report status in the PR body.

After the lesson is taught, what the cadets actually tripped over is the one
thing no draft can catch: when Neil reports it, fix the page in a short
follow-up PR.
