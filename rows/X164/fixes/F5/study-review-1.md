# X164-F5 `cumulative-bound-rate`: study design review (pre-run)

Reviewed: worktree `/tmp/x164/f5impl`, branch `claude/x164-f5` at `103254cb`. I read the law module, the
study, properties, pilot, `tests/canonical/cumulative_bound_rate/`, the design tests (15/15 pass, 21 s),
the dry run `/tmp/x164/f5study-scratch/f5_dry_run.py` with its timing `keys0.jsonl`, the brief
`/tmp/x164/f5study-brief.md`, plan section 4 with plan-review-1, and `guide/studies.md`. My own probes
were small: true-g regime tables under both laws at n = 2k/8k/32k/128k, 300-draw T1 frequencies, and a
handful of LTMLE fits at C1, C2 and C4 to read the status, vrs and identity. I also re-read the A1/q05
artifacts at 32k (`/tmp/x164/q05/n32000`, R=800). The probe scripts are in `/tmp/x164/review-f5study-*.py`.
I committed nothing and ran no full suite.

Verdict: **rework**. One blocker: a correct method fails the absolute bias line at C1 with
probability >= 0.8. Several major findings leave gates vacuous or unable to tell the arms apart. The
design is sound in structure: laws, truths, pairing, seeds, sharding and cost all hold. Every fix
below is local and cheap.

---

## Blocker

### B1. The absolute bias line in C1 (and probably C2) fails a correct method
The gate is `|b| + 1.645/sqrt(R) <= 0.10` on the scaled bias at R=2000, which means `|b_obs| <= 0.063`.
The q05 in-sample data at 32k, R=800, give the unbounded reference (which equals `ref` here):

| reading | coverage | SE ratio | bias |
| --- | --- | --- | --- |
| LTMLE never | 0.9525 | 1.016 | -0.076 |
| LTMLE contrast | 0.9487 | 1.006 | +0.092 |

SDR matches. The bias MCSE at R=800 is about 0.035. Under the default bound the bias is 0.086 to 0.10;
under 5-fold `ref` it is about 0.105. At 32k auto is close to ref (b_n = 0.00269, almost no clipping), so
the true bias is about 0.08. That gives P(pass) of about 0.22 per bias check and P(C1 fails) >= 0.8.
The plan's joint-pass figure of 0.93-0.97 assumed a true bias of 0, and the reference fit contradicts
that. C2 at 128k has no prior run, so its bias is unknown.

This is finite-sample TMLE bias at the truth of the unclipped estimator, not something the rate causes,
so an absolute line tests the wrong thing.

**Fix.**
- Drop the absolute bias line.
- Gate bias relative to ref, paired: `b_auto - b_ref >= -max(m*MCSE_pair, eta)` in |b|, in C1 and also
  in C2, where the relative-vs-ref lines are now diagnostic. Report absolute bias.
- Keep the absolute coverage and SE lines. Under ref truth they fail with probability about 0.003 per
  check (0.9487 vs 0.935 at R=2000).
- Recompute and record the joint pass probability using the q05 reference readings as truth, not zero
  bias.
- Widening the line instead is not a fix: at 0.15 a check still fails with probability about 7%, and
  nothing would justify 0.15.

## Major

### M1. The identity assertion is vacuous
Identity "applies" only if min_g >= 0.01 over all scored nodes of both regimens at horizon 5. Under
law5 about 5-6% of the never followers have true g < 0.01 at every n; under law5_nv about 30%. In the
probe fits at C4 and C1, never@5 min_g is 0.0016-0.006, so identity applies almost never. The gate
passes with replicates = 0. Where per-fit applicability holds (never t <= 3, always t <= 4 or 5), auto
equals old exactly.

**Fix.**
- Evaluate identity per (regimen, horizon) fit, from `result.fits` and the `ey_regimen[reg @ t=k]`
  estimates, not per replicate at horizon 5.
- Declare a minimum count of applicable fits per group, for example >= 100.
- Make a gate with zero applicable fits red, or at least flag it as vacuous.
- Add a deliberate-mutation control (CLAUDE.md, "Scientific changes"): perturb the auto bound on a
  probe fit and show that the identity check fails.

### M2. T2 fires at C1, and the C1/C2 calibration readings needed to judge it are missing
Under auto at 32k, variance_rel_sd straddles 0.125 (0.09-0.16 in the probes). T2 took 2 of 2 fits in
one seed set and 2 of 8 in another. At C4 (8k) T2 took 5 of 6. At C2 (128k), vrs was about 0.06-0.07
and T2 never fired.

C1 and C2 are where plug-in coverage is nominal, which is where over-withholding would show, yet the
calibration readings (coverage by Kish flag, shown share) exist only for C4-C7.

**Fix.**
- Add the calibration readings to C1 and C2.
- Declare an expected shown share at C1, so a high withheld share is a reading the docs must explain,
  not a surprise.
- Limit the docs claim to what the readings show. If C1 withholds a material share while plug-in
  coverage is nominal, the docs must say T2 is conservative at that size.

### M3. The near-violation floor (C6/C7) reduces to "T1 fires" and cannot tell auto from old
True-g regime for the never followers:

| law, n | share < b_n | share < 0.01 | P(T1 under auto) |
| --- | --- | --- | --- |
| law5_nv, 8k | 0.19 | 0.31 | 1.00 |
| law5_nv, 32k | 0.079 | 0.29 | 0.937 (median share 0.078, q05 0.048) |
| law5_nv, 128k | 0.027 | 0.29 | 0 |
| law5, 2k | 0.047 | 0.047 | 0.35 |
| law5, 8k | 0.015 | 0.061 | 0 (old 0.70) |
| law5, 32k | 0.001 | 0.056 | 0 (old 0.65) |

law5_nv therefore does bind at both bounds in C6 and C7, which answers the regime question: yes,
binding. But T1 withholds almost every auto and old fit there. The coverage branch of the floor gate
has about 0 shown fits, so the gate is "withheld >= 90%", which both arms pass. At C7, auto's withheld
share of about 0.94 sits close to the 0.90 line. The estimated g (logistic learner) puts mass differently
from the true g, so the realized share can land on either side.

**Fix.**
- `pilot_c7` reports the auto withheld share, with a declared warning band of [0.85, 0.95]. Below
  0.85, the study is rewritten before the main run.
- Report the plug-in coverage and SE ratio of all three arms at C6 and C7 as readings, shown or not.
- The docs credit the rate with nothing at C6/C7. The claim is only "the status withholds under near
  violation".
- Optional: a law between law5 and law5_nv where auto binds but T1 does not fire (share < b_n of about
  1-4%) would make the floor test the rate itself. Add it only if the claim needs it.

### M4. No declared control verdicts
The old arm is expected to fail. From A1:
- At 32k in-sample: never coverage 0.921, SE ratio 0.892; contrast 0.926 / 0.904.
- At 8k: never 0.897 / 0.850; contrast 0.912 / 0.886.

Nothing asserts that old fails, or that ref passes. Without those assertions a reader cannot tell
whether the design can show the failure the fix addresses.

**Fix.** Add control gates:
- C1 old must fail the SE-ratio line (expected about 0.89 against 0.955).
- C1 ref must pass coverage and SE.
- C4 old at 8k should fail too.

If a control does not behave as declared, the run reports that and the study is not used for the claim.

### M5. The C4 shown-coverage gate (0.925) is unpiloted, and the contrast could sit on the line
The contrast is shown about 99% of the time (Kish flag about 1% in A1). Old's contrast coverage at 8k
in-sample was 0.912, and auto's is unknown. A value near 0.925 makes the gate a coin flip.

**Fix.** Add a cheap pilot stage `pilot_c4`: C4 law, 8k, auto and ref, LTMLE in-sample, R=400. It costs
about 0.1-0.3 core-h. Declare a stop below 0.935 point coverage on the contrast, or else move the line
before the main run.

### M6. Brief: the CKPT chain can report success without committing
CKPT tars live checkpoint folders. GNU tar exits 1 on "file changed as we read it", the `&&` chain then
skips the commit, and the trailing `; git push` returns 0, so `wait_run.py` sees success. The
`git pull --rebase 2>/dev/null` failure is masked too.

**Fix.**
- Use `tar --warning=no-file-changed ...; [ $? -le 1 ]`, or copy to a staging folder first.
- Chain the push with `&&`.
- Drop `2>/dev/null` on the pull, so a failed checkpoint fails the command.

### M7. The dry run's "unmoved" rule is not sound as the sole basis
The rule is `failed_keys == 0` and no mechanism below 0.0125 and `status_moved == 0`, over 5
replicates. Three problems:
- Five replicates cannot bound min_g over the full R.
- `d_est` and `d_se` are reported but are not part of the verdict.
- A study whose fits take a non-`RegimenFit` path has zero mechanisms and reads "unmoved" vacuously.

**Fix.**
- Make `|d_est|, |d_se| <= replay tolerance` against main (not against the committed artifact) part
  of the verdict.
- Add a distinct "no mechanism observed" verdict that needs a stated reason.
- Where the observed min_g is borderline (0.0125-0.03), refit about 50 replicates, or extrapolate
  the per-key minimum.

Exact identity per key needs only min_g >= 0.01; the 1.25 margin covers only unseen replicates.
Adding `learned-regimen-ltmle-three-node-adaptive` (deviation 9) is fine; the slug is registered.

## Minor

### m1. Deviation (1), custom `sample_seed`: acceptable
Pairing is stronger than the plan's: every arm is fitted on one frame with one fit seed, and the
in-sample and cf groups share draws. Two caveats:
- The uniqueness test covers only index `range(3)`. Extend it to every declared, pilot and smoke key
  (about 16k seeds, cheap). Optionally assert that `SEED` differs from the other registry seeds; no
  cross-study test exists, and 2026164505/6 appear nowhere else.
- `fit_seed` is 32-bit, so a birthday collision across about 16k keys is about 3% likely. That is
  harmless, but a comment should note it.

### m2. Deviation (2), in-sample-only gating: defensible for absolute lines
The cf data exist, so gating the C4 cf relative-vs-old lines and the C6/C7 cf floor costs nothing
extra. Separately, FAILURE_BOUND = 0 makes one lost cf/SDR fit turn its cell red. `pilot_c7` (and a
C6 slice) should run cf and SDR feasibility at R of about 50.

### m3. Deviation (3), the literal pilot multiplier rule: conservative and brittle
The R=400 MCSE_pair overstates the main-run MCSE by sqrt(5) at R=2000 and by sqrt(7.5) at R=3000. It
measures auto vs ref at 32k but is applied to C4 auto vs old. A mismatch forces exit 3 and a recommit
cycle.

**Fix.** Scale by sqrt(400/R_main) per cell, or set m deterministically at read time from the main
run's own MCSE_pair, under a pre-declared rule.

### m4. Pilot stop rules: no false stops, but they miss the real risk
- Rule 1 (auto - ref SE-ratio difference): the false-stop rate is about 0, and power is 0.991 at a
  difference of -0.10. It mostly guards against resolver bugs.
- Rule 2 (ref SE ratio below 0.97): P(stop | 1.016) is about 0.002.

Neither rule reads bias (B1) or C4 coverage (M5). Add both readings. The pilot also does not stop on
`failed_keys`; it should, given FAILURE_BOUND = 0.

### m5. Trigger reconstruction labels inherited statuses "unexplained"
A contrast that takes a withheld status from a never level through `precedent_status` reads
"unexplained". This was seen at C4. Add an "inherited" trigger, and assert that true "unexplained"
counts 0.

### m6. Deviation (4), no clean-tree guard in the pilot
`_commit()` records head and clean but does not enforce them. The brief must check
`pilot-run.json` for `clean == true` and `head == <PUSHED_HEAD>` before accepting the decision. It must
also give shard runners the exact command, for example
`git show origin/<ckpt-branch>:runs/.../pilot-run.json | python -c ...`, in place of "check
pilot-run.json".

### m7. Deviation (8), checkpoint branch name
`guide/studies.md` lines 58-61 and 140-141 require checkpoints on `<run branch>-ckpt`, pushed from a
second worktree. The brief uses `claude/x164-f5-runs` for both results and checkpoints. Rename it to
`claude/x164-f5-ckpt`, or `claude/x164-f5-runs-ckpt` if `-runs` is the run branch. The second-worktree
part already complies.

### m8. Deviation (10), cost: 65 core-h is credible
The measured per-key timing gives 63 core-h. It rests on one key per group, run unloaded, and the plan
assumed about 5 s per 32k fit against the measured 1.4 s. Expect a 1.2-1.5x slowdown under 4 parallel
jobs.

**Fix.** The brief compares the pilot's `seconds_per_fit` with the dry-run figure and reports before
the shards if the ratio exceeds 1.5. The 50% overrun line already exists. Adding the cf groups matches
the plan, whose C7 cost of 30 s already implies 5-fold.

### m9. Brief consistency
- "Section D" labels both the dry run and the merge, and the dry run is otherwise unlabeled.
- The dry-run commands are shown in the foreground, which contradicts the later nohup/done-file rule.
  Wrap them the same way.
- `cp f5_dry_run.py` has no source path. Give
  `/tmp/x164/f5study-scratch/f5_dry_run.py` or its committed location.
- `$PY` is defined only in section 0. Repeat it in each section, or define it in a sourced env file
  that a resumed runner recreates.

The brief already covers the commit pin, the shards, OMP/BLAS set to 1, `nproc --all`, the `wait_run.py`
call with timeout 3300000 and the `--max-minutes 9` fallback, "never end your turn", resume after
restart, one report at finish or failure, the `Scratch:` line, and the prohibitions.

---

## What holds
- The laws and truths are correct. They use 120-node Gauss-Hermite quadrature; the recursion is valid
  because Y_t given W is Markov in Y_{t-1}; retention is included.
- The metric linearizations are correct.
- The ladder (2k/8k/32k/128k) spans the cap, binding and unbinding regimes under law5. b_n is
  0.01 / 0.00622 / 0.00269 / 0.00119.
- MCSE arithmetic for coverage and SE: per-check failure under the reference truth is about 0.003.
- Shards are contiguous replicate blocks, the payloads are group-major, and the tier entry is present
  (`tests/tiers.py:95`).
- Pairing across arms is exact.

## Required before run (summary)
1. B1: replace the absolute bias line with a relative-vs-ref line, gate C2 vs ref, and recompute the
   joint pass under the reference truth.
2. M1: per-fit identity with a minimum applicable count and a mutation control.
3. M2: calibration readings at C1/C2 and a declared expected shown share.
4. M3: a C7 withheld-share warning band in the pilot, all-arm plug-in readings, and a narrowed docs
   claim.
5. M4: control verdicts (old fails at C1/C4, ref passes at C1).
6. M5: the `pilot_c4` stage.
7. M6, m6, m7, m9: brief fixes (CKPT exit codes, pilot head/clean check, `-ckpt` branch, labels and
   paths).
8. M7: dry-run verdict that includes d_est/d_se vs main and a no-mechanism state.
