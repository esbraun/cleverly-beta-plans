# X130 plan review 12 (rev 14)

**Verdict: amend then implement.** This review has no blockers and 3 majors. None of the majors
asks for a rule to be relaxed. Two ask the declaration to state, before the run, what the rules
already imply. The third corrects the P-slow tuning note, which misdescribes the configuration the
pilot ran and points tuning at the wrong target.

I read rev 14 as the uncommitted working tree of plans (`git diff` against `ade60a0c`). That diff
covers `rows/X130/plan.md` (section 5, P-slow tuning and cell 1; section 7, `refutation.md` and
`methods-learners.md`) and `rows/X130/progress.md`. I read the code at cleverly-tmle
`claude/project-thread-2q1eja`, `fbd6e249`. The uncommitted study code there
(`tests/studies/_learner_assessment_{laws,cells,rules}.py`) is byte-identical to the project-files
copy in `x130/study-code/`. The laws file was last written at 10:40, before the pilot started at
10:58, so the pilot ran this code. Pilot data: `/mnt/project-files/x130/study-pilot/`
(`pilot-summary.md`, `pilot.jsonl`, `pilot.py`). Reviewer: Opus plan review, 2026-11-30. The scope
is the lines rev 14 touched, read against the rest of sections 5 and 7 and the statements in
sections 1 and 2.1 that they now contradict. Rev 12 and 13 (the scalar `subset` pilots) are outside
this scope.

Counts: **0 blockers, 3 majors, 3 minors, 3 nits.**

Scratch script: `/tmp/claude-0/x130-review12/floor.py`.

## Verified rev 14 claims

| claim (plan section) | verdict |
| --- | --- |
| P-mis plasmode bias readings over 7 samples: smooth -0.04 to 0.56 (mean about 0.24), rough 0.13 to 1.32 (mean about 0.58), against a true 1.66 SD (5, cell 1) | only seed 101 is in `pilot.jsonl`: smooth 0.062, rough 0.126. Seeds 201 to 206 are not in the cited files, so the ranges and means cannot be checked (m1) |
| "Every one of the 7 samples still failed the band rule, mostly through the rough generator's bias" (5, cell 1) | seed 101 has `passed: False`, but no reading failed confidently. Its rough bias interval is [0.024, 0.229], which crosses the band edge at 0.2, and its rough SE ratio's upper bound is 1.1467, against an edge of 1.15. The pilot summary itself says "fails P-mis on most samples", not every one (m1, M1) |
| agreement rule kept; a shortfall is a finding about the tool and the rule is not relaxed (5, cell 1) | right in principle. But the floor the rule will actually use is 30 of 30, not the 26 the text implies (M1) |
| printed mean bias reading of P-mis and P-ins against the true bias, with the ratio, unruled (5, cell 1) | sound as a reading. It reads the wrong quantity for P-ins and mixes units (m2) |
| pilot P-slow "(outcome `k = n^0.5`)", `Delta(1/2)` -0.139 SE (half-width 0.063), "the wrong sign for a bias that shrinks with `n`" (5, pipelines) | the numbers match `pilot.jsonl`. The configuration and the sign argument are wrong (M3) |
| `refutation.md`: the scalar gives a pass or fail only on continuous-survival fits; point and longitudinal fits get a reading (7) | consistent with 2.2 (`_POINT_CELL_READINGS` and `_LONGITUDINAL_READINGS` drop `subset`). But it presumes the survival pilot's outcome (N1) |
| docs limit sentence (7) | overclaims "failing" (M2), and quotes pilot numbers where the study will have its own (m3) |

## Findings

### M1 (major). The P-mis and P-ins agreement floor is 30 of 30, so one P-mis sample that passes both generators turns cell 1 red. The pilot makes that a likely outcome, and the declaration does not say so

Location: section 5, cell 1, "P-mis and P-ins" and the new pilot paragraph.

The floor is the 5% point of the predictive count, which is binomial at `p`, with `p` taken from
the bootstrap of the fail probability under a perfect generator (`agreement_floor`,
`_learner_assessment_rules.py`). P-mis's true bias is 1.66 SD at `n = 1000` and 2.78 SD at
`n = 4000`, and P-ins's SE ratio is 0.49. So under a perfect generator, every resample fails, and
`p` is 1.000 in every bootstrap. At `O = 30`, the 5% point is 30 for any `p >= 0.999`, and 29 for
`p` from 0.99 to 0.998 (`floor.py`). The text says "At 0.95, `O = 30` gives the point 26". That is
the margin's lower limit, not the floor the declaration will compute, and it suggests four
samples of slack where there are none.

The pilot shows that the perfect-generator assumption is false for P-mis, in the direction that
matters. Seed 101 came within about 0.03 SD of passing both generators. I modelled the per-sample
bias readings as normal, centred on the summary's means, with spreads taken from its ranges
(smooth 0.22, rough 0.44), a correlation between generators of 0 to 0.8, and SE-ratio pass rates
of 0.6 to 0.9. That model puts the per-sample both-generator pass probability at 0.007 to 0.028,
so agreement is 0.97 to 0.99. At a floor of 30, the rule then passes with probability 0.40 to 0.74
in each law-and-`n` cell. At a floor of 29 it passes with probability 0.77 to 0.96. P-mis is read
in four cells. The 7 of 7 itself allows a rate as low as 0.65 (one-sided 95% Clopper-Pearson), and
at 0.90 a floor of 30 passes 0.04 of the time. A red P-mis cell is therefore a likely outcome that
can be predicted now. It is not a surprise that the run would uncover.

Keeping the rule is right. Lowering the floor now, on the strength of these 7 samples, would be
fitting the rule to the data. The perfect-generator floor is a legitimate standard: it holds the
tool to what an ideal generator would do. But it is close to a zero-tolerance rule, so the
declaration has to say so and commit, before the run, to what each outcome means:

1. State the floor that the declaration computes for each pipeline, law and `n` (expected: 30 of 30,
   or 29), and say that a single both-generator pass of P-mis turns it red.
2. State the pilot-based prediction above: per-sample agreement about 0.97 to 0.99, and a pass
   probability of the rule of about 0.4 to 0.75 per cell. Mark it as a prediction from 7 samples,
   not as a rule.
3. Pre-write what a red P-mis cell does. Cell 1 is red for P-mis. The docs state the measured
   agreement rate with its interval, together with the understatement. Section 1's claim that the
   plasmode "can see a nuisance that converges to the wrong function" is reworded to that measured
   rate (M2). State whether anything is held back from shipping. Under the theory-and-comparators
   rule, a red cell blocks only the claim it reads.
4. Do not add a second, looser rule now. If a claim-level rule (for example, "flags at least 90%")
   is wanted, it needs a reason that comes from the claim the docs make, and that reason must be
   recorded as not chosen from the pilot. That decision belongs to Eric, not to the remediation.

P-ins is not at risk: on seed 101 it failed every reading confidently on both generators.

### M2 (major). The new docs sentence calls any failing reading "evidence of a problem", and the scope sentence (2.1 and the code) still says "a demonstrated problem". A valid pipeline fails the band rule most of the time

Location: section 7, `methods-learners.md`; section 2.1, "What it cannot show"
(`plan.md:406-411`); section 1, "What a user can and cannot learn", item 1; code
`src/cleverly/validation/_learned_plasmode.py:59-65` (`SCOPE_SENTENCE`).

The band rule fails a reading whenever its interval is not wholly inside the band. That is a
failure of equivalence, not a finding outside the band. The plan's own figures show that P-ok, the
adequate pipeline, passes one generator only 0.23 to 0.26 of the time at `n = 1000`, so both
generators fail it about nine times in ten or more. Even an ideal pipeline fails 0.18 of the time.
In the pilot, P-ok and P-mem both failed. P-mis's failure on seed 101 came from an interval that
crosses the band edge, and the P-ok rough SE ratio, at [1.115, 1.285], is no more confident a
failure. In that sample, P-ok and P-mis cannot be told apart by confident failures. The pass or
fail verdict on its own therefore separates P-mis from P-ok only weakly on L1.

Three statements now conflict:

- Rev 14's docs sentence: "A failing plasmode reading is evidence of a problem".
- The scope sentence, unchanged in 2.1 and shipped as `SCOPE_SENTENCE`: "A pipeline that fails
  here has a demonstrated problem on a realistic law; one that passes has evidence, not proof, that
  it works".
- The verdict sentence the code also prints: "A valid pipeline passes these readings with
  probability about {rate} ... a failure is evidence and not proof of a problem".

The pilot also weakens "one that passes has evidence ... that it works". On seed 101, P-mis passed
the smooth generator outright.

Fix:

1. In 2.1, section 7 and `SCOPE_SENTENCE` (name the change in section 3's table), distinguish a
   reading whose interval lies wholly outside its band from one that is only not shown inside.
   Make the scope sentence agree with the ideal-rate sentence. For example: "A reading wholly
   outside its band shows a problem on a law like your data. A failure to show equivalence is
   common even for a valid pipeline (about {rate} pass). A misspecified pipeline can read much less
   biased here than on the real law, so neither a pass nor the size of a bias reading bounds its
   bias."
2. Qualify section 1 item 1 ("the only tool that can see a nuisance that converges to the wrong
   function") to "can see, and may understate".
3. Have cell 1 print (no rule) P-mis's share of samples with a confident failure, and its share of
   samples passing each generator, beside P-ok's observed confident-fail share. The docs can then
   say how far the verdict separates the two, rather than assert it.

### M3 (major). The P-slow note describes a configuration that did not run, reads the sign of a two-sided statistic as an error, and points tuning at a lever that does nothing

Location: section 5, pipelines, the new P-slow paragraph; `progress.md` ("had the wrong sign").

- **Configuration.** The pilot's P-slow is
  `k = max(K_FLOOR, round(n^SLOW_EXPONENT))` with `SLOW_EXPONENT = 0.2` and `K_FLOOR = 5`, used for
  both the outcome and the propensity (`tests/studies/_learner_assessment_laws.py:275-291`,
  unchanged since before the pilot). At `n = 1000`, `round(3.98) = 4`, so `k = 5`. At
  `n = 4000`, `round(5.25) = 5`, so `k = 5` again. It is not "outcome `k = n^0.5`", which the note
  says, and it is not the `k = n^0.5` propensity, which the plan says the declaration starts from.
  Because the floor binds at both `n`, `k` does not grow with `n`, so this P-slow is not "consistent
  but slow". A fixed-`k` nearest-neighbour fit keeps variance of order `sigma^2/k`.
- **The SE explains the missing flag.** Pilot P-slow's SE is 0.297, against 0.094 for P-ok and
  0.132 for P-mis on the same data set. That is the extreme-weight inflation of a small-`k`
  nearest-neighbour propensity, which section 5 already reports (SE ratio 3.3 to 3.6). The drift
  flag reads `Delta` in SE units, so an SE three times too large shrinks it threefold.
- **Sign.** `Delta(1/2) = V(n/2) - V(n)` takes the sign of the vanishing remainder `V` (2.3). A
  negative remainder that shrinks with `n` gives a negative `Delta`. The flag is two-sided:
  `|Delta_hat(1/2)| - hw > 0.1 SE` (2.3, and the pilot's own reading text). So a negative sign is
  not "wrong for a bias that shrinks with `n`". This data set's `Delta(1/2) = -0.139`,
  `Delta(1/4) = -0.311` and implied `b = 0.31` look like a slow vanishing remainder that falls just
  short of the flag (`0.139 - 0.063 = 0.076`, against the 0.1 needed).
- **Lever and target.** "Slowing the outcome (smaller `k` exponent) until the mean is positive"
  has two faults. With the floor binding, any exponent below about 0.23 leaves `k = 5` at both `n`,
  so the declared steps of 0.03 change nothing. And a positive mean is not the requirement.

Fix: implement the planned propensity (nearest neighbours at `k = n^0.5`, under the default bound)
before tuning, and confirm that P-slow's SE ratio is usable. Make the outcome's `k` actually grow
with `n`, with the floor not binding at `n = 1000` (or state a different slow learner). Tune on
the mean `|Delta(1/2)|`, which must carry the sign of P-slow's direct-simulation bias change
(bias at 1000 less bias at 4000, in SE units) and reach the flag target. Do not tune on the sign
alone. Correct the pilot description and `progress.md`. Rerun the one-data-set pilot of the
corrected P-slow before the tuning sets.

### m1 (minor). The 7-sample figures are not in the cited source, and the plan's "every one" contradicts it

The plan cites `x130/study-pilot/` for 7 P-mis samples. `pilot.jsonl` holds only seed 101, and
seeds 201 to 206 are missing. `pilot-summary.md` says the tool "fails P-mis on most samples". The
plan says "every one of the 7". Add the six rows to `pilot.jsonl`, or to a named file. Reconcile
"every" with "most", and give each sample's pass or fail and any confident failure per generator.
M1's prediction depends on exactly these rows. The docs quote the numbers, so the rows must exist
before any doc or plan cites them.

### m2 (minor). The printed ratio reads the wrong quantity for P-ins, and mixes units

- P-ins's failing reading is its SE ratio (true 0.49), not its bias. Its true bias may be near 0,
  and a ratio against a truth near 0 is unstable. The pilot shows the same understatement there:
  plasmode SE ratios of 0.71 (smooth) and 0.67 (rough), against a true 0.49. Rev 14 does not
  mention this. Print each pipeline's failing reading (P-mis: bias; P-ins: SE ratio and coverage)
  against its true value.
- The bias reading is in SDs of the plasmode's draws on the learned law. The true bias is in SDs
  of the direct simulation on the true law. Part of the "understatement" can come from a different
  SD. Print the bias on the effect scale as well, and print the two SDs.
- State how the ratio's interval is formed (t-interval of the mean reading divided by the true
  value, with the truth's own Monte Carlo SE ignored or added), or print no interval for the ratio.

### m3 (minor). The docs should quote the study, not the 7-sample pilot, and should present the mechanism as a hypothesis

`methods-learners.md` ships after the run. By then cell 1 has 30 P-mis samples in each of four
law-and-`n` cells. Quote those numbers (the printed ratio, with intervals) and drop the pilot's.
"About 0.24 to 0.58 SD" are the means of the two generators, but the sentence reads as a range
over samples: say "per generator". "Main-terms `GLM` is far less biased on a law the generators
learned than on the true law" is the observation. The reason given (the generators learn additive
or boosted fits that lack L1's interactions) is a hypothesis from one law, so word it as one, or
leave it out of the docs.

### N1 (nit). The `refutation.md` line presumes the running survival pilot's result

"The scalar gives a pass or fail only on the continuous-survival fits its rows cover" holds
until that pilot reports. Its first four rows passed, but it is a 200-data-set run. Make the line
conditional, or note in section 7 that it follows 2.2's final outcome.

### N2 (nit). The P-slow fallback names an undefined band and leaves cell 3 open

"With P-slow's SE ratio inside its band": P-slow has no declared band. If the intended band is
`EquivalenceBands`' [0.85, 1.15], say so. That makes it a new entry condition, so add it to "True
status". If no setting qualifies, say what cell 3 does: P-slow leaves cell 3, and the P-ok ceiling
and the P-mis blind-spot reading still run. Merely "the drift claim waits" is not enough.

### N3 (nit). Rev 14 is not yet on plans `main`

`guide/process.md` (Revising a plan) asks each revision to land as
`X130 plan rev 14: <what changed>` before its review, so that the review can pin it. This review
read the uncommitted tree against `ade60a0c`. Commit rev 14, and its remediation as rev 15, and
let the repeat review pin both.

## Review 11 findings: status

Not rechecked. They were remediated in rev 12, and their lines are outside rev 14's diff.

## Commands

```
git -C /home/user/cleverly-beta-plans diff -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review12/floor.py   # M1: floor at O = 30 against p; rule pass probability; P-mis agreement model from the pilot summary
diff -q tests/studies/_learner_assessment_laws.py /mnt/project-files/x130/study-code/_learner_assessment_laws.py   # M3: the pilot ran this code
```

## Remediation (rev 15)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5, cell 1 | Computed floor stated (30 of 30, 29 at `p` 0.99 to 0.998); the review's prediction recorded as a prediction; a red P-mis cell's meaning fixed in advance (docs state the measured rate, section 1 worded to it, blocks only that claim). Rule not loosened. A claim-level statement is put to Eric. |
| M2 | adopted | 1, 2.1, 3, 5 cell 1, 7 | Scope sentence separates a reading wholly outside its band from one not shown inside, and says neither a pass nor a bias reading's size bounds the bias; `SCOPE_SENTENCE` joins section 3's table; section 1 says "may understate"; cell 1 prints confident-fail and pass shares beside P-ok's. |
| M3 | adopted | 5, pipelines; progress.md | Note rewritten to the configuration that ran; sign not treated as an error; study code corrected before tuning (propensity `k = round(n^0.5)`, outcome `k = round(n^b)` from `b = 0.3`, no floor); tuning reads mean `|Delta(1/2)|` with the sign checked against the direct simulation. |
| m1 | adopted | 5, cell 1 | Seeds 201 to 206 written to `x130/study-pilot/pmis-extra.jsonl`; all 7 failed the band rule (pilot-summary's "most" referred to the rough generator carrying the failure). |
| m2 | adopted | 5, cell 1 | The printed reading is each pipeline's failing reading in its own units (P-mis bias, P-ins SE ratio) with a t-interval beside its true value; no ratio. P-ins's understatement (0.67 to 0.71 read, 0.49 true) noted. |
| m3 | adopted | 5, cell 1; 7 | Docs quote cell 1's printed readings, not the pilot; the mechanism is marked a hypothesis from one law. |
| N1 | adopted | 7 | The `refutation.md` sentence follows the survival pilot's result rather than presuming it. |
| N2 | adopted | 5, pipelines | The band is `EquivalenceBands().se_ratio`; if tuning fails, cell 3 is not run and the docs state drift's reading without a measured positive control. |
| N3 | adopted | none | Rev 14 and this review are committed and merge with rev 15 in one plans PR; review 13 reads rev 15 on main. |
