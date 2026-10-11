from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, (path, old[:80])
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")


edit(
    "src/cleverly/estimators/tmle.py",
    [
        (
            "        density_bins: int = 20,\n        reference: Any = None,\n",
            '        density_bins: int = 20,\n        ratio: Literal["density", "classifier"] = "density",\n'
            "        reference: Any = None,\n",
        ),
        (
            "        self.density_bins = density_bins\n",
            "        self.density_bins = density_bins\n        self.ratio = ratio\n",
        ),
        (
            "        if self.density_bins < 3:\n",
            """        if self.ratio not in ("density", "classifier"):
            raise ValueError(
                f"ratio must be 'density' or 'classifier'; got {self.ratio!r}. 'density' "
                "estimates a policy's ratio from a binned conditional density of the dose, and "
                "'classifier' from a stacked classification (Diaz et al. 2023, Section 5.4)"
            )
        if self.density_bins < 3:
""",
        ),
        (
            "            density_bins=self.density_bins,\n            msm=msm,\n",
            "            density_bins=self.density_bins,\n            policy_ratio=self.ratio,\n"
            "            msm=msm,\n",
        ),
    ],
)
edit(
    "src/cleverly/estimators/_nuisance.py",
    [
        (
            "    density_bins: int = 20,\n    msm: MSMSet | None = None,\n",
            '    density_bins: int = 20,\n    policy_ratio: str = "density",\n'
            "    msm: MSMSet | None = None,\n",
        ),
        (
            "    if data.is_continuous_treatment:\n        # A dose has no arms",
            """    if data.is_continuous_treatment and policies and policy_ratio == "classifier":
        # The classifier route of Diaz et al. (2023), Section 5.4: no density is fitted, and
        # each policy's ratio is the odds of a stacked label.  The classifier is
        # ``treatment_learner``, cross-fitted on the same folds every other nuisance uses.
        propensity = Propensity(np.zeros((data.n, 0)), ())
        shift_set = PolicySet.evaluate_by_classifier(
            tuple(policies),
            data,
            treatment_model,
            folds,
            reference=policy_reference,
            n_jobs=n_jobs,
        )
    elif data.is_continuous_treatment:
        # A dose has no arms""",
        ),
        (
            """        if policies:
            # The discrete formula reads g, so the policy set is evaluated against the
            # mechanism fitted above, as on a dose.  Targeting rebuilds its ratio from the
            # bounded mechanism; see PolicySet.design_at.
            shift_set = PolicySet.evaluate(
                tuple(policies), data, propensity=propensity.values, reference=policy_reference
            )""",
            """        if policies and policy_ratio == "classifier":
            shift_set = PolicySet.evaluate_by_classifier(
                tuple(policies),
                data,
                treatment_model,
                folds,
                reference=policy_reference,
                n_jobs=n_jobs,
            )
        elif policies:
            # The discrete formula reads g, so the policy set is evaluated against the
            # mechanism fitted above, as on a dose.  Targeting rebuilds its ratio from the
            # bounded mechanism; see PolicySet.design_at.
            shift_set = PolicySet.evaluate(
                tuple(policies), data, propensity=propensity.values, reference=policy_reference
            )""",
        ),
    ],
)
edit(
    "src/cleverly/assessment.py",
    [
        (
            """                return check_policy_support(
                    nuisance.policies,
                    nuisance.density,
                    self._result.data.treatment,""",
            """                return check_policy_support(
                    nuisance.policies,
                    nuisance.density,
                    self._result.data.treatment,
                    propensity=(
                        None
                        if self._result.data.is_continuous_treatment
                        else nuisance.propensity.values
                    ),""",
        )
    ],
)
edit(
    "src/cleverly/interventions/policy.py",
    [
        (
            """    if density is not None:
        observed_density = density.density_at(a)
    else:
        if propensity is None:
            raise ValueError("check_policy_support needs a density or a propensity")
        g = np.asarray(propensity, dtype=float)
        observed_density = g[rows, a.astype(np.int64)]""",
            """    if density is not None:
        observed_density = density.density_at(a)
    elif propensity is not None:
        g = np.asarray(propensity, dtype=float)
        observed_density = g[rows, a.astype(np.int64)]
    else:
        # The classifier route fits no density, so there is no estimated density to read.
        observed_density = np.full(a.size, np.nan)""",
        ),
        (
            """        if density is not None:
            assigned = [density.density_at(policies.shifted[:, c]) for c in mine]
        else:
            assert g is not None
            assigned = [g[rows, policies.shifted[:, c].astype(np.int64)] for c in mine]""",
            """        if density is not None:
            assigned = [density.density_at(policies.shifted[:, c]) for c in mine]
        elif g is not None:
            assigned = [g[rows, policies.shifted[:, c].astype(np.int64)] for c in mine]
        else:
            assigned = [policies.ratio_at[:, c, c] * 0.0 + 1.0 for c in mine]""",
        ),
    ],
)
print("ok")
