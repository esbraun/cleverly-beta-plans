from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "longitudinal/data.py",
    [
        (
            """        weights_estimated: bool = False,
        continuous_treatment: bool = False,
    ) -> LongitudinalData:
        r\"\"\"Build a point-treatment survival container from one time and one event column.
""",
            """        weights_estimated: bool = False,
        continuous_treatment: bool = False,
        treatment_probabilities: Mapping[Any, str] | None = None,
    ) -> LongitudinalData:
        r\"\"\"Build a point-treatment survival container from one time and one event column.
""",
        ),
        (
            """            Declare the treatment a continuous dose.  Node 1 then has a conditional density,
            and a regimen is a modified treatment policy, as ``continuous_treatment=`` on
            :meth:`from_frame` declares.

        Returns
        -------
        LongitudinalData
            A held survival container with :attr:`time_grid` set.
""",
            """            Declare the treatment a continuous dose.  Node 1 then has a conditional density,
            and a regimen is a modified treatment policy, as ``continuous_treatment=`` on
            :meth:`from_frame` declares.
        treatment_probabilities : mapping of level to str, or None
            The known baseline treatment mechanism: each treatment level mapped to the
            column that holds :math:`P(A = \\text{level} \\mid W)`.  The fit then divides by
            these probabilities at the decision node and fits no treatment learner, as
            :attr:`known_mechanisms` describes.  The columns are not covariates.  Arrays go
            to :meth:`cleverly.longitudinal.LTMLE.fit`.

        Returns
        -------
        LongitudinalData
            A held survival container with :attr:`time_grid` set.
""",
        ),
        (
            """            If a time is missing, not finite or at or below zero; if ``grid=None`` and a
            time is not an integer; if an event code is missing, negative, not an integer
            or not named by ``causes``; if a cause has no event at or before :math:`g_K`;
            or if a censoring time lies strictly between two grid times.
""",
            """            If a time is missing, not finite or at or below zero; if ``grid=None`` and a
            time is not an integer; if an event code is missing, negative, not an integer
            or not named by ``causes``; if a cause has no event at or before :math:`g_K`;
            if a censoring time lies strictly between two grid times; or if
            ``treatment_probabilities`` is not a mapping of levels to columns.
""",
        ),
        (
            """        wanted = [str(time), str(event), str(treatment), *baseline_names]
        if id is not None:
            wanted.append(id)
        if weights is not None:
            wanted.append(str(weights))
        missing = [name for name in wanted if name not in columns]
        if missing:
            raise DataError(f"columns not found in the frame: {missing}; available: {columns}")
        _refuse_duplicates(wanted)
""",
            """        wanted = [str(time), str(event), str(treatment), *baseline_names]
        if id is not None:
            wanted.append(id)
        if weights is not None:
            wanted.append(str(weights))
        known_columns: tuple[tuple[Any, str], ...] = ()
        if treatment_probabilities is not None:
            pairs = probability_columns(treatment_probabilities)
            if pairs is None:
                raise DataError(
                    "from_time_to_event takes treatment_probabilities as a mapping from each "
                    "treatment level to the column that holds its probability. Put the "
                    "probabilities in the frame, or pass the arrays to "
                    "LTMLE.fit(treatment_probabilities=)."
                )
            known_columns = pairs
        probability_names = [name for _, name in known_columns]
        missing = [name for name in [*wanted, *probability_names] if name not in columns]
        if missing:
            raise DataError(f"columns not found in the frame: {missing}; available: {columns}")
        _refuse_duplicates(wanted)
        overlap = sorted(set(probability_names) & set(wanted))
        if overlap:
            raise DataError(f"columns {overlap} are used both as a role and as a known probability")
""",
        ),
        (
            """        raw = column_array(frame, str(treatment), dtype=object)
        return cls._build(
            outcome=None,
            event=event_blocks,""",
            """        raw = column_array(frame, str(treatment), dtype=object)
        built = cls._build(
            outcome=None,
            event=event_blocks,""",
        ),
        (
            """            time_grid=grid_values,
            time_name=str(time),
            event_name=str(event),
            event_codes=tuple(int(code) for code in code_of_cause),
        )
""",
            """            time_grid=grid_values,
            time_name=str(time),
            event_name=str(event),
            event_codes=tuple(int(code) for code in code_of_cause),
        )
        if not known_columns:
            return built
        node = str(treatment)
        return built._declare_known(
            treatment_probabilities={
                node: {level: column_array(frame, name) for level, name in known_columns}
            },
            censoring_probabilities=None,
            treatment_columns={node: known_columns},
        )
""",
        ),
    ],
)

edit(
    "study.py",
    [
        (
            """    continuous_treatment : bool
        Whether the treatment is a continuous dose.  A regimen is then a modified treatment
        policy at baseline.

    Attributes
    ----------
    outcome : str
""",
            """    continuous_treatment : bool
        Whether the treatment is a continuous dose.  A regimen is then a modified treatment
        policy at baseline.
    treatment_probabilities : mapping of level to str, or None
        The known baseline treatment mechanism of a randomized design: each treatment level
        mapped to the column that holds :math:`P(A = \\text{level} \\mid W)`.  The fit then
        divides by these probabilities and fits no treatment learner.  A design names
        columns, so the array forms of :meth:`cleverly.longitudinal.LTMLE.fit` are refused
        here.

    Attributes
    ----------
    outcome : str
""",
        ),
        (
            """    time_varying: None = None
    continuous_treatment: bool = False

    def __post_init__(self) -> None:
        if self.time_varying is not None:""",
            """    time_varying: None = None
    continuous_treatment: bool = False
    treatment_probabilities: Any = None

    def __post_init__(self) -> None:
        if self.treatment_probabilities is not None:
            columns = probability_columns(self.treatment_probabilities)
            if columns is None:
                raise DataError(
                    "TimeToEvent(treatment_probabilities=) maps each treatment level to the "
                    "column that holds its probability, as every other design field names "
                    "columns. Put the probabilities in the frame, or pass the arrays to "
                    "LTMLE.fit(treatment_probabilities=)."
                )
            object.__setattr__(self, "treatment_probabilities", columns)
        if self.time_varying is not None:""",
        ),
        (
            """            weights_estimated=self.weights_estimated,
            continuous_treatment=self.continuous_treatment,
        )

    def _check_prepared(self, data: LongitudinalData) -> None:
        \"\"\"Reconcile an already-built container with the roles this design declares.\"\"\"
        expected: tuple[tuple[str, Any, Any], ...] = (
            ("time", self.time, data.time_name),""",
            """            weights_estimated=self.weights_estimated,
            continuous_treatment=self.continuous_treatment,
            treatment_probabilities=(
                None if self.treatment_probabilities is None else dict(self.treatment_probabilities)
            ),
        )

    def _check_prepared(self, data: LongitudinalData) -> None:
        \"\"\"Reconcile an already-built container with the roles this design declares.\"\"\"
        held_columns = dict(_held_node_columns(data) or ()).get(self.treatment)
        expected: tuple[tuple[str, Any, Any], ...] = (
            ("treatment_probabilities", self.treatment_probabilities, held_columns),
            ("time", self.time, data.time_name),""",
        ),
    ],
)
print("ok")
