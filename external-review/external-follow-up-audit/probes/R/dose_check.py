"""Read only the excluded X158 pilot. No estimation, simulation or pilot coverage."""
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
from statistics import median

import numpy as np
from scipy.stats import beta, binom

RUN = Path(__file__).resolve().parents[2] / "runs"
BASE = RUN / "R-dose"
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
PLAN = "7956b9081a8211ce0807d8f1ace4e8edd73caeee"
MSM = ("coarse", "wrong", "fine", "uneven")
CURVE = ("alarm-a-2000", "alarm-a-4000", "contrast", "milder")
ALL = MSM + CURVE
LOW = ("The effective number of rows behind this dose-response point is below the declared "
       "floor, where no registered study measures the interval. X95 in docs/roadmap.md "
       "holds the measurements.")
HIGH = "The registered dose-response study measures this configuration (scenario binary, tail)."
PROBS = (.76, .897, .92, .925, .93, .935, .94, .945, .95)


def emit(kind, **data):
    print(json.dumps(dict(kind=kind, **data), allow_nan=False), flush=True)


def require(value, *info):
    if not value:
        raise ValueError(info)


def pairs(name):
    if name == "contrast":
        return list(product((.4, .5, 1.), (.1, .25, .5, 4.5, 4.75, 4.9)))
    return list(product((.8, 1.2), (2.5, 3.5, 4., 4.25)))


def finite(x):
    if isinstance(x, float):
        require(math.isfinite(x), "nonfinite")
    elif isinstance(x, list):
        for v in x:
            finite(v)
    elif isinstance(x, dict):
        finite(list(x.values()))


def validate_record(r, name, i):
    seed = 8158000 + i + (0 if name in MSM else 100*(1+CURVE.index(name)))
    require((r["kind"], r["cell"], r["i"], r["seed"], r["fitseed"]) ==
            ("pilot", name, i, seed, 8158900+i if name in MSM else seed), name, i, "key")
    require("error" not in r and r["seconds"] > 0 and r["process_peak_kib"] > 0, name, i)
    rows = r["rows"]
    for x in rows:
        require(x["issued"] is True and x["se"] > 0 and x["ci"][0] <= x["psi"] <= x["ci"][1]
                and len(x["ci"]) == 2 and x["ci"][0] < x["ci"][1], name, i, "interval")
    if name in MSM:
        require(len(rows) == 2 and all((x["label"], x["inference"]) ==
                ("experimental", "influence_curve") for x in rows), name, i, "msm")
        return []
    require([(x["h"], x["d"]) for x in rows] == pairs(name), name, i, "pairs")
    require(0 <= r["qdiff"] <= 1e-10 and 0 <= r["density_error"] and
            0 <= r["wrong_density_in_band"] <= 1 and max(x["no_density"] for x in rows) > 1e-10,
            name, i, "capture or mutation")
    low = 0
    for x in rows:
        require(x["window"] == x["window_check"] and
                0 < x["window"] <= (4000 if name == "alarm-a-4000" else 2000) and
                x["kish"] > 0 and 0 <= x["kish_error"] <= 1e-9 and
                0 <= x["retarget"] <= 1e-10 and x["os_se"] > 0, name, i, "diagnostics")
        below = x["window"] < 60 or x["kish"] < 60
        low += below
        expected = (("experimental", "low_dose_support_plugin", LOW) if below else
                    ("supported", "influence_curve", HIGH))
        require(x["below"] is below and (x["label"], x["inference"], x["reason"]) == expected,
                name, i, x["h"], x["d"], "classification")
    return ([f"DataWarning: {low} pair(s) have a node Kish effective size, or a window row count, "
             "below 60; their intervals are labelled low_dose_support_plugin"] if low else [])


def summarize():
    env = (RUN / "wave-dose-pilot.txt").read_text().splitlines()
    require(env[0] == PIN+" "+PLAN and all(k+" 1" in env for k in
            ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")), "provenance")
    require((BASE/"pilot.status").read_text().strip() == "0" and
            not (BASE/"pilot.stderr").read_bytes() and
            "Exit status: 0" in (BASE/"pilot.time").read_text(), "wrapper")
    records = [json.loads(line) for line in (BASE/"pilot.jsonl").read_text().splitlines()]
    finite(records)
    require(len(records) == 73 and records[-1] == dict(kind="end", attempts=56, failed=0),
            "completion")
    for name, row in zip(ALL, records[:8], strict=True):
        require(row["kind"] == "truth" and row["cell"] == name and
                0 <= row["max_change"] < 1e-10, name, "truth")
        target = row["expected"]
        if name in MSM:
            require(len(target["integral"]) == len(target["legacy"]) == 2 and
                    max(abs(a-b) for a,b in zip(target["integral"], records[0]["expected"]["integral"])) <= 1e-12,
                    "integral disagreement")
        else:
            require([(h,d) for h,d,_ in target["smooth"]] == pairs(name), "truth pairs")
            if name != "contrast":
                require(target == records[4]["expected"], "treatment-only variant")
    coarse = records[0]["expected"]
    delta = abs(coarse["legacy"][1]-coarse["integral"][1])
    require(delta > 1e-4, "legacy target insensitive")
    emit("provenance", pin=PIN, plans=PLAN, integral=coarse["integral"], legacy_gap=delta,
         max_change=max(r["max_change"] for r in records[:8]), reasons=[HIGH, LOW])
    alerts = []
    for j, name in enumerate(ALL):
        group = records[8+8*j:16+8*j]
        rows, clock = group[:-1], group[-1]
        require((clock["kind"], clock["cell"]) == ("group", name), "group", name)
        for i, r in enumerate(rows):
            expected = validate_record(r, name, i)
            if r["warnings"] != expected:
                alerts.append([name, i, "warnings", r["warnings"], expected])
        points = [x for r in rows for x in r["rows"]]
        wall = clock["seconds"]
        slow = max(r["seconds"] for r in rows)
        require(wall >= slow, name, "group timing")
        stages = ({"fresh":140, **({"history":29 if name == "fine" else 42} if name != "uneven" else {})}
                  if name in MSM else {"main":4000, "conditional":16000})
        # One fresh pool per checkpoint block. Include observed group overhead
        # and 60 s per snapshot, plus a separate 50% attempt reserve.
        startup = math.ceil(wall-slow)
        block = 7 if name in MSM else 210
        cost = lambda n: math.ceil(1.5*slow*math.ceil(n/7)) + startup + 60
        def forecast(n):
            full, rest = divmod(n, block)
            return dict(attempts=n, packets=full+int(rest > 0),
                        seconds=full*cost(block)+(cost(rest) if rest else 0))
        emit("group", cell=name, attempts=len(rows), points=len(points),
             issued=sum(x["issued"] for x in points),
             supported=sum(x["label"]=="supported" for x in points),
             warnings=dict(Counter(w for r in rows for w in r["warnings"])),
             wall=wall, max_attempt=slow, overhead_s=startup, max_kib=max(r["process_peak_kib"] for r in rows),
             block=block, block_budget_s=cost(block), extrapolated={k:forecast(v) for k,v in stages.items()})
        if name in MSM:
            continue
        med = median(r["density_error"] for r in rows)
        bad = sum(r["wrong_density_in_band"] < .5 for r in rows)
        if med >= .10 or bad < 4:
            alerts.append([name, "density"])
        by_pair = []
        for (h,d), entries in zip(pairs(name), zip(*(r["rows"] for r in rows)), strict=True):
            by_pair.append([h,d,sum(x["label"]=="supported" for x in entries),
                            sum(x["issued"] for x in entries), min(x["window"] for x in entries),
                            min(x["kish"] for x in entries), max(x["kish"] for x in entries)])
        emit("curve", cell=name, density_median=med, density_mutations=bad,
             max_q=max(r["qdiff"] for r in rows), max_kish_relative=max(x["kish_error"] for x in points),
             max_retarget=max(x["retarget"] for x in points),
             min_largest_mutation=min(max(x["no_density"] for x in r["rows"]) for r in rows),
             window_only=sum(x["window"] < 60 <= x["kish"] for x in points),
             low_window=sum(x["window"] < 60 for x in points), low_kish=sum(x["kish"] < 60 for x in points),
             pair_fields="h,d,supported,issued,min_window,min_kish,max_kish", pairs=by_pair)
        if name == CURVE[0]:
            interior = [x for x in points if (x["h"], x["d"]) == (.8, 2.5)]
            gaps = {key:median(abs(x["psi"]-x[key])/x["os_se"] for x in interior)
                    for key in ("os", "noR", "flip")}
            if not gaps["os"] < .1 < min(gaps["noR"], gaps["flip"]):
                alerts.append([name, "interior"])
            emit("interior", **gaps)
    emit("review", alerts=alerts)
    return alerts


def limits(m):
    # F_x(k) = .005 at x equal to CP99 upper(k,m). Verify both sides
    # of each critical hit count independently by beta inversion.
    def last(x, inclusive):
        k = binom.ppf(.005, m, x).astype(int)
        u = beta.ppf(.995, k+1, m-k)
        k = k - np.where(u <= x if inclusive else u < x, 0, 1)
        left, right = beta.ppf(.995,k+1,m-k), beta.ppf(.995,k+2,m-k-1)
        require(np.all((left <= x) & (right > x) if inclusive else
                       (left < x) & (right >= x)), "critical value", x)
        return k
    clear, near = last(.948, False), last(.952, True)
    require(np.all((clear < near) & (20*near < 19*m)), "near and below nominal")
    return clear, near


def design():
    # Planning scenarios, no estimated pilot probabilities.
    for m in (500, 3000, 4000):
        N = np.arange(500, 16001)
        clear, near = limits(N)
        q = m/4000
        def mix(R):
            n = N[:R-499]
            a = clear[:len(n)]
            b = near[:len(n)]
            # PMF by differencing CDFs in the lower tail and SFs in the upper.
            w = np.where(n <= R*q, binom.cdf(n,R,q)-binom.cdf(n-1,R,q),
                         binom.sf(n-1,R,q)-binom.sf(n,R,q))
            require(abs(w.sum()-binom.sf(499,R,q)) < 1e-10, "eligibility mixture")
            return n, a, b, w
        first, fresh = mix(4000), mix(16000)
        emit("critical", eligible=m, last_clear=int(clear[m-500]), last_trigger=int(near[m-500]),
             fixed_confirm_m=4*m, fresh_last_clear=int(clear[4*m-500]),
             fresh_last_near=int(near[4*m-500]), eligibility=q,
             random_first_eligible=float(first[3].sum()), random_fresh_eligible=float(fresh[3].sum()))
        for p in PROBS:
            def rates(data):
                n, a, b, w = data
                red = float(w @ binom.cdf(a,n,p))
                amber = float(w @ (binom.sf(a,n,p)-binom.sf(b,n,p)))
                return red, amber
            def fixed(n):
                i = n-500
                a,b = int(clear[i]),int(near[i])
                red = float(binom.cdf(a,n,p))
                amber = float(binom.sf(a,n,p)-binom.sf(b,n,p))
                # If 20% of nominal hits are lost under shrinking, conditional
                # losses are binomial. A clear original already clears on shrink.
                k = np.arange(a+1)
                weights = np.diff(binom.cdf(np.arange(-1,a+1),n,p))
                control = float(weights @ binom.sf(math.ceil(n/20)-1,k,.2))
                require(-1e-12 <= control <= red+1e-12, "nested control")
                return red,amber,control
            r,t,c = fixed(m)
            s,u,d = fixed(4*m)
            v,z = rates(first)
            w,y = rates(fresh)
            emit("planning", m=m, coverage=p,
                 fixed=dict(direct=r, trigger=t, fresh_direct=s, fresh_inconclusive=u,
                            final_screen=r+t*s, final_if_loss20=c+t*d),
                 random=dict(direct=v, trigger=z, fresh_direct=w, fresh_near=y,
                             final_screen=v+z*w))
            if q == 1:
                require(max(abs(r-v),abs(t-z),abs(s-w),abs(u-y)) < 1e-11, "mix q=1")


if __name__ == "__main__":
    alerts = summarize()
    design()
    emit("end", attempts=56, planning=3*len(PROBS), inspect=len(alerts))
    raise SystemExit(int(bool(alerts)))
