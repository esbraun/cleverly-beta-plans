from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


D = "src/cleverly/longitudinal/data.py"
edit(
    D,
    """        weights_type: str = "probability",
        weights_estimated: bool = False,
    ) -> LongitudinalData:
        r\"\"\"Build a point-treatment survival container from one time and one event column.""",
    """        weights_type: str = "probability",
        weights_estimated: bool = False,
        continuous_treatment: bool = False,
    ) -> LongitudinalData:
        r\"\"\"Build a point-treatment survival container from one time and one event column.""",
)
edit(
    D,
    """        An event and a censoring at one grid time are ordered event first, as ``survtmle``
        orders them.  A censoring time strictly between two grid times is refused: it
        cannot be ordered against the events of its interval.
""",
    """        An event and a censoring at one grid time are ordered event first, as ``survtmle``
        orders them.  A censoring time strictly between two grid times is refused: it
        cannot be ordered against the events of its interval.

        A grid time before which no follower of a regimen had the event is not refused.
        The regression of such a node is zero, its maximum-likelihood hazard, so the risk
        there is zero with an interval of width zero.  Declare ``horizons=`` at grid times
        where each arm has events, or a coarser grid, to report only informative times.
""",
)
edit(
    D,
    """        weights_estimated : bool
            Declare that the weights came out of a fitted model.

        Returns
        -------
        LongitudinalData
            A held survival container with :attr:`time_grid` set.""",
    """        weights_estimated : bool
            Declare that the weights came out of a fitted model.
        continuous_treatment : bool
            Declare the treatment a continuous dose.  Node 1 then has a conditional density,
            and a regimen is a modified treatment policy, as ``continuous_treatment=`` on
            :meth:`from_frame` declares.

        Returns
        -------
        LongitudinalData
            A held survival container with :attr:`time_grid` set.""",
)
edit(
    D,
    """            continuous_nodes=(),
            treatment_held=True,
            time_grid=grid_values,""",
    """            continuous_nodes=(True,) * n_times if continuous_treatment else (),
            treatment_held=True,
            time_grid=grid_values,""",
)
# column naming (#8): node k's indicator is 1{C >= g_k}
edit(
    D,
    """        censoring_names = [f"{time}>{g}" for g in stamp]""",
    """        # Node k's indicator is 1{C >= g_k}: a unit censored at g_k is observed through k.
        censoring_names = [f"{time}>={g}" for g in stamp]""",
)

S = "src/cleverly/study.py"
edit(
    S,
    """    weights_estimated : bool
        Whether the supplied weights were estimated from these data.
    time_varying : None
        Not accepted.  One row per unit holds no covariate measured after baseline, so any
        other value raises :class:`TypeError`.
""",
    """    weights_estimated : bool
        Whether the supplied weights were estimated from these data.
    time_varying : None
        Not accepted.  One row per unit holds no covariate measured after baseline, so any
        other value raises :class:`TypeError`.
    continuous_treatment : bool
        Whether the treatment is a continuous dose.  A regimen is then a modified treatment
        policy at baseline.
""",
)
edit(
    S,
    """    weights_estimated: bool = False
    time_varying: None = None

    def __post_init__(self) -> None:
        if self.time_varying is not None:""",
    """    weights_estimated: bool = False
    time_varying: None = None
    continuous_treatment: bool = False

    def __post_init__(self) -> None:
        if self.time_varying is not None:""",
)
edit(
    S,
    """            weights_type=self.weights_type,
            weights_estimated=self.weights_estimated,
        )

    def _check_prepared(self, data: LongitudinalData) -> None:""",
    """            weights_type=self.weights_type,
            weights_estimated=self.weights_estimated,
            continuous_treatment=self.continuous_treatment,
        )

    def _check_prepared(self, data: LongitudinalData) -> None:""",
)
edit(
    S,
    """            ("weights_estimated", self.weights_estimated, data.weight_spec.estimated),
        )
        for role, declared, held in expected:
            if declared != held:
                raise DataError(
                    f"the supplied LongitudinalData was built with {role}={held!r}, but this "
                    f"design declares {role}={declared!r}; build the data from this design, "
                    "or correct the design"
                )
        if self.grid is not None and tuple(self.grid) != data.time_grid:
            raise DataError(
                f"the supplied LongitudinalData was built with grid={data.time_grid!r}, but "
                f"this design declares grid={self.grid!r}"
            )
""",
    """            ("weights_estimated", self.weights_estimated, data.weight_spec.estimated),
            ("continuous_treatment", self.continuous_treatment, data.is_continuous_node(1)),
        )
        for role, declared, held in expected:
            if declared != held:
                raise DataError(
                    f"the supplied LongitudinalData was built with {role}={held!r}, but this "
                    f"design declares {role}={declared!r}; build the data from this design, "
                    "or correct the design"
                )
        grid = self.grid if self.grid is not None else _default_grid(data)
        if tuple(grid) != data.time_grid:
            declared_grid = "the default grid " if self.grid is None else ""
            raise DataError(
                f"the supplied LongitudinalData was built with grid={data.time_grid!r}, but "
                f"this design declares {declared_grid}grid={tuple(grid)!r}"
            )
        if self.causes is not None:
            labels = tuple(self.causes[code] for code in sorted(self.causes))
            declared_causes = (labels, tuple(sorted(self.causes)))
            held_causes = (tuple(data.cause_labels), tuple(data.event_codes))
        else:
            declared_causes = held_causes = ((), ())
            if data.cause_labels:
                held_causes = (tuple(data.cause_labels), tuple(data.event_codes))
                declared_causes = (
                    tuple(str(code) for code in data.event_codes),
                    tuple(data.event_codes),
                )
        if declared_causes != held_causes:
            raise DataError(
                f"the supplied LongitudinalData was built with causes "
                f"{dict(zip(held_causes[1], held_causes[0], strict=True))!r}, but this design "
                f"declares causes={self.causes!r}; build the data from this design, or correct "
                "the design"
            )
""",
)
