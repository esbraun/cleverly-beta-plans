"""Replay the registered studies' own draws and fits, and log what the rule of X355 reads.

    python replay.py SLUG[,SLUG...] OUT.jsonl [--draws K] [--seconds S] [--cells REGEX] [--from R]

Every registered loop goes through ``replication.fit_replicates``.  This replaces it: the keys are
grouped by the cell they fill, and the first replicates of each group are drawn and fitted by the
study's own functions.  A group whose first key fits no plan that draws stops there.  Each fit
writes one line per plan that draws: the smallest number of followers that hold a treatment pair
(history, level) the plan uses, the share and the shift; and one line per estimate whose interval
the rule withholds.  A smallest count of m over some draws means that an empty history has a
chance near exp(-m) in one draw.
"""
import argparse, collections, json, re, sys, time, traceback, warnings
warnings.filterwarnings("ignore")
import numpy as np
import cleverly.longitudinal.estimator as E, cleverly.longitudinal.unseen_history as U
from cleverly.longitudinal.hazard import is_multinode, path_slots
from cleverly.longitudinal.hazard_backward import later_covariates
from tests.studies.evidence import replication as R
from tests.studies.evidence.registry import registered

a = argparse.ArgumentParser(); a.add_argument("slugs"); a.add_argument("out")
a.add_argument("--draws", type=int, default=3); a.add_argument("--seconds", type=float, default=120)
a.add_argument("--cells", default=""); a.add_argument("--first", type=int, default=0)
a.add_argument("--pick", default="", help="comma-separated replicates to fit, instead of the first ones")
A = a.parse_args(); OUT = open(A.out, "a"); NOW = {}; SEEN = [0, 0]


def log(**k): OUT.write(json.dumps({**NOW, **k}, default=str) + "\n"); OUT.flush()


def smallest(data, plan, fit, paths):
    """The smallest number of followers over the pairs (history, level) that the plan uses."""
    w = np.asarray(data.weights) > 0; masks = plan.masks(data); low = np.inf
    if paths is not None:
        slots, i = paths; own = np.flatnonzero(slots.owner == i); q = np.asarray(slots.q[i][:, own]) > 0
        for t in range(1, fit.horizon + 1):
            keys = slots.cells[:, t - 1, own]
            n = np.bincount(slots.observed_cells[masks.following(t) & w, t - 1], minlength=slots.n_cells)
            low = min(low, n[keys[q]].min())
        return int(low)
    if fit.policy: plan = U.replace(plan, policy=fit.policy)
    h = np.zeros(data.n, int)
    for t in range(1, fit.horizon + 1):
        risk = masks.at_risk(t) & w
        if data.node_kind(t) == "categorical" and not data.is_held_node(t):
            K = len(data.treatment_levels[t - 1]); obs = np.nan_to_num(data.node_codes(t)).astype(int)
            if plan.is_policy_node(t): q = np.asarray(plan.policy_at(t)) > 0
            else: q = np.eye(K, dtype=bool)[np.nan_to_num(plan.arm(t)).astype(int)]
            n = np.bincount((h * K + obs)[masks.following(t) & w], minlength=(h.max() + 1) * K).reshape(-1, K)
            if risk.any(): low = min(low, n[h][risk][q[risk]].min(initial=2**60))
            h = np.unique(h * K + obs, return_inverse=True)[1].reshape(-1)
    return None if low >= 2**60 else int(low)


_with = E.with_unseen_histories
def with_logged(data, plans, mechanism, fits, msm_fits, **k):
    SEEN[0] += 1
    out, models = _with(data, plans, mechanism, fits, msm_fits, **k)
    if any(U._draws(p) for p in plans):
        SEEN[1] += 1
        longest = {}
        for f in out.values():
            if f.regimen.label not in longest or f.horizon > longest[f.regimen.label].horizon: longest[f.regimen.label] = f
        by = any(f.hazard is not None for f in longest.values()) and is_multinode(data) and not later_covariates(data)
        slots = path_slots(data, plans, capped=False) if by else None
        for i, p in enumerate(plans):
            f = longest.get(p.label)
            if f is None or not U._draws(p): continue
            kinds = sorted({data.node_kind(t) for t in range(1, f.horizon + 1) if not data.is_held_node(t)})
            log(what="plan", plan=p.label, n=data.n, horizon=f.horizon, kinds=kinds, folds=len(getattr(f, "folds", ()) or ()),
                smallest=smallest(data, p, f, (slots, i) if by else None), share=f.unseen_history.share, shift=f.unseen_history.shift)
    return out, models
E.with_unseen_histories = with_logged

_judge = E._judge_unseen
def judge(data, estimates, record, gradients, support_of):
    out = _judge(data, estimates, record, gradients, support_of)
    for name, e in out.items():
        if e.unseen is not None and e.unseen.shift > 0:
            se = float(np.sqrt(estimates[name].variance))
            log(what="estimate", name=name, B=e.unseen.shift / se if se else float("inf"), before=estimates[name].inference,
                after=e.inference, shown_before=bool(estimates[name].supplies_inference), shown=bool(e.supplies_inference))
    return out
E._judge_unseen = judge

C = E._SequentialEstimator; _risk = E.at_risk_positivity
def risk(fit, mechanism, lower, data, **k):
    records = _risk(fit, mechanism, lower, data, **k)
    for r in records or ():
        if r.drawn and r.treatment > E._TRUNCATION_WARN_FRACTION or (r.drawn and r.censoring > E._TRUNCATION_WARN_FRACTION):
            log(what="warning", plan=fit.regimen.label, time=r.time, treatment=r.treatment, censoring=r.censoring)
    return records
E.at_risk_positivity = risk


class Done(BaseException): pass


def replicates(keys, fit_one, *, label, implementation, cell_of, replicate_of, draw=None, scenarios_of=None, **_):
    groups = collections.defaultdict(list)
    # A sample size in the key is a round number that many keys share; a replicate is not.
    seen = collections.Counter(x for key in keys if isinstance(key, tuple) for x in key if isinstance(x, (int, np.integer)) and x >= 100)
    for key in keys:
        n = tuple(x for x in key if isinstance(x, (int, np.integer)) and int(x) != int(replicate_of(key)) and seen[x] >= 100 and x % 50 == 0) if isinstance(key, tuple) else ()
        groups[(str(cell_of(key)), "" if scenarios_of is None else str(scenarios_of(key)), n[:1])].append(key)
    for (cell, cells, n), members in groups.items():
        if A.cells and not re.search(A.cells, f"{cell} {cells} {n}"): continue
        members = sorted(members, key=replicate_of)
        start = time.time(); used = errors = 0; SEEN[:] = [0, 0]
        chosen = [k for k in members if str(replicate_of(k)) in A.pick.split(",")] if A.pick else members[A.first:A.first + A.draws]
        for key in chosen:
            NOW.update(phase=label, cell=cell, cells=cells[:300], size=str(n), replicate=int(replicate_of(key)))
            try: fit_one(key, None if draw is None else draw(key))
            except Exception as e:
                errors += 1; log(what="error", error=f"{type(e).__name__}: {e}"[:200], trace=traceback.format_exc()[-3500:])
            used += 1
            if SEEN[1] == 0 or time.time() - start > A.seconds: break
        log(what="cell", registered=len(members), used=used, fits=SEEN[0], drawn=SEEN[1], errors=errors, seconds=round(time.time() - start, 1))
    raise Done


R.fit_replicates = replicates
import tests.studies.evidence.properties as PR
wanted = A.slugs.split(",")
for record in registered():
    if record.slug not in wanted and wanted != ["all"]: continue
    for phase in ("primary", "properties"):
        NOW.clear(); NOW.update(study=record.slug)
        try:
            if phase == "primary": record.runner().draw_and_fit(replicates=record.replicates, n=record.n, n_jobs=1)
            else:
                m = record.properties()
                (m.generate_property_artifacts if record.property_artifacts else m.generate_property_rows)(n_jobs=1)
            log(what="phase", note=f"{phase}: no loop reached")
        except Done: pass
        except Exception as e: log(what="phase", note=f"{phase}: {type(e).__name__}: {e}"[:300], trace=traceback.format_exc()[-400:])
print("done", A.slugs)
