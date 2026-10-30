# X68 item U, review round 1

Commit `4bd0a34b` on `claude/project-thread-tlozpn` (one over `e6eaface`).

## Verdict: REVISE (small)

One writing finding on the readmission page, three small meaning losses in the
model-based-over-time trims, and line wraps. Every number, truth and interval-contains claim
checks against the stored outputs, and every backlink resolves. No blocker.

## (1) Accuracy: what holds

- **Backlinks (B1).** I checked every row of the `docs/README.md` table with a script: each entry
  file links `examples/<tutorial>.ipynb`, and each tutorial links `technical-reference/<entry>`.
  All 22 pairs hold in both directions, so the new sentence "each entry and its tutorials link to
  each other in both directions" is true. `point-treatment-tmle.md:102` has the section "Missing
  outcomes and controlled direct effects", so the survey-nonresponse claim ("gives the estimand
  with missing outcomes") is true.
- **Orphan flags (M4).** None of the seven notebooks still has `"orphan"`.
- **Truths and intervals.** These match the stored outputs:
  - model-based: truth 11.22 lies in 9.51 to 11.82.
  - population-impact: 0.0799 lies in 0.0739 to 0.1173.
  - randomized-pilot: 0.142.
  - schedules: 0.021 lies in 0.019 to 0.023, and 0.073 in 0.062 to 0.087.
  - treatment-rules: 71.7 lies in 69.1 to 74.4, and 3.3 in 1.1 to 4.2.
  - discharge: -15.4 lies in -22.2 to -12.9 (cell output line 664), and -13.0 in -18.1 to -8.2
    (line 1083 to 1085).
  - weekly: IPSI 0.0248 (0.0223 to 0.0273) and 0.0114 (0.0061 to 0.0167). The `always` weekly
    truths 0.178, 0.122 and 0.110 are covered. Win-back week 3 (0.012 to 0.080, against 0.091)
    and the win-back total (0.183 to 0.274, against 0.28) miss, and the `always` total (0.294 to
    0.417, against 0.41) is covered.
- **Navigation offer (P6).** The new text "a bedside transition plan and two navigator contacts in
  the 30 days after discharge" matches `navigation_protocol()`'s version "Bedside transition plan
  and two scheduled navigator contacts within 30 days" (`navigation.py:177`).
- **Rationale wording.** The new `recovery.py` and schedules rationales state consistency
  correctly, and they follow `navigation.py:191` and `:276`. The stored outputs carry the new
  line.
- **P10.** Every stored protocol output now prints "Follow-up starts:". The prose no longer
  quotes "time zero" in weekly (cell 12) or model-based (`protocol-reading`).
- **P7.** The five listed spellings are fixed. msm-projections line 1003 still has "centred",
  but that page is outside the list.

### Unverified

- `docs/development/example-notebooks.md:215`: "on 2026-10-25 the slow tier's test step took 17
  minutes for all seventeen notebooks". Neither the repository nor the plans name a source for
  this. Confirm it against the CI run before merge. If no run can be cited, drop the clause rather
  than leave an unsourced number.

## (2) Meaning lost in the model-based-over-time trims

`protocol-reading`, `interpret` and the `plan` rephrase lose nothing. Three trims drop a fact the
reader needs:

**U1 (MINOR). `assessment-heading`.** The cut removed where the weights come from. The g-formula
does not need offer models to estimate the plan means, so a reader cannot tell what `assess()`
weights with. The code calls `result.assess()` on the g-formula fit. Replace the second sentence
with:

> `assess()` uses the g-formula fit's offer models to count how many patients followed each plan
> and how much weight each would need to stand in for all patients.

**U2 (MINOR). `compare-heading`.** "read from its effects" told the reader that the blip model's
plan means are derived from its effect estimates rather than modeled directly, which matters when
the three columns disagree. Replace with:

> The blip model also reports the two plan means, derived from its effects, so they can sit beside
> both g-formula fits. `check_model()` then tests the blip model against a third method.

**U3 (NIT, optional). `refutation-heading`.** The cut removed the pointer that `refute` also works
on the g-formula fit, one plan mean at a time. A reader adapting the page to the g-formula alone
loses that. If the budget allows, replace the second sentence with:

> They use the blip model because it reports the gain as one estimate; on the g-formula fit,
> `refute(result, ...)` checks one plan mean at a time.

## (3) Writing

**U4 (MINOR). discharge-to-readmission "At a glance".** ", so fewer readmissions" is a verbless
tail and reads as machine-written. The page's conclusion cell already uses "the change is -17.5".
This keeps "-17.5" bound to "change", so the narration test still finds the stored decimal.
Replace

> would change readmission by day 90 by -17.5 per 100 patients (95% confidence interval -22.2 to
> -12.9), so fewer readmissions. In the team program, the offer plus the call changes it by -13.2
> per 100 (95% CI -18.1 to -8.2).

with

> would lower readmission by day 90: the change is -17.5 per 100 patients (95% confidence
> interval -22.2 to -12.9). In the team program, the offer plus the call changes it by -13.2 per
> 100 (95% CI -18.1 to -8.2).

Rerun `test_every_narrated_decimal_matches_a_stored_output` after the change.

**U5 (NIT). Line wraps.** Several edited source lines now run past 100 characters, while the rest
of each notebook wraps at 100. This is the same issue as m11 in round 1. Rewrap:

- population-impact `sensitivity-heading` ("rate compares no options, ... This check bounds")
- randomized-pilot, schedules, weekly and model-based setup cells (the joined seed and version
  sentences)
- sequential-offers backlink line ("entry](...) defines. No study covers ...")
- discharge "At a glance" (the -13.2 and "That second interval" lines)
- model-based `plan` ("score would remove ..."), `compare-heading`, `assessment-heading` and
  `refutation-heading`

**Weekly closing paragraph.** "true effects" appears twice in a row ("so we know the true
effects. A code every week has true effects of ..."). This is acceptable, and I make no change.

The edits add no em dashes, no boilerplate openers, no page narration and no stacked caveats.
The new confounder definition in population-impact ("A missing confounder is an unrecorded factor
that drives both the offer and the outcome") is plain, and it matches the P9 heading.

## (4) What is still undone from P1-P10, B1 and M4

- B1, M4, P1, P2, P5, P6, P7, P8 and P10 are done. P4 and P9 are done within the accepted scope,
  and P8 precision has the accepted deviation.
- **P3 (optional).** Three of the older pages that P3 named, all touched by this commit for
  backlinks, keep the short form:
  - point-treatment-tmle: "The data are simulated, so we know the true effect (0.163)."
  - survey-nonresponse: the same form (0.147).
  - sequential-offers: "The data are simulated; the true win-back effect is 0.072."

  For one closing form across all the pages, append ", and the interval contains it" to each one,
  after you check its stored interval. Each interval sits in that page's estimate cell. I have not
  checked them here, so verify them before you add the clause. This is not required for item U,
  whose scope is the seven new pages.
