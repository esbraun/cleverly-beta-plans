"""Frozen regression decision on independently verified offending closing blocks."""

import math


def disposition(blocks, shares):
    """Classify one verified equation (9) miss with (R, U) per required target.

    The reader must first verify the complete key, target and block sets,
    cap, outcome equations, final design, segment optimality and safety.
    None blocks acceptance. Neither return value means convergence.
    """
    if not blocks or not shares:
        return None
    for signed, absolute in shares:
        if not all(
            isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= 0.10
            for v in (signed, absolute)
        ):
            return None
    kinds = set()
    for reason, projected, fraction, identity in blocks:
        zero = reason in ("blocked", "nonpositive") and fraction == 0 and identity
        interior = reason == "interior" and 0 < fraction < 1 and not identity
        if projected > 0 and (zero or interior):
            kinds.add("movement_limit")
        elif reason == "free" and projected == 0 and fraction == 1 and not identity:
            kinds.add("free_cap")
        else:
            return None
    return kinds.pop() if len(kinds) == 1 else None
