"""Hash the weights plot's SVG, PNG and notes for one arm (run from the arm's worktree)."""

import functools
import hashlib
import io
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, ".")
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from cleverly import plotting  # noqa: E402
from cleverly.datasets import make_longitudinal  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from cleverly.plotting import _core  # noqa: E402
from tests.unit import _capability_sweep_support as sweep  # noqa: E402

plt.rcParams["svg.hashsalt"] = "j3b"


def ltmle(**over):
    frame, _ = make_longitudinal(n=300, seed=0)
    settings = {
        "n_folds": 1, "random_state": 0, "outcome_learner": LinearRegression(),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "censoring_learner": LogisticRegression(max_iter=1000), **over,
    }
    regs = {"always": 1, "never": 0, "first": [1, 0]}
    return LTMLE(regs, **settings).fit(
        frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
        time_varying=[[], ["L2"]], censoring=["C1", "C2"],
    )


routes = {
    "bounded3": functools.partial(ltmle, g_bounds=(0.3, 1.0)),
    "repeats": functools.partial(ltmle, n_folds=2, repeats=2),
    "iterated": sweep.fit_ltmle,
    "hazard": sweep.fit_hazard,
    "hazard_multi": sweep.fit_hazard_multinode,
    "ipsi": sweep.fit_ipsi,
    "sdr_mtp": sweep.fit_sdr_mtp_censored,
    "weighted": sweep.fit_ltmle_known_sample_weights,
    "competing": sweep.fit_competing,
    "repeated": sweep.fit_repeated,
    "learned": sweep.fit_learned_regimen,
}


def labels(result):
    return list(dict.fromkeys(f.regimen.label for f in result.repeats[0].fits.values()))


def causes(result):
    return list(dict.fromkeys(f.cause for f in result.repeats[0].fits.values()))


def one(fig):
    svg, png = io.BytesIO(), io.BytesIO()
    fig.savefig(svg, format="svg", metadata={"Date": None})
    fig.savefig(png, format="png", metadata={"Software": None})
    out = (
        hashlib.sha256(svg.getvalue()).hexdigest()[:10],
        hashlib.sha256(png.getvalue()).hexdigest()[:10],
        hashlib.sha256(repr(_core.notes(fig)).encode()).hexdigest()[:10],
    )
    plt.close(fig)
    return out


for name, make in routes.items():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = make()
        regs = labels(result)
        calls = {"first": {"regimens": regs[:1]}, "all": {"regimens": regs[:3]}}
        if result.n_repeats > 1:
            calls["repeat2"] = {"regimens": regs[:3], "repeat": 2}
        if len(causes(result)) > 1:
            calls["cause2"] = {"regimens": regs[:3], "cause": causes(result)[1]}
        for tag, kw in calls.items():
            try:
                print(name, tag, len(kw["regimens"]), *one(plotting.weights(result, **kw)),
                      flush=True)
            except Exception as error:  # noqa: BLE001
                print(name, tag, "error", type(error).__name__, str(error)[:80], flush=True)
