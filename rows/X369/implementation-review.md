# X369 implementation review: efd57bf0...b9b651de against plan rev 6

**Verdict: sound, ship after small text fixes. 0 blockers, 0 majors, 6 minors.**

The other review files of the row were not opened. Its scripts were scratch and are not kept.

## Verified, no finding

- **Holding.** Refits equal refits by hand in every bit for each route of the tests, and also for a callable rule beside a fitted visit next to a plan with a known-mechanism odds tilt (`tilt.py`). `keep_learners=True` gives the same refits. A tuned cap beside a fitted visit is refused under the jackknife as before.
- **Nothing else moved.** A static fit, a constant step and a scripted step that restarts give the same estimate, standard error and limits as main, bit by bit (`cmp.py`).
- **Index.** Regimen, fold and visit are right. The four mutants move refit values by .12 to .38, so `not same_refits` is no rounding effect. The unmutated base of that script differs by 0.
- **Stored estimator.** `_held_policies` is `None` on the result, after `loads(dumps())`, and its `refit` calls the step again.
- **Sentence.** Right on levels, contrasts, ratios, `rmst`, `rmtl`, restricted horizons, competing causes, `SDR`, fits without `id=`, a tuned cap beside a fitted visit, summaries and repr. Absent on fixed plans and their contrasts. The jackknife refuses the truncation curve, and the curve of a default fit shows no interval or reason.
- **Bands.** Plan 3.6 says bands refuse a fold-average target. They do not: `simultaneous=True` without `id=` gives a band. Its support reason and its summary do state the sentence, so nothing is missing (`bands.py`).
- **Refusals.** Several splits are refused before the step (fitted plan) and before any learner (fixed plan). The wider refusal for `replicate_variance="refit"` is right, since that covariance also reads the first split only. `TMLE` at a point checks the count (`tmle.py:8758`, `:8766`).
- **Departures.** Stamping the stored draw and the copies is right: the draw feeds the replay. The separate test module and the four spies are fine.
- **Tests fail when the claim is false.** Six mutations of a copy, each with the whole module: no holding (20 failures), policies left on the user's estimator (2), sentence on every estimate (2), sentence at mixed visits (1), draw not stamped (2), jackknife split refusal off (2).
- **T1 bit for bit.** Both sides run the same arithmetic in one process. It also passed twice with the BLAS thread limits unset.
- **Numbers.** All coverages and spreads on the pages match the outputs, except in finding 1.
- Ruff is clean. The four neighbouring modules run pass (355 tests). There is no compatibility code.
- **Not from this change.** One regimen with an odds tilt (declared mechanism) at visit 1 and a fitted policy at visit 2 raises `ValueError: X has 3 features, but LinearRegression is expecting 4`, under both variances. Main does the same, so it is loud and older. It needs its own row.

Not run: the docs build, mypy, the static tier, the fast suite.

## Minor

1. **`docs/technical-reference/inference.md`, "The limit near a tie": ".873 in the worst design tried" is not the worst.** For steps that read no outcome the row's own outputs have .868 (`evidence-review/rev3/choice.txt`, 300 clusters) and .872, .866, .869 for the cut on tied values (`probes/output-atom.txt`). The support text's 87% is right. Fix: "0.873 at 100 clusters and 0.868 at 300 in one design, and as low as 0.866 for a cut on tied values".
2. **Same section, the conditions leave out parts of plan 2.3.** Missing: the clusters represent their population; each fold keeps a positive share of them; the masses are scaled to mean 1, without which $\sum w_i^2=O(J)$ depends on the unit of the weights; bounded cluster means and coefficients; and random masses need a bound on their tail. The rest is faithful, including what a fixed regimen needs and what is not claimed. Fix: add these to the first two bullets.
3. **`inference.md:2790-2855`, the new heading takes over a paragraph.** "`replicate_variance="refit"` on a replicate design ships ... where this jackknife is refused" closed the section "Cluster jackknife". It now stands under "A fitted policy under the jackknife", where "this jackknife" and "these refits" read as the fitted-policy ones. Fix: move the new subsection below that paragraph.
4. **`docs/user-guide/longitudinal-plans.md:231`, "The result's summary repeats this warning" is not always true.** The section is also about doses, and a step that returns a dose gets no note. Fix: "At a visit with treatment categories, the result's summary repeats this warning".
5. **`estimator.py:5628`, a mixed visit gets no sentence even when the step switches only the category.** Plan 3.6 says "a visit that is not continuous". Input: treatment `["V1", "D"]` and a step that returns `V1` to 1 or to 0 by fold with the same shift of `D`. The interval is shown with no sentence (`mixed.py`). The default variance only, since the jackknife refuses such a visit. The departure is defensible, because `inference.md` says "categorical visit", but no text names the gap. Fix: say in `inference.md` that a visit with a dose, alone or with categories, does not state it though the limit applies to its categories; or stamp it where the returned policies move a categorical component.
6. **`estimator.py:5639`, a copy inside a withheld contrast can keep an interval without the sentence.** When a refit fails, the level is withheld and gets no sentence, but the copy in `contrast.components` keeps its influence-curve interval. Input (`component.py`): the survival fit with 240 rows, `r["ate_regimen[p, fold average vs b @ t=2]"].components[0]` has `ci` (.562, .870) and no sentence, while the level and the contrast are withheld. That the copy keeps an interval is older. Fix: stamp each copy by its own `supplies_inference` and name.

## Answers of the build

All six stand and are repaired in cleverly-tmle `a5522776`: 1 and 2 in the text of `inference.md`; 3 by moving the section; 4 in the wording; 5 by stamping every visit that holds a category, a mixed one included; 6 by stamping each copy by its own interval, with a test. The older fault under "Not from this change" is [X407](../X407/scope.md).
