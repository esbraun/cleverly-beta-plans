from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit(
    "docs/references.md",
    "  measures its percentile interval with correctly specified GLM nuisances at $n = 1000$ only.\n",
    "  measures its percentile interval with correctly specified cell-mean nuisances on finite\n"
    "  binary laws, at $n = 1000$, and at 1,500 rows in 60 clusters for the cluster bootstrap.\n",
)
edit(
    "docs/technical-reference/inference.md",
    "measures the percentile interval with correctly specified GLM nuisances at $n = 1000$. No result\n"
    "covers a data-adaptive nuisance.",
    "measures the percentile interval with correctly specified cell-mean nuisances on finite binary\n"
    "laws, at $n = 1000$, and at 1,500 rows in 60 clusters for the cluster bootstrap. No result covers\n"
    "a data-adaptive nuisance. An `LTMLE` bootstrap is licensed as inference only for a design kind\n"
    "in `LICENSED_BOOTSTRAP_DESIGNS`, which a kind enters after its registered cells are green. Every\n"
    "other `LTMLE` bootstrap prints as a diagnostic. `POINT_BOOTSTRAP_INFERENTIAL` in\n"
    "`estimators/tmle.py` holds the point-treatment rule.",
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    "| licensing scope | the [full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md) measures the percentile interval with correctly specified logistic and linear GLM nuisances at $n = 1000$. No result covers a data-adaptive nuisance. Cai and van der Laan (2020) is the warning for that case |",
    "| licensing scope | `bootstrap_design_kind` names a fit's kind: an end-of-study or single-cause survival outcome, fitted in sample, cross-fitted or clustered, with static regimens, a binary outcome, no weights and no working model. Any other fit has no kind. A kind is licensed as inference only when it is in `LICENSED_BOOTSTRAP_DESIGNS`, and it enters after its cells in the [full-refit bootstrap study](method-evidence/full-refit-bootstrap-and-derived-contrasts.md) are green. Until then the summary prints `bootstrap sd` and a percentile range. The study measures correctly specified cell-mean nuisances on finite binary laws, at $n = 1000$, and at 1,500 rows in 60 clusters for the cluster bootstrap. No result covers a data-adaptive nuisance. Cai and van der Laan (2020) is the warning for that case |\n"
    "| derived estimates | `ratio`, `rmst`, `rmtl` and `contrast` apply the same function to each replicate's estimates, and attach the percentile interval of those values. The derived interval is licensed only when every input's interval is |",
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    "none for this estimator. The percentile interval is licensed only where the registered study measures it, with correctly specified GLM nuisances at $n = 1000$ |",
    "none for this estimator. The percentile interval is licensed only for a measured design kind whose cells are green, with correctly specified cell-mean nuisances on finite binary laws |",
)
edit(
    "docs/user-guide/longitudinal.md",
    "states what each replicate resamples and refits. The registered study measures the percentile\n"
    "interval with correctly specified GLM nuisances at $n = 1000$ only.\n",
    "states what each replicate resamples and refits. The registered study measures the percentile\n"
    "interval with correctly specified cell-mean nuisances on finite binary laws, at $n = 1000$. A\n"
    "design is licensed as inference only after its cells are green. Until then the summary prints\n"
    "`bootstrap sd` and a percentile range, a diagnostic. `ratio` and `rmst` carry the bootstrap of\n"
    "their inputs.\n",
)
edit(
    "src/cleverly/longitudinal/estimator.py",
    "        numbers do not move.  A truncation-curve replay does not rerun it.  The registered\n"
    "        study measures the percentile interval with correctly specified GLM nuisances at\n"
    "        ``n = 1000`` only.\n",
    "        numbers do not move.  A truncation-curve replay does not rerun it.  The percentile\n"
    "        interval is published as inference only for a design kind in\n"
    "        :data:`LICENSED_BOOTSTRAP_DESIGNS`, and as ``bootstrap sd`` and a percentile range\n"
    "        otherwise.  The registered study measures it with correctly specified cell-mean\n"
    "        nuisances on finite binary laws, at ``n = 1000``.\n",
)
edit(
    "docs/technical-reference/method-evidence/selector-based-point-treatment-c-tmle.md",
    "`summary.csv`). `logistic_plugin` reports R's variance, as\n",
    "`summary.csv`). `logistic_plugin` reports R's `calc_varIC(ICg = TRUE)` variance at this fit's\n"
    "inputs, as\n",
)
print("ok")
