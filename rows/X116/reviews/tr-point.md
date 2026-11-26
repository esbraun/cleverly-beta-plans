# Docs review: point-treatment method pages (tr-point)

Reviewed at cleverly-tmle `origin/main` d30703e: `docs/technical-reference/` pages
`point-treatment-tmle.md`, `cv-tmle.md`, `collaborative-tmle.md`, `adaptive-tmle.md`,
`adaptive-iptw.md`. Method: read each page in full (point page lines ~1300-1380 only skimmed), then
checked the high-risk claims against `src/` and `tests/unit/`. `import cleverly` fails in this
container (missing deps), so nothing was executed; all evidence is by reading code and docs.

**Overall:** the five pages are well maintained. Estimands, defaults, few-cluster floors, solver
lists (no `glmstar`), outer-fold policy and the AdaptiveIPTW refusals match code and tests.
No removed non-TMLE extension is described, and no shipped estimator or target lacks a section.
The findings below are few and mostly small.

**Counts:** STALE 2, MISSING-USE 3, MISSING-PAGE 0. Sizes: S 4, M 1.

## STALE

### S1. Interval under a declared stopping rule ignores the shipped asymmetric intervals (M)
- **Where:** `point-treatment-tmle.md:719-735` (section "The interval under a declared rule"), and
  `:798-799` ("will be recomputed ... when the planned small-sample interval for bounded estimates ships").
- **Evidence:** The text gives the widened interval as $\hat\psi \pm (z\,\widehat{se} + |r_n|)$ "on the
  scale the interval is built on: the logit or log scale for a transformed estimate, the log scale for
  a ratio", plus the logit case for an unclustered binary mean. Code now also has two more scales:
  `src/cleverly/inference/influence.py:1680-1700` (`_wald_interval` docstring) builds a bounded
  difference by correlated MOVER (`interval_scale="mover"`) and an unclustered continuous-outcome
  estimate by the skew-widened t (`"skew_t"`), and "on either, `widen` adds the remaining score to
  each side's half-width". These shipped as Fix-3 (#712, 2026-11-18), pinned by
  `tests/unit/test_asymmetric_intervals.py`, `tests/unit/test_rule_widened_interval.py` and
  `tests/unit/test_small_sample_scale.py`. `inference.md:39-220` documents the scales. The page
  itself links `inference.md#small-sample-scale` at line ~729, so "planned ... ships" at 799 is
  stale wording for the binary mean at least. (Whether the 0.837/0.977 rule-binds-hard coverage
  numbers at 794-795 were recomputed with the composed half-width is a **guess**: I did not open the study artifact.)
- **Fix:** Rewrite the paragraph so the margin is added "on each estimate's inference scale" and list
  all of identity, logit, log, MOVER and skew-t; link `inference.md`. Replace the "planned" sentence
  with the shipped state, and say whether the quoted coverage rows use the composed half-width
  (recompute them if not).

### S2. adaptive-tmle.md contradicts itself on the S6 study (S)
- **Where:** `adaptive-tmle.md:509` (table row "study S6 | pending the declared run") against
  `:417-424` (S6 "has a committed result", `s6_cv` covers 0.937, accepted by named exception 2026-11-10,
  not rerun). Related wording at `:515` ("Study S6 is declared the same way, under `reporting`").
- **Evidence:** the page's own paragraph at 417 and `method-evidence/adaptive-tmle-selective.md`
  (the study page it links). The validation grid has no A-TMLE row
  (`method-evidence/validation-grid.md`), which is consistent with 515.
- **Fix:** Replace row 509 with the result (`s6_pooled` inside every margin; `s6_cv` coverage 0.937,
  bias 0.0290, accepted by exception) and link the study page. Keep 515 only if the study still
  declares no property cell (I did not check the manifest: **guess**).

## MISSING-USE

### M1. The four method pages never say what interval shape a reader will see (S)
- **Where:** `point-treatment-tmle.md` (estimator options and the interval sections),
  `cv-tmle.md`, `collaborative-tmle.md`, `adaptive-tmle.md`. None mentions `interval_scale`,
  `skew_t`, `range_logit` or the t reference outside the declared-rule and few-cluster passages
  (`point-treatment-tmle.md:438` mentions a t reference for one slice; `cv-tmle.md:575-602`
  covers few-cluster statuses only).
- **Evidence:** `influence.py:1735-1760` (`_interval_limits`) picks the scale per estimate; the
  frame carries `interval_scale` and `summary()` adds a note (`inference.md:39-110`). A reader of
  these pages sees only "Wald interval", but the interval is asymmetric for binary means, for
  bounded differences and for continuous outcomes.
- **Fix:** One sentence plus a link to `inference.md#small-sample-scale` near each page's
  "what you get" or inference paragraph. Importance for readers is a **guess**.

### M2. `cluster_variance=` is absent from the point page's estimator options table (S)
- **Where:** `point-treatment-tmle.md:616-630` (table of estimator options).
- **Evidence:** `TMLE.__init__` takes `cluster_variance` (`src/cleverly/estimators/tmle.py:1505`) and
  validates it (`:1756`), with refusal logic at `:1597-1690`. `inference.md:687-748` says `TMLE`
  "refuses it on every fit" after the floor studies (inference gap, F28 / X54), while the
  docstring at `tmle.py:1251-1262` reads as if a GLM-nuisance fit is allowed ("experimental until its
  validation study is registered"). Docs and docstring disagree, and a reader of the point page
  cannot learn the option exists, or that it refuses.
- **Fix:** Add a row "`cluster_variance=`: jackknife variance; refused on every `TMLE` fit today,
  see [Cluster jackknife](inference.md#cluster-jackknife)". Separately, fix the docstring or the
  inference page so both say the same (which one is right is a **guess**; the refusal in
  `inference.md` cites floor studies I did not re-read).

### M3. C-TMLE selection estimand has two names on one page (S)
- **Where:** `collaborative-tmle.md:122` (`selection_estimand=`, the method-spec keyword) and
  `:1148` (`ctmle_estimand`, a row in the predicate table).
- **Evidence:** `src/cleverly/methods.py:1572,1668,1750` (`selection_estimand` maps to
  `ctmle_estimand`) and `src/cleverly/estimators/ctmle.py:2393,1940` (`CTMLE(ctmle_estimand=...)`).
  Both are real, for the two API layers, but the page never says so.
- **Fix:** In the first mention, say "`selection_estimand=` on `CollaborativeTMLEMethod`, which is
  `ctmle_estimand=` on `CTMLE`". Low priority.

## MISSING-PAGE

None found. Every shipped point-treatment estimator, target and option I checked has a section
(learned rules, EP rule learner, MTP, vector and incremental treatments, per-arm outcomes,
C-TMLE strategies, A-TMLE, AdaptiveIPTW).

## Checked and consistent (no finding)

- `cv-tmle.md` fold policy (unstratified only, `stratify_folds` refusals) matches `tmle.py:1465,1839`;
  few-cluster floors match `src/cleverly/_inference_status.py`.
- `collaborative-tmle.md` solver text matches the 0.2.8 `glmstar` removal.
- `adaptive-tmle.md:377` (outer folds stratified by S and S x Y) matches `atmle.py` (`stratified_partition`).
- `adaptive-iptw.md` refusals R17/R21 match `estimators/iptw.py` and `scope-and-refusals.md:240-262`.
