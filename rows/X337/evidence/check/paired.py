"""How far does the new floor move a cell?  Paired fits, today's pair against the rule's.

usage: paired.py ROOT OUT.jsonl SECONDS_PER_STUDY DRAWS CELLS.json DIR [DIR ...]

CELLS.json maps a study folder to the cells to run.  The rule's pair is put in place of the
fixed one inside the solvers: groups are the rows each score column reads (cause by level by
horizon for hazards, one scalar per fit, the ceiling kept).  The rest is as in reach.py.

For each study directory under tests/canonical the script reads the study and property modules
that its regenerate.py declares, and asks them for their fits.  The replication loop is replaced
by one that runs one key of each cell, within the time given.  Every clip of the package is
counted: values outside [1 - alpha, alpha], the bound used, and the smallest r = m / (sqrt(E)
max(1, log E)) of the rule, over the rows each score column reads (or cause by level by horizon
for hazards).  A fit can move only where a value is clipped AND the rule's r is under the cap.
"""
import json, os, signal, sys, time, warnings, traceback
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
root, out, per_study, draws, cells_file, *dirs = sys.argv[1:]
per_study, draws, per_fit = float(per_study), int(draws), 60.0
WANT = json.load(open(cells_file)); MODE = {"rule": False}; PAIR = [0.0005, 0.0005]
sys.path.insert(0, root); os.chdir(root); warnings.simplefilter("ignore")
import numpy as np, importlib, pkgutil
import cleverly
for name in """fluctuation.iterative fluctuation.one_step fluctuation._stacked fluctuation.node_arms
 estimators._mediation_targeting estimators.targeting estimators.ctmle estimators.tmle estimators.ep
 estimators._ctmle_derivative estimators._oat_stack estimators.dose_response dose_response riesz.targeting
 riesz.engine riesz.nested riesz.longitudinal longitudinal.sequential longitudinal.msm longitudinal._prefix
 longitudinal.hazard longitudinal.hazard_backward longitudinal.separable longitudinal.collaborative
 longitudinal.drift longitudinal.estimator longitudinal.frequency longitudinal.joint _pooled_targeting""".split():
    importlib.import_module("cleverly." + name)

class Stop(BaseException): pass
REC = {}
def reset(): REC.clear(); REC.update(lo=0, hi=0, n=0, first=0.0, alphas=set(), rl=9.0, ru=9.0, routes=set(), minm=9.0)
reset()

def rule(y, w=None):
    y = np.asarray(y, float); w = np.ones(len(y)) if w is None else w
    s = float((w * y).sum())
    if len(y) == 0 or s <= 0: return 9.0, 9.0
    E = s * s / float(((w * y) ** 2).sum()); m = s / w.sum()
    return m / (np.sqrt(E) * max(1.0, np.log(E))), m

def swap(old, new):
    for mod in list(sys.modules.values()):
        if getattr(mod, "__name__", "").startswith("cleverly"):
            for k, v in list(vars(mod).items()):
                if v is old: setattr(mod, k, new)

from cleverly.utils import bounds as B
shrink0 = B.shrink_probabilities
def shrink(p, alpha):
    a = np.asarray(p, float)
    lo, hi = int((a < 1 - alpha - 1e-15).sum()), int((a > alpha + 1e-15).sum())
    REC["lo"] += lo; REC["hi"] += hi; REC["n"] += a.size; REC["alphas"].add(float(alpha))
    if a.size: REC["first"] = max(REC["first"], (lo + hi) / a.size)
    if MODE["rule"]: return np.clip(np.asarray(p, float), PAIR[0], 1.0 - PAIR[1])
    return shrink0(p, alpha)
swap(shrink0, shrink)

def wrap(fn, tag):
    def inner(outcome, initial, submodel, weights, observed=None, **kw):
        lows, ups = [0.0005], [0.0005]
        try:
            if kw.get("kind", "logistic") == "logistic":
                REC["routes"].add(tag)
                y = np.asarray(outcome, float).ravel(); mask = np.ones(y.size, bool) if observed is None else np.asarray(observed, bool).ravel()
                h = getattr(submodel, "observed", None); h = np.ones((y.size, 1)) if h is None else np.asarray(h, float).reshape(y.size, -1)
                live = mask & (np.asarray(weights, float).ravel() > 0)
                for j in range(h.shape[1]):
                    rows = live & (h[:, j] != 0)
                    if rows.any():
                        a, m = rule(y[rows]); b, mu = rule(1 - y[rows])
                        REC["rl"] = min(REC["rl"], a); REC["ru"] = min(REC["ru"], b); lows.append(a); ups.append(b)
                PAIR[:] = [min(lows), min(ups)]
        except Exception as e: REC["routes"].add("probe-error:" + repr(e)[:60])
        return fn(outcome, initial, submodel, weights, observed, **kw)
    return inner
from cleverly.fluctuation import iterative as I, one_step as O, _stacked as S
swap(I.solve_fluctuation, wrap(I.solve_fluctuation, "iterative")); swap(O.solve_one_step, wrap(O.solve_one_step, "one_step"))
s0 = S.solve_stacked
def stacked(outcome, initial, loss, observed, names, **kw):
    REC["routes"].add("stacked"); lows, ups = [0.0005], [0.0005]
    for r in range(np.shape(outcome)[0]):
        live = np.asarray(observed, bool) & (np.asarray(loss) > 0); y = np.asarray(outcome[r], float)[live]
        a, m = rule(y); b, mu = rule(1 - y); lows.append(a); ups.append(b); PAIR[:] = [min(lows), min(ups)]
    return s0(outcome, initial, loss, observed, names, **kw)
swap(s0, stacked)

from cleverly.longitudinal import hazard as H, separable as P
def hazard_rule(at_risk, events, observed):
    at = np.asarray(at_risk, bool)
    for lev in np.unique(observed):
        rows = np.asarray(observed) == lev
        for j in range(events.shape[2]):
            ev = np.cumsum((events[rows, :, j] * at[rows]).sum(0)); py = np.cumsum(at[rows].sum(0))
            for e, n in zip(ev, py):
                if e > 0:
                    m = e / n; REC["rl"] = min(REC["rl"], m / (np.sqrt(e) * max(1.0, np.log(max(e, 1e-9))))); REC["minm"] = min(REC["minm"], m)
LOW = {}
def init(cls, tag, get):
    top = lambda a: float(np.log(a / (1 - a)))
    cls.bounds = property(lambda self: (-top(1 - getattr(self, "_low", 0.0005)) if MODE["rule"] else -top(self.alpha), top(0.9995 if MODE["rule"] else self.alpha)))
    old = cls.__init__
    def new(self, *a, **k):
        old(self, *a, **k); REC["routes"].add(tag); REC["alphas"].add(float(self.alpha))
        keep, REC["rl"] = REC["rl"], 9.0
        try:
            hazard_rule(*get(self)); LOW[id(self)] = min(0.0005, REC["rl"]); object.__setattr__(self, "_low", LOW[id(self)]); REC["rl"] = min(keep, REC["rl"])
        except Exception as e: REC["routes"].add("probe-error:" + repr(e)[:60])
    cls.__init__ = new
init(H.HazardInputs, "hazard", lambda s: (s.at_risk, s.events, s.observed))
init(P.SeparableInputs, "separable", lambda s: (s.at_risk, np.stack([s.event_d, s.event_y], 2), s.observed))
def count(values, bounds):
    v = np.asarray(values, float); f = np.isfinite(v)
    lo, hi = int((f & (v < bounds[0] - 1e-9)).sum()), int((f & (v > bounds[1] + 1e-9)).sum())
    REC["lo"] += lo; REC["hi"] += hi; REC["n"] += v.size
    if v.size: REC["first"] = max(REC["first"], (lo + hi) / v.size)
into0 = H._clip_logits_into
def into(src, dst, bounds, *a, **k):
    count(src, bounds); return into0(src, dst, bounds, *a, **k)
swap(into0, into)
c0 = H.clip_logits
def clip(logits, bounds, *a, **k):
    keep = {k: REC[k] for k in ("lo", "hi", "n")}; count(logits, bounds); mid = {k: REC[k] for k in keep}
    r = c0(logits, bounds, *a, **k); REC.update(mid); return r
swap(c0, clip)
sep0 = P.SeparableState.from_hazards.__func__
def sepf(cls, hazards, first, bounds, held):
    lam = np.asarray(hazards, float)
    with np.errstate(all="ignore"): count(np.nan_to_num(np.log(lam / (1 - lam)), posinf=np.inf, neginf=-np.inf), bounds)
    return sep0(cls, hazards, first, bounds, held)
P.SeparableState.from_hazards = classmethod(sepf)
from cleverly import dose_response as D
d0 = D._clipped_logit
def dl(q, bound):
    a = np.asarray(q, float); REC["routes"].add("dose"); REC["lo"] += int((a < bound).sum()); REC["hi"] += int((a > 1 - bound).sum()); REC["n"] += a.size; REC["alphas"].add(1 - float(bound))
    return d0(q, bound)
swap(d0, dl)

from tests.studies.evidence import replication as R
STATE = {}
def records(v, out=None):
    out = [] if out is None else out
    if isinstance(v, dict):
        if "estimate" in v and "std_error" in v: out.append((str(v.get("cell", v.get("estimand", ""))) + "|" + str(v.get("role", "")) + "|" + str(v.get("estimand", "")), v["estimate"], v["std_error"]))
        else: [records(x, out) for x in v.values()]
    elif hasattr(v, "to_dict") and hasattr(v, "columns"): records(v.to_dict("records"), out)
    elif isinstance(v, (list, tuple)): [records(x, out) for x in v]
    elif hasattr(v, "__dict__") and "estimate" in vars(v): records(vars(v), out)
    return out
def fit_replicates(keys, fit_one, *, label="", cell_of=None, replicate_of=None, draw=None, **kw):
    groups = {}
    for key in keys:
        c = str(cell_of(key)) if cell_of else ""
        if c in WANT[STATE["study"]] and len(groups.setdefault(c, [])) < draws: groups[c].append(key)
    for r in range(draws):
        for cell, ks in groups.items():
            if r >= len(ks): continue
            left = STATE["end"] - time.time()
            if left <= 0: raise Done
            signal.setitimer(signal.ITIMER_REAL, min(per_fit, left)); reset()
            try:
                got = []
                for mode in (False, True):
                    MODE["rule"] = mode; PAIR[:] = [0.0005, 0.0005]
                    d = draw(ks[r]) if draw is not None else None
                    got.append(records(fit_one(ks[r], d)))
                rows = [(a[0], a[1], a[2], b[1], b[2]) for a, b in zip(*got)]
                rec = dict(study=STATE["study"], cell=cell, draw=r, rows=rows, rl=REC["rl"], ru=REC["ru"])
            except Stop: rec = dict(study=STATE["study"], cell=cell, draw=r, error="timeout")
            except BaseException as e: rec = dict(study=STATE["study"], cell=cell, draw=r, error=repr(e)[:150])
            finally: signal.setitimer(signal.ITIMER_REAL, 0); MODE["rule"] = False
            with open(out, "a") as f: f.write(json.dumps(rec, default=float) + "\n")
    raise Done
class Done(Exception): pass
def loop(*a, **k):
    try: fit_replicates(*a, **k)
    except Done: pass
    return R.Outcomes(values=[], failures=R.pd.DataFrame()) if False else EMPTY
class _E:
    values = []; failures = R.pd.DataFrame(); 
    def __getattr__(self, n): raise Done
EMPTY = _E()
R.fit_replicates = loop
def alarm(*_): raise Stop
signal.signal(signal.SIGALRM, alarm)

import ast
def modules(name):
    """The study and property modules a regenerate.py imports; the script itself is not run."""
    got = []
    for node in ast.walk(ast.parse(open(f"tests/canonical/{name}/regenerate.py").read())):
        if isinstance(node, ast.ImportFrom) and node.module == "tests.studies": got += [a.name for a in node.names]
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("tests.studies."): got.append(node.module.split("tests.studies.")[1])
    mods = [importlib.import_module("tests.studies." + g) for g in dict.fromkeys(got) if not g.startswith("evidence")]
    props = [m for m in mods if hasattr(m, "generate_property_rows")]; study = [m for m in mods if hasattr(m, "draw_and_fit")]
    return [(study[0] if study else mods[0], props[0] if props else None)]
CAP = []
for name in dirs:
    CAP.clear(); STATE.clear(); STATE["study"] = name
    note = ""
    try:
        CAP.extend(modules(name))
    except BaseException as e: note = "import: " + type(e).__name__ + str(e)[:80]
    for study, props in CAP:
        half = per_study / 2
        for what, call in (("primary", lambda: study.draw_and_fit(replicates=2, n=study.PRIMARY_N, n_jobs=1)),
                           ("property", lambda: (props.generate_property_artifacts if hasattr(props, "generate_property_artifacts") else props.generate_property_rows)(n_jobs=1))):
            STATE["end"] = time.time() + half
            try: call()
            except BaseException as e:
                if not isinstance(e, Done): note += f" {what}: {type(e).__name__} {str(e)[:60]}"
    with open(out, "a") as f: f.write(json.dumps(dict(study=name, slug=CAP[0][0].STUDY.slug if CAP and hasattr(CAP[0][0], 'STUDY') else None, cells=STATE.get("cells", 0), note=note[:300])) + "\n")
