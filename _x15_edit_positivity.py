from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly/sensitivity/positivity.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub('''    backend : str or None
        Dataframe backend :meth:`to_frame` returns when ``data`` is omitted.
    """

    propensity_quantiles: dict[str, dict[float, float]]''', '''    backend : str or None
        Dataframe backend :meth:`to_frame` returns when ``data`` is omitted.
    treatment_mechanism : {"estimated", "known"}
        Whether ``g(W)`` is an estimate or the mechanism the data declares known.  A known
        mechanism never moves under the fitted bounds, because the fit refuses a bound pair
        that would move it.
    """

    propensity_quantiles: dict[str, dict[float, float]]''')
sub('''    group_score_load_omissions: dict[str, str] = field(default_factory=dict)

    def to_frame(self, data: Any = None) -> Any:
        """Propensity quantiles as a tidy frame.''', '''    group_score_load_omissions: dict[str, str] = field(default_factory=dict)
    treatment_mechanism: str = "estimated"

    def to_frame(self, data: Any = None) -> Any:
        """Propensity quantiles as a tidy frame.''')
sub('''            f"n = {self.n}; propensity truncated to [{self.bounds[0]:.4g}, {self.bounds[1]:.4g}]",
        ]''', '''            f"n = {self.n}; propensity truncated to [{self.bounds[0]:.4g}, {self.bounds[1]:.4g}]"
            + ("; treatment mechanism known (declared)" if self.treatment_mechanism == "known" else ""),
        ]''')
sub('''        backend=data.backend,
        group_score_load=group_score_load,
        group_score_load_omissions=group_omissions,
    )


def _multi_arm_positivity_report(result: TMLEResult) -> PositivityReport:''', '''        backend=data.backend,
        group_score_load=group_score_load,
        group_score_load_omissions=group_omissions,
        treatment_mechanism=result.nuisance.treatment_mechanism,
    )


def _multi_arm_positivity_report(result: TMLEResult) -> PositivityReport:''')
sub('''        simplex_deviation=float(np.max(np.abs(bounded.sum(axis=1) - 1.0))),
        n_repeats=result.n_repeats,
        backend=data.backend,
        group_score_load=group_score_load,
        group_score_load_omissions=group_omissions,
    )''', '''        simplex_deviation=float(np.max(np.abs(bounded.sum(axis=1) - 1.0))),
        n_repeats=result.n_repeats,
        backend=data.backend,
        group_score_load=group_score_load,
        group_score_load_omissions=group_omissions,
        treatment_mechanism=result.nuisance.treatment_mechanism,
    )''')
sub('''        truncated_fraction = _clipped_fraction(result, pair, mechanism)
        moved = _moved_factor(result, mechanism)''', '''        truncated_fraction = _clipped_fraction(result, pair, mechanism)
        moved = _moved_factor(result, mechanism)
        # A swept g(W) bound on a known mechanism moves a declared value, which the fit
        # itself refuses, so each row names the mechanism the swept bound reads.
        known = not mechanism and result.nuisance.treatment_mechanism == "known"''')
sub('''                    **({} if moved is None else {"truncated_factor": moved}),
                }''', '''                    **({} if moved is None else {"truncated_factor": moved}),
                    **({"treatment_mechanism": "known"} if known else {}),
                }''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
