from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly")

# ---------------------------------------------------------------- data.subset
p = root / "longitudinal/data.py"
s = p.read_text(encoding="utf-8")


def sub(text: str, old: str, new: str, count: int = 1) -> str:
    assert text.count(old) == count, (old[:80], text.count(old))
    return text.replace(old, new)


s = sub(
    s,
    "from dataclasses import dataclass, field\n",
    "from dataclasses import dataclass, field, replace\n",
)
s = sub(
    s,
    """from ..data.validate import (
    MIN_CONTINUOUS_LEVELS,
    MIN_OBSERVATIONS,
    arm_indicators,
    check_covariates,""",
    """from ..data.validate import (
    MIN_CONTINUOUS_LEVELS,
    MIN_OBSERVATIONS,
    arm_indicators,
    check_covariates,
    check_weights,""",
)
s = sub(
    s,
    '''__all__ = ["Assignment", "LongitudinalData", "RegimenMasks", "assignment_matrix"]
''',
    '''__all__ = ["Assignment", "LongitudinalData", "RegimenMasks", "assignment_matrix"]

#: The fields :meth:`LongitudinalData.subset` indexes by row.  Every other field is
#: shared by the subset unchanged and is listed in :data:`_SHARED_FIELDS`.  A test checks
#: that the two tuples cover every field, so a new field without a subset rule fails.
_ROW_FIELDS: tuple[str, ...] = (
    "outcome",
    "baseline",
    "treatment",
    "uncensored",
    "time_varying",
    "weights",
    "event",
    "cause_event",
    "cluster",
    "weight_spec",
)
_SHARED_FIELDS: tuple[str, ...] = (
    "baseline_names",
    "treatment_names",
    "treatment_levels",
    "time_varying_names",
    "family",
    "outcome_name",
    "event_names",
    "cause_labels",
    "censoring_names",
    "cluster_name",
    "weights_name",
    "dropped_covariates",
    "backend",
)
''',
)
s = sub(
    s,
    '''    # ------------------------------------------------------------------ masks

    def uncensored_through(self, time: int) -> BoolArray:''',
    '''    def subset(self, index: Any) -> LongitudinalData:
        """A copy holding only the selected units, each with its whole trajectory.

        The full-refit bootstrap resamples with this. A unit's row carries every node,
        so a censored row keeps its ``nan`` pattern and an event row keeps its absorbing
        structure. Weights are renormalised to mean one, as
        :meth:`cleverly.data.CausalData.subset` renormalises them, and the scale factor
        is folded into :attr:`weight_spec`. Cluster codes are re-derived so they stay
        contiguous. A cluster bootstrap overrides them afterwards with one code per drawn
        occurrence.

        Parameters
        ----------
        index : array-like of int or bool
            The selected rows. Repeats are kept, as a bootstrap resample needs.

        Returns
        -------
        LongitudinalData
            The subset, with every node array indexed by row.

        Raises
        ------
        DataError
            When the subset holds fewer rows than a fit needs.
        """
        idx = np.asarray(index)
        if idx.dtype == bool:
            idx = np.flatnonzero(idx)
        if idx.size < MIN_OBSERVATIONS:
            raise DataError(f"subset has {idx.size} rows; need at least {MIN_OBSERVATIONS}")
        cluster = (
            None
            if self.cluster is None
            else np.asarray(np.unique(self.cluster[idx], return_inverse=True)[1], dtype=np.int64)
        )
        selected = self.weights[idx]
        mean = float(selected.mean())
        return replace(
            self,
            outcome=self.outcome[idx],
            baseline=self.baseline[idx],
            treatment=self.treatment[idx],
            uncensored=self.uncensored[idx],
            time_varying=tuple(block[idx] for block in self.time_varying),
            weights=check_weights(selected, idx.size),
            event=None if self.event is None else self.event[idx],
            cause_event=None if self.cause_event is None else self.cause_event[idx],
            cluster=cluster,
            weight_spec=self.weight_spec.rescaled(self.weight_spec.scale * mean),
        )

    # ------------------------------------------------------------------ masks

    def uncensored_through(self, time: int) -> BoolArray:''',
)
p.write_text(s, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- bootstrap.py
p = root / "inference/bootstrap.py"
s = p.read_text(encoding="utf-8")
s = sub(
    s,
    '''from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Literal

import numpy as np

from .._typing import FloatArray, IntArray
from ..data.causal_data import CausalData
from ..utils.parallel import map_parallel
from .influence import BootstrapSummary

__all__ = ["BootstrapResult", "bootstrap_indices", "cluster_members", "run_bootstrap"]

RefitFn = Callable[[CausalData], Mapping[str, float]]
Resampling = Literal["auto", "iid", "cluster"]
''',
    '''from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any, Literal, Protocol, TypeVar

import numpy as np

from .._typing import FloatArray, IntArray
from ..utils.parallel import map_parallel
from .influence import BootstrapSummary

__all__ = ["BootstrapResult", "bootstrap_indices", "cluster_members", "run_bootstrap"]


class Resamplable(Protocol):
    """A data container the bootstrap can resample: a row count, clusters and a subset.

    :class:`~cleverly.data.CausalData` and
    :class:`~cleverly.longitudinal.LongitudinalData` both satisfy it.
    """

    @property
    def n(self) -> int: ...

    @property
    def cluster(self) -> IntArray | None: ...

    def subset(self, index: Any) -> Any: ...


_DataT = TypeVar("_DataT", bound=Resamplable)

RefitFn = Callable[[Any], Mapping[str, float]]
Resampling = Literal["auto", "iid", "cluster"]
''',
)
s = sub(
    s,
    '''    def sample(self, data: CausalData, draw: _BootstrapDraw) -> CausalData:''',
    '''    def sample(self, data: _DataT, draw: _BootstrapDraw) -> _DataT:''',
)
s = sub(
    s,
    '''        sample = data.subset(index)
        if occurrence_codes is None:
            return sample
        return replace(sample, cluster=occurrence_codes)''',
    '''        sample = data.subset(index)
        if occurrence_codes is None:
            return sample  # type: ignore[no-any-return]
        return replace(sample, cluster=occurrence_codes)  # type: ignore[no-any-return]''',
)
s = sub(
    s,
    '''def _bootstrap_design(
    data: CausalData,''',
    '''def _bootstrap_design(
    data: Resamplable,''',
)
s = sub(
    s,
    '''    if not hasattr(data, "subset"):
        raise TypeError(
            f"the bootstrap resamples rows and refits, which needs a subset() on the "
            f"data container; {type(data).__name__} has none. A longitudinal fit is not "
            "bootstrappable for that reason: subsetting has to carry every node and the "
            "whole backward recursion has to run again per replicate"
        )
''',
    "",
)
s = sub(
    s,
    '''def run_bootstrap(
    data: CausalData,''',
    '''def run_bootstrap(
    data: Resamplable,''',
)
s = sub(
    s,
    '''    data : CausalData
        Validated study data to resample.
    refit : callable
        Maps a resampled :class:`~cleverly.data.CausalData` to a mapping of estimand
        name to point estimate.''',
    '''    data : CausalData or LongitudinalData
        Validated study data to resample.
    refit : callable
        Maps a resampled container of the same type to a mapping of estimand name to
        point estimate.''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
