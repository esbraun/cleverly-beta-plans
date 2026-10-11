from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly/data/causal_data.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub("""from .validate import (""", """from .known_mechanism import KnownMechanism, known_mechanism, probability_columns
from .validate import (""")
sub("""    #: Name of the dataframe backend the data arrived in, or ``None`` for numpy input.""",
"""    #: The treatment mechanism the design declares known, or ``None`` when it is estimated.
    #: A data field and not an estimator setting, so that every reader that subsets rows
    #: carries the matching rows and every reader that rewrites the treatment drops it.  See
    #: :mod:`cleverly.data.known_mechanism`.
    known_treatment: KnownMechanism | None = None
    #: Name of the dataframe backend the data arrived in, or ``None`` for numpy input.""")
sub("""        family: str = "auto",
        treatment_kind: TreatmentKind = "discrete",
        treatment_delta: str | None = None,
    ) -> CausalData:
        \"\"\"Build from a pandas or polars dataframe by column name.""",
"""        family: str = "auto",
        treatment_kind: TreatmentKind = "discrete",
        treatment_delta: str | None = None,
        treatment_probabilities: Any = None,
    ) -> CausalData:
        \"\"\"Build from a pandas or polars dataframe by column name.""")
sub("""            analysis.
        \"\"\"
        if not is_dataframe(data):
            raise DataError(
                "from_frame expects a pandas or polars DataFrame; \"""",
"""            analysis.
        treatment_probabilities:
            The known treatment mechanism of the design, ``P(A = a | W)``, which every fit
            then divides by in place of an estimate.  The preferred form maps each treatment
            level to the column that holds its probability, ``{"active": "p_active",
            "placebo": "p_placebo"}``.  Those columns are read here and are not covariates,
            so ``covariates=None`` does not adjust for them.  A mapping level to ``(n,)``
            array, an ``(n, K)`` array in the sorted level order, and an ``(n,)`` array of
            ``P(A = levels[1] | W)`` at two arms are also read.  With ``weights=``, the
            declaration is the mechanism of the weight-tilted law, which equals the design
            mechanism when the weights depend on ``W`` only.  See
            :mod:`cleverly.data.known_mechanism`.
        \"\"\"
        if not is_dataframe(data):
            raise DataError(
                "from_frame expects a pandas or polars DataFrame; \"""")
sub("""        claimed = set(roles.values())
        if covariates is None:""",
"""        probability_names = probability_columns(treatment_probabilities)
        absent_probabilities = [
            name for _, name in (probability_names or ()) if name not in columns
        ]
        if absent_probabilities:
            raise DataError(
                f"treatment_probabilities columns not found: {absent_probabilities}; "
                f"available: {columns}"
            )
        claimed = set(roles.values()) | {name for _, name in (probability_names or ())}
        if covariates is None:""")
sub("""            treatment_delta_name=treatment_delta,
        )

    @classmethod
    def from_arrays(""",
"""            treatment_delta_name=treatment_delta,
            treatment_probabilities=(
                treatment_probabilities
                if probability_names is None
                else {level: column_array(frame, name) for level, name in probability_names}
            ),
            probability_columns=probability_names or (),
        )

    @classmethod
    def from_arrays(""")
sub("""        strata_names: Sequence[str] | None = None,
        treatment_delta: Any = None,
    ) -> CausalData:
        \"\"\"Build from numpy arrays, mirroring ``tmle(Y, A, W, ...)`` in R.

        See :meth:`from_frame` for ``weights_type``, ``weights_estimated``,
        ``treatment_kind`` and ``treatment_delta``.  Here ``treatment_delta`` is the 0/1
        array itself, in the role of R ``drtmle``'s ``DeltaA``.
        \"\"\"""",
"""        strata_names: Sequence[str] | None = None,
        treatment_delta: Any = None,
        treatment_probabilities: Any = None,
    ) -> CausalData:
        \"\"\"Build from numpy arrays, mirroring ``tmle(Y, A, W, ...)`` in R.

        See :meth:`from_frame` for ``weights_type``, ``weights_estimated``,
        ``treatment_kind``, ``treatment_delta`` and ``treatment_probabilities``.  Here
        ``treatment_delta`` is the 0/1 array itself, in the role of R ``drtmle``'s
        ``DeltaA``, and ``treatment_probabilities`` takes the array forms only, in the role
        of R ``tmle``'s ``g1W``.
        \"\"\"
        if probability_columns(treatment_probabilities) is not None:
            raise DataError(_COLUMN_FORM_NEEDS_A_FRAME)""")
sub("""            treatment_delta=None if treatment_delta is None else np.asarray(treatment_delta),
            treatment_delta_name="DeltaA" if treatment_delta is not None else None,
        )""",
"""            treatment_delta=None if treatment_delta is None else np.asarray(treatment_delta),
            treatment_delta_name="DeltaA" if treatment_delta is not None else None,
            treatment_probabilities=treatment_probabilities,
        )""")
sub("""        treatment_delta: np.ndarray | None = None,
        treatment_delta_name: str | None = None,
    ) -> CausalData:
        n = len(outcome)""",
"""        treatment_delta: np.ndarray | None = None,
        treatment_delta_name: str | None = None,
        treatment_probabilities: Any = None,
        probability_columns: tuple[tuple[Any, str], ...] = (),
    ) -> CausalData:
        n = len(outcome)""")
sub("""        kept = set(w_names)
        retained_encodings = tuple(""",
"""        known = (
            None
            if treatment_probabilities is None
            else known_mechanism(
                treatment_probabilities,
                n=n,
                levels=levels,
                treatment_name=treatment_name,
                columns=probability_columns,
            )
        )

        kept = set(w_names)
        retained_encodings = tuple(""")
sub("""            treatment_delta_name=treatment_delta_name if recorded is not None else None,
            backend=backend,
        )""",
"""            treatment_delta_name=treatment_delta_name if recorded is not None else None,
            known_treatment=known,
            backend=backend,
        )""")
sub("""            treatment_observed=(
                None if self.treatment_observed is None else self.treatment_observed[idx]
            ),
        )

    def with_treatment(""",
"""            treatment_observed=(
                None if self.treatment_observed is None else self.treatment_observed[idx]
            ),
            known_treatment=(
                None if self.known_treatment is None else self.known_treatment.subset(idx)
            ),
        )

    def with_known_mechanism(self, treatment_probabilities: Any) -> CausalData:
        \"\"\"Return a copy that declares the treatment mechanism known.

        :meth:`cleverly.TMLE.fit` calls this when it receives ``treatment_probabilities=``
        beside a prepared container.  The column-name form needs the frame, which a
        container no longer holds, so only the array forms are read here.

        Parameters
        ----------
        treatment_probabilities : array-like or mapping
            The declaration, in one of the array forms that :meth:`from_frame` reads.

        Returns
        -------
        CausalData
            A copy whose :attr:`known_treatment` holds the validated declaration.

        Raises
        ------
        ValueError
            If this data already declares a mechanism.
        DataError
            If the declaration is malformed or names columns.
        \"\"\"
        if self.known_treatment is not None:
            raise ValueError(DECLARED_TWICE)
        if probability_columns(treatment_probabilities) is not None:
            raise DataError(_COLUMN_FORM_NEEDS_A_FRAME)
        return replace(
            self,
            known_treatment=known_mechanism(
                treatment_probabilities,
                n=self.n,
                levels=self.treatment_levels,
                treatment_name=self.treatment_name,
            ),
        )

    def with_treatment(""")
sub("""        permutes the recorded codes among the recorded rows, so the observation pattern
        is kept.
        \"\"\"""",
"""        permutes the recorded codes among the recorded rows, so the observation pattern
        is kept.

        The copy declares no known mechanism.  A permuted or simulated treatment has a
        mechanism of its own, which the declaration does not describe, so a refit on the
        copy estimates it.
        \"\"\"""")
sub("""                    "replacement treatment must keep every arm."
                )
            return replace(self, treatment=a)""", """                    "replacement treatment must keep every arm."
                )
            return replace(self, treatment=a, known_treatment=None)""")
sub("""                raise DataError("replacement treatment contains non-finite values")
            return replace(self, treatment=a)""", """                raise DataError("replacement treatment contains non-finite values")
            return replace(self, treatment=a, known_treatment=None)""")
sub("""                "not a null for the same parameter."
            )
        return replace(self, treatment=a)""", """                "not a null for the same parameter."
            )
        return replace(self, treatment=a, known_treatment=None)""")
sub("""        if self.has_intermediate:
            parts.append("intermediate=yes")""", """        if self.has_intermediate:
            parts.append("intermediate=yes")
        if self.known_treatment is not None:
            parts.append("treatment mechanism=known")""")
sub("""TreatmentKind = Literal["discrete", "continuous"]
""", """TreatmentKind = Literal["discrete", "continuous"]

#: The refusal of a second declaration of the treatment mechanism.
DECLARED_TWICE = (
    "treatment_probabilities is declared twice: on the data and at fit. Declare it once."
)
_COLUMN_FORM_NEEDS_A_FRAME = (
    "treatment_probabilities names columns, and this call has no frame to read them from. "
    "Pass the arrays, or declare the columns in CausalData.from_frame or in the fit on the "
    "frame."
)
""")
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
