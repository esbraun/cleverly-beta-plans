root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
T = "theorem.md#the-conditioning-terms-are-linear-in-one-error"
RM40 = "../../roadmap.md#rm40-correct-the-dr-tmle-inference-claim-when-one-nuisance-is-wrong"
edits = {
    "docs/technical-reference/dr-tmle/supported-estimands.md": [
        (
            """fixed number of strata. The marginal estimate is therefore valid, and it differs from the
estimate of an unstratified fit.""",
            f"""fixed number of strata. The marginal estimate is therefore valid under Theorem 1's conditions
in each stratum, and it differs from the estimate of an unstratified fit. The one-wrong limits of
[the conditioning terms]({T}) apply per stratum.""",
        ),
    ],
    "docs/technical-reference/dr-tmle/validation-programme.md": [
        (
            """- The interval beats a plain TMLE's by a material margin where one nuisance is badly estimated.""",
            """- The interval beats a plain TMLE's by a material margin where one nuisance is badly estimated,
  on that design. It does not show validity.""",
        ),
        (
            """Two measured quantities account for the shortfall, and they are one premise measured twice. The
second-order remainder that Theorem 1 assumes negligible does not vanish at these sizes. The
reported `se` runs about 10% short of the spread it covers in one drift cell, and about 16%
*long* in the other. The second is therefore not a separate defect in the variance estimator. `σ̂²_n` is
Theorem 1's own quantity, valid to first order exactly when the condition the first quantity fails
holds.""",
            f"""The reported `se` runs about 10% short of the spread it covers in one drift cell, and about 16%
*long* in the other. The programme attributed the shortfall to a second-order remainder that does
not vanish at these sizes. This attribution is withdrawn, under re-examination in [RM40]({RM40}).
The `g-drift` mechanism learner converges to an additive approximation of `g_0`, so that cell is
not inside Theorem 1's union condition. RM40 sizes this error.""",
        ),
    ],
}
for path, reps in edits.items():
    s = open(root + path, encoding="utf8").read()
    for a, b in reps:
        assert s.count(a) == 1, (path, a[:60])
        s = s.replace(a, b)
    open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
