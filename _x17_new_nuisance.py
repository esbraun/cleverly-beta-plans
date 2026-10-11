    def _outcome_adaptive_nuisances(
        self, data: CausalData, base: NuisanceEstimates, *, seed: int | None
    ) -> tuple[NuisanceEstimates, dict[str, Any]]:
        """Fit the outcome-adaptive treatment mechanism on the arm-specific Qbar predictions.

        ``oat_design="per_arm"`` regresses ``1{A = a}`` on the one column ``Qbar(a, W)`` for
        each arm. Column ``a`` of the returned mechanism holds ``P(A = a | Qbar(a, W))``, so
        the rows are not a distribution over the arms and the mechanism is marked off the
        simplex. Every arm's learner is resolved from the one seed of the draw.
        ``oat_design="shared"`` is the construction in ``ctmle3::LF_oat``: one categorical
        mechanism on the vector ``[Qbar(a, W): a in arms]``.

        Neither design has a candidate path or a parameter-specific risk. The ordinary
        K-column mean fluctuation targets the returned nuisances later in the shared TMLE
        pipeline. Its columns ``1{A = a} / g_a`` have disjoint supports, so under the
        per-arm design each arm keeps its own coefficient. With more than one outer fold,
        each mechanism is trained on predictions from an outcome model fitted wholly inside
        the same training fold. That nesting keeps an evaluation row's outcome out of its
        own generated mechanism design.
        """
        arms = data.arm_codes
        per_arm = self.oat_design == "per_arm"
        learner = self._resolve_learner(self.treatment_learner, task="classification", seed=seed)
        if base.folds.is_single and per_arm:
            columns: list[FloatArray] = []
            diagnostics: list[Any] = []
            for arm in arms:
                design = base.outcome.arms[arm][:, None]
                predictions, arm_diagnostics = cross_fit_predictions(
                    learner,
                    design,
                    (data.treatment == arm).astype(float),
                    data.weights,
                    base.folds,
                    task="classification",
                    predict_designs={"g": design},
                    groups=data.cluster,
                    clip=(0.0, 1.0),
                    n_jobs=self.n_jobs,
                )
                columns.append(predictions["g"])
                diagnostics.append(arm_diagnostics)
            propensity_values = np.column_stack(columns)
        elif base.folds.is_single:
            design = np.column_stack([base.outcome.arms[arm] for arm in arms])
            predictions, diagnostics = cross_fit_predictions(
                learner,
                design,
                data.treatment,
                data.weights,
                base.folds,
                task="classification",
                predict_designs={"g": design},
                groups=data.cluster,
                clip=(0.0, 1.0),
                classes=arms,
                n_jobs=self.n_jobs,
            )
            propensity_values = predictions["g"]
        else:
            base, propensity_values, diagnostics = self._cross_fit_outcome_adaptive(
                data, base, learner, seed=seed
            )
        risk_by_arm: dict[str, float] | None
        if per_arm:
            propensity = Propensity(propensity_values, arms, simplex=False)
            risk_by_arm = {
                data.arm_label(arm): _binary_risk(
                    propensity.arm(arm), (data.treatment == arm).astype(float), data.weights
                )
                for arm in arms
            }
            risk = float(sum(risk_by_arm.values()))
        else:
            propensity = Propensity(propensity_values, arms)
            observed_columns = np.array(
                [propensity.column_for(float(arm)) for arm in data.treatment], dtype=int
            )
            observed_probability = propensity.values[np.arange(data.n), observed_columns]
            risk = float(
                -np.sum(data.weights * np.log(np.clip(observed_probability, _LOSS_EPS, 1.0)))
            )
            risk_by_arm = None
        features = tuple(f"Qbar[{data.arm_label(arm)}]" for arm in arms)
        nuisance_diagnostics = dict(base.diagnostics)
        nuisance_diagnostics.pop("propensity", None)
        if per_arm and any(diagnostics):
            nuisance_diagnostics["propensity"] = diagnostics
        elif not per_arm and diagnostics:
            nuisance_diagnostics["propensity"] = diagnostics
        nuisance = replace(
            base,
            propensity=propensity,
            treatment_covariates=features,
            diagnostics=nuisance_diagnostics,
        )
        return nuisance, {
            "ctmle": CTMLEOutcomeAdaptiveFit(
                strategy="oat",
                treatment_features=features,
                treatment_risk=risk,
                design="per_arm" if per_arm else "shared",
                treatment_risk_by_arm=risk_by_arm,
            )
        }

    def _cross_fit_outcome_adaptive(
        self,
        data: CausalData,
        base: NuisanceEstimates,
        treatment_learner: Learner,
        *,
        seed: int | None,
    ) -> tuple[NuisanceEstimates, FloatArray, list[Any]]:
        """Cross-fit ``Qbar -> g`` as one fold-local nuisance algorithm.

        The first implementation stitched global out-of-fold ``Qbar`` predictions and
        cross-fit ``g`` on that matrix.  For a propensity fold ``v``, predictions on its
        training rows then came from other outcome folds whose fits included rows in
        ``v``.  Changing a validation outcome could therefore change that row's own
        propensity.  Here one outcome model fitted on ``train_v`` creates *both* sides
        of fold ``v``'s generated design before ``g_v`` is fitted on ``train_v``.

        Under ``oat_design="per_arm"`` fold ``v`` fits ``K`` binary mechanisms on
        ``train_v``, each regressing ``1{A = a}`` on the column ``Qbar_v(a, W)`` alone.  The
        nesting is the same.  This is the cross-validated construction of Benkeser, Cai and
        van der Laan (2020), Appendix D: fold-trained ``Qbar_v`` and ``g_v(. | Qbar_v)``, and
        one coefficient per arm pooled over the validation rows.

        The outcome predictions returned in ``base`` are replaced by the validation
        pieces from these very models.  That matters for stochastic learners: the
        outcome regression used to build a clever covariate cannot be a second refit
        that merely has the same learner settings.
        """
        arms = data.arm_codes
        per_arm = self.oat_design == "per_arm"
        folds = base.folds
        outcome_task = base.outcome_task
        outcome_learner = self._resolve_learner(self.outcome_learner, task=outcome_task, seed=seed)
        outcome_design = data.treatment_design()
        counterfactual = {arm: data.counterfactual_design(arm) for arm in arms}
        scaled = base.scaler.scale(data.outcome)
        indicators = {arm: (data.treatment == arm).astype(float) for arm in arms}
        jobs = [(fold, train, test) for fold, (train, test) in enumerate(folds)]

        def predict_outcome(model: Learner, design: FloatArray) -> FloatArray:
            return np.clip(predict_mean(model, design, outcome_task), 0.0, 1.0)

        def run_fold(
            fold: int, train: IntArray, test: IntArray
        ) -> tuple[
            int,
            IntArray,
            FloatArray,
            dict[float, FloatArray],
            FloatArray,
            Any,
            Any,
        ]:
            outcome_rows = train[data.observed[train]]
            if outcome_rows.size == 0:
                raise ValueError(
                    "a cross-fitting fold has no observed training outcomes. The split "
                    "is drawn from the seed alone and reads no treatment or outcome, so "
                    "trying fold counts or seeds until one fits would choose the "
                    "partition by the values it must not read. Fit in sample instead "
                    "(cross_fit=False on the engine, CrossFitting(enabled=False)), or "
                    "collect more observed outcomes"
                )
            outcome_model = fit_on_rows(
                outcome_learner,
                outcome_design,
                scaled,
                data.weights,
                outcome_rows,
                outcome_task,
                data.cluster,
            )
            observed = predict_outcome(outcome_model, outcome_design)
            by_arm = {
                arm: predict_outcome(outcome_model, design)
                for arm, design in counterfactual.items()
            }
            generated = np.column_stack([by_arm[arm] for arm in arms])
            treatment_diagnostic: Any
            if per_arm:
                columns = []
                arm_diagnostics = []
                for j, arm in enumerate(arms):
                    arm_model = fit_on_rows(
                        treatment_learner,
                        generated[:, [j]],
                        indicators[arm],
                        data.weights,
                        train,
                        "classification",
                        data.cluster,
                    )
                    columns.append(
                        np.clip(
                            predict_mean(arm_model, generated[test][:, [j]], "classification"),
                            0.0,
                            1.0,
                        )
                    )
                    arm_diagnostics.append(getattr(arm_model, "diagnostics_", None))
                propensity = np.column_stack(columns)
                treatment_diagnostic = (
                    arm_diagnostics if any(item is not None for item in arm_diagnostics) else None
                )
            else:
                treatment_model = fit_on_rows(
                    treatment_learner,
                    generated,
                    data.treatment,
                    data.weights,
                    train,
                    "classification",
                    data.cluster,
                )
                propensity = np.clip(
                    predict_probabilities(treatment_model, generated[test], arms), 0.0, 1.0
                )
                treatment_diagnostic = getattr(treatment_model, "diagnostics_", None)
            return (
                fold,
                test,
                observed[test],
                {arm: values[test] for arm, values in by_arm.items()},
                propensity,
                getattr(outcome_model, "diagnostics_", None),
                treatment_diagnostic,
            )

        observed = np.empty(data.n, dtype=float)
        by_arm = {arm: np.empty(data.n, dtype=float) for arm in arms}
        propensity = np.empty((data.n, len(arms)), dtype=float)
        outcome_diagnostics: list[Any] = []
        treatment_diagnostics: list[Any] = []
        for _, test, fold_observed, fold_arms, fold_g, q_diagnostic, g_diagnostic in map_parallel(
            run_fold, jobs, n_jobs=self.n_jobs
        ):
            observed[test] = fold_observed
            propensity[test] = fold_g
            for arm in arms:
                by_arm[arm][test] = fold_arms[arm]
            if q_diagnostic is not None:
                outcome_diagnostics.append(q_diagnostic)
            if g_diagnostic is not None:
                treatment_diagnostics.append(g_diagnostic)

        if per_arm and treatment_diagnostics:
            # One list per arm, each holding that arm's fold diagnostics, so the per-arm
            # calibration report reads the arm's own learner table.
            treatment_diagnostics = [
                [fold_entry[j] for fold_entry in treatment_diagnostics]
                for j in range(len(arms))
            ]
        diagnostics = dict(base.diagnostics)
        diagnostics.pop("outcome", None)
        diagnostics.pop("propensity", None)
        if outcome_diagnostics:
            diagnostics["outcome"] = outcome_diagnostics
        if treatment_diagnostics:
            diagnostics["propensity"] = treatment_diagnostics
        honest_base = replace(
            base,
            outcome=InitialFit(observed, by_arm),
            diagnostics=diagnostics,
        )
        return honest_base, propensity, treatment_diagnostics
