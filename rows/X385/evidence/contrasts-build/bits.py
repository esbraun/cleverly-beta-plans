"""Compare intervals and the private MOVER control on all level candidates.
Run in base first, then in the revision. A restart resumes after each completed row.
"""

import warnings, sys, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import cleverly
from tests.studies import x334_fits as f
from tests.studies.evidence.manifest import read_rows
from cleverly.estimators import TMLE
from cleverly.longitudinal.estimator import _SequentialEstimator
from cleverly.inference.multiplier import band_member

warnings.filterwarnings("ignore")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
base = sys.argv[1] == "off"
out = Path(__file__).parent
sys.path.insert(0, str(out.parent / "overlap"))
from registered import possible

c = f.c
if base:
    TMLE._check_levels = _SequentialEstimator._check_levels = False


def digest(e, t, row):
    if not e.supplies_inference:
        return "lost"
    values = [
        e.psi,
        e.variance,
        e.std_error,
        *e.ci,
        e.pvalue,
        e._hidden,
        e._added,
        e.effective_df,
        e.acceleration,
        t,
        *[row.get(k, 0) for k in ("mover_length", "mover_covered", "mover_below", "mover_above")],
    ]
    return hashlib.sha256(np.asarray(values, dtype="<f8").tobytes()).hexdigest()


def candidates(spec):
    k = spec.label
    # No proper subset for static and positive tilt policies. Full support
    # stochastic laws read every observed level, screened in the earlier sweep.
    if k not in (
        "low_correlation",
        "half_hidden",
        "two_ways",
        "subset_pair",
        "empty_side",
        "policy_pair",
    ):
        return
    for i in range(spec.count):
        d = f.sample(k, spec.seed(i)) if k in f.LAWS else c._sample(k, spec.n, spec.seed(i))
        if possible(k, d[0]):
            yield i, d


def checks():
    path = out / (sys.argv[1] + ".tsv")
    done = (
        {line.split()[0]: line.split()[1:] for line in path.read_text().splitlines()}
        if path.exists()
        else {}
    )
    former = (
        {}
        if base
        else {
            line.split()[0]: line.split()[1:] for line in (out / "off.tsv").read_text().splitlines()
        }
    )
    props = read_rows(c.STUDY.artifact("property-replicates.parquet")).set_index(
        ["cell", "replicate"]
    )
    for spec in f.cells(c.STUDY.slug):
        k = spec.label
        counts = Counter()
        for i, d in candidates(spec):
            key = f"{k}/{i}"
            if key not in done:
                e, t = (
                    f.fitted
                    if k in f.LAWS
                    else c._fit_longitudinal
                    if k == "policy_pair"
                    else c._fit_point
                )(*d)
                row = c.measure(k, i, d, e, t)
                sig = digest(e, t, row)
                hit = int(row["covered"])
                if e.supplies_inference:
                    assert base or (
                        e._restored
                        and not band_member(e)
                        and any(not a.supplies_inference for a in e.components)
                    ), key
                    old = props.loc[(k, i)]
                    assert (
                        old.covered == row["none_covered" if k in f.MULTI else "covered"]
                        and old.mover_covered == row["mover_covered"]
                    ), key
                if not base:
                    if k == "policy_pair":
                        assert i == 1955 and sig == "lost" and former[key][1] == "1"
                    else:
                        assert [sig, str(hit)] == former[key], (key, sig, former[key])
                with path.open("a", newline="\n") as w:
                    print(key, sig, hit, sep="\t", file=w)
                done[key] = [sig, str(hit)]
            sig, h = done[key]
            counts["lost" if sig == "lost" else "covered" if int(h) else "miss"] += 1
            if sum(counts.values()) % 200 == 0:
                print(k, sum(counts.values()), flush=True)
        if counts:
            print(k, dict(counts), flush=True)
    spec = next(s for s in f.cells(f.h.STUDY.slug) if s.key == "root_n_and_efficiency-n_1000")
    d = f.h.law.LAW.draw(spec.n, spec.seed(772))
    r = f.h._estimator(spec.fit or "multinode", spec.config or "both_correct", False).fit(
        d, **f.h.law.LAW.columns()
    )
    e = r[f.h.contrast_name("rule", 3)]
    sig = digest(e, 0, {})
    assert sig != "lost"
    if base:
        (out / "hazard.out").write_text(sig + "\n", newline="\n")
    else:
        assert sig == (out / "hazard.out").read_text().strip() and e._restored
        assert not all(band_member(p) for p in r.estimates.values())
    print(
        "hazard",
        sig,
        "eligible family",
        sum(band_member(p) for p in r.estimates.values()),
        len(r.estimates),
    )
    print("candidate keys", len(done))


checks()
