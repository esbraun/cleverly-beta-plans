# X151-F1 plan review 3 (rev 5 of `plan.md`, narrow, before the D2 declaration)

Reviewer: Opus, 2026-12-07, plans head `4c27b9e4`. Read: `plan.md` rev 5, `plan-review-2.md`,
`plan-fable-review.md`, `d1/result/result.md`, `screen/rank6.py`, `d1lead.py` and `pre2.py`, the
D1 declaration's rules 2 to 4, and findings X151-F1, F3, F4, F5 and F6. I checked these against
evidence:

- `d1lead.out` (the planner's run of `d1lead.py` on D1's unit files, session scratch);
- the D1 unit files' stored `lib_label`, all 57 cells;
- exact Clopper-Pearson and binomial pass probabilities, computed with scipy;
- `rank6.out`, spot-checked.

No library code was run and no plan file was edited.

**Verdict: adopt with fixes.** The lead fixes the defect that plan-fable-review finding 1 found. The
label reads only design quantities: K0, the arm count, `I` and `K < 3`. In every replicate, `Tw`
and `Krho_ik` can only widen the interval. The reading changes lower no threshold. The fixes below
concern three things:

- what D2 is likely to show, and what the plan says it expects (finding 1);
- how decisions (a) and (b) are framed for Eric (findings 2 and 3);
- a few declaration gaps that should be closed before `d2_select.py` is committed.

None of the fixes changes the lead, and none needs a new screen.

## Check 1: does the lead fix the pretest-gated label?

Yes. The label is a function of the following, and nothing else:

- the design: masses, weights and random sizes;
- the treatment vector: Ktest's chi-square and the arm count;
- the estimand's floor.

None of these reads the outcome residuals. So the supported set is not chosen on the quadratic
form `T`, which is nearly V3. The arm gate reads `A`. Conditioning on `A` is what the interval
does anyway, so the gate creates no selection of the (E8) kind.

The containment argument in (E6) is correct:

- `Kdf <= K`;
- `max(. - 2, 1)` is monotone;
- the normal switch needs both counts at 40 or more;
- a joint reading takes the smallest `Kdf`.

So the lead's interval contains the gate-free interval in every replicate, under the same label.
The code agrees with the text: `rank6.py: rule("lead")` and `d1lead.py` both set `tref` on either
count, and both floor the df at 1. The tests in section 7 pin the label invariance: "the label is
identical with `Tw` forced to reject and forced not to".

Two residual paths remain. Neither is a defect of the lead:

- **lead/W (candidate 2) reads the test.** It withholds on `floor(Kdf + 0.5) < 3`, and withholding
  is a status. It therefore keeps the draws on which `Tw` does not reject, which (E8) argues
  against. It is still selectable (finding 2).
- **Coverage given `Tw` does not reject** is about 0.81 at `re_lnorm1_J30`, on about 5% of the
  supported draws. The plan states this honestly as a property that no Wald interval promises.
  Decision (b) should still show it to Eric (finding 3).

## Check 2: reading changes (D-a) to (D-f)

- **(D-a)** A bug fix. The zero-fill in `d1lead.py: ratio_interval` matches the text.
- **(D-b)** Honest for the ATT. Under the lead's own label, the only ATT reading that would fail is
  `mix6` (plug-in 0.844, arm count 10.8 < 15). The lead would not have labelled it `supported`, so
  the change hides no red of the lead. The scope is wider than declared, though (finding 4).
- **(D-c)** It applies only where V3 equals today's variance in every replicate, and the SE-ratio
  reading depends on the variance alone. So the reading cannot tell any candidate from today.
  Coverage still gates, on the candidate's own interval. That interval is wider than today's at
  `ct_equal40` and `ctk20`, where the arm-count df applies.

  Unlike rev 4.1's skip, it waives nothing on coverage. I find no gaming in it. Under the lead on
  D1 it covers exactly floor9 and floor10. At D2's seeds it can also cover `ct_equal40`,
  `ctk20_equal40` and `ctk12_equal40` ATE. Each of these is equal-mass and has an owner row.
- **(D-d)** Stricter than D1's 100-replicate rule. Pooling replaces "not read". See finding 5 for
  the edges.
- **(D-e)** No issue.
- **(D-f)** Declared as Eric's choice. Under either option, though, the lead's one measured red
  (`mix6` ATE) leaves the gates. See finding 3.

No threshold, floor or coverage floor moves. The two changes that remove readings from gating are
(D-b) and (D-f). The plan should give the count of readings each removes, next to the sentence
"none moving a threshold" (finding 4).

## Findings

### 1. Major: section 4, "Expected outcome" and R. `ct_geom_J50` EY0 is the lead's likeliest D2 failure, and the plan does not say so.

On D1's draws the lead supports `ct_geom_J50` EY1 and EY0 in 6.6% of replicates, 131 each. The
readings are:

- EY1: 0.954, SE ratio 1.017;
- EY0: **0.893**, with a 99% upper end of 0.951, and SE ratio 0.946.

Table A prints only the EY0 reading. Both pass 2(b) at n = 131 because the clause has no power
there. D2 raises R to 7,200 precisely so that the cell is read at about 470 supported replicates.
At that size, the coverage clause fails with these probabilities:

- 0.76 at a true coverage of 0.893;
- 0.58 at 0.90;
- 0.30 at 0.91.

Under a Jeffreys posterior on the 117 covered draws of 131, the predictive probability of failure
is about **0.6**. This is design-conditional coverage of a supported label: the draws are the ones
whose arm counts reach 15, and no test is involved. If it fails, it is a real failure, and the
cell should be allowed to fail.

The expected outcome, however, says the lead passes everything "except `mix6` ATE". It names
`iid_giant0.3`, at about 0.03 to 0.38, as the thinnest margin.

**Fix:**

- Add `ct_geom_J50` (EY1 and EY0) to the expected outcome with the probability above. Name it as
  the reading most likely to send D2 back to plan review.
- Add the EY1 row to table A.
- Write no clause for it.

Optionally, state now what rev 6 would do if it fails. Any such statement must not be a rule
written around the cell. For example: X151-F4/F6-style owner diagnosis of the cluster-level
treatment arm means at random sizes.

### 2. Major: section 4 candidates and decision (b). Decision (b) is taken before D2, but candidates 2 and 3, its alternatives, stay selectable in D2.

"Decisions for Eric" says each decision is "needed before D2's declaration is committed". Yet D2
can still select lead/W or F3, and the plan does not say what Eric's answer to (b) does to the
candidate list. Two consequences follow:

- **lead/W carries the defect.** It withholds on `Kdf`, so it reads `Tw`. In practice the D1 rule
  4 tie-break picks the lead first by list order, because widths are compared over the pairs that
  every tied candidate supports. So lead/W wins only by accident. That aggregation should be
  restated in rev 5's rule 4, which now says only "in units of each cell's Monte Carlo SD".
- **The decision text omits lead/W.** It frames (b) as the lead against F3 only, although the
  candidate table calls lead/W "decision (b)'s giant case".

**Fix:** state in section 4 that Eric's answer to (b) fixes which of candidates 1 to 3 are
selectable:

- if he takes the lead, candidates 2 and 3 become printed comparators and are never selected;
- if he takes correlation-driven labels, give the order he then fixes.

Put lead/W in decision (b) as a third option, with its numbers: at `re+_giant0.3` it withholds
about 0.8 of the draws, and it reads the test.

### 3. Major: decision (a) and (D-f). Both options waive the lead's only measured red, and option (i) ships known `supported` reds. The text should say both.

Under the lead, `mix6` ATE reads coverage 0.951 but SE ratio 0.918 (0.892, 0.947). That is red by
G1, and it is the lead's only D1 failure. The two options treat it as follows:

- **Under (i)** it does not gate.
- **Under (ii)** L3 labels it `few_cluster_plugin`. No `supported` reading is then left to gate,
  so "`mix6` gates under L3" in (D-f) gates nothing.

So neither option lets D1's own reading fail the lead. Eric should see that, and he should see the
reference point: (iii) gate `mix6` as D1 did, under which no candidate can pass. Option (i) also
means the shipped library keeps `supported` in two places, both under X151-F5, which is a blocker:

- `mix6` ATE, at SE ratio 0.918;
- `mix30` EY1, at 0.904 on a probe of R = 1,000.

The decision text says only "read, printed and owned by X151-F5".

**Fix:** in decision (a), state four things:

- that both options remove the lead's one D1 red;
- that option (iii) exists and ends D2 with no pass;
- that under (i) the release keeps those `supported` labels while X151-F5 stays open as a blocker;
- that the lead's `t(8.8)` gives `mix6` ATE a coverage of 0.951, so the red there is on the SE
  ratio.

In section 8, under (i), publish `mix6` and `mix30` as red cells with X151-F5 as the owner row, as
studies.md "Red cells" asks, not as G3 label readings only.

Rebase L3's quoted costs on the lead's D1 shares. "`ct_geom_J50` ATE (0.86 to 0.07)" is
plan-fable's baseline. Under the lead, D1 supports that ATE in 0.929 of replicates.

### 4. Minor: (D-b). The grid's label lowers more than the ATT, and the "requested alone" label is not stored.

D1's stored `lib_label` is `experimental` in every replicate of these cells and estimands:

- both JK1 cells, on every estimand;
- the arm means at the floor, `slack10`, `unif2_18`, `cvp` and `ltmle5` cells;
- every estimand of the 13 cells that request `att`.

As worded ("the lower of the candidate's and the library grid's [label] for that estimand requested
alone"), (D-b) would therefore move `jk1_iid_lnorm1_J60`'s three readings from gating to
"reported". Table A did not do that: `d1lead.py` lowers only `att`. D1 also stores no label for a
request without `att`, so `d2_select.py` has no field to read for "requested alone".

**Fix:**

- Restrict (D-b) to `att`. Otherwise, list before the run every (cell, estimand) that the grid
  lowers, with the count of readings removed from gating.
- Name where the "requested alone" label comes from: a stored field from a second request, or a
  grid lookup recorded in the declaration.

### 5. Minor: (D-d) and R. Two edges of the 400 rule.

- **`ct_geom_J50` at 7,200.** The expected supported count is about 472. With the uncertainty of
  D1's 131 out of 2,000 included, P(n < 400) is about 0.046. That would fail the lead as
  "unmeasured" for a reason unrelated to its coverage. At R = 8,000 the probability is 0.003, for
  800 more fits. Size the raised cells to reach 400 at the lower end of the share, not at its
  point estimate.
- **F3 and F3 at 0.01 at `re_lnorm1_J30`.** Both fail by the n-rule, as "unmeasured" (about 250
  and 136 supported draws). That is a valid outcome, but it means D2 never *measures* the target
  failure of either one. If F3 reached 400 draws, its SE ratio of 0.746 would fail 2(b)'s clause
  with certainty: the 99% upper end would be about 0.84. An R of about 14,000 at that cell gives
  F3 400 draws with probability 0.85 to 0.99, at about 0.5 core-hours more. This is optional, but
  it turns decision (b)'s evidence from the pre-D2 check's 128 draws into a declared D2
  measurement.

The 400 minimum is sound as a guard against passing by not being measured. Its gates have little
power, as the plan states:

- at n = 400, the coverage clause catches a true coverage of 0.88 with probability 0.91;
- the SE clause catches only ratios below about 0.83.

So D2 separates candidates on gross failures and on the n-rule, not on fine calibration. The
registered study carries that, which is right.

### 6. Minor: section 4. Controls that fail to fail, and the G4 powers' source.

- **Candidate 5's failure is likely but not certain.** It is expected to fail at
  `ltmle_re+_ltmle5`. At R = 4,000 it passes G1's coverage clause with probability 0.03 at a true
  coverage of 0.923, 0.12 at 0.926 and 0.42 at 0.93.

  **Fix:** declare what a control that does not fail means. It is printed and named in rev 6, and
  it changes no selection.
- **The single-component swaps are not read in D2.** Section 8 recomputes each G4 power "from D2's
  readings", but D2's candidates do not include the one-component swaps: raw `J`, total mass, V0
  and no condition. Only "today" swaps all of them at once.

  **Fix:** make `d2_select.py` print each G4 mutation as a non-gating reading at its witness, from
  the stored per-cluster sums. Section 8's powers then have a source declared before the run.

### 7. Minor: decision (c). The size of the conservatism, and X151-F6's coverage.

"Up to about 14%" is X151-F6's figure. The floor cells, which are X151-F3, read 1.12 to 1.15 in
D1 and on the pilot. X151-F3 itself states 10% to 18%. Also, at `ct_equal40` today's coverage does
not rise with the SE: EY0 covers 0.925, whose 99% lower end is below 0.92. Under the lead, the
arm-count df lifts that cell to 0.948 to 0.956.

**Fix:** quote both ranges in (c) and in section 10. Add the `ct_equal40` coverage line. X151-F6's
severity text ("no wrong `supported` interval") contradicts its own 0.925. That is outside this
plan, but (c) leans on it, so correct the finding.

### 8. Minor: decision (b). Show the lead's own cost.

The 0.81 to 0.80 coverage of the lead's supported draws on which `Tw` does not reject (about 5% of
them, at `re_lnorm1_J30`) appears only in open question 2. A neutral decision shows it next to
F3's 0.853 and 0.833, with the reason it is not a label failure ((E6), "Why a gate on the df alone
cannot lower coverage").

### 9. Minor: section 4. `re+_equal100` has no pilot reading.

State the expected reading:

- V3 is today's variance there, so a conservative red goes to (D-c);
- an anti-conservative reading fails every candidate alike, because all carry V3 and `Krho_ik` is
  `J`, so the reading is today's. Name its owner row in advance.

### 10. Minor: consistency.

- **Section 3, after table A: the reading count.** "85 readings (40 and 45)". `d1lead.out` has 41
  readings under 2(a) and 45 under 2(b), 86 in all.
- **Section 3, table A: the EY1 row.** Table A lists `ct_geom_J50` (EY0) only. EY1 has the same
  131 supported draws (finding 1).
- **Section 4, rule 4: the tie-break.** Restate D1's tie-break aggregation, "over the pairs every
  tied candidate supports in at least 95%" (finding 2).
- **(D-f): "gates under L3".** It gates nothing under option (ii) (finding 3).
- **The L3 text and decision (a): the baselines.** Both quote plan-fable's supported shares, not
  the lead's (finding 3).

## Verdict

**Adopt with fixes.** The lead closes the pretest-gated-label defect. In the lead the label reads
only the design and the treatment vector. Through the df, the test can only widen the interval.
The reading changes are honest and lower nothing.

Before `d2_select.py` and the cell list are committed, rev 5 needs three things:

- the `ct_geom_J50` expectation (finding 1);
- decision (b)'s effect on which candidates can be selected (finding 2);
- decision (a)'s framing (finding 3).

Findings 4 to 10 are declaration and text fixes. No further review round is needed for them. The
rev 6 narrow review checks them alongside D2's table.

## Remediation (plan rev 5.1)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 3 (table A: EY1 and EY0 rows), 4 ("Expected outcome"), 12 (question 4) | `ct_geom_J50` EY0 named the likeliest failure: predictive probability about 0.65 at R = 8,000 (524 supported), EY1 about 0.03; no clause; rev 6 would start from an owner diagnosis |
| 2 | adopted | 4 ("Candidates", rule 4), decision (b) | Eric's answer to (b) fixes the selectable set (the lead alone under the recommendation); lead/W is option (ii) of (b) with its 0.8 withheld share; rule 4 restates D1's aggregation over the pairs every tied candidate supports in at least 95% |
| 3 | adopted | decision (a), (D-f), 3 (L3 costs), 8 (G3) | (a) has three options; both (i) and (ii) remove the lead's one red, (iii) ends with no pass; (i) keeps `supported` at `mix6` and `mix30` under blocker X151-F5; L3 costs rebased on the lead's D1 shares (which adds `ct_lnorm1_J30` and `ct+_lnorm1_J30` ATE, both to 0); under (i) the registered study publishes both as red cells |
| 4 | adopted | (D-b), section 4's count of readings removed | (D-b) is `att` only, reading the stored `lib_label` of `att` in the cell's own request; (D-b) removes 17 readings (four the lead would have read on D1's draws), (D-f) six under (a)(i) (four the lead reads), three under (a)(ii); D1 had 14 `att` cells, not 13 |
| 5 | adopted | 4 ("R", (D-d), "Expected outcome") | raised cells sized at the lower end of the share (P(n < 400) at most 0.008 for the lead's cells): `ct_geom_J50` 8,000, `ct+_lnorm1_J30` 5,600; `re_lnorm1_J30` 16,000 rather than 14,000, because 14,000 reaches 400 for F3's EY0 with probability only 0.69 under a Jeffreys posterior on 120 of 4,000 (16,000: 0.96 and 0.99); F3 at 0.01 stays "unmeasured" |
| 6 | adopted | 4 ("Candidates", "Printed with the table") | a control that does not fail is printed and named in rev 6 and changes no selection; `d2_select.py` prints each G4 mutation at its witness, from stored scalars rather than per-cluster sums (which rev 5.1 drops: up to 1,801 clusters a fit, one to two gigabytes) |
| 7 | adopted | decision (c), 10; X151-F6's severity and disposition | both ranges quoted (7% to 14%, X151-F6; 10% to 18%, X151-F3) with `ct_equal40` EY0's 0.925 |
| 8 | adopted | decision (b) | the lead's 0.814 and 0.802 where `Tw` does not reject, beside F3's 0.853 and 0.833, with the (E6) reason |
| 9 | adopted | 4 ("Expected outcome"), (D-c) | every candidate reads today's interval at `re+_equal100`; conservative red under (D-c), owned by X151-F6; anti-conservative fails all, owner a new X151 finding |
| 10 | adopted | 3, 4, decision (a) | 86 readings (41 and 45); the EY1 row; rule 4; (D-f) under (ii); baselines |
