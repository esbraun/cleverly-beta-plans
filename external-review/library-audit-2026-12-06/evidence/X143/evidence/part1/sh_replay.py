"""X143 part 1: replay study SH1 draws with the baseline and the candidate linear quantile fit.

Usage: python sh_replay.py STREAM START STOP OUT.jsonl   (STREAM primary|property)
Run from the cleverly-tmle checkout at the candidate commit. For each draw it fits the
declared TMLE once, then computes the declared bounds twice: with the baseline default
candidates (scikit-learn ``QuantileRegressor(alpha=0, solver="highs")``) and with the
candidate's (``_LinearQuantile``). It records every bound end and SE at both Gammas, the
selected quantile learner per side, and every candidate's held-out pinball risk.
"""
import json, sys, warnings

import numpy as np

sys.path.insert(0, ".")
from cleverly.sensitivity import marginal as mm  # noqa: E402
from tests.studies import marginal_bound_coverage as sh  # noqa: E402
from tests.studies.evidence.seeds import stream_seed  # noqa: E402

stream, start, stop, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
candidate_candidates = mm._default_quantile_candidates


def baseline_candidates(tau, seed):
    from sklearn.linear_model import QuantileRegressor

    built = candidate_candidates(tau, seed)
    built["linear quantile"] = QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")
    return built


risks = []
original_pinball = mm._pinball


def recording_pinball(*args, **kwargs):
    value = original_pinball(*args, **kwargs)
    risks.append(value)
    return value


mm._pinball = recording_pinball


def run(result, candidates):
    mm._default_quantile_candidates = candidates
    risks.clear()
    bounds = mm.marginal_sensitivity_bounds(result, (sh.CONTROL_GAMMA, sh.GAMMA))
    rows = {
        f"{row.gamma}": [row.lower, row.upper, row.lower_std_error, row.upper_std_error]
        for row in bounds.rows
    }
    return rows, list(risks)


with open(out, "a") as handle:
    for replicate in range(start, stop):
        if stream == "primary":
            frame, _ = sh.draw_scenario("SH1", sh.PRIMARY_N, replicate)
        else:
            seed = stream_seed(sh.STUDY, "property_sample", "interval_calibration", "SH1", replicate)
            frame, _ = sh.draw_from_seed("SH1", sh.PRIMARY_N, seed)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = sh.fit("SH1", frame)
            base, base_risks = run(result, baseline_candidates)
            cand, cand_risks = run(result, candidate_candidates)
        handle.write(json.dumps({"stream": stream, "replicate": replicate, "baseline": base,
                                 "candidate": cand, "baseline_risks": base_risks,
                                 "candidate_risks": cand_risks}) + "\n")
        handle.flush()
