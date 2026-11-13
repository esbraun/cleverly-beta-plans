"""Per-fit seconds of the shipped option at 817d5d5, one core, for the rev 4 budget."""

from __future__ import annotations

import functools
import json
import sys
import time
import warnings

warnings.filterwarnings("ignore")

from cleverly.longitudinal import LTMLE, SDR  # noqa: E402
from tests.diagnostics.fix5_heavy_ratios import probes  # noqa: E402
from tests.studies import canonical_mtp_boundaries as bstudy  # noqa: E402
from tests.studies import canonical_mtp_pricing as pstudy  # noqa: E402
from tests.studies import mtp_boundaries_common as lb  # noqa: E402
from tests.studies import mtp_boundaries_properties as bprop  # noqa: E402
from tests.studies import mtp_pricing_common as lp  # noqa: E402
from tests.studies import mtp_pricing_properties as pprop  # noqa: E402


def option(module, on: bool):
    module.LTMLE = functools.partial(LTMLE, variance="policy_weighted") if on else LTMLE
    module.SDR = functools.partial(SDR, variance="policy_weighted") if on else SDR


def timed(label, fn, reps):
    out = []
    for rep in range(reps):
        t0 = time.process_time()
        w0 = time.perf_counter()
        fn(rep)
        out.append((time.process_time() - t0, time.perf_counter() - w0))
    cpu = sorted(c for c, _ in out)[len(out) // 2]
    wall = sorted(w for _, w in out)[len(out) // 2]
    print(json.dumps({"job": label, "reps": reps, "cpu_s": round(cpu, 2), "wall_s": round(wall, 2)}),
          flush=True)


def law_p(tau, n, est, var, labels=("natural_prices", "price_down"), learner=None):
    def run(rep):
        frame = lp.sample(n, 7_700_000 + rep, tau)
        m = probes.pricing_model(tau, labels, est, treatment_learner=learner, variance=var)
        m.fit(frame, outcome="Y", **pstudy.roles(tau))
    return run


def law_b(law, labels, n, est, outcome, var, ratio="density", pseudo=None, g=None):
    def run(rep):
        option(bstudy, var)
        frame = lb.SAMPLERS[law](n, 7_800_000 + rep)
        bstudy.fit(frame, law, labels, estimator=est, outcome=outcome, ratio=ratio,
                   treatment_learner=g, pseudo_learner=pseudo)
        option(bstudy, False)
    return run


def p_cal(label, n, var):
    def run(rep):
        option(pstudy, var)
        frame = lp.sample(n, 7_900_000 + rep, pprop.CELLS[label][0])
        pprop.calibration_fit(label, frame)
        option(pstudy, False)
    return run


def b_cal(label, n, var):
    def run(rep):
        option(bstudy, var)
        frame = lb.SAMPLERS[lb.LAW_OF[bprop.CELLS[label][0]]](n, 7_950_000 + rep)
        bprop.calibration_fit(label, frame)
        option(bstudy, False)
    return run


JOBS = {
    "P5_5000_ltmle_ic": (law_p(5, 5_000, "ltmle", "influence_curve"), 3),
    "P5_5000_ltmle_pw": (law_p(5, 5_000, "ltmle", "policy_weighted"), 3),
    "P5_5000_sdr_pw": (law_p(5, 5_000, "sdr", "policy_weighted"), 3),
    "P2_5000_ltmle_pw": (law_p(2, 5_000, "ltmle", "policy_weighted"), 3),
    "P2_5000_sdr_pw": (law_p(2, 5_000, "sdr", "policy_weighted"), 3),
    "P5_5000_learned_ltmle_pw": (law_p(5, 5_000, "ltmle", "policy_weighted", learner=lp.QuadraticLogistic()), 2),
    "P3_5600_ltmle_ic": (law_p(3, 5_600, "ltmle", "influence_curve"), 3),
    "P3_5600_sdr_ic": (law_p(3, 5_600, "sdr", "influence_curve"), 3),
    "P3_5600_ltmle_pw": (law_p(3, 5_600, "ltmle", "policy_weighted"), 2),
    "P5_73600_ltmle_pw": (law_p(5, 73_600, "ltmle", "policy_weighted"), 1),
    "P5_73600_sdr_pw": (law_p(5, 73_600, "sdr", "policy_weighted"), 1),
    "Pcal_up_oracle_tau5_4000": (p_cal("up_oracle_tau5", 4_000, False), 3),
    "Pcal_up_learned_classifier_tau5_4000": (p_cal("up_learned_classifier_tau5", 4_000, False), 2),
    "B_p4_4000_correct_ltmle_pw": (law_b("B", ("natural", "p4"), 4_000, "ltmle", "correct", True), 2),
    "B_p4_4000_correct_sdr_pw": (law_b("B", ("natural", "p4"), 4_000, "sdr", "correct", True, pseudo=lb.UnitRangePseudo()), 2),
    "B_p4_5000_primary_ltmle_pw": (law_b("B", ("natural", "p4"), 5_000, "ltmle", "primary", True), 2),
    "B_p4_5000_primary_sdr_pw": (law_b("B", ("natural", "p4"), 5_000, "sdr", "primary", True), 2),
    "Batom_6400_primary_ltmle_pw": (law_b("B_atom", lb.B_ATOM_LABELS, 6_400, "ltmle", "primary", True), 2),
    "Batom_6400_primary_sdr_pw": (law_b("B_atom", lb.B_ATOM_LABELS, 6_400, "sdr", "primary", True), 2),
    "Batom_6400_primary_ltmle_ic": (law_b("B_atom", lb.B_ATOM_LABELS, 6_400, "ltmle", "primary", False), 2),
    "Bcal_p5_6400": (b_cal("p5", 6_400, False), 2),
    "Bcal_p5_sdr_6400": (b_cal("p5_sdr", 6_400, False), 2),
    "B_p4_104400_primary_ltmle_pw_clf": (law_b("B", ("natural", "p4"), 104_400, "ltmle", "primary", True, ratio="classifier", g=lb.OracleRatio()), 1),
    "B_p4_104400_primary_sdr_pw_clf": (law_b("B", ("natural", "p4"), 104_400, "sdr", "primary", True, ratio="classifier", g=lb.OracleRatio()), 1),
    "B_p4_104400_correct_ltmle_ic_clf": (law_b("B", ("natural", "p4"), 104_400, "ltmle", "correct", False, ratio="classifier", g=lb.OracleRatio()), 1),
    "B_p4_104400_correct_sdr_ic_clf": (law_b("B", ("natural", "p4"), 104_400, "sdr", "correct", False, ratio="classifier", g=lb.OracleRatio(), pseudo=lb.UnitRangePseudo()), 1),
}

if __name__ == "__main__" and sys.argv[1] != "extra":
    for name in sys.argv[1:]:
        fn, reps = JOBS[name]
        try:
            timed(name, fn, reps)
        except Exception as exc:  # report and continue
            print(json.dumps({"job": name, "error": repr(exc)[:300]}), flush=True)

def _sl_job(rep):
    from cleverly.learners import SuperLearner
    option(bstudy, True)
    frame = lb.SAMPLERS["B"](4_000, 7_990_000 + rep)
    bstudy.fit(frame, "B", ("natural", "p4"), estimator="sdr", outcome="correct",
               pseudo_learner=SuperLearner(task="regression", clip=None))
    option(bstudy, False)


JOBS.update({
    "P5_73600_ltmle_ic": (law_p(5, 73_600, "ltmle", "influence_curve"), 1),
    "P5_73600_sdr_ic": (law_p(5, 73_600, "sdr", "influence_curve"), 1),
    "B_p4_104400_primary_ltmle_ic_clf": (law_b("B", ("natural", "p4"), 104_400, "ltmle", "primary", False, ratio="classifier", g=lb.OracleRatio()), 1),
    "SDR_superlearner_4000_pw": (_sl_job, 1),
})
if __name__ == "__main__" and sys.argv[1] == "extra":
    for name in ("P5_73600_ltmle_ic", "P5_73600_sdr_ic", "B_p4_104400_primary_ltmle_ic_clf", "SDR_superlearner_4000_pw"):
        fn, reps = JOBS[name]
        try:
            timed(name, fn, reps)
        except Exception as exc:
            print(json.dumps({"job": name, "error": repr(exc)[:300]}), flush=True)
