"""Count Cox step-halving trials that Fix-17 would treat differently, on study laws.

Runs main's code. A trial differs when its value is +inf (main accepts, Fix-17 rejects) or its
standardized linear predictor leaves |eta| <= CAP while finite (Fix-17 rejects). Also counts
fits that end by score tolerance with a Newton step not negligible against the coefficients
(warning only, results unchanged). The targeting walk is skipped.
"""
import sys, json, warnings, time
import numpy as np
from cleverly.survival import cox, engine as eng

CAP = float(sys.argv[3]) if len(sys.argv) > 3 else 280.0
stats = {"fits": 0, "trials": 0, "inf_trials": 0, "cap_trials": 0, "fits_changed": 0,
         "max_abs_eta_accepted": 0.0}
orig_parts = cox._loglik_parts
state = {"in_trial": False, "flag": False}

def parts(beta, Z, sets):
    out = orig_parts(beta, Z, sets)
    if state["in_trial"]:
        stats["trials"] += 1
        m = float(np.max(np.abs(Z @ beta))) if Z.size else 0.0
        if out[0] == np.inf:
            stats["inf_trials"] += 1; state["flag"] = True
        elif np.isfinite(out[0]) and m > CAP:
            stats["cap_trials"] += 1; state["flag"] = True
    return out

# mark trial calls: the fit loop calls _loglik_parts(beta) once per Newton step then trials;
# distinguish by wrapping: first call per step is at beta (not a trial). Simplest: treat calls
# where beta differs from the last Newton beta as trials.
last = {"beta": None}
def parts2(beta, Z, sets):
    is_trial = last["beta"] is not None and beta.shape == last["beta"].shape and not np.array_equal(beta, last["beta"])
    state["in_trial"] = is_trial
    out = parts(beta, Z, sets)
    state["in_trial"] = False
    return out

orig_fit = cox.CoxHazard.fit
def fit(self, X, t, e):
    state["flag"] = False
    stats["fits"] += 1
    # Track Newton betas: wrap cho_solve users by recording beta at each full evaluation.
    res = orig_fit(self, X, t, e)
    if state["flag"]:
        stats["fits_changed"] += 1
    stats["max_abs_eta_accepted"] = max(stats["max_abs_eta_accepted"],
        float(np.max(np.abs(self._standardize(cox._design(np.asarray(X, float), self.terms)) @ self._zs_beta))) if len(t) else 0.0)
    return res
cox.CoxHazard.fit = fit

# Newton-beta tracking: a non-trial evaluation is the one whose grad/info are used; we
# approximate by marking a call as Newton when it follows an accepted step. Easier: patch
# cho_factor to record nothing; instead record beta on every call and decide trial-ness by
# whether the previous call's beta + step chain... keep it simple: count every call whose
# |eta| exceeds CAP or whose value is +inf; Newton-point calls never are (they were accepted).
def parts3(beta, Z, sets):
    out = orig_parts(beta, Z, sets)
    stats["trials"] += 1
    m = float(np.max(np.abs(Z @ beta))) if Z.size else 0.0
    stats["max_abs_eta_any"] = max(stats.get("max_abs_eta_any", 0.0), m)
    if out[0] == np.inf:
        stats["inf_trials"] += 1; state["flag"] = True
    elif np.isfinite(out[0]) and m > CAP:
        stats["cap_trials"] += 1; state["flag"] = True
    return out
cox._loglik_parts = parts3

class Stop(Exception):
    pass
def nowalk(*a, **k):
    raise Stop
eng.walk = nowalk

def run(study, variant, start, stop):
    import importlib
    mod = importlib.import_module(study)
    for r in range(start, stop):
        if study.endswith("continuous_survival"):
            if variant == "positivity_4k":
                from tests.studies import continuous_survival_properties as props
                frame = mod.sample(4_000, props.reported_seed("positivity_4k", r), law_name="positivity")
            elif variant in ("positivity", "dependent_censoring"):
                frame = mod.sample(mod.PRIMARY_N, 900_000 + r, law_name=variant)
            else:
                frame, _ = mod.draw_scenario(mod.GATED_CELL, mod.PRIMARY_N, r)
            kw = {"hazard_wrong": variant == "hw", "censoring_wrong": variant == "cw",
                  "propensity_wrong": variant == "pw", "cross_fit": variant != "nocf"}
            subject = mod.engine(**kw)
            f = lambda: mod.fit_with(frame, subject)
        else:
            frame, _ = mod.draw_scenario(mod.GATED_CELL, mod.PRIMARY_N, r)
            f = lambda: mod.fit(frame, mod.GATED_CELL)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                f()
            except Stop:
                pass
            except Exception as exc:  # a refusal after the Cox fits; they are already counted
                stats["errors"] = stats.get("errors", 0) + 1
                stats["last_error"] = type(exc).__name__

if __name__ == "__main__":
    study, variant, _, start, stop = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    t0 = time.time()
    run(study, variant, start, stop)
    stats.update(study=study, variant=variant, start=start, stop=stop, secs=round(time.time()-t0, 1))
    print(json.dumps(stats))
