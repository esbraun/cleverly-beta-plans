import re
from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/studies")

# ------------------------------------------------------------- properties
p = root / "full_refit_bootstrap_properties.py"
s = p.read_text(encoding="utf-8")
a = s.index("def _bootstrap_rows(")
b = s.index("def _fit(group: str")
s = (
    s[:a]
    + '''def _bootstrap_rows(
    spec: dict[str, Any], replicate: int, truth: float, estimate: Any, failed: int
) -> list[dict[str, Any]]:
    """A positive row read off the shipped bootstrap summary, and its shrunken control.

    The positive row records ``estimate.bootstrap.std_error`` and whether
    ``estimate.bootstrap.ci`` covers the truth, so the cell measures what a user reads.  The
    control shrinks that interval about the median of the shipped draws.
    """
    summary = estimate.bootstrap
    if summary is None:
        raise RuntimeError(f"{estimate.name} carries no bootstrap summary")
    low, high = summary.ci
    median = float(np.median(summary.draws))
    rows = []
    for factor, suffix, role in ((1.0, "correctly_specified", "positive"),) + (
        ((SHRUNKEN_SE_FACTOR, "shrunken_se_control", "control"),) if spec["control"] else ()
    ):
        lo = median + factor * (low - median)
        hi = median + factor * (high - median)
        row = _base_row(spec, replicate, truth)
        row.update(
            cell=f"{spec['label']}__{suffix}",
            role=role,
            estimate=float(estimate.psi),
            std_error=float(summary.std_error) * factor,
            covered=int(lo <= truth <= hi),
            rejected=int(not lo <= 0.0 <= hi),
            bootstrap_failed=failed,
        )
        rows.append(row)
    return rows


'''
    + s[b:]
)
old_tail = s[s.index("    failed = result.bootstrap.n_failed\n    if label == \"boot_rmst_survival\":") : s.index("def _measure(group: str")]
new_tail = '''    failed = result.bootstrap.n_failed
    if label == "boot_rmst_survival":
        # The shipped RMST carries the bootstrap its replicate risks imply.
        return _bootstrap_rows(
            spec, replicate, truth, result.rmst("always", RMST_HORIZON), failed
        )
    names = {
        "boot_risk2_survival": "risk_regimen[always @ t=2]",
        "boot_risk4_survival": a,
        "boot_ate_point_tmle": "ate",
    }
    name = names.get(label) or (
        "ey_regimen[always]" if "_ey_" in label else "ate_regimen[always vs never]"
    )
    return _bootstrap_rows(spec, replicate, truth, result[name], failed)


'''
s = s.replace(old_tail, new_tail)
p.write_text(s, encoding="utf-8", newline="\n")

# ------------------------------------------------------------- runner
p = root / "canonical_full_refit_bootstrap.py"
s = p.read_text(encoding="utf-8")
s = s.replace("SEED = 20261002\n", "SEED = 20261013\n")
s = s.replace(
    '''#: The bootstrap replicates inside each study replicate.
BOOTSTRAP_REPLICATES = 400
''',
    '''#: The bootstrap replicates inside each study replicate.  The Monte Carlo error of B
#: averages over the study replicates, so 200 is enough, and it halves the cost of 400.
BOOTSTRAP_REPLICATES = 200

#: The study replicates of every property cell, sized before the run from
#: :func:`calibration_pass_probability`: a cell whose true SE ratio is 0.98 and whose coverage
#: is nominal passes with probability at least 0.95.
PROPERTY_REPLICATES = 4_000
''',
)
s = re.sub(r'"replicates": (2_400|1_200|1_000), ', '"replicates": PROPERTY_REPLICATES, ', s)
s = s.replace('"bootstrap": BOOTSTRAP_REPLICATES', '"bootstrap": BOOTSTRAP_REPLICATES')
anchor = "def property_cells() -> dict[str, tuple[str, ...]]:"
s = s.replace(
    anchor,
    '''def calibration_pass_probability(
    replicates: int,
    *,
    true_se_ratio: float,
    coverage: float = 0.95,
    se_noise: float = 0.0,
    confidence_level: float = 0.99,
    se_band: tuple[float, float] = (0.93, 1.07),
    coverage_band: tuple[float, float] = (0.92, 0.98),
) -> float:
    """The chance a cell passes the ``interval_calibration`` rule, by a normal approximation.

    The SE-ratio estimate is normal about the true ratio with relative variance
    ``1 / (2 (R - 1))`` from the empirical spread, plus ``se_noise**2 / R`` from the reported
    standard errors.  Its 99% interval is that estimate plus or minus ``z`` standard errors, and
    it must lie inside ``se_band``.  The coverage estimate is normal about ``coverage`` with
    variance ``c (1 - c) / R``, and its 99% interval must lie inside ``coverage_band``.  The two
    are treated as independent.

    Parameters
    ----------
    replicates : int
        The study replicates ``R``.
    true_se_ratio : float
        The mean reported standard error over the true sampling spread.
    coverage : float, default=0.95
        The true coverage.
    se_noise : float, default=0.0
        The relative spread of one reported standard error.
    confidence_level : float, default=0.99
        The level of both intervals.
    se_band : tuple of float, default=(0.93, 1.07)
        The calibration band of the SE ratio.
    coverage_band : tuple of float, default=(0.92, 0.98)
        The calibration band of coverage.

    Returns
    -------
    float
        The pass probability.
    """
    z = float(norm.ppf(0.5 + confidence_level / 2.0))
    spread = true_se_ratio * float(
        np.sqrt(1.0 / (2.0 * (replicates - 1)) + se_noise**2 / replicates)
    )
    ratio = norm.cdf((se_band[1] - z * spread - true_se_ratio) / spread) - norm.cdf(
        (se_band[0] + z * spread - true_se_ratio) / spread
    )
    width = float(np.sqrt(coverage * (1.0 - coverage) / replicates))
    covered = norm.cdf((coverage_band[1] - z * width - coverage) / width) - norm.cdf(
        (coverage_band[0] + z * width - coverage) / width
    )
    return float(max(ratio, 0.0) * max(covered, 0.0))


'''
    + anchor,
)
s = s.replace(
    "import numpy as np\nimport pandas as pd\n",
    "import numpy as np\nimport pandas as pd\nfrom scipy.stats import norm\n",
)
s = s.replace(
    '''def budget_core_seconds(timings: Mapping[str, float]) -> dict[str, float]:
    """Extrapolate per-replicate timings to the declared replicate counts.

    Parameters
    ----------
    timings : Mapping of str to float
        Seconds per study replicate of each fit group, measured by a smoke pass.

    Returns
    -------
    dict of str to float
        Core-seconds per group at the declared replicate count.
    """
    return {name: timings[name] * specs[0]["replicates"] for name, specs in groups().items()}''',
    '''def budget_core_seconds(
    timings: Mapping[str, float], *, smoke_bootstrap: int = BOOTSTRAP_REPLICATES
) -> dict[str, float]:
    """Extrapolate per-replicate timings to the declared replicate counts.

    A bootstrap group's cost is proportional to its bootstrap replicates, so a smoke pass
    taken at ``smoke_bootstrap`` scales by ``BOOTSTRAP_REPLICATES / smoke_bootstrap``.

    Parameters
    ----------
    timings : Mapping of str to float
        Seconds per study replicate of each fit group, measured by a smoke pass.
    smoke_bootstrap : int, default=BOOTSTRAP_REPLICATES
        The bootstrap replicates the smoke pass ran.

    Returns
    -------
    dict of str to float
        Core-seconds per group at the declared replicate count.
    """
    out = {}
    for name, specs in groups().items():
        scale = BOOTSTRAP_REPLICATES / smoke_bootstrap if specs[0]["bootstrap"] else 1.0
        out[name] = timings[name] * scale * specs[0]["replicates"]
    return out''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
