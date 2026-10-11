p = "src/cleverly/estimators/tmle.py"
s = open(p, encoding="utf-8").read()
a = s.index("    def _stratified_submodel(")
b = s.index("    def _solve(\n", a)
new = '''    def _stratified_submodel(
        self,
        data: CausalData,
        nuisance: NuisanceEstimates,
        group: TargetGroup,
        bounds: tuple[float, float],
        intermediate_value: float | None,
        missingness_override: FloatArray | None,
        nuisance_bound: float | None,
        reference: float,
        msm_beta: FloatArray | None = None,
    ) -> Submodel:
        r"""One disjoint score block per baseline stratum.

        For stratum ``s`` the block is ``I(S=s) H_s / P_n(S=s)``.  ``H_s`` is
        rebuilt with the *conditional* arm shares for ATT/ATC; multiplying a globally
        normalised conditional-effect covariate, as a generic wrapper would do, targets
        the wrong denominator.  The blocks have disjoint support, so no redundant
        marginal column is added: the marginal score is their empirical weighted sum.

        Arm shares are read only on an arm-coded treatment.  A continuous dose has no arm
        shares, and the natural-course group fits no treatment model.  ``msm_beta`` is the
        coefficient vector of one stratum, or a list of them, for a working model whose
        covariate reads its coefficients (:func:`~cleverly.estimators.targeting.
        solve_with_projection`).
        """
        assert data.strata is not None
        lower = self.nuisance_bound if nuisance_bound is None else float(nuisance_bound)
        probabilities = stratum_probabilities(data)
        reads_shares = not data.is_continuous_treatment and group != "natural_course"
        pieces: list[Submodel] = []
        for code in range(data.n_strata):
            mask = data.strata == code
            fractions = None
            if reads_shares:
                fractions = np.array(
                    [
                        arm_share(data.treatment, data.weights, arm, mask=mask)
                        for arm in nuisance.arms
                    ],
                    dtype=float,
                )
                if fractions.size and np.any(fractions <= 0.0):
                    raise absent_arm_error(data, nuisance.arms, fractions, code, group)
            pieces.append(
                build_submodel(
                    data,
                    nuisance,
                    group,
                    bounds=bounds,
                    nuisance_bound=lower,
                    intermediate_value=intermediate_value,
                    missingness_override=missingness_override,
                    reference=reference,
                    arm_fractions=fractions,
                    msm_beta=None if msm_beta is None else msm_beta[code],
                )
            )
        labels = [data.stratum_label(code) for code in range(data.n_strata)]
        return stratify(pieces, data.strata, probabilities, labels)

'''
s = s[:a] + new + s[b:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
