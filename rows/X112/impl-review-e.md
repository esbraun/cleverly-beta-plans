# X112 part (e): implementation review

Branch `claude/x112-e-survival-compare`, commit `8aa68a54a`, worktree `/home/user/wt-x112-e`.
Diff against merge-base `9525338b2` (origin/main, #795): `docs/user-guide/survival.md` +74, new H2
"Check the risk curve with other estimators" at `:866-939`, between "Keep the interval when one set
of models is wrong" and "Bootstrap intervals". Line numbers below are at `8aa68a54a`.

## Verdict

**Approve with non-blocking edits.** Every factual claim checks out against code, owning pages and
probes; the example runs at n = 1,000 and at the fast tier's n = 200; the namespace is clean; the
page's runtime did not rise materially; the `-W` build is clean. Nothing blocks. The most useful
edits are N1 (the "fresh sample" reads as advice), N2 (agreement wording is still slightly
stronger than it should be), and N3 (H12 on the owning page omits the parametric g-formula,
which the new text links for that claim).

## What I ran

Probes in `/tmp/claude-0/x112e-probe/` (`e.py`, `r.py`, `c.py`, `d.py`), with
`PYTHONPATH=/home/user/wt-x112-e/src` and `-W error::RuntimeWarning` for `e.py`.

| check | result |
| --- | --- |
| example, n = 1,000, seed 1 | `tmle -0.146 -0.21 -0.081 supported`, `sdr -0.146 -0.21 -0.081 experimental`, `gcomp -0.149 -0.212 -0.084 experimental`, `ipw -0.147 -0.211 -0.081 experimental`, `truth -0.127`. Spread 0.003, widths 0.129, truth inside all four, 0.019 to 0.022 from each. All prose numbers at `:900-904` match |
| example, n = 200 (fast tier) | runs; two `SparseInfluenceWarning` (tmle, sdr); all four about -0.003, truth -0.127. Not gated on output, so fine |
| fence cost | 0.42 s at n = 1,000, 0.27 s at n = 200 (generator plus four fits) |
| page runtime (`test_every_nonsemantic_example_runs[survival.md]`) | base 60.2 s / 68.1 s, branch 65.0 s / 58.8 s on two alternating runs. Run-to-run noise is about 5 s; the new fence adds about 0.3 s. No material rise |
| support reasons | sdr, gcomp: "Nearest row: G14.continuous_time ... differing on engine"; ipw: "... engine, options (normalization='hajek')"; tmle `supported` |
| `survival_model="hazard"`, `isotonic=True` on sdr, gcomp, ipw, parametric_gformula | each raises `MethodConfigurationError` "survival_model=, a hazard targeting= algorithm, step_size= and isotonic= are settings of the targeted fit, method='tmle'. The {X} estimator fits no hazard ..." |
| one event and two causes (`causes=2`) on all five methods | same keys as tmle: `ate_regimen[arm1 vs arm0 @ t=4]`; with two causes `ate_regimen[arm1 vs arm0, death @ t=4]` and `..., relapse @ t=4]`. tmle `supported`, the rest `experimental` |
| `method="ipsi"` on `TimeToEvent` | `CapabilityError` "IPSI fits one treatment decision per node, and this design holds one baseline decision over every node ..." |
| GLM-only interval | `sequential-baselines.md:104-110` status table and `inference.md:319` (`adaptive_baseline_plugin`); "holds only when every GLM ... is correctly specified" at `longitudinal.md:666-668` |
| G29.g3 | `_support_rows.py:5726-5737`: `outcome_kind="competing"`, `treatment=("2",)*4`, GLM learners, static regimens; `parametric-gformula.md:227`. The sentence at `:926-928` is accurate |
| IPSI not doubly robust | `longitudinal.md:868-870`, `longitudinal-tmle.md` IPSI contract |
| SDR robustness | `longitudinal.md:591-593` ("either the mechanism or the regression of the node's transform is consistent"), matches the row at `:917` |
| namespace | new names `GLM`, `check_frame`, `check_truth`, `check_study`, `check_plans`, `plain_models`, `models_by_method`, `method`, `models`, `check_fit`, `check_estimate`, `lower`, `upper` are bound nowhere else on the page; `design` is bound once (`:38`) and is the four-time `TimeToEvent` the fence needs. The plan-review rename (`learners` to `models`) is done |
| `python -m tests.prose` | no finding in the new section; `tests/unit/test_documentation_prose.py` and `test_documentation_links.py` pass (5,491) |
| `test_documentation_examples`, `_capability_map`, `_settings` | pass |
| `sphinx-build -W --keep-going -b html docs /tmp/claude-0/x112e-rev -j 8` | exit 0, no warnings; `id="check-the-risk-curve-with-other-estimators"` present |

Plan-review notes for (e) are all addressed: seed 1 frame (3), the reading no longer says "neither
... pulls the targeted estimate" and prints the truth (3), IPSI is moved under the table as a
different question (4), loop variable renamed (5).

## Blocking

None.

## Non-blocking

**N1. "a fresh sample" (`:869-870`) reads as part of the recipe.** The persona copies the pattern
and may think the check needs new data. The check is meant to run on the same data as the main
fit; the page uses a second sample only because seed 4 makes the IPW `GLM` singular at the fast
tier's n = 200 (plan `e4.py`). Say what to do on real data. Replacement for `:867-870`:

> Other estimators reach the same risks by leaning on different models, so fitting a few of them
> beside the default, `method="tmle"`, makes a quick check. A large gap between them says that
> one set of models is off. The example fits four estimators to a second sample from the same
> simulation; on your own data, fit them to the data of your main fit.

(This also rewraps `:869`, which is 114 characters.)

**N2. Agreement wording (`:901`).** "Agreement says only that no set of models is badly off" still
reads as a conclusion. All four can be off together: tmle and sdr share the very same models here
(their numbers are identical to three places), and every estimator rests on the same no-missing-
confounder assumption, which no comparison can test. Replacement for `:901-902`:

> Agreement is what you would expect if no set of models is badly off, but it cannot show that
> any of them is right, and no comparison can detect a confounder that the data do not record.

Optionally add, since a reader will notice the identical first two rows: "`tmle` and `sdr` read
the same models here, so the informative pair is `gcomp`, which reads only the event models,
against `ipw`, which reads only the treatment and dropout models."

**N3. The H12 link does not cover the parametric g-formula (`:922-924`).** The page says "None
takes `survival_model="hazard"` or `isotonic=True`" for all four rows and links H12. The code
refuses all four (probe `r.py`), but H12 (`scope-and-refusals.md:650`) lists only `SDRMethod`,
`IPSIMethod`, `GComputationMethod` and `IPWMethod`. The reader page is correct; the owning page
is stale. Add `ParametricGFormulaMethod` to H12 in this PR (one cell; the message already
templates `{method}`), or open a follow-up and keep the page as is.

**N4. Link the owning pages for the borrowed facts** (writing-for-readers "Facts a reader page
borrows"). Each is true, but the paragraph links only another reader page:

- `:906-910` interval rule: add the owner. Replacement for the link sentence:
  > [Report the sequential baselines](longitudinal.md#report-the-sequential-baselines) explains
  > both estimators, and [their inference](../technical-reference/sequential-baselines.md#inference)
  > says what they report with other learners.
- `:934-937` IPSI refusal: add `[IPSI refusals](../technical-reference/longitudinal-tmle.md#ipsi-refusals)`
  after "refuses `TimeToEvent`". The anchor is a stable H3 (`longitudinal-tmle.md:3287`).
- `:903-904` label sentence: it reads the page's own output, so it needs no link, but narrow it to
  the printed fits: "of these four fits, only the default reads `supported`". As written, "on this
  design only the default fit reads `supported`" is broader than what was checked (the page
  elsewhere names `DRTMLEMethod` and `CollaborativeTMLEMethod` on the same design).

**N5. Plain definitions (`:906`).** "generalized linear models (`GLM`)" is not defined for the
data-scientist reader. Suggest "generalized linear models such as logistic regression (`GLM`)".
"correctly specified" at `:908` could be "have the right form", but it is a common term for this
reader; optional.

**N6. Wrapping.** Prose lines over 100 characters at `:869` (fixed by N1). `:924`, `:928`, `:937`
are link lines and table rows at `:917-920` are unavoidable.

## Persona read (data-scientist card)

Leads with the answer (why fit other estimators, what a gap means) before the code; terms are
defined on the page or in the row (support label at `:285-300`, censoring as "dropout"/"staying in
follow-up" earlier). The table compares four rows on the same columns, so R8 allows it. Paragraphs
are 3, 5, 2, 4 and 4 sentences; no em dashes or page narration beyond "The example draws ...",
which N1 turns into an instruction. The one thing a newcomer would get wrong is N1; the one
question they would ask is why `tmle` and `sdr` print identical numbers (N2 option).
