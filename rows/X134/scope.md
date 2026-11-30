# X134 scope: user-facing docs for the nuisance-learner policy

Docs-only row (Eric 2026-11-30: "do we have a thread taking care of docs changes? one thread for
each task at least"). The scope file is the plan (`guide/process.md`, lighter path). Policy:
`guide/decisions.md`, 2026-11-30 line (the library does not track nuisance estimators); detail in
`rows/X129/assessment.md` and `rows/X129/plan.md`.

## Split with X129

Agreed with the X129 thread on 2026-11-30. X129's three cleverly-tmle PRs (one branch,
`claude/project-thread-fkq1le`, restarted from main for each PR) carry only the doc edits that state
the mechanics each PR changes: key names and values, row tables, docstrings, method-evidence key
lines, the `supported` reason sentence. X129 dropped its plan section 3.3. This row carries that
section's narrative rewrite and the rest of the user-facing pages. Its cleverly-tmle PR lands after
X129 PR 3 merges (the label text and guard land there), built on main at that point. Pages that
X129 PR 1 already edits (nuisance-learners.md's learner-reading paragraphs and table, index.md rows
28 and 30, point-treatment-tmle.md C5a and learned density, learned-rules.md in-sample paragraph,
the continuous-time survival label sentences, survival-exact-times.md, roadmap-delivered.md X75)
are read after it merges and changed only where the narrative needs it.

## Framing (Eric, 2026-11-30 01:07Z)

"emphasis should be on the principles of: bring your own nuisance estimator, own the validation of
your nuisance estimator, and provide the user tools needed for validation". Every rewritten page
leads with these three: the user brings the learner, the user owns its validation, and the library
provides the tools (and validates the estimators and their own parts).

## What changes

The message on every page: a support label speaks to the estimator, its configuration and its
fundamental parts (the binned density and its bins, the classifier ratio, the joint path, the
estimators that take only fixed nuisances). It does not certify or rule out the user's learner. The
interval assumes nuisance fits that meet the rate condition (and, in sample, a Donsker class), which
the user checks with the assessment tools. No page calls a learner supported, certified or
validated. Measured learner failures stay, as information.

| page | change |
| --- | --- |
| `technical-reference/nuisance-learners.md` | rewrite "What the checks do not establish" around the four kinds of learner read (theory condition, regime without theory, part of an estimator, none); state the policy; keep measured failures as information |
| `docs/architecture-invariants.md` | add the policy: no support row, study or label rule certifies, pins or singles out a nuisance learner class or its settings; a learner read is a theorem condition, a regime without theory, or a part of an estimator |
| `user-guide/methods-learners.md` | new "Choosing and checking learners" section: why cross-fitting is the default, what `supported` means for your learners, what an in-sample adaptive fit reads, the checks available today, X130's tools when they ship |
| `user-guide/reading-output.md` "Read the support label" | drop "the models it used for the outcome and the treatment" as a condition a study sets; say the label covers the method, not the user's learners, and link the learner checks |
| `user-guide/inference.md` "Run a coverage study of your own setup" | reframe the learner clause: a coverage study is how to check your learners on a law like your data |
| `user-guide/learned-rules.md` (OVB limits paragraph), `trial-with-external-data.md` | learner lists become information about what the study fitted, not label conditions |
| `technical-reference/index.md`, `evidence.md`, `validation-methods.md` | where they describe what a label or row covers, say it covers the estimator; "Nuisance model quality" points to the assessment tools |
| `README.md`, `getting-started/quickstart.md`, `workflow.md` | one plain sentence where learners are chosen, if docs_impact or the review finds a claim to fix |
| `roadmap.md` | limits text that names learner certificates, if any remains after X129. X94's entry is not this row's: cleverly-tmle #927 (X94 part (a)) rewrites it. The X54 (h) few-cluster wording follows X129's frozen `t`-tier reader |

Few clusters (Eric 2026-11-30, "Apply to both" on the default-gates card): below 40 clusters every
cross-fitted adaptive fit reads experimental, with no exception for the default library. X129
changes the code; this row updates roadmap X54 (h) and
`method-evidence/few-cluster-adaptive-learners.md` to match, and any user page that names the
default-library exception.

`python -m tests.docs_impact --worktree` and a grep for "supported learner", "certif", "pinned",
"learners the study used" decide the rest. Pages with docstring-generated content follow the code.

## Library-maintained learners (Eric 2026-11-30, X94)

The library maintains no nuisance learner code: a learner is deleted unless an estimator, study or
validation method needs it. X94 drops its MLP layer (`TorchMLPRegressor`, `TorchMLPClassifier`)
and `HazardNetwork`; the shared torch core, `keep_learners=` and the Deep LTMLE joint learner (an
estimator part) stay. So the docs present no library-maintained nuisance learner: if #927's MLP
pages reach main, this row removes them (or X94 does in its own PR), and no page offers a shipped
learner as a recommended nuisance model. The default library stays, described as a starting point
built from scikit-learn estimators, not as a validated learner.

## Docs review checks

The Opus docs review checks, beside the usual doc rules:

1. Every rewritten page teaches the three principles (bring your own nuisance estimator, own its
   validation, use the library's tools) and no page calls a learner supported, certified,
   validated or recommended by the library.
2. No page presents a library-maintained nuisance learner (above).
3. The nuisance code standard is kept (Eric 2026-11-30 02:23Z: "make sure we maintain the code
   standard for nuisances"). Not tracking learners does not loosen what the library enforces on
   every learner it fits. The docs must state that contract accurately and completely, and the
   review checks each claim against the code: an estimator object, never a string; `fit` with
   `predict` or `predict_proba` on the slot's task; observation weights passed when `fit` takes
   them, with the warning when it does not; cluster groups passed when `fit` names them, and the
   learner-contract guard (X129 PR 3) when a path drops them; seeding of unset `random_state` on a
   clone, the caller's object never mutated; refusal of a learner that cannot be cloned; grouped
   inner folds; and the estimator-side theory gates (Donsker marker, stacked parametric scores,
   few-cluster regime). Any gap between the docs and the code is a finding, and any code that no
   longer meets the contract is reported to the X129 thread as a bug.

## Checks

`python -m tests.prose` with every finding judged and the ledger refreshed; `nox -s docs` (`-W`);
`python -m tests.docs_impact --worktree --body-file <body>`; the documentation tests for touched
pages; ruff over the tree. Reader review (`docs/development/writing-for-readers.md`) for the
rewritten user-guide section. An Opus medium docs review, remediated until no blocker or major
finding, then merge on green.
