"""Monkeypatch cleverly's binned density with the TI candidate (tail-refined grid + log-linear)."""
import numpy as np
import cleverly.learners.density as D
import repr as R
import grids  # noqa: F401  (binds the unpatched bin_edges first)

_orig_bin_edges = D.bin_edges


def refined(values, n_bins, *, name=None, m_min=10):
    e = _orig_bin_edges(values, n_bins, name=name)
    a = np.asarray(values, float).reshape(-1)
    n = a.size
    extra = []
    mass = 1.0 / n_bins
    while mass * n > 2 * m_min:
        mass /= 2.0
        extra += [np.quantile(a, 1.0 - mass), np.quantile(a, mass)]
    out = np.unique(np.concatenate([e, extra]))
    out[0], out[-1] = e[0], e[-1]
    return out


def density_at(self, values):
    import os, mm
    a = np.asarray(values, float).reshape(-1)
    rep = os.environ.get("FIX9_REPR", "mm")
    if rep == "mm":
        return mm.mm_density(self.bin_probabilities, self.edges, a)
    if rep == "lm":
        import lm
        return lm.lm_density(self.bin_probabilities, self.edges, a)
    return R.loglinear_density(np.clip(self.bin_probabilities, 1e-300, None), self.edges, a)


def hybrid(values, n_bins, *, name=None, m_min=20):
    import grids
    e = _orig_bin_edges(values, n_bins, name=name)
    import os
    out = grids.hybrid_edges(values, n_bins, m_min, float(os.environ.get('WF', '1')))
    out[0], out[-1] = e[0], e[-1]
    return out


def apply():
    import functools, os
    g = os.environ.get('FIX9_GRID', 'hybrid')
    if g == 'none':
        pass
    elif g == 'hybrid':
        D.bin_edges = functools.partial(hybrid, m_min=int(os.environ.get('MMIN', '20')))
    else:
        D.bin_edges = functools.partial(refined, m_min=int(os.environ.get('MMIN', '20')))
    if os.environ.get('FIX9_REPR', 'mm') != 'step':
        D.ConditionalDensity.density_at = density_at
