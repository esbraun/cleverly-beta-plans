import os
import numpy as np

def pytest_configure(config):
    which = os.environ.get("X41_MUT", "")
    from cleverly.longitudinal import baselines as b
    if which == "free":
        orig = b._Means.__init__
        def init(self, data, factors, unbounded, bounded):
            orig(self, data, factors, unbounded, bounded)
            self.free = np.ones_like(self.free, dtype=bool)
        b._Means.__init__ = init
    elif which == "clip":
        def cj(model, design, at_risk):
            jac = np.asarray(model.mean_jacobian(design), dtype=float)
            return np.where(np.asarray(at_risk, bool)[:, None], jac, 0.0)
        b._clipped_jacobian = cj
    elif which == "nomulti":
        orig = b._factor
        def f(time, model, *a, **k):
            r = orig(time, model, *a, **k)
            if model.family_ == "multinomial":
                return b._Factor(node=r.node, projected=0 * r.projected, log_derivative=r.log_derivative)
            return r
        b._factor = f
    elif which == "nocensor":
        orig = b._mechanism_factors
        def mf(data, mechanism):
            out = orig(data, mechanism)
            # drop factors whose design includes the current arm (censoring): identify by width
            keep = []
            for t in range(1, data.n_times + 1):
                pass
            return [x for i, x in enumerate(out) if i % 2 == 0] if data.censoring_names else out
        b._mechanism_factors = mf

def _more(which):
    from cleverly.longitudinal import baselines as b
    import inspect, textwrap
    if which == "survlink":
        src = inspect.getsource(b.stacked_gcomp_curve).replace(
            "1.0 - data.event_by(node.time) if data.is_survival else np.ones(n)", "np.ones(n)")
        ns = dict(b.__dict__); exec(textwrap.dedent(src), ns); b.stacked_gcomp_curve = ns["stacked_gcomp_curve"]
    if which == "causelink":
        src = inspect.getsource(b.stacked_gcomp_curve).replace(
            "1.0 - data.event_by(node.time) if", "1.0 - data.event_by(node.time, cause) if")
        ns = dict(b.__dict__); exec(textwrap.dedent(src), ns); b.stacked_gcomp_curve = ns["stacked_gcomp_curve"]
    if which == "aj":
        src = inspect.getsource(b._hazard_product).replace(
            "every, every_curve = means(weighted * data.event_by(time), time)",
            "every, every_curve = means(weighted * terms[time], time)")
        ns = dict(b.__dict__); exec(textwrap.dedent(src), ns); b._hazard_product = ns["_hazard_product"]

_orig_configure = pytest_configure
def pytest_configure(config):
    _orig_configure(config)
    _more(os.environ.get("X41_MUT", ""))
