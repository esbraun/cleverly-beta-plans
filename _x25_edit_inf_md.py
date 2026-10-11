from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:70])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/inference.md",
    [
        (
            " reported baseline stratum. `LTMLE` takes `id=` in sample only. [Clusters](#clusters) gives the reason |",
            " reported baseline stratum. `LTMLE` applies the rule in sample and under cross-fitting. [Clusters](#clusters) gives the reason |",
        ),
        (
            """Two estimators refuse `cluster=` rather than draw that split. Collaborative TMLE refuses it at
every setting, and longitudinal TMLE refuses it above one fold. The
[fold and outcome-scale rules](cv-tmle.md#fold-and-outcome-scale-rules) give the audit and both
messages.""",
            """Collaborative TMLE refuses `cluster=` at every setting rather than draw that split. The
[fold and outcome-scale rules](cv-tmle.md#fold-and-outcome-scale-rules) give the audit and the
message. Longitudinal TMLE draws whole-cluster folds, and
[longitudinal clusters](longitudinal-tmle.md#clusters) states its step.""",
        ),
        (
            "The rule applies to the in-sample `LTMLE` fit too, whose data hold no baseline strata.",
            "The rule applies to the in-sample and the cross-fitted `LTMLE` fit too, whose data hold no\nbaseline strata.",
        ),
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "| longitudinal `msm=` with `n_folds > 1` | [MSM projections](msm-projections.md#the-longitudinal-projection). It needs an unsaturated projection property and a repeated-sampling study for coefficient inference |",
            "| longitudinal `msm=` with `n_folds > 1` | [MSM projections](msm-projections.md#the-longitudinal-projection). It needs an unsaturated projection property and a repeated-sampling study for coefficient inference. [X27](../roadmap.md#x27-cross-fitted-longitudinal-msm-targeting) holds the work |",
        ),
        (
            "on a `TMLE`, `DRTMLE`, or in-sample `LTMLE` fit with `id=`",
            "on a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=`",
        ),
    ],
)
p = Path("docs/technical-reference/scope-and-refusals.md")
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
kept = [line for line in lines if not line.startswith("| `LTMLE` with `id=` above one fold |")]
assert len(kept) == len(lines) - 1
p.write_text("\n".join(kept), encoding="utf-8", newline="\n")
print("ok")
