from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit(
    "src/cleverly/longitudinal/estimator.py",
    "LICENSED_BOOTSTRAP_DESIGNS: frozenset[str] = frozenset()\n",
    "#:\n"
    "#: The registered run licensed the in-sample end-of-study and single-cause survival kinds.\n"
    "#: The cross-fitted end-of-study cells over-cover (SE ratio about 1.25) and one cluster\n"
    "#: cell under-covers, so those kinds stay diagnostic (roadmap owner ``X20-bootstrap``).\n"
    'LICENSED_BOOTSTRAP_DESIGNS: frozenset[str] = frozenset(\n'
    '    {"end_of_study/in_sample", "survival/in_sample"}\n'
    ")\n",
)
edit(
    "tests/studies/evidence/red_cells.py",
    '''    # The two laws of the RM30 reporting study.''',
    '''    # The two longitudinal bootstrap kinds the X20 study measured red.  Rule 3 of the
    # study keeps each kind out of ``LICENSED_BOOTSTRAP_DESIGNS``.
    "X20-bootstrap": _keys(
        "full-refit-bootstrap-and-derived-contrasts",
        "property",
        "interval_calibration/boot_ey_crossfit__correctly_specified",
        "interval_calibration/boot_ate_crossfit__correctly_specified",
        "interval_calibration/boot_ate_clustered__correctly_specified",
    ),
    # The two laws of the RM30 reporting study.''',
)
edit(
    "docs/roadmap.md",
    "\n## Detailed implementation contracts\n",
    "| `X20-bootstrap` | the `interval_calibration` cells `boot_ey_crossfit__correctly_specified`, `boot_ate_crossfit__correctly_specified` and `boot_ate_clustered__correctly_specified` of `full-refit-bootstrap-and-derived-contrasts` | the declared rule 3 keeps the `end_of_study/cross_fit` and `end_of_study/cluster` kinds out of `LICENSED_BOOTSTRAP_DESIGNS`, so their bootstrap prints as a diagnostic. The cross-fitted cells over-cover with an SE ratio near 1.25, the direction the bootstrap contract predicts when two copies of one unit fall in different folds. The cluster contrast covers 0.924 with a 99% interval below the band. The owner closes when a re-declared resampling scheme for each kind passes a registered cell |\n"
    "\n## Detailed implementation contracts\n",
)
print("ok")
