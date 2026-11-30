# X130 plan review 18 (rev 20)

**Verdict: implement.** No blockers or majors. There is 1 minor and 1 nit, and both are wording
fixes that can go in with the implementation. Rev 20 resolves all three review 17 findings. The
new pooled slope rule is well posed. A correct tool passes it with near certainty, a sign-flipped
tool fails it with near certainty, and the negated-tool mutation therefore fails as required.
Drawing the study code's shares by `_TrainingShare`'s scheme is feasible with the current code and
needs no refactor. Nothing has been loosened. The two owner decisions (P-mis level `L`; drift as a
reading or a flag) are posed as before and need no change.

I read rev 20 on plans `origin/main` (`3dcfbe08`), diffed it against rev 19 (`33840322`), and read
review 17 with its remediation table and the `progress.md` change. I read `_TrainingShare`
(`src/cleverly/learners/_training_share.py`), `_shared_estimator` and `_drift_check`
(`src/cleverly/validation/_learner_assessment.py`) on cleverly-tmle
`claude/project-thread-2q1eja` (`274c4436`). Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 0 majors, 1 minor, 1 nit.**

## Review 17 findings: status

| finding | rev 20 | status |
| --- | --- | --- |
| M1 mean-paired-difference rule blind to a sign flip, 23% false alarm | replaced by one pooled least-squares slope test (tool `Delta(1/2)` on study-code `Delta(1/2)`, 400 tuning data sets, 95% interval above 0), read first whether or not P-slow qualifies; negated-tool mutation must fail; study shares drawn by `_TrainingShare`'s scheme at 20 draws | resolved (checks below; m1 on the scheme's wording) |
| m1 budget omits study-code refits | new row: 400 x 20 = 8,000 refits, about 1 CPU-h | resolved |
| N1 unconditional fallback clause | "P-mis's blind spot and, while drift ships as a flag, P-ok's ceiling" | resolved |

## Checks that hold

- **The slope rule is well posed and has power against a sign defect.** Each data set's two
  readings estimate the same conditional quantity, `E[psi(1/2) | data] - psi(1)` in SE units. So,
  for a correct tool, the slope is the attenuation factor `var(D) / (var(D) + noise)`, which is
  about 1. For a sign-flipped tool it is minus that factor. Neither depends on the mean `Delta`,
  which was review 17's point. I simulated 5,000 replications with 200 P-slow data sets
  (`Delta_D ~ N(0.04, 0.41)`) and 200 P-ok data sets (`N(0, 0.15)`), each reading with noise of
  SD 0.05, using the OLS slope and a t interval:
  - Correct tool: mean slope 0.975, and the interval fails to clear 0 in 0 of 5,000 replications.
  - Sign-flipped tool: mean slope -0.975, and the rule fails in 5,000 of 5,000.
  - Stress cases for a correct tool: with P-slow's spread cut to P-ok's 0.15 and noise tripled to
    0.15, the false-alarm rate is 0 (slope 0.50). With both spreads at 0.05 and noise at 0.10, it
    is 0.006.

  The family-wise issue is gone because the plan now uses one test, not five. The rule's
  false-alarm rate for a correct tool is far below its nominal 5%, which meets review 17's "5% or
  less".
- **The noise figure is honest.** The tool stops at a half-width of 0.05 SE
  (`DRIFT_TARGET_WIDTH`) or at 40 draws per share. At 20 draws the study code's reading is of
  comparable precision. In either case the spreads, 0.41 and 0.15, dominate the noise, as the plan
  says.
- **The mutation control is the right one and fails as required.** Negating the tool's `Delta`
  is exactly the flip simulated above. Test 14 still pins the sign and size on an exact law, and
  the plan correctly calls the study rule the in-situ backstop.
- **No loosening.** Review 17's fix suggested pooling five sets. Rev 20 pools the two tuning sets
  (400 data sets) and drops the cell's 450. On the cell's sets the old rule had no power against a
  flip (the mean `Delta` is near zero on P-ok and P-mis), and the slope rule on 400 sets already
  has power near 1. So no check that could have caught a defect has been removed. The plan
  dropped the mean-paired-difference rule, as review 17 allowed when the scheme is unpinned. It
  was not kept as a weaker gate. The floors, levels, `L = 0.8` pending Eric, and the P-slow entry
  conditions are unchanged.
- **Budget.** 8,000 refits at the rate the cell 3 row above already implies (68,000 for about
  10 CPU-h, so about 0.53 s per fit) gives about 1.2 CPU-h, which matches "about 1". This covers
  entry (ii)'s study-code `Delta` on P-slow's tuning set as well.
- **`progress.md`** records rev 20 accurately.

## Findings

### m1 (minor). The share-scheme sentence contradicts itself and omits one part of the scheme

Location: section 5, the P-slow paragraph before True status. It says the study code trains "on a
half share in study code, not through `_TrainingShare`, drawing each share by the same scheme as
`_TrainingShare` (its stratification, per-fold draws and share-size rounding, called as a function
with the study's own seeds)".

1. **"Called as a function" has no referent.** The scheme lives in a private method,
   `_TrainingShare._rows(y, groups)`. No module-level function exists, and the plan lists no
   change to `_training_share.py`. Calling it means constructing a `_TrainingShare`, which
   contradicts "not through `_TrainingShare`". It is feasible as it stands:
   `_TrainingShare(learner, share=0.5, seed=s, classification=...)._rows(y, None)` returns the kept
   rows and reads `self.learner` only when `classification` is `None`. Alternatively, the study
   code could reimplement the method's eleven lines. The plan should say which one it means.
2. **The listed scheme leaves out the seed coupling.** In the tool, `_shared_estimator` passes one
   `seed` to every role's wrapper, including CTMLE candidates, and `_rows` reseeds
   `default_rng(seed)` on each `fit` call. Within one share refit, the outcome and treatment draws
   on a fold therefore come from the same seed rather than independent ones. "The same scheme"
   lists stratification, per-fold draws and rounding, but not this.

Neither point affects the slope rule, which needs only that both readings track the same
between-data-set signal. They would matter only if someone later read the two mean `Delta`s
against each other as equal. Fix: replace the parenthetical with "drawing each share's rows with
`_TrainingShare._rows` (one seed per share refit, shared by every role, as `_shared_estimator`
does), while fitting the learners in study code". Then drop "not through `_TrainingShare`", or
narrow it to "the learners are not wrapped in `_TrainingShare`".

### N1 (nit). Which P-slow tuning set the slope rule reads

"Each retune of P-slow reruns its direct simulation and its tuning set", so several P-slow tuning
sets can exist. The slope rule's "400 data sets of the P-slow and P-ok tuning sets" does not say
which one it reads, and neither does entry (ii). The budget (400 x 20) implies one. Add "at the
final `b`" (or "at the last `b` tried, if none qualifies"). Cell 3's numbered rules (section 5,
item 3) could also point to the slope rule in True status, so that the declaration encodes it
together with the cell's other rules.

## Owner questions

Both questions are unchanged and correctly posed. Neither needs a change for implementation to
start. The declaration carries `L = 0.8` and the code keeps the flag until Eric answers.

## Commands

```
cd /home/user/cleverly-beta-plans
git fetch -q origin main
git diff 33840322 3dcfbe08 -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
sed -n 385,445p src/cleverly/validation/_learner_assessment.py   # _shared_estimator: one seed, all roles
cat src/cleverly/learners/_training_share.py                     # _rows: strata, groups, ceil rounding
.venv/bin/python -c "..."   # 5,000-rep OLS slope simulation: 200 x N(0.04,0.41) + 200 x N(0,0.15),
                            # noise SD 0.05: correct tool fails 0/5000, flipped tool fails 5000/5000
```

## Remediation (rev 21)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| m1 | adopted | 5, pipelines | The study code calls `_TrainingShare(...)._rows(y, None)` with its own seeds, one seed per refit shared across roles as `_shared_estimator` does. |
| N1 | adopted | 5, True status | The slope rule reads the P-slow tuning set at the final `b`. |
