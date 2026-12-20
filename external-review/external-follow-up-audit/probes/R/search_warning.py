"""One seed-1 X153-F2 preflight. The dispatcher verifies all archived inputs."""
import json
import resource
import sys
import threading
import warnings
from pathlib import Path

ARM, DIRECTORY, REV = sys.argv[1:]
SEED = 1
LIMIT = 8 * 1024**3
resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
archive = Path(DIRECTORY).resolve()
sys.path.insert(0, str(archive))
import psutil


def log(stage, **fields):
    print(json.dumps(dict(arm=ARM, stage=stage, **fields), default=str), flush=True)


class FirstLearner(BaseException):
    """Never enter the underlying L0 fit."""


def run():
    import cleverly
    import harness
    import x153_route
    from harness import data, learners, routes

    for module in (harness, data, learners, routes, x153_route):
        if not Path(module.__file__).resolve().is_relative_to(archive):
            raise RuntimeError(f"wrong import for {module.__name__}")

    cell = json.loads((archive / "spec.json").read_text())
    if ARM not in ("greedy", "ordered") or cell["learner"] != "L0":
        raise ValueError("unexpected arm or learner")
    options = dict(cell["route_options"])
    greedy = ARM == "greedy"
    if not greedy:
        options["strategy"] = "ordered"
    sets = 355 * 356 // 2 if greedy else 355
    fits = sets * (10 + 5 * (2 + 1))
    log("expected", data=cell["data"], options=options, learner=cell["learner"],
        seed=SEED, n_jobs=1, sets_per_branch=sets, search_fits=fits,
        total_fits=25 + fits + (0 if greedy else fits), warning_count=int(greedy),
        stop="first wrapped L0 fit in estimate")
    frame, truth = data.make(**cell["data"], seed=SEED, n_truth=1000)
    columns = truth.design["adjustment"]
    levels = {c: int(frame[c].nunique()) for c in columns if c.startswith("c")}
    all_levels = len(columns) - len(levels) + sum(levels.values())
    log("data", n=len(frame), p=len(columns), levels=levels,
        all_levels_width=all_levels, reference_dropped_width=all_levels - len(levels))
    ctx = routes.Context(frame=frame, truth=truth, options=options,
                         learners=learners.learner_set("L0", seed=SEED),
                         random_state=SEED, n_jobs=1, max_memory_bytes=None)

    def snapshot():
        return [(w.category.__name__, str(w.message)) for w in caught]

    attempts = 0
    at_entry = None

    def stop(self, X, y, **kwargs):
        nonlocal attempts, at_entry
        attempts += 1
        at_entry = snapshot()
        log("first_learner", phase=phase, attempts=attempts,
            learner=type(self.estimator).__name__, shape=getattr(X, "shape", None),
            warnings=at_entry)
        raise FirstLearner()

    learners._InstrumentedBase._fit = stop
    phase = "build"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            workload = x153_route.build(ctx)
            log("build", warnings=snapshot())
            caught.clear()
            phase = "plan"
            plan = workload.plan()
            log("plan", total_fits=plan.total_fits, searches=plan.searches, exact=plan.exact,
                rows=[(r.role, r.scope, r.fits, r.bound) for r in plan.rows],
                notes=plan.notes, hours=plan.default_core_hours, warnings=snapshot())
            caught.clear()
            phase = "estimate"
            workload.fit()
            raise RuntimeError("estimate returned without the sentinel")
        except FirstLearner:
            if phase != "estimate" or attempts != 1 or learners.CALLS:
                raise RuntimeError("unexpected learner sequence")
        finally:
            log("exit", phase=phase, attempts=attempts, completed_calls=len(learners.CALLS),
                warnings=snapshot())

    # Apply the same test to a damaged copy of the pre-entry transcript, without refitting.
    def matches(messages):
        costs = [text for kind, text in messages if kind == cleverly.CostWarning.__name__
                 and ("C-TMLE" in text or "SEARCH_FIT_LINE" in text)]
        if not greedy:
            return not costs
        return len(costs) == 1 and all(token in costs[0] for token in (
            f"plans {fits:,} top-level treatment-learner fits", f"fits {sets:,} covariate sets",
            "strategy='ordered'", "strategy='lasso'", "planned_fits()"))

    if greedy:
        changed = [(k, m) for k, m in at_entry if k != "CostWarning"]
    else:
        changed = at_entry + [("CostWarning", "This C-TMLE fit plans a large search.")]
    log("intentional_stop", search_warning_matches=matches(at_entry),
        altered_transcript_matches=matches(changed), expected_altered_match=False)


def sample():
    global peak, children
    proc = psutil.Process()
    while True:
        try:
            group = proc.children(recursive=True)
            children = max(children, len(group))
            peak = max(peak, sum(p.memory_info().rss for p in [proc, *group]))
        except psutil.NoSuchProcess:
            pass
        if done.wait(0.05):
            return


if __name__ == "__main__":
    done = threading.Event()
    peak = children = 0
    thread = threading.Thread(target=sample, daemon=True)
    thread.start()
    log("start", archived_plans=REV, address_limit=LIMIT)
    try:
        run()
    finally:
        done.set()
        thread.join()
        log("resources", sampled_tree_rss=peak, max_children=children,
            peak_self_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
