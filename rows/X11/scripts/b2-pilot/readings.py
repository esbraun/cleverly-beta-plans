"""The pilot readings of learned-regimen-ltmle-three-node, as the design test pins them."""

import json
import sys

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm

sys.path.insert(0, ".")
from tests.studies import learned_regimen_ltmle_three_node as study  # noqa: E402

rows = [json.loads(line) for line in open(sys.argv[1])]
z = norm.ppf(0.975)
n = study.PRIMARY_N
bound = study.EFFICIENCY_BOUNDS["three_node"]


def arm(pseudo, mutation):
    got = sorted((r for r in rows if r["pseudo"] == pseudo and r["mutation"] == mutation), key=lambda r: (r["label"], r["draw"]))
    err = np.array([r["psi"] - r["truth"] for r in got])
    se = np.array([r["se"] for r in got])
    unt = np.array([r["untargeted"] - r["truth"] for r in got])
    global PSI, TRUTH
    PSI, TRUTH = np.array([r["psi"] for r in got]), np.array([r["truth"] for r in got])
    return got, err, se, unt


def covered(psi, se, truth):
    """Coverage of the reported interval: range-logit on [0, 1], as ``reported_inference`` gives
    it (rows that recorded ``ci`` match it to 1e-16; study design review S2)."""
    half = z * se / (psi * (1.0 - psi))
    return (expit(logit(psi) - half) <= truth) & (truth <= expit(logit(psi) + half))


def misses(psi, se, truth):
    """The shares of draws whose reported interval lies wholly below and wholly above the truth,
    and the same for the symmetric Wald interval (reported, not gated; review m4)."""
    half = z * se / (psi * (1.0 - psi))
    return {
        "below": float(np.mean(expit(logit(psi) + half) < truth)),
        "above": float(np.mean(expit(logit(psi) - half) > truth)),
        "wald_below": float(np.mean(psi + z * se < truth)),
        "wald_above": float(np.mean(psi - z * se > truth)),
    }


def calib(err, se, psi=None, truth=None, wald=False):
    sd = err.std(ddof=1)
    hit = np.abs(err) <= z * se if wald else covered(psi, se, truth)
    return {"ratio": float(se.mean() / sd), "bias": float(err.mean() / sd), "coverage": float(np.mean(hit))}


out = {}
_, err, se, unt = arm("declared", False)
out["declared"] = calib(err, se, PSI, TRUTH)
# The derived controls read symmetric Wald intervals, as calibration_controls builds them.
out["shrunken"] = calib(err, 0.8 * se, wald=True)
out["shrunken_range_logit"] = calib(err, 0.8 * se, PSI, TRUTH)["coverage"]
out["declared_misses"] = misses(PSI, se, TRUTH)
noise = np.random.default_rng(20271964).standard_normal(len(err)) * bound / np.sqrt(n)
out["noise"] = calib(err + noise, se, wald=True)
sd = err.std(ddof=1)
out["necessity_three_node"] = {"positive": float(err.mean() / sd), "control": float(unt.mean() / unt.std(ddof=1)), "displacement": float((unt.mean() - err.mean()) / sd)}
_, lerr, lse, _ = arm("declared", True)
paired = np.array([r["psi"] - r["truth"] for r in sorted((r for r in rows if r["label"] == 20271961 and not r["mutation"]), key=lambda r: r["draw"])])
psd = paired.std(ddof=1)
out["locality"] = {"positive": float(paired.mean() / psd), "control": float(lerr.mean() / lerr.std(ddof=1)), "displacement": float((lerr.mean() - paired.mean()) / psd)}
_, serr, sse, sunt = arm("squared_w1", False)
ssd = serr.std(ddof=1)
out["squared_w1"] = {**calib(serr, sse, PSI, TRUTH), "control_coverage": float(np.mean(np.abs(serr) <= z * 0.8 * sse))}
out["squared_w1_control_range_logit"] = calib(serr, 0.8 * sse, PSI, TRUTH)["coverage"]
out["squared_w1_misses"] = misses(PSI, sse, TRUTH)
out["necessity_squared_w1"] = {"positive": float(serr.mean() / ssd), "control": float(sunt.mean() / sunt.std(ddof=1)), "displacement": float((sunt.mean() - serr.mean()) / ssd)}
out["seconds"] = float(np.mean([r["seconds"] for r in rows if not r.get("refit")]))
# The pinned rate is label 20271966's (4 processes on 4 cores, so CPU-seconds per fit).
out["seconds_by_label"] = {str(label): float(np.mean([r["seconds"] for r in rows if r["label"] == label and not r.get("refit")])) for label in sorted({r["label"] for r in rows})}
print(json.dumps({k: ({kk: round(vv, 6) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 4)) for k, v in out.items()}, indent=1))
