# Batch E: independent review, repeat on the fix

# Verdict — Request changes

**2 blockers · 2 major · 2 minor**

Verified library HEAD **`f5e9ce24`** (`f5e9ce248a68458ab874dba162c499010d2eb4fb`) and plans HEAD `d0bcf90a3298dea2413629eb4f45b74649dd91fa`.

The original counterexamples are repaired. The broader availability promise still fails, and the crossed test passes with a deliberately falsified row.

## The 11 original findings

| # | Finding | Status | Independent check |
|---|---|---|---|
| 1 | Sampling-design exclusions | Closed | Both sampling designs refused the six unsupported targets. Regime means and contrasts also refused. |
| 2 | Longitudinal replicate weights | Closed | Both BRR designs excluded all three baselines. Fixed doses without replicates retained four g-formula fits. |
| 3 | Fabricated availability and extra hint | Closed | The original mutations failed the fixed, case, phase and paired-BRR tests. A different mutation survives, reported below. |
| 4 | Restricted treatment adjustment | Closed | Both projection scales excluded collaborative TMLE. Missing-outcome ATE retained the feasible in-sample route. |
| 5 | Missing treatment | Closed | In-sample TMLE, DR-TMLE and per-arm OAT planned 3, 309 and 5 fits. Clustered OAT refused. |
| 6 | Weighted known probabilities | Closed | The difference projection required `guard=()`. The binary example planned 20 fits. |
| 7 | Negative outcomes and log ratios | Closed | TMLE, collaborative TMLE and EP were unavailable, including EP without a fixed basis. |
| 8 | Clustered alternatives | Open | The original projection, continuous risk-ratio and missing-treatment examples pass. Missing-outcome natural-course targets still receive impossible derivative advice. |
| 9 | Documentation guarantees | Open | The bounds and admission-prefix corrections pass. The learned-rule statement still has a counterexample. |
| 10 | Quadratic PSU counting | Closed | Grouped counts, zero-live strata and fold assignments passed. The 16,000-PSU layout averaged 1.90 ms. |
| 11 | Weakened shared assertions | Closed | The five changed assertion sites rejected the wrong strategies or added advice tested against their revised expressions. |

## New findings

### 1. Blocker — The crossed test accepts an incorrectly unavailable TMLE row

`tests/unit/test_causal_study.py:2573–2598`

**Input.** Use `_point_questions("delta", True)` and its conditional log-ratio projection. Change the TMLE row in memory to unavailable, remove `only`, and supply a refusal record.

The denied-plan generator tries four configurations independently.

| Settings | Preview |
|---|---|
| Defaults | `CapabilityError` |
| `cross_fit=False` | `CapabilityError` |
| `q_bounds=(-1, 5)` | `CapabilityError` |
| `q_bounds=(0, 5)` | `CapabilityError` |
| `cross_fit=False, q_bounds=(0, 5)` | **3 fits** |

The last configuration is the actual advertised solution. The generator omits it.

I ran the entire crossed test with this mutation applied to the six applicable missing-treatment designs. **The test passed.**

The test catches fabricated positive offers, ordinary false exclusions and the appended greedy alternative. It does not establish both directions of the promise.

**Confidence:** High.

**Smallest fix:** Include joint settings in `_denied_plans`, starting with in-sample fitting plus zero-based bounds. Pin the expected availability of the missing-treatment log-ratio row independently and retain this mutation as a regression test.

### 2. Blocker — Coincident treatment and outcome missingness produces impossible offers

`src/cleverly/study.py:8112–8118,8143–8149`  
`src/cleverly/estimators/ctmle.py:3308–3316`  
`src/cleverly/estimators/iptw.py:927–959`  
`rows/X248/pr-body.md:7–9`

**Input.** Ten rows suffice.

```python
i = np.arange(10)
df = pd.DataFrame({
    "A": i % 2,
    "Y": i // 4 % 2,
    "D": (i % 4 < 2).astype(int),
    "u": i / 10,
})
df["A"] = df.A.where(df.D == 1)
df["Y"] = df.Y.where(df.D == 1)

effect = CausalStudy(
    df,
    design=PointTreatment(
        treatment="A", outcome="Y", adjustment=("u",),
        treatment_missingness="D", missingness="D",
    ),
).identify(ATE())
```

| Method | Listing | Preview |
|---|---|---|
| Collaborative TMLE | Per-arm OAT and `cross_fit=False` | `ValueError` |
| Adaptive IPTW | Unrestricted | `DataError` |
| Adaptive IPTW, in sample | No hint | **45 fits** |

The OAT error says `inside the sample: no recorded row has a missing outcome`. Adaptive IPTW reports that the training complement holds no row with `Delta = 0`.

These failures are knowable before drawing folds. The entire dataset has zero treatment-recorded rows with missing outcomes. No partition can supply one. The same failures occurred with 40 and 240 rows.

Main `635c98ff` also gave incorrect availability here. The PR explicitly claims settings for missing treatments or outcomes, and the repaired collaborative hint itself recommends a configuration that cannot run.

**Confidence:** High.

**Smallest fix:** Share the recorded-row observation-support condition with the listing. Exclude collaborative TMLE where its sole eligible composite strategy cannot fit, and give Adaptive IPTW the in-sample hint.

### 3. Major — Clustered natural-course targets receive impossible derivative advice

`src/cleverly/estimators/ctmle.py:2125–2142,2624–2636`  
`src/cleverly/estimators/tmle.py:7408–7460`  
`docs/technical-reference/cv-tmle.md:488`

**Input.** Clustered binary treatment and outcome, some outcomes missing, direct `CTMLE` requests with `estimands=["ey_obs"]` or `estimands=["ate", "par"]`.

The greedy refusal recommends `CollaborativeTMLEMethod(strategy='derivative')`.

| Requested targets | Derivative, cross-fitted | Derivative, in sample | Ordinary TMLE, in sample |
|---|---|---|---:|
| `ey_obs` | Refused | Refused | 3 |
| `ate`, `par` | Refused | Refused | 3 |

The derivative refusal begins `NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and, for point estimates, the per-arm outcome-adaptive CTMLE`.

Per-arm OAT itself refuses clustering. The mean-group membership check therefore admits an impossible recommendation.

**Confidence:** High.

**Smallest fix:** Suppress derivative advice when the resolved targets satisfy `_reads_natural_course(data, names)` under the engine's missing-outcome contract. Preserve the special treatment of `estimands="all"`.

### 4. Major — Constructing clustered advice can replace the engine's original exception

`src/cleverly/estimators/ctmle.py:2121–2130,4587–4594`

**Input.** A clustered point-treatment dataset and direct estimator calls with malformed declarations.

| Constructor argument | Parent `f78182cf` | Reviewed HEAD |
|---|---|---|
| `estimands=42` | Clustered `CapabilityError`, F22 | `TypeError: 'int' object is not iterable` |
| `estimands=[[]]` | Clustered `CapabilityError`, F22 | `TypeError: unhashable type: 'list'` |
| `effect_modification="bad"` | Clustered `CapabilityError`, F22 | `AttributeError: 'str' object has no attribute 'scale'` |

The new advice calculation runs before the clustered refusal is constructed. Its exceptions escape, changing the first refusal, its type and its structured code. These are malformed inputs, so I found no evidence of changed numerical results.

**Confidence:** High.

**Smallest fix:** Make alternative construction safe for unresolved declarations. Validate the projection type before reading `scale` and handle invalid estimand types with neutral advice while preserving the original F22 refusal.

### 5. Minor — Continuous longitudinal outcomes still have unrestricted rows that refuse

`src/cleverly/study.py:8080–8095`  
`src/cleverly/longitudinal/estimator.py:666,12163`

**Input.** One binary treatment visit, 40 rows, `A=i%2`, baseline `u=i/40`, continuous outcome `Y=u**2`, and a contrast between `(0,)` and `(1,)`.

| Method | `only` | Default preview | With `q_bounds=(-1, 2)` |
|---|---|---|---:|
| TMLE | `None` | `LongitudinalError` | 30 |
| SDR | `None` | `LongitudinalError` | 40 |
| IPSI | `None` | `LongitudinalError` | 40 |
| G-computation | `None` | `CapabilityError` | 3 |
| Riesz TMLE | `None` | `LongitudinalError` | 740 |

The same mismatch occurred in the two-visit fixture, including the applicable paired-BRR rows.

Main `635c98ff` gave identical results on the one-visit example. The PR makes no specific claim about continuous longitudinal outcome-scale hints.

**Confidence:** High.

**Smallest fix:** Extend the longitudinal listing refinement to supply bounds for these engines when their default scale checks require them. Add a continuous-outcome panel to the crossed test.

### 6. Minor — The learned-rule docstring still overstates default eligibility

`src/cleverly/study.py:7971–7977`

**Input.** Identify `LearnedRuleValue(LearnedRule())` on either `_catalog_effect("phase")._study` or `_catalog_effect("case")._study`.

Both studies have binary outcomes, so the scale is fixed. Both correctly list no available method. Both default TMLE previews refuse with X7, beginning `This option's curve is not the normalised weight times a curve at the tilted law`.

The revised docstring says the default method fits the stacked report when the outcome scale is fixed. That qualification alone remains insufficient.

**Confidence:** High.

**Smallest fix:** Qualify the learned-rule paragraph with “On a design that admits the learned-rule target and method” before describing the report settings.

## What I found sound

- **Sampling validation order — no finding.** The extracted helper preserves the engine's ordered checks for estimator type, replicates, clustering, second coarsening, known law, bootstrap, options, interventions, targeting and treatment route. Learner checks remain afterward.
- **Other extracted engine checks — no finding.** The OAT and incremental treatment-pool refusals preserve their conditions, codes and remedies. The composite and longitudinal baseline helpers preserve their existing guards.
- **Engine comparison — no finding beyond the clustered cases above.** Across 321 sampling checks and preview records against `f78182cf`, the only differences were the intended removal of derivative advice from two clustered projection refusals.
- **PSU layout — no finding.** The 64 seeded layout and fold-assignment checks passed, including empty strata.
- **Other clustered alternatives — no finding.** Mixed ATE/ATT requests correctly omitted derivative advice. Eligible ATE/ratio combinations retained it. Working-model and learned-rule requests reached their earlier dedicated refusals. The exercised three-arm and ordinary missing-outcome ATE controls behaved consistently.
- **Original mutation repairs — no finding.** Fabricated exclusions-test offers and the extra greedy hint were rejected. Exact shared assertions restored the tested protections.
- **Other changed documentation — no finding.** The sampling and baseline exclusions, conditional-effect support qualification, natural-course bounds exception and functional-admission prefix distinction matched the exercised behavior. Missing continuous natural-course mean and PAR planned 20 and 30 fits with bounds and refused in sample without them.
- **Positive controls — no finding.** Fixed-dose g-formula planned four fits, paired and unpaired derivative fits planned two and ten, and separable hazard one-step targeting planned 90.

## What I could not check

- I did not run a full suite, validation study, Sphinx build or static type checker.
- The full test module import required unavailable `pyarrow`. I extracted the relevant fixtures and test functions and ran them directly. The unmodified crossed test passed before mutation.
- The shared assertion checks used the revised assertion expressions and regexes. I did not execute all five enclosing test modules.
- The unavailable-method comparisons are finite probes supplemented by source inspection. I did not establish exhaustive equivalence for every estimator configuration or fitted numerical result.

Both checkouts retained clean tracked-file status. Nothing was pushed.

## Commands and tools used

One persistent Bash shell, using shell execution and shell-input tools only. All temporary review scripts, dependencies and comparison sources stayed inside the library clone.

**Checkout and verification**

```bash
git clone --filter=blob:none --no-checkout <library-url> /dev/shm/tmle
cd /dev/shm/tmle
git sparse-checkout set --no-cone '/*' '!/tests/canonical/*'
git checkout --detach f5e9ce248a68458ab874dba162c499010d2eb4fb

git clone --filter=blob:none --no-checkout <plans-url> /dev/shm/plans
cd /dev/shm/plans
git sparse-checkout set --no-cone '/rows/X248/*' '/rows/X277/*' '/rows/X278/*' '/rows/X279/*'
git checkout --detach d0bcf90a3298dea2413629eb4f45b74649dd91fa

git rev-parse HEAD
git status --short --untracked-files=no
```

**Inspection and comparison**

```bash
b=f78182cfb35896508b5b899075c37e23bf4d491b
main=635c98ff
git diff --stat "$b" HEAD
git diff -U2 "$b" HEAD -- src docs
git diff "$b" HEAD -- tests
git diff --name-only "$b" HEAD -- src
git diff --name-only "$main" HEAD -- src
git show "$b":<source-file>
git show "$main":<source-file>
git diff --check "$b" HEAD --
```

Repeated source and report inspection used `cat`, `sed`, `grep`, `nl`, `head`, `tail`, `wc`, `cut`, `diff`, `ls`, `df`, `mkdir`, `cp` and shell loops.

**Dependencies and small-data probes**

```bash
export TMPDIR=$PWD PYTHONPATH=src:deps:tests/unit
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
timeout 45 python -m pip install --disable-pip-version-check \
  --no-cache-dir -q -t deps pytest narwhals cloudpickle

sed -n '1,85p;2114,$p' tests/unit/test_causal_study.py > fixtures.py
timeout 55 python -u run.py
timeout 55 python -u extra.py
timeout 45 python -u long.py
timeout 45 python -u direct.py
timeout 55 python -u mut.py
timeout 50 python -u tiny.py
timeout 50 python -u controls.py
timeout 50 python -u more.py
timeout 45 python -u small.py
timeout 45 python -u last.py
python assertions.py
```

The comparison probes were repeated with `PYTHONPATH` selecting the parent and main source copies. Python probes used NumPy, pandas, SciPy, pytest helpers, `ast`, `re`, `timeit` and the checked-out library.
