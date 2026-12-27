# ruff: noqa: E402 (the arguments are set before the probes are imported)
"""Finding 3: the ends of a learned rule's bound, on the scale that its limits read.

    PYTHONPATH=. python rule_scale_probe.py LAW DRAWS JOBS OUT.csv [FIRST]
Run from the root of a checkout. LAW is `s1` (the law of lr_probe.py, against the study's learners) or
`constant` (the law of rule_probe.py at n = 3,000, against the exact influence curve). For each end:
`published` is the shift as the committed probe reads it, the end of the point bound less the target
of the limit. `centre` is the shift of the number that the limit is built on, the estimate plus or
minus the strength times the fold-norm scale, with that scale's own curve and standard error.
"""

import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

LAW, DRAWS, JOBS, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
FIRST = int(sys.argv[5]) if len(sys.argv) > 5 else 0
sys.path.insert(0, str(Path.cwd() / "tests" / "diagnostics" / "x341_uncounted_learners"))
if LAW == "s1":
    sys.argv = ["lr_probe.py", os.devnull, "1", "1"]
    import lr_probe as probe
else:
    os.environ["SIGNAL"] = "2"
    sys.argv = ["rule_probe.py", os.devnull, "0", "1", "rule", "moderate", "3000", "2"]
    import rule_probe as probe
import numpy as np
import pandas as pd

from cleverly.exceptions import CapabilityError
from cleverly.interventions import LearnedRule
from cleverly.interventions.learned import fold_rules
from cleverly.sensitivity import omitted_variable as ov

warnings.filterwarnings("ignore")
Z = 1.6448536
STRENGTHS = {"default": (0.03, 0.03), "measured": (0.3, 0.2)}
ENDS = ((-1, "lower"), (1, "upper"))


def s1(r):
    law, base = probe.law, probe.base
    frame, parameter, rows = law.draw("S1", 2000, 343_000_000 + r), law.PARAMETERS["S1"][0], []
    for kind, pair in (("declared", probe.DECLARED), ("boost", probe.BOOST)):
        base.outcome_learner, base.treatment_learner = pair
        fit = law.fit("S1", frame, r)
        truth = law.parameter_truth("S1", parameter, law.split_rules("S1", fit))
        for name, (cf_y, cf_d) in STRENGTHS.items():
            strength = law.strength_of(cf_y, cf_d, 1.0)
            try:
                b = ov.omitted_variable_bounds(fit, parameter.name, cf_y=cf_y, cf_d=cf_d)
                limits = b.ci_lower, b.ci_upper
                elements = ov.sensitivity_elements(fit, parameter.name)
            except CapabilityError:
                continue
            for (side, end), limit in zip(ENDS, limits, strict=True):
                target, point = truth.target(end, strength), getattr(b, end)
                read = law.end_reading("S1", fit, parameter, elements, b, end)
                rows.append(
                    {
                        "draw": r,
                        "learner": kind,
                        "strength": name,
                        "end": end,
                        "published": (point - target) / (abs(limit - point) / Z),
                        "centre": (read.center - target) / read.std_error,
                        "own_scale": (point - truth.exact(end, strength)) / read.std_error,
                        "raw_centre": read.center - target,
                        "raw_estimate": fit[parameter.name].psi - truth.value,
                        "se": read.std_error,
                        "gap": side * (read.center - point) / read.std_error,
                        "true_gap": strength
                        * truth.sigma
                        * (truth.nu_bar - truth.nu)
                        / read.std_error,
                        "covered": side * (limit - target) >= 0,
                        "clamped": read.clamped,
                    }
                )
    return rows


def constant(r):
    p, n = probe, probe.N
    rng = np.random.default_rng([3281, r, n, p.P, int(p.SCALE)])
    w = rng.normal(size=(n, p.P))
    treat, eta = w[:, :4] @ p.B[: p.P], w[:, :4] @ p.C[: p.P]
    g = p.expit(-0.4 + treat)
    a = rng.binomial(1, g).astype(float)
    q = p.risk(a, eta)
    y = rng.binomial(1, q).astype(float)
    frame = pd.DataFrame(w, columns=[f"W{i}" for i in range(p.P)]).assign(A=a, Y=y)
    fit = (
        p.TMLE(
            outcome_learner=p.boosting(),
            treatment_learner=p.boosting(),
            simultaneous=False,
            random_state=r,
            learned_rule=LearnedRule(),
            n_folds=10,
            cv_evaluation=True,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )
    (name,) = p.TARGETS
    psi, s2, nu2 = p.TRUTH[name]
    rules = np.asarray(fold_rules(fit.nuisance), dtype=float)
    share = rules.mean(axis=1)
    folds = [np.asarray(test) for _, test in fit.nuisance.folds]
    own = np.empty(n)
    fold = np.empty(n, dtype=int)
    for v, test in enumerate(folds):
        own[test], fold[test] = rules[test, v], v
    psi -= np.mean((1 - share) * (p.risk(1, eta) - p.risk(0, eta)))
    full = np.mean(1 / g)
    norms = np.array([nu2 * np.mean(d / g + (1 - d) / (1 - g)) / full for d in rules.T])
    combined = nu2 * np.mean(share**2 / g + (1 - share) ** 2 / (1 - g)) / full
    nu_bar, sigma = np.sqrt(norms).mean(), np.sqrt(s2)
    inverse = np.where(a == 1, own, 1 - own) / np.where(a == 1, g, 1 - g)
    phi = inverse * (y - q) + (1 - own) * p.risk(0, eta) + own * p.risk(1, eta) - psi
    moment = 2 * ((1 - own) / (1 - g) + own / g) - inverse**2
    noise = ((y - q) ** 2 - s2) / (2 * sigma)
    scale = sigma * nu_bar
    # As published: one aggregate norm in the derivative, and the end of the point bound.
    pooled = (nu_bar**2 * ((y - q) ** 2 - s2) + s2 * (moment - nu_bar**2)) / (2 * scale)
    # The fold-norm scale: each row reads the norm of its own fold.
    correct = nu_bar * noise + sigma * (moment - norms[fold]) / (2 * np.sqrt(norms[fold]))
    rows = []
    for label, (cf_y, cf_d) in STRENGTHS.items():
        s = np.sqrt(cf_y * cf_d / (1 - cf_d))
        try:
            b = ov.omitted_variable_bounds(fit, name, cf_y=cf_y, cf_d=cf_d)
        except CapabilityError as error:
            rows.append({"draw": r, "strength": label, "end": "bound", "refused": str(error)[:70]})
            continue
        try:
            limits = b.ci_lower, b.ci_upper
            nu_read = ov.sensitivity_elements(fit, name).max_bias_limit
        except CapabilityError as error:
            rows.append({"draw": r, "strength": label, "end": "limit", "refused": str(error)[:70]})
            continue
        for (side, end), limit in zip(ENDS, limits, strict=True):
            target, point = psi + side * s * scale, getattr(b, end)
            old, new = phi + side * s * pooled, phi + side * s * correct
            sd, centre = new.std() / np.sqrt(n), fit[name].psi + side * s * nu_read
            rows.append(
                {
                    "draw": r,
                    "learner": "boost",
                    "strength": label,
                    "end": end,
                    "refused": "",
                    "published": (point - target - old.mean()) / (old.std() / np.sqrt(n)),
                    "centre": (centre - target - new.mean()) / sd,
                    "gap": side * (centre - point) / sd,
                    "true_gap": s * sigma * (nu_bar - np.sqrt(combined)) / sd,
                    "estimate": (fit[name].psi - psi - phi.mean()) / (phi.std() / np.sqrt(n)),
                    "covered": side * (limit - target) >= 0,
                }
            )
    return rows


if __name__ == "__main__":
    with Pool(JOBS) as pool:
        work = pool.imap_unordered(s1 if LAW == "s1" else constant, range(FIRST, FIRST + DRAWS))
        d = pd.DataFrame([row for rows in work for row in rows])
    d.to_csv(OUT, index=False, float_format="%.7g")
