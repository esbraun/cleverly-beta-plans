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



LIMITS = ("ci_lower", "ci_upper", "covered")
READ = ("name", "estimate", "std_error", "ci_lower", "ci_upper", "status", "df")


def source(row, reads):
    """The one estimate this row was read from, or None when that is unclear."""
    named = [dict(zip(READ, r, strict=True)) for r in reads if r[0] == row["estimand"]]
    if not named or any(r != named[0] for r in named):
        return None
    fields = ("estimate", "std_error", "ci_lower", "ci_upper")
    if not all(math.isfinite(row[k]) and row[k] == named[0][k] for k in fields):
        return None
    if row["covered"] != int(row["ci_lower"] <= row["truth"] <= row["ci_upper"]):
        return None
    return named[0]


def moved(off, on, off_reads, on_reads):
    """Name and status of each withheld estimate that lost its t reference, else None.

    Every changed row must be one estimate's row on both sides, traced by all its
    numbers. Only the limits may move, both inward, with coverage read from them.
    """
    if len(off) != len(on):
        return None
    out = {}
    for a, b in zip(off, on, strict=True):
        if a.keys() != b.keys():
            return None
        fields = {k for k in a if a[k] != b[k]}
        if not fields:
            continue
        if not {"estimand", "truth", "estimate", "std_error", *LIMITS} <= a.keys():
            return None
        if not fields <= set(LIMITS) or a["estimand"] in out:
            return None
        if sum(row.get("estimand") == a["estimand"] for row in off) != 1:
            return None
        was, now = source(a, off_reads), source(b, on_reads)
        if was is None or now is None:
            return None
        if now["status"] not in RULE or was["status"] in RULE:
            return None
        if was["df"] is None or now["df"] is not None:
            return None
        if not a["ci_lower"] < b["ci_lower"] <= b["ci_upper"] < a["ci_upper"]:
            return None
        out[a["estimand"]] = now["status"]
    return out or None
