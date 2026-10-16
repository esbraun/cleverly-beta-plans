"""The curve of a parametric g-formula fit split into the plug-in and one block per model kind.

The SE share of a kind is one minus the SE of the curve without the kind over the SE of the
curve: what a fit that dropped the kind's term would lose.  Run with ``PYTHONPATH=.`` from the
cleverly checkout.
"""
import importlib, warnings
import numpy as np
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
gf = importlib.import_module("cleverly.longitudinal.gformula")
warnings.simplefilter("ignore")

def kind_of(model):
    return f"{model.role}/{model.response}" if model.role in ("covariate","treatment") else model.role

def pieces(law, frame, seed=1, n_draws=s.N_DRAWS):
    """Per estimand, the curve split into the plug-in and one block per model kind."""
    captured = []
    original = gf._simulate_plan
    def spy(book, plan, cells, settings):
        result = original(book, plan, cells, settings)
        captured.append((book, plan, list(cells), result))
        return result
    gf._simulate_plan = spy
    try:
        fit = s.fit("nice", law, frame, seed=seed, n_draws=n_draws)
    finally:
        gf._simulate_plan = original
    out = {}
    for book, plan, cells, result in captured:
        weights = np.asarray(book.data.weights, dtype=float)
        wbar = weights.mean()
        psi = (weights @ result.phi) / weights.sum()
        kinds = {m.key: kind_of(m) for m in book.models}
        for index, cell in enumerate(cells):
            block = {"plug-in": weights / wbar * (result.phi[:, index] - psi[index])}
            for key, derivative in result.derivatives.items():
                kind = kinds[key]
                block[kind] = block.get(kind, 0.0) + book.projection(next(m for m in book.models if m.key == key)) @ derivative[index]
            out[(plan.label, cell.cause, cell.horizon)] = block
    return fit, out

def shares(curves):
    total = sum(curves.values())
    se = np.sqrt(np.mean(total**2) / len(total))
    return {k: 1.0 - np.sqrt(np.mean((total - v)**2) / len(total)) / se for k, v in curves.items()}, se

