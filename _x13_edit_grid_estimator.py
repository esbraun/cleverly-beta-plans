from pathlib import Path

p = Path("src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old))
    s = s.replace(old, new)


# ---- rmst / rmtl on a grid
sub('''    def _risk_names(
        self, regimen: str, horizon: int, causes: Sequence[str | None], what: str
    ) -> list[str]:
        """The names of the levels at horizons ``1`` to ``horizon - 1``, one per cause."""
        n_times = self.data.n_times
        if (
            isinstance(horizon, bool)
            or not isinstance(horizon, (int, np.integer))
            or not 2 <= horizon <= n_times + 1
        ):
            raise ValueError(
                f"horizon must be an integer from 2 to {n_times + 1}; {what} up to t=1 is "
                "the constant 1"
            )
        levels = self._levels()''', '''    def _restriction(self, horizon: float, what: str) -> tuple[int, tuple[float, ...]]:
        """The node index :math:`m` of a restriction time, and the grid spacings below it.

        On the wide path, and on a unit grid, the time is the node index ``m`` from 2 to
        ``n_times + 1`` and every spacing is one.  On any other grid the time is a grid
        value :math:`g_m` with :math:`2 \\le m \\le K`, and the spacings are
        :math:`g_k - g_{k-1}` for :math:`k = 2, \\ldots, m`.
        """
        n_times = self.data.n_times
        grid = self.data.time_grid
        if grid is None or grid == tuple(float(k) for k in range(1, n_times + 1)):
            if (
                isinstance(horizon, bool)
                or not isinstance(horizon, (int, float, np.integer, np.floating))
                or float(horizon) != int(horizon)
                or not 2 <= int(horizon) <= n_times + 1
            ):
                raise ValueError(
                    f"horizon must be an integer from 2 to {n_times + 1}; {what} up to t=1 is "
                    "the constant 1"
                )
            return int(horizon), (1.0,) * (int(horizon) - 1)
        values = np.asarray(grid, dtype=float)
        matches = np.flatnonzero(values == float(horizon))
        if isinstance(horizon, bool) or matches.size != 1 or int(matches[0]) == 0:
            shown = ", ".join(f"{g:g}" for g in grid[1:])
            raise ValueError(
                f"horizon {horizon!r} is not a reported grid time; this fit's grid is "
                f"{', '.join(f'{g:g}' for g in grid)}. {what} takes a grid time from the second "
                f"to the last, {shown}: up to the first grid time it is that time times one"
            )
        m = int(matches[0]) + 1
        return m, tuple(float(values[k] - values[k - 1]) for k in range(1, m))

    def _risk_names(
        self, regimen: str, horizon: int, causes: Sequence[str | None], what: str
    ) -> list[str]:
        """The names of the levels at nodes ``1`` to ``horizon - 1``, one per cause.

        ``horizon`` is the node index :math:`m` that :meth:`_restriction` returns.
        """
        levels = self._levels()''')
sub('''        self._refuse_curve_functional("RMST")
        causes: tuple[str | None, ...] = self.data.cause_labels or (None,)
        names = self._risk_names(regimen, horizon, causes, "RMST")
        weights = dict.fromkeys(names, -1.0)
        constant = float(horizon)
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            for other in self._risk_names(versus, horizon, causes, "RMST"):
                weights[other] = weights.get(other, 0.0) + 1.0
            constant = 0.0''', '''        self._refuse_curve_functional("RMST")
        causes: tuple[str | None, ...] = self.data.cause_labels or (None,)
        node, spacings = self._restriction(horizon, "RMST")
        names = self._risk_names(regimen, node, causes, "RMST")
        per_name = [spacing for spacing in spacings for _ in causes]
        weights = {key: -spacing for key, spacing in zip(names, per_name, strict=True)}
        constant = float(horizon)
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            others = self._risk_names(versus, node, causes, "RMST")
            for other, spacing in zip(others, per_name, strict=True):
                weights[other] = weights.get(other, 0.0) + spacing
            constant = 0.0''')
sub('''            name=name
            or parameter_name("rmst_regimen", arm=_index(label, None, int(horizon), True)),''', '''            name=name or parameter_name("rmst_regimen", arm=_index(label, None, node, True)),''')
sub('''        names = self._risk_names(regimen, horizon, (chosen,), "RMTL")
        weights = dict.fromkeys(names, 1.0)
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            for other in self._risk_names(versus, horizon, (chosen,), "RMTL"):
                weights[other] = weights.get(other, 0.0) - 1.0''', '''        node, spacings = self._restriction(horizon, "RMTL")
        names = self._risk_names(regimen, node, (chosen,), "RMTL")
        weights = dict(zip(names, spacings, strict=True))
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            others = self._risk_names(versus, node, (chosen,), "RMTL")
            for other, spacing in zip(others, spacings, strict=True):
                weights[other] = weights.get(other, 0.0) - spacing''')
sub('''            name=name
            or parameter_name("rmtl_regimen", arm=_index(label, chosen, int(horizon), True)),''', '''            name=name or parameter_name("rmtl_regimen", arm=_index(label, chosen, node, True)),''')

# ---- curve time column
sub('''            ``time``
                The horizon, as an integer.''', '''            ``time``
                The horizon, as an integer node index, or as the grid time :math:`g_k` on a
                fit with a time grid.''')
s = s.replace('''rows["time"].append(int(horizon))''', '''rows["time"].append(self._time_of(int(horizon)))''')
sub('''    def coefficients(self, scale: str = "link") -> Any:''', '''    def _time_of(self, horizon: int) -> int | float:
        """The reported time of node ``horizon``: its grid time, or the index itself."""
        grid = self.data.time_grid
        return int(horizon) if grid is None else float(grid[horizon - 1])

    def coefficients(self, scale: str = "link") -> Any:''')
sub('''        rows = [estimate.to_dict() for estimate in self.estimates.values()]
        payload: dict[str, list[Any]] = {key: [row[key] for row in rows] for key in rows[0]}
        return self.data.frame_like(payload)''', '''        rows = [estimate.to_dict() for estimate in self.estimates.values()]
        payload: dict[str, list[Any]] = {key: [row[key] for row in rows] for key in rows[0]}
        if self.data.time_grid is not None and self.parameter_index:
            # A fit with a time grid reports each horizon's grid time beside its name, which
            # carries the node index.
            payload["time"] = [
                self._time_of(self.parameter_index[name][2])
                if name in self.parameter_index
                else None
                for name in self.estimates
            ]
        return self.data.frame_like(payload)''')
sub('''        Returns
        -------
        dataframe
            One row per reported parameter, in the backend the data arrived in.
        """
        rows = [estimate.to_dict()''', '''        Returns
        -------
        dataframe
            One row per reported parameter, in the backend the data arrived in.  A fit with
            a time grid adds a ``time`` column, the grid time of each parameter's horizon.
        """
        rows = [estimate.to_dict()''')

# ---- horizons on a grid
sub('''        if self.horizons is None:
            return tuple(range(1, data.n_times + 1))
        wanted = tuple(int(horizon) for horizon in self.horizons)''', '''        if self.horizons is None:
            return tuple(range(1, data.n_times + 1))
        if data.time_grid is not None:
            return self._grid_horizons(data.time_grid)
        wanted = tuple(int(horizon) for horizon in self.horizons)''')
sub('''    @staticmethod
    def _warn_on_truncation(fits: Mapping[str, RegimenFit]) -> None:''', '''    def _grid_horizons(self, grid: tuple[float, ...]) -> tuple[int, ...]:
        """The node indices of ``horizons=`` on a fit with a time grid, which names grid times."""
        assert self.horizons is not None
        values = np.asarray(grid, dtype=float)
        wanted: list[int] = []
        for horizon in self.horizons:
            matches = np.flatnonzero(values == float(horizon))
            if isinstance(horizon, bool) or matches.size != 1:
                raise ValueError(
                    f"horizon {horizon!r} is not a reported grid time; this fit's grid is "
                    f"{', '.join(f'{g:g}' for g in grid)}"
                )
            wanted.append(int(matches[0]) + 1)
        if not wanted:
            raise ValueError("horizons= is empty; a fit reporting no parameter is not one")
        if len(set(wanted)) != len(wanted):
            raise ValueError(f"horizons= repeats a time point: {list(self.horizons)}")
        return tuple(sorted(wanted))

    @staticmethod
    def _warn_on_truncation(fits: Mapping[str, RegimenFit]) -> None:''')

# ---- fit signature
sub('''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]] | None = None,
        treatment: Sequence[str] | None = None,
        baseline: Sequence[str] | None = None,
        time_varying: Sequence[Sequence[str]] | None = None,
        censoring: Sequence[str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
        **refused: Any,''', '''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]] | None = None,
        treatment: str | Sequence[str] | None = None,
        baseline: Sequence[str] | None = None,
        time_varying: Sequence[Sequence[str]] | None = None,
        censoring: Sequence[str] | None = None,
        id: str | None = None,
        weights: str | None = None,
        weights_type: str = "probability",
        weights_estimated: bool = False,
        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
        **refused: Any,''')
sub('''        treatment : sequence of str or None
            The treatment column of each node, in time order.  Its length declares ``T``.''', '''        treatment : str, sequence of str, or None
            The treatment column of each node, in time order.  Its length declares ``T``.
            One column name declares one baseline decision held over every node, as for
            :meth:`LongitudinalData.from_frame`.''')
sub('''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]] | None,
        treatment: Sequence[str] | None,
        baseline: Sequence[str] | None,''', '''        outcome: str | Sequence[str] | Mapping[str, Sequence[str]] | None,
        treatment: str | Sequence[str] | None,
        baseline: Sequence[str] | None,''')
p.write_bytes(s.encode("utf-8"))
