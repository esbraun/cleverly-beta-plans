# X106 G2 acceptance packet

Owner: thread "Bound refuter memory and add refit preview". Plan: `comparison-plan.md` rev 4.
Candidate: cleverly-tmle `claude/x106-part-g2` at `84e6ab217` (the review fixes; the later
commits on the branch merge G1 and main and format only). Baseline: G1's candidate `40d276caa`.
Container: 4 cores, one process per arm, threads pinned to 1, arms in seeded random order per
pair. Harness and records: `evidence/2026-11-20/`.

## Plasmode refusal split (mode E)

100k, G5's longitudinal pilot fixture (`test_longitudinal_generated_outcomes._panel`/`_fit`,
static `always` and `never`), `plasmode` with `n_replicates=10`, refute stage, unprofiled.

| cell | pairs | baseline (s) | candidate (s) | speed-up | 95% interval | rule | result |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| pilot, direct | 5 | 37.4 to 38.6 | 20.7 to 22.6 | 1.760 | 1.650 to 1.877 | sets n = 7 | — |
| **counted, direct** (ids 100–106) | 7 | 38.2 to 40.2 | 21.4 to 23.3 | **1.733** | **1.689** to 1.778 | lower bound ≥ 1.4 | **PASS** |
| facade (`result.diagnostics.refute`), descriptive | 3 | 55.3 to 57.3 | 20.9 to 22.3 | 2.597 | 2.502 to 2.695 | none | — |
| 10k nonregression | 5 | 3.3 to 4.1 | 2.0 to 2.6 | 1.656 | 1.418 to 1.934 | not slower | PASS |

Every pair printed bitwise-identical refutation values on both arms. The projection was 1.76 (two
builds to one) and the facade three builds to one.

## Preview cost (descriptive bound)

The preview of a default `refute()` at 100k on the same fixture, then that `refute()`, in one
process (`prev.jsonl`): 0.176, 0.234 and 0.193 s against 29.6, 30.8 and 30.8 s, so 0.59%, 0.76% and
0.63%, inside the declared 2%. Each preview counted 60 refits, the number the call ran.

## Witnesses

`tests/unit/test_planned_refits.py`: 193 passed.
- W1 counting, adapters: point, point in sample (generated outcomes), learned rule (blip), longitudinal (including `future_treatment`), longitudinal generated (Gaussian panel), structural, continuous survival with a bootstrap. Tests: placebo, noise with and without seed spread, subset, negative control (plain and pre-treatment), bootstrap stability, bootstrap measurement error, the three generated outcomes, future treatment.
- W1 nonzero witnesses: a bootstrap of a four-unit arm runs fewer fits than the nominal row. The survival noise row equals the realized fits exactly, which fails if the unit kept the bootstrap.
- W2: the class-wide counter sees no fit, except the two least-squares fits of the control residual check, which are counted as preparation.
- W3: explicit refusals, every capability-sweep kind (default request and each test alone), and the banded replay with its mutation control.
- W4 seed spread. W6 no cache crossing. W7 variable importance. W8 shared preflight.
- W9: the replay copy, with a mutation that prices `result.estimator`, and the longitudinal plasmode preview, which builds no law and whose preparation equals the law's fits.
- W5 is in `test_planned_fits_refit.py`.

Related suites pass: planned-fit refit, cache budget, summary contract and setup summaries (3,868),
plus documentation API, summary coverage, variable importance, draw replay, plasmode, structural
and survival refutation (683). `ruff`, `mypy`, `python -m tests.prose` (ledger unchanged) and
`nox -s docs` pass.

## Deviations

1. The pre-treatment negative control and `future_treatment` checks fit two least-squares
   regressions in the shared preflight. The preview makes them too and counts them as
   preparation, so "fits nothing" holds for every learner and for every other request.
2. W1's constant-fold witness is a bootstrap case. A permuted treatment never left a fold with
   one class on stratified folds.
3. W3 reads refute's refusal with a sentinel after the shared preflight across every sweep kind
   and a list of explicit refusals, not every refusal in `test_refutation_gate.py`. The banded
   case runs refute whole.
4. The structural subset-after-placebo witness is not added. No small structural panel gave a
   draw-dependent subset refusal before a GLM separation refusal. The limit stays declared in the
   record's note and in the docs.

Implementation review: `implementation-review.md` (READY AFTER FIXES; resolution appended).
