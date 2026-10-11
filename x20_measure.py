from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/studies/full_refit_bootstrap_properties.py")
s = p.read_text(encoding="utf-8")
a = s.index("def _measure(spec: dict[str, Any], replicate: int)")
b = s.index("def generate_property_rows(")
new = '''def _fit(group: str, spec: dict[str, Any], replicate: int) -> Any:
    """One sample and one fit, shared by every cell of ``group``."""
    seed = stream_seed(STUDY, "property_sample", group, replicate)
    fit_seed = stream_seed(STUDY, "fit_seed", group, replicate)
    boot = {"n_bootstrap": spec["bootstrap"]} if spec["bootstrap"] else {}
    if spec["law"] == "point":
        frame = finite_support_sample(
            point_law.PROBS, point_law.SUPPORT, spec["n"], seed, columns=("W", "A", "Y")
        )
        return (
            TMLE(
                outcome_learner=end_law.CellMeans(),
                treatment_learner=end_law.CellMeans(),
                cross_fit=False,
                estimands=("ate",),
                simultaneous=False,
                random_state=fit_seed,
                n_jobs=1,
                **boot,
            )
            .fit(frame, outcome="Y", treatment="A", covariates=["W"])
            .single()
        )
    if spec["law"] == "end_of_study":
        frame = sample_end_of_study(spec["n"], seed)
        return fit_end_of_study(frame, n_folds=spec["folds"], random_state=fit_seed, **boot)
    if spec["law"] == "clustered":
        frame = sample_clustered(seed)
        return fit_end_of_study(frame, n_folds=spec["folds"], random_state=fit_seed, **boot)
    frame = grid.sample(spec["n"], np.random.default_rng(seed))
    return fit_grid(frame, n_folds=spec["folds"], random_state=fit_seed, **boot)


def _rows(spec: dict[str, Any], result: Any, replicate: int) -> list[dict[str, Any]]:
    """The rows of one cell, read off its group's fit."""
    label = spec["label"]
    truth = TRUTHS[label]
    if label in ("rr_end_of_study", "or_end_of_study"):
        kind = "or" if label.startswith("or_") else "rr"
        ratio = result.ratio("ey_regimen[always]", "ey_regimen[never]", kind=kind)
        return _wald_rows(spec, replicate, truth, ratio.log_psi, ratio.plugin_std_error)
    a = f"risk_regimen[always @ t={GRID_HORIZON}]"
    b = f"risk_regimen[never @ t={GRID_HORIZON}]"
    if label in ("rr_survival", "survival_rr_survival"):
        view = "survival" if label.startswith("survival_") else "risk"
        ratio = result.ratio(a, b, view=view)
        return _wald_rows(spec, replicate, truth, ratio.log_psi, ratio.plugin_std_error)
    if label.startswith("rmst_"):
        versus = "never" if "contrast" in label else None
        rmst = result.rmst("always", RMST_HORIZON, versus=versus)
        return _wald_rows(spec, replicate, truth, rmst.psi, rmst.plugin_std_error)
    failed = result.bootstrap.n_failed
    if label == "boot_rmst_survival":
        draws = result.bootstrap.draws
        risks = sum(draws[f"risk_regimen[always @ t={t}]"] for t in range(1, GRID_HORIZON + 1))
        value = result.rmst("always", RMST_HORIZON).psi
        return _bootstrap_rows(spec, replicate, truth, value, RMST_HORIZON - risks, failed)
    names = {
        "boot_risk2_survival": "risk_regimen[always @ t=2]",
        "boot_risk4_survival": a,
        "boot_ate_point_tmle": "ate",
    }
    name = names.get(label) or (
        "ey_regimen[always]" if "_ey_" in label else "ate_regimen[always vs never]"
    )
    estimate = result[name]
    return _bootstrap_rows(spec, replicate, truth, estimate.psi, estimate.bootstrap.draws, failed)


def _measure(group: str, replicate: int) -> list[dict[str, Any]]:
    """Every row of ``group`` at ``replicate``."""
    specs = GROUPS[group]
    result = _fit(group, specs[0], replicate)
    return [row for spec in specs for row in _rows(spec, result, replicate)]


def _fit_replication(payload: tuple[str, int]) -> list[dict[str, Any]]:
    group, replicate = payload
    return _measure(group, replicate)


def payloads(replicates: int | None = None) -> list[tuple[tuple[str, int]]]:
    """Every (group, replicate) pair, optionally capped for a smoke pass."""
    return [
        ((group, replicate),)
        for group, specs in GROUPS.items()
        for replicate in range(specs[0]["replicates"] if replicates is None else replicates)
    ]


'''
s = s[:a] + new + s[b:]
s = s.replace("    fit_end_of_study,\n    sample_end_of_study,\n)", "    fit_end_of_study,\n    groups,\n    sample_end_of_study,\n)")
s = s.replace("TRUTHS = _truths()\n", "TRUTHS = _truths()\nGROUPS = groups()\n")
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
