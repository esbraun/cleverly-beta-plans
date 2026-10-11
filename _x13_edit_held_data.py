from pathlib import Path

p = Path("src/cleverly/longitudinal/data.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old))
    s = s.replace(old, new)


sub('''    "dropped_covariates",
    "backend",
)
''', '''    "dropped_covariates",
    "backend",
    "treatment_held",
    "time_grid",
    "time_name",
    "event_name",
)
''')

sub('''    #: The columns of each node.  A node of one column holds its own name; a vector node,
    #: declared as a list of columns, is one categorical node over the observed tuples of
    #: its components (Díaz et al. 2023, Section 2: :math:`A_t` may be a vector).
    treatment_components: tuple[tuple[str, ...], ...] = ()
''', '''    #: The columns of each node.  A node of one column holds its own name; a vector node,
    #: declared as a list of columns, is one categorical node over the observed tuples of
    #: its components (Díaz et al. 2023, Section 2: :math:`A_t` may be a vector).
    treatment_components: tuple[tuple[str, ...], ...] = ()
    #: Whether the design has **one baseline treatment decision held over every node**.
    #: Declared by passing ``treatment=`` as one column name.  Node 1 is the decision.
    #: Every later node is an *identity node*: :attr:`treatment` carries the observed node-1
    #: value there on the rows still in the study, its mechanism factor is exactly one, it
    #: fits no model, it adds no block to any design, and a regimen is resolved on node 1
    #: alone.  :attr:`treatment_names` then has one entry, for the decision, and
    #: :attr:`treatment_levels` and :attr:`continuous_nodes` repeat node 1's entry per node.
    treatment_held: bool = False
    #: The grid times :math:`g_1 < \\dots < g_K` of a container built from one time and one
    #: event column (:meth:`from_time_to_event`), and ``None`` on the wide path.  Node
    #: :math:`k` covers the interval :math:`(g_{k-1}, g_k]`, with :math:`g_0 = 0`.
    time_grid: tuple[float, ...] | None = None
    #: The time column of a container built by :meth:`from_time_to_event`, else ``None``.
    time_name: str | None = None
    #: The event-code column of a container built by :meth:`from_time_to_event`, else ``None``.
    event_name: str | None = None
''')

# ---- from_frame signature and docs
sub('''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]],
        treatment: Sequence[str | Sequence[str]],
        baseline: Sequence[str],
        time_varying: Sequence[Sequence[str]] | None = None,
        censoring: Sequence[str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
    ) -> LongitudinalData:
        """Build from one wide dataframe: a row per unit, a column per node.
''', '''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]],
        treatment: str | Sequence[str | Sequence[str]],
        baseline: Sequence[str],
        time_varying: Sequence[Sequence[str]] | None = None,
        censoring: Sequence[str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
    ) -> LongitudinalData:
        """Build from one wide dataframe: a row per unit, a column per node.
''')
sub('''        treatment:
            Treatment column per time point, in time order.  Its length declares ``T``.  A
            node may be a list of columns, ``[["A1a", "A1b"], ["A2a", "A2b"]]``: it is then
            one categorical node whose levels are the observed tuples of its components.
''', '''        treatment:
            Treatment column per time point, in time order.  Its length declares ``T``.  A
            node may be a list of columns, ``[["A1a", "A1b"], ["A2a", "A2b"]]``: it is then
            one categorical node whose levels are the observed tuples of its components.
            One column name, ``treatment="A"``, declares **one baseline decision held over
            every node** (:attr:`treatment_held`).  ``T`` then comes from the survival
            outcome, else from ``censoring=``, else from ``time_varying=``, else it is one.
''')
sub('''        if not is_dataframe(data):
            raise DataError("LongitudinalData.from_frame expects a pandas or polars DataFrame")
        frame = as_frame(data)
        columns = list(frame.columns)

        components: list[tuple[str, ...]] = []
        for node in treatment:
            if isinstance(node, str):
                components.append((node,))
            else:
                node_columns = tuple(str(name) for name in node)
                if not node_columns:
                    raise DataError("a vector treatment node needs at least one column")
                components.append(node_columns)
        treatment_names = ["+".join(node_block) for node_block in components]
        if not treatment_names:
            raise DataError("treatment= is empty; a longitudinal fit needs at least one node")
        n_times = len(treatment_names)
        flat_treatment = [name for node_block in components for name in node_block]
''', '''        if not is_dataframe(data):
            raise DataError("LongitudinalData.from_frame expects a pandas or polars DataFrame")
        frame = as_frame(data)
        columns = list(frame.columns)

        held = isinstance(treatment, str)
        components: list[tuple[str, ...]] = []
        if held:
            decision = str(treatment)
            components = [(decision,)] * _held_node_count(decision, outcome, censoring, time_varying)
            treatment_names = [decision]
            flat_treatment = [decision]
        else:
            for node in treatment:
                if isinstance(node, str):
                    components.append((node,))
                else:
                    node_columns = tuple(str(name) for name in node)
                    if not node_columns:
                        raise DataError("a vector treatment node needs at least one column")
                    components.append(node_columns)
            treatment_names = ["+".join(node_block) for node_block in components]
            if not treatment_names:
                raise DataError("treatment= is empty; a longitudinal fit needs at least one node")
            flat_treatment = [name for node_block in components for name in node_block]
        n_times = len(components)
''')
sub('''            family=family,
            backend=backend_of(frame),
        )

    @classmethod
    def _build(''', '''            family=family,
            backend=backend_of(frame),
            treatment_held=held,
        )

    @classmethod
    def _build(''')
sub('''        continuous_nodes: Sequence[bool] = (),
        treatment_components: Sequence[Sequence[str]] = (),
    ) -> LongitudinalData:
        survival = event is not None''', '''        continuous_nodes: Sequence[bool] = (),
        treatment_components: Sequence[Sequence[str]] = (),
        treatment_held: bool = False,
        time_grid: Sequence[float] | None = None,
        time_name: str | None = None,
        event_name: str | None = None,
    ) -> LongitudinalData:
        survival = event is not None''')
sub('''        a = np.full((n, n_times), np.nan)
        level_sets: list[tuple[object, ...]] = []
        for time, name in enumerate(treatment_names, start=1):
            # Named apart from the ``column`` index and ``values`` matrix of the block
            # loop above: mypy unifies a name's type across the whole function body, so
            # reusing either here is an error rather than a shadow.
            arms = raw_treatment[:, time - 1]
            at_this_node = at_risk[:, time - 1]
            _check_presence(arms, at_this_node, str(name))''', '''        a = np.full((n, n_times), np.nan)
        level_sets: list[tuple[object, ...]] = []
        for time in range(1, n_times + 1):
            name = treatment_names[0 if treatment_held else time - 1]
            # Named apart from the ``column`` index and ``values`` matrix of the block
            # loop above: mypy unifies a name's type across the whole function body, so
            # reusing either here is an error rather than a shadow.
            arms = raw_treatment[:, time - 1]
            at_this_node = at_risk[:, time - 1]
            if treatment_held and time > 1:
                # An identity node: the decision's own value, on the rows still in the
                # study.  Its column is a copy of the decision column, so it has no
                # presence of its own to check.
                a[at_this_node, time - 1] = a[at_this_node, 0]
                level_sets.append(level_sets[0])
                continue
            _check_presence(arms, at_this_node, str(name))''')
sub('''            treatment_components=(
                tuple(tuple(block) for block in treatment_components)
                if any(len(block) > 1 for block in treatment_components)
                else ()
            ),
        )
''', '''            treatment_components=(
                tuple(tuple(block) for block in treatment_components)
                if any(len(block) > 1 for block in treatment_components)
                else ()
            ),
            treatment_held=bool(treatment_held),
            time_grid=None if time_grid is None else tuple(float(g) for g in time_grid),
            time_name=time_name,
            event_name=event_name,
        )
''')
sub('''    @property
    def n_times(self) -> int:
        """Number of treatment nodes, ``T``."""
        return int(self.treatment.shape[1])
''', '''    @property
    def n_times(self) -> int:
        """Number of treatment nodes, ``T``."""
        return int(self.treatment.shape[1])

    @property
    def n_decisions(self) -> int:
        """Number of treatment decisions: one on a held design, else :attr:`n_times`."""
        return 1 if self.treatment_held else self.n_times

    def decision_name(self, time: int) -> str:
        """The treatment column that decides node ``time``, counted from one.

        Parameters
        ----------
        time : int
            The treatment node, counted from one.

        Returns
        -------
        str
            The node's own column, or the baseline column at every node of a held design.
        """
        return self.treatment_names[0 if self.treatment_held else time - 1]

    def is_held_node(self, time: int) -> bool:
        """Whether node ``time``, counted from one, is an identity node of a held design.

        Parameters
        ----------
        time : int
            The treatment node, counted from one.

        Returns
        -------
        bool
            ``True`` at every node after the first on a held design.
        """
        return self.treatment_held and time > 1
''')
sub('''        return (*self.history_names(time), *self.treatment_names[: time - 1])
''', '''        return (*self.history_names(time), *self.treatment_names[: min(time - 1, self.n_decisions)])
''')
sub('''        for node in range(1, time):
            if self.is_continuous_node(node):
                payload[self.treatment_names[node - 1]] = np.nan_to_num(''', '''        for node in range(1, min(time, self.n_decisions + 1)):
            if self.is_continuous_node(node):
                payload[self.treatment_names[node - 1]] = np.nan_to_num(''')
sub('''        columns = [self.covariate_history(time)]
        last = time if include_current else time - 1
        plan = None if treatment is None else assignment_matrix(treatment, self.n, self.n_times)
        for t in range(1, last + 1):
            if plan is None:''', '''        columns = [self.covariate_history(time)]
        last = time if include_current else time - 1
        plan = None if treatment is None else assignment_matrix(treatment, self.n, self.n_times)
        for t in range(1, last + 1):
            if self.is_held_node(t):
                # One block per *decision*: an identity node repeats node 1, so it adds
                # nothing the node-1 block does not already hold.
                continue
            if plan is None:''')
sub('''        raw = np.asarray(assignment, dtype=object)
        if raw.ndim == 1:
            if raw.shape[0] != self.n_times:
                raise DataError(
                    f"regimen {label!r} assigns {raw.shape[0]} arm(s) but the data has "
                    f"{self.n_times} treatment node(s)"
                )
            raw = np.broadcast_to(raw, (self.n, self.n_times))
        if raw.shape != (self.n, self.n_times):
            raise DataError(
                f"regimen {label!r} produced assignments with shape {raw.shape}; expected "
                f"({self.n}, {self.n_times})"
            )

        encoded = np.zeros((self.n, self.n_times), dtype=float)
        for time, levels in enumerate(self.treatment_levels, start=1):
            reachable = self.uncensored_through(time - 1) & self.event_free_through(time - 1)''', '''        raw = np.asarray(assignment, dtype=object)
        width = self.n_decisions
        if raw.ndim == 1:
            if raw.shape[0] != width:
                raise DataError(
                    f"regimen {label!r} assigns {raw.shape[0]} arm(s) but the data has "
                    f"{width} treatment decision(s)"
                )
            raw = np.broadcast_to(raw, (self.n, width))
        if raw.shape != (self.n, width):
            raise DataError(
                f"regimen {label!r} produced assignments with shape {raw.shape}; expected "
                f"({self.n}, {width})"
            )

        encoded = np.zeros((self.n, self.n_times), dtype=float)
        for time in range(self.n_decisions + 1, self.n_times + 1):
            # An identity node's plan value is the observed decision, on the rows still in
            # the study, so a unit follows the plan there exactly when it followed node 1.
            reachable = self.uncensored_through(time - 1) & self.event_free_through(time - 1)
            encoded[reachable, time - 1] = self.treatment[reachable, time - 1]
        for time, levels in enumerate(self.treatment_levels[: self.n_decisions], start=1):
            reachable = self.uncensored_through(time - 1) & self.event_free_through(time - 1)''')
sub('''                    raise DataError(
                        f"treatment column {self.treatment_names[time - 1]!r} has a "''', '''                    raise DataError(
                        f"treatment column {self.decision_name(time)!r} has a "''')
sub('''                    f"regimen {label!r} assigns {value!r} at time {time}; treatment "
                    f"column {self.treatment_names[time - 1]!r} has levels "''', '''                    f"regimen {label!r} assigns {value!r} at time {time}; treatment "
                    f"column {self.decision_name(time)!r} has levels "''')
sub('''        if self.cluster is not None:
            parts.append(f"clusters={self.n_clusters}")
        if self.is_weighted:''', '''        if self.treatment_held:
            parts.append(f"held={self.treatment_names[0]!r}")
        if self.cluster is not None:
            parts.append(f"clusters={self.n_clusters}")
        if self.is_weighted:''')
sub('''def _encode_node_treatment(values: Any, name: str) -> tuple[FloatArray, tuple[object, ...]]:''', '''def _held_node_count(
    name: str,
    outcome: Any,
    censoring: Sequence[str] | None,
    time_varying: Sequence[Sequence[str]] | None,
) -> int:
    """The node count of a held design, read from the per-node arguments.

    A survival outcome gives one node per event column.  An end-of-study outcome takes the
    count from ``censoring=``, else from ``time_varying=``, else it is one.  Every per-node
    argument that is given must agree, because the decision is held over the same nodes.
    """
    counts: list[tuple[str, int]] = []
    if isinstance(outcome, Mapping):
        blocks = [list(block) for block in outcome.values()]
        if blocks:
            counts.append(("outcome", len(blocks[0])))
    elif not isinstance(outcome, str):
        counts.append(("outcome", len(list(outcome))))
    if censoring is not None:
        counts.append(("censoring=", len(list(censoring))))
    if time_varying is not None:
        counts.append(("time_varying=", len(list(time_varying))))
    if len({count for _, count in counts}) > 1:
        given = ", ".join(f"{role} gives {count}" for role, count in counts)
        raise DataError(
            f"treatment={name!r} is one baseline decision held over every node, and the nodes "
            f"are counted from the other columns: {given}. Give every per-node argument the "
            "same length"
        )
    return counts[0][1] if counts else 1


def _encode_node_treatment(values: Any, name: str) -> tuple[FloatArray, tuple[object, ...]]:''')
p.write_bytes(s.encode("utf-8"))
