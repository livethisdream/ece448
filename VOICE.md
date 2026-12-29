# ECE 448 — voice guide

The course's prose voice, captured from Neil's own review corrections. Read
this before writing any lesson page, lab page, lab packet, deck, or assessment.
`COURSE_SPEC.md` §9 states the rules; this file is the calibration set — the
actual before-and-after pairs, so the target is concrete rather than abstract.

Every "after" below is either Neil's own wording or a rewrite he accepted.

## The target in one line

Plain, direct, professional. A competent colleague explaining something to
another engineer — not a performer, not a marketer, and not a friend being
clever.

## Paired examples

### 1. Say the consequence plainly; do not announce that you are about to

> **Before:** That is the whole of it, and it is worth being blunt about the
> consequence:
>
> **After (his wording):** It sounds simple, but there are consequences to
> this approach:

Do not narrate your own rhetorical moves ("it is worth being blunt", "here is
the honest caveat", "this is the most important paragraph in this lesson").
Just say the thing. If it is important, it will read as important.

### 2. Never vouch for the material's own honesty or rigor

> **Before:** The widget below runs an **honest** method-of-moments solve in
> your browser.
>
> **After:** The widget below runs a method-of-moments solve in your browser.

His objection, verbatim: *"no need to say 'honest'. if we're not being honest,
why are we writing this book?"*

Banned as self-praise: honest, genuinely, truly, really, actually, rigorous,
no hand-waving. The reader assumes the text is truthful and careful. Claiming
it implies the surrounding material is not.

### 3. Trade the epigram for a plain causal sentence

> **Before:** That simplicity is why NEC is fast, and the rules below are the
> price.
>
> **After (his wording):** That simplicity makes NEC fast, but we have to
> follow some rules to avoid divergent results.

Note what his version does: ordinary connective ("but"), first person plural
("we have to"), and it states the actual risk ("divergent results") instead of
gesturing at a "price". Cost-and-payment metaphors, and the "X is why Y, and Z
is the price" shape in particular, are out.

### 4. Complete sentences, always — no fragments for rhythm

> **Before:** Read the average gain as: 0.95 to 1.05, fine. 0.6 or 1.4, your
> model is broken and nothing else on the page means anything — go find the
> geometry error, the segment-length violation, or the misplaced source before
> you record a single number.
>
> **After:** An average gain between 0.95 and 1.05 is acceptable. A value near
> 0.6 or 1.4 means the model is wrong, and no other number on the page can be
> trusted until it is fixed. Check the geometry, the segment-length limits, and
> the source placement before recording any results.

His note: *"the first two sentences are fragments. this is widespread
throughout your writing. it's trying to be cheeky, but doesn't work in the
professional context."*

Verbless clauses used as sentences — "Same integral, three currents.",
"One integral, every length.", "Four times less area, two and a half times
less band." — are the single most common defect in this material. Directness
comes from short *complete* sentences, not dropped verbs.

### 5. State facts about the work, not verdicts about the reader

> **Before:** If a dipole calculation predicts 12 dBi or $8\ \Omega$, you have
> made an arithmetic error.
>
> **After:** A dipole calculation that returns 12 dBi or $8\ \Omega$ is outside
> the physically reasonable range and indicates an arithmetic error.

Also out: predicting that students who fail to learn something "will spend a
week finding out why". It reads as a taunt in a graded document.

### 6. Use the field's real vocabulary, and use it accurately

> **Before:** Card by card:
>
> **After:** Line by line:

"Cards" is correct NEC vocabulary where it names the input records, and it
stays there. But when walking a reader through a listing, "line by line" is
what a person says. Precision about *which* word is right matters more than
consistency for its own sake.

### 7. Quantities are symbols, not spelled-out words

> **Before:** Two ohms against a fifty ohm line is a hopeless match.
>
> **After:** $2\ \Omega$ against a $50\ \Omega$ line is a hopeless match.

Exception: speaker notes are spoken aloud, so "two ohms" is correct there.

### 8. Explanation belongs in the text, not inside the graphic

From his Smith-chart review: *"the Smith chart plot has too many words - those
should be in the text around it, not in the graphic."* A figure carries a
minimal key. The prose does the explaining.

### 9. Active voice; name the agent

Neil, on his own edit to the L4 lab packet: *"I heavily prefer active voice,
and squash passive voice everywhere I can."*

> **Before:** A VNA is used to measure S-parameters.
>
> **After:** We will use a VNA to measure S-parameters.

> **Before:** The markers may be moved by tapping and dragging.
>
> **After:** You can move the markers by tapping and dragging.

> **Before:** This calibration needs to be performed every time a cable is
> connected or the frequency range is changed.
>
> **After:** You must recalibrate every time you connect a cable or change the
> frequency range.

In procedure text the agent is almost always **you** or **the instrument**.
Naming it is not just style — it is what makes a step followable, because the
reader learns whose job each step is.

## Neil's own hand: the Lesson 7 edit (2026-09-06)

Neil edited the first half of L07 himself, 45 lines. Every pair below is his
wording replacing the draft's. Together with the ECE 448 decks and his papers,
this is the largest sample of his course voice in the repo.

### 10. Plain verbs, not colorful ones

> **Before:** That kills one power of $\sin\theta$.
>
> **After:** That eliminates one power of $\sin\theta$.

> **Before:** for longer wires the peak walks off broadside entirely
>
> **After:** for longer wires the peak moves off broadside entirely

> **Before:** The wire radius drops straight out
>
> **After:** The wire radius factors out

> **Before:** the reactive near field of Lesson 5, sloshing energy back and
> forth, doing no useful work, and wrecking your match.
>
> **After:** the reactive near field of Lesson 5, which does no useful work,
> and wrecking your match.

> **Before:** Now it is a first-year integral.
>
> **After:** This is a relatively straightforward integral.

The verb does its job and nothing else. "Sloshing," "kills," "walks off," and
"drops straight out" are the draft performing; his versions describe.

### 11. No kicker sentences

> **Before:** **Doubling the wire bought 0.39 dB of directivity.** The
> half-wave dipole is not famous for its pattern.
>
> **After:** **Doubling the wire brought 0.39 dB of directivity.**

> **Before:** Lesson 8 is where you find out how much it costs.
>
> **After:** we will be exploring the tradeoffs.

> **Before:** One integral covers every length, which is what the radiation
> integral is for.
>
> **After:** One integral covers every length, which is the entire purpose of
> the radiation integral.

The one-line payoff at the end of a paragraph, the sentence that lands the
point with a snap, is deleted or flattened every time it appears. State the
fact; do not close on it.

### 12. "We," not "you," for the work of the lesson

> **Before:** You have a current. Lesson 6 gives you the rest, and this is the
> one antenna in the course where we run that machine end to end.
>
> **After:** We start with the current and the radiation integrals of Lesson 6
> provide the rest, and this is the one antenna in the course where we will
> run that computation end to end.

> **Before:** So compute $P_\text{rad}$ and you have $R_r$.
>
> **After:** If we can compute $P_\text{rad}$, we can find $R_r$.

> **Before:** For this antenna you may quote gain and directivity
> interchangeably — but say which one you mean
>
> **After:** For this antenna we can quote gain and directivity
> interchangeably — but it is still helpful to be in the habit of specifying
> which one you mean

"You" survives for what the reader will do at a bench or an analyzer (§9).
For the derivation and the reasoning, the lesson is something we do together.

### 13. Titles are Title Case, and may state the point in plain English

> **Before:** What doubling the wire bought you
>
> **After:** Why Double the Wire?

> **Before:** The current is assumed, not solved for
>
> **After:** The current is the excitation, not the solution

> **Before:** That integral has no elementary antiderivative
>
> **After:** Tricky Integrals

> **Before:** What the bars and the proportionality sign mean
>
> **After:** Absolute Value and Proportionality

> **Before:** The antenna that cannot exist
>
> **After:** The Impossible Antenna

A title is plain. The five edits above each replaced a clever or
conversational title with a plain one, and that still holds.

A title may also state the frame's point (Neil, 2026-12-22, asked whether a
title may make the point the way the example deck's do: "yes, but in plain
English"). It is a short sentence a person would say, with the fact in it
and no flourish.

Keep it short, about 30 characters or fewer (Neil, 2026-12-29, on L12: "Lots of
titles in that lesson are too long"). If the point does not fit, name the subject
and put the point in the takeaway.

> **Before:** Noise Raises the Space Level, So We Raise the Threshold
>
> **After:** Raise the Threshold with Noise

> **Before:** The Lumped-Element Section
>
> **After:** Four Elements Model One Short Section

> **Before:** Derivatives Become jω
>
> **After:** A Derivative in Time Becomes Multiplication by jω

A noun-phrase title is still right where the frame has no single point to
state: "Learning Objectives", "Where We Were", "Summary", "What's Next", and
a "Worked Example: ..." or "Example Problem: ..." title, which names its
subject after the colon.

### 14. Bold a term, not a claim

> **Before:** Here the derivation stops being algebra. **That integral has no
> elementary antiderivative.**
>
> **After:** Here the derivation stops being algebra. That integral has no
> elementary antiderivative.

> **Before:** The proportionality matters because **normalizing means dividing
> by the peak of that expression**
>
> **After:** The proportionality matters because **normalizing** means dividing
> by the peak of that expression

### 15. Concrete names, ordinary words

> **Before:** exactly what a spectrum regulator writes into a license.
>
> **After:** exactly what the FCC specifies in their licensing regulations.

> **Before:** Half a wavelength is the celebrated length because it puts the
> current maximum right at the feed point, and it costs only 0.39 dB of
> directivity to get there.
>
> **After:** Half a wavelength is the optimal length because it puts the
> current maximum right at the feed point, and it costs only 0.39 dB of
> directivity to implement.

Also "donut," not "doughnut"; "thick," not "fat"; "out of phase," not "out of
step"; "narrower," not "slimmer."

Headings use the phrase a person would say (Neil, 2026-12-21: "I really don't
like the 'where this goes' language - I would prefer more normal language").

> **Before:** Where This Is Going
>
> **After:** What's Next

> **Before:** Where This Module Goes
>
> **After:** The Big Picture

A module's Big Picture frame, and any overview, tells the story: where the
cadet is coming from and what this part adds. It is not a list of topics.

> **Before:** What electromagnetics is for, the language of fields and
> phasors, and the transmission line: wave propagation, reflection, impedance
> matching, the Smith chart, and transients.
>
> **After (his wording):** This module transitions from the circuit theory you
> understand, which holds for electrically short wires, to wave theory, which
> applies for electrically long lines.

### 16. A physical picture over a theorem

> **Before:** It cannot exist. The argument is short. In the far field the
> electric field is transverse: it lies tangent to the sphere of constant
> $r$. A truly isotropic radiator would need that tangential field to be
> nonzero everywhere on the sphere with no direction singled out, and
> topology forbids it — you cannot comb a hairy ball flat.
>
> **After:** An isotropic antenna is a physical impossibility. In order to
> create an antenna, we have to separate charge, which inherently produces
> curved electric field lines, which means at some physical location the
> field has to vanish

Trees, not species. The cadet needs to believe the null is required, not to
know which theorem requires it.

### 17. What he kept

Em-dashes stayed in every sentence that had one, and he added a semicolon.
"Congratulations, you have built a center-fed dipole" went in. "Recall that
dB is a power ratio" went in. A little warmth and a reminder of a
prerequisite are both in the voice; a joke about the reader is not.

### 18. An equation gets its own line

> **Before:** **Lesson 6**: $\mathbf{N} = \int \mathbf{J}\ e^{+jk\hat{\mathbf r}\cdot\mathbf{r}'}\ dV'$, then $U \propto \vert N_\theta\vert^2 + \vert N_\phi\vert^2$, $\vert F\vert = \sqrt{U/U_\text{max}}$, and $D = 4\pi U_\text{max}/P_\text{rad}$.
>
> **After (his layout):** **Lesson 6: radiation integrals**, then each of
> $\mathbf{N}$, $U$, $\vert F\vert$, and $D$ as display math on its own line.

Neil, 2026-09-07: "Sometimes you include many equations in a line of text,
but we need to set them on their own line. This is a general rule. Unless it's
a simple equation, like $F = ma$, it should be on its own line. Reading it in
text makes it hard to follow the logic." Inline math is for a symbol, a value,
or a relation as short as $X_\text{in} = 0$. A fraction, an integral, a
product-to-sum identity, or a definition is display math, in prose and on
slides alike.

### 19. A derivation runs general to specific, as one chain

> **Before:** *Step 1: set up* $N_z(\theta) = \int I(z')\,e^{+jkz'\cos\theta}\,dz'$
> *Fold by symmetry* $N_z(\theta) = 2I_m\int_0^{L/2}\cdots$
>
> **After:** $\mathbf{N} = \int \mathbf{J}\,e^{+jk\hat{\mathbf r}\cdot\mathbf r'}\,dV'$,
> then $N_z(\theta) = \int I(z')\,e^{+jkz'\cos\theta}\,dz'$, then
> $= 2I_m\int_0^{L/2}\cdots$, aligned on the equals signs.

Neil, 2026-09-07: "You repeat $N_z(\theta)$. Step 1 starts with it, then we
do the symmetry argument, then you go back to $N_z(\theta)$. Always go from
general to specific. Going back and forth is confusing." Start from the
general form, specialize once, and continue the same equals sign. Never
restate a left-hand side the reader already has.

### 20. Standard, precise engineering language; no figurative framing

Neil, 2026-09-08: "Use standard, precise engineering language. Do not use
flowery phrases like 'what X bought you,' 'spend it on Y,' 'the shape of it
is...,' 'Z in one line.' Those get in the way of the material. The goal is to
make the material approachable and let the writing style get out of the way."

> **Before:** What doubling the wire bought you
>
> **After:** Why Double the Wire?

> **Before:** Today you spend that answer on hardware.
>
> **After:** Today we extend the math to real hardware.

> **Before:** The short dipole, in one slide
>
> **After:** The Short Dipole

> **Before:** Use the chart to understand the *shape* of the behavior
>
> **After:** Use the chart to see how the impedance moves with length

Money metaphors (bought, spend, cost, price, earn its keep, payoff), "the
shape of," "in one line," "in one slide," "the whole of it," and any phrase
that describes the explanation instead of the physics are out. Name the
quantity and say what it does.

### 21. No clipped sentences for effect

Neil, 2026-09-08: "Don't use short sentence fragments as a way to sound
concise. 'Start with the current. The calculus is easy.' That just doesn't
land in this course."

> **Before:** You have a current. Lesson 6 gives you the rest.
>
> **After:** We start with the current, and the radiation integrals of
> Lesson 6 provide the rest.

> **Before:** The calculus is elementary; the hard part was choosing the
> current.
>
> **After:** The integral is straightforward once the current is sinusoidal,
> which is why the sinusoidal assumption is worth making.

Section 4 bans verbless fragments. This goes further: a run of very short
complete sentences used for punch reads the same way. Prose in this course
runs at the length of his papers, with connectives, and a two-word sentence
is a signal that the writing is performing.

### 22. American English

Neil, 2026-09-08: "I live in America, so let's use American English. Do not
use 'centre,' 'colour,' etc." Also gray, canceling, labeled, license,
judgment, donut, and -ize. The rule and its sweep are in CLAUDE.md; it is
repeated here because it is a voice rule, not only a repo rule.

### 23. A slide states the point; it never withholds it

Neil, 2026-09-09, on L07's short-dipole frame: "It reads like clickbait ...
Why not just explain what's wrong with the impedance? In fact, the slide
doesn't say anything about the issue with the impedance. We don't have to
hook people into reading our material, that's my job. The job of the slides
is to provide context, a backdrop, and an outline."

> **Before:** The pattern is already almost as good as it gets. The
> impedance is the problem.
>
> **After:** On a 50 Ω line, 2 Ω gives |Γ| = 0.92 and VSWR 25: 85% of the
> power reflects.

A line that names a problem without stating it is a teaser, and a teaser is
a hook. The hook is his, spoken. If the point is worth a line on the slide,
the line carries the number or the mechanism; if it cannot, it goes to
depth or is cut.

### 24. A quantity is a measurement, not a cause

> **Before:** The 13 Ω of resistance is the current shape, not the length.
>
> **After:** The extra 13 Ω of resistance comes from the difference in current
> shape, not from a difference in length.

Neil, 2026-09-14: "13 ohms is not a shape. It's a unit of measure." A number
with a unit measures something; the physics that produces it is a different
noun and takes a different verb. Write what the quantity *comes from*, *is
caused by*, or *is set by*, never that it *is* the mechanism. The same holds
for the reverse: a mechanism is not "13 Ω". Catch it by reading the sentence
with the number replaced by "this quantity" and asking whether it still says
something true.

### 25. First person, never "the instructor"

> **Before:** On the instructor's kit, calibration first ran at the IF that
> ships in the configuration file. If the ping fails, tell the instructor.
>
> **After:** On my kit, calibration first ran at the IF that ships in the
> configuration file. If the ping fails, tell me.

Neil, 2026-10-31: "I NEVER speak or write in 3rd person." The pages are his
voice, so the person who assigns kits, keeps fallback cards, tapes the firing
line, and opens the boxes is "I", and a cadet tells "me". The syllabus's
Instructor heading is a label, not prose, and stays. A title frame carries no
names (Neil, 2026-12-26).

### 26. Every sentence earns its place

> **Before:** The log is a better check than `systemctl is-active`. ... On the
> instructor's kit it had restarted 83 times while the status still said
> `active`.
>
> **After:** Read the log rather than `systemctl is-active`: a backend that
> fails at start-up is restarted every five seconds and reads `active` between
> failures.

Neil, 2026-10-31: a sentence that does not contribute materially to the lesson,
or distracts from its main points, comes out. Ask what a cadet does or
understands differently because of it. If nothing, cut it. If something, say
that thing directly. Build anecdotes, history, and a count with no cause behind
it are the usual offenders; a measurement from the kit stays when the lesson
uses the number.

## Lab pages (Neil, 2026-11-07, on the L20 Lab)

A lab page is a procedure a cadet follows with a kit in hand. Neil's notes on
the L20 Lab cleanup, in his words where quoted, set how every lab reads.

Rules 27-43 came from ECE 444's labs and were brought here on 2026-11-21. The
before-and-after pairs stay in 444's words, because they are Neil's (the
Phaser kit, the HB100, the array factor); a line headed "In 448" follows any
rule whose subject differs here. In 448 the kit is the cadet's PlutoSDR and
GNU Radio.

### 27. Say nothing the cadet already knows

> **Before:** a "Per bench" heading over a list of the kit, the source, and
> the cables, under an Equipment frame that already said "your Phaser kit".
>
> **After:** the Equipment frame's "your Phaser kit", and nothing more.

"Of course it's per bench." The kit is the same in every lab; naming it once
is enough. A heading that states the obvious and a list that repeats the one
above it both come out.

In 448: the PlutoSDR, its antennas, and the SMA cable are the same in every lab that uses them. The opening procedure frame names what this lab needs once; no lab lists the laptop or radioconda again.

### 28. Never "bench"

"Bench is something you sit on." Where it matters who does a step, it is
"each student" or "each team"; usually it does not matter, and the sentence
needs neither. "Bench time" is "lab time" or "in class".

In 448: "Bench" is out of every page a cadet sees, the packet parts included: Part 2 is **Measure**, not Bench.

### 29. Call a control what a person would call it

> **Before:** press **2 Array Factor**.
>
> **After:** choose the Array Factor preset.

The number in a GUI's button label is the GUI's, not part of the name.

In 448: a GNU Radio control goes by the label on the running window ("the Noise Voltage slider"), not by its variable ID (`noise_amp`). A block goes by the name GRC shows on the canvas ("the PlutoSDR Source").

### 30. A note about a step lives in that step

> **Before:** after the steps, "Step 5 is the L17 Lab's level reference, not
> a fixed gain. The preset does not set Rx Gain (dB) ..."
>
> **After:** that sentence inside Step 5's own frame.

"If you have something to say about step 5, say it in step 5. Don't make me
go back and read step 5 again to remember what it was."

### 31. Don't teach an earlier lab again

> **Before:** "The HB100 is a free-running DRO and drifts across 10.1 to
> 10.7 GHz with temperature. The GUI hunts for the tone, ..."
>
> **After:** nothing; the L17 Lab covered it.

"We've already talked about the HB100." Each lab assumes the labs before it,
and links to one only where the cadet needs to look something up.

In 448: after the L5 Lab, no lab explains the Pluto URI, extended-frequency mode, or how to add a block in GRC again. It links L5 where a cadet needs to look something up.

### 32. A note: the command, why, and what to do if it is wrong

> **After (his wording):** Calibrate the array. An uncalibrated array has
> amplitude and phase errors spread across the row, which fills the nulls and
> raises the sidelobes on its own, and you would then be measuring the
> calibration rather than the array factor. If the broadside sweep does not
> look right, fix that first.

The command first, then the mechanism and what it would do to the
measurement, then the check and the fix. Nothing about how it went in a dry
run unless the cadet needs that number.

In 448: for example, "Run the flowgraph with TX attenuation at 60 dB. Near 30 dB the Pluto's TX overdrives its own RX, and the constellation smears for a reason that has nothing to do with noise. If the Time Sink clips at ±1, lower the RX gain."

### 33. Steps run 1 to N, and the structure stays in sight

> **Before:** Steps 1–6, then A1–A6, with A5 and A6 broken out on their own.
>
> **After:** Steps 1–12 straight through, in three frames, and the Equipment
> frame names the three parts up front.

"Write the steps, say something about it if you need to, but keep it
simple. Keep the structure of the lab in front of them always. Changing
numbers and going back and forth to describe every nuance gets so
confusing."

### 34. Packet boxes line up

Every answer box in a lab packet is either right-justified in one vertically
aligned column or set in one row along the bottom of its part. "I want a
consistent look and feel. Not random boxes everywhere." Every packet uses the
same numbers: boxes 1.5 in wide (`\boxw`), and a worked part in a 0.55
column with its boxes in a 0.42 column (`anscol`). A row that does not fit
at that width goes into the column instead of wrapping.

In 448: no packet has these macros yet. The first module session to rework a packet defines `\boxw`, `anscol`, and the gray predicted-cell boxes (`\predv`, `\predh`, `\predl`) to these numbers in one shared file under `latex/`, and the later packets load it.

### 35. Bold and italics, rarely

Neil, 2026-11-07: "don't randomly sprinkle bold and italics. Use it in rare
instances." Bold marks a control's name, a term where it is defined, the lead
of a numbered step, and little else (rule 14: never a claim). Italics are
rarer still. A list's labels, a sentence's emphasis, and an expected result
are plain text.

## A lesson's story (Neil, 2026-11-07, on L21)

### 36. One story, said plainly at the start

> **Before:** The array factor is not the antenna pattern.
>
> **After:** L18 steered the beam and measured the array factor. This lesson
> measures the pattern two ways, a beam sweep and an azimuth sweep, and shows
> where they agree and where they differ.

Neil: "This is not using plain language. What you really mean is 'there's
more to the story than what you measured in L18 - this is the rest of the
story.' Layout the outline of the lesson and call it good. Speaking of which,
what is the story of the lesson, it isn't clear." Every lesson has one story,
and the opening frame says it as an outline in ordinary words, not as a
slogan the cadet has to decode. Find the story in what the cadet will see on
the kit; for a lab lesson, start from the original lab's intent (on L21, that
the Rectangular plot is the kit building its pattern from a sweep).

In 448: find the story in what the cadet will see in GNU Radio and on the PlutoSDR. For a lab lesson, start from the 2025 project's intent.

### 37. No promised payoffs, and no "cannot" without its reason

> **Before:** It shows a lobe the array factor says cannot exist.
>
> **After:** At 30° the outer first sidelobe reads about 2 dB lower on the
> azimuth sweep, because only the azimuth sweep moves the source across each
> patch's pattern.

Neil: "the intro tries to tease the reader with language that hints at or
promises payoffs later. It also uses language like 'the array factor says
cannot exist'. But it doesn't say why." Rule 23 holds in the prose as well
as on the slides: no "as we will see", no build-up toward a reveal. A
sentence that says something cannot happen, or must, carries the reason in
the same sentence.

### 38. Size a claim to what the cadet can see

> **Before:** A frame titled "A Real Patch Is Steeper", whose point is 0.3 dB
> more scan loss than the cosine model.
>
> **After:** No frame. 0.3 dB is inside the spread of any reading on this kit.

Neil: "That's a laughable difference - on this antenna, with all the other
factors, you'd never know the difference." And on the rewrite: "we don't want
to argue about fractions of a dB and derivations, we want to build intuition
about what we can actually see." An effect smaller than the spread of the
cadet's own readings gets no frame and no build-up. Say it once in depth if
the lesson needs it, or cut it. The emphasis a page gives an effect matches
the size of that effect on the kit.

In 448: the size of an effect is what the cadet sees on a QT GUI plot or hears in the audio. An effect inside the spread of a PlutoSDR reading, or smaller than the noise on the trace, gets no frame.

### 39. Antenna language, not everyday images

> **Before:** The nulls sit on the floor. Walk the source around the kit.
>
> **After:** The nulls drop to the noise floor. Sweep the source in azimuth.

Neil: "a null can only drop to the floor. But the language of 'sitting on
the floor' isn't antenna language." And: "we're not walking anything ... We
are sweeping around the azimuth." Name the motion and the result the way an
antenna engineer would: an azimuth sweep, a beam sweep, a null, the noise
floor. "Walk" is for the radar labs, where a person walks downrange (rule 6:
the right word for the place).

In 448 the rule reads **radio language, not everyday images**: the signal drops into the noise floor, we tune to a station, the constellation spreads. Name the motion and the result the way a radio engineer would.

### 40. Say why the reference changed, and which number is right

> **Before:** The first sidelobe reads −13 dBc.
>
> **After:** Subtract the main-lobe peak from every reading, so 0 dB is the
> peak. A reading in dB below the peak is in **dBc**, and it lets two traces
> taken at different gains share one axis.

Neil: "why switch from dBfs to dBc? Not sure they're going to understand what
that means or why you do it without being explicit about it." A change of
unit or reference is a step the cadet takes, so the page says what it is and
why, where it happens. The same note asked of two values for one null, "What's
the difference between the -27dBc and -23dBc? Which one is correct? Does it
matter?": when two numbers for one quantity appear, the page gives one, or
says which applies where and whether the difference matters.

## Problems and lab packets (Neil, 2026-11-11)

In 448: dBFS is the PlutoSDR's own scale and the SNR the display shows is the one noise number the course uses (ROADMAP, "Sources and noise"). A page that changes reference says so, where it happens.

### 41. No invented people, and no invented readings

> **Before:** A classmate places the HB100 at +30.0° on the arc with Phase
> Control at zero. The trace peaks at an Est. Angle of 28.5° ...
>
> **After:** No such problem. The cadet analyzes the sweep they took.

Neil: "I don't want to ever read a problem like that again. In any class, on
any assignment." A problem never invents a person (a classmate, a lab partner,
a colleague, a customer) and hands the cadet that person's readings or
opinion. In a lab packet the data is the cadet's own. In a practice set or an
assessment, state the situation and the givens directly: "An HB100 sits at
+30° ...", not "A classmate places an HB100 ...". This holds in every course,
not only this one.

In 448: no problem gives the cadet someone else's capture to analyze. A recording the course hands out is a signal to decode, and the decoding is the cadet's own work.

### 42. "Doesn't explain", not "cannot show you"

> **Before:** ... and why your 30° Peak Gain cannot show that difference.
>
> **After:** ... and what your 30° Peak Gain doesn't explain.

Neil: "I don't like the language like 'what the gain cannot show you'. Say
'what it doesn't explain'." A measurement that leaves a question open
"doesn't explain" it. "What X cannot show you" and "what X cannot tell you"
are the teaser of rule 37 in another form: they promise a hidden thing. Frame
titles too ("What One Port Doesn't Explain").

### 43. An analysis prompt does not name its answer, and belongs to its lab

> **Before:** Explain why the angle and width agree but only the physical run
> loses peak level.
>
> **After:** Compare your beam sweep and your azimuth sweep at 30°. State
> what agrees and what does not, give the cause you think is most likely, and
> say what measurement would test it.

Neil: "These are seniors, so they should have less structure and apply more
critical thinking. I like the 'predict this, measure it, analyze it' method,
but I don't want the analysis questions to be too leading." A prompt that
names the finding, its direction, or its cause has done the analysis. The
cadet decides what agrees, what does not, and why, from their own numbers and
their own error budget. The opposite failure is as bad (Neil: "I don't want
to go from overly specific to overly generic"): a prompt that would fit any
lab unchanged is boilerplate. Each prompt names what this lab measured and
leaves the conclusion to the cadet. Use the plain verb: "compare your
measurement at 30° with your measurement at broadside", not "set your pass
beside ..." (Neil: "What does 'set your pass' mean?"). The same holds for Part 1: a prediction
stem gives the quantity to predict and the givens a cadet cannot know, never
the result ("the first sidelobes sit near ±21.5°") and never the steps.

In 448: the four things an analysis answer is graded on are a claim, the evidence, the reasoning, and the uncertainty; the packet's first page says so.

## Step frames (Neil, 2026-12-22 to 12-24, on ECE 343)

Rules 44 and 45 are ECE 343's rules 27 and 28; the numbers differ because
448's lab rules already held 27-43.

### 44. A derivation builds one explained step at a time

Neil, 2026-12-22, after a deck that taught this way: "the slides (the ones
that don't have widgets and graphics) are a little too minimal. When we
build slides, especially ones that have equation derivations, [they] need to
have explanations or descriptions of each step that build with the slide."

> **Before:** one present block holding the four lines of a derivation, with
> every reason in the reading text below, which the room never sees.
>
> **After:** four `:::{step}` cards. Each opens with one sentence that says
> what we did ("We move both voltages to the left and divide by Δz."), then
> shows the equation that step gives. The cards appear one per advance, and
> the last carries the result.

The step's sentence is a complete sentence in the lesson's voice: "we" for
the move, the reason in it where there is one. It does not repeat the
equation in words, and it is not a label ("Step 2", "Divide"). The reading
text below still tells the derivation in full; the steps are its outline,
shown.

The same form carries a method (the three moves of the lumped-element
model), a set of definitions that belong to one figure (R′, L′, G′, C′), and
a worked example. A worked example built this way shows its working, not
only its answer.

In 448 (Neil, 2026-12-26): every step of the math a lesson already has is
shown, and no derivation is added. A result the course states without deriving
stays stated. A signal chain is a natural set of steps: each card says what one
block does to the signal, beside its flowgraph or its plot.

### 45. No slide is a wall of text, and none is bare

Neil, 2026-12-22: "I'm less concerned about 'how many words' than I am 'no
slide should be a wall of text'. Text and images/widgets working together to
tell a story is the way."

A frame that teaches something pairs its text with a figure, a widget, or a
table that the text points at. A frame that is a title, a sentence, and an
equation is too thin: draw the figure the equation describes (the section
with the loop marked, the phasor in the complex plane) and put it beside the
steps. The figure stays in place while the steps build.

A frame may end with one `:::{takeaway}` bar: the sentence the room should
leave the frame with. It states the result with its number or its mechanism
(rule 23), in one or two plain sentences. It is not a kicker (rule 11) and
not a restatement of the title.

**Color and every other form of emphasis mean something** (Neil,
2026-12-23: "This has to be a rule: colors and other forms of emphasis mean
something. They direct your eyes to an important distinction."). Before a
color, a fill, a bold, a box, or a larger size goes on a slide or a figure,
name the distinction it draws for the cadet: this term is that leg of the
figure, this element is the one the step is about, this word is a term being
defined. If the reader could not say what it marks from the slide alone, it
comes out. Decoration is not a reason, and neither is "this is the result":
the green result card failed this test. The rules below are cases of this
one.

**The layout follows what the frame is doing** (Neil, 2026-12-24, of three
lessons that all came out figure-left, steps-right: "does every slide have to
have that exact same format?"). A build is still `:::{step}` blocks; the
frame's `:class:` picks how they sit in present mode:

- no class: steps beside a figure. Use it when the figure is what the steps
  walk through, such as a phasor diagram or a circuit whose parts the steps
  name.
- `chain`: a derivation that is algebra, with no figure. The equations run
  down the middle as one chain and each step's sentence is the note beside
  its line. No color here, since there is no figure for a color to match.
- `compare`: two or three cases side by side. Each step is a panel with its
  own small figure (an `<img>` in the step body) and its result.
- `figure-first`: the picture is the point. A wide figure takes the full
  width and the steps are a row of short captions under it.

No more than two frames in a row use the same layout. A figure that sits
beside a build without changing or being pointed at by the steps is not
earning half the slide: use `chain`, or draw the figure the steps need.
Leave a blank line after the frame's `:class:` line.

**Color on a step frame is blue, with purple for the one thing pointed at**
(Neil, 2026-12-23, on the first pilot: "there are some red/blue conflicts I
don't love"; and of a dark navy result card, "I hate that dark blue ...
Green?"). The step cards and the takeaway are light blue. The result
step is a card like the others: a pale green result card came out the same
day ("What's the green card telling me?!"), because a color nothing on the
slide explains tells the reader nothing. Nothing on a slide is a dark filled box. A
figure draws its main quantity in navy or blue and marks what the frame is
about in purple (a projection, an angle, a sum, a current; Neil,
2026-12-23: "Use teal and purple", in place of an amber that read as brown) or, on a circuit,
in blue with the rest faded. Red is not a highlight color: it appears only
where it is the physical convention, such as a positive charge.

**Edges line up** (Neil, 2026-12-23). No box carries a color bar down one
side: "No rectangle over oval stuff." A box is a full thin border and a tint,
and a title bar spans the whole box. On a reading page a table stays in the text
column, so its edges line up with the heading and paragraph above it ("the
full LO table goes all the way across the page and the heading is at a weird
spot"). Reading text runs about 75 characters a line. A title frame has no
small label above the title; the course and lesson go in the line below it.
Card titles are `h2`, so headings never skip a level.

**A term in an equation takes the color its figure draws it in** (Neil,
2026-12-23, of L2's Euler slide: "How does the green card on that slide
relate to the image?"). Where a step's equation names parts of the figure,
write `\class{q1}{...}` (purple) and `\class{q2}{...}` (teal) around those
terms and draw the same parts in `PURPLE` and `TEAL`. Label the figure with
the term as the equation writes it ($j\sin\theta$, not $\sin\theta$), and
show in the figure anything a step refers to. Two colored quantities a frame
at most.

In 448 (Neil, 2026-12-26: "real GNURadio screenshots are important"): a real GNU
Radio screenshot keeps GNU Radio's own colors, blue against red included. The
color rules are for the figures and widgets we draw.

## What he does *not* want changed

His voice is direct, and that is deliberate. Do not soften it into hedged
academic prose. These are all in the house voice and were kept on review:

- "Cut it long and trim. You can always remove wire."
- "Kill the reactance first; worry about the resistance second."
- "The edges are the antenna."
- "An unverified cal is an unmeasured antenna."

All four are complete sentences carrying real content. Short is good. Verbless
is not.

## Self-check before reporting

Grep your own draft for: `honest`, `genuinely`, `truly`, `rigorous`, `no
hand-waving`, `is the price`, `dear reader`. Then grep for passive tells —
`is used`, `is shown`, `can be seen`, `will be connected`, `needs to be`,
`is referred to as`, and `\b(is|are|was|were|be|been)\b +\w+(ed|en)\b` — and
rewrite each one with its agent named. Then read every sentence and ask
whether it has a subject and a verb. Then ask whether any sentence is a joke,
a wink, or a judgment about the reader. Rewrite anything that is. Grep for
`instructor` and rewrite it in the first person (25). Then ask of each
sentence what a cadet does differently because of it (26). On a lab page,
grep for `bench` and for a variable ID or numbered label where the control's
name belongs, and check that every note sits in its own step and the steps
run 1 to N (27-33). Then read the opening frame and say the lesson's story in
one sentence; if you cannot, neither can a cadet (36). Find every "cannot" and
"must" and check that its reason is beside it (37), and every small effect and
ask whether a cadet could see it on a QT GUI plot (38). In a problem or a
packet, grep for `classmate`, `lab partner`, `colleague` and `customer` (41)
and for `cannot show` and `cannot tell` (42), and read each analysis prompt
asking whether it already states what the cadet should conclude, or would fit
any lab unchanged (43).
