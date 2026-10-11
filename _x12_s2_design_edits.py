from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")


def edit(path, pairs):
    p = ROOT / path
    s = p.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert old in s, (path, old[:70])
        s = s.replace(old, new, 1)
    p.write_bytes(s.encode("utf-8"))


edit("tests/studies/longitudinal_mtp_common.py", [
("""from sklearn.dummy import DummyClassifier, DummyRegressor
""", """from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
"""),
("""    if configuration in {"overfit_crossfit", "overfit_control"}:
        return (
            DecisionTreeClassifier(min_samples_leaf=1, random_state=0),
            DecisionTreeRegressor(min_samples_leaf=1, random_state=0),
            oracle,
        )
""", """    if configuration in {"overfit_crossfit", "overfit_control"}:
        return (
            ExtraTreesClassifier(**OVERFIT_ENSEMBLE),
            ExtraTreesRegressor(**OVERFIT_ENSEMBLE),
            oracle,
        )
"""),
("""def continuous_learners(
    configuration: str, edges: tuple[Any, Any], *, extra: int = 0
) -> tuple[Any, Any, Any]:""", """#: The outcome learners of the overfitting pair: an extra-trees ensemble without bootstrap
#: and with leaves of one row.  Each tree interpolates its training rows, so in sample every
#: residual is zero, while the average over trees is smooth at a shifted dose.  So the in-sample
#: influence curve keeps only the plug-in's spread and loses the outcome noise.  A single fully
#: grown tree, the design of the first two runs, returns one training outcome at a shifted dose,
#: so its plug-in carries that noise and the control could not reach its ceiling
#: (``tests/diagnostics/longitudinal_mtp_overfit_design``).
OVERFIT_ENSEMBLE: dict[str, Any] = {
    "n_estimators": 50,
    "min_samples_leaf": 1,
    "bootstrap": False,
    "random_state": 0,
}


def continuous_learners(
    configuration: str, edges: tuple[Any, Any], *, extra: int = 0
) -> tuple[Any, Any, Any]:"""),
])

edit("tests/studies/longitudinal_mtp_properties.py", [(
"""``crossfit_overfitting``        ``up`` with fully grown trees and a noise column: five folds""",
"""``crossfit_overfitting``        ``up`` with interpolating extra-trees outcome learners and a
                                noise column: five folds""")])

edit("tests/studies/evidence/descriptions.py", [(
"""    ("crossfit_overfitting", "cross_fitted_mtp_ltmle"): (
        "five-fold policy LTMLE with fully grown outcome trees",""",
"""    ("crossfit_overfitting", "cross_fitted_mtp_ltmle"): (
        "five-fold policy LTMLE with interpolating extra-trees outcome learners",""")])
