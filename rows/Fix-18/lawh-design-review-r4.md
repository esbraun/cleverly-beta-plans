# Fix-18 law H study design review, round 4, on cleverly-tmle b87dbcd

Reviewed: `git diff 3155c3c b87dbcd` (reader and unit test only), `rows/Fix-18/lawh-study.md`
rev 4 ("Round 3 answers", "Sizing"), and `rows/Fix-18/runner-brief-lawh-pilot.md`. I ran
`check H1 H3` once at b87dbcd (H1 at n = 2,000, 86 CPU-s). No H2 or H4 fit was made. The round-1
probes were read only through scripts that print statistics.

## Verdict: queue as is (the pilot); fix S1 before the pilot is read

The pilot run is correct at b87dbcd. The brief, the runner CLI and the records are all clean.
The remaining should-fix is in the reader's sizing rule and the declaration's "Sizing" step 2.
It does not touch any draw. The brief already says "Do not run the reader", so the fix can land
while the pilot runs. It must land, with the declaration amended, before anyone reads the pilot.

Counts: 0 blockers, 1 should-fix, 5 nits.

## Round 3 fixes

| round-3 item | status at b87dbcd |
| --- | --- |
| S1 reading 5's predicted gap | implemented as declared, but the declared rule is wrong in a new way (**S1** below). The test the answer promises ("no distance raises R") is not in the diff, and `pilot()` has no test. |
| S2 lanes depend on `nproc` | **no finding.** The brief fixes `L=4`. The lane split `range(lane, total, lanes)` now does not depend on the machine. |
| N1 block spread | **no finding.** "Sizing" step 1 says 15 to 30%. |
| N2 empty commit prefix | fixed for `""` (`len(commit) < 7`). Edge case: N1 below. |
| N5 stale cost text | **no finding** for the cost. The "sleep-and-check loop" wording is unchanged (N4). |
| N3, N4 (oracle SE-part test, `run` resume-refusal test) | not answered and not added. Carried as N3. |

## Round 3's open checks

1. **`diagnostics_.failed` holds member names: no finding.** `super_learner.py:374` builds
   `failed` from `names = [name for name, _ in library]`. These are the same strings that
   `learner_names_` (`kept_names`) holds. No other path drops a member silently. If the
   full-data refit of a kept member fails, it raises (`fitted_learners_`, lines 403-413), and
   it is not dropped. If every member fails, the fit raises `DataError`. In the live check,
   `failed` was `[]` on all 15 node-2 fits.
2. **The run and check CLI match the brief: no finding.** `main` takes
   `run ARM PHASE N LANE LANES R OUT`, which is the brief's `run H1 pilot $N $i $L 50 <file>`.
   Resume reads `OUT`, refuses a line of another arm, phase or size, and skips the replicates it
   already holds. `check H1 H3` printed exactly two JSON lines and exited 0, with stderr empty.
   The lines record commit `b87dbcd5b3...`, `candidate_c` `[1.0, 100.0]`, and H1 at 86 CPU-s,
   which matches the brief's 85. The brief's hash is the full `b87dbcd5b381...` and is on
   `origin/claude/fix18-lawh`.
3. **Fast tests, ruff and mypy: no finding.** 19 passed in 28 s with `-n 4`. `ruff check`,
   `ruff format --check` and `mypy` are clean on the law, read and run modules and on the unit
   test. The tree stayed clean.
4. **`NODE2_WIDTH` comment and `DOSE_SECOND_ORDER_C`: no finding.**
   - `DOSE_SECOND_ORDER_C = (1.0, 100.0)` is at `library.py:117`, so `candidate_c` is not null.
   - The comment says node 2 is `[A2, W1, W2, W3, L2, A1]` plus step columns. The live H1 fit
     logged 5 node-2 fits of width 6 (natural) and 10 of width 8 (two moving plans x 5 folds).
     The density-ratio docstring puts the steps after the dose rather than at the end. Only the
     width matters, so this is no finding.
   - Under the classifier route every plan's node gets `dose_columns=(0,)`
     (`sequential.py:1914`). The natural plan therefore carries the dose candidates in H2, and
     `check_ensembles`' `width >= 6` will not refuse H2.
5. **Law H's net(H1) - net(H3) from the round-1 probes: not estimable.** Statistics are below.

### net(H1) - net(H3) on law H (`review4/h1h3.py`)

The round-1 probes hold only **4** H1 draws, at n = 2,000 and none at 8,000. They pair with H3
on frames: `pn_d0` is equal. `net` needs V from H1's own draws. With 4 draws that is 3 degrees
of freedom.

Shared Var(P_n D0) is well estimated from 200 H3 draws, and `net = 1 - Var(P_n D0) / V`:

| contrast | Var(P_n D0)/V3 (200) | V1(4)/V3(200) | implied net(H1) | net(H3) |
| --- | --- | --- | --- | --- |
| up | 0.959 | 0.17 | -4.6 | 0.04 |
| scale | 0.957 | 0.31 | -2.1 | 0.04 |

The 95% range of the true V1/V3 from 3 df is roughly 0.32x to 14x the sample value. That range
includes 1, which means no distance. The probes therefore only *hint* that law H's old default
sits far below the oracle at 2,000. That would fit its larger curve gaps (-0.16 to -0.45
against the matched law's -0.24). Nothing bounds it at 8,000.

What `size` gives, with all noise ratios at 1:

| `old_gap` (2,000 / 8,000) | H123 2,000 | H123 8,000 | H45 2,000 | H45 8,000 |
| --- | --- | --- | --- | --- |
| none (matched gap, old rule) | 400 | 400 | 400 | 800 |
| 0 / 0 | **None** | **None** | 400 | 800 |
| 0.05 / 0 | 400 | **None** | 400 | 800 |
| 0.10 / 0.031 (matched law's *true* distance) | 400 | 400 | 400 | 800 |
| at least 0.2 / 0.1 (the probes' point estimates, if real) | 400 | 400 | 400 | 800 |

If the probes' point estimates hold at 2,000, H123 at 2,000 sizes to 400. H123 at 8,000 depends
on a distance that no probe measured.

## S1 (should-fix). The lower bound plus the normal form returns R = None on a law with a working remedy

**Reader `predict` and `pilot`; declaration "Sizing" steps 2 and 4.**

Two errors stack.

**(a) The lower bound removes almost all of the distance.**
- The bound is the estimate less one bootstrap SD at R = 50. That SD is about 0.09 at 2,000 and
  0.078 at 8,000.
- On the matched law (true distance 0.10 / 0.031), the bound is 0 in 44% of pilots at 2,000 and
  in 65% at 8,000. Its median is 0.012 / 0.000 (`review4/sizing5.log`).
- With a bound of 0, `size` returns None for H123 at both sizes. A bound of 0.05 still gives
  None at 8,000.
- So on the very law for which step 4 says "it gives H1-H3 400 at both sizes", the rule as
  implemented sends the pilot to Eric in most pilots.

**(b) The normal form misstates the statistic when H1 is near the oracle.**
- `predict` treats `|dX| - |d1|` as normal with mean `|gap net| - old_gap`, and with the SD
  measured on the matched law, where `d1` sits far from 0. Near 0 both terms fold.
- A Monte Carlo of `|dX| - |d1| <= 0.02` uses dX ~ N(gap net, sd net), d1 ~ N(D, pilot sd / √8)
  and correlations from -0.75 to +0.4. At D = 0 it gives:
  - 2,000: 0.86 to 0.93 at R = 400 and 0.92 to 0.97 at R = 800;
  - 8,000: 0.96 to 0.99 at R = 400.
- `predict` gives 0.67 / 0.72 at 400 and 0.82 / 0.88 at 1,600.
- The truth at 8,000 needs no extra draws even with H1 at the oracle. The rule says that 1,600
  are not enough.

**Fix** (a few lines):
- Predict reading 5 by Monte Carlo of the folded statistic. Use dX ~ N(gap net n, sd net n x
  ratio x scale) and d1 ~ N(-D, pilot SD of `net(H1) - net(H3)` x √(50/r)), with the matched
  law's paired correlation of the two. `matched_constants.py` can add that correlation.
- Take the minimum pass probability over D in [0, lower bound] (P is not monotone in D).
- Compute the bound on both contrasts and use the smaller one. Today `scale`'s bound is applied
  to `up` too, although `up`'s curve gaps were the smaller.
- Add the promised test: a zero distance gives a finite R, and a larger distance never raises R.
- Add one `pilot()` test on synthetic pilot-phase lines. My smoke run of `pilot()` at
  `h1_cov = 0` returned `{'H123 n=2000': None, 'H123 n=8000': None, ...}`
  (`review4/pilot_smoke.py`).
- Correct step 4's sentence.

## Nits

1. **`COMMIT=unknown` passes the 7-character check.** `"unknown"` has 7 characters, and lines
   written outside a checkout record `"unknown"`. Require a hex prefix of at least 7 characters.
2. **A truncated last line breaks resume.** A lane killed mid-write leaves a partial JSON line.
   On resume, `json.loads` raises and the lane stops, and the brief says to stop and report.
   This is unlikely (one short write per draw). Fix it by dropping an unparsable *final* line
   on resume, or by saying in the brief to delete it.
3. **Carried from round 3 (N3, N4), not answered:** there is still no test that an oracle
   failing only its SE interval does not stop, and no test of `run`'s refusal to resume into
   another arm's file.
4. **Brief: "poll in the foreground with a sleep-and-check loop".** This is unchanged from round
   3. If the cloud runner blocks foreground `sleep` as this harness does, name the until-loop or
   Monitor pattern.
5. **A width of 6 is not only the natural plan.** A moving plan's fold whose step columns are
   all constant on its training rows drops them and has width 6. `check_ensembles` (`>= 6`)
   still checks it, but the reported candidate-weight median (`> 6`) leaves it out. This affects
   only a reported value, and it did not occur in the live check (5 + 10 fits).

## Probe files (`/tmp/claude-0/-home-user/d452d445-3a7d-5da2-852c-0a8c90c4c98c/scratchpad/review4/`)

- `h1h3.py`: the round-1 probe statistics.
- `sizing5.py` and `sizing5.log`: `size` and `predict` under various `old_gap` values, the
  Monte Carlo of the folded statistic, and the distribution of the lower bound.
- `pilot_smoke.py`: `pilot()` on synthetic pilot lines.
- `check_r4.out` and `check_r4.err`: the live `check H1 H3` at b87dbcd.
