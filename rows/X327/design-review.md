# X327 `snmm-few-rows`: design review (declaration at db4cbf1e)

**Verdict: queue after fixes.** 0 blockers, 3 should-fix, 7 nits. No fix touches a law, size, band, gate, seed or fit. Two change the wording of the declaration (S2, S3), so make them before the run; S1 changes a test only.

Joint pass probability: **at least .979** (sum of misses .0213 over every coverage, SE-ratio and control gate, pilot error averaged in, no independence assumed). The primary phase adds a miss of 2e-7. The cases gates add less than 1e-10. The decision, refusal and lost-key gates are zero- or near-zero-tolerance; they are argued from margins below, not from a computed probability.

## Gated cells

Probabilities are mine, from the pilot rows. "Pass" is coverage, SE ratio and control of the row together. The SE-ratio spread is bootstrapped from the pilot (every SE-ratio gate passes with probability 1.000). "Smallest cell" is the thin group, with the mean number of events in it for a binary or cost outcome.

| cell | estimate | kept | pass | control power | smallest cell |
| --- | --- | --- | --- | --- | --- |
| rare0 | first / modifier | 30,000 | 1.000 / 1.000 | 1.000 / 1.000 | 6 rows |
| rare1 | modifier / contrast | 30,000 | 1.000 / 1.000 | 1.000 / 1.000 | 6 rows |
| r04b | first / modifier | 30,000 | 1.000 / 1.000 | 1.000 / 1.000 | 6 rows |
| binary0 | first / modifier | 60,000 | .992 / .992 | none declared | 22 rows, 10 events |
| binary1 | modifier / contrast | 60,000 | .998 / 1.000 | none declared | 22 rows, 16 events (6 non-events) |
| weighted34 | first / modifier | 30,000 | 1.000 / 1.000 | none declared | 34 rows (3 to about 39 deciding) |
| weighted12 | first / modifier | 20,000 | .996 / 1.000 | .996 / none | 12 rows (3 to 8 deciding) |
| silent0 | first / modifier | 10,000 | 1.000 / 1.000 | 1.000 / 1.000 | 12 rows, 1.0 event |
| silent1 | modifier / contrast | 10,000 | 1.000 / 1.000 | 1.000 / 1.000 | 12 rows, 1.6 events |
| silent40 | modifier / contrast | 10,000 | 1.000 / 1.000 | 1.000 / 1.000 | 40 rows, 2.5 events |
| silent_continuous | modifier (decision only) | 10,000 | by margin | none declared | 12 rows, 1.2 positive costs |
| silent_dose | dose | 10,000 | 1.000 | 1.000 | 12 rows, 1.2 events |
| **all** | | | **≥ .979** | | |

Primary phase, 6 cells x 2 estimates x 2,000: bias within .25 SD, coverage lower limit >= .90, mean SE ratio inside [.80, 1.20]. Each row passes with probability 1.000. There are no equivalence rows, because there is no comparator.

**Gates without a computed probability.**
- *Decision* (no wrong decision allowed): 0 wrong in the pilot's 66,321 returned attempts. That count alone would not promise 0 in the run's similar number, but the margins do. Varying samples have at least .754 events (`silent_dose`) or 1.01 (the others) against the cut of .5, and the lower tail moves about .03 per factor of ten in probability. Constant samples put at least .82 of the variance in silent rows against a cut of .10; for the dose they hold at most .019 events against .5.
- *Cases*: constant share in the law is .344, .176, .076, .282 and .282 against .05.
- *Refusals*: 0 unclassified in the pilot, against 1% allowed.
- *Lost keys*: one recorded failure turns every gated row of its cell red (N4). None occurred in 120,000 pilot fits or in the 438,800 kept fits of `snmm-near-floor`.

## Should-fix

**S1. The design test's joint probability leaves out the primary phase and the decision, cases and refusal gates.** Changes the declaration: no (test only). `test_the_sizes_give_the_gates_a_joint_miss_of_at_most_a_tenth` sums coverage, SE ratio and controls. The sizing rule (`guide/studies.md`, "The whole study passes at least 90% of the time") names primaries. The conclusion stands (.0213 + 2e-7). Fix: add the primary bias, floor and sanity-band misses and a binomial miss for the cases gate, and say in the docstring why the refusal and lost-key rules carry no term.

**S2. Outside `weighted12`, no gate can see the Student t at the deciding rows, and the red reading for the silent cells says otherwise.** Changes the declaration: its wording, no gate. The interval without that reference is `former` on unweighted laws (new and old roots agree there to about 0.2% in SE). It would pass:

| cells | coverage without the deciding-row t | gate |
| --- | --- | --- |
| rare0, rare1, r04b | .947 to .950 (`snmm-near-floor`, 60,000 fits) | passes [.94, .97] |
| binary0, binary1 | .946 to .949 (pilot) | passes |
| weighted34 | .952, .954 (pilot `former`) | passes |
| silent0, silent1, silent40, silent_dose, on samples that vary | .996 to .997 (pilot, first returned and kept) | passes >= .94 |
| weighted12 | .943, .940 (my paired probe, 2,428 and 2,424 fits, SE .005) | likely red |

On `silent40` the shipped interval reads no t at all (`deciding` is missing on every kept fit), and shipped and `former` coverage are equal on the varying samples. The `former` control fails on the silent cells only because constant samples are in it. It is a powerful control of *withholding*, not of the reference. No gate passes for a false claim: "the shown interval covers at least .94" is what is measured. Fix: in the docstring and the study page, say that the silent control tests withholding, that `weighted12` alone is sensitive to the t, and that its control changes the root and the reference together. Drop "red coverage on a silent cell at the reference", or add that `silent40` has none. Do not add a gate: a no-t control at `weighted12` would not reliably fall below .95 at 20,000 fits.

**S3. On the silent cells the kept estimates are biased by the selection, and nothing says so.** Changes the declaration: its wording. Keeping only samples with an event shifts the kept estimates by up to .69 SD (pilot: silent0 .69 and -.68, silent_dose .55, silent1 .34, silent40 .14). `silent_continuous` shifts by .29 SD, with .901 coverage. The docstring does say that coverage is that of shown fits, so the coverage claim is not void. A reader of the published estimates will still meet the bias unexplained, and the control reads a different sample set (the first returned attempt) from the shipped row. Fix: one sentence in "Fits" and on the study page, with the measured shift.

## Nits

- **N1.** The comment on `LEAST_CASES` says the laws give "0.09 to 0.36". `silent40` gives .076 in the law and .081 in the pilot. Comment only.
- **N2.** The docstring asks about estimates that "6 to 34 rows decide". Weighted cells reach 3 deciding rows, and `binary0`/`binary1` read 24 to 27. Wording only.
- **N3.** `weighted34` mixes both sides of the label floor: 58% to 60% of its fits are labelled. For the floor of 24 on weighted fits, quote the unlabelled fits separately (pilot .958 and .953 on about 4,000). The published `deciding` column already allows it. No declaration change.
- **N4.** `FAILURE_BOUND = 0.01` never helps a gated property row, because one lost key makes it red. The module comment says so; the study docstring should too.
- **N5.** The pilot's `weighted12` control was read with the *old* `former` definition, which changed after the pilot. I paired the two on the pilot's own seeds: .9384 old against .9388 new on 2,500 fits, one flip. The pinned .9386 stands. Note it in `pilot.md`.
- **N6.** The primary phase adds only a bias gate on independent seeds. Its floor of .90 and its sanity band are looser than the property gates on the same laws. Say this on the study page.
- **N7.** `saturated`, `weighted_binary`, `weighted_events` and `skewed` were not in the pilot. I ran 60 kept fits of each: no lost key, no unclassified refusal, no non-finite value, 1.0 to 1.7 attempts per kept fit. No action.

## Checks

1. **Laws.** Truths rebuilt from pooled draws by standardising cell means, or by a regression: silent1, binary0 and weighted34 (all three estimates each), r04b modifier, saturated, silent_dose, silent_continuous modifier. All 13 lie within 1.9 standard errors of the declared value. The treatment models are correctly specified in the thin designs, because the thin share does not depend on W given A1 = 1. Positivity holds, with a thin-level chance of about .6% to 4% among rows with A1 = 1.
2. **Controls.** See the table and S2. Each declared control fails in its direction with power of at least .996.
3. **Selection.** Refusals are separation or floor refusals and do not track the outcome: the constant share among returned fits matches the law (.342 against .344, .177 against .176, .081 against .076, .290 against .282, .286 against .282). `rare1` keeps 40% of its attempts, which is stated.
4. **Vacuity.** The cases gate closes the one vacuous route of the decision gate. No gate passes for a wrong reason.
5. **Run path.** I ran the whole declared-run writer on a 4-fit-per-cell copy of the study, in /tmp/rev3. With red coverage, SE-ratio, control and cases gates it wrote and copied all 11 files, then raised. With one key lost to a `LinAlgError` it also wrote the three failure files. An error type that the shared driver does not record (a plain `ValueError` or `CleverlyError` from study code) stops the run by design; the checkpoints survive it, but a code fix changes the run key.
6. **Declaration.** Red reading, `publication_policy="gated"` and seeds are declared. The five roots differ from each other and from the near-floor roots, and no other study or plan uses them. The smoke has its own root. My probes used the pilot and smoke roots only.
7. **Nuisances.** GLM throughout; no gate, label or refusal reads a learner. No breach.

Not done: a full-size run of any cell, a timing check of the 22 CPU-hours, and a control-by-control probe of the no-t interval on the rare laws (I used the near-floor study's committed rows).

## Remediation

S1, S2, S3, N1, N2 and N4 are fixed in the docstring and the design test before the run. N3 and N6 go on the study page. N5: the pilot's `weighted12` control stands at .9386, as measured. N7 needs nothing.
