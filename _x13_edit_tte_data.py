from pathlib import Path

p = Path("src/cleverly/longitudinal/data.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old))
    s = s.replace(old, new)


sub('''    "time_name",
    "event_name",
)
''', '''    "time_name",
    "event_name",
    "event_codes",
)
''')
sub('''    #: The event-code column of a container built by :meth:`from_time_to_event`, else ``None``.
    event_name: str | None = None
''', '''    #: The event-code column of a container built by :meth:`from_time_to_event`, else ``None``.
    event_name: str | None = None
    #: The event code of each absorbing cause, in :attr:`cause_labels` order (``(1,)`` for a
    #: single event), on a container built by :meth:`from_time_to_event`.  Empty otherwise.
    event_codes: tuple[int, ...] = ()
''')

sub('''    @classmethod
    def _build(
        cls,''', '''    @classmethod
    def from_time_to_event(
        cls,
        data: Any,
        *,
        time: str,
        event: str,
        treatment: str,
        baseline: Sequence[str],
        grid: Sequence[float] | None = None,
        causes: Mapping[int, str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
    ) -> LongitudinalData:
        """Build a point-treatment survival container from one time and one event column.

        The frame holds one row per unit: a follow-up time, an event code (``0`` for
        censored), one baseline treatment and the baseline covariates.  The time is binned
        onto a grid :math:`0 = g_0 < g_1 < \\dots < g_K`, and node :math:`k` covers
        :math:`(g_{k-1}, g_k]`.  The treatment is one decision held over every node, as
        ``treatment="A"`` declares on :meth:`from_frame`.

        The rules follow the visit structure of Benkeser, Carone and Gilbert (2018,
        Section 2.1):

        ==========================================  ==========================================
        unit                                        nodes
        ==========================================  ==========================================
        event of cause ``j`` at :math:`T \\le g_K`   event at the node :math:`k` with
                                                    :math:`g_{k-1} < T \\le g_k`
        censored at a grid time :math:`g_j < g_K`   observed through node :math:`j`, then
                                                    censored
        event or censoring after :math:`g_K`, or    event-free and observed through node
        censored at :math:`g_K`                     :math:`K` (the administrative end)
        ==========================================  ==========================================

        An event and a censoring at one grid time are ordered event first, as ``survtmle``
        orders them.  A censoring time strictly between two grid times is refused: it
        cannot be ordered against the events of its interval.

        Parameters
        ----------
        data : DataFrame
            A pandas or polars frame with one row per unit.
        time : str
            The follow-up time column.  Every time is a positive finite number.
        event : str
            The event-code column: ``0`` for censored, and a positive integer code for each
            absorbing cause.
        treatment : str
            The baseline treatment column.
        baseline : sequence of str
            The covariates measured before the treatment.
        grid : sequence of float or None
            The grid times :math:`g_1 < \\dots < g_K`, which are the visit times.  ``None``
            needs integer times and uses :math:`g_k = k` up to the largest event time.  The
            fit costs :math:`K(K+1)/2` sequential regressions per regimen and cause, so a
            default grid on day-level times can hold thousands of nodes.
        causes : mapping of int to str or None
            The label of each nonzero event code.  ``None`` reads codes ``{0, 1}`` as one
            event and any other codes as competing causes labelled ``str(code)``.  A mapping
            declares competing risks, even with one cause.
        id : str or None
            A cluster column.
        weights : str or None
            A column of observation weights, as for :meth:`from_frame`.
        weights_type : str
            How to read ``weights``, as for :meth:`from_frame`.
        weights_estimated : bool
            Declare that the weights came out of a fitted model.

        Returns
        -------
        LongitudinalData
            A held survival container with :attr:`time_grid` set.

        Raises
        ------
        DataError
            If a time is missing, not finite or at or below zero; if ``grid=None`` and a
            time is not an integer; if an event code is missing, negative, not an integer
            or not named by ``causes``; if a cause has no event at or before :math:`g_K`;
            or if a censoring time lies strictly between two grid times.
        ValueError
            If ``grid`` is not a strictly increasing sequence of positive finite times.

        See Also
        --------
        LongitudinalData.to_time_to_event : The inverse map, in grid values.
        cleverly.TimeToEvent : The same input as a study design.

        Examples
        --------
        >>> import pandas as pd
        >>> from cleverly.longitudinal import LongitudinalData
        >>> frame = pd.DataFrame(
        ...     {
        ...         "ftime": [1, 2, 3, 3, 1, 2, 3, 2, 1, 3] * 2,
        ...         "ftype": [1, 0, 1, 0, 1, 1, 0, 1, 0, 1] * 2,
        ...         "arm": [0, 1] * 10,
        ...         "age": [40, 52, 61, 45, 38, 70, 55, 49, 66, 58] * 2,
        ...     }
        ... )
        >>> data = LongitudinalData.from_time_to_event(
        ...     frame, time="ftime", event="ftype", treatment="arm", baseline=["age"]
        ... )
        >>> data.n_times, data.time_grid, data.treatment_held
        (3, (1.0, 2.0, 3.0), True)
        """
        if not is_dataframe(data):
            raise DataError(
                "LongitudinalData.from_time_to_event expects a pandas or polars DataFrame"
            )
        frame = as_frame(data)
        columns = list(frame.columns)
        baseline_names = [str(name) for name in baseline]
        wanted = [str(time), str(event), str(treatment), *baseline_names]
        if id is not None:
            wanted.append(id)
        if weights is not None:
            wanted.append(str(weights))
        missing = [name for name in wanted if name not in columns]
        if missing:
            raise DataError(f"columns not found in the frame: {missing}; available: {columns}")
        _refuse_duplicates(wanted)

        times = column_array(frame, str(time))
        codes = column_array(frame, str(event))
        grid_values = _time_grid(times, codes, str(time), grid)
        labels, code_of_cause, competing = _event_causes(codes, str(event), causes)
        n_times = len(grid_values)
        last = grid_values[-1]
        for label, code in zip(labels, code_of_cause, strict=True):
            if not np.any((codes == code) & (times <= last)):
                raise DataError(
                    f"cause {label!r} has no event at or before the last grid time {last:g}; "
                    "its incidence would be zero at every horizon"
                )
        censored = codes == 0.0
        inside = censored & (times < last)
        off_grid = inside & ~np.isin(times, np.asarray(grid_values))
        if np.any(off_grid):
            example = float(times[np.flatnonzero(off_grid)[0]])
            raise DataError(
                f"time column {time!r} has {int(off_grid.sum())} censoring time(s) between grid "
                f"points, for example {example!r}. A censoring that falls inside an interval "
                "cannot be ordered against that interval's events, so the risk at the grid "
                "times is not identified from these rows. Declare the grid at the visit times "
                "when follow-up is checked, so that every censoring time is a grid value or "
                "later than the last grid time"
            )

        grid_array = np.asarray(grid_values, dtype=float)
        nodes = np.arange(1, n_times + 1)
        never = n_times + 1
        # The node of each unit's event, and the node at which a censored unit leaves; a
        # unit that does neither by the last grid time gets ``K + 1`` for both.
        event_node = np.where(
            (codes > 0.0) & (times <= last),
            np.searchsorted(grid_array, times, side="left") + 1,
            never,
        )
        censor_node = np.where(inside, np.searchsorted(grid_array, times, side="left") + 2, never)
        before_event = nodes[None, :] <= event_node[:, None]
        present_censoring = before_event & (nodes[None, :] <= censor_node[:, None])
        stays = nodes[None, :] < censor_node[:, None]
        censoring = np.where(present_censoring, stays.astype(float), np.nan)
        present_event = before_event & stays
        fired = nodes[None, :] == event_node[:, None]
        event_blocks = np.stack(
            [
                np.where(present_event, (fired & (codes == code)[:, None]).astype(float), np.nan)
                for code in code_of_cause
            ],
            axis=2,
        )
        stamp = [f"{g:g}" for g in grid_values]
        event_names = (
            [[f"{event}={code}@{g}" for g in stamp] for code in code_of_cause]
            if competing
            else [[f"{event}@{g}" for g in stamp]]
        )
        censoring_names = [f"{time}>{g}" for g in stamp]
        has_censoring = bool(np.any(inside))
        raw = column_array(frame, str(treatment), dtype=object)
        return cls._build(
            outcome=None,
            event=event_blocks,
            event_names=event_names,
            cause_labels=labels if competing else (),
            baseline=matrix_from_columns(frame, baseline_names) if baseline_names else None,
            baseline_names=baseline_names,
            treatment=np.column_stack([raw] * n_times),
            treatment_names=[str(treatment)],
            censoring=censoring if has_censoring else None,
            censoring_names=censoring_names if has_censoring else [],
            time_varying=[None] * n_times,
            time_varying_names=[[] for _ in range(n_times)],
            cluster=None if id is None else frame[id].to_numpy(),
            cluster_name=id,
            weights=None if weights is None else column_array(frame, weights),
            weights_type=weights_type,
            weights_estimated=weights_estimated,
            weights_name=weights,
            outcome_name=event_names[-1][-1],
            family="binomial",
            backend=backend_of(frame),
            continuous_nodes=(),
            treatment_held=True,
            time_grid=grid_values,
            time_name=str(time),
            event_name=str(event),
            event_codes=tuple(int(code) for code in code_of_cause),
        )

    def to_time_to_event(self) -> tuple[FloatArray, IntArray]:
        """The follow-up time and event code of each unit, in grid values.

        The inverse of :meth:`from_time_to_event` on a law whose event and censoring times
        sit on the grid.  The wide path reads node :math:`k` as the grid time :math:`k`.

        ======================================  ======================================
        unit                                    returned pair
        ======================================  ======================================
        an event of cause ``j`` at node ``k``   :math:`(g_k, j)`
        a censored unit                         its last observed grid time, and ``0``
        an event-free unit at the end           :math:`(g_K, 0)`
        ======================================  ======================================

        A unit censored before node 1 on the wide path returns time ``0``.

        Returns
        -------
        tuple of ndarray
            ``(time, event)``: the grid time as float and the event code as int.

        Raises
        ------
        DataError
            On a container with one end-of-study outcome.
        """
        if self.event is None:
            raise DataError(
                f"{self.outcome_name!r} is an end-of-study outcome, so the container has no "
                "event time to return"
            )
        grid = np.asarray(
            self.time_grid if self.time_grid is not None else range(1, self.n_times + 1),
            dtype=float,
        )
        padded = np.concatenate([[0.0], grid])
        observed_through = _prefix_all(self.uncensored)[:, 1:].sum(axis=1)
        times = padded[np.minimum(observed_through, self.n_times)]
        codes = np.zeros(self.n, dtype=np.int64)
        had = np.asarray(self.event[:, -1], dtype=bool)
        first = np.argmax(self.event, axis=1)
        times[had] = grid[first[had]]
        if self.cause_event is None:
            codes[had] = self.event_codes[0] if self.event_codes else 1
        else:
            by_cause = self.cause_event[np.arange(self.n), first, :]
            cause = np.argmax(by_cause, axis=1)
            table = (
                np.asarray(self.event_codes, dtype=np.int64)
                if self.event_codes
                else np.arange(1, len(self.cause_labels) + 1)
            )
            codes[had] = table[cause[had]]
        return times, codes

    @classmethod
    def _build(
        cls,''')
sub('''        treatment_held: bool = False,
        time_grid: Sequence[float] | None = None,
        time_name: str | None = None,
        event_name: str | None = None,
    ) -> LongitudinalData:
        survival = event is not None''', '''        treatment_held: bool = False,
        time_grid: Sequence[float] | None = None,
        time_name: str | None = None,
        event_name: str | None = None,
        event_codes: Sequence[int] = (),
    ) -> LongitudinalData:
        survival = event is not None''')
sub('''            time_name=time_name,
            event_name=event_name,
        )
''', '''            time_name=time_name,
            event_name=event_name,
            event_codes=tuple(int(code) for code in event_codes),
        )
''')
sub('''def _held_node_count(''', '''def _time_grid(
    times: FloatArray, codes: FloatArray, name: str, grid: Sequence[float] | None
) -> tuple[float, ...]:
    """Validate the time column and return the grid, declared or default."""
    bad = ~np.isfinite(times) | ~(times > 0.0)
    if np.any(bad):
        example = float(times[np.flatnonzero(bad)[0]])
        raise DataError(
            f"time column {name!r} has {int(bad.sum())} value(s) that are missing, not finite, "
            f"or at or below zero, for example {example!r}. A time is measured from the "
            "baseline treatment, so every time must be a positive number"
        )
    if grid is None:
        fractional = times != np.floor(times)
        if np.any(fractional):
            example = float(times[np.flatnonzero(fractional)[0]])
            raise DataError(
                f"time column {name!r} holds non-integer times, for example {example!r}, so "
                "there is no default grid. Declare grid=[g1, g2, ...] at the visit times. A "
                "grid read off the observed times would change with the sample, and the curve "
                "would have no fixed horizons"
            )
        events = times[np.isfinite(codes) & (codes > 0.0)]
        if events.size == 0:
            raise DataError(
                f"time column {name!r} has no event, so there is no default grid; the "
                "default grid runs from 1 to the largest event time"
            )
        return tuple(float(g) for g in range(1, int(events.max()) + 1))
    try:
        values = np.asarray(list(grid), dtype=float)
    except (TypeError, ValueError):
        values = np.asarray([np.nan])
    if (
        values.ndim != 1
        or values.size == 0
        or not np.all(np.isfinite(values))
        or not np.all(values > 0.0)
        or not np.all(np.diff(values) > 0.0)
    ):
        raise ValueError(
            f"grid must be a strictly increasing sequence of positive finite times; got {grid!r}"
        )
    return tuple(float(g) for g in values)


def _event_causes(
    codes: FloatArray, name: str, causes: Mapping[int, str] | None
) -> tuple[tuple[str, ...], tuple[int, ...], bool]:
    """Validate the event codes; return the cause labels, their codes, and whether competing."""
    absent = ~np.isfinite(codes)
    if np.any(absent):
        raise DataError(f"event column {name!r} has {int(absent.sum())} missing value(s)")
    invalid = (codes < 0.0) | (codes != np.floor(codes))
    if np.any(invalid):
        shown = sorted({float(code) for code in codes[invalid]})[:6]
        raise DataError(
            f"event column {name!r} holds code(s) {shown} that are negative or not integers. "
            "A code is 0 for censored and a positive integer for each absorbing cause"
        )
    nonzero = sorted({int(code) for code in codes if code != 0.0})
    if causes is None:
        if set(nonzero) <= {1}:
            return ("1",), (1,), False
        return tuple(str(code) for code in nonzero), tuple(nonzero), True
    declared = {int(code): str(label) for code, label in causes.items()}
    unnamed = [code for code in nonzero if code not in declared]
    if unnamed:
        raise DataError(
            f"event column {name!r} holds code(s) {unnamed} that causes= does not name. Name "
            "every nonzero code, or recode a code as 0 if it means censored"
        )
    if 0 in declared:
        raise DataError("causes= names code 0, which is the censoring code, not a cause")
    order = sorted(declared)
    return tuple(declared[code] for code in order), tuple(order), True


def _held_node_count(''')
p.write_bytes(s.encode("utf-8"))
