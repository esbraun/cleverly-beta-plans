# RM43 plan: review of the inherited hard stops (rev 2, 2026-10-14; remediates RM43-plan-review.md)

Row: TRACKER order 18, milestone B0. Contract: `docs/roadmap.md` section "RM43. Review of the
inherited hard stops" on cleverly-tmle main bb7a0ce (#296). Owner's source: Eric's
BETA_ROADMAP_UPDATE_PLAN.md (project upload 7a2fb68c), section B0 and the reorganization table of
section 6 (F2 split; F7 later dependence work; F13/F16 later beta work).

## 0. Scope

The future-investigations grid (`docs/roadmap.md`, "Future investigations") has 24 rows:
F8, F9, F10, F11, F12, F13, F15, F23, F25, F26, F2, F16, F3, F5, F18, F19, F21, F22, F6, F17,
F7, F27, F31, F28. RM43 reads each one under the current Eligibility rule (three acceptance
routes; a missing comparator is never a gap; a comparator never lifts a stop) and records:

| field | content |
| --- | --- |
| claim | the exact method, configuration or inference claim the row stops. A row with several sub-claims is split, one verdict each |
| refusal | what the package does today: the raising function, the message's roadmap citation, the pinning test |
| sources read | first-hand reads with exact locators and the version read (DOI version preferred; arXiv version named when used). Abstract-only reads are labelled and carry no verdict weight |
| base result and steps | for a move: the published base and each step, mapped to the standard-step table |
| objection | for a keep: the source that records a step as open or defective, or the argument of a new kind that is needed, named by kind (identification, regularity, asymptotic) |
| verdict | one of the three RM43 verdicts |
| action | for a move: the new main-roadmap row (milestone, readiness label, contract, evidence) and the refusal change; for a keep: the scoped stop |

Out of scope: implementing any moved capability. A move creates a main-roadmap row with a
contract; implementation is that row's own work and its own PR. RM43 changes no estimator
behaviour and no registered study.

## 1. Deliverables (one cleverly-tmle PR)

1. **Verdict page** `docs/technical-reference/hard-stop-review.md`, in the technical-reference
   toctree beside `natural-extension-verdicts.md`. Tables: the verdict table (one line per
   sub-claim), the sources table, and the inherited conditions of each moved part. Uses the same
   terms as the natural-extension verdicts page and links to it.
2. **Roadmap** `docs/roadmap.md`:
   - each moved sub-claim becomes a main-roadmap row with a new ID (reserved in TRACKER), a
     milestone and a readiness label from the Classify table, and a contract section;
   - each kept row's grid text is rescoped to the unsupported claim only, and its contract section
     cites the review page;
   - the grid becomes the research queue the RM43 contract asks for, with a column naming the kind
     of missing argument (identification, regularity or asymptotic; interference; adaptive-optimum
     inference; arbitrary dependence);
   - RM43 leaves the roadmap (delivered rows leave), and every link to its anchor is updated.
3. **Refusals.** For each moved or rescoped row whose refusal cites the F ID: the message cites
   the new row and keeps its failed condition and alternative. Each changed refusal gets a pre-fit
   test that pins the message (RM43 acceptance). `tests/unit/test_documentation_links.py` already
   checks that cited IDs exist. No refusal is lifted, because no capability ships in RM43.
4. **Cross-references** in technical-reference pages, the natural-extension verdicts page and
   `_inference_status.py` that name a moved F row.
5. Prose ledger (`python -m tests.prose`, `--update`, judged findings), `nox -s docs`, ruff, mypy,
   fast suite.

## 2. Method

**Step A: source reads (parallel, Opus medium subagents, read-only on cleverly-tmle).** Five
groups, each writes `reviews/rm43/<group>.md` in the plans repo with one dossier per row, using the
fields of section 0:

| group | rows | main sources to read first-hand (agents extend the search) |
| --- | --- | --- |
| A simulated confounding | F8, F9, F10, F11, F12, F13, F15, F23 | DoWhy at the pinned commit and current release (`add_unobserved_common_cause`, any categorical or clustered branch added since); Carnegie, Harada and Hill (2016, JREE) and `treatSens`; Dorie et al. (2016, Stat Med); Imbens (2003); Hartman and Huang (2024); Tan (2025); any published law for a bounded outcome (for F23), a categorical treatment (F8), or a time-indexed latent (F13) |
| B sensitivity bounds | F25, F26, F16 | Ding and VanderWeele (2016, Epidemiology); VanderWeele and Ding (2017); VanderWeele (2015 book, CDE bias formulas); Chernozhukov et al. (2026) Lemma 3 and Theorem 4; DoubleML's sensitivity code; Tan (2025) latest version and any follow-up giving sample estimation or inference |
| C C-TMLE and DR-TMLE | F18, F19, F22, F5 | the sources the roadmap already lists (re-read, not re-cited from memory), plus any 2024-2026 result on post-selection C-TMLE inference, generated-regressor TMLE, or clustered C-TMLE; Benkeser et al. (2017) Theorem 1 for the F5 natural-course route |
| D CV-TMLE, bootstrap, clusters, boundary | F21, F2, F28, F31, F7 | Zheng and van der Laan (2011); Chernozhukov et al. (2018) Section 3.4; Cai and van der Laan (bootstrap for HAL-TMLE); Coyle and van der Laan (targeted bootstrap); Nugent et al. (2024); Benitez et al. (2023); exact-binomial and boundary-parameter inference sources for F31; time-series DML and TMLE results for F7 |
| E estimands and compositions | F3, F6, F17, F27 | separable-effects and competing-event intervention results (Stensrud et al.; Martinussen and Stensrud) for F3; Díaz and Hejazi (2020) and the shipped IPSI mixed-node verdict (s) for F6; the fixed-dimension stack for F17; Luedtke and van der Laan (2016), van der Laan and Luedtke (2015) for F27 |

Rules for every agent: open-access sources only; never send any user identifier to a service;
cite the version read with its locator; never cite unread material; record a quote for each
objection; do not edit cleverly-tmle; do not call any `mcp__hearthbot__` tool.

**Step B: synthesis (this session).** Draft the verdict page and the roadmap edits from the
dossiers. Apply the RM43 guidance: an API gap, a finite-category adaptation or a standard
projection is not fundamental research by default; the burden is on an objection.

**Step C: Opus high review of the verdicts** (usage control (d): statistical claims in a theory
doc). The reviewer checks each verdict against the dossier and, for a sample of locators, the
source itself. Remediate every finding.

**Step D: implementation** of the roadmap edits, refusal citations and their tests, then an
implementation review (Opus medium), remediation, PR, CI, admin merge.

## 3. Decisions taken by default

| question | default | reason |
| --- | --- | --- |
| where the verdicts live | a new page beside the natural-extension verdicts | the RM43 contract asks for a verdict per row, and the existing page records compositions, not grid rows |
| simulated-confounding rows (F8-F15, F23) | per sub-claim: a law the caller can declare (cluster-level latent, link-scale perturbation, declared weight model) needs only a documented definition and moves; a perturbation that breaks identification of the refit target (F12: a treatment perturbation breaks MAR) stays, kind identification (review HIGH-1) | RM43 keeps a row only when a new identification, regularity or asymptotic argument is needed |
| F13/F16 | ordinary verdicts; F16 splits into a point estimate of the bound and its interval. A kept part names its missing argument, not a milestone (review MEDIUM-5) | the grid holds missing theory only |
| F2 | the only F2 refusal (`tmle.py` ~2219) refuses the ordinary full-refit bootstrap on the missing-outcome CV-TMLE fit; judge that refusal on its own, and separately whether a published targeted-bootstrap construction covers any shipped estimator (review HIGH-3) | owner's plan, section 6 |
| evidence-only gaps (for example F28's registered measurements) | not theory stops; mixed rows (F27, F28) split by sub-claim, and measurements move to a main-roadmap evidence row | the grid holds missing theory only (review MEDIUM-4) |
| no studies | RM43 registers no study; a moved row's study belongs to its new row | RM43 changes no estimator |

## 3a. Coupling and boundaries (review HIGH-2, MEDIUM-6, MEDIUM-7)

- Red-cell owner ids F18, F19, F27, F28 (`tests/studies/evidence/red_cells.py`, `RED_CELL_OWNER`
  checks, `docs/technical-reference/method-evidence/red-cells.md`) and `reopened_by` values F5,
  F18, F19, F28, F31 (`src/cleverly/_inference_status.py`, matched by `inference.md`) stay valid:
  a kept or narrowed row keeps its id and heading; a moved part that owns cells or a status
  re-points the owner to its new row, with `red-cells.md` regenerated by its tool.
- Citation inventory covers every form: `docs/roadmap.md F12`, `F21 in docs/roadmap.md`,
  `reopened_by`, docs anchors `roadmap.md#f..`, and the exact-citation tests
  (`["F25"]`, `["F26","X26"]`, the count of at least 6).
- RM42 boundary: RM43 re-cites refusals only. No reason codes, no experimental status, no support
  rows. A moved row may name "experimental once RM42 lands" as a dependency.
- Housekeeping: toctree entry, `references.md` entries for new sources, the RM43 anchor removed
  everywhere. The Opus high reviewer checks every move's base locator, not a sample (MEDIUM-8).
- The research queue column names one kind per row (LOW).

## 4. Acceptance (from the roadmap)

- a written verdict for every grid row (every sub-claim);
- a pre-fit test for each refusal that changes;
- docs build with `-W`, prose ledger judged, fast suite green, CI green.
