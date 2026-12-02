# X94 plan review 7 (rev 3.2: review-6 fixes, access hooks join PR A)

**Verdict: revise, then proceed; no further plan review is needed.** Rev 3.2 resolves every
finding of review 6. M1's new rule for the X gates is well defined in substance, and the
400-draw pilot is large enough for it. M2's four policy sentences are fixed, and a grep of the
plan finds no remaining duty to re-measure or retune the MLPs or `HazardNetwork`. One such duty
does remain outside the plan's text, in the roadmap entry that PR A ships. The plan never asks
PR A to fix it (M1 below). The fix is one bullet in sections 7 and 8 step 1, and it must land
before PR A merges. PR A's implementation review of the hooks can check it, so no plan review is
needed for it. The staging change is consistent across sections 3.7.9, 3.7.12 and 8. Two minors
remain: the TRACKER summary was not updated (m5), and the neutrality baseline is not defined if
`main` is merged into PR A again (m6).

Plan read: `rows/X94/plan.md` rev 3.2 at plans `claude/project-thread-uaoq5d` @ ea1a2f26, which
is open as plans PR #1095 (its parent 5108957e is on `main`, and rev 3.1 merged as #1092). Also
read: `plan-review-6.md` and its remediation table, the diff de332ca2..ea1a2f26 of `plan.md`,
`progress.md`, `TRACKER.md` row 43, `guide/decisions.md`, `guide/studies.md` ("Sizing", "Power
cells") and `guide/x129-assessment.md` (:113-140). The policy is Eric's restatement of 2026-11-30,
quoted in plan section 0.

Code read, all committed code:

- cleverly-tmle PR #927 head 3e31e7524 (= `origin/claude/project-thread-uaoq5d`):
  `docs/technical-reference/nuisance-learners.md` "Neural-network learners" and "Measured
  limits", and `docs/roadmap.md` :163 and :1490-1510. Also `git diff origin/main 3e31e7524 --
  docs/roadmap.md`.
- `git diff cab70c7e1 3e31e7524 -- src/cleverly/learners/torch src/cleverly/learners/library.py`
  is empty, so the torch code that S-a measured is the code at PR A's pre-hook head.
  0e49aed29 is an ancestor of 3e31e7524, and cab70c7e1 is not, as section 5.0 says.
- `git grep is_network_learner 3e31e7524 -- src` finds nothing, which agrees with 3.7.2's "which
  PR A drops".

I ran no simulation. The pilot-sizing figures below come from review 6's table.

Severity scale as in reviews 1 to 6: **B** blocker, **M** major (fix in the plan before the PR
that owns it is written or, for PR A, before it merges), **m** minor (fix in the owning PR), **N**
nit.

Counts: 0 blockers, 1 major, 7 minors, 3 nits.

## Summary against the questions asked

1. **M1 of review 6 (the X gates take their values from the pilot).** Resolved. Each
   mutation's shift, sign and paired SD now come from the pilot's paired X − M draws. The gate
   is two-sided. Coverage is gated where the lower 99% bound of `|mean shift| / SD(M)` reaches
   2.5. The stub has become a witness with a defined observed-pass model, and it selects no
   gate. This is well defined in substance. Because J, K, M and X share each replicate's
   memoized fold networks, the paired difference carries data noise only.
   - **Pilot sizing is enough for the shift gate.** In review 6's table, the paired SD is 0.22
     to 0.55 SD(M). At 400 draws the standardized shift then has an SE of 0.011 to 0.027, which
     puts every shift at 28 to 156 SEs. The SD(M) estimate has a relative SE of about 3.5%. So
     the lower 99% bound sits within about 10% of the point value, and only a target whose true
     value is near 2.5 is left out of the coverage gate, on the conservative side.
   - **What is still loose.** The coverage gate is selected on a proxy that ignores M's own bias
     and X's SE, and no power is stated for it (m1). The rule does not say that the run's draws
     are disjoint from the pilot draws that select the gates, or that those draws are committed
     for the design test. Neither bound is defined at zero or for the ratio (m2). The 0.99 floor
     per X gate does not sit in the family pass probability (m3).
2. **M2 of review 6 (no tracking of the MLPs and `HazardNetwork`).** Resolved in the plan's text.
   I grepped for re-measure, fresh measurement, retune, re-tune, hyperparameter, kind 3,
   default-hyperparameter, regenerate, rewrite and track. Every hit is one of four kinds: a
   record of past tuning (3.3 :383, 5.2 :1317), the joint path's kind 3 (0, 5), the user's
   non-default rule (3.7.6), or a statement that no study or measurement follows (0 :35-41,
   3.3 :389-392, 5 :1211-1214, 5.1 :1293-1296, Q3 :1608-1612). Three spots remain:
   - The roadmap at PR A's head still makes a registered learner study the acceptance evidence
     for parts (a) and (b) (M1).
   - 3.7.9 still gives the hooks' bitwise rule a tracking reason (m4).
   - `guide/decisions.md:13` still lists "shipped hyperparameters" among the constructions the
     library validates (m7).
3. **Staging (the hooks join PR A).** Consistent. The 3.7.9 table, 3.7.12 "Staging", 8 step 1,
   section 1, the header and `progress.md` all say the same thing. The hooks go on top of
   3e31e7524 as new commits, with their own implementation review in `impl-review-a.md`, and the
   neutrality proof runs against 3e31e7524. B′ and C start from `main` after A and B merge. No
   "A′" or `impl-review-a-prime.md` is left, apart from 3.7.12's history sentence. Two loose
   ends: TRACKER row 43 still describes the five-PR plan (m5), and the A side of the proof is
   undefined if `main` is merged into PR A after 3e31e7524 (m6).
4. **The other rows of review 6's table** (m1 to m7, N1 to N3) are in the text as tabled. Two
   small slips are noted under N3.

## Findings

### M1. The roadmap that PR A ships still asks for a registered study of the MLPs and `HazardNetwork`

Location: cleverly-tmle 3e31e7524 `docs/roadmap.md:163` (readiness: "no theorem that a network
meets the rate conditions, so each interval claim needs cross-fitting and a registered study")
and :1496-1500 (the acceptance column: part (a) "a registered study whose cross-fitted fits with
the learner cover at their level on a law where a main-terms learner is misspecified", and part
(b) "the same, on a competing-risks law"). Plan section 7 (last bullet: "PRs A, B and B′ edit
the X94 section to say which parts shipped") and 8 step 1.

PR A adds "Part (a) ships `TorchMLPRegressor` and `TorchMLPClassifier`" under that table and
changes nothing else in the entry (`git diff origin/main 3e31e7524 -- docs/roadmap.md`). After
PR A merges, the roadmap therefore says that part (a) shipped without the evidence it names as
acceptance. It also keeps a registered learner study as the open acceptance for part (b), which
PR B would then ship against. That is exactly the study duty the policy removes: "only
fundamental parts of estimators or estimators that dont accept arbitrary nuisances should be
tracked". The readiness cell's "each interval claim needs ... a registered study" also reads as
covering the learners. No review has looked at the roadmap entry (grep of
`impl-review-a.md`, `plan-review-5.md`, `plan-review-6.md`).

Fix (section 7, and 8 step 1 for PR A):

- PR A rewrites the acceptance cells of (a) and (b) as "unit and integration tests and fixed-seed
  reproducibility on CPU; no study certifies a nuisance learner (X129)", and drops "and a
  registered study" from the readiness cell or confines it to part (c).
- Part (c)'s cell keeps its registered study. That cell is the joint path.
- PR B then only marks (b) as shipped.

### m1. The coverage gate is selected on the wrong quantity, and its power is not stated

Location: 5.3 "Coverage (the second gate)".

X's coverage depends on X's own bias against the truth, relative to X's SD, and on X's SE. That
bias is `bias(M) + shift`. M's bias is unknown by design ("its bias depends on the network's
rate"), and it can carry the opposite sign. The mutation also changes the influence curve, so
X's SE need not equal M's. `|mean shift| / SD(M)` ignores both effects. A target selected at a
bound of 2.5 then covers below 0.85 only while `|bias(M) + shift|` stays above about 0.92 SD(X)
at a calibrated SE. The margin is wide but not guaranteed, and a covering X makes the study
fail to register after about 110 CPU-h.

Fix: select the coverage gate from the pilot's X arm directly. Two ways do it: gate where the
upper 99% bound of the pilot's X coverage is below a declared value (for example 0.75), or gate
on the pilot's X bias against the committed truth over X's SD, together with X's SE ratio. Then
compute the gate's pass probability at the declared R from the pilot's X coverage, as for the
shift gate.

### m2. The pilot's selection needs disjoint run draws, committed pilot draws, and defined bounds

Location: 5.3 "Paired shift", "Coverage", "Size".

- **Disjoint draws.** The pilot now selects which gates exist. Under the architecture invariant
  "Keep feature selection separate from statistical certification", the declared run must use
  seeds disjoint from the pilot's. The plan does not say so.
- **Committed pilot draws.** The fast suite recomputes verdicts from committed artifacts, and the
  design test is meant to compute the selection and the power. That needs the pilot's per-draw
  X − M values (and X's coverage, per m1) in the declaration's committed artifacts.
- **Bounds.** Define the bound of `|mean shift|` as the lower 99% bound of the mean in the
  pilot's sign, floored at 0, so that an interval that straddles zero gives 0 and not a folded
  value. Define the bound of the ratio `|mean shift| / SD(M)` with SD(M)'s own uncertainty
  included (a delta-method or paired-bootstrap bound over draws).

### m3. The X gates are not in the family pass probability

Location: 5.3 "Paired shift" ("must reach 0.99") and "Size" ("family product at least 0.95"
over the twelve calibration rows).

Up to two mutations times six targets give twelve shift gates, plus the coverage gates. A
failure of any of them blocks registration, as a red calibration row does. At the floor of 0.99
each, twelve shift gates alone allow a family probability of about 0.89. The real power is
about 1, so this is a rule gap, not a risk. Fix: the design test puts the X gates in the family
product that must reach 0.95, or gives each X gate a floor of 0.999. The guide's "Power cells"
rule asks for exact-law power from a declared contrast, so declare the contrast as the pilot's
lower bound and the SD as the pilot's paired SD. The plan then meets the rule's form and says
what stands in for the exact law.

### m4. 3.7.9 still justifies the bitwise defaults by keeping the limits true of the shipping learner

Location: 3.7.9 "Why PR A's hooks and B′ must leave the defaults bitwise unchanged" ("if the
hooks moved a default fit, those numbers would describe a learner that no longer ships").

This is the tracking reading that sections 0 and 3.3 now reject. Under 3.3, a default fit that
moves only dates the limits text. The duty itself is sound: it rests on the invariant for the
shipped code that PR A's hooks touch (`_validate_learner`), and part 4 is a cheap bitwise check,
not a measurement. Fix: give the reason as the invariant, plus keeping the undated sentence "At
the defaults" true without an edit. Say that a moved default fit would date that sentence (3.3)
and would trigger no measurement. Within PR A, the MLP defaults have not shipped yet. The
torch-default parts 2 and 4 therefore protect the docs sentence, not shipped behaviour. The
empty `cab70c7e1..3e31e7524` diff of the torch code is what lets 3e31e7524 stand in for the
measured commit, and the plan can cite it.

### m5. TRACKER row 43 still describes the five-PR plan

Location: `TRACKER.md:101` on ea1a2f26: "PR A (MLP learners, extra, torch CI job, in-sample
network label), PR A′ (MLP and core access hooks) ... about 105 CPU-h". Plan section 1 gives the
"Summary for TRACKER" as four PRs, PR A with the hooks, no in-sample label (gone since rev 3.1)
and about 110 CPU-h. Rev 3.2 changed only the row's revision number and next step. Fix: copy
section 1's summary into row 43 in plans PR #1095.

### m6. The neutrality baseline is undefined if `main` is merged into PR A again

Location: 3.7.9 "How it is proved", parts 1 and 4 (A side at 3e31e7524, B side at PR A's head).

3e31e7524 already holds a merge of `origin/main` (0834ed8ce). PR A may need another merge of
`main` before it merges, for conflicts or for CI. In that case the B side carries `main`'s
changes and the `--rtol 0` replay compares more than the hooks. "The commits up to 3e31e7524
are not rewritten" does not cover this case. Fix: the A side is the last pre-hook tree on the
same `main` base. If `main` is merged after 3e31e7524, the proof uses 3e31e7524 merged with that
same `main` commit (a scratch merge in a worktree), and the PR body records both SHAs.

### m7. `guide/decisions.md` still says that shipped hyperparameters are validated

Location: `guide/decisions.md:13` (2026-11-29): "Learner reads that stay: ... the library's own
constructions and defaults (default library, binned density, classifier ratio, shipped
hyperparameters, X94 C's joint path)". Remediation of review 6's M2: "`guide/decisions.md` is
not edited here." Plan section 0: the restatement "governs this row".

The restatement is library-wide in its words ("we just dont want to have the library track
nuisance estimators"). It is not a row decision, and the file's own rule says: "When Eric
changes a decision, edit its line here and delete the old one in the same plans PR." While line
13 stands, the X129 thread and any later row read "shipped hyperparameters" as validated, which
contradicts plan section 0. The assessment's docs item, "library constructions and defaults
are validated" in `docs/architecture-invariants.md` (`guide/x129-assessment.md:122`), would carry
the same contradiction into cleverly-tmle. Fix: in plans PR #1095, or in a coordinator plans PR
if the row should not edit standing decisions, edit line 13. Drop "shipped hyperparameters" and
add Eric's 2026-11-30 sentence verbatim with its date. The section 3.6 hand-over message to
X129 should name the restatement. Whether the default library, binned density and classifier
ratio stay on that list is for Eric and X129, not this row.

### N1. The stub witness is described only in 5.3, and it has no pass condition

The observed-pass model (a fold regression over at-risk observed rows with `A_t` and `C_t`, and
node `t + 1`'s regression at the regimen) is not in section 4's seam stub, which still describes
only the regimen-design predictions. "Checks that each mutation moves the estimate" also has no
threshold. On one fixed n = 50,000 panel the difference is deterministic, so "nonzero beyond
`1e-8`" would do. Name the design test's cost for a cross-fitted n = 50,000, T = 5 fit, or mark
it slow.

### N2. Q3's reason for regenerating S-c

"Because the joint path's row is tracked" invites the reading that the transformer's defaults
are tracked. `TDTransformer` accepts any `module=`, and a hooked or non-default joint fit keeps
the row (3.7.6, 5.3). The reason is CLAUDE.md's rule: a result-determining change regenerates
the studies whose results it can move, and S-c's J arm fits at those defaults.

### N3. Two wording slips

- Review 6's remediation table, m7: "uncommitted, with this revision". The file is committed in
  ea1a2f26.
- 5.3: "must reach 0.99 before the declaration" reads as a hard requirement on every
  mutation-target pair, while the next bullets gate a mutation "only on the targets where it
  does". Say "a target is gated only where its power reaches 0.99". Likewise, "X1′ moves the
  always-treat risk up and the never-treat risk down" is review 6's simulation, not a property
  of the network. Prefix it with "in review 6's simulation".

## Checked and sound

- **Review 6 M1 text.** 2.2 no longer says that the shift does not depend on the network. The
  pilot gives shift, sign and paired SD. The stub selects no gate. Section 5's intro and "Size"
  say the same thing.
- **Review 6 M2 text.** Sections 0, 3.3, 5 (intro), 5.1 ("It cannot go stale silently") and Q3
  all say that the limits are a dated observation at the cited commit, and that a default change
  only keeps the text true, with no study, gate or measurement. Section 0 records the
  restatement as narrower than the assessment's reading, with dates.
- **PR A's docs at 3e31e7524.** "Measured limits" matches 5.1's quoted paragraph word for word,
  including the commits 90d2db477 and 232c9fbb9 and the bias 0.0020. Cross-fitting is named as
  `cross_fit=True` and `n_folds` of 2 or more, as 3.6 says. No sentence in the "Neural-network
  learners" section promises a re-measurement.
- **Review 6 m2, m3, m4.** 2.2 and K reword the blind-spot claim to the regimen-history form.
  X2′ mutates nodes `1, …, k − 1`, and the horizon node stays unmutated. The gate is
  `|mean(X − M)| > c · MCSE`.
- **Review 6 m5.** X0's panel has `Y_k ≡ 0` on `trained_on`, so the unmutated fit flags node `k`
  and X0 loses the flag.
- **Review 6 m6.** `type(x) is TDTransformer`, with the reason given. The test adds the
  probe-only subclass as a mutation control. 3.7.6 and 3.7.12 agree.
- **Review 6 m7, N1, N2, N3.** `rows/X94/pr-b-body-waivers.txt` is present. `progress.md` reads
  rev 3.2, about 110 CPU-h and review 7. The positivity figures say "about". The branches are
  named: A then B on the row branch, and B′ and C on their own branches.
- **Staging, in detail.** Section 3.7.9's proof parts 1 to 4 name 3e31e7524 as PR A's base. Part
  2's note that a committed prediction hash would break the versions policy is right. B′'s base
  stays PR B's merge commit, and its S-c replay clause is unchanged. Section 3.7.10 names
  `test_torch_hooks.py` under PR A. Sections 7 and 8 drop A′. Section 1 says four PRs.
- **The cited commits.** 3e31e7524 is PR #927's head and the remote row branch's tip. 0e49aed29
  is its ancestor. The torch code at 3e31e7524 matches cab70c7e1's.

## Remediation table

(For the plan's author to fill: finding, adopted or rejected, section, reason.)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M1 | adopted | 7, 8 step 1 | The fix is made in PR A (cleverly-tmle #927): the acceptance cells of (a) and (b) and the readiness cell of `docs/roadmap.md` are rewritten there, and PR A's implementation review checks them; recorded as fixed in PR A. PR B only marks (b) as shipped. |
| m1 | adopted | 5.3 "Coverage" | The coverage gate is selected from the pilot's X arm: gated where the upper 99% Clopper-Pearson bound of X's pilot coverage is below 0.75; its pass probability comes from the pilot's X coverage. The `|mean shift| / SD(M)` proxy is dropped. |
| m2 | adopted | 5.3 "Paired shift", "Pilot and run draws" | Run seeds disjoint from the pilot's; the pilot's per-draw X − M values and X's estimates and interval endpoints are committed for the design test; the shift bound is the lower 99% bound in the pilot's sign, floored at 0. The ratio bound is no longer needed, since m1 removed the ratio. |
| m3 | adopted | 5.3 "Paired shift", "Size" | The X gates join the family product of 0.95; the declared contrast is the pilot's lower bound and the declared SD the pilot's paired SD, standing in for the exact law. |
| m4 | adopted | 3.7.9 "Why ... bitwise unchanged" | The reason is now the invariant on `_validate_learner` plus keeping "At the defaults" true; a moved default dates it and triggers no measurement; cites the empty `cab70c7e1..3e31e7524` torch diff. |
| m5 | adopted | `TRACKER.md` row 43 | Row 43 now gives section 1's four-PR summary, about 110 CPU-h, and the next step for PR A. |
| m6 | adopted | 3.7.9 "How it is proved" | The A side is 3e31e7524 merged with the same `main` commit as the B side (scratch merge in a worktree) if `main` is merged again; the PR body records both SHAs. |
| m7 | deferred | none | `guide/decisions.md` is not edited in this row's plans PR: a standing decision is for Eric and the coordinator. The coordinator routed it (2026-11-30): the X129 thread corrects it in its principle-recording plans PR. |
| N1 | adopted | 4 (seam), 5.3 "Stub witness" | The observed-pass model is in section 4's stub witness, with a `1e-8` pass condition; the design test stays in the fast suite inside the `tests/ci-budget.json` cap, with its seconds recorded by the declaration. |
| N2 | adopted | 9 Q3 | The reason is CLAUDE.md's regeneration rule (S-c's J arm fits at the defaults), and the transformer's defaults are said not to be tracked. |
| N3 | adopted | 5.3 "Paired shift"; `plan-review-6.md` | "A target is gated only where its power reaches 0.99"; the X1′ sign is attributed to review 6's simulation; review 6's m7 row now says committed in ea1a2f26. |
