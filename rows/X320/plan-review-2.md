**Verdict: amend then implement.** The amendments are text changes to sections 3 and 4. No third plan review is needed if
the findings are adopted as written; the implementation review can check them.

Plan rev 2 read at plans commit `205f09ad2363faf37d431f9fc934812733b081c2`; code at cleverly-tmle `ac229ecbc`.
Counts: 0 blocker, 3 major, 5 minor, 0 nit.

**Method.** Sections 3.1 to 3.12 were prototyped from the plan's text in a scratch copy of `src/` and `tests/`, with no repository
edit, then run on real fits through the shipped `refute`, `result.sensitivity.evalue` and the path clocks. The scratch copy is
deleted. "Shipped" means `refute(tests=("placebo",), n_replicates=20, random_state=11)`. `INT` is
`src/cleverly/validation/_interpretation.py`.

## Verified on the prototype

| claim | result |
| --- | --- |
| Study cells keep their placebo | L1, S1, I1, B1, B2, B3, SN1: `L2 True` each, on `fit_cell` at n = 1,000 |
| The six end-of-study cells keep their negative control | `L2 True` each, through `refute` |
| E4 keeps its limit | `limit_descriptive=False`, limit 1.6045, t = 5 |
| Path rows keep theirs | LF1's own fit: both global clocks licensed, and again with `repeats=2`. `test_a_refitted_key_reads_its_record` passes on both forms |
| LJ1 keeps its placebo | `L2 True`; with `repeats=3` it reads `L0`, as section 1 says |
| Borrowers read `L0` | Hazard and one-step; held at 2 visits (hazard, iterated, SDR, IPW); t = 1; weights (`LTMLE`, structural); `repeats=3` (`LTMLE`, `SDR`, LJ1); rule, stochastic and mixed regimens; `IPSI` x5; Horvitz-Thompson; `n_draws=2`; blips on `W1`; declared censoring on L1. E-value: one-step, t = 1, iterated mean, pooled. Each names its own condition, except declared censoring (finding 2). Not rerun: held `LTMLE` at 5 visits outside E4's law, and declared censoring on E4 |
| Regimen kinds on real objects | `static`, `dynamic`, `stochastic`, `mixed`, `policy`, `incremental x2` and `x5` all read correctly, also on held one-decision designs (`config.regimens` holds one node there). A constant `DynamicRegimen` is stored as `Regimen` by `_resolve_one`, and keeps L1's verdict. A label `a vs b` is matched |
| `parameter_index` of `None`, repeated outcomes, blips, separable, learned, restricted means | 61 longitudinal and structural fits of the capability sweep: every one builds a configuration, none raises |
| Attribute names | `config.survival_model`, `config.targeting`, `config.normalization`, `config.repeats`, `mechanism.known_censoring_nodes`, `data.n_decisions`, `selection.versus` and structural `config.nodes[i].features` exist. See finding 5 for those that are elsewhere |
| T4 on L1 and SN1 | As shipped: no message. Dropping or widening any of the seven axes: 2 messages each. One path row was not mutated |
| Section 3.12 | The weighted one-step hazard fit, 3 visits, n = 9,000, is compared with L1 and names all seven differences |
| Existing tests | Of about 1,300 tests in 27 modules, 38 fail, all in the four files T3 and T6 name: `test_refuter_calibration_longitudinal_registry` (14), `test_check_summaries` (12), `test_longitudinal_calibration_registry` (9), `test_sensitivity_limit_coverage_registry` (3). No test pins text that 3.12 changes. The band registry passes unchanged |

The first review's findings 1, 2, 4, 6, 7 and 8 are resolved. Finding 3 is resolved except for the wording in finding 2 below, and finding 5
except for minor 6.

## Findings

### 1. Major: section 3.8 is unreachable, its T1 test cannot be written, and it breaks E4's pin in T3

`_select_survival` refuses any pair that is not two static regimens (`sensitivity/evalue.py:837-839`, `static` at line 667 is
`type(plan) is Regimen`). E4's fit with a rule as the denominator alone raises: "regimens ['arm0'] are not static arms, and the
E-value of a regime contrast has no derivation here" (F34). So no E-value can borrow E4 through its denominator, and T1's "an E-value
whose denominator alone is not static" has no fit to run on.

Section 3.8 also makes the E4 row disagree with `fit_configuration`, which returns `regimens="static"` for the numerator. T3 says to pin
the new facts "with `fit_configuration` on one fresh study fit per cell", and
`test_a_fresh_study_fit_reads_its_own_evalue_row[E4]` does so today. On the prototype it fails with
`["regimen kinds 'static'"] == []`, and no fill of `cells.csv` facts can repair it.

**Remediation.** Delete section 3.8. Set E4's `regimens` to `{"static"}` in section 3.10. In T1, replace the denominator case by an
assertion that the E-value of a pair with a non-static denominator is refused, which is what makes the numerator enough.

### 2. Major: declared censoring is reported as a declared treatment model

Section 3.3 sets `known_mechanism` for a declared censoring node and changes no text. The L1 fit with `censoring_probabilities`
then prints "Where this fit differs, it has a declared treatment model" and "known mechanism True". Its treatment model is estimated, so the
first statement is false. The acceptance line asks for the unmet condition to be named, and T1 asks for "its own unmet condition".

**Remediation.** In `plain_mismatches`, print "a declared treatment or censoring model" for `True` and "estimated treatment and censoring
models" for `False`. Update the `AXIS_WORDS` entry `known mechanism` and the docstring of `FitConfiguration.known_mechanism`, and assert the text
in T1. The path censoring clock already prints the same wrong words and is corrected by this.

### 3. Major: an ordered `regimens` value withdraws I1's own verdict when the reference is the other tilt

Section 3.4 joins the kinds "in the order of the contrast", and I1 covers only `incremental x2 vs incremental x1`. The same two tilts
with the other reference are the same fit with the sign changed. Measured on one sample, seed 3:

| contrast | estimate | t | p | prototype |
| --- | --- | --- | --- | --- |
| `p vs n` (x2 against x1) | 0.1769 | 0.6218 | 0.5414783234261383 | `L2 True` |
| `n vs p` (x1 against x2) | -0.1769 | -0.6218 | 0.5414783234261383 | `L0 None` |

It is the default, not a corner: `IPSI([Incremental(2.0), Incremental(1.0)])` with no `reference=` reports `natural course vs odds x2`
and loses its verdict. Every refit changes sign with the estimate, and the `t` and `z` rules are two-sided, so the measured
rate transfers exactly. The other rows are symmetric (`static vs static`) and are not affected.

**Remediation.** Make the value order-free for a contrast: sort the two kinds before joining, and write "incremental x1 and incremental
x2". State the sign argument in the docstring. Add the default-reference `IPSI` fit to T2.

### 4. Minor: the repeats phrase is garbled

`_plain_cross_fitting` (INT:3212) splits on the first `=`, so a repeated fit prints "out-of-fold predictions in 5,repeats=3 folds".
Section 3.2 brings this text to every repeated `LTMLE`, `SDR` and LJ1 fit. Print "out-of-fold predictions in 5 folds, repeated 3 times" and
add the case to T6.

### 5. Minor: where the attributes of 3.4 and 3.5 live

- `is_rule`, `is_policy`, `is_mtp` and `is_tilt` exist only on `DynamicRegimen`. `Regimen`, `LearnedRegimen` (stored in `config.regimens` of a
  learned fit) and the structural `_StaticRegimen` have none. Calling them there raises `AttributeError`, which `_read_configuration` hides.
  Say: `Regimen` and `_StaticRegimen` are `static`; `DynamicRegimen` uses the predicates; any other class is `mixed`.
- `is_policy` is the known-density node (`stochastic`) and `is_mtp` the modified treatment policy (`policy`). The names invite a swap.
- `n_draws` and `hazard_pooling` are on `result.estimator`, not on the config.
- Print the tilt so that `Incremental(2)` and `Incremental(2.0)` give the same `x2`, without rounding a tilt such as 2.0000001 to it. A mapping
  tilt (`{1: 2.0}`) is `mixed`, which is safe.

### 6. Minor: section 3.12 needs the unreadable fit and the pages that state the old rule

`resolve` is called with `fit=None` for an unreadable fit; the new first key reads `fit.method` and would raise. Give `None` a constant first key.
`validation-methods.md:5394` says "The nearest row differs on the fewest axes"; the comment at INT:3110 and the docstring at
`test_refutation_gate.py:291` say the same. Add them to sections 3.12 and 7.

### 7. Minor: two hazard-independent settings still borrow L1 and E4, and the plan is silent

`LTMLE(isotonic=True)` and `LTMLE(node_bounds=...)` read `L2 True` on L1's fit, and E4's limit stays not descriptive with either. An isotonic projection
returns a curve with no violation unchanged and keeps every standard error (`estimator.py:12112`), and a node bound that does not bind
changes little. No axis is needed. Record both in section 1 as out of scope with that reason, next to the first review's list
(`horizons=`, `iterate`, `alpha_sig`), so that "restricted to the values their cells ran" is not read as covering them.

### 8. Minor: the nearest-row text names a difference without the covered value

`describe` lists none of node count, weights or targeting, so the text says "differs on node count 3, weighted True" with no covered value for
either. Section 3.9 extends `describe` and `plain_scope` for the five new axes only. Add these three, and omit an axis whose only value is `None`,
which otherwise prints `procedures ['None']`.

## Can it be implemented without guessing?

Yes after findings 1 to 3, with finding 5's attribute locations. The order of work, the X264 merge and T3's rule against filling from the row are
clear. X264 rewrites the `min` over scopes, not rows; the two sort keys carry over to it unchanged. PR #1281 is still open.

## Wrongly withheld verdicts

Only finding 3. A constant `DynamicRegimen`, a label with " vs ", repeated path fits and LJ1 all keep theirs.

## Remediation (plan rev 3)

| finding | decision | section changed |
| --- | --- | --- |
| 1 | adopted | 3.8, 3.10, T1 |
| 2 | adopted | 3.3, T1, T6 |
| 3 | adopted | 3.4, 3.6, 3.10, T2 |
| 4 | adopted | 3.2, T6 |
| 5 | adopted | 3.4, 3.5 |
| 6 | adopted | 3.12, 7 |
| 7 | out-of-scope record rejected; both settings join `procedure`. A projection that moves a curve, or a bound that binds, changes the refits, and "changes little" is not measured | 0, 3.5, 7 |
| 8 | adopted | 3.9 |
