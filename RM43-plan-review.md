# RM43 plan review (rev 1 of the plan, 2026-10-14)

Reviewed: `RM43-plan.md` rev 1 and `reviews/rm43/BRIEF.md`, against cleverly-tmle main bb7a0ce
(`docs/roadmap.md` Future investigations, Eligibility, RM42, RM43, F contracts, red-cell owners;
`natural-extension-verdicts.md`; `architecture-invariants.md#theory-and-comparators`;
`tests/unit/test_documentation_links.py`; `contributing.md#write-documentation`) and the owner's
plan (upload 7a2fb68c, sections B0 and 6).

Verdict: sound structure, no BLOCKER. Three HIGH findings would force rework: one in the
decision rule, two in the deliverables, where the fast suite would fail late.

## What checks out

- Coverage: the grid has 24 rows, and the plan lists all 24. Groups A (8), B (3), C (4), D (5)
  and E (4) partition them with no row missing or duplicated.
- The section 0 record fields match the RM43 contract: base result, each step, verdict, and a
  scoped keep. The three verdicts are the contract's three.
- F2 split, F13/F16 and the research queue all appear. RM43 leaving the roadmap, X-ID
  reservation in TRACKER, and "no study, no capability ships" are correct.
- The source rules (open access, version and locator, no unread citations, abstract-only reads
  carry no weight) match the natural-extension-verdicts precedent.

## Findings

### HIGH-1. The simulated-confounding default adds a keep reason that RM43 does not allow

Plan section 3 reads F8 to F15 and F23 as "definitional" stops. It says that "a design choice
with no base result stays". The RM43 verdict table keeps a row only when "new identification,
regularity, or asymptotic argument" is needed. `architecture-invariants.md#theory-and-comparators`
blocks a claim only for those three kinds. Eligibility says a natural extension "does not need a
separate published theorem for each composition". It also puts the burden on an objection. A
choice of perturbation law (row-level or cluster-level latent, a logit-scale outcome perturbation,
a categorical latent) is none of the three kinds. The surface makes no inference claim. Its
published base already exists: the shipped surface (DoWhy, Imbens 2003, Carnegie et al. 2016).
The brief repeats this rule ("say whether a published construction defines the law"). So group A
would likely return eight keeps that a reviewer applying the RM43 text would reject.

Fix. Replace the default with a per-sub-claim test, in both the plan and the brief:

| case | verdict |
| --- | --- |
| the perturbation breaks identification of the refit target, such as F12, where a treatment perturbation breaks MAR given the perturbed treatment | keep, kind "identification", quoting the step that fails |
| a well-posed law exists once the caller declares it, such as a cluster-level vs row-level latent (F9), a declared outcome link for a bounded outcome (F23), a stored weight model (F11) | move. The readiness is "no new theory" or "natural extension" from the shipped surface. The contract requires the caller to declare the law, and the result names it. Silently substituting a law stays refused as a different-estimand refusal (the existing "do not reuse a binary flip by choosing two arm codes" sentence) |
| no law can be written without a new argument | keep, naming the kind |

State that interpretation of the strength parameter is a documentation requirement of the moved
contract, not a theory gap. The exception is when that interpretation needs an identification
result.

### HIGH-2. The plan omits the red-cell owners and the inference-status registry

Several F rows are wired into gated tables. A move, a split or a heading rename fails the fast
suite in places the plan does not list.

| coupling | where | what breaks |
| --- | --- | --- |
| red-cell owner ids `F18`, `F19`, `F27`, `F28` | roadmap "Red-cell owners" `id` column; `tests/studies/evidence/red_cells.py` `CLAIMS` and `_OWNER_ANCHORS` (anchor slugs of F18, F19, F27); generated `method-evidence/red-cells.md`; `RED_CELL_OWNER = "F19"` in two study modules, which `test_ctmle_oat_per_arm*_study_design.py` asserts | `test_red_cell_ledger.py` fails on an owner the id column does not list. A heading rename breaks the generated anchors |
| `reopened_by` of `working_mechanism_plugin` (F18), `generated_design_plugin` (F19), `estimated_weight_plugin` (F5), `few_cluster_plugin` (F28), `constant_node_plugin` (F31) | `src/cleverly/_inference_status.py`; `data/weighting.py:631` | `test_inference_status_registry.py` requires "`<id> in docs/roadmap.md`" in the reason, "`<id> in the roadmap`" in the note, a `### <id>.` heading, and `[<id>](` in the `inference.md#inference-status` table. `test_estimated_weight_status.py` reads the same record |

Fix. Add a Step D item "owner and status migration" that does the following:

- Owner ids are labels: `RM18-*` owners have no heading. Keep `F18`, `F19`, `F27` and `F28` as
  owner ids even when the row moves, and only repoint `_OWNER_ANCHORS` and the owner table's
  acceptance links. The alternative is to rename the id across all five places in one commit.
- For a moved or split row named in `reopened_by`, change the record, its reason and note text,
  and the `inference.md` table row together.
- Regenerate `red-cells.md` with `python -m tests.studies.evidence.red_cells`. This reads
  committed results, so it changes no study result.
- Keep the headings of kept rows unchanged. Rescope the grid cells and the contract body only.
  Otherwise list every `roadmap.md#f..` link (about 23 docs files hold one) in the change.
- Do not edit committed manifests that say "F19". They record the run. No test compares them to
  the roadmap.

### HIGH-3. The F2 split misreads what F2 guards today

Plan section 3 says the ordinary full-estimator bootstrap "already shipped" and leaves the stop.
But the only refusal that cites F2 refuses an ordinary bootstrap. `src/cleverly/estimators/tmle.py:2219-2223`
refuses `n_bootstrap > 0` on the missing-outcome natural-course and stacked CV-TMLE contract with
"no audited bootstrap result covers this fit (F2 in docs/roadmap.md)". `scope-and-refusals.md:141`
links that refusal to F2. That is a full-refit bootstrap gap on one configuration, not a targeted
bootstrap. Separately, the cross-fitted and cluster bootstrap kinds stay diagnostic under the
`X20-bootstrap` owner (`LICENSED_BOOTSTRAP_DESIGNS`, rule 3). That is an evidence gap, not F2's.
The two other F2 mentions (`inference/bootstrap.py:13`, `estimators/base.py:1655`) are naming
comments only.

Fix. In the plan and the group D brief, split F2 into the sub-claims below.

| sub-claim | expected handling |
| --- | --- |
| (a) the full-refit bootstrap on the configurations that refuse it today (the `tmle.py` site; grep for others) | re-cite to an evidence or licensing row (with the X20 licensing rule), or state the missing piece |
| (b) the diagnostic cross-fit and cluster kinds | already owned by `X20-bootstrap`. Note it and do not duplicate |
| (c) a targeted bootstrap in the sense of Coyle and van der Laan, and Cai and van der Laan for HAL-TMLE | a construction exists in print, so the verdict turns on whether it covers the package's estimator. It does not turn on whether "no published construction exists" |

### MEDIUM-4. The evidence-only default misquotes the rule and over-generalizes F28

The reason given ("a missing comparator never keeps an item here") concerns comparators, not
registered measurements. The correct basis is the RM43 keep criterion and "Reading a gap
correctly": the grid holds missing theory only. F28 is also not uniformly evidence-only. Its table
mixes the following:

- measurements: 4 to 9 clusters, cross-fitted `LTMLE` at 4 to 19, and few clusters per fold;
- constructions: a small-sample reference other than $t_{J-2}$, a cluster-size-weighted
  fold-evaluated point, a calibrated cross-fitted `DRTMLE` cluster variance, and an interval below
  4 clusters.

F27's `weak_blip` row ("no missing result") is evidence-only too, while its exceptional-law row is
an adaptive-optimum inference keep.

Fix. Cite the right rule. Split F28 and F27 per sub-claim. A construction needs an acceptance
route like any move: for example, the weighted fold average is linearity plus a cluster as the
unit. A measurement moves with its registered study as the contract's evidence. Give each
evidence row a milestone ("after beta" unless a beta row needs it).

### MEDIUM-5. "Later beta work" for a kept F13/F16 contradicts the grid's meaning

The grid holds hard stops that no milestone can schedule. "Later beta work" is a milestone (B5).
The owner's reason, "scenario replay and causal bounds need distinct meanings and evidence",
suggests that the owner expects both to become work items.

Fix. Give F13 and F16 ordinary verdicts. If one moves, place it in B5 per the owner's plan. If one
stays, do not put a milestone in the grid. Record the owner's placement in the verdict page, and
raise it as a handoff question. F16 likely splits:

| F16 part | possible route | open question |
| --- | --- | --- |
| sample ICE or IPW point estimates of Tan's (2025) bound functionals | plug-in | whether that needs any new argument |
| an interval | the chain rule, if the bound is a smooth functional | a sup or inf makes it non-regular |

Brief group B accordingly.

### MEDIUM-6. The RM42 boundary is not stated

RM42 (TRACKER row 17, not started) owns the experimental status, the reason codes and the support
rows. RM43 must not add any of them. Several likely moves have a natural public form as
"experimental": the F19 plug-in interval, F16 point estimates and F31. A dossier that proposes
the experimental status would invite scope creep.

Fix. Add a plan rule with three parts:

- A moved row's contract may say "status: experimental once RM42 (a) lands" and list RM42 as a
  dependency.
- RM43 rewrites a refusal message only to change its roadmap citation, and it keeps the failed
  condition and the alternative.
- RM43 adds no reason code, no status record and no support row.

Tell the agents the same, so their "Action" fields do not specify reason codes.

### MEDIUM-7. The citation inventory is incomplete, and three tests are hard-coded

Plan section 1.3 says `test_documentation_links.py` "already checks that cited IDs exist". Its
`ROADMAP_CITATION` regex matches only the form `docs/roadmap.md F12`. Other forms are not checked
by that test:

- "`F21 in docs/roadmap.md`" (`tmle.py:1962`, `interventions/learned.py:94,98,366,404`);
- "`(F2 in docs/roadmap.md)`" (`tmle.py:2222`);
- the `_inference_status` reasons (HIGH-2);
- code comments (`drtmle.py:519` F11).

Some refused rows name no ID in code at all: F10, F23, F16 and F7. F3 appears only in tests. Three
assertions are literal:

- `test_the_evalue_refusal_cites_a_roadmap_item_that_exists` expects `["F25"]`;
- `test_the_plugin_limit_refusal_cites_a_roadmap_item_that_exists` expects `["F26", "X26"]`;
- `test_every_roadmap_item_a_refusal_cites_exists` asserts `len(cited) >= 6` over the
  simulated-confounding rule table.

If several simulated-confounding rows merge into one new X row, the last count can drop below 6
and trip the negative control.

Fix. Step D starts from a grep inventory of all forms:
`rg -n '\bF(2|3|5|6|7|8|9|1[0-3]|15|16|17|18|19|21|22|23|25|26|27|28|31)\b' src tests docs README.md`.
For every hit, record keep, re-cite or delete. Update the literal assertions. If the count of
distinct cited items falls, lower the negative control to the new true count with a comment.

### MEDIUM-8. The brief needs fields that make verdicts checkable

An Opus high reviewer can check the verdicts only if each dossier states the following:

- **Refusal.** The verbatim refusal or status text, with `file:line` at bb7a0ce, for every site.
  This includes non-roadmap-citing sites, and the red-cell `CLAIMS` and `reopened_by` records that
  name the row.
- **Search log.** For every "no objection found" or "no source supplies it", the queries, the
  indexes (arXiv, Google Scholar, PubMed) and the date. Without it, a keep or a move cannot be
  audited for absence of evidence.
- **Step map.** For a move, a fixed table with one line per step: the step, the standard-step row
  name exactly as Eligibility spells it, and why the base result's remainder still applies. For a
  keep, name which of the six natural-extension conditions fails.
- **Earlier reads.** Reconcile with the prior first-hand reads in `references.md` and
  `natural-extension-verdicts.md`, and flag any contradiction.
- **Summary table.** The fixed columns of the summary table, so the synthesis can diff the five
  files.

Also tighten Step C. The reviewer checks every move's base locator, because a move creates a
contract. It checks a sample of the keeps' objection quotes. The plan now says "a sample of
locators" for all of them.

### LOW-9. The research-queue column conflates kinds

"Identification, regularity or asymptotic" is one value in plan section 1.2. Make it three values,
plus interference, adaptive-optimum inference and arbitrary dependence (RM43's queue). No row in
the queue may carry "evidence" or "definitional". Those rows move (HIGH-1, MEDIUM-4).

### LOW-10. Housekeeping for the new page and RM43's exit

- Add `hard-stop-review` to the toctree in `technical-reference/index.md` (line 70). Add a sentence
  beside the natural-extension one (line 45).
- Add the page to the `docs/README.md` source map if that map lists technical-reference records.
- Add each new first-hand read to `references.md`, with the version and locators. That page records
  each first-hand read, as `natural-extension-verdicts.md` "The terms" says.
- When RM43 leaves, add the pinned-commit record sentence at the top of `roadmap.md`, as X18 and
  RM40 have. Delete the B0 grid row. Rewrite the Future investigations intro sentence that cites
  RM43.
- Make the verdict page say that a verdict is not a capability, as `natural-extension-verdicts.md`
  does.

### LOW-11. Scope F7 as the owner's plan does

Owner section 6: "customer trajectories and dependent calendar series are different sampling
models". Whole-trajectory folds already ship as iid units, and whole-cluster folds also ship. So
the F7 stop should name dependent calendar or series data only, with the kind "arbitrary
dependence". Put this in the group D brief.

### LOW-12. The re-read burden on F18 and F19

F18 and F19 cite about 20 audited sources. The brief requires all of them to be re-read, which
may starve the 2023-2026 search. Require first-hand re-reads of the load-bearing sources:

| row | load-bearing sources |
| --- | --- |
| F18 | Ju, Benkeser and van der Laan (2020), Theorem 1; van der Laan et al. (2026), arXiv:2501.11868v3 |
| F19 | Benkeser, Cai and van der Laan (2020), Theorem 1 and condition (v); DOPE |

Allow the others to be listed as "repo audit, not re-read", with no new weight. This keeps the
rule "never cite unread material".
