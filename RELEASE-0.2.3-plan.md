# Release plan: cleverly 0.2.3

Status: plan, 2026-11-11. Planning thread "Plan the 0.2.3 PyPI release"
(cmsg_01SGEzGjUnRawkmyRzYxJfL91Jy5qiH9y3AVDiuNEuuFfd). Eric approved the whole release in that
thread on 2026-11-11 01:49Z: "the release should run on a local thread and proceed without
requiring my approval at each step". One local thread runs every step below once the gates hold,
with no stop for a per-step OK.

Eric's ask (2026-11-11 01:17Z): "plan a pypi release for when the codex fixes and adaptive tmle
land". 0.2.3 ships adaptive TMLE (X90) and the fixes for the Codex deep review
(`external-review/`).

Process source: `docs/development/releases.md` and `docs/development/release-notes-template.md`
in cleverly-tmle. This plan follows them and adds the project's own steps (local tag push, Pages
check).

## 1. Gating list

The release PR is cut only when every gate below holds (G7 included, by Eric's choice). Each gate names how to check it.

| # | gate | state on 2026-11-11 01:30Z | how to check |
| --- | --- | --- | --- |
| G1 | X90 adaptive TMLE on main | done, #604 (967ea3ca) | merged |
| G2 | Codex A1, CDR-001 intervals withheld | done, #603 | merged |
| G3 | Codex A2, CDR-001 targeted tilt with valid intervals and its registered study | open: study `missingness_tilt_inference` green, statistical review and PR next (thread koscmx, branch `claude/project-thread-koscmx`) | PR merged after the planning thread's statistical-claim review, an Opus medium implementation review and green CI |
| G4 | Codex B, CDR-005 linked MSM | done, #607 (3fa0ff10) | merged |
| G5 | Codex C, CDR-002/004/006/007 and Q1 | done, #605 | merged |
| G6 | Codex D, CDR-003 | done, #602 | merged |
| G7 | Fix-1: CDR-008 (support record lost on transformed repeated contrasts) and Q2 (wording in `how-to-read.md`) | taken 01:22Z by the "Fix the follow-up Codex reviews" thread as one cleverly-tmle PR, no study. Eric chose 2026-11-11 01:24Z: it gates 0.2.3 | PR merged with a test for the identity and logit transforms and the fixed-summary wording |
| G8 | main CI green on the commit the release branch starts from | #608 run 42937402983 in progress | the `ci` run on that main SHA concluded `success` (not cancelled). If the latest main run was cancelled by a later merge, read the run on the newest SHA |
| G10 | Tutorial outputs still match under the new `cc_ls` default | #605 re-executed only `twins-causal-inference.ipynb` | list the notebooks whose fits use the default learner library (or a `SuperLearner` on `"auto"`) on a continuous nuisance; run `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` for each, or record why none is affected. Re-execute any notebook whose narrated numbers move, in its own PR before the cut |
| G11 | Main frozen from the cut to the tag push | n/a | the coordinator holds every cleverly-tmle merge from the moment the release branch is cut until `v0.2.3` is pushed (about the length of one CI run) |
| G9 | Codex triage table says "fixed by" for every finding that ships | partial | plans PR on `external-review/codex-deep-review-triage.md`. Not a code gate; do it before the GitHub release so the notes and the triage agree |

Not gates: X91 parts F and G, the X4-finite-sample (SDR n=2000) thread, the six-regimen band
thread, Fix-2 onward, the X90 R atmle comparator pairing, docs-only roadmap PRs such as #609.
They ship in 0.2.4 if they merge after the tag.

Why G11: the repo merges with merge commits and `publish.yml` accepts only a tag inside main's
history, so the release merge commit contains everything on main when it merges. A PR that merged
between the cut and the release merge would ship in 0.2.3 without a line in the notes. If one
slips through anyway, add its bullet to the notes on the release branch and re-run the notes
review before merging.

## 2. Version bump

One release PR from main, on a branch of the release thread, titled "Release 0.2.3". It changes
these files, as the 0.2.2 release PR (#601) did, plus `tests/prose-report.md` if the prose
ledger refresh touches it:

| file | change |
| --- | --- |
| `src/cleverly/_version.py` | `__version__ = "0.2.3"` |
| `docs/development/release-notes-0.2.3.md` | new, from the draft in section 3, checked against the diff |
| `docs/development/releases.md` | add `- [cleverly 0.2.3](release-notes-0.2.3.md)` at the top of "Release history" and `release-notes-0.2.3` at the top of the hidden toctree |
| `docs/getting-started/installation.md` | the pin example: `0.2.2` to `0.2.3`, twice (the sentence and the `pip install` line) |

Leave the `cleverly 0.2.2` strings in executed notebook outputs alone. They record the version
that executed the cell, and the notebooks re-executed in 0.2.3 PRs already carry their own.

Checks before handoff on the release branch (targeted, no full suite in the cloud):
`ruff check . && ruff format --check .`, `python -m tests.prose` (then `--update` and judge any
finding in `tests/prose-report.md`), `pytest -q tests/unit/test_documentation_links.py
tests/unit/test_documentation_api.py`, and `nox -s docs` (in the cloud only the intersphinx
inventory warnings are expected; CI builds the site with `-W`). CI runs the package gates
(twine strict check, archive contents, wheel and sdist clean installs).

## 3. Changelog draft

Draft only. The release thread writes each bullet from the merged diff and its PR, per the
template, and an Opus medium reviewer compares the notes with `git diff v0.2.2..<release base>`.
Bullets marked **[pending]** depend on an open gate and are rewritten from that PR.

PRs merged after v0.2.2 (9b878f5c): #602, #603, #604, #605, #606, #607, #608. #606 and #608 change
no installed behavior; they appear under Documentation only.

```markdown
# cleverly 0.2.3

This release adds adaptive TMLE for a randomized trial augmented with external data, and fixes
the missingness tilt, linked marginal structural models, competing-risk hazards, the
SuperLearner and dose-response lookups.

## Upgrade notes

- Results saved by an earlier release load with a `VersionMismatchWarning`, and the load does not
  migrate them. Fit each analysis again with this release.
- A marginal structural model under a logit or log link now has a different coefficient: the
  minimiser of the link's quasi-likelihood (cumulant) loss, as in Rosenblum and van der Laan
  (2010) and R `ltmleMSM`, instead of mean-scale least squares. Identity-link MSMs are unchanged.
  Refit linked MSMs; their coefficients and intervals change. One fluctuation now solves the
  scores, so `Fluctuation.stratified` is removed, stratum coefficients of a linked MSM come from
  that pooled fluctuation, and `res.fluctuations["msm"].projection` is `None` where it held the
  per-round trace. ([#607](https://github.com/esbraun/cleverly-tmle/pull/607))
- `meta_learner="auto"`, the `SuperLearner` default, now combines regression candidates with
  `"cc_ls"`. Every fit that uses the default learner library on a continuous nuisance goes through
  it, so those estimates change. Pass a `SuperLearner(meta_learner="nnls")` to keep the earlier
  combination, which has no oracle guarantee.
  ([#605](https://github.com/esbraun/cleverly-tmle/pull/605))
- **[pending A2]** `missingness_tilt` rows off gamma = 0: state what A2 publishes (targeted point
  and its own interval) and whether `tipping_gamma(use_ci=True)` works again. If A2 does not ship,
  this bullet instead says: rows off gamma = 0 carry no `std_err` or interval columns, the MAR
  spread appears under the `plugin_` names as a diagnostic, and `tipping_gamma(use_ci=True)`
  refuses. ([#603](https://github.com/esbraun/cleverly-tmle/pull/603))

## Added

- Adaptive TMLE (van der Laan, Qiu, Tarp and van der Laan, J. Causal Inference 14(1):20240025)
  estimates the average treatment effect from a randomized trial pooled with external
  real-world rows. Declare the design with `TrialWithExternalData(source=...)` and the estimand
  with `TrialATE(population="pooled" | "trial")`; `CausalStudy.estimate()` picks
  `AdaptiveTMLEMethod` (`"atmle"`) on this design. Lasso-selected working models describe the
  effect and the external bias; `form="cv"` (default) is the paper's adaptive CV-TMLE and
  `form="pooled"` its Algorithm 1. The treatment is binary and the effect is a difference; other
  treatments and ratio scales are refused. The interval covers the effect projected on the
  working models the fit selected. It covers the pooled or trial effect only when those models
  approximate both the treatment effect and the external bias closely enough, and no data check
  confirms that, so every estimate carries the status `working_model_projection` and reads
  `experimental`. Results are `AdaptiveTMLEResult`; the technical reference
  (`technical-reference/adaptive-tmle.md`) lists what is refused.
  ([#604](https://github.com/esbraun/cleverly-tmle/pull/604))

- `SuperLearner(meta_learner="cc_ls")` combines candidates by least squares on the simplex (R
  `method.CC_LS`), the combination the oracle inequality covers for squared error with a bounded
  outcome. It falls back to the discrete selector if the solver fails or the ensemble's risk
  exceeds the best single candidate's, and `"nnloglik"` falls back to it.
  ([#605](https://github.com/esbraun/cleverly-tmle/pull/605))

## Fixed

- `missingness_tilt` no longer publishes, for arm means and linear contrasts at gamma != 0, a
  confidence interval built from the MAR standard error. The tilted parameter has its own sampling
  variance: with 5,000 rows per arm, an outcome mean of 0.1, 30% recorded and gamma = 2, its
  standard deviation is 0.0174 against the MAR 0.0078. ([#603](https://github.com/esbraun/cleverly-tmle/pull/603))
- **[pending A2]** the targeted tilt bullet, with its estimand, conditions and the registered
  study that measured it.
- Linked MSM fits no longer stop at a stationary point that is not the declared minimiser. The
  quasi-likelihood loss is convex, a fit with no finite minimiser (separation) reports
  non-convergence, and a point-treatment projection that stops short raises
  `ConvergenceWarning`. ([#607](https://github.com/esbraun/cleverly-tmle/pull/607))
- Hazard `LTMLE` with competing events keeps each cause's share in a cell where every follower has
  an event, and when the largest cause sits at the upper logit clip. Earlier versions split such
  events equally among the causes in a full cell, and distorted the cause ratios at the clip.
  Single-cause fits are unchanged; refit competing-risk hazard fits.
  ([#602](https://github.com/esbraun/cleverly-tmle/pull/602))
- Refitting a `SuperLearner` on a binary outcome after a multiclass fit no longer predicts from
  the old classes. ([#605](https://github.com/esbraun/cleverly-tmle/pull/605))
- `DoseResponseResult.estimate` matches a dose by exact value or by parameter name and raises
  `KeyError` otherwise. It used to return a nearby dose. The held-modifier band lookup in the
  curve plot matches exactly, or within 1e-12 when one grid value does. ([#605](https://github.com/esbraun/cleverly-tmle/pull/605))
- The missingness and truncation sensitivity plots join their points in order of the x value.
  ([#605](https://github.com/esbraun/cleverly-tmle/pull/605))
- **[pending Fix-1]** A transformed repeated longitudinal contrast keeps its support record, so it
  no longer reports "built outside a classified fit".

## Documentation

- New tutorial for a trial with external data, with a user-guide page and technical reference.
  ([#604](https://github.com/esbraun/cleverly-tmle/pull/604))
- The discharge-to-readmission tutorial adds a sensitivity replay of the survival analysis.
  ([#606](https://github.com/esbraun/cleverly-tmle/pull/606))
- The dose-response evidence pages add a comparison with R npcausal `ctseff`.
  ([#608](https://github.com/esbraun/cleverly-tmle/pull/608))
- **[pending Fix-1]** Q2: the evidence reading guide states that a verdict holds steady as
  replications grow only for fixed empirical summaries.

**Full changelog:** [v0.2.2...v0.2.3](https://github.com/esbraun/cleverly-tmle/compare/v0.2.2...v0.2.3)
```

Points for the release thread to check against the code before the notes are final:

- #607: `Fluctuation.stratified` (exported through `cleverly.fluctuation` and named in
  `msm-projections.md` and `point-treatment-tmle.md` before #607) is covered in the MSM upgrade
  note. `MSMRegimenFit.alternation`, the longitudinal `max_outer` and
  `solve_with_stratified_projection` were internal; confirm none was documented.
- #607 also removed a scope row, "one-shot non-identity-link MSM refused", that no code enforced.
  No bullet: behavior did not change.
- The `cc_ls` default: confirm `"auto"` picks it only for regression (not classification).
- The CDR-003 fix keeps cause shares down to the lower clip (about (alpha/(1-alpha))^2 of the
  largest cause). Say so only if the docs state it in user terms.

## 4. Publish steps

Roles: one local Remote Control thread on eudaimonia (Opus medium) runs every step, because only
the local machine can push tags, create the GitHub release and approve the publishing
environments with Eric's credentials. The notes review in step 1 is a separate Opus medium
reviewer. Eric's 01:49Z approval covers the merge, the tag, the environment approvals and the
GitHub release; the thread reports to the planning thread at the end, or when a step fails in a
way this plan does not cover. It can run G10 (the tutorial reruns) before the other gates hold,
since the local machine has the compute.

1. **Cut the release PR** when section 1 holds: branch from the main SHA that passed G8, make the
   section 2 changes, write the notes. Opus medium review of the notes against the full diff;
   fix findings.
2. **CI green** on the release PR (all jobs green, not cancelled), including the package gates.
3. **No stop here.** Eric approved the release ahead of time (01:49Z). Post the PR link and the
   final notes in the thread and go on.
4. **Merge** the release PR (admin merge). Record the merge SHA. That SHA is the release commit;
   later merges go to 0.2.4.
5. **Tag** (local thread), on the merge SHA, annotated like v0.2.2:
   `git fetch origin main && git tag -a v0.2.3 <merge-sha> -m "cleverly 0.2.3" && git push origin v0.2.3`.
   The tag must point at the release merge commit and G11 must still hold.
6. **publish.yml** runs on the tag: verify (tag = `_version.py`, SHA in main history), build once,
   TestPyPI, then PyPI. Approve each waiting environment (releases.md step 6) under Eric's
   standing approval: find the pending deployment with
   `gh api repos/esbraun/cleverly-tmle/actions/runs/<run-id>/pending_deployments`, then approve it
   with `gh api -X POST repos/esbraun/cleverly-tmle/actions/runs/<run-id>/pending_deployments -F "environment_ids[]=<id>" -f state=approved -f comment="cleverly 0.2.3, approved by Eric 2026-11-11"`
   (or the Review deployments button). `pypi` always waits; `testpypi` may. If a job fails
   after upload, resume with the existing artifact; never reuse or delete a published version.
7. **Check PyPI**: https://pypi.org/project/cleverly/0.2.3/ lists the wheel and sdist, and in a
   clean venv `pip install "cleverly==0.2.3"` then
   `python -c "import cleverly; print(cleverly.__version__)"` prints `0.2.3`.
8. **GitHub release** (local thread):
   `gh release create v0.2.3 --title "cleverly 0.2.3" --notes-file <notes without the H1 line>`.
   The v0.2.2 release body is the notes file minus its `# cleverly 0.2.2` heading.
9. **Pages check** (section 5).
10. **Close out**: post the PyPI, release and site links in the planning thread; tell the
    coordinator and lift G11; plans PR updating HANDOFF/TRACKER release lines and the
    triage "fixed by" column (G9); cancel any CI runs left on the merged release PR.

## 5. Pages check

`pages.yml` runs on `workflow_run` after `publish` succeeds, and builds from the tagged SHA. A
merge to main does not redeploy.

What happened at 0.2.2: the `deploy` job (`actions/deploy-pages@v4`) failed on the release SHA
9b878f5c after its 10-minute wait, twice (run 474, three attempts, and a manual dispatch, run 475).
A manual dispatch from a newer main commit (b81cc20f, run 476) deployed at once. Re-running the
stalled SHA did not help.

Steps:

1. Within 10 minutes of `publish` succeeding, find the `pages` run with event `workflow_run`
   created just after that publish run (`gh run list --workflow pages.yml --event workflow_run`,
   or the Actions list). Its `head_sha` can show main's HEAD; the checkout step uses the publish
   run's SHA. Expect `build` in about 5 minutes and `deploy` in under 2.
2. When `deploy` succeeds, check the live site:
   `curl -fsS https://esbraun.github.io/cleverly-tmle/development/release-notes-0.2.3.html | grep -q "cleverly 0.2.3"`,
   and that the site header shows `0.2.3` (`docs/conf.py` reads `cleverly.__version__`).
3. If `deploy` fails or sits past 10 minutes: do not re-run it on the same SHA. Lift the G11
   freeze; once main has a commit newer than the release SHA from the normal flow of merges,
   dispatch `pages` by hand on `main`. The site then carries 0.2.3 plus those commits, which is
   what happened at 0.2.2 and is acceptable. Never push to main, or merge a PR only to make a new
   SHA.
4. If the dispatch from a newer commit also fails, tell Eric in the thread with the run links.
