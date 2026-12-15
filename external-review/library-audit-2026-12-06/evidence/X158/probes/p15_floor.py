"""Label candidate: a user-set DoseResponse(support_floor=...) and other declaration settings the
label does not read (2026-12-15; from the reviewer's floor.py).

The measured floor is DEFAULT_SUPPORT_FLOOR = 60 (cleverly/dose_response.py:83); the acceptance
study validated it and the technical reference (dose-response.md "Support") reports it. The pair
label comes from dose_response_support() (estimators/dose_response.py:1134), whose arguments hold
no floor and no kernel, then _pair_support(configured, below) (:1267) makes a pair experimental
only when `below` (:1890) compares the pair's node Kish and row count to curve.support_floor.

Run from this folder: OMP_NUM_THREADS=2 python p15_floor.py > p15_floor.out
"""
import time, warnings
warnings.simplefilter("ignore")
import numpy as np
from common import law, est
from cleverly.dose_response import DoseResponse, DEFAULT_SUPPORT_FLOOR

T0 = time.time()
f = law(1500, 1)
print("DEFAULT_SUPPORT_FLOOR =", DEFAULT_SUPPORT_FLOOR)
DOSES, BW, SUP = [1.0, 2.5, 4.0, 4.4], [0.8], (0.5, 4.5)


def fit(curve, **kw):
    return est(curve=curve, **kw).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"])


def report(title, r):
    print(f"\n== {title}")
    for s in r.pair_support:
        e = r[s.name]
        print(f"  {s.name:28s} node_kish={s.kish:9.2f} rows={s.rows:5d} below_floor={s.below_floor!s:5s} "
              f"label={e.support.label:12s} inference={e.inference} psi={e.psi:.3f} SE={e.std_error:.3f}")
    print(f"  band label={r.band.support.label}; warnings={[w[:90] for w in r.warnings]}")
    return r


rs = {}
for floor in (0.0, 30.0, DEFAULT_SUPPORT_FLOOR, 200.0, 1e9):
    rs[floor] = report(f"support_floor={floor:g}",
                       fit(DoseResponse(doses=DOSES, bandwidths=BW, support=SUP, support_floor=floor)))
r0, r60 = rs[0.0], rs[DEFAULT_SUPPORT_FLOOR]
low = [s.name for s in r60.pair_support if s.below_floor]
print("\nSame numbers under every floor (the floor moves only the label and inference name):",
      all(np.allclose([rs[x][k].psi for k in rs[x]], [r60[k].psi for k in r60]) for x in rs))
print("Pairs below 60 that read `supported` at support_floor=0:",
      [(k, round(next(s.kish for s in r0.pair_support if s.name == k), 2)) for k in low if r0[k].support.label == "supported"])
k = low[-1] if low else list(r0)[-1]
print(f"support_floor=0, pair {k}: reason: {r0[k].support.reason}")
print(f"  evidence: {r0[k].support.evidence}")
print(f"  limits: {r0[k].support.limits}")

# Other declaration settings, on interior doses only so that every pair, and so the band, can read
# supported at the defaults
base = DoseResponse(doses=[1.0, 2.5], bandwidths=[0.8, 1.2], support=SUP)
for kernel in ("triweight", "uniform"):
    report(f"kernel={kernel} (the registered study: 'Not covered ... the triweight and uniform kernels', tests/studies/dose_response.py:85-86)",
           fit(DoseResponse(doses=[1.0, 2.5], bandwidths=[0.8, 1.2], support=SUP, kernel=kernel)))
report("nodes_per_piece=3 (a computation setting; the study ran 8; the doubling check guards it)",
       fit(DoseResponse(doses=[1.0, 2.5], bandwidths=[0.8, 1.2], support=SUP, nodes_per_piece=3)))
report("multiplier_kind='rademacher' (band setting)", fit(base, multiplier_kind="rademacher"))
report("band_reference='t' (band setting)", fit(base, band_reference="t"))
report("n_replicates=2000 (band setting)", fit(base, n_replicates=2000))
rd = report("defaults (reference)", fit(base))
for title, kw in (("multiplier_kind='rademacher'", dict(multiplier_kind="rademacher")), ("band_reference='t'", dict(band_reference="t")),
                  ("n_replicates=2000", dict(n_replicates=2000))):
    print(f"band reason under {title}: {fit(base, **kw).band.support.reason}")
print("elapsed", round(time.time() - T0, 1))
