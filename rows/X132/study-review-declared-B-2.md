# X132 Part B: repeat design review of the declared `inverse-weight-calibration-longitudinal` study

**Reviewed material:**
- cleverly-tmle `claude/project-thread-nzzhpp` head `c55a878680`. The fixes are in `18eb283718` and
  the re-sizing in `c55a878680`; I read `git diff d331d8cb1b c55a878680` (laws, study module,
  design test).
- Plans `claude/project-thread-nzzhpp` head `a2d2895b`: `declared-B.md` rev 2 (section 7 maps each
  finding to its fix), `probe-B/probe7/`, `probe-B/diag/`, and the updated `pilot.json`,
  `pilot_counts.py` and `sizing.py`.
- The first review is `study-review-declared-B.md`.

**Tests run:** `pytest -n 3 tests/unit/test_inverse_weight_calibration_longitudinal_design.py`,
27 passed.

**Scratch scripts** (in `/tmp/claude-0/review-B/`):
- `size2.py`: independent sizing.
- `lbc2.py`: an independent fine-grid check of the LBC oracle.
- `ct.py`: the columns `CurrentTerms` reads, aligned to the frame row by row.

I also re-read the probe 7 and diag outputs. Compute used: about 3 CPU-minutes.

## Verdict: run as is

Every finding of the first review is closed. The four fixes open no new problem that moves a
verdict. I recomputed the product without the study's sizing code and get the declared 0.9506.
The notes below are three minor points and five nits. Fix them in the declaration and docstrings
when convenient. None blocks the run, and none touches a gate, a law or a count.

## Verification of each fix

**Finding 1 (LBC): closed.**
- *Law.* `laws.simulate_clustered` adds `sd * z_c` to every treatment logit. Retention and `L` do
  not read `b`. So the unit's own earlier treatments are the only part of its history that informs
  `b`, and the declared factor `P(A_t = 1 | H_t)` is the Gauss-Hermite posterior average the code
  computes. The order is right: the score is formed before the node-`t` label updates the
  posterior. The weights are `hermegauss`, normalized, and scaled by `sd`.
- *Oracle, checked independently* (`lbc2.py`). I recomputed every unit's factor on 20,000 units by
  direct quadrature on a 4,001-point grid over `b`, using only the frame's `L` and `A` columns.
  The largest difference from the declared `g` is 2e-15, 5e-14 and 5e-13 at nodes 1, 2 and 3.
  The declared retention factor equals the law's exactly.
- *Cross terms present.* The design test asserts the cross terms exceed 0.5 of the diagonal (the
  declaration reports 1.29), against 0.005 on rev 1's law.
- *R-LBC.* `_Unclustered` gives each row its own cluster. In `_weight_calibration.member` the
  clustered variance is the null-form diagonal plus `sums.T @ sums - diag(own)`. With singleton
  clusters that term is exactly zero, while the chi-square reference and its rank rule stay the
  clustered ones. So R-LBC is precisely the shipped member minus the cross term, Part A's S3c.
- *Probe 7.* R-LBC reads 391/4,000 (0.098), against 199/4,000 (0.050) for the same member with the
  cross term, so the dependence is real and the term matters. S-LBC reads 0.043 family-wise and
  0.044 to 0.055 per member. B-LBC is re-read on the new law at 133/400.
- *Seeds.* `draw` now takes its sample from `simulate_clustered(n, seed)` alone; the separate
  `seed ^ 0x5EED` stream is gone.

**Finding 2 (competing): closed.**
- *Diagnosis* (`diag/`, 599 fits). On the true competing factor the competing members read 28, 33
  and 33 of 599 (0.047 to 0.055). On the full-history learner they read 24, 46 and 63. So the
  member has no defect, and the excess came from the overfitted out-of-fold score.
- *O-LB5c.* `competing_oracle` patches `_Scores.competing`, the only place the members read the
  factor: the per-node member reads `scores.competing(t)`, and `cumulative_rows` reads
  `reader.competing(t)`, both instances of `_Scores`. The patch is active around the first
  `nuisance_models()` call of the fit, so no unpatched reading can be cached.
- *O-LB5c cross-fits with 5 folds,* so `learned` is `None` and the competing member and the
  cumulative members are tested rather than omitted as in-sample.
- *Every gated O-LB5c member is exact:*
  - The treatment and censoring members read the declared factors.
  - The competing members read the law's `1 - competing_score(L_t, A_t)` on the retained rows at
    risk. Each label is Bernoulli on that fixed score given the history.
  - The redraw p-value counts ties against the finding.

  `exact_cell` correctly treats O-LB5c's per-node members as exact and its cumulative members and
  `__any` as not exact. Probe 7: competing members 0.048 to 0.054.
- *`CurrentTerms`* (`ct.py`). I captured the matrices the learner is fitted on and aligned them to
  the frame through `L1`. The competing designs are `[W, L1, A1]`, `[W, L1, L2, A1, A2]` and
  `[W, L1, L2, L3, A1, A2, A3]`, and the learner picks `L_t` and `A_t` at every node, which is the
  law's own model. Probe 7's F-LB5c competing members read 14, 17 and 9 of 400 at 0.05, and
  `__any` 3/400.

**Finding 3 (sizing): closed.**
- `conditioned_pass_probability` integrates the binomial pass probability against the Jeffreys
  density on `[0, 0.05]` (400-node Gauss-Legendre) and divides by the posterior mass below 0.05.
- I recomputed it with 20,000 equal-mass nodes of the conditioned posterior, using my own passing
  sets from the binomial dual of Clopper-Pearson. It agrees cell by cell to within 3e-10.
- The product over the 106 gated cells is **0.95058**.
- Largest log-terms: T-LB3 -0.0131, T-LB0 -0.0105, B-LB3 (R = 1,200) -0.0082, B-LB0 (1,600)
  -0.0061, D-IPSI (2,400) -0.0049.

**Finding 4 (learned bands): closed.** B-F-LB0 is a balance group on cross-fitted main-terms GLM
fits of LB0, with ceiling 0.075, its own stream and `exact_cell` false. Probe 7 reads 6/400 with a
median family of 64, which gives a pass probability above 0.9999 at R = 1,000.

**Findings 5 to 10: closed.**
- The tail reason is rewritten in 1.2 and in the `TAIL_CEILING` comment.
- D-IPSI is worded as the IPSI family's detection.
- The docs cite the clustered normal-band rate only.
- Readings count readable hits only (`counts`, with a design-test case).
- The shared probe seeds are noted in section 5.
- B-LBC passes `balance_seed`.

## Findings

### 1. Minor: S-LB5c`__any` is read at a family of 29, of which only the 14 members are tested

*Location:* `read_oracle` on O-LB5c; declaration section 2.

Because O-LB5c cross-fits, its fit carries calibration slopes for its learned nuisances. Probe 7
records `family = 29` on all 2,000 keys. `__any` counts member findings only, at `0.05/29`. The
pure oracle groups, by contrast, read at `0.05/11` over their members alone. So S-LB5c`__any`
(probe 41/2,000, 0.021) is the members' share of the shipped rule on a cross-fitted fit, not the
same claim as S-LB0`__any`. That is valid, and it is gated conservatively. The competing claim
rests on the exact per-member cells, which are unaffected.

*Fix:* say this in the group table and the docs. No change to the gate.

### 2. Minor: B-LB3 at 1,200 and B-LB0 at 1,600 meet the rule with a margin of 0.0006

The conditioned rule gives 0.9918 and 0.9939. The cells meet the rule, and the independence
product is conservative for cells within one group, which are positively correlated. But exactness
alone bounds the rate only at 0.05. If the rate sits at that bound, the passes are 0.869 and 0.959:
B-LB3 at 1,200 relies on the pilot's 18/500 more than the review's suggested 2,000 did (0.988 at
the limit).

This is within the declared rule. Part A kept a 0.002 margin by choice. I would raise B-LB3 to
1,600 or 2,000 if the 11 to 22 CPU-hours are available. It is not required.

### 3. Minor: one O-LB5c member's pilot count is high for an exact member

S-LB5c`__treatment_3_arm_0_never` read 126/2,000 (0.063). `P(Bin(2000, 0.05) ≥ 126)` is 0.006.
There are about 70 exact per-member pilot counts in `PILOT`, so one count at this level is about
what chance gives (expected 0.4). The member reads a declared factor through the same code as
S-LB0's members, which sit at 0.049 to 0.052 on 10,000 keys. I read it as chance.

*Fix:* none before the run. If the declared S-LB5c cell reads high, check node 3's never-arm rows
under 5-fold cross-fitting first.

### 4. Nit: the LBC design test checks calibration only within strata of the earlier treatment count

An error in the posterior update that depends on `L` would average out within those strata. My
grid check covers it (agreement to 5e-13). A cheap, stronger test would compare the factor
against direct quadrature on a few thousand units, as `lbc2.py` does.

### 5. Nit: gates.csv divides a reading's hits by every fit, readable or not

`counts` now counts only readable hits, but `gate_verdicts` and `row_verdicts` report
`rate = k / R` with `R` including unreadable fits. The unreadable count can be recovered (the
published `estimate` is -1), but it is not printed. Add a `readable` column for readings.

### 6. Nit: the declaration's header is stale

It still says "26 pass" (now 27), "four probes" (now probes 2 and 4 to 7 plus diag), and
"(LB5c added)". The O-LB5c row in section 3 says "at 1,701", but `PILOT` uses the full 2,000 from
probe 7's two files.

### 7. Nit: the diag stream is not in `PROBE_STREAMS`

`x132-diag-competing` drew under the declared seed with group label `F-LB5c`. It is distinct from
every declared stream, but the design test's stream-name check does not include it. Add it.

### 8. Nit: O-LB5c and F-LB5c can lose fits to outcome-GLM separation

The diag lost 1 of 600 fits. At 3,600 keys about 6 losses are expected. The accounting counts
them against the ceilings, which costs nothing at these margins, and the rate is far below the
0.01 failure bound. Nothing to change.

## Checked and sound (unchanged from the first review unless noted)

- The laws, controls, columns, seeds and shards of the first review stand.
- The new groups have their own streams (`x132b-O-LB5c`, `x132b-B-F-LB0`).
- The design test's distinct-seed check covers them, and it passes.
- `PROBE_STREAMS` adds `x132-p0b5-probe`.
- `pilot_counts.py` takes O-LBC from probe 7 only, so rev 1's probes 5 and 6 on the old law are
  dropped, and reads probe 7 records with the same unfavourable-side convention as the declared
  `counts`.
- The new readings (R-LBC`__nocross`, the three F-LB5c competing members) have records written by
  their groups, and the column test allows exactly them.
- Over-time bands: nothing changed in `src/` since `b93b192e16`. No over-time call prints a band
  from the normal reference, and the learned-score randomization bands now have their cell
  (B-F-LB0).
- The budget is 106 CPU-hours at smoke timings, which run about 1.5 times slow under contention:
  about 70 to 105 CPU-hours on four runners.
