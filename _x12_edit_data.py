from pathlib import Path

p = Path("src/cleverly/longitudinal/data.py")
t = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global t
    assert t.count(old) >= 1, old[:100]
    t = t.replace(old, new, count)


# ---- shared field
sub(
    '''_SHARED_FIELDS: tuple[str, ...] = (
    "baseline_names",
    "treatment_names",
    "treatment_levels",''',
    '''_SHARED_FIELDS: tuple[str, ...] = (
    "baseline_names",
    "treatment_names",
    "treatment_levels",
    "continuous_nodes",
    "treatment_components",''',
)
sub(
    '''    #: Name of the dataframe backend the data arrived in; see
    #: :attr:`cleverly.data.CausalData.backend`, which this mirrors exactly.
    backend: str | None = None
''',
    '''    #: Name of the dataframe backend the data arrived in; see
    #: :attr:`cleverly.data.CausalData.backend`, which this mirrors exactly.
    backend: str | None = None
    #: Which nodes hold a continuous dose, one flag per node.  A continuous node keeps the
    #: raw dose in :attr:`treatment`, has no :attr:`treatment_levels`, and accepts only a
    #: modified treatment policy.  Empty means that every node is categorical.
    continuous_nodes: tuple[bool, ...] = ()
    #: The columns of each node.  A node of one column holds its own name; a vector node,
    #: declared as a list of columns, is one categorical node over the observed tuples of
    #: its components (Díaz et al. 2023, Section 2: :math:`A_t` may be a vector).
    treatment_components: tuple[tuple[str, ...], ...] = ()
''',
)

# ---- from_frame signature and docs
sub(
    '''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]],
        treatment: Sequence[str],
        baseline: Sequence[str],
        time_varying: Sequence[Sequence[str]] | None = None,
        censoring: Sequence[str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
        family: str = "auto",
    ) -> LongitudinalData:''',
    '''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]],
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
    ) -> LongitudinalData:''',
)
sub(
    '''        treatment:
            Treatment column per time point, in time order.  Its length declares ``T``.''',
    '''        treatment:
            Treatment column per time point, in time order.  Its length declares ``T``.  A
            node may be a list of columns, ``[["A1a", "A1b"], ["A2a", "A2b"]]``: it is then
            one categorical node whose levels are the observed tuples of its components.''',
)
sub(
    '''        weights_estimated:
            Declare that the weights came out of a fitted model.  Changes no number; it
            makes the reports state that the intervals condition on them.
        """''',
    '''        weights_estimated:
            Declare that the weights came out of a fitted model.  Changes no number; it
            makes the reports state that the intervals condition on them.
        continuous_treatment:
            The treatment columns that hold a continuous dose.  Such a node keeps its raw
            dose, has a conditional density rather than a multinomial mechanism, and takes a
            modified treatment policy at every regimen (Díaz, Williams, Hoffman and Schenck
            2023).  A vector node's components are categorical.
        """''',
)
sub(
    '''        treatment_names = [str(name) for name in treatment]
        if not treatment_names:
            raise DataError("treatment= is empty; a longitudinal fit needs at least one node")
        n_times = len(treatment_names)''',
    '''        components: list[tuple[str, ...]] = []
        for node in treatment:
            if isinstance(node, str):
                components.append((node,))
            else:
                block = tuple(str(name) for name in node)
                if not block:
                    raise DataError("a vector treatment node needs at least one column")
                components.append(block)
        treatment_names = ["+".join(block) for block in components]
        if not treatment_names:
            raise DataError("treatment= is empty; a longitudinal fit needs at least one node")
        n_times = len(treatment_names)
        flat_treatment = [name for block in components for name in block]
        continuous_names = [str(name) for name in continuous_treatment]
        unknown_continuous = sorted(set(continuous_names) - set(flat_treatment))
        if unknown_continuous:
            raise DataError(
                f"continuous_treatment= names {unknown_continuous}, which are not treatment "
                f"columns; the treatment columns are {flat_treatment}"
            )
        for block in components:
            if len(block) > 1 and set(block) & set(continuous_names):
                raise DataError(
                    f"node {'+'.join(block)!r} is a vector with continuous components "
                    f"{sorted(set(block) & set(continuous_names))!r}. A vector node is one "
                    "categorical node over the tuples of its components; the density ratio "
                    "of a vector policy on a continuous component needs a joint density, "
                    "which this version does not estimate. Declare the continuous component "
                    "as its own node, or collapse it into categories"
                )''',
)
sub(
    '''        baseline_names = [str(name) for name in baseline]
        wanted = [*outcome_names, *treatment_names, *censor_names, *baseline_names]''',
    '''        baseline_names = [str(name) for name in baseline]
        wanted = [*outcome_names, *flat_treatment, *censor_names, *baseline_names]''',
)
sub(
    '''            treatment=np.column_stack(
                [column_array(frame, name, dtype=object) for name in treatment_names]
            ),
            treatment_names=treatment_names,''',
    '''            treatment=np.column_stack(
                [_node_column(frame, block) for block in components]
            ),
            treatment_names=treatment_names,
            continuous_nodes=tuple(block[0] in continuous_names for block in components),
            treatment_components=tuple(components),''',
)
sub(
    '''        outcome_name: str,
        family: str,
        backend: str | None,
    ) -> LongitudinalData:
        survival = event is not None''',
    '''        outcome_name: str,
        family: str,
        backend: str | None,
        continuous_nodes: Sequence[bool] = (),
        treatment_components: Sequence[Sequence[str]] = (),
    ) -> LongitudinalData:
        survival = event is not None''',
)
sub(
    '''            arms = raw_treatment[:, time - 1]
            at_this_node = at_risk[:, time - 1]
            _check_presence(arms, at_this_node, str(name))
            codes_at_node, levels = _encode_node_treatment(arms[at_this_node], str(name))
            a[at_this_node, time - 1] = codes_at_node
            level_sets.append(levels)''',
    '''            arms = raw_treatment[:, time - 1]
            at_this_node = at_risk[:, time - 1]
            _check_presence(arms, at_this_node, str(name))
            if continuous_nodes and continuous_nodes[time - 1]:
                a[at_this_node, time - 1] = _continuous_dose(arms[at_this_node], str(name))
                level_sets.append(())
                continue
            codes_at_node, levels = _encode_node_treatment(arms[at_this_node], str(name))
            a[at_this_node, time - 1] = codes_at_node
            level_sets.append(levels)''',
)
sub(
    '''            dropped_covariates=tuple(dropped),
            backend=backend,
        )

    # ------------------------------------------------------------- properties''',
    '''            dropped_covariates=tuple(dropped),
            backend=backend,
            continuous_nodes=(
                tuple(bool(flag) for flag in continuous_nodes) if any(continuous_nodes) else ()
            ),
            treatment_components=(
                tuple(tuple(block) for block in treatment_components)
                if any(len(block) > 1 for block in treatment_components)
                else ()
            ),
        )

    # ------------------------------------------------------------- properties''',
)
sub(
    '''    @property
    def n_times(self) -> int:
        """Number of treatment nodes, ``T``."""
        return int(self.treatment.shape[1])''',
    '''    @property
    def n_times(self) -> int:
        """Number of treatment nodes, ``T``."""
        return int(self.treatment.shape[1])

    def is_continuous_node(self, time: int) -> bool:
        """Whether node ``time``, counted from one, holds a continuous dose.

        Parameters
        ----------
        time : int
            The treatment node, counted from one.

        Returns
        -------
        bool
            ``True`` for a node declared in ``continuous_treatment=``.
        """
        return bool(self.continuous_nodes) and self.continuous_nodes[time - 1]

    @property
    def has_continuous_node(self) -> bool:
        """Whether any node holds a continuous dose."""
        return any(self.continuous_nodes)''',
)

# ---- observed labels and the policy frame read a dose as itself
sub(
    '''        codes = self.treatment[:, time - 1]
        present = ~np.isnan(codes)
        levels = np.empty(len(self.treatment_levels[time - 1]), dtype=object)''',
    '''        codes = self.treatment[:, time - 1]
        present = ~np.isnan(codes)
        if self.is_continuous_node(time):
            doses = np.asarray(codes, dtype=object)
            doses[~present] = None
            return doses
        levels = np.empty(len(self.treatment_levels[time - 1]), dtype=object)''',
)
sub(
    '''        for node in range(1, time):
            codes = np.nan_to_num(self.treatment[:, node - 1], nan=0.0).astype(np.int64)
            levels = np.empty(len(self.treatment_levels[node - 1]), dtype=object)
            levels[:] = list(self.treatment_levels[node - 1])
            payload[self.treatment_names[node - 1]] = levels[codes]
        return self.frame_like(payload)''',
    '''        for node in range(1, time):
            if self.is_continuous_node(node):
                payload[self.treatment_names[node - 1]] = np.nan_to_num(
                    self.treatment[:, node - 1], nan=0.0
                )
                continue
            codes = np.nan_to_num(self.treatment[:, node - 1], nan=0.0).astype(np.int64)
            levels = np.empty(len(self.treatment_levels[node - 1]), dtype=object)
            levels[:] = list(self.treatment_levels[node - 1])
            payload[self.treatment_names[node - 1]] = levels[codes]
        return self.frame_like(payload)''',
)
sub(
    '''        for t in range(1, last + 1):
            if plan is None:
                codes = np.nan_to_num(self.treatment[:, t - 1], nan=0.0)
            else:
                codes = plan[:, t - 1]
            columns.append(arm_indicators(codes, len(self.treatment_levels[t - 1])))
        return np.hstack(columns)''',
    '''        for t in range(1, last + 1):
            if plan is None:
                codes = np.nan_to_num(self.treatment[:, t - 1], nan=0.0)
            else:
                codes = np.nan_to_num(plan[:, t - 1], nan=0.0)
            if self.is_continuous_node(t):
                # A dose enters as itself, one column, as a point treatment's dose does.
                columns.append(np.asarray(codes, dtype=float).reshape(-1, 1))
                continue
            columns.append(arm_indicators(codes, len(self.treatment_levels[t - 1])))
        return np.hstack(columns)''',
)
sub(
    '''        encoded = np.zeros((self.n, self.n_times), dtype=float)
        for time, levels in enumerate(self.treatment_levels, start=1):
            reachable = self.uncensored_through(time - 1) & self.event_free_through(time - 1)
            column = raw[:, time - 1]''',
    '''        encoded = np.zeros((self.n, self.n_times), dtype=float)
        for time, levels in enumerate(self.treatment_levels, start=1):
            reachable = self.uncensored_through(time - 1) & self.event_free_through(time - 1)
            column = raw[:, time - 1]
            if self.is_continuous_node(time):
                # A continuous node is assigned by a policy, which reads the observed dose,
                # so the plan's column is that dose.
                encoded[reachable, time - 1] = np.asarray(column[reachable], dtype=float)
                continue''',
)
# ---- the remedy text and the many-values warning
sub(
    '''_TOO_MANY_LEVELS_REMEDY = (
    "Collapse the levels into the arms you actually want to report. A continuous "
    "longitudinal dose needs a modified treatment policy, with a conditional density of "
    "the dose at every node, and LTMLE does not estimate it yet (docs/roadmap.md X12)."
)''',
    '''_TOO_MANY_LEVELS_REMEDY = (
    "Collapse the levels into the arms you actually want to report, or declare the node a "
    "continuous dose with continuous_treatment=[...] and fit a modified treatment policy at "
    "it, such as Shift(0.5, cap=...)."
)''',
)
sub(
    '''            "is a dose whose spacing matters, collapse it into the arms you want to "
            "contrast -- LTMLE does not yet estimate a modified treatment policy on a "
            "continuous longitudinal dose (docs/roadmap.md X12).",''',
    '''            "is a dose whose spacing matters, declare it with continuous_treatment=[...] "
            "and fit a modified treatment policy at it.",''',
)
sub(
    '''def _prefix_all(indicator: BoolArray) -> BoolArray:''',
    '''def _node_column(frame: Any, block: Sequence[str]) -> Any:
    """One node's raw values: the column itself, or the tuple of a vector node's columns."""
    if len(block) == 1:
        return column_array(frame, block[0], dtype=object)
    parts = [column_array(frame, name, dtype=object) for name in block]
    out = np.empty(len(parts[0]), dtype=object)
    for row in range(out.size):
        values = tuple(part[row] for part in parts)
        out[row] = None if any(not _categorical_value_is_present(v) for v in values) else values
    return out


def _continuous_dose(values: Any, name: str) -> FloatArray:
    """A continuous node's dose on the rows that hold one, refusing a non-number."""
    try:
        dose = np.asarray(values, dtype=float)
    except (TypeError, ValueError) as error:
        raise DataError(
            f"treatment node {name!r} is declared continuous but holds a value that is not a "
            "number"
        ) from error
    if not np.all(np.isfinite(dose)):
        raise DataError(f"treatment node {name!r} is declared continuous but holds a non-finite dose")
    return dose


def _prefix_all(indicator: BoolArray) -> BoolArray:''',
)
p.write_text(t, encoding="utf-8")
print("ok")
