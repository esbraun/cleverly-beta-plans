"""True only when a study's reader refused an estimate that the rule withheld."""
import math

RULE = {"constant_node_plugin", "constant_arm_cell_plugin"}


def refused(exc):
    from cleverly.exceptions import CapabilityError
    from cleverly.inference.influence import ParameterEstimate

    if type(exc) not in (CapabilityError, RuntimeError):
        return None
    frames, tb = [], exc.__traceback__
    while tb is not None:
        frames.append(tb.tb_frame)
        tb = tb.tb_next
    last = frames[-1]
    if type(exc) is CapabilityError:
        if last.f_code.co_name == "refuse_inference":
            frames = frames[:-1]
        elif "is not defined here" not in str(exc):
            return None
        held = frames[-1].f_locals.get("self")
        while not isinstance(held, ParameterEstimate) and len(frames) > 1:
            frames = frames[:-1]
            held = frames[-1].f_locals.get("self")
    else:
        name = str(last.f_globals.get("__name__", ""))
        if not name.startswith("tests.studies.") or "a non-finite estimate or" not in str(exc):
            return None
        held = last.f_locals.get("estimate")
    if not isinstance(held, ParameterEstimate) or held.inference not in RULE:
        return None
    if not (math.isfinite(held.psi) and math.isfinite(held.plugin_std_error)):
        return None
    return held.name, held.inference




# Rule 7. Three clustered studies write the diagnostic limits of a withheld interval.
CLUSTERED = {
    "few-cluster-arm-means-cross-fitted-ltmle",
    "few-cluster-cross-fitted-ltmle",
    "few-cluster-floor-cross-fitted-ltmle",
}
ROWS = {
    "ate_regimen[treat then continue if l2 positive vs never]",
    "ey_regimen[treat then continue if l2 positive]",
}
LIMITS = {"ci_lower", "ci_upper", "covered"}


def at(row, critical):
    """Whether the row holds the 95% limits of its own numbers at this critical value."""
    half = critical * row["std_error"]
    ends = row["estimate"] - half, row["estimate"] + half
    return (
        all(math.isfinite(row[k]) for k in ("truth", "estimate", "std_error", *LIMITS))
        and row["std_error"] > 0
        and math.isclose(row["ci_lower"], ends[0], rel_tol=0, abs_tol=1e-12)
        and math.isclose(row["ci_upper"], ends[1], rel_tol=0, abs_tol=1e-12)
        and row["covered"] == int(row["ci_lower"] <= row["truth"] <= row["ci_upper"])
    )


def moved(slug, off, on, off_reads, on_reads):
    """Status of each withheld estimate whose row lost its t reference, else None.

    A read is (name, status, whether it is shown, degrees of freedom).
    """
    from scipy.stats import norm, t

    names = [row.get("estimand") for row in off]
    if slug not in CLUSTERED or len(off) != len(on) or len(set(names)) != len(names):
        return None
    out = {}
    for a, b in zip(off, on, strict=True):
        if a.keys() != b.keys():
            return None
        fields = {k for k in a if a[k] != b[k]}
        if not fields:
            continue
        name = a["estimand"]
        if name not in ROWS or not {"ci_lower", "ci_upper"} <= fields <= LIMITS:
            return None
        was, now = (
            [r[1:] for r in reads if r[0] == name] for reads in (off_reads, on_reads)
        )
        # The study reads each estimate once.
        if len(was) != 1 or len(now) != 1:
            return None
        (_, was_shown, df), (status, shown, no_df) = was[0], now[0]
        if not was_shown or df is None or shown or no_df is not None:
            return None
        if status not in RULE:
            return None
        if not at(a, t.ppf(0.975, df)) or not at(b, norm.ppf(0.975)):
            return None
        out[name] = status
    return out or None
