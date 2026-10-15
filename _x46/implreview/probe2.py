"""Reviewer probes 2: routes under repeats (X46 impl review)."""

from __future__ import annotations

import tempfile
import warnings
from pathlib import Path

import numpy as np

import cleverly

assert "/home/claude/x46-review/" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")

from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast  # noqa: E402
from cleverly.inference.delta import Transform  # noqa: E402
from cleverly.inference.multiplier import median_bands  # noqa: E402
from tests.unit import _longitudinal_repeats_support as s  # noqa: E402

rows = s.frame()

print("== 1. CausalStudy narrowed band under random_state=None: reproducible from config?")
study = CausalStudy(
    rows,
    design=LongitudinalTreatment(
        outcome="Y",
        treatment=("A1", "A2"),
        baseline=("W",),
        time_varying=((), ("L2",)),
        censoring=("C1", "C2"),
    ),
)
effect = study.identify(RegimeContrast(s.REGIMENS, reference=s.REFERENCE))
res = effect.estimate(
    **s.cells(), n_folds=5, learner_folds=2, g_bounds=s.G_BOUNDS, random_state=None, repeats=3
)
family = {n: res[n] for n in res.simultaneous.bands}
again = median_bands(
    [d.estimates for d in res.repeats],
    family,
    alpha=res.simultaneous.alpha,
    n_replicates=res.simultaneous.n_replicates,
    kind=res.simultaneous.kind,
    random_state=res.config.multiplier_seed,
)
print("  seed", res.config.multiplier_seed, "same c_r:", again.draw_critical_values == res.simultaneous.draw_critical_values)

print("== 2. clustered few-cluster fit with repeats=3 (t reference / status)")
crow = s.clustered_frame(n=300)  # 30 clusters of 10
c3 = s.clustered(crow, repeats=3)
c1 = s.clustered(crow)
for n, e in c3.estimates.items():
    print(f"  {n}: status {e.inference} df {e.reference_df} | R1 status {c1[n].inference} df {c1[n].reference_df}")
print("  band:", c3.simultaneous)
d = c3.contrast(lambda v: v[0] - v[1], list(c3.estimates)[:2])
print("  contrast status", d.inference, "df", d.reference_df, "ci", d.ci)

print("== 3. IPSI R=3: ratio, transform contrast, covariance")
i3 = s.ipsi(s.ipsi_frame(), repeats=3)
names = [n for n, e in i3.estimates.items() if e.scale == "level"]
print("  names", list(i3.estimates))
r = i3.ratio(names[1], names[0])
print("  ratio", r.psi, r.ci, r.inference)
t = i3.contrast(lambda v: v[0], [names[1]], transform=Transform.log(), scale="level")
print("  log level", t.psi, t.ci)
print("  cov diag", np.diag(i3.covariance(names)), [i3[n].variance for n in names])

print("== 4. competing R=3 incidence_total and save/load via file")
comp = s.DESIGNS["competing"][1](s.DESIGNS["competing"][0](), repeats=3)
print(comp.incidence_total())
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "r.joblib"
    comp.save(path)
    loaded = cleverly.load(path)
print("  loaded repeats", loaded.n_repeats, "same psi", all(loaded[n].psi == comp[n].psi for n in comp))
print("  loaded incidence_total equal", loaded.incidence_total().equals(comp.incidence_total()))
print("  loaded replayability", loaded.replayability.refit_nuisances)

print("== 5. MSM CausalStudy target under repeats")
m3 = s.msm(rows, repeats=3)
print("  coefficients", m3.coefficients().to_dict("list") if hasattr(m3.coefficients(), "to_dict") else m3.coefficients())
print("  covariance", m3.covariance())
print("== 6. weighted design R=3")
w = s.DESIGNS["weighted"][1](s.DESIGNS["weighted"][0](), repeats=3)
print("  statuses", {n: e.inference for n, e in w.estimates.items()})
print("  band", None if w.simultaneous is None else w.simultaneous.critical_value)
