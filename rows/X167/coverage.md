# X167 coverage

Pinned cleverly-tmle commit `4b50873d`. Verdicts: pass, a finding id, an alarm, pending, or n/a
with the reason. Probes are in `probes/`; each runs from the cleverly-tmle clone in the cloud venv
(`cleverly[dev,torch]` with CPU torch 2.15, scikit-learn 1.9.1, Python 3.13) as
`PYTHONPATH=<plans>/rows/X167/probes python <plans>/rows/X167/probes/pNN_*.py` (p06 and p07 take
`PYTHONPATH=<plans>/external-review/library-audit-2026-12-06`). Small laws come from
`tests/unit/_joint_seam_support.simulate` (`probes/_common.py`); scale cells use the audit
harness's longitudinal law through `probes/deep_route.py`.

## C1 promise inventory

| item | verdict |
| --- | --- |
| inventory written | pass: [promises.md](promises.md), P1 to P17 |
| row tutorials | n/a: the roster assigns X167 none |

## C2 correctness

| item | verdict |
| --- | --- |
| known truth, network-only fit | pass by the registered G63 study (read, not rerun): SE 8 to 16% wide, coverage 95.4 to 96.4%, as UG-M states; label `experimental` |
| known truth, stacked fit | pass by the registered S-d study (X94, read): two limits stated on G68 (always-treat SE 5 to 6% wide; bias 0.15 to 0.22 SD), label `supported` with those limits |
| shipped agreement through the seam (one network replaced by the shipped fit's numbers) | pass: `test_stub_reproduces_the_shipped_fit` with three mutation controls (censoring flip, treatment head one node late, stitched observed pass); 37 seam tests pass at the pin |
| reproducibility: repeat, `n_jobs=2`, unset learner seed with fixed estimator seed | pass (p01): equal frames |
| global state: torch threads, numpy and torch global RNGs | pass (p01): restored, untouched |

## C3 edge inputs

| item | verdict |
| --- | --- |
| a node with no censored unit; a fold with no censoring; a constant fold target | pass by seam tests (`test_a_node_with_no_censored_unit_has_factor_one`, `test_a_fold_with_no_censoring_has_retention_one`, `test_a_fold_with_a_constant_target_takes_the_constant`) and code read (`_censoring_factors`, supplied-factor path) |
| a treatment node constant in a training fold | pass (p03): general `LongitudinalError` naming the missing level, as for the shipped LTMLE |
| other node counts (3, 6) | pass (p05): fits run, read `experimental` |

## C4 refusals

| item | verdict |
| --- | --- |
| documented refusal table (SR) | pass (p03 and seam tests): pooled hazards, stochastic policy, incremental tilt, repeated outcome, separable arms, Markov order, non-binary node, competing risks, other estimators, subclasses, attribute set after construction; each `api_redirection` with a named reason |
| no torch installed | pass (p03): construction works; fit raises `ImportError` naming `cleverly[torch]` |
| study API | pass: `joint_learner=` and `joint_initial=` refused with a redirection to the estimator (`methods.py` refusals) |

## C5 label honesty

| item | verdict |
| --- | --- |
| network-only fit reads `experimental`, nearest G63 | pass (p01, p05) |
| stacked fit inside G68 reads `supported` with its limits | pass (p05) |
| stacked fit on uncensored, three- or six-node panels | pass (p05): `experimental`, nearest row and differing key named |
| stacked fit on other static plans | **X167-F2** (minor, docs): `supported`, as the key says; the user guide says "always or never treat" |

## C6 scale

| item | verdict |
| --- | --- |
| memory, n ladder 2k to 30k at p = 100 | **X167-F1** (blocker): about 120 design copies, 12.2 GB peak RSS at 30k, about 39 GB extrapolated at R0 |
| memory guard against measured peak | **X167-F1**: predicts the shipped arrays (65.7 MiB at 2k against a 1,019 MiB peak) |
| padding cost (T8 h) | **X167-F1**: every token padded to the baseline width (355 of which a time token uses at most 10); codes cut it to 94 designs, still about 12 GB at R0 |
| overhead exponent in n (tiny network) | pass: 0.98 (walls 21, 53, 112, 300 s at 2k, 5k, 10k, 30k) |
| R0 and R1 cells, default network time class | pending X167-F1: cannot run on 15 GB. The default network took 214 s at 2k (loaded machine), so R1 extrapolates to roughly 3 h if epochs stay near 50 (slow class); rerun after the fix |
| p ladder | pending X167-F1 (memory grows with the baseline width, which the fix changes) |

## C7 API

| item | verdict |
| --- | --- |
| public symbols (10) exported and documented | pass: `test_the_torch_module_list_is_complete`; API page lists them |
| both levels of access (estimator, `fit_panel`/`build_module`) | pass (p02) |
| hooks survive pickling | pass (p02) |
