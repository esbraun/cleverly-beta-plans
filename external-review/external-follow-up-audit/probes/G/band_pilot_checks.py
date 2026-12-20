"""Independent arithmetic and synthetic boundary checks for the excluded pilot."""
import math
from dataclasses import replace
from statistics import mean, stdev

from scipy.stats import binom, t
from cleverly.validation._readings import placebo_reading


def require(ok, label):
    if not ok:
        raise ValueError(label)


def close(a, b):
    return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, abs_tol=1e-10, rel_tol=1e-9)


def reading(values, se, original):
    m, s = mean(values), stdev(values)
    floor = 1e-12 * (se if se is not None and math.isfinite(se) and se > 0
                     else max(1., abs(original)))
    if s <= floor:
        if abs(m) <= floor:
            return "constant_zero", math.nan, math.nan, False
        return "constant_nonzero", math.copysign(math.inf, m), 0., True
    score = math.sqrt(len(values)) * m / s
    p = float(2 * t.sf(abs(score), len(values) - 1))
    return "t", score, p, p < .05


def decision_ok(rung, passed, verdict, eligible, reject):
    if not eligible:
        return rung == "L0" and passed is None and verdict == "descriptive"
    return (rung == "L2" and isinstance(passed, bool) and passed != reject
            and verdict == ("failed" if reject else "passed"))


def pilot_gate(hits, wrong, complete):
    return complete == 3 and hits >= 2 and wrong == 0


def screen(count, valid, total, p):
    # Boundary tests only. No outer study is launched by this module.
    if valid != total:
        return None
    tail = float(binom.sf(count - 1, total, p))
    return tail < .001, .0001 <= tail <= .01


def plant_gate(hits, valid, total):
    return valid == total and 5 * hits >= 4 * total


def eligible_count(rows):
    return sum(row["rung"] == "L2" and row["complete"] for row in rows)


def tripwires():
    cases = [([offset] * 20, 1., 0., kind)
             for offset, kind in [(0., "constant_zero"), (5e-13, "constant_zero"),
                                  (2e-12, "constant_nonzero"), (-2e-12, "constant_nonzero")]]
    for se in (None, 0., math.nan, math.inf):
        cases.extend([([2e-12] * 20, se, -4., "constant_zero"),
                      ([-8e-12] * 20, se, -4., "constant_nonzero")])
    cases.append(([0., 1., 2.], 1e12, 0., "constant_zero"))
    for score in (2., -2.2):
        values = [x + score / math.sqrt(19) for x in [-1.] * 10 + [1.] * 10]
        cases.append((values, 1., 0., "t"))
    for values, se, original, kind in cases:
        expected, score, p, reject = reading(values, se, original)
        test = placebo_reading(values, std_error=se, scale=original)
        require(test.kind == expected == kind and close(test.t, score)
                and close(test.pvalue, p) and test.rejects == reject, "synthetic reading")
        if kind == "t":
            require(close(score, 2. if score > 0 else -2.2) and reject == (score < 0),
                    "ordinary t control")
    require(not replace(test, pvalue=.05).rejects and
            replace(test, pvalue=math.nextafter(.05, 0.)).rejects, "p boundary")
    for total, p, k in ((1250, .05, 89), (1250, .10, 160), (5000, .05, 300), (5000, .10, 568)):
        require(not screen(k-1, total, total, p)[0] and screen(k, total, total, p)[0]
                and screen(k, total-1, total, p) is None, "count boundary")
    require(screen(89, 1250, 1250, .05)[1] and not screen(89, 1250, 1250, .10)[1],
            "one endpoint trigger")
    for total, k in ((100, 80), (400, 320)):
        require(plant_gate(k, total, total) and not plant_gate(k-1, total, total)
                and not plant_gate(k, total-1, total), "plant boundary")
    require(pilot_gate(2, 0, 3) and not pilot_gate(1, 0, 3) and not pilot_gate(2, 1, 3)
            and not pilot_gate(2, 0, 2), "pilot gate")
    a = dict(rung="L2", complete=True, support="supported")
    require(eligible_count([a, dict(a, support="experimental")]) == 2
            and eligible_count([a, dict(a, rung="L0"), dict(a, complete=False)]) == 1,
            "support vs eligibility")
    require(decision_ok("L2", True, "passed", True, False)
            and not decision_ok("L2", False, "failed", True, False)
            and not decision_ok("L2", None, "descriptive", True, False)
            and not decision_ok("L0", None, "descriptive", True, False), "verdict mutation")
    return dict(synthetic_readings=len(cases), p_boundary=True, size_cutoffs=4,
                plant_cutoffs=2, pilot_gate=True, eligibility=True, flipped=True, trigger=True)
