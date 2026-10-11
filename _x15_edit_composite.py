from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")
p = root / "estimators/composite.py"
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub('''from ..data.causal_data import CausalData
from ..exceptions import CapabilityError''', '''from ..data.causal_data import CausalData
from ..data.known_mechanism import KNOWN_TREATMENT_DELTA_REFUSAL
from ..exceptions import CapabilityError''')
sub('''    under ``result.extra["missing_data"]``, and every reader of a fitted result branches on
    the recorded value.  The rule, with ``declared`` meaning ``randomized=True`` or
    ``treatment_probabilities=`` on a :class:`~cleverly.DRTMLE`:''', '''    under ``result.extra["missing_data"]``, and every reader of a fitted result branches on
    the recorded value.  The rule, with ``declared`` meaning ``randomized=True`` on a
    :class:`~cleverly.DRTMLE`, or a :class:`~cleverly.DRTMLE` fit on data that declares a
    known mechanism (:attr:`~cleverly.data.CausalData.known_treatment`):''')
sub('''    The last row is refused by :func:`missing_treatment_refusal`: the declaration selects
    the randomized construction, which observes the treatment on every row.''', '''    The last row is refused by :func:`missing_treatment_refusal`: the declaration selects
    the randomized construction, which observes the treatment on every row.  A
    :class:`~cleverly.TMLE` with ``delta=`` on data that declares a known mechanism takes
    ``"missing_outcome"``, the ordinary missing-outcome TMLE, which divides by the
    declaration.''')
sub('''    estimator : TMLE
        The estimator.  Its ``guard``, ``randomized`` and known treatment probabilities are
        read where it has them.
    data : CausalData
        The prepared data.

    Returns
    -------
    str
        One of :data:`MissingDataRoute`.
    """
    guard = tuple(getattr(estimator, "guard", ()) or ())
    declared = bool(getattr(estimator, "randomized", False)) or (
        getattr(estimator, "_treatment_probabilities", None) is not None
    )''', '''    estimator : TMLE
        The estimator.  Its ``guard`` and ``randomized`` are read where it has them.
    data : CausalData
        The prepared data.  Its known treatment mechanism is read.

    Returns
    -------
    str
        One of :data:`MissingDataRoute`.
    """
    guard = tuple(getattr(estimator, "guard", ()) or ())
    declared = bool(getattr(estimator, "randomized", False)) or (
        data.known_treatment is not None
        and getattr(estimator, "_assessment_method", None) == "drtmle"
    )''')
sub('''    if method not in ("tmle", "drtmle"):
        return _message(data, "This fit is not one of those compositions.", _MEANS_REMEDY)
    if bool(getattr(estimator, "randomized", False)) or (
        getattr(estimator, "_treatment_probabilities", None) is not None
    ):
        return _message(
            data,
            "randomized=True and treatment_probabilities= select the Díaz and van der Laan "
            "(2017) construction, which observes the treatment on every row.",
            "Drop them. The composite construction estimates "
            "P(A = a, Delta_A = 1, Delta = 1 | W) from the data.",
        )''', '''    if method not in ("tmle", "drtmle"):
        return _message(data, "This fit is not one of those compositions.", _MEANS_REMEDY)
    if data.known_treatment is not None:
        return CapabilityError(KNOWN_TREATMENT_DELTA_REFUSAL)
    if bool(getattr(estimator, "randomized", False)):
        return _message(
            data,
            "randomized=True selects the Díaz and van der Laan (2017) construction, which "
            "observes the treatment on every row.",
            "Drop it. The composite construction estimates "
            "P(A = a, Delta_A = 1, Delta = 1 | W) from the data.",
        )''')
sub('''    if not data.has_missing_treatment:
        return None
    identification = _IDENTIFICATION.format(A=data.treatment_name)
    if intermediate:''', '''    if not data.has_missing_treatment:
        return None
    if data.known_treatment is not None:
        return CapabilityError(KNOWN_TREATMENT_DELTA_REFUSAL)
    identification = _IDENTIFICATION.format(A=data.treatment_name)
    if intermediate:''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
