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
