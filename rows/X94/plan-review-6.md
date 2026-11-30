# X94 plan review 6 (rev 3.1: review-5 fixes, no learner-specific labels, kept branches)

**Verdict: revise and re-review.** The re-review can be narrow: the X gates of section 5.3 (M1)
and the four policy sentences of M2. No blocker remains. Review 5's B2 is fixed in fact, not only
in the text: both kept branches are on the remote. PR A, A′ and B can proceed once M2's sentences
are fixed, because PR A writes the docs that M2 governs. No study gates any of them, and M1
touches only PR C's declaration.

Plan read: `rows/X94/plan.md` rev 3.1 at plans `claude/project-thread-uaoq5d` @ de332ca2. This is
not on plans `main`, and no plans PR is open for it (m1). Also read: `plan-review-5.md` and its
remediation table, `progress.md`, `README.md`, `guide/process.md`, `guide/studies.md`,
`guide/decisions.md`, and `rows/X129/assessment.md` on `origin/main` (:133-135). The policy is
Eric's restatement of 2026-11-30, quoted in section 0.

Code read, all committed code:

- cleverly-tmle `origin/main` (bee56c35e) `src/cleverly/longitudinal/sequential.py`:
  `_pseudo_outcome` (:4540), `constant_nodes` and `boundary_cells` (:4557-4624), the estimate
  (:4765), `StitchedInitial` (:5215-5251; `initial` is "Filled with 0.5 off the node's at-risk
  rows"), `_fit_regimen_crossfit` (:5748), `_pooled_targeting` (:5877-6015) and
  `pooled_node_inputs` (:6116-6187). Also `longitudinal/data.py:3081-3117` (`at_risk`,
  `following`) and `validation/longitudinal.py:903-910` and `:1480-1560`.
- The same functions at the base 305c37ce3, to check the plan's `file:line` citations (`:4519`,
  `:4563`, `:4600`, `:5961`, `:6056`, `constant_target` :4698). All are correct.
- `0e49aed29:tests/canonical/replay_committed.py`, and `70ab4d766:src/cleverly/learners/torch/hazard.py:221-241`.
- `git ls-remote origin 'refs/heads/claude/x94*'` and `git merge-base --is-ancestor` in
  `/home/user/x94`.

I simulated the S-c law of section 5.3 in a throwaway numpy script, which is not committed. The
script runs an in-sample sequential-regression LTMLE with the pooled targeting as `sequential.py`
writes it: the offset is `initial[t]`, the outcome is `_pseudo_outcome` of the targeted carried
value, the loss weight is the inverse cumulative mechanism on `following(t)`, and the value is
carried on `at_risk(t)`. It uses a parametric stub for the initials, and arms K, M, X1′ and X2′
at n = 2,000 over 400 draws, with the truths taken from 4·10^5 to 10^6 units. It took about one
CPU-minute. The results are cited below.

Severity scale as in reviews 1 to 5: **B** blocker, **M** major (fix in the plan before the PR
that owns it is written), **m** minor (fix in the owning PR), **N** nit.

Counts: 0 blockers, 2 majors, 7 minors, 3 nits.

## Summary against the questions asked

1. **Section 5.3, the S-c design.** Arm M, X1′, X2′, X0, the X − M gate, coverage, the `k = 3`
   cells, sizing and cost are all in the plan. Both X′ mutations reach the estimate. In the code
   path, `initial[t]` on the at-risk non-followers is carried into node `t − 1`'s pseudo-outcome
   (`:6012`, `:6180`). At node 1 it enters the estimate directly, because `psi` averages
   `retained[0].value` over every row (`:4765`). In the simulation, the paired shift X − M is 80
   to 440 times its Monte Carlo SE at R = 3,200 on every target, so the power is about 1. The
   gate's power is sound. Its limit and its coverage-target rule, however, are computed from a
   stub that has no value for what X1′ and X2′ read (M1). The gate must also be two-sided (m4),
   and X2′ is undefined at the horizon node (m3). The claim that K is blind to outcome-side seam
   errors, which review 5 made and rev 3.1 copied, is false for exactly these mutations (m2).
   The truths, positivity (M's included), `k = 3`, sizing and cost check out.
2. **Sections 5.0, 5.1, 5.2 and 8.** B2 is done. `claude/x94-sa-run` @ cab70c7e1 and
   `claude/x94-sb-pilot` @ 70ab4d766 are on the remote, f9288dbae, 150500821 and d7e7e0fcb are
   ancestors of 70ab4d766, and the bundle exists. PR B's rebase goes onto the row branch, never
   the kept one. The keep-list lines come with PR A's plans PR, and `progress.md` names both
   branches until then. One loose end: the PR-body draft is still container-only (m7).
3. **Section 3.5.** The validator and the `deep_ltmle` value are adopted as review 5 asked. The
   method-identity check still admits a subclass that overrides the internals (m6).
4. **Sections 3.6 and 3.7.6, and the policy.** A grep of the plan finds no learner-specific
   label, qualifier or certificate left. Every hit says "no", or names code that PR A or B
   removes. One residue of tracking remains: the plan obliges the library to re-measure the MLP
   and `HazardNetwork` defaults whenever they change (M2).
5. **The two disagreements with review 5.** Both are correct. On B1: X1 and X2 cannot test the
   boundary reading, because that reading needs a 0/1 target and on the joint path only the
   horizon node has one. They are right as controls of the nuisance-loss diagnostic, and review
   5's `validation/longitudinal.py:900` is indeed the SDR row. But X0's witness panel, as
   written, cannot make the boundary reading appear (m5). On m5: loky workers do not inherit the
   parent's imports, so `sitecustomize.py` on `PYTHONPATH` is the right route.

## Findings

### M1. The design test's stub cannot give the X1′ and X2′ limits, so the coverage-gate targets and the power input are undefined

Location: 5.3 "Paired shift" ("The design test computes its limit at n = 50,000 with the section 4
seam stub, mutated and unmutated"), "Coverage" ("only on the targets where the stub predicts a
limit bias of at least 2.5 SD"); section 4, the seam stub.

The stub of section 4 returns "the shipped untargeted fold recursion's predictions". These are
regimen-design predictions on each node's at-risk rows, and `0.5` everywhere else
(`StitchedInitial.initial`, `sequential.py:5221`). Neither mutation reads such a value:

- **X1′** changes `initial[t]` only on at-risk rows with `A_t ≠ d_t` or `C_t = 0`. There it reads
  the observed-pass `Q̂^{r,k}_t`. Under section 2.3 that head is trained only on regimen `r`'s
  followers, so at these rows it is the network's extrapolation off its training support. The
  shipped recursion has no observed-arm prediction at all. If the stub returns its one array for
  both passes, X1′'s stub limit is zero on every `A`-deviator, and the design test then fails
  exactly as review 5's B1 predicted for the old controls.
- **X2′** reads node `t + 1`'s regimen-pass head on node `t`'s at-risk rows. On the rows not at
  risk at `t + 1` (those with an event, a censoring or a deviation at `t`), the stub's array holds
  the `0.5` filler. So the stub's X2′ limit measures the filler, not the network.

The gate's power is not the problem. In my simulation I modelled the observed-pass head at a
deviator as the regimen value shifted by the arm's immediate log-odds effect. The results:

| target | X1′ shift / SD(M) | X2′ shift / SD(M) | paired SE multiple at R = 3,200 |
| --- | --- | --- | --- |
| always, `k = 5` | +2.9 | +0.36 | 301 / 89 |
| always, `k = 3` | +2.0 | +0.42 | 260 / 80 |
| never, `k = 5` | −1.7 | −0.72 | 442 / 148 |
| never, `k = 3` | −0.70 | −0.75 | 217 / 121 |

Any shift above about 0.11 paired SD passes a gate at 4 MC SE with power 0.99 at R = 3,200. The
undefined part is the rule. Which targets carry the coverage gate depends on the size of X1′'s
bias, which the network decides and the stub cannot predict. In the table only one target in
twelve reaches 2.5 SD.

Fix:

- Take each mutation's limit, its sign, and the coverage-gate targets from the pilot's paired
  X − M draws (400 draws, section 5.3 "Size"). Gate coverage only where the lower 99% bound of
  `|mean shift| / SD(M)` reaches 2.5. Compute the power from the pilot's paired SD and that
  bound.
- Keep the stub, stated as a sanity witness with a defined observed-pass model. One such model:
  a fold regression over all at-risk observed rows with `A_t` and `C_t` as covariates, and node
  `t + 1`'s regression evaluated at the regimen on every at-risk row at `t`. Say that its limit
  does not select gates.

### M2. The plan still obliges the library to re-measure the MLP and `HazardNetwork` defaults

Location: section 0 (":33-34", "The library validates its own constructions. In this row those
are the shipped defaults of the three learners and the joint path"); 3.3 last paragraph ("a later
change of default replaces the numbers in the documented limits with a fresh measurement of the
same kind"); section 5, first paragraph ("The MLP and hazard-network defaults are the library's own
construction (X129 kind 3)"); 9 Q3 ("A later change of an MLP or hazard default rewrites the
documented limits ... from a fresh measurement").

Eric's restatement, quoted in section 0, reads: "only fundamental parts of estimators or
estimators that dont accept arbitrary nuisances should be tracked". The MLPs and `HazardNetwork`
are nuisance learners, and they accept any configuration and any module. A dated sentence that
records what the defaults did at cab70c7e1 and f9288dbae is a record, not tracking. A standing
rule that every default change triggers a fresh measurement is tracking: it makes the library
own those learners' performance over time. The assessment of 2026-11-29 (`rows/X129/assessment.md:133`)
called the defaults kind 3, but the restatement came the day after and is narrower.
`guide/decisions.md` has not been updated with it.

Fix:

- Section 0: name the joint path of part (c) as the only construction of this row that the
  library validates.
- Sections 3.3, 5 and Q3: the limits are a dated record of one measurement at the cited commit.
  A later default change dates the sentence, or deletes it, and triggers no measurement.
- If Eric wants the 2026-11-29 reading ("shipped hyperparameters" as kind 3) kept for these
  learners, record that as his decision in section 0, with the date.

### m1. Rev 3.1 is not on plans `main`

Location: header; `guide/process.md` "Revising a plan". Review 5's m13 remediation said the rev
3.1 plans PR "must land on `main` before the re-review". de332ca2 is only on
`origin/claude/project-thread-uaoq5d`, `origin/main` is 0294c793, and the REST API lists no open
plans PR from the row branch. This review therefore pins a branch commit. Fix: open and merge
the rev 3.1 plans PR, this review with it, so that the next review pins `main`.

### m2. "K cannot see an outcome-side seam error" is false for X1′ and X2′ themselves

Location: 2.2 ("so an error confined to the outcome side of the seam costs it efficiency and no
bias"); 5.3 K ("It cannot see an outcome-side seam error"). The claim comes from review 5's B1.

Double robustness under the true mechanism needs each node's initial to be a function of the
regimen-consistent history at the regimen's arm. X1′ evaluates the head at the *observed* arm on
deviators. At node 1 the estimate averages those values over every row, which is the
point-treatment plug-in bias `E[(1 − A)(Q̂(W, 0) − Q̂(W, 1))]` that no score corrects. X2′ puts
post-`t` data (`L_{t+1}`, `Y_t`) into node `t`'s offset. In the simulation with the true
mechanism (K), X1′ moved the always-treat risk from 0.2247 to 0.2795, which is +3.7 SD, and X2′
moved the never-treat risk from 0.2990 to 0.2858, which is −0.6 SD.

K is blind only to errors that keep the initial a function of the regimen history: a worse fit,
another horizon's or regimen's head read at the regimen, or a shifted node read at the regimen.

Fix: reword both places to say this. Add that K's gated calibration therefore also witnesses the
wrong-arm stitching bug. M stays useful, because it makes the estimate lean on `Q̂` for the other
error class. Alternatively, run X on K and drop M, which saves one targeting per draw.

### m3. X2′ is undefined at the horizon node

Location: 5.3 X. The `Q̂^{r,k}_t` heads exist for `t ≤ k` (2.3), so at `t = k` there is no node
`k + 1` head. Fix: say that the horizon node stays unmutated, which is what my simulation did,
and that X2′ mutates nodes `1, …, k − 1`.

### m4. The paired-shift gate must be two-sided

Location: 5.3 "the paired difference X − M ... exceeds a declared multiple of its Monte Carlo
SE". The sign depends on the regimen: in the simulation X1′ is positive for always-treat and
negative for never-treat. Fix: gate `|mean| > c · MCSE`, with `c` declared.

### m5. X0's witness panel cannot make the boundary reading appear

Location: section 4, "boundary reading" ("on a panel with a fold that holds no event at the
horizon, the pinned boundary reading (`constant_nodes`, `boundary_cells`) is lost").

`constant_nodes` and `boundary_cells` call `constant_target(regression_target,
step.trained_on)` over the **whole sample** (`sequential.py:4557-4624` on `origin/main`). A fold
with no horizon event leaves the stitched `Y_k` non-constant overall. It sets only
`step.constant_folds`, which the nuisance report reads as `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD`
(`validation/longitudinal.py:1513-1524`). So on that panel the boundary reading is empty with and
without X0, and the control cannot fail.

Fix: use a panel on which no follower has the event at the horizon (`Y_k ≡ 0` on
`trained_on`). The unmutated fit then flags node `k`, and X0 loses the flag.

### m6. The method-identity check admits a subclass that overrides the internals

Location: 3.5 `_validate_joint_learner`; 3.7.6 "so no object reaches the row without the probe".

A subclass that keeps `fit_panel` and `predict_panel` but overrides what they call passes the
check: the probe method, the training call, `predict_heads`, or `__init__` and `get_params`.
`sklearn.clone` keeps the subclass (`type(x)(**params)`). Nothing needs subclasses, because
`module=` is the extension route. Fix: require `type(x) is TDTransformer`, refuse with the same
text, and add a subclass that overrides only the probe to the validator test.

### m7. The PR-body draft is still only in the container

Location: 8 step 3. `/home/user/x94-b/.pr-b-body-waivers.txt` (1.7 KB, untracked) is not in
`rows/X94/`. A reclaimed container loses it, and review 5's B2 step 5 asked for it to move. Fix:
copy it to `rows/X94/pr-b-body-waivers.txt` in the rev 3.1 plans PR.

### N1. `progress.md` "Current state" is stale

It says plan rev 3.0, about 105 CPU-h, and "Next step: plan review 5". Update it to rev 3.1,
about 110 CPU-h, and review 6.

### N2. The positivity figures

Location: 5.3. Review 5's simulation gave followers of 28% and 31%, maximum weights of 13.7 and
27.3, and an ESS per unit of 0.24 for never-treat. The plan writes 29% and 30%, 14 and 27, and
0.23. My 10^6-unit run reproduces the smallest cumulative probabilities (0.074 and 0.035) and
gives maxima of 13.5 and 28.5. Write "about", and let the design test's values stand.

### N3. Name A′'s branch

Location: 8 steps 2 and 3. PR B takes the row branch after A merges, and A′ also starts from
`main` at that point. Say that A′ (and later B′ and C) gets its own branch, named in
`progress.md`, so that the two do not share the row branch.

## Checked and sound

- **Path in the code (2.2).** Every citation is right at 305c37ce3. On `origin/main` the same
  holds: `_pooled_targeting` builds node `t`'s outcome from the targeted carried value
  (`:6012` → `pooled_node_inputs` → `_pseudo_outcome`), and `regression_target` is only stored
  (`:6006`). It is read by `constant_nodes` and `boundary_cells` and by the nuisance report
  (`validation/longitudinal.py:1499`). `_sdr_node_row` (`:903`) returns `None` on a targeted
  node.
- **X1′ and X2′ move the estimate (5.3).** `initial[t]` on `at_risk(t) & ~following(t)` reaches
  `carried` (`:6012`) and node `t − 1`'s pseudo-outcome. At node 1 it enters `psi` (`:4765`)
  directly. The simulation confirms nonzero shifts on all 8 mutation-target pairs.
- **Arm M.** The declared factor is the true `g` without `f(W)`. It has no follower mass below
  0.01: its smallest cumulative probabilities are 0.149 and 0.150, with maximum weights of about
  7, so its positivity budget passes the design test's 1% rule. With a near-correct `Q̂`, M is
  nearly unbiased (0.2266 against 0.226), as expected.
- **Truths.** At `k = 5`, always 0.226 and never 0.300 (0.2260 and 0.3002 here). The `k = 3`
  truths, which the plan leaves to the declaration, are about 0.146 and 0.186.
- **K.** It is unbiased in the simulation (0.2274 and 0.3008 over 400 draws). The rewording of
  review 5's M1 is in place, apart from m2.
- **Sizing (5.3).** The guide's two-rule wording (m9 of review 5) is in. At R = 3,200, the
  guide's own calibration curve (0.80 at 1,600 and 0.95 at 2,400) gives about 0.99 per row under
  perfect calibration, so twelve correlated rows sit near the 0.95 family floor. "May raise it"
  is the right caution.
- **Cost.** 3,200 × 85 s ≈ 76 CPU-h, 1,200 × 75 s = 25 CPU-h and 400 × 85 s ≈ 9 CPU-h, about 110
  CPU-h. That is three runners at about 9 h of work each on 4 cores, plus setup. The `k = 3`
  heads add no fit. The memo is valid for K, M and X, because declared factors do not enter
  `fit_panel`.
- **K0 (review 5's m12).** It is a reporting arm and the first step of the red-cell diagnosis.
- **Kept branches (B2, m2, N7).** Both branches are on the remote at the stated tips. The cited
  commits are ancestors of 70ab4d766, the bundle is present, and the keep-list lines are planned.
  PR A starts from 0e49aed29.
- **Validator and key (review 5's M2).** The text, the refusal, the monkeypatch route of the stub
  through the per-fold call (so that the `1 − ĉ` flip runs), and `("joint_learner",
  "deep_ltmle")` appended last are as review 5 asked. `long_row` builds the options in the order
  shown (`_support_rows.py:4480-4496` at 305c37ce3).
- **Policy (3.6, 3.7.6).** No network qualifier, label, `excluded_learners` field or
  learner-named row remains. The removal lists match PR A's code (`_support.py` lines at
  0e49aed29), and PR B's removal lists match `x94-part-b`. The hand-over message replaces the
  X129 obligation. Hooked fits read the rows of any user learner. The only remaining learner
  reads are the generic adaptive-family qualifier and the few-cluster gate, both of which the
  2026-11-29 decision keeps.
- **m5 of review 5 (`sitecustomize`).** The replay passes `n_jobs` to each study's `draw_and_fit`
  (`replay_committed.py:233`), whose loky workers start fresh interpreters. An import in the
  parent would not reach them, and a `sitecustomize.py` first on `PYTHONPATH` does.
- **Section 3.4 (review 5's m1).** The signature matches `hazard.py:221-233` at 70ab4d766.
- **Section 1 (m7, m8 of review 5).** The axes are listed, the `ratio_trim=` row is present, and
  X80 is marked as merged.
- **N1 to N6 of review 5** are in the text as tabled.

## Remediation table

(For the plan's author to fill: finding, adopted or rejected, section, reason.)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M1 | adopted | 2.2, 5 (intro), 5.3 (paired shift, coverage, stub witness, size) | Each mutation's shift, sign and paired SD come from the pilot's paired X − M draws; coverage is gated where the lower 99% bound of `\|mean shift\| / SD(M)` reaches 2.5; the power uses the pilot's paired SD and that bound. "The shift does not depend on the network's own error" is deleted: X1′'s shift is the network's extrapolation. The stub stays as a witness with the observed-pass model the review gives, and selects no gate. |
| M2 | adopted | 0, 3.3, 5 (intro), 5.1, 5.2, 9 Q3 | Per Eric's 2026-11-30 policy (given to this revision): the joint path is the only validated construction; the MLP and `HazardNetwork` limits are a dated observation naming their commit and defaults, and a later default change only keeps that text true (says "at the then-defaults" or deletes it), with no study, gate or measurement. Section 0 records that the restatement narrows the assessment's "shipped hyperparameters" reading. `guide/decisions.md` is not edited here. |
| m1 | adopted (already done) | header | Rev 3.1 merged on plans `main` as #1092; rev 3.2 lands the same way, with this review. |
| m2 | adopted | 2.2, 5.3 K | K is blind only to errors that keep the initial a function of the regimen history at the regimen's arm; its gated calibration also witnesses X1′ and X2′. X stays on M (not moved to K), because M exposes the other error class. |
| m3 | adopted | 5.3 X | X2′ mutates nodes `1, …, k − 1`; the horizon node stays unmutated. |
| m4 | adopted | 5.3 paired shift | `\|mean(X − M)\| > c · MCSE`, `c` declared. |
| m5 | adopted | 4 (boundary reading) | Panel with `Y_k ≡ 0` on `trained_on`; the unmutated fit flags node `k`, X0 loses the flag. |
| m6 | adopted | 3.5, 3.7.6, 4 (validator) | `type(x) is TDTransformer`; the test adds a subclass that overrides only the probe. |
| m7 | adopted | 8 step 2 | Copied to `rows/X94/pr-b-body-waivers.txt` (uncommitted, with this revision). |
| N1 | adopted | `progress.md` | Current state: rev 3.2, about 110 CPU-h, PR #927, next step review 7. |
| N2 | adopted | 5.3 positivity | "About" figures; the design test's values stand. |
| N3 | adopted | header, 8 | PR A then PR B use the row branch in turn; B′ and C get their own branches, named in `progress.md`. A′ no longer exists (below). |

Also folded in: PR A is open as cleverly-tmle #927 with implementation review 5 done, and its
docs name cross-fitting as `cross_fit=True` on point estimators and `n_folds` of 2 or more on
`LTMLE` (sections 3.6, 8; implementation review 5's R5-m2). Section 5.1 quotes the PR's
measured-limits paragraph (cab70c7e1, re-pilot commits 90d2db477 and 232c9fbb9, the missing
cell's bias 0.0020), and the 5.0 keep-list line names the re-pilot commits. At the coordinator's
request of 2026-11-30, the MLP and core access hooks (PR A′) join PR A before it merges, with the
neutrality proof against PR A's head 3e31e7524 (sections 1, 3.7.7, 3.7.9, 3.7.10, 3.7.12, 7, 8).
