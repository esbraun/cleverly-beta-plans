# Review of the X121 part (b) implementation (`treatment-rules`)

Branch `claude/project-thread-q8fmz3`, three commits over `origin/main` (`ffb44290`, `4ce7f81a`,
`2898721a`). Read against `plan-b.md` (Revision 2), `reviews/plan-b-review.md` (with its re-review),
`reviews/ex-treatment-rules.md`, `CLAUDE.md`, `docs/development/example-notebooks.md` and
`docs/development/writing-for-readers.md`.

## What I ran

- `pytest tests/unit/test_documentation_runtime.py -k treatment-rules`: 9 passed (semantics 7.9 s).
- The same with `-m slow` (refit cells): 1 passed, 14.4 s.
- `tests/unit/test_datasets_treatment_rules.py`: 17 passed. Doctests of
  `src/cleverly/datasets/treatment_rules.py`: 3 passed.
- `tests/unit/test_documentation_api.py`, `test_docs_map.py`, `test_documentation_links.py`,
  `test_documentation_prose.py`: all pass. No prose findings on the notebook.
- Probes on the notebook's own namespace (scratchpad `p/probe.py`):
  - On the learned fit, `benchmark`, `evalue` and `marginal_bounds` refuse, and
    `simulated_confounding` runs as a frozen-rule replay.
  - On the `LearnedRuleContrast` fit, `robustness_value`, `omitted_confounding` and
    `simulated_confounding` all refuse ("is not built", X11 (n2)).
  - `CrossFitting(enabled=False)` on the page's pipeline warns and reads `experimental`.
  - `OptimalRuleValue` with `treatment_probabilities={0: "p0", 1: "p1"}` from the true law reads
    `supported` (T46). With estimated chances it reads `experimental`.
  - `refute(tests=("simulated_outcome",))` accepts the regime axis and refuses the learned-rule
    axis ("learned rules have no generated truth yet").
  - `truth["ey_natural_course"]` = 0.67352, so the true gap is 0.0439.
- `nox -s docs` was not run.

Every number the readings quote matches the stored outputs. Every claim I checked against code or
an owning page holds, with the exceptions listed below. Re-review items R1 (0.6735), R2 (route 1:
`__all__`, `docs/api/datasets.md`, `object-index.rst`, numpydoc docstring), R3 (strata fit
restored) and R4 (the curve's values are not pinned; the callback asserts signs and order, which is
robust) are answered, apart from the gaps noted in S2 and S5.

## Blocking

None.

## Should fix

### S1. `make_treatment_rules` now needs pandas, even with `backend="polars"`

`truth["ey_natural_course"]` calls `treatment_rule_value`, which imports pandas and builds pandas
frames for the policy. pandas is not a core dependency (`pyproject.toml` `dependencies`), and
`make_treatment_rules` was pandas-free before this change. In an environment with polars only,
`make_treatment_rules(backend="polars")` now raises `ImportError`.

Fix: compute the value with numpy only. Use the same trapezoid rule over `need` for each value of
`lives_alone`, with `_offer_chance(need, alone)` as the offered share, or add a private
`_policy_value(chance_fn)` that both functions share. Keep the docstring's "by the trapezoid rule"
wording (R1).

### S2. The strata row: no reason for 0.7168, and no label (R3 half-answered)

R3 asked to restore the `strata=` fit "with a note on why the overall value is not 0.7174". The
cell prints an overall 0.7168 beside the page's 0.7174, and the reading gives no reason. Per
`method-evidence/learned-rule-strata.md`, the stratified fit targets inside each group and reports
the overall value as the group-share mixture of the group estimates. One clause covers it.

The strata rows also print no support label, although the reading says "Read the table as options
with their labels". Print `estimate.support.label` (T41.binary, supported) or drop "with their
labels".

### S3. The two "refusals" links point to a page that does not hold either fact

- `rule-sensitivity-reading`: "The gaps of the comparison section ... have no such bound yet
  ([refusals](../technical-reference/scope-and-refusals.md))".
- `refute-reading`: "`cleverly` cannot yet simulate a known value for a learned rule
  ([refusals](...scope-and-refusals.md))".

`scope-and-refusals.md` lists neither refusal. Row 112 covers the learned-value bound's refusals
(repeats, strata, intermediate, benchmark, limits) but not the bound of `ate_learned_rule` beside
comparators. Row 867 is about survival.

- The generated-outcome refusal lives in `validation-methods.md` under "Generated point outcomes"
  (the row "a learned rule | no generated truth | X82").
- The contrast-bound refusal is documented nowhere in the technical reference. It exists only in
  the `CapabilityError` message (X11 (n2)). `validation-methods.md:2290` documents the matching
  `simulated_confounding` refusal (`learned_rule_comparators`) but not the bound.

The writing guide's "Facts a reader page borrows" requires the link to go to the owning page.

Fix:
- Link the "Generated point outcomes" heading for the first fact.
- For the second, either add the refusal to the learned-rule bound table in `validation-methods.md`
  (near "The point bound of a learned-rule value") or link roadmap X11. Adding it is a small edit
  to a technical page, so record it under docs_impact.

### S4. The method-evidence table has one row for the main fit but none for the option fits (plan-review N6)

`example-notebooks.md` ("How we know the method works") asks for "one row for each fit". The page
now fits five more learned-rule configurations, and each prints `supported` from a registered
study, plus `OptimalRuleValue` and the EP curve. The cell replaces their rows with "Each other way
to learn the rule, under 'Go deeper', carries the label of its own study". That sentence is also
odd, because the cell already sits under "Go deeper".

The reader can't find the studies behind those `supported` labels:
- `learned-rule-learners.md` (blip, classifier; calibrated at n = 4,000)
- `learned-rule-ep.md` (EP rule; n = 16,000)
- `learned-rule-split-mean.md`
- `learned-rule-strata.md`
- `learned-rule-stacked.md` (the stacked sentence)
- `learned-rule-optimal-value.md`, whose estimated-g cell is a report with no verdict

Add the rows, each with "other law" and the size where it differs from 2,000. Keep the existing gap
sentence for the curve and the optimal value. You could reword that sentence to "the optimal-value
study reports the estimated-chances case without a verdict", which is more exact than "no
simulation study covers".

### S5. `compare-reading` does not say the rules are the same (S3 of the plan review)

The reading says "The joint fit moves the rules' value slightly, to 0.7176" with no reason. It
never says that the rules are the same as the main fit's. The callback's comment quotes "while the
rules are the same" and asserts it (`np.array_equal` on `regimes.values[:, 1, 0]`), but that text
is not on the page.

Add: "the rules are the same; one correction now targets every option together, which moves the
value in the fourth decimal". A reader who sees 71.7 in At a glance and 0.7176 here otherwise sees
an unexplained discrepancy.

### S6. "The gap over current practice is right when ..." misstates the owner

The estimands guide says "That interval is right when the outcome model is right or the treatment
chances are supplied ... otherwise ... read it as approximate". The reading applies "right" to the
gap itself. Say "Its interval is right when ...". It is a one-word fix, but the condition is about
the interval's coverage, not the point.

### S7. Plan header still says "Docs only" (R2)

The implementation took route 1 (public `treatment_rules_effect`, new truth key). `plan-b.md`
line 4 still says "Docs only, no study". Relabel the plan, and the PR title and body, as docs plus
a datasets helper, as R2 asked.

## Nits

- N1. `optimal-reading`: "It reuses the learned rules' fit" suggests that no refit happens. The
  cell runs a separate `estimate` call that gives identical numbers. The estimands guide words it
  as "The fit and its numbers are the same as above ... only the question changes". Prefer "It
  runs the same fit, so the numbers are the same; only the target changes".
- N2. `effect-curve-heading` says "The EP learner" without saying what EP is. Give it the plain
  name, or describe it ("a learner that fits the effect as a smooth curve ...") and drop the
  acronym on first use. The figure title also says "EP learner".
- N3. Dataset test controls are real but coarse:
  - The natural-course control (a 0.5 offer everywhere, value 0.6643) sits 0.009 from 0.6735,
    about 27 Monte Carlo SEs.
  - The effect control (a sign reversal) is even further off.
  - A closer, more telling control for the effect is the curve for one living situation without
    the average (at need -0.8: -0.158 against -0.149; 4 SE = 0.0028 at n = 1e6). It fails the
    comparison and checks the averaging that the helper adds.
  - For the natural course, a chance that drops `lives_alone` is about 6 SEs away.

  Both tests also draw outcomes with `law._home`, so they check the averaging and integration,
  not the law. That is acceptable, since the truth is defined by the generator.
- N4. `_check_compare` ends with a comment for "as it is here" (the outcome model contains the
  true law) and no assertion. A one-line check would pin it: `law._LAW`'s outcome terms are
  {intercept, need, alone, offer, offer x need}, a subset of the degree-2 interaction-only features.
- N5. `compare-reading` quotes the random-offer gap (2.3) without its interval (0.7 to 3.8), and
  says "so the staff capacity differs". The plan-review N2 point is sharper: the rule needs 0.45
  against the scenario's quarter, so the rule is not feasible under that capacity.
- N6. `rule-options-reading` says each row "learns a different rule". The `repeats=3` row learns
  the same kind of rule and reports a mean over 30 fold rules, a different target. Half a clause
  would cover S7 of the plan review ("say what each row estimates").
- N7. Spelling: "mislabelled" (the simulated-confounding reading) against "mislabels" (interpret)
  and "mislabeled" (`example-notebooks.md`). The page is otherwise American.
- N8. Several edited Markdown lines are wrapped unevenly, some over 100 characters, others
  ending after two words. Examples: the title's "That is 4.8 per" / "100 more ...", the
  `compare-reading` and `method-evidence` lines, and `interpret`'s first line. Rewrap them.
- N9. `simulated-confounding-heading`: "It runs on the random offer, whose chances are known".
  "Known" refers to the regime's own chances, while the fit still estimates the recorded offers'
  chances. "whose offer chances the program sets" is clearer.
- N10. `example-notebooks.md` learned-rule row: you could add that `simulated_confounding()`
  also refuses on a `LearnedRuleContrast` fit (verified), since the row lists the contrast's other
  limit.
- N11. `treatment_rules_effect` (plural "rules") sits beside `treatment_rule_value` (singular).
  `cleverly` keeps no backward compatibility, so renaming it costs nothing now.

## Checks that passed

- Statistical claims:
  - The title's arithmetic: 67.0 is dropped, and 4.8 [2.9, 6.7] comes from the contrast fit.
  - The true gaps are 4.4, 3.2 and 6.5. Each interval contains its truth, and the random-offer and
    no-offer gaps sit 1.1 SE low.
  - The shares are 0.45 and 0.25.
  - The current-practice condition holds here: the generator's law (`offer`, `need`, `alone`,
    `offer x need`) is inside the pairwise-product logistic model.
  - The comparator study's law, learners and random offer match the page.
  - The simulated-confounding reading is consistent with note [2], the sensitivity guide and
    `validation-methods.md`: the treated share is 0.53, so the treatment flips are non-differential
    mislabelling, and the outcome flips are independent noise. The surface runs on the random offer
    only.
  - TR-2 holds: the in-sample warning appears and the fit reads experimental. The fixed-terms mark
    exists (estimands guide, around line 329).
  - The optimal value: experimental with estimated chances and supported (T46) with known ones.
    Its conditions match the estimands guide.
  - EP curve: the claims of no interval, experimental, below the truth at low need, and a zero
    crossing between 0 and 0.1 all match the table and the figure, which draws no band.
  - The stacked report equals the fold-evaluated value at ten folds of 200, and
    `CrossFitting()` defaults to `n_folds=10`.
  - Learned-rule contrasts refuse, with an X11 (c3) row in `scope-and-refusals.md`.
- Callback:
  - Each new assertion pins the text its comment quotes: covers, CI > 0, 4.8 and 4.4, the 0.8 to
    1.4 SE band, the shares, 0.7176 with identical rules, optimal equal to the learned fit, the
    curve's signs and order, true effect 0 at -0.1, 0.7097, the strata values, the stacked
    equality, the four surface cells, the association below 0.05, and 2.4.
  - None is vacuous. The `!=` and `array_equal` checks have real content.
  - `REFIT_CELLS` follows notebook order. The `NARRATION_SOURCES` entries move with the deploy
    paragraph and cover interpret's 2.4.
- Reader rules:
  - The gated measures and prose checks pass.
  - Every new paragraph has at most six sentences.
  - "This page shows one simulated draw" appears once, in `interpret`.
  - The figure has a printed table of seven values beside the true curve.
  - The deploy explanation moved under "Go deeper" and is not in a dropdown (S1 of the plan
    review).
  - "Navigation helps high-need ... ones" is attributed to the simulation.
- Helper docstrings: numpydoc `name : type`, See Also with a description, and a deterministic
  doctest.

## Verdict

**MERGE AFTER FIXES.** The notebook's numbers, callback and main claims are sound, and the
plan-review blockers are fixed. Fix S1 (the pandas regression in a public generator), S2 to S6
(the strata explanation, the owner links, the evidence rows, two short wording corrections) and
S7 (the label) before merging. The nits are optional. After any notebook edit, re-execute, and
rerun the fast and slow `treatment-rules` checks and `nox -s docs`.
