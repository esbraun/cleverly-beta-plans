"""Observe a single archived fit and independently verify its inputs and two SE definitions."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import zlib

import numpy as np
from scipy.special import expit, roots_hermitenorm

from cleverly._inference_status import supplies_inference
from cleverly.exceptions import CapabilityError
from primary_main import number, require

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parents[1]
PLANS = AUDIT.parents[1]
ROW = PLANS / "rows/X151"
F1 = ROW / "fixes/F1"
SCREEN = F1 / "screen"
sys.path.insert(0, str(SCREEN))
import cand5
import rank5

D = cand5.D
CELLS = {"fixed": "ctk20_equal40", "cond": "ct_equal40"}
KEYS = ("ate", "ey1", "ey0", "att")
COV = [f"w{i}" for i in range(6)] + ["v"]
CL = np.repeat(np.arange(40), 50)


def archives():
    expected = {k: SCREEN / f"{k}.py" for k in ("cand3", "cand5", "rank5")}
    expected.update({k: F1 / "d1" / f"{k}.py" for k in ("cells", "d1", "family")})
    expected["_law"] = ROW / "studies/S1-cluster-mass/_law.py"
    for name, path in expected.items():
        require(Path(sys.modules[name].__file__).resolve() == path, "wrong origin " + name)
    truth_path = F1 / "d1/truths.json"
    require(Path(D.TRUTHS_PATH).resolve() == truth_path and
            cand5.TRUTHS == json.loads(truth_path.read_bytes()), "archived truth metadata")
    require(D.SEED_PREFIX == "fable:" and rank5.F is cand5.F is D.F and cand5.C is D.C,
            "unexpected modules or seed prefix")
    for cell in CELLS.values():
        c = D.C.BY_NAME[cell]
        require(c["name"] == cell and c["law"] == cell.split("_")[0] and
                c["kind"] == "point" and c["design"] == "equal40" and
                tuple(c["estimands"]) == KEYS and not c.get("weights"), "wrong cell")
    return [*expected.values(), truth_path, SCREEN / "rank6.py"]


def quadrature(m):
    v, w = roots_hermitenorm(m)
    w = w / w.sum()
    means = [expit(-.4 + .7*a + .5*v[:, None] +
                   math.sqrt(.64 + .25 + .16*a + .64)*v[None, :]) @ w for a in (0, 1)]
    q0, q1 = means
    return dict(ey0=float(w @ q0), ey1=float(w @ q1), ate=float(w @ q1 - w @ q0),
                fixed_att=float(w @ (q1-q0)), cond_att=float((w*2*expit(.8*v)) @ (q1-q0)))


def truths():
    small, big = quadrature(96), quadrature(128)
    require(all(abs(big[k]-small[k]) < 1e-9 for k in big) and
            abs(big["ey0"]-.42597432028916177) < 1e-9 and
            abs(big["ey1"]-.5546574753873721) < 1e-9 and
            abs(big["fixed_att"]-big["ate"]) < 1e-9, "independent law check")
    return big


def entropy(cell, i):
    return [zlib.crc32(("fable:" + CELLS[cell]).encode()), i]


def expected_input(cell, i):
    # Reconstruct the archived sequence without calling a D1 or S1 function.
    rng = np.random.default_rng(np.random.SeedSequence(entropy(cell, i)))
    w = rng.normal(size=(2000, 6))
    v = rng.normal(size=40)
    if cell == "fixed":
        g = np.zeros(40, dtype=int)
        g[rng.permutation(40)[:20]] = 1
    else:
        g = rng.binomial(1, 1/(1+np.exp(-.8*v)))
    b = rng.normal(scale=.8, size=40)
    a = g[CL]
    q = 1/(1+np.exp(-(-.4+.7*a+.8*w[:, 0]-.5*w[:, 1]+.4*a*w[:, 3])))
    p = 1/(1+np.exp(-(np.log(q/(1-q)) + (.5*v[CL]+b[CL]))))
    y = rng.binomial(1, p).astype(float)
    columns = {f"w{j}": w[:, j] for j in range(6)}
    columns.update(v=v[CL], A=a, Y=y, cl=CL, w=np.ones(2000))
    digest = sha256()
    for name, arr in columns.items():
        digest.update(name.encode() + arr.dtype.str.encode() + arr.tobytes())
    return columns, digest.hexdigest(), g


def compare_input(d, cov, columns):
    require(list(d) == list(columns) and list(cov) == COV, "column or adjustment order")
    for key, expected in columns.items():
        actual = d[key].to_numpy()
        require(actual.dtype == expected.dtype and np.array_equal(actual, expected),
                "draw mismatch " + key)


def close(x, y):
    return abs(x-y) <= 1e-12 + 1e-9*abs(y)


def variance(sums, shares):
    shares = np.asarray(shares, float)
    require(np.all(shares < 1) and close(float(shares.sum()), 1.), "invalid shares")
    return number(39/40 * np.sum(((sums-shares*sums.sum())/(1-shares))**2) / 2000**2)


def direct(sums):
    return number(40 * np.var(sums, ddof=1) / 2000**2)


def check_public(se, base, multiplier):
    require(close(se*se, base*multiplier), "public variance identity")


def error(exc):
    return (type(exc).__name__ + ": " + str(exc)).replace(str(Path.home()), "<worker>")[:500]


def blank():
    return dict(state="error", psi=None, se=None, lo=None, hi=None, fit_status=None,
                status=None, supplies=None, label=None, reason=None, support_row=None,
                scale=None, reference_df=None, factor_count=None, label_count=None,
                multiplier=None, direct=None, base=None, v3=None, problems=[])


def observe(result, key, g):
    row = blank()
    issues = row["problems"]
    try:
        e = result[key]
        row["psi"] = number(e.psi)
        row["supplies"] = bool(e.supplies_inference)
        require(abs(number(e.alpha)-.05) < 1e-12, "wrong interval level")
        if row["supplies"]:
            row["se"] = number(e.std_error)
            row["lo"], row["hi"] = map(number, e.ci)
            require(row["se"] > 0 and row["lo"] <= row["hi"], "invalid public inference")
            row["state"] = "issued"
        else:
            for attr in ("std_error", "ci"):
                try:
                    getattr(e, attr)
                except CapabilityError:
                    continue
                raise ValueError("withheld estimate exposed " + attr)
            row["state"] = "withheld"
    except Exception as exc:
        issues.append("public " + error(exc))
        row["state"] = "invalid"
        if row["psi"] is None:
            return row
    try:
        row.update(fit_status=str(result.inference_status), status=str(e.inference),
                   label=str(e.support.label), reason=str(e.support.reason),
                   support_row=str(e.support.row or ""), scale=str(e.interval_scale))
        require(row["supplies"] == supplies_inference(row["status"]), "status mismatch")
        require(row["label"] in ("supported", "experimental"), "support label")
        require(e.transform is None and number(e.inference_value) == row["psi"],
                "mismatched inference scale")
        if e.reference_df is not None:
            row["reference_df"] = number(e.reference_df)
    except Exception as exc:
        issues.append("metadata " + error(exc))
    try:
        # Read the estimate directly. The archived code separately sums fluctuation parts.
        sums = np.asarray(e.influence_curve, float).reshape(40, 50).sum(axis=1)
        row["direct"] = direct(sums)
        row["base"] = variance(sums, g / g.sum() if key == "att" else np.full(40, .025))
        if row["state"] == "issued":
            lev = e.leverage
            require(lev is not None and lev.scales_variance, "missing leverage")
            row.update(factor_count=number(lev.factor_count), label_count=number(lev.label_count),
                       multiplier=number(lev.multiplier))
            check_public(row["se"], row["base"], row["multiplier"])
    except Exception as exc:
        issues.append("identity " + error(exc))
    return row


class DiscardedCount:
    """D1's lib_J fallback. cand5 never consumes lib_J, including for V3."""
    floor_count = None

    def __init__(self, estimate):
        self.estimate = estimate

    def __getattr__(self, name):
        return getattr(self.estimate, name)


def read_ancillary(helper, estimate, repairs):
    try:
        return helper(estimate)
    except AttributeError as exc:
        if exc.name != "floor_count" or exc.obj is not estimate:
            raise
        repairs.append(error(exc))
        return helper(DiscardedCount(estimate))


def sample(cell, i):
    spec = D.C.BY_NAME[CELLS[cell]]
    cols, digest, g = expected_input(cell, i)
    require(D.seed_seq(CELLS[cell], i).entropy == entropy(cell, i), "seed mismatch")
    result = {}
    old_fit, old_row = D.fit_point, D._lib_row
    repairs = []

    def capture(c, d, cov, rep):
        require(not result and rep == i and c is spec, "repeated or mismatched fit")
        compare_input(d, cov, cols)
        result["called"] = True
        fit = old_fit(c, d, cov, rep)
        result["fit"] = fit
        return fit

    # Keep the library call untouched. Failure after it must not erase the public record.
    D.fit_point = capture
    D._lib_row = lambda e: read_ancillary(old_row, e, repairs)
    archived, failure = None, ""
    try:
        archived = cand5.one(spec, i)
    except Exception as exc:
        failure = error(exc)
    finally:
        D.fit_point, D._lib_row = old_fit, old_row
    require(result.get("called"), "pre-fit failure or draw mismatch: " + failure)
    rows = {k: observe(result["fit"], k, g) if "fit" in result else blank() for k in KEYS}
    if archived is not None:
        require(set(archived) == set(KEYS), "incomplete screen")
        for k, r in rows.items():
            try:
                item = archived[k]
                r["v3"] = number(rank5.comps(item)["v3"])
                require(r["v3"] >= 0 and number(item["psi"]) == r["psi"] and
                        close(r["v3"], r["direct"]), "screen identity")
            except Exception as exc:
                r["problems"].append("screen " + error(exc))
    return dict(rep=i, seed=entropy(cell, i), digest=digest, treated=int(g.sum()),
                archive_error=failure, discarded_count_errors=repairs, estimates=rows)
