# X42 plan: applied tutorials for sequential offers and sequential pricing (rev 2)

Owner: cloud:eimhlw. Roadmap: `docs/roadmap.md` "X42. Applied tutorials for offers and pricing"
(B3). Readiness: no new theory. Base: cleverly-tmle main 1dd77126 (X41 merged as #309).

## 0. What the roadmap asks

| tutorial | required content |
| --- | --- |
| sequential customer offers | categorical and dynamic rules, randomized offers, treatment-confounder feedback, censoring, and paired policy comparisons |
| sequential pricing | continuous modified treatment policies, support boundaries, price-induced engagement changes, and contrasts against a declared reference policy |

Both tutorials must state time zero, eligibility, treatment versions, available history,
confounders, outcome horizon and interference assumptions; use synthetic laws with known truth,
and a held-out applied pilot where data access permits; explain when TMLE, `SDR`, g-computation
or IPW is appropriate and why their answers can differ; keep the stagewise support and truncation
diagnostics, and label a truncation curve as a descriptive estimator change.
Acceptance: both notebooks execute in the documentation build.

"Execute in the documentation build" maps to this repository's notebook contract: `docs/conf.py`
sets `nb_execution_mode = "off"`, so a notebook executes through `scripts/execute_notebook.py`, carries the
execution stamp (`tests/notebooks.py`), and runs at its documented size in the bounded runtime
gate of `tests/unit/test_documentation_runtime.py`, with a semantics callback in
`tests/unit/tutorial_semantics/`. `nox -s docs` builds the rendered pages with `-W`.

## 1. Split and order

| PR | content | dependency | starts |
| --- | --- | --- | --- |
| X42a | sequential customer offers tutorial, its dataset generator, protocol and truth | X38 (#297), X41 (#309), both merged | now |
| X42b | sequential pricing tutorial, its generator, protocol and truth | X40 (declared `Support`, `dose_atoms`, outcome `q_bounds` rule R-f1, data-tuned caps) | after X40 merges; the generator and the law can be drafted on X40's branch meanwhile, never merged first |

Each PR removes its half of the X42 roadmap section; X42b deletes the section and the grid row.
No registered study: neither PR changes an estimator or makes a new method claim (section 6).

## 2. X42a: sequential customer offers

### 2.1 The applied question and protocol

A subscription retailer sends one weekly offer for three weeks: no offer, a 15% discount, or free
shipping. The CRM randomizes the offer each week with logged probabilities that depend on the
customer's engagement tier (a contextual randomized design, so the treatment mechanism is known).
Engagement responds to earlier offers and drives later offers and the outcome: a time-varying
confounder affected by earlier treatment. Customers who withdraw tracking consent or close the
account before week 4 are censored. The outcome is a full-price purchase in week 4.

Question: what share would make a full-price purchase in week 4 under each declared offer policy,
and which policy beats which?

`offers_protocol()` (new, `cleverly.datasets.offers`) returns the `StudyProtocol`:

| field | value |
| --- | --- |
| target population | active subscribers at the start of the campaign window |
| eligibility | active subscription; marketing consent; at least one prior order |
| time zero | the first weekly send, after the week-1 engagement score and before the first offer |
| strategies | no offers; discount every week; free shipping every week; "win-back": discount when not engaged, otherwise no offer; "win-back then ship": discount when not engaged, free shipping when engaged |
| versions | the declared offer templates (15% code, free-shipping code), one send per week, each code valid until the next send |
| outcome / horizon | a full-price order (no code redeemed) in week 4 |
| intercurrent events | consent withdrawal or account closure before week 4: censoring under the hypothetical strategy (purchase had tracking continued), MAR given recorded history; a redeemed code in week 4 counts as no full-price order |
| interference unit | individual customer (one account per customer; shared-household accounts excluded by eligibility) |
| assumption rationale | randomization with logged probabilities gives sequential exchangeability for the offers; the recorded history (tenure, engagement each week) covers the measured causes of consent loss; per-customer codes support no interference |

### 2.2 The synthetic law (exact truth)

Generator `make_sequential_offers(n, *, seed, backend, policy=None)` returns a **long panel**
(one row per customer and week, the X38 layout) and a truth dict. Variables, for t = 1, 2, 3:

| variable | law |
| --- | --- |
| `tenure` | N(0, 1) baseline |
| `engaged` (L_t, binary) | L_1 ~ Bern(expit(0.2 + 0.5 tenure)); L_{t+1} ~ Bern(expit(-0.4 + 1.2 L_t + 0.9 [A_t = discount] + 0.5 [A_t = shipping] + 0.3 tenure)) |
| `offer` (A_t) | logged randomization: engaged (none 0.40, discount 0.25, shipping 0.35); not engaged (none 0.30, discount 0.45, shipping 0.25). Columns `p_none`, `p_discount`, `p_shipping` hold the logged probabilities |
| `active` (C_t) | Bern(expit(2.6 + 0.8 L_t + 0.3 tenure)) after the decision; a 0 ends the trajectory |
| `full_price` (Y) | Bern(expit(-0.6 + 0.9 L_T' + 0.4 tenure - 0.35 D + 0.5 L_T' * tenure)) with L_T' the week-4 engagement drawn from the L_{t+1} law at t = 3, and D the number of discounts received (discount fatigue) |

The coefficients above are a starting point; the implementer tunes them (with the plan reviewer's
constraints below) and records the final values in the generator docstring. Design constraints:

1. The win-back rule beats both static discount and no offers; static discount beats no offers at
   week 4 through engagement but loses through fatigue, so the ordering is not monotone in the
   number of discounts (the tutorial's applied point).
2. The interaction `L * tenure` makes a main-terms outcome `GLM` misspecified, so
   `SequentialGComputation` with main terms has a visible bias at the tutorial's seed and size,
   while IPW with the logged probabilities and the doubly robust fits do not. The tutorial
   states that one seed is an illustration, not evidence.
3. Every static plan keeps at least 1.5% of customers following it through week 3 at the
   documented n, so the support table shows thin but usable support; the dynamic rules keep
   far more. The smallest cumulative logged probability is recorded so the tutorial passes
   `g_bounds=(lower, 1)` with a lower bound below it (the fit refuses truncation of a declared
   design mechanism; probe in section 7).
4. Exact truth: enumerate the binary engagement path and the offer path (3^3 x 2^4 cells) and
   integrate `tenure` by Gauss-Hermite quadrature (48 nodes, the `longitudinal_truth` pattern).
   `offers_truth(plan)` returns the week-4 mean under each named plan and each contrast against
   no offers; the truth dict uses the result keys the fit reports (`ate_regimen[d vs none]`).
   Censoring is absent under the intervention (hypothetical strategy).
5. `policy=` draws a **held-out pilot**: a fresh cohort in which the CRM deploys one named plan
   and every customer stays tracked (a consented pilot panel). Its sample mean is an unbiased
   check of the plan's value, independent of the estimation sample.

### 2.3 Notebook outline (`docs/examples/sequential-offers.ipynb`)

| step | content | shows |
| --- | --- | --- |
| 1 | setup, version print | reproducibility |
| 2 | draw the long panel (n about 12,000), read it with `LongPanel` (unit, time, treatment, baseline, time_varying, censoring, outcome, `treatment_probabilities=`) | customer data arrives long; logged probabilities become the known mechanism |
| 3 | association first: engagement responds to offers and drives later offers; crude complete-case comparison vs truth | treatment-confounder feedback; censoring bias of complete cases |
| 4 | `offers_protocol()` summary, field-by-field table (time zero, eligibility, versions, history, confounders, horizon, interference) | the roadmap's required statements |
| 5 | design and identification: plans as label tuples and `DynamicRegimen` + `each_node`, `rule_kind="known"`; `identify().summary()` | categorical static plans and dynamic rules |
| 6 | estimate with `LTMLE` (cross-fitted, explicit seeded logistic/linear learners, `g_bounds` below the smallest logged cumulative probability); compare with truth | the main estimate |
| 7 | paired policy comparison: win-back vs discount-every-week via `result.contrast` on the joint influence curves, against the unpaired interval that ignores the shared sample | paired comparisons |
| 8 | four estimators side by side: `LTMLE`, `SDR` (`method="sdr"`), `SequentialGComputation` (main-terms `GLM`), `SequentialIPW` (logged probabilities, estimated censoring) | when each is appropriate and why they differ (table: what each reads, its consistency condition, its interval status) |
| 9 | stagewise support: `result.diagnostics.support()` (followers, max weight, effective n by node) for static vs dynamic plans | thin support of static plans |
| 10 | truncation curve: `truncation_curve(bounds=[...])` with a header line that it is a descriptive estimator change, not a sensitivity interval or a preferred bound | the roadmap's label |
| 11 | held-out pilot: draw a pilot cohort under the win-back rule, compare its observed share (binomial interval) with the estimate | the applied pilot, done synthetically because no real data access exists |
| 12 | what to report, and where the assumptions can fail (unlogged probabilities, consent loss that depends on unrecorded intent, household sharing) | the applied checklist |

Runtime budget: every fit uses explicit seeded learners (no default Super Learner); total
execution at the documented size under 90 s on one core, so the bounded gate stays in the fast
tier. Step 10 needs learners that declare `random_state` (replay rule).

Showcase rule: the notebook shows working workflows only. Refusals that matter (IPW of a modified
treatment policy is X42b's; truncation of a declared design mechanism) are stated in prose with a
link, never executed.

### 2.4 Code and docs (X42a)

| file | change |
| --- | --- |
| `src/cleverly/datasets/offers.py` (new) | `make_sequential_offers`, `offers_truth`, `offers_protocol`, and the plan definitions as module constants (`OFFER_LEVELS`, `OFFER_PLANS`, `win_back`/`win_back_ship` rule functions) so the notebook, the truth and the tests read one definition; numpydoc with Examples (fast, small n) |
| `src/cleverly/datasets/__init__.py` | export the new names |
| `docs/api/datasets.md` | list the new functions |
| `docs/examples/sequential-offers.ipynb` | the tutorial, executed with `scripts/execute_notebook.py` |
| `docs/examples/index.md` | a second-program section: "Applied tutorials: a subscription retailer", with the X42a row (X42b adds its row) |
| `tests/unit/tutorial_semantics/sequential_offers.py` | the semantics callback: protocol fingerprint, identification metadata, the narrated relations (win-back > discount-every-week in truth; static plans' effective n below the rules'; the pilot interval contains the pilot truth), narrated decimals vs stored outputs |
| `tests/unit/test_documentation_runtime.py` | register the tutorial where the module requires it (Shrink rules, PRELUDES if needed) |
| `tests/unit/test_datasets_offers.py` (new) | truth by enumeration+quadrature vs 10^6-draw Monte Carlo of the intervened law (each plan, agreement within 4 MC SE plus a named floor); the generator's logged probabilities equal the law's; long-panel shape and refusal-free `LongPanel` read; `policy=` pilot draws follow the plan and have no censoring; a deliberate-mutation control: the truth of the win-back rule changes when the rule's sign flips (CLAUDE.md nonzero witness rule) |
| `docs/user-guide/longitudinal.md` | one sentence and link from "Read a long panel" and "Report the sequential baselines" to the tutorial |
| `docs/technical-reference/sequential-baselines.md` | a link from "What this solves" |
| `docs/roadmap.md` | X42 section keeps only the pricing row; grid row text unchanged until X42b |
| prose | `python -m tests.prose`, judge each finding, `--update`, `tests/prose-report.md`; `nox -s docs` |

### 2.5 Checks before the PR

ruff format/check over the tree, mypy, the fast suite (`-n 2`, background), `python -m
tests.prose`, `nox -s docs`, `python scripts/execute_notebook.py docs/examples/sequential-offers.ipynb --check`.

## 3. X42b: sequential pricing (outline; detailed after X40 merges)

| element | plan |
| --- | --- |
| law | X40's law P (S2 `mtp-pricing`): price feedback into engagement, declared support `[4 + 2 L_t, 8 + 2 L_t]`, revenue `R = Y A_tau` on `[0, 10]`; tau = 2 or 3 for quadrature truth; generator `make_sequential_pricing` in `cleverly.datasets.pricing`, sharing the law code with X40's study module if X40 places it in the package, else a re-implementation checked against X40's quadrature truth |
| policies | natural course as the declared reference; "up 12%" `Scale(1.12)` capped at the declared upper support; "down 15%" floored at the lower support (two pieces); each with its binding share printed |
| support | X40's declared `Support` per node, its pre-fit check, the support report's declared-support count; a recorded price point declared with `dose_atoms` if the law has one |
| estimators | `LTMLE` and `SDR` (density route, explicit learners); `SequentialGComputation` under the MTP; IPW stated in prose as unavailable for an MTP (a density ratio is needed), with a link |
| outcome | revenue with `q_bounds=(0, 10)` (R-f1) and purchase as a second outcome |
| fixed price paths | prose: a fixed path is not pathwise differentiable; show the categorical-grid alternative (price tiers as a categorical node) as a working example |
| pilot, diagnostics, protocol | as X42a: held-out pilot under the deployed policy, stagewise support and density-ratio diagnostics, truncation curve labelled descriptive |

## 4. Theory and evidence

No new estimator, interval or status. Every interval the tutorials print comes from a shipped
method under its own evidence page; the tutorial links the page beside each method. The
statements "TMLE and SDR are doubly robust", "IPW reads only the mechanisms", "g-computation's
interval holds only with correct GLMs" are quoted from `sequential-baselines.md` and
`longitudinal-tmle.md`. A single seeded draw is never presented as coverage evidence
(`tests/unit/test_documentation_runtime.py` docstring; architecture invariants).

Linear-remainder check: no interval is shipped or changed, so not applicable.

## 5. Model and review steps

| step | who |
| --- | --- |
| plan review | Opus medium agent |
| implementation | Sonnet (high at most) agent, in this thread's clone |
| implementation review | Opus medium agent |
| pre-queue study design review | not needed: no registered study |

## 6. Why no registered study

The truth functions are checked by fast exact-law tests (enumeration vs Monte Carlo). The
tutorials make no method claim beyond the shipped evidence pages. A study would measure a shipped
estimator on one more law, which the roadmap row does not ask for.

## 7. Probes already run (2026-10-15, main 1dd77126)

A prototype long panel (4,000 customers, three weekly three-level offers, logged probabilities,
consent censoring, a win-back rule) ran `LTMLE`, `SDR`, gcomp and IPW through `study.estimate` with
`n_folds=2` in under 0.4 s each. Findings: (i) a declared mechanism whose cumulative probability
falls below `g_bounds`' default 0.01 raises `CapabilityError`, so the tutorial passes a lower bound
below the smallest logged cumulative probability; (ii) `truncation_curve` refuses learners without
`random_state`; (iii) `RegimeContrast` reports contrasts against the reference only, so the paired
comparison uses `result.contrast` on two reported contrasts.

## 8. Rev 2: dispositions of the plan review (X42-plan-review.md, verdict revise)

Every finding is adopted. Where this section conflicts with sections 2 to 7, this section wins.

| finding | disposition |
| --- | --- |
| B1 g-computation shows no visible bias | Option 1 (the correct reading of this design). The notebook narrates that the four estimators agree on this randomized design, and states the condition: the logged probabilities depend only on recorded strata that every main-terms model includes, so the untargeted plug-in nearly solves the efficient score. Why answers *can* differ is taught by a table of what each estimator reads and its consistency condition, by the interval widths printed on this draw (IPW wider), and by citing the registered negative control `misspecification_control` on law X of `sequential-baselines` (method-evidence page, line 77). Constraint 2 and the outcome interaction requirement are dropped. No method property is narrated from one draw |
| M2 ordering | Constraint 1 becomes inequalities on the exact truths: win-back minus none >= 0.05 and win-back minus discount-every-week >= 0.08. Structure change: fatigue counts discounts sent to engaged customers (or another structure the implementer finds, recorded with its probe). The ordering is narrated from truth; any fitted relation is narrated "on this draw" unless a 60-draw sweep holds it on >= 90% of draws (`UNPRINTED_DECIMALS` with the probe). Free shipping's place in the ordering is narrated as the law gives it |
| M3 truncation | The declared-mechanism fit shows no truncation curve. A secondary "logs unavailable" analysis estimates the offer mechanism (no `treatment_probabilities=`, seeded learners) and runs `truncation_curve`, labelled as a descriptive estimator change, not a sensitivity interval or a preferred bound. The inconsistency (curve replays bounds the fit refuses on a declared design) is reported to the coordinator as a candidate remediation row; X42 does not fix it |
| M4 notebook contract | `docs/development/example-notebooks.md` governs: its cell outline with ids (`title`, `plan`, `setup`, `data`, `association`, `protocol`, `identify`, one id per fit, `failure-mode`, `assessment`, `sensitivity`, `trust`, `where-next`), 60 s budget, "What this output tells you" after each code cell, printed narrated decimals, the helper and data-step table rows, and its "Convert a tutorial" steps including the line-ending check. Sensitivity: the guide's longitudinal row (refit without one recorded covariate at a time, a benchmark, not a bound), aimed at consent-loss censoring, which is the assumption at risk; offer exchangeability holds by design and the notebook says so. Trust step: cite `known-node-mechanisms-ltmle` and the SDR known-mechanism tests with law, nuisance construction, outcome type, fold layer, role, and say they do not cover three levels, three nodes or `n_folds=2`. The `test_documentation_runtime.py` edit is removed; the only registration is `tests/unit/tutorial_semantics/sequential_offers.py` |
| M5 examples contract | Edit `docs/README.md` (the contract: the navigation program plus the applied commercial pair X42 requires; recount), `docs/examples/index.md` (scope "one program" and "observational assignment" to the health program; new section with the four columns; toctree entry), and reverse links from `sequential-baselines.md` and the known-node-mechanisms section of `longitudinal-tmle.md` |
| M6 fast-test gap | Add exact-law fast tests: `SequentialIPW` with a declared three-level factor and estimated censoring `GLM` equals the g-formula on an exact law and equals IPW with a learner returning the declared values; a mutation control where a wrong declared column moves IPW; the same equality for `SequentialGComputation` with declared factors (the factor enters only diagnostics) |
| M7 censoring | Censoring is tracking-consent withdrawal only (MAR given recorded history). Account closure is excluded by eligibility for the three-week window (a closure-free window is a stated population condition), so the law has no closure. Each code expires at the end of its week, so no code is redeemable in week 4 |
| m8 pilot | Called a "synthetic deployment check"; the notebook and PR state that no applied data access exists, so the roadmap's applied pilot condition is unmet. The fit reports the win-back level (`RegimeMean` or the level key); comparison on the difference with SE sqrt(se_fit^2 + se_pilot^2); the consented, loss-free pilot panel is stated as a design condition |
| m10 history and confounders | Print `study.data.history_names(t)` for t = 1..3, name the confounders in `assumption_rationale`; the callback asserts the printed history |
| m11 probe statements | `g_bounds`: default `(0.01, 1)` runs while every per-node probability product stays above 0.01; keep it so; measure and record follower shares after retuning |
| m12 roadmap | X42a leaves the anchor heading unchanged; X42b rewrites the X68 link at roadmap line 940 and line 111 |
| m13 truth witnesses | Mutation controls of the truth computation that the Monte Carlo comparison must reject (> 4 MCSE): rule read on L_{t-1}; week-3 discount dropped from the fatigue count; censoring weighting in the truth. Draw count chosen so the comparison runs in seconds |
| N14 | 2^4 engagement paths for deterministic plans, `hermegauss` as `longitudinal_truth`; LTMLE vs SDR agreement explained (both consistent with declared offer factors; the difference is the targeting step); not added to `GENERATORS`; listed in `docs/api/datasets.md`; no `EXAMPLE_TARGETS` change; X42b gets its own plan review after X40 merges |
