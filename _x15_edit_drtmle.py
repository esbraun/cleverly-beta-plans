from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")
p = root / "estimators/drtmle.py"
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


def cut(start, end):
    """Delete from ``start`` (inclusive) to ``end`` (exclusive)."""
    global s
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + s[j:]


sub('''from collections.abc import Mapping, Sequence
from copy import copy''', '''from collections.abc import Sequence
from copy import copy''')
sub('''from ..data.causal_data import CausalData
from ..exceptions import CapabilityError''', '''from ..data.causal_data import CausalData
from ..data.known_mechanism import KNOWN_EVALUATION_REFUSAL
from ..exceptions import CapabilityError''')
sub('''from ._nuisance import NuisanceEstimates, Propensity, fit_inner_designs''',
    '''from ._nuisance import NuisanceEstimates, fit_inner_designs''')

sub('''        is still fitted, following their finite-sample recommendation; above two arms it fits
        the categorical mechanism and each arm's column is tilted alone.
        To use known probabilities instead, pass row-aligned ``treatment_probabilities=``
        to :meth:`fit`; doing so bypasses the treatment learner.  Without either, a guarded
        fit with ``delta=`` is observational and takes the composite-indicator construction.
        A declared missing treatment refuses both, because that construction observes the
        treatment on every row.''', '''        is still fitted, following their finite-sample recommendation; above two arms it fits
        the categorical mechanism and each arm's column is tilted alone.
        To use known probabilities instead, declare them on the data with
        ``treatment_probabilities=`` in :meth:`~cleverly.TMLE.fit` or
        :meth:`~cleverly.data.CausalData.from_frame`; the fit then reads the declaration in
        place of the treatment learner, at every ``delta=`` setting.  Without either, a
        guarded fit with ``delta=`` is observational and takes the composite-indicator
        construction.  A declared missing treatment refuses both, because the randomized
        construction observes the treatment on every row.''')

sub('''        self.randomized = bool(randomized)
        self._treatment_probabilities: Any = None
        self._validate_drtmle_settings()

    def fit(
        self,
        data: Any,
        *,
        treatment_probabilities: Any = None,
        **roles: Any,
    ) -> Any:''', '''        self.randomized = bool(randomized)
        self._validate_drtmle_settings()

    def _removed_fit(
        self,
        data: Any,
        *,
        treatment_probabilities: Any = None,
        **roles: Any,
    ) -> Any:''')
cut('''    def _removed_fit(''', '''    def _uses_corrections(self) -> bool:''')

sub('''        route = missing_data_route(self, data)
        known = self._known_treatment_probabilities(data)
        base = self._fit_nuisances(
            data,
            folds,
            scaler,
            intermediate_value,
            seed=seed,
            companion=self._companion(data),
            fit_treatment=known is None,
        )
        if known is not None:
            base = replace(base, propensity=known)
        if self.guard and self.reduced_crossfit == "nested":''', '''        route = missing_data_route(self, data)
        # A declared known mechanism is read off the data by the nuisance fit, which then
        # fits no treatment learner.  The nested designs reuse it in every fold.
        base = self._fit_nuisances(
            data,
            folds,
            scaler,
            intermediate_value,
            seed=seed,
            companion=self._companion(data),
        )
        if self.guard and self.reduced_crossfit == "nested":''')

cut('''    def _known_treatment_probabilities(self, data: CausalData) -> Propensity | None:''',
    '''    def _reduction(self, data: CausalData, nuisance: NuisanceEstimates) -> ReductionSpec | None:''')

sub('''        ``None`` on every fit that declared no ``evaluation=``, which is the ordinary one.
        The frame goes through :meth:`~cleverly.TMLE._prepare` with the *same* roles the fit
        was given, so the companion's design is the design the models were fitted on rather
        than one that merely resembles it -- and a mismatch is refused by
        :func:`~cleverly.estimators._nuisance.fit_nuisances` rather than predicted through.
        """''', '''        ``None`` on every fit that declared no ``evaluation=``, which is the ordinary one.
        The frame goes through :meth:`~cleverly.TMLE._prepare` with the *same* roles the fit
        was given, so the companion's design is the design the models were fitted on rather
        than one that merely resembles it -- and a mismatch is refused by
        :func:`~cleverly.estimators._nuisance.fit_nuisances` rather than predicted through.
        A fit on data that declares a known mechanism by column name prepares the companion
        with the same columns, so the companion's mechanism is its own declaration.
        """''')
sub('''            strata=list(data.strata_names) if data.has_strata else None,
            treatment_kind="discrete",
        )''', '''            strata=list(data.strata_names) if data.has_strata else None,
            treatment_kind="discrete",
            treatment_probabilities=(
                dict(data.known_treatment.columns)
                if data.known_treatment is not None and data.known_treatment.columns
                else None
            ),
        )''')

sub('''        # Both of these are about the *array*, not about the extra score equations, so
        # they are asked outside the guarded block: with `guard=()` the fit is bit for bit
        # a plain TMLE, and a trial's known design mechanism is exactly what such a fit
        # should divide by. The bootstrap refusal in particular has to fire at every guard
        # -- it used to sit inside the block below, so lifting the outer refusal without
        # moving it would let an unguarded replicate refit on resampled rows the
        # row-aligned array cannot be reindexed to, silently.
        if self._treatment_probabilities is not None:
            if not data.has_missing_outcome:
                raise CapabilityError(
                    "treatment_probabilities= is currently only used with delta=. It "
                    "replaces the treatment learner outright, and nothing read here "
                    "states a complete-data construction that reads a known design "
                    "mechanism differently from a fitted one."
                )
            if self.n_bootstrap:
                raise CapabilityError(
                    "treatment_probabilities= and n_bootstrap= are not combined. The array "
                    "is row-aligned to the data as passed, and a replicate refits on "
                    "resampled rows it cannot be reindexed to from here -- an n-out-of-n "
                    "resample even passes the length check, so the misalignment would be "
                    "silent. Pass randomized=True instead, so each replicate estimates the "
                    "mechanism from its own rows."
                )
        if route == "randomized_missing_outcome"''', '''        if data.known_treatment is not None and self.evaluation is not None:
            # The companion's mechanism must be its own declaration: no model is fitted to
            # predict it there.
            if not self._companion_declares_mechanism(data):
                raise CapabilityError(KNOWN_EVALUATION_REFUSAL)
        if route == "randomized_missing_outcome"''')

sub('''    def _configured_for_refit(self, data: CausalData) -> DRTMLE:''', '''    def _companion_declares_mechanism(self, data: CausalData) -> bool:
        """Whether the evaluation companion carries a known mechanism for this fit.

        A prepared companion must declare one itself.  A frame companion follows a
        column-name declaration when it holds every declared column, because it is prepared
        with the same columns.

        Parameters
        ----------
        data : CausalData
            The prepared data, which declares a known mechanism.

        Returns
        -------
        bool
            Whether the companion's mechanism is declared.
        """
        companion = self.evaluation
        if isinstance(companion, CausalData):
            return companion.known_treatment is not None
        known = data.known_treatment
        if known is None or not known.columns:
            return False
        columns = set(as_frame(companion).columns)
        return all(name in columns for name in known.column_names)

    def _configured_for_refit(self, data: CausalData) -> DRTMLE:''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
