from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)


sub('''    fit_mechanism,''', '''    fit_mechanism,
    preflight_known_mechanisms,''')
sub('''        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
        **refused: Any,
    ) -> LongitudinalResult:''', '''        family: str = "auto",
        continuous_treatment: Sequence[str] = (),
        treatment_probabilities: Any = None,
        censoring_probabilities: Any = None,
        **refused: Any,
    ) -> LongitudinalResult:''')
sub('''            :meth:`LongitudinalData.from_frame`.  Each such node takes a modified treatment
            policy.
        **refused : Any''', '''            :meth:`LongitudinalData.from_frame`.  Each such node takes a modified treatment
            policy.
        treatment_probabilities : array-like, mapping, or None
            The known treatment mechanism of a sequentially randomized design, as for
            :meth:`LongitudinalData.from_frame`.  A declared node fits no treatment learner,
            and its factor is the declared probability of the arm each row is assigned.
            With every factor known, the remainder is zero and the curve is
            ``D*(Q_inf, g0)`` for any outcome learner (van der Laan and Gruber 2012).  The
            fit refuses, before any learner, a declared cumulative probability that
            ``g_bounds`` would move.  Beside a container the array forms are attached with
            :meth:`LongitudinalData.with_known_mechanisms`.
        censoring_probabilities : array-like, mapping, or None
            The known retention probabilities, as for
            :meth:`LongitudinalData.from_frame`.  A declared node fits no censoring learner.
        **refused : Any''')
sub('''            family=family,
            continuous_treatment=continuous_treatment,
        )
        regimens = resolve_regimens(''', '''            family=family,
            continuous_treatment=continuous_treatment,
            treatment_probabilities=treatment_probabilities,
            censoring_probabilities=censoring_probabilities,
        )
        regimens = resolve_regimens(''')
sub('''        plans = resolve_plans(regimens, prepared)

        self._refuse_unbounded_cross_fitted_scale(prepared)''', '''        plans = resolve_plans(regimens, prepared)
        # Every declared factor is checked against the bounds before any learner.
        preflight_known_mechanisms(prepared, plans, resolve_cumulative_g_bounds(self.g_bounds))

        self._refuse_unbounded_cross_fitted_scale(prepared)''')
sub('''        family: str,
        continuous_treatment: Sequence[str] = (),
    ) -> LongitudinalData:
        if isinstance(data, LongitudinalData):''', '''        family: str,
        continuous_treatment: Sequence[str] = (),
        treatment_probabilities: Any = None,
        censoring_probabilities: Any = None,
    ) -> LongitudinalData:
        if isinstance(data, LongitudinalData):''')
sub('''                    "LongitudinalData.from_frame, which is where the columns are read"
                )
            return data''', '''                    "LongitudinalData.from_frame, which is where the columns are read"
                )
            if treatment_probabilities is not None or censoring_probabilities is not None:
                return data.with_known_mechanisms(
                    treatment_probabilities=treatment_probabilities,
                    censoring_probabilities=censoring_probabilities,
                )
            return data''')
sub('''            family=family,
            continuous_treatment=continuous_treatment,
        )

    def _horizons(''', '''            family=family,
            continuous_treatment=continuous_treatment,
            treatment_probabilities=treatment_probabilities,
            censoring_probabilities=censoring_probabilities,
        )

    def _horizons(''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
