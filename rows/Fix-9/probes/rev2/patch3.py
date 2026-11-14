"""Monkeypatch the rev-2 final design: gap-bin grid + segmented log polygon reading
(corrected knots and segment renormalisation with kind='c', uncorrected with kind='u')."""
import numpy as np
import cleverly.learners.density as D
import grids3, recon

_OCC = {}


def grid(values, n_bins, *, name=None):
    e = grids3.gap_edges(values, n_bins, 20, 1.0)
    _OCC[np.asarray(e, float).tobytes()] = np.histogram(np.asarray(values, float), e)[0] > 0
    return e


def apply(kind="c"):
    def density_at(self, values):
        a = np.asarray(values, float).reshape(-1)
        e = np.asarray(self.edges, float)
        occ = _OCC.get(e.tobytes())
        if occ is None:
            occ = np.ones(e.size - 1, bool)
        p = np.asarray(self.bin_probabilities, float)
        return recon.cpoly(p, e, a, occ) if kind == "c" else recon.slfp(p, e, a, occ, "outer")
    D.bin_edges = grid
    D.ConditionalDensity.density_at = density_at
