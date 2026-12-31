**086d9713 — accept with a minor test correction.**  
**e9c4593a — request changes. A zero-weight hazard defect survives the merge.**

| Severity | Count |
|---|---:|
| Blocker | 0 |
| Major | 1 |
| Minor | 2 |

## 1. The test — 086d9713

**Minor — the repair is justified, but loses coverage.** `tests/unit/test_projection_guard.py:195–220`

I refitted all three draws.

| Draw | Term | Plug-in SE | Public SE | Effective df |
|---|---|---:|---:|---:|
| 33467 | r | 0.1793935240 | Withheld | None |
| 33547 | q | 0.0863276916 | 0.0863276916 | 3.86173282 |
| 5193 | t | 0.0345735092 | 0.0345735092 | 2.62553016 |

**33467 status — no finding.** The `rule` regimen at horizon 3 has the following scored cell, confirmed by inspecting the outcomes during the fit.

| Visit | Treatment level | Followers | Outcomes |
|---|---:|---:|---|
| 2 | 1 | 10 | Ten zeros |

The status is correctly `constant_node_plugin`.

**Standard errors — no numerical finding.** Both accessors call `_plugin_std_error()`. The public accessor first checks whether inference is available. `src/cleverly/inference/influence.py:3636–3646,3665–3672`.

**33547 limits — no finding.** My independent calculation was

\[
-0.0405785875011 \pm
t_{0.975,\,3.86173281768}\times0.0863276915961
=(-0.2836853908,\ 0.2025282158).
\]

The replacement limits pass at the specified tolerance.

**Lost coverage.** Line 215 no longer exercises the public SE on either shown draw. Line 220 checks public limits for 33547 only. Draw 5193 could lose inference without failing these assertions.

The smallest SE repair is to replace line 215 with

```python
assert (estimate.plugin_std_error if draw == 33467 else estimate.std_error) == pytest.approx(error, abs=2e-5)
```

The old 33467 limits pinned a different reference, **7.02849665698 df**. Independently reconstructing the cluster reference and temporarily disabling the level check both reproduced it. The latter returned `(-0.4626604525, 0.3850392954)`.

The withheld estimate intentionally loses its reference. Its diagnostic interval is `(-0.3904154247, 0.3127942675)`. The old limits therefore cannot be restored with a `plugin_interval` assertion. See `influence.py:1357–1363,5597`.

To preserve that specific reference calculation, import `ClusterReference` from `cleverly.inference.influence` and add this assertion inside the 33467 branch.

```python
assert ClusterReference(result.data.cluster).with_deciding(result.estimates).reference_df(estimate.name, estimate.influence_curve) == pytest.approx(7.028496657)
```

I verified the expression on the unmodified fit.

## 2. The merge — e9c4593a

### Major — zero-weight histories can withhold a hazard interval

`src/cleverly/longitudinal/hazard.py:1045–1067,1083–1098,1158–1166,3157`

The hazard engine correctly excludes zero-weight observations when determining whether a fitted cell is constant. It then determines whether the regimen reads that cell using `self.q[regimen] > 0`, without excluding zero-weight histories.

Consequently, a regimen can read a constant arm exclusively through histories that have no observation weight. The scored-level check excludes those histories.

This defect existed in both parents. The merge preserves it.

**Reproduction**, using the existing unit-test fixture:

```python
import tests.unit.test_positive_weight_nodes as u
from cleverly.longitudinal import DynamicRegimen

x = u._sample()
x.loc[x.A == 1, ["Y1", "Y2"]] = 0.
x["W"] *= 1.
x.loc[x.wt == 0, "W"] = 2

for engine in ["hazard", "iterated_mean"]:
    for zero in [False, True]:
        rule = DynamicRegimen(
            "r",
            (lambda h: 1. * (h["W"] > (1 if zero else 2)),),
            rule_kind="known",
        )
        r = u.LTMLE(
            {"r": rule}, n_folds=2, repeats=2,
            random_state=0, horizons=[2],
            survival_model=engine,
            outcome_learner=u.LinearRegression(),
            treatment_learner=u.LogisticRegression(),
        ).fit(x, **u.PANEL)
        e = next(iter(r.estimates.values()))
        print(engine, zero, e.psi, e.inference, e.plugin_std_error)
```

Output, rounded:

```text
hazard        False  0.3449366331  influence_curve       0.0316507835
hazard        True   0.3449366331  constant_node_plugin  0.0316507835
iterated_mean False  0.3455633916  influence_curve       0.0318298163
iterated_mean True   0.3455633916  influence_curve       0.0318298163
```

The data, folds and positive-weight assignments are identical. Only the assignments at zero-weight histories change.

I also temporarily masked the regimen probabilities by positive observation weight inside `constant_nodes` and `boundary_cells`. Both hazard fits then returned `influence_curve`, with their numerical estimates unchanged.

**Repair:** apply the positive-observation-weight mask consistently when selecting regimen-owned cells, including the multinode path. Add the reproduction as a regression test.

### Remaining merge checks

Both parent changes survive. The two checks deliberately have different populations.

| Check | Result | Source |
|---|---|---|
| Iterated-mean fitted target | No finding. Exact endpoints use positive-weight fitted rows, including the stored regression target. | `sequential.py:4271,5381–5389,5425–5431` |
| Scored treatment levels | No finding. Positive weight, observed horizon, survival risk set and nonzero final score are required. | `sequential.py:5287–5333` |
| Hazard cell fitting | No finding in cell counting. The regimen ownership defect above remains. | `hazard.py:3157–3173,6040–6081` |
| Blip projections | No finding. The independent constant-cell check uses observation times projection weight and the slot-specific observed outcomes. | `blip.py:949–989` |
| Working-model projections | No finding. Live design rows require positive observation and projection weights. Pooled and independent blocks are checked separately. | `_model_scope.py:191–194`, `estimator.py:7870–7890,7946–7963` |
| Pooled regression refusal | No finding. Its all-fitted-row exception is intentional and tested. | `msm.py:711–735`, `test_positive_weight_nodes.py:224–245` |
| Isotonic projection and kept bound replay | No finding. Hits precede projection, propagate through pooled blocks and are recomputed on replay. | `estimator.py:5137–5140,11850–11851,16308–16312,16372` |
| Training folds | No finding. Training complements use their own positive weights. A constant training complement alone does not flag the stitched fit. | `sequential.py:6447,6516,5381–5389` |
| Repeats | No finding in status aggregation. The hazard counterexample reaches the repeated report. | `test_constant_level.py:324–335` |
| Replicate refits and cluster jackknife | No finding. Both suppress the new level check in deletions, retain the whole-node checks and preserve the full fit's withholding. | `estimator.py:8574,8713,11893–11908` |

**Can one rule read rows the other excludes? Yes.** The fitted-target check can read positive-weight fitted rows with zero clever weight. The final-score check excludes them. Projection support can narrow the latter further. Earlier survival events can contribute to a working-model cell's observed outcome while being absent from the final horizon risk set. These differences follow the respective definitions.

The zero-weight hazard ownership example is the exception that requires correction.

**Status order — no finding in implementation.** `estimator.py:7407–7413` and `_inference_status.py:2807–2838` retain the registered precedence. A fitted endpoint outside supplement reach and a constant scored level both lead to `constant_node_plugin`. An eligible supplement does not rescue a varying node with a constant treatment level. A pre-existing withholding status can survive the bounded-mean check.

## 3. The four resolved passages

`git show --remerge-diff` identified exactly the four documentation conflicts.

| Passage | Assessment |
|---|---|
| `docs/architecture-invariants.md:325–345` | No finding in conflict resolution. Both the scored-level machinery and main's fitted-row rule, refit behavior and pooled exception remain. Its adjacent endpoint statement needs the qualification below. |
| `docs/technical-reference/inference.md:1865` | No finding in conflict resolution. Retains constant treatment levels, unresolved coefficient support and positive-weight fitted targets. The supplement exception applies to eligible whole-node boundaries. |
| `docs/technical-reference/longitudinal-tmle.md:1613–1676` | No finding in the substantive merge. The level rule, positive-weight example, fold distinction, initial-prediction requirement and pooled exception survive. The endpoint table needs qualification. |
| `docs/technical-reference/scope-and-refusals.md:69–76` | Retains the positive-weight condition and within-treatment-level cost rule. The unconditional endpoint status is inaccurate. |

**Minor — endpoint status described too broadly.** `scope-and-refusals.md:73–74`, `longitudinal-tmle.md:1672`, `architecture-invariants.md:347–348`.

I set both outcomes to zero in arm 1 of the positive-weight fixture. The resulting arm estimates were

```text
SDR                         0.0  constant_node_plugin
LTMLE                       0.0  out_of_range_plugin
LTMLE, two folds, repeats=2 0.0  constant_node_plugin
```

`influence.py:379–385` preserves an existing withholding status. The endpoint text should say that a risk of zero or one has no interval and takes `out_of_range_plugin` **unless an existing withholding status takes precedence**.

The scope passage should also distinguish a zero hazard at an earlier visit from an iterated-mean regression carrying later events, as `longitudinal-tmle.md:1651–1654` already does.

## Verification and limits

| Individual test file | Passed |
|---|---:|
| `test_projection_guard.py` | 29 |
| `test_positive_weight_nodes.py` | 46 |
| `test_constant_level.py` | 151 |
| `test_working_model_constant_cells.py` | 68 |
| **Total** | **294** |

The first projection-guard run had eight failures from the missing `xdist_group` marker. Installing `pytest-xdist` in the virtual environment resolved all eight.

I did not run a study, the full suite or the historical replay. I did not independently exercise every combination of hazard slot layout, censoring, projection, weight type and refit method. The demonstrated hazard failure uses the held-treatment layout.

## Commands and tools

One persistent Bash session, accessed through the shell execution and session-input tools. The cloud runtime guidance was read before setup. No application, external repository browser, GitHub CLI or connector was used for the review.

The command inventory below groups repeated source-inspection commands and omits machine-specific directory prefixes.

```sh
bash --norc -i
stty -echo
export GIT_PAGER=cat
mkdir -p "$REVIEW"
cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone \
  '/*' '!/tests/canonical/' '/tests/canonical/**/*.py'
git -C tmle checkout -q 086d9713abea38ae1dd17a90fdb3a743d673026d
cd tmle

git --version
git show --format= HEAD
git show --format= --remerge-diff HEAD~
git show --format= --remerge-diff e9c4593a1
GIT_NO_LAZY_FETCH=1 git show --remerge-diff --format= HEAD~
git diff --stat HEAD~^1 HEAD~ -- src
git diff --stat HEAD~^2 HEAD~ -- src
git diff --name-only HEAD~^1 HEAD~ -- tests/unit
git diff HEAD~^1 HEAD~ -- src/cleverly/longitudinal/sequential.py
git diff HEAD~^2 HEAD~ -- src/cleverly/longitudinal/sequential.py
git diff HEAD~^1 HEAD~ -- src/cleverly/longitudinal/blip.py
git diff --name-only HEAD~^1 HEAD~ -- src/cleverly/longitudinal/hazard.py
git diff --name-only HEAD~^2 HEAD~ -- src/cleverly/longitudinal/hazard.py
git status --short

python -V
which rg
which uv
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
python -c 'import numpy,scipy,pandas,pytest'
python -c 'import cleverly'
python -m venv --system-site-packages "$VENV"
"$PYTHON" -m pip install -q pytest
"$PYTHON" -m pip install -q narwhals cloudpickle 'scikit-learn>=1.8'
"$PYTHON" -m pip install -q pyarrow
"$PYTHON" -m pip install -q pytest-xdist

"$PYTHON" -m pytest -q tests/unit/test_positive_weight_nodes.py
"$PYTHON" -m pytest -q tests/unit/test_constant_level.py --disable-warnings
"$PYTHON" -m pytest -q tests/unit/test_projection_guard.py --disable-warnings
"$PYTHON" -m pytest -q tests/unit/test_working_model_constant_cells.py --disable-warnings
```

Additional shell commands used were `ls`, `nl`, `sed`, `rg`, `grep`, `cat`, `head`, `tail`, `cut`, `wc`, `echo`, `jobs` and `history`. Python probes used `-c`, standard input and temporary scripts for the three draw refits, scored-outcome tracing, Student quantiles, cluster-reference reconstruction, endpoint status comparison, zero-weight assignments, repeated fits, whole-node checks and the in-memory hazard-mask diagnostic.

No tracked source changes, commits or pushes were made.

## Note on the files

The probes that this report does not print in full were not kept.
