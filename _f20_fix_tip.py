p = "src/cleverly/assessment.py"
s = open(p, encoding="utf-8", newline="").read()


def swap(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


swap(
    '''        if arguments.get("estimand") is not None:
            # Read the value, not the key. ``estimand=None`` is the documented public
            # default, so that spelling has to defer exactly as the bare request does.
            return capability
        candidates = self._estimand_candidates(capability.operation)''',
    '''        if arguments.get("estimand") is not None:
            # Read the value, not the key. ``estimand=None`` is the documented public
            # default, so that spelling has to defer exactly as the bare request does.
            return capability
        candidates = self._estimand_candidates(capability.operation)
        natural = _tipping_natural_course_reason(self._result, capability.operation, candidates)
        if natural is not None:
            # The facade does not substitute the one arm mean on a fit that also reports a
            # natural-course target, so the row declares the argument the call needs.
            return replace(
                capability,
                available=False,
                status=AssessmentStatus.DEFERRED,
                reason=natural,
                requires_arguments=(*capability.requires_arguments, "estimand"),
            )''',
)
swap(
    '''        if operation == "tipping_gamma" and reads_natural_course_mean(self._result):
            # The one arm candidate is not what a fit that reads the natural-course mean
            # was asked about, so the facade names the gap instead of substituting it.
            natural = natural_course_names(self._result.estimates)
            raise CapabilityError(natural_course_tilt_refusal(natural))''',
    '''        natural = _tipping_natural_course_reason(self._result, operation, candidates)
        if natural is not None:
            # The one arm candidate is not what a fit that reads the natural-course mean
            # was asked about, so the facade names the gap instead of substituting it.
            raise CapabilityError(natural)''',
)
swap(
    '''def _default_estimand_candidates(result: Any, eligible: Container[str]) -> tuple[str, ...]:''',
    '''def _tipping_natural_course_reason(
    result: Any, operation: str, candidates: tuple[str, ...]
) -> str | None:
    """Why a bare ``tipping_gamma()`` needs an estimand on a fit that reads the natural course.

    One spelling for the capability row and the call.  ``None`` unless the operation is
    ``tipping_gamma``, the fit reports ``ey_obs``, ``par`` or ``paf`` with missing outcomes,
    and exactly one arm parameter is left, which the facade would otherwise substitute.
    """
    if operation != "tipping_gamma" or len(candidates) != 1:
        return None
    if not reads_natural_course_mean(result):
        return None
    natural = natural_course_names(result.estimates)
    return (
        f"tipping_gamma answers for one estimand. {natural_course_tilt_refusal(natural)}, "
        f"so choose an explicit estimand from {list(candidates)}"
    )


def _default_estimand_candidates(result: Any, eligible: Container[str]) -> tuple[str, ...]:''',
)
open(p, "w", encoding="utf-8", newline="").write(s)
