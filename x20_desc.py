from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/studies/evidence/descriptions.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    '''    "l4_ate_mid": "L4 difference, mid versus high",
}''',
    '''    "l4_ate_mid": "L4 difference, mid versus high",
    # The full-refit bootstrap and derived-contrast study.  Each label names the quantity,
    # the law and the fit; a ``boot_`` label reads the percentile interval of the bootstrap.
    "rr_end_of_study": "log risk ratio of always versus never, end-of-study law",
    "or_end_of_study": "log odds ratio of always versus never, end-of-study law",
    "rr_survival": "log risk ratio of always versus never at t = 4, four-node survival law",
    "survival_rr_survival": (
        "log ratio of the survival probabilities of always versus never at t = 4, four-node law"
    ),
    "rmst_survival": "RMST of always up to t = 5, four-node survival law",
    "rmst_contrast_survival": "RMST contrast of always versus never up to t = 5, four-node law",
    "rmst_crossfit": "RMST of always up to t = 5, four-node law, five folds",
    "rmst_contrast_crossfit": "RMST contrast up to t = 5, four-node law, five folds",
    "boot_ey_end_of_study": "bootstrap percentile interval of the always mean, end-of-study law",
    "boot_ate_end_of_study": "bootstrap percentile interval of the always-never contrast",
    "boot_ey_crossfit": "bootstrap percentile interval of the always mean, five folds",
    "boot_ate_crossfit": "bootstrap percentile interval of the contrast, five folds",
    "boot_risk2_survival": "bootstrap percentile interval of the always risk at t = 2",
    "boot_risk4_survival": "bootstrap percentile interval of the always risk at t = 4",
    "boot_rmst_survival": "bootstrap percentile interval of the always RMST up to t = 5",
    "boot_ey_clustered": "cluster-bootstrap percentile interval of the always mean, 60 clusters",
    "boot_ate_clustered": "cluster-bootstrap percentile interval of the contrast, 60 clusters",
    "boot_ate_point_tmle": "bootstrap percentile interval of the point-treatment ATE",
}''',
)
sub(
    '''    "cleverly-cde-tmle": "`cleverly` controlled direct-effect TMLE",''',
    '''    "cleverly-cde-tmle": "`cleverly` controlled direct-effect TMLE",
    "cleverly-ltmle-derived": "`cleverly` LTMLE ratio contrast",''',
)
sub(
    '''SCENARIOS: dict[str, str] = {
    "binary": "binary-outcome law",''',
    '''SCENARIOS: dict[str, str] = {
    "binary": "binary-outcome law",
    "end_of_study_ratio": "two-node end-of-study law, saturated cell-mean learners",''',
)
sub(
    '''    "risk_regimen": "cumulative risk under the plan",''',
    '''    "risk_regimen": "cumulative risk under the plan",
    "rr_regimen": "log risk ratio between the plans",
    "or_regimen": "log odds ratio between the plans",''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
