"""Split the Fix-9 move of one dose-response fit into its parts (binary, replicate 0).

Run under each tree: PYTHONPATH=<tree>/src:<tree> python decompose.py <label>
Prints the bin edges, the estimates and SEs of the declared fit, and (Fix-9 tree only) the
fit with the quadrature broken at the bin edges alone, as before Fix-9.
"""
import sys
import numpy as np
from unittest import mock
from cleverly.dose_response import DoseResponse
from cleverly.learners.density import bin_edges, default_density_bins
from tests.studies import dose_response as s

label = sys.argv[1]
scenario = "binary"; n = s.STUDY.sizes(s.STUDY.n)[scenario]
frame, truth = s._draw((scenario, 0, n))
edges = bin_edges(frame["A"].to_numpy(float), default_density_bins(len(frame)), name="A")
print(label, "bins", len(edges) - 1, "edges", np.round(edges, 4).tolist())

def report(tag, result):
    for name in s.ESTIMANDS[scenario]:
        est = result[name]
        se = s.reported_inference(est)[0]
        print(f"{label} {tag:12s} {name:30s} psi {est.psi:.6f} se {se:.6f}")

report("declared", s.fit(frame, scenario))
if label == "fix9":
    original = DoseResponse.quadrature
    def edges_only(self, extra_breaks=(), *, refine=1):
        b = np.asarray(extra_breaks, dtype=float)
        k = (b.size + 1) // 2  # edges (m+1) then centres (m)
        return original(self, b[:k], refine=refine)
    with mock.patch.object(DoseResponse, "quadrature", edges_only):
        report("edge-quad", s.fit(frame, scenario))
