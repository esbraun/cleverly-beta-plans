# X131 longitudinal underflow plan: review 2 (rev 2)

**Verdict: amend, then implement.**

Read: plans commit `c40b8126` (`rows/X131/plan-fix-underflow-longitudinal.md` rev 2, with its
"Remediation of review 1" table) and cleverly-tmle `origin/main` `628f41347`, in a throwaway
worktree (since removed). Scope: whether each review 1 finding is resolved, plus rev 2's new parts:
§4(f), W1b's 24 bins of 2^-46, W1c's 22-column residue construction and the W3 fallback. The
probes were run with `/home/user/cleverly-tmle/.venv/bin/python` against the worktree's `src`. My
own script is
`/tmp/claude-0/-home-user/bb385749-af2c-5981-9eb2-5fbb5f6f7e19/scratchpad/rev2/inf.py`.

Counts: **0 blocker, 2 major, 3 minor, 2 nit.**

Both majors are new, and each is a local fix. One concerns the infinite-hazard case of §4(f), the
other the W3 learner. Every review 1 finding is resolved, and two of them are where the majors sit.

## Review 1 findings

| finding | resolved | note |
| --- | --- | --- |
| Major 1, W1 | yes | I reran `probe3/pre.py` on main. 35 cells reach a minimum S of 1.1e-286 with main's error 0. 40 cells reach only subnormal. 42 cells first reach S == 0 at column 85, where main errs by 0.518. 44 cells give 0.692. Each witness asserts its preconditions and checks the frozen main copy. Minor 3 covers a gap between `pre.py` and the specified layout |
| Major 2, W1b | yes, and rev 2 corrects me | My 2^-50 was wrong: it is below `CERTAIN_EXIT = 2^-48`, so those bins would read as certain and the fix would keep main's 0. Rerun: 24 bins of 2^-46 have minimum f = 1.42e-14 > 2^-48, and S_bin first reaches 0 at bin 23. 23 bins do not reach 0. 23 bins of 2^-47 reach 0 at bin 22. The bins' reach is now B ≥ 18: (2^-48)^17 ≈ 1.6e-246 is above 1e-250, and 18 factors are below it |
| Major 3, W1c row 3 | yes | Rerun: 22 residues in [1.1e-16, 2.2e-16], all f > 0 and ≤ 2^-48. S < 1e-250 from the 16th scheduled column, and S reaches 0 by the end. Under M2a, 95 cells are deep, 86 differ from main in bytes, and the largest difference is 0.351. Under the fix, the first residue column is certain, so every later cell keeps today's expression and byte identity holds |
| Major 4, §4(f) | partly | The design is complete for a NaN treatment, censoring or continuation input. It fails for an infinite cumulative hazard: **major A** |
| Minor 1, `CERTAIN_EXIT` rationale | yes | §4(a) and §5 now hold only what is true |
| Minor 2, M2b | yes | |
| Minor 3, index spaces | yes | `sub` and `idx` are spelled out in §4(b)3 |
| Minor 4, W3 fallback | specified, but it cannot work as written: **major B** | |
| Minor 5, the share | yes | It is computed from `bases`, added to `to_dict`, excludes the bins, and the regeneration claim is dropped |
| Minor 6, replay | yes | |
| Minor 7, docs | yes | The "What is refused" table (`continuous-time-longitudinal.md:232-246`) exists and takes the new rows |
| Minor 8, mechanics | yes | See minor 2 below on E2's patch |
| Nits 1-4 | yes | M5, the mis-tiled stack, is a good addition |

## Majors

**A. §4(f) exempts the infinite-hazard case it claims to refuse (plan:189-192, 196-198, 210).**
`_jumps` is `np.diff` of the cumulative hazard (`longitudinal.py:1089-1095`). Where the cumulative
hazard turns infinite, the first jump is `inf`, and every later one is `inf − inf = NaN`.
`bound_jumps` leaves non-finite sums alone (`_chunked.py:1216-1218`). The visit exit
`(1 − Σd)·dV` adds `−inf · 0 = NaN` wherever dV = 0. So the initial exits hold NaN, the "NaN exit"
exemption fires, and the fit walks to a silent NaN exactly as today.

I measured this with `rev2/inf.py`. A cause hazard returns `inf` for t > 12 on `simulate_ct(300, 1)`,
cross-fitted with 2 folds. The initial exits held 1,477,262 NaN cells and 6,259 inf cells, and the fit
**returned** NaN ψ and NaN standard errors with no exception. The second §4(f) witness ("a second
witness with an infinite cumulative hazard") therefore cannot raise under the design as written. The
claim "That case also ends here" (plan:192) is false.

Fix: add the point engine's infinite-jump refusal (`engine.py:1608, 1633-1639`, where
`total >= 1.0` after the bound catches an infinite sum) to `_node_base`. Check it after
`bound_jumps` (`longitudinal.py:1164-1165`) for the deaths, and on the visit cumulative hazard,
because `dV >= 1` already clips an infinite visit jump to 1 or 1 − δ at `:1194-1198` and leaves only
its NaN tail. Raise a `DataError` in the point engine's words, before §4(f)'s NaN exemption is read.
§4(f) then covers only non-finite treatment, censoring and continuation inputs. An infinite censoring
hazard already reaches §4(f): `np.clip` maps `inf` to 1 and NaN stays NaN, so the slot weight is NaN
while the exits are finite. Move the infinite-hazard witness to the new refusal, and add a mutation
(delete it, and the witness returns NaN) and a row in "What is refused". Drop "or a cumulative hazard
is infinite" from the §4(f) message.

**B. W3's `CoxHazard` subclass is cloned away (plan:333-336).** `cox._clone`
(`cox.py:724-726`) rebuilds any `CoxHazard` instance as `CoxHazard(learner.terms, learner.penalty)`.
Both `select_hazard`'s `fitted` (`cox.py:782-785`) and the weight seam
(`_longitudinal_nuisance.py:396`) fit through it. A subclass's overridden `cumulative_hazard` never
runs.

I measured this too. A first version of `rev2/inf.py`, with a `CoxHazard` subclass returning `inf`,
fitted normally: finite estimates, 0 inf and 0 NaN exits. The same override in a
`sklearn.base.BaseEstimator` wrapper (`fit` builds an inner `CoxHazard`, and `cumulative_hazard`
modifies its output) took effect. W3's `survival_underflow_share > 0` assertion would fail loudly,
so nothing passes silently, but the witness cannot be built as specified. Fix: use a clonable
wrapper class, not a subclass, and say so in §7. State whatever `log_likelihood`/partial-likelihood
members selection needs; a one-member library ran without them here.

## Minors

1. **W3's exact reference cost (plan:342-343, 381-384).** `Fraction` Z over a whole node of
   `simulate_ct(300)` means about 300 rows × several hundred grid times × P targets. The products of
   53-bit fractions grow to thousands of bits, which can take minutes. That breaks the "about 10 s"
   estimate. Compare exactly only on the rows with a deep cell, plus one non-deep control row, and
   compare the rest against the frozen main copy by bytes.
2. **E2's patch (plan:373-376, 132-133).** Monkeypatching `L.SURVIVAL_UNDERFLOW` forces the deep
   path only if `underflow_cells` compares against the name `L` imports. If it calls
   `_targeting.deep_rows`, which reads `_targeting`'s own global, the patch does nothing and E2
   passes vacuously. Say "inline, against `L`'s imported constant", or have E2 assert that its
   `tail_ratio` sentinel *did* run.
3. **`pre.py`'s W1 layout differs from the specified W1 (plan:300-307).** `pre.py` checks E = 2,
   with no visit and P = 1. The specified W1 is E = 3 with visit exits, P = 3. The in-test
   preconditions make this safe. But M1c depends on nonzero visit exits at deep cells, so W1's
   precondition list should also assert that. If a bounded cell carries a visit exit,
   f = 1e-8·(1 − dV), so keep dV < 1 − 2^-48/1e-8 there, or the cell reads as certain.

## Nits

1. Plan:302 says "f = 1e-8" for the bounded cells. That holds only with no visit exit at those cells
   (see minor 3). Say which.
2. §4(f)'s witness is a NaN `treatment_learner` built by subclassing `LogisticRegression`.
   `sklearn.clone` keeps the subclass, so that witness is valid. Note this beside major B's
   contrasting case.

## What else was checked

* **§4(f).** The placement, the row count and the `nan_jump` parity hold. `initial.walks[k].state`,
  `.parts` and `.start` exist on `NodeWalk` (`L:475-507`). The NaN-treatment witness's mechanism
  holds: `np.maximum(NaN, δ)` is NaN, so the slot weight is NaN while `start` stays finite. The
  evidence (0 non-finite values from this engine in the committed rows; 254 in
  `secondary-rows.csv.gz`, all X70 `interval_refused`) is as stated.
* **W3's death construction.** A cumulative hazard that adds 30 per grid time gives combined jumps of
  30 or more. `bound_jumps` scales them to 1 − 1e-8, so f = 1e-8, which is non-certain. Rows following
  and at risk across 42 or more such grid times reach S = 0 by the arithmetic of major 1. On
  `simulate_ct(300)` the pooled grid holds dozens of times per day, so one segment spans enough
  times. The design works once the learner is a wrapper.
