# Fix-5 design review: `mtp-policy-variance` before its first run

Reviewer: design-review subagent, 2026-11-13. Code read at cleverly-tmle `38eab09` (branch
`claude/project-thread-rjlmr8`, equal to its pushed upstream), in a separate worktree. Plan rev 5
with the rev 4.1 amendment and Eric's decisions of 2026-11-12 and 2026-11-13. Draft brief
`runner-brief.md`. Probes are in the scratch directory `fix5-design-review/` (`truths.py`,
`ctrl.py`, `smoke_verdicts.py`, a primary smoke), all small: 2 processes, about 6 CPU-minutes.

## Verdict

**Queue after fixes.** No blocker: no check is vacuous, no gate passes by construction, and nothing
found forces a rerun. Six should-fix findings: four touch the declaration's text or one reporting
count, and two are brief edits. None changes a gated count, margin, law or seed of the 33 gated
rows. Fix S1 to S4 (below) and the brief (S5, S6), then commit the declaration and queue.

Checks that came back clean:

- **Truths.** I recomputed them by an independent Monte Carlo written from the law definitions
  (`truths.py`, 8 × 10^6 draws per plan). Law P `tau2` `ey[price_down]` 0.82712 ± 0.00003 against
  pinned 0.82717. `tau5` 0.86966 against 0.86965. `tau5` `ate` 0.13936 against 0.13933. Law B `p4`
  `ey` 0.51796 ± 0.00005 against 0.51802, `ate` −0.11157 against −0.11149. Law B' `p5` `ate`
  −0.02673 against −0.02686. Every gap is within about 2 Monte Carlo SE, and the `ate` draws were
  not paired.
- **The Wald rows are the shipped default.** On one draw each of law P `tau5` (LTMLE, SDR) and law
  B `p4` SDR, `se_ic` read from an option fit equals the default fit's `std_error` exactly. The
  estimates agree exactly. The shipped `ci` is `psi ± 1.96 se` on the identity scale, which the
  study's `covered` recomputes.
- **Design test.** `tests/unit/test_mtp_policy_variance_design.py` gives 33 passed (2 workers,
  14 s). It reproduces the products, `R_target`, S2, S3, both floor factors and check 2.
- **Verdict path.** On a 3-replicate run of every property family (`smoke_verdicts.py`), every
  reporting cell (`pricing_learned_*`, `sdr_default_pseudo`, `tail_option`,
  `reporting_calibration`, the diagnostic Wald rows) gets `passed = property_passed = True`. The
  readings and the Fix-9 trigger are written by code.
- **Gate order.** The gates are read after the property phase (`regenerate.py:2593-2664`), so a
  red twin does not cut the property phase short.
- **Seeds.** Primary rows use `replicate_seed`, properties use `property_sample`, and pilots,
  screen and rev 5 probe use `diagnostic/pilot`, `diagnostic/screen` and `diagnostic/r5_diagnosis`.
  Bootstraps use `stream_seed(family, cell)` and noise uses `efficiency_noise`. All are disjoint.
  The derived controls pair with their positive by replicate, which is the harness pattern
  (`method-benchmarking.md`, `DERIVED_CELLS`).
- **Something to measure.** On the pilot, the policy-weighted term wins the max on 55 to 78% of
  draws in every option set. It widens the interval by 1.20 times on `tau5`, 1.11 to 1.16 times on
  law B `p4`, and 1.013 times on `tau2` (see nit N1). The inflated-SE, shrunken-SE, noise, Wald and
  coverage-floor controls can each fail on their own rows.
- **Linear remainder.** Not exposed (plan 3.3): the point estimator is unchanged, and the variance
  regressions use observed `(A_t, H_t)`.

## Gated cells

"At target" is S1, the gate. "Plug-in" is the pass probability at the pilot point at the declared
R. "Predictive" is the probability averaged over the pilot's uncertainty (`pass_table`), which is
a description. I computed every column at the declared counts; none is copied from the plan. The
control column is the weakest S4 power among that row's own controls. n is the fit's rows. One
fold everywhere. The SDR default `SuperLearner` cell uses 5 learner folds of 800 rows.

| gated row | rule | n | R | pilot draws | P(pass) at target | P(pass) plug-in | P(pass) predictive | weakest own control power (count) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `p4_sdr_twin__correctly_specified` | band | 104,400 | 4,800 | 400 | 0.9999 | 0.9918 | 0.603 | 1.000 (2) |
| `p4_twin__correctly_specified` | band | 104,400 | 4,800 | 2,000 | 0.9999 | 0.9939 | 0.927 | 1.000 (2) |
| `p5_sdr_twin__correctly_specified` | band | 6,400 | 4,000 | 2,000 | 0.9990 | 0.9989 | 0.966 | 1.000 (2) |
| `p5_twin__correctly_specified` | band | 6,400 | 4,000 | 2,000 | 0.9990 | 0.9987 | 0.951 | 1.000 (2) |
| `up_oracle_tau5_twin__correctly_specified` | band | 4,000 | 4,000 | 400 | 0.9990 | 0.9955 | 0.642 | 1.000 (2) |
| `p4_ltmle__option` | clause | 4,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.967 | 0.998 (4) |
| `p4_sdr__option` | clause | 4,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.970 | 0.997 (4) |
| `boundaries_ltmle_p4__ate__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.998 | 1.000 (1) |
| `boundaries_ltmle_p4__ey__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.995 | 1.000 (1) |
| `boundaries_sdr_p4__ate__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.924 | 1.000 (1) |
| `boundaries_sdr_p4__ey__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.963 | 1.000 (1) |
| `pricing_ltmle_tau2__ate__option` | clause | 5,000 | 3,600 | 2,000 | 0.9986 | 0.9971 | 0.970 | 1.000 (1) |
| `pricing_ltmle_tau2__ey__option` | clause | 5,000 | 3,600 | 2,000 | 0.9986 | 0.9997 | 0.991 | 1.000 (1) |
| `pricing_ltmle_tau5__ate__option` | clause | 5,000 | 6,000 | 400 | 0.9991 | 1.0000 | 1.000 | 0.998 (3) |
| `pricing_ltmle_tau5__ey__option` | clause | 5,000 | 6,000 | 400 | 0.9991 | 1.0000 | 1.000 | 0.997 (3) |
| `pricing_sdr_tau2__ate__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.959 | 1.000 (1) |
| `pricing_sdr_tau2__ey__option` | clause | 5,000 | 3,600 | 400 | 0.9986 | 1.0000 | 0.964 | 1.000 (1) |
| `pricing_sdr_tau5__ate__option` | clause | 5,000 | 6,000 | 400 | 0.9991 | 1.0000 | 0.997 | 1.000 (3) |
| `pricing_sdr_tau5__ey__option` | clause | 5,000 | 6,000 | 400 | 0.9991 | 1.0000 | 0.996 | 0.999 (3) |
| `atom_ltmle_tail__ate[p5]` | primary | 6,400 | 1,800 | 400 | 1.0000 | 0.9995 | 0.902 | 1.000 (1) |
| `atom_sdr_tail__ate[p5]` | primary | 6,400 | 1,800 | 400 | 1.0000 | 1.0000 | 0.958 | 1.000 (1) |
| `p4_ltmle_tail__ate[p4]` | primary | 104,400 | 1,800 | 400 | 1.0000 | 0.9995 | 0.906 | 1.000 (1) |
| `p4_ltmle_tail__ey[p4]` | primary | 104,400 | 1,800 | 400 | 1.0000 | 1.0000 | 0.979 | 1.000 (1) |
| `p4_sdr_tail__ate[p4]` | primary | 104,400 | 1,800 | 400 | 1.0000 | 1.0000 | 0.985 | 1.000 (1) |
| `p4_sdr_tail__ey[p4]` | primary | 104,400 | 1,800 | 400 | 1.0000 | 1.0000 | 0.994 | 1.000 (1) |
| `pricing_ltmle_tau3_tail__ate[price_down]` | primary | 5,600 | 1,800 | 3,000 | 1.0000 | 1.0000 | 1.000 | 1.000 (1) |
| `pricing_ltmle_tau3_tail__ey[price_down]` | primary | 5,600 | 1,800 | 3,000 | 1.0000 | 0.9999 | 0.998 | 1.000 (1) |
| `pricing_ltmle_tau5_tail__ate[price_down]` | primary | 72,800 | 1,800 | 400 | 1.0000 | 0.9976 | 0.873 | 0.989 (1) |
| `pricing_ltmle_tau5_tail__ey[price_down]` | primary | 72,800 | 1,800 | 400 | 1.0000 | 1.0000 | 0.987 | 0.999 (1) |
| `pricing_sdr_tau3_tail__ate[price_down]` | primary | 5,600 | 1,800 | 400 | 1.0000 | 1.0000 | 0.963 | 1.000 (1) |
| `pricing_sdr_tau3_tail__ey[price_down]` | primary | 5,600 | 1,800 | 400 | 1.0000 | 1.0000 | 0.968 | 1.000 (1) |
| `pricing_sdr_tau5_tail__ate[price_down]` | primary | 73,600 | 1,800 | 400 | 1.0000 | 1.0000 | 0.963 | 1.000 (1) |
| `pricing_sdr_tau5_tail__ey[price_down]` | primary | 73,600 | 1,800 | 400 | 1.0000 | 1.0000 | 0.954 | 1.000 (1) |

Family-wise products over the 33 gated rows:

- **at target (the gate):** 0.979;
- **plug-in at the pilot points:** 0.972;
- **predictive:** 0.133 (a description). Two band twins on 400-draw pilots,
  `p4_sdr_twin` (0.60) and `up_oracle_tau5_twin` (0.64), account for most of the gap. Each sits
  inside its band with pilot SD 0.037 (nit N7).

Over all 52 controls, the probability that every control fails as required is 0.975
(predictive). The weakest single control is the twins' floor control on `pricing_ltmle_tau5_tail`
`ate` (0.989), which I re-derived independently. The option-row floor controls at factor 0.60 have
power at least 0.957 on the probe-5 draws (product 0.947) and at least 0.998 on the pilot. The
plug-in chance that the whole study reads green is about 0.972 × 0.975, or 0.95.

## Findings

### Should-fix

**S1. The Fix-9 trigger is blind to a shortfall of a few points, and `X40` retires on its
silence.** Changes the declaration (one reporting count, or the docstring).
`sdr_default_pseudo` at R = 600 fires when the default Wald's 99% CP upper bound is below 0.95,
which means at most 554 of 600 covered. Its probability of firing is:

| true coverage | 0.904 | 0.915 | 0.92 | 0.925 | 0.93 |
| --- | ---: | ---: | ---: | ---: | ---: |
| P(fires) at R = 600 | 0.957 | 0.79 | 0.64 | 0.46 | 0.28 |
| P(fires) at R = 1,200 | 1.000 | 0.99 | 0.95 | 0.85 | 0.65 |

Plan 7.3(b) retires `X40-sdr-heavy-ratios` when the trigger does not fire. The declared
expectation is "Wald 0.90 to 0.95", and probe 4 measured `RichPseudo`, not this learner. So a
supported output covering 0.92 to 0.93 retires `X40` with probability 0.36 to 0.72: that gate can
pass for the wrong reason.

*Smallest fix:* R = 1,200, which costs +5.7 CPU-hours, about 20 minutes of wall time at 16 jobs,
and detects 0.92 with probability 0.95. Alternatively, declare in the docstring that a silent
trigger means "not detected below about 0.91", and drop 7.3(b) as a retirement condition.

**S2. The finite-sample-red route of `guide/studies.md` is not declared.** Changes the declaration
(docstring text only). The docstring reads every red Wald twin as a defect suspect that strips the
twinned passing cell (`G10.continuous`, `G24.mtp.in_sample`, `G39.*.tau3`) of its gated reading.
The guide requires the reading to be declared before the run: a red calibration row whose 99%
SE-ratio interval contains 1, whose coverage is consistent with 0.95, and whose diagnosis finds no
defect is a finite-sample red that goes to `reporting` with an owner. The rows most likely to go
red are the two band twins with predictive 0.60 and 0.64, through an upper excursion with `hi`
just above 1.07, a conservative Wald interval in regime. The guide's rule that one under-coverage
reading must be confirmed on 3,000 draws is not cited for the truth twins either.

*Smallest fix:* add one bullet to the "Red-cell reading" for the band twins and the truth twins
stating the guide's finite-sample route and the 3,000-draw confirmation. Also say what an upper
excursion of a band twin means for the twinned cell's label.

**S3. A truth twin's pass cannot tell an in-regime Wald interval from the source's red level.**
Changes the declaration's reading text; no number moves. The twins gate on the source rule (99% CP
lower bound at least 0.90). At R = 1,800 that passes a true coverage of 0.920 with probability
0.62, and 0.916 with 0.38. The source `mtp-pricing` `tau5` rows read 0.916 to 0.923 and went red
at R = 1,000, where 0.920 passes with only 0.30. So "red below the tail size, green in regime" can
come from the larger R alone. The pilot points (0.935 to 0.95) suggest a real gain, but no gate or
code-read reading shows one.

*Smallest fix:* declare a code-read contrast with no gate. For each `pricing_*_tau5_tail` row,
publish the twin coverage minus the n = 5,000 Wald-control coverage of the same estimator and
quantity, with a 99% interval; both cells already exist. Docs then say "in regime the Wald interval
meets the 0.90 floor", and claim a change in coverage only where that interval excludes 0.

**S4. The option's gate barely tells the option from the default it replaces, and the measure
the fix rests on is not published.** Changes the declaration (one reporting reading; the gated
clause is optional). The `tau5` option rows close `mtp-pricing-calibration` (Eric, 2026-11-12) on
"non-red under the SE-ratio clause". Under the same clause, at R = 6,000 and c = 1.35, the default
Wald rows of the same fits would pass with this probability:

| Wald value taken as true | P(Wald passes the option gate) |
| --- | ---: |
| committed 1,000 draws (SE ratio 0.931 to 0.952, coverage 0.916 to 0.923) | 0.006 to 0.24 |
| pilot (0.967 to 0.981) | 0.36 to 0.95 |
| d5 probe | 0.96 |

The defect that motivated Fix-5 is coverage in the lowest SE quartile: 0.70 to 0.77 for Wald
against 0.94 to 1.00 for the option (probe 5; `probe6.csv` carries `*_coverage_q1`). The study
computes that quantity nowhere. The Wald control shows only that the default sits below nominal.

*Smallest fix:* publish, read by code, the lowest-SE-quartile coverage with its CP interval on the
option and Wald rows of `pricing_*_tau5`, `boundaries_*_p4` and `p4_*`, as a reading (no gate).
That requires no new fit. Optionally, gate a mirror of the Wald control on the four `tau5` option
rows (CP99 upper bound at least 0.95). At the pilot coverage of 0.975 to 0.985 it passes with
probability about 1, and the default fails it with probability 0.997 or more. Adding that clause
changes the closure criterion's wording, so it is for Eric.

**S5. The brief's smoke expectation is wrong, so a mechanical runner would stop.** Brief only. I
ran the primary smoke at `38eab09` (2 jobs, 29 s). It exits 1 with
`RuntimeError: independent performance gates failed:` (every gated twin row, coverage lower bound
0.07 at R = 2). Only after that block comes `coverage-floor control gates failed:`. The brief says
the expected message is the coverage-floor one and that "any other error ... is a
stop-and-report."

*Smallest fix:* state that both blocks are expected: "independent performance gates failed" for
the 14 twin rows and "coverage-floor control gates failed" for the 14 control rows. Any other
block or traceback is a stop.

**S6. The brief is not yet complete for the local queue.** Brief only.

- Fill `<DECLARATION-COMMIT>` with `38eab09` (pushed, upstream head). Change "final at
  `f599d24`" to `38eab09`: the factor 0.60 landed there.
- Draft the `TRACKER.md` "Study queue" row (next queue ID 58) with the fields
  `guide/studies.md` names: row and study; branch at commit; the full command with a literal
  `--jobs 16` and `--output`; the budget (64 CPU-hours, about 4 hours of wall time); the reading
  (the module docstring of `canonical_mtp_policy_variance.py`); and the status, including
  `running <PID> <start>`.
- Express the stop rule in wall time ("stop and report after 8 hours of wall time"). CPU-hours
  are not observable from a poll.

### Nits

- **N1.** On `pricing_*_tau2` the option widens the interval by 1.3% on average (the median draw
  0.3 to 0.8%). The gated option rows there are nearly the Wald rows. State in the docstring that
  these rows license "the option costs about 1% width on a light-tailed law", not a property of
  `σ̂²_pw`. Declaration text only.
- **N2.** The M2 RMS reading ("interval contains 1: chance; below 1: confirmed") and the reporting
  expectations (`pricing_learned_*`; the twin option rows) are published as intervals and read by
  eye. A one-line code-read label would match "declared readings read by code". The "coverage at
  least the Wald rows'" expectation holds by construction of the max, so it measures nothing; drop
  it.
- **N3.** The `pricing_learned_*` expectation ("SE ratio near 1.4") comes from the probe-5 d3
  learned draws (1.36 to 1.42). The shipped learner is d5 and will likely read lower. Say so.
- **N4.** No control shows that the calibration twins' coverage band or any bias-equivalence clause
  can fail. This is the harness pattern, and the option's estimate is the default's, so the bias
  clause tests nothing option-specific.
- **N5.** Fix-3 PR 2 will move these bounded rows to range-logit. The stored `estimate` and
  `std_error`, with the paired Wald row's `se_ic`, are enough to recompute both intervals, because
  the max commutes with the delta factor. Put that recompute path in the docstring (plan rev 3.2
  states it) so nobody reruns.
- **N6.** The coverage-floor factor 0.60 on option rows is chosen from probe-5 draws, which are d3
  on law B. d5 is narrower there, so that choice is conservative; the binding row
  (`pricing_ltmle_tau5` `ey`, 0.957) is d5.
- **N7.** Two band twins carry 400-draw pilots with predictive 0.60 and 0.64. A 2,000-draw
  extension would cost about 0.8 CPU-hours (`p4_sdr_twin` Wald at 1.5 s and `up_oracle_tau5_twin`
  at 0.2 s per fit). It would only make the realistic risk visible; S3 does not require it, and
  at-target sizing is accepted.

## What the fixes change

S1 (if R = 1,200), S2, S3 and S4 change the declaration commit: the docstring, one reporting
count and, under S4, reporting columns or an optional gated clause. None changes a gated row's R,
a margin, a law, a learner or a seed. The design test needs a line for S1 and for any new column.
S5 and S6 are edits to the plans brief.
