from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
DIAG = "https://github.com/esbraun/cleverly-tmle/tree/main/tests/diagnostics/longitudinal_mtp_categorical_efficiency"
DESIGN = "https://github.com/esbraun/cleverly-tmle/tree/main/tests/diagnostics/longitudinal_mtp_overfit_design"


def edit(path, pairs):
    p = ROOT / path
    s = p.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert old in s, (path, old[:70])
        s = s.replace(old, new, 1)
    p.write_bytes(s.encode("utf-8"))


# ---------------------------------------------------------------- study docstring
edit("tests/studies/canonical_longitudinal_mtp.py", [
("""0.12 to 0.14.  A tree learning the dose hazard gave infinite cross-fitted ratios, and 1-NN
outcome learners moved the control's bias, not its SE ratio.""",
"""0.12 to 0.14.  A tree learning the dose hazard gave cross-fitted standard errors of 1e17 or
more, or none, and 1-NN outcome learners moved the control's bias, not its SE ratio
(``screen.jsonl`` and ``checks.jsonl`` of the probe directory below)."""),
("""run 2 (1.167); ten folds (1.188) and fully random splits (1.201) did not move it.  So the
cross-fitted arm may fail its upper bound by a conservative standard error.""",
"""run 2 (1.167); ten folds (1.188) and fully random splits (1.201) did not move it
(``checks.jsonl``).  So the cross-fitted arm may fail its upper bound by a conservative
standard error.  The review after the run sized that risk: the probe's bootstrap SD of 0.040
puts the arm's pass probability at about 0.23 at 10,000 replications, or about 0.4 with the
screen's 400 other draws.  More replications cannot raise it, because they narrow the interval
around a structurally conservative ratio and do not move the ratio."""),
])

# ---------------------------------------------------------------- design test docstring
edit("tests/unit/test_longitudinal_mtp_design.py", [(
"""    normal interval.  Every standard error of both arms is finite.  The cross-fitted arm reads
    about 1.20, at the upper end of its sanity band, as the single-tree design of run 2 did
    (1.167): the declaration states that risk rather than sizing it away.
    \"\"\"""",
"""    normal interval.  Every standard error of both arms is finite.  The cross-fitted arm reads
    about 1.20, at the upper end of its sanity band, as the single-tree design of run 2 did
    (1.167): the declaration states that risk rather than sizing it away.  Its pass probability
    at the declared 10,000 replications is about 0.23 from this probe, or about 0.4 pooled with
    the screen.  More replications cannot raise it: the SE ratio is structurally conservative,
    and a narrower interval around it does not move it under 1.2.  The range asserted below
    records the value and does not size the cell.
    \"\"\"""")])

# ---------------------------------------------------------------- reading test docstring
edit("tests/unit/test_longitudinal_mtp_reading.py", [(
"""    \"\"\"A wrong bound or an inefficient curve keeps its excess; the cell's excess falls as 1/n.

    The excess over one falls by more than three times from n = 2,000 to n = 8,000, in sample
    and at five folds, and the in-sample ratio at n = 2,000 matches the registered cell.
    \"\"\"""",
"""    \"\"\"A wrong bound or an inefficient curve keeps its excess; the reported excess falls as 1/n.

    The reported ratio's excess over one falls by more than three times from n = 2,000 to
    n = 8,000, in sample and at five folds, and the in-sample ratio at n = 2,000 matches the
    registered cell.  The empirical ratio is too noisy at 300 draws to show the same alone.  The
    saturated mechanism makes the fit the NPMLE whatever the outcome learner, so the estimates,
    and their spread, are those of an efficient estimator.
    \"\"\"""")])

# ---------------------------------------------------------------- page
PAGE = "docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md"
edit(PAGE, [
("""The cell fits saturated cell probabilities for the six-level mechanism. Its outcome regression
is a logistic GLM, and the law has a linear probability, so the outcome regression is not exactly
specified. A diagnostic refitted the cell on fresh draws""",
"""The cell fits saturated cell probabilities for the six-level mechanism. Both outcome regressions
are misspecified, although the cell's stream is named `correctly_specified`. At node 2 a logistic
GLM fits a linear probability. At node 1 least squares fits a regression that is nonlinear in the
first dose. The estimate does not depend on them: with a saturated mechanism on a finite law, the
fit equals the NPMLE whatever the outcome learner. A diagnostic refitted the cell on fresh draws"""),
("""The excess falls about four times as $n$ grows four times. That is the order of the cost of
estimating sparse cell probabilities. A wrong bound or an inefficient curve would keep its excess
as $n$ grows. The cell read the same in runs 2 and 3.""",
"""The reported ratio's excess falls about four times as $n$ grows four times. That is the order of
the cost of estimating sparse cell probabilities. At larger sizes the reported ratio reads 1.019
at n = 8,000, 1.005 at n = 32,000 and 1.003 at n = 128,000, on 20 draws each (`large_n.log` in
the same directory). A wrong bound or an inefficient curve would keep its excess as $n$ grows.
The empirical ratio, 1.107 and 1.052 on the diagnostic's draws, is too noisy to show this alone.
It reads the same estimates as an NPMLE, which is efficient at this bound. The cell read the same
in runs 2 and 3."""),
("""arms, with the margins unchanged. The control reads an SE ratio of 0.675 and the cross-fitted arm
1.166, and the pair passes. The pre-run probe and the design screen are in
`tests/diagnostics/longitudinal_mtp_overfit_design/`.""",
f"""arms, with the margins unchanged. The control reads an SE ratio of 0.675 and the cross-fitted arm
1.166, and the pair passes. The pre-run probe and the design screen are in
[`tests/diagnostics/longitudinal_mtp_overfit_design/`]({DESIGN}). Part of the control's coverage
loss comes from its bias, about 0.89 of its empirical SD, because the in-sample fit is the
ensemble's plug-in. The SE-ratio clause measures the understated standard error directly.

Before the run, the probe put the cross-fitted arm's pass probability at about 0.23, or about 0.4
with the screen's draws. Its SE ratio sits near the top of the 0.8 to 1.2 band, and more
replications cannot move a structurally conservative ratio. The declaration routed a red there
to `reporting`. The run read 1.166, inside the band.

A fully grown tree cannot learn the dose hazard of the pair. On two draws, trees with leaves of 5
to 200 rows gave cross-fitted standard errors of 1e17 or more, and a tree with leaves of one row
gave none (`checks.jsonl`). The in-sample control's standard error stayed between 0.0206 and
0.0211, because the control multiplies the ratio by zero residuals. So learning the hazard could
not make the control discriminate."""),
])

# ---------------------------------------------------------------- roadmap
edit("docs/roadmap.md", [(
"The excess falls about four times as n grows four times, which is the order of the cost of estimating sparse cell probabilities. A wrong bound or an inefficient curve would keep its excess",
"The reported ratio's excess falls about four times as n grows four times, the order of the cost of estimating sparse cell probabilities, and reads 1.003 at n = 128,000. A wrong bound or an inefficient curve would keep its excess. Both outcome regressions are misspecified, and the saturated mechanism makes the fit the NPMLE whatever the outcome learner, so the estimate is unaffected")])
