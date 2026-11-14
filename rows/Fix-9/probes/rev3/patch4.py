"""Monkeypatch the rev 3 design: gap-bin grid + rev 3 reading (rread, floor 1e-10)."""
import numpy as np
import cleverly.learners.density as D
import grids3, grids4, rread
_OCC, _MEMO = {}, {}


def grid(values, n_bins, *, name=None):
    e = grids4.gap_edges(values, n_bins, 20, 1.0)
    _OCC[np.asarray(e, float).tobytes()] = np.histogram(np.asarray(values, float), e)[0] > 0
    return e


def apply():
    def density_at(self, values):
        a = np.asarray(values, float).reshape(-1)
        e = np.asarray(self.edges, float)
        occ = _OCC.get(e.tobytes(), np.ones(e.size - 1, bool))
        p = np.asarray(self.bin_probabilities, float)
        key = (id(self), p.__array_interface__["data"][0], p.shape)
        if key not in _MEMO:
            _MEMO.clear(); _MEMO[key] = rread.knots(p, e, occ)
        return rread.evaluate(_MEMO[key], e, a)
    D.bin_edges = grid
    D.ConditionalDensity.density_at = density_at
