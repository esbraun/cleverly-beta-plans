from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")


def edit(rel, pairs):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old, s.count(old))
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("data/causal_data.py", [
    ('''        The copy declares no known mechanism.  A permuted or simulated treatment has a
        mechanism of its own, which the declaration does not describe, so a refit on the
        copy estimates it.
        """
        a = np.asarray(treatment, dtype=float).reshape(-1)
        if a.size != self.n:
            raise DataError(f"replacement treatment has length {a.size}, expected {self.n}")''',
     '''        The copy declares no known mechanism unless the replacement equals the treatment
        it replaces.  A permuted or simulated treatment has a mechanism of its own, which the
        declaration does not describe, so a refit on the copy estimates it.
        """
        a = np.asarray(treatment, dtype=float).reshape(-1)
        if a.size != self.n:
            raise DataError(f"replacement treatment has length {a.size}, expected {self.n}")
        known = (
            self.known_treatment
            if np.array_equal(a, np.asarray(self.treatment, dtype=float), equal_nan=True)
            else None
        )'''),
    ('''            return replace(self, treatment=a, known_treatment=None)
        if self.is_continuous_treatment:''', '''            return replace(self, treatment=a, known_treatment=known)
        if self.is_continuous_treatment:'''),
    ('''                raise DataError("replacement treatment contains non-finite values")
            return replace(self, treatment=a, known_treatment=None)''', '''                raise DataError("replacement treatment contains non-finite values")
            return replace(self, treatment=a, known_treatment=known)'''),
    ('''        return replace(self, treatment=a, known_treatment=None)''', '''        return replace(self, treatment=a, known_treatment=known)'''),
])

edit("validation/refute.py", [
    ('''                    detail=(
                        f"{mean_kind} mean placebo estimate {mean:+.5g} is "
                        f"{_standardized_distance(distance, std_error):.1f} {unit} "
                        f"from {no_effect_null:g}. A large gap can indicate fold leakage "
                        "or a misdefined estimand"
                    ),''', '''                    detail=(
                        f"{mean_kind} mean placebo estimate {mean:+.5g} is "
                        f"{_standardized_distance(distance, std_error):.1f} {unit} "
                        f"from {no_effect_null:g}. A large gap can indicate fold leakage "
                        "or a misdefined estimand"
                        + (
                            ". The known treatment mechanism was dropped for each permuted "
                            "treatment and re-estimated"
                            if data.known_treatment is not None
                            else ""
                        )
                    ),'''),
])

edit("sensitivity/simulated_confounding.py", [
    ('''    conditioning_arm : Any or None
        Original treatment label defining the ATT or ATC population.

    Attributes''', '''    conditioning_arm : Any or None
        Original treatment label defining the ATT or ATC population.
    known_mechanism_dropped : bool
        Whether the fitted data declared a known treatment mechanism.  A perturbed
        treatment has a mechanism of its own, so every cell that moves the treatment drops
        the declaration and its refit estimates the mechanism.

    Attributes'''),
    ('''    population: Literal["baseline", "perturbed_treatment_group"] = "baseline"
    conditioning_arm: Any = None
''', '''    population: Literal["baseline", "perturbed_treatment_group"] = "baseline"
    conditioning_arm: Any = None
    known_mechanism_dropped: bool = False
'''),
    ('''            f"refit population: {self.refit_population}",
        )''', '''            f"refit population: {self.refit_population}",
        ) + (
            (
                "treatment mechanism: known on the data; dropped and re-estimated in every "
                "cell that perturbs the treatment",
            )
            if self.known_mechanism_dropped
            else ()
        )'''),
    ('''        weight_report=result.data.weight_report(),
        backend=result.data.backend,''', '''        weight_report=result.data.weight_report(),
        known_mechanism_dropped=result.data.known_treatment is not None,
        backend=result.data.backend,'''),
])

edit("sensitivity/omitted_variable.py", [
    ('''    fitted = _benchmark_covariates(result.data)
    try:
        dropped = set(fitted[:1] if covariates is None else _benchmark_names(result, covariates))''',
     '''    if result.data.known_treatment is not None:
        return (
            "benchmark compares the treatment mechanism with and without the named "
            "covariates, and this fit's data declares the mechanism known, so dropping a "
            "covariate cannot change it. A known design mechanism leaves no omitted "
            "confounder of the treatment to calibrate against"
        )
    fitted = _benchmark_covariates(result.data)
    try:
        dropped = set(fitted[:1] if covariates is None else _benchmark_names(result, covariates))'''),
])
print("ok")
