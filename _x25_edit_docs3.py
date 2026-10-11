from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:70])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/user-guide/data-design.md",
    [
        (
            """  cross-fitted fit counts, so each treatment arm must appear in at least two clusters. C-TMLE
  refuses `cluster=` at every setting, and longitudinal TMLE refuses it above one fold.""",
            """  cross-fitted fit counts, so each treatment arm must appear in at least two clusters. C-TMLE
  refuses `cluster=` at every setting. Longitudinal TMLE cross-fits with whole-cluster folds.""",
        )
    ],
)
edit(
    "docs/user-guide/methods-learners.md",
    [
        (
            """distinct cluster labels and cutting them into near-equal parts. Ordinary TMLE and DR-TMLE accept
`id=` under cross-fitting. C-TMLE refuses `id=` at every setting, and longitudinal TMLE refuses it
above one fold. Cross-fitting reduces empirical-process bias. It does not establish positivity,
correct identification, or nuisance consistency.""",
            """distinct cluster labels and cutting them into near-equal parts. Ordinary TMLE, DR-TMLE and
longitudinal TMLE accept `id=` under cross-fitting. C-TMLE refuses `id=` at every setting.
Cross-fitting reduces empirical-process bias. It does not establish positivity, correct
identification, or nuisance consistency.""",
        )
    ],
)
edit(
    "docs/architecture-invariants.md",
    [
        (
            """A composition the package cannot support is refused by name before it costs a learner. Collaborative
TMLE refuses declared clusters at every setting, and cross-fitted longitudinal TMLE refuses them
above one fold, because no reviewed result covers a grouped draw of those splits.
*Reconsider when* a cluster-level result covers the selection path or the sequential recursion.""",
            """A composition the package cannot support is refused by name before it costs a learner. Collaborative
TMLE refuses declared clusters at every setting, because no reviewed result covers a grouped draw
of its selection splits. *Reconsider when* a cluster-level result covers the selection path. Every
outer split of a clustered fit, point treatment or longitudinal, is whole-cluster. `make_folds`
checks it for point treatment, and `LTMLE.fit` checks it with `check_integrity` after the draw.""",
        )
    ],
)
edit(
    "docs/references.md",
    [
        (
            """  clustering and point treatment. It does not derive this package's cross-fitted longitudinal
  recursion or its variance.""",
            """  clustering and point treatment. It does not derive this package's cross-fitted longitudinal
  recursion or its variance. The
  [natural-extension verdicts](technical-reference/natural-extension-verdicts.md) and
  [longitudinal clusters](technical-reference/longitudinal-tmle.md#clusters) state the step the
  package takes.""",
        ),
        (
            """No source above covers treatment-stratified grouped folds for an observational estimator. None
covers cross-fitted longitudinal TMLE with whole-cluster folds. The package refuses both.""",
            """No source above covers treatment-stratified grouped folds for an observational estimator, and the
package refuses them. None covers cross-fitted longitudinal TMLE with whole-cluster folds
directly. The package ships it as a natural extension of Díaz, Williams, Hoffman and Schenck
(2023), Theorem 3, with the cluster as the unit
([longitudinal clusters](technical-reference/longitudinal-tmle.md#clusters)).""",
        ),
    ],
)
print("ok")
