# X167 promise inventory (C1)

Pinned cleverly-tmle commit: `4b50873d` (main, 2026-12-10). One line per promise, with the probe
(`probes/pNN_*.py`) or coverage item that tests it. Sources: the `cleverly.learners.torch`
package and `TDTransformer` docstrings, the `longitudinal/joint.py` module docstring,
`docs/user-guide/methods-learners.md` (UG-M "One network for every time point"),
`docs/user-guide/longitudinal-estimators.md` (UG-E), `docs/user-guide/run-time-and-memory.md`
(UG-R "The joint network"), `docs/technical-reference/longitudinal-tmle.md` (TR "The Deep LTMLE
joint learner", "Memory"), `docs/technical-reference/scope-and-refusals.md` (SR "The Deep LTMLE
joint learner"), `docs/technical-reference/method-evidence/deep-ltmle-stack.md`, support rows
G63 and G68. The roster gives X167 no tutorial.

Owned elsewhere: the shipped LTMLE recursion and its guard calibration (X163); X94 (row thread)
owns the stack study's numbers, read here only for label honesty.

## Torch layer and access (T8 a, b, c)

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | the docs examples run (`fit_panel`, `panel_inputs`, `build_module`, hooks, `module=`) | UG-M | doctest and doc runtime in the fast suite; p02 |
| P2 | the network is reachable at both levels: `fit_panel` on `panel_inputs` equals the kept fold network; `build_module()` returns a module with the trained weights | UG-M | p02 (q diff 0.0) |
| P3 | `keep_learners=True` keeps each fold's network as `fitted_learners["joint"][k]`; default keeps the training record only | UG-M | p02 |
| P4 | pickling and `save`/`load` of a joint fit change no number | TDTransformer `__getstate__` | p02 (exact; ensemble 4.5e-8, float32) |
| P5 | a fixed `random_state` repeats; `n_jobs` changes no number; torch threads and global RNGs are restored | TDTransformer docstring | p01 |
| P6 | device handling: networks train on CPU unless moved; `build_module` can be moved | UG-M | p02 (cpu) |
| P7 | without torch, construction succeeds and fitting raises an `ImportError` naming `cleverly[torch]` | package docstring | p03 (subprocess with torch blocked) |

## Joint fit (T8 d, e, f)

| # | promise | source | check |
| --- | --- | --- | --- |
| P8 | node ordering: every head reads only earlier tokens of the same unit; the causality probe refuses a look-ahead network | UG-M, TR | unit tests `test_joint_seam.py`, `test_torch_joint_learner.py` (37 seam tests pass at the pin) |
| P9 | censoring: retention heads replace the censoring mechanism; a node or fold with no censored unit has factor one | TR | code read (`_censoring_factors`, sequential supplied-factor path); seam tests |
| P10 | one-node and shipped agreement: given the shipped fit's numbers the joint seam reproduces the shipped LTMLE | TR | `test_stub_reproduces_the_shipped_fit` and its mutation controls (pass) |
| P11 | refusals: pooled hazards, stochastic and incremental policies, repeated outcomes, separable arms, MSM, Markov order, non-binary nodes, competing risks, other estimators and subclasses refuse with a named reason | SR | p03 (all refuse, `api_redirection`); seam tests |
| P12 | a joint fit without the stack reads `experimental`, nearest G63 | UG-M, G63 | p01, p05 |
| P13 | the stacked fit reads `supported` on a cross-fitted censored five-node survival panel, "always or never treat" | UG-M, UG-E, G68 | p05: supported also for other static plans (**X167-F2**) |

## Scale and memory (T8 g, h; C6)

| # | promise | source | check |
| --- | --- | --- | --- |
| P14 | the LTMLE memory guard predicts the whole call's peak and covers LTMLE with every outcome form | TR "Memory" | p07: predicts the shipped arrays, 15 times under the joint fit's peak (**X167-F1**) |
| P15 | `predict_batch_size=` caps what one prediction pass holds | UG-R | p06 (prediction adds under 0.15 GB); training has no such cap (**X167-F1**) |
| P16 | the joint fit is usable at the audit's R0 and R1 | plan section 4 | scale cells: out of memory before R0 (**X167-F1**) |
| P17 | about 45 s at 2,000 units, 5 nodes, two folds, one thread (UG-R's own small law) | UG-R | default-network cell at p = 100: 214 s at ten folds (wider law, not the same claim; no finding) |
