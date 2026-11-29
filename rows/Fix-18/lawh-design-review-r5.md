# Law H design review, round 5: the rev 3 / rev 6 re-scope (reading 3 gated at 8,000 only)

**Verdict: queue after fixes** (0 blockers, 5 should-fix, 5 nits). Reviewed plan `a7dbc4e3`, declaration rev 6
(working tree of `claude/project-thread-ep4h88`), code `484eab0`; 23 fast tests pass, ruff clean.

What holds: the reader gates exactly the rev 6 set (`read.py:337-356` reading 1 on H2 at both sizes and on
H4 at 8,000; reading 3 curve and SE interval at 8,000 only; 4 at 8,000; 2 on H2; 5 at both sizes), and
`SIZED_ON` (`read.py:500-506`) sizes every gated margin reading and nothing ungated (`3 curve n=2000` and
`1 H4 n=2000` left out; `H45 n=2000` = () gives 400). On the matched law the gated family still fails a run
where H2 = H1, three ways at 8,000 (probe through the reader's own statistics, Stage 3 against 4e, 400 pairs):
H1's curve gap -0.194 (every 50-draw block -0.18 to -0.21, against a margin of 0.05), H1's SE interval
(0.82, 0.98) excludes 1, and H1's rate var_R ratio is 0.115 / 0.073 = 1.57 < 2. So the re-scope does not blind
the gate on a law like the matched one. Whether it does on law H is the pilot's job, and the rule for that
is the weak point (S1).

## Should-fix

S1. The pilot's 8,000 detector is a bare point comparison, and its outcome has no declared consequence
(`read.py:557-563`, `lawh-study.md:195-203`). The redesign trigger is still "sees the defect" at 2,000, a
reading that no longer gates. So a law that shows the defect only at 2,000 goes ahead to an open escalation.
At the matched pilot noise (SD of H1 - H3 curve 0.0138 over 50 draws, about 0.005 at R = 400), a true gap of
0.055 passes `> 0.05` with probability about 0.64, and the full run then catches H1 only about 84% of the time.
Fix: (a) make the detector noise-aware, in the convention already used for D: the gap's one-SD lower bound
(the `curve` bootstrap at 8,000 the pilot already computes, `read.py:564-572`) must exceed `CURVE_MARGIN` by
1.28 full-run SDs at the sized R (SD_pilot * sqrt(50 / R)), which is power of at least 0.90. That needs a
gap of about 0.070 at R = 400 and matched noise. (b) Take the larger gap over `up` and `scale`, since either
contrast fails reading 3. (c) Declare the consequence: a law that fails the detector is treated as not
seeing the defect, so it is redesigned once and re-piloted. Eric can still choose to go ahead, but that is
not the default. (d) Report, but do not use, H1's SE interval and H1's reading-2 ratio from the pilot. At
50 draws the interval's SD is about 0.10 and the ratio of two variances is too noisy to gate.

S2. The plan rev 3 does not match the declaration and the reader on the pilot and on reading 1.
(a) `default-change-plan.md:124-130` still says the pilot is 50 draws at 2,000 with "raise R if the family is
under 0.90". It has no 8,000 pilot and no 8,000 detector, and the declaration's sizing rule replaced that
rule. Add both, or point to `lawh-study.md` "Pilot" and "Sizing" as the binding text. (b) In
`default-change-plan.md:169-171`, "At 2,000, reading 1 stays a gate" reads as applying to H4 as well. State
"on H2 only; H4's net at 2,000 is reported", as `lawh-study.md:127` does.

S3. The disclosure leaves out what was seen at 8,000, and that is the size the new gate sits on.
`lawh-study.md:91-94` records that one H2 probe at 8,000 gave the dose candidates 0.34 to 0.77 of the weight,
and the rev-1 timing check fitted H2 on pilot replicate 0 at 8,000. The scope therefore kept the gate where
the remedy had been seen to switch on and dropped it where it had not. That is the forking path, and it
belongs in the disclosure (`lawh-study.md:138-143`, `default-change-plan.md:177-183`). Also state whether
any 8,000 curve or SE value was looked at. Say too that no 8,000 curve was seen for H2 (if true), so the
8,000 gates stay confirmatory.

S4. "The pilot (H1 and H3 only) has not been read" (`lawh-study.md:141`) conflicts with `lawh-study.md:89-90`,
which reports curve values for pilot replicate 0 at 2,000: H1 0.896, H3 1.136. Fix: "one of its 50 draws
(replicate 0 at 2,000) was seen in the timing check; the rest are unread". Optionally declare that the
detector and the sizing are computed with replicate 0 included, as declared.

S5. The honest claim needs a declared statement for users. With reading 3 at 2,000 reported and H2 about equal
to H1 there, a pass shows only "fixes the SE at 8,000; at 2,000 no worse than before, and the defect is
expected to persist". Pre-declare that expectation now, so the reported 2,000 reading cannot be framed
after the fact. Add it to the plan's docs list (`default-change-plan.md:207-211`) for the study page,
`nuisance-learners.md` and the release notes: on law H at n = 2,000 the new default's `scale` curve is
expected to stay about 0.2 below the oracle's, and the run reports it.

## Nits

N1. Tests (`test_mtp_ratio_second_order_law.py:320-340, 431-435`) cover a curve miss at 2,000 that passes
and one at 8,000 that fails, on H2 and H4. Missing: (a) a mutation control in the spirit of CLAUDE.md: H2
set equal to an H1 that carries the defect at both sizes must fail, and only through gated 8,000 readings
(and reading 2); (b) an SE-only miss at 2,000 (`h2_se_factor` at 2,000 only) that passes the decision;
(c) an H4 net miss at 2,000 that is reported and the same miss at 8,000 that fails; (d) the detector's
False branch (a synthetic pilot whose H1 8,000 curve sits within the margin).

N2. Text left over from rev 5's rule. `default-change-plan.md:150` "Curve and interval at both sizes": add
"(gated at 8,000; see Decision)". `default-change-plan.md:163-166` gives the family as eight intervals and
curves at about 0.92 and H4's 4c net at about 0.80, both rev 5's family. `lawh-study.md:156` "eight
SE-ratio intervals" and `:180-181` "at most about 4% on H2" should now read four gated intervals (two on H2,
two on H4), about 2% each arm. `lawh-study.md:97-99` "the Fix-18 thread is deciding with Eric whether to
change the candidate" is settled: say the candidate is unchanged at b28b848 and the scope was changed
instead.

N3. Reading 5's SE-distance bound and coverage parts are gated but neither sized nor listed as unsized
(`lawh-study.md:177-182`, `read.py:449-451`). At 2,000, where H2 is about H1, the 99% upper bound of a paired
difference near 0 must stay at or below 0.02. Either state why its pass probability does not depend on R,
or add it to `predict`.

N4. "Under the declared readings, reading 3 at 2,000 would have failed" (`default-change-plan.md:181-182`,
`lawh-study.md:140-141`) is an inference from 4 probe draws and one timing draw. Write "was expected to
fail".

N5. `read.py:64` is 140 characters, over the 100-character line length. Rewrap the docstring paragraph.

## Verification (code a290d47, declaration 7e864724, plan 208b47d1)

**Final verdict: queue after fixes.** One should-fix remains, a single sentence in the plan. The rest are
nits that can be fixed in passing.

- **S1, verified.** The detector in `pilot()` (`read.py:565-604`) matches the declaration (`lawh-study.md:202-212`).
  - Each contrast at 8,000 gets its own seeded bootstrap of curve(H1) - curve(H3).
  - Each contrast's margin is |gap| - SD - 0.05 - 1.28 * SD * sqrt(50 / R). R is `size()`'s H123 8,000 pick, or 1,600 when that pick is None.
  - "Sees the defect" is true when the larger margin is above 0.
  - The 2,000 rev 5 check, H1's SE interval and H1's rate ratio are reported only. A failed detector means a redesign, which Eric can override.
  - The SD is the raw pilot SD, not floored. That is right for a power estimate.
  - Taking 1,600 when no R suffices is optimistic, but in that case the pilot goes to Eric anyway.
- **S2, partly fixed.** Reading 1's scope (plan:168) and the pilot's sizes are fixed. Still open: plan:125-126
  says "the law can see the defect if H1's median curve / var(D0) is at least 0.08 below H3's". That is the
  2,000 rule, which is now only reported, and it contradicts the declaration's redesign trigger.
  **Fix:** "...if the old default would fail reading 3's curve at 8,000 with power at least 0.90
  (`lawh-study.md`, Pilot)".
- **S3, S4, S5, N2 to N5: verified.** The disclosure (`lawh-study.md:140-149`) now covers 8,000 and replicate 0.
  The plan has "What users are told" and lists it under Docs. The stale text is gone, reading 5's unsized
  parts are listed, and the docstring is rewrapped. All lines are 100 characters or fewer.
- **N1, verified.** Tests added: H2 equal to a defective H1 (passes at 2,000, fails only on `3 H2/H3 ... n=8000`),
  H4's net at 2,000 and at 8,000, and the detector's False branch. 25 pass. Ruff check and format are clean.

Remaining nits:

- V-N1. The synthetic pilot's curves are constant, so the bootstrap SD is 0 and the power allowance is never
  exercised. The False branch is a gap of 0.033 against 0.05.
  **Fix:** add per-draw noise to `curve_var`, and a case with a gap of about 0.06 and an SD of 0.014. It
  must fail, though the old point rule (gap above 0.05) would have passed it.
- V-N2. `lawh-study.md:145-146`: "whatever else the probe printed at 8,000 is in the round-1 review" is vague.
  The round-1 review (`lawh-design-review.md:199-205`) reports curves at 2,000 only.
  **Fix:** "no H2 curve or SE at 8,000 was printed or read".
- V-N3. plan:168 and `lawh-study.md:148` are over 100 characters (Markdown, cosmetic). Rewrap them.
