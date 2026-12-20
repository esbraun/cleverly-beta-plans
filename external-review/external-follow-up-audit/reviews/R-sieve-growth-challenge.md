# R-126 · Independent challenge of direct Riesz sieve growth

**Retain one finding, S3 confirmed by exact derivation.** Two evaluations
of a size function decide whether a user receives inferential output.
A bounded schedule can pass. An equivalent mapping fails. This changes
the interpretation and availability of the spread even when the fitted
functions agree. Both labels stay experimental. I find no recurrence of
X155-F4, no supported interval outside its study and no measured error
in coverage, point estimate or numerical standard error.

I reviewed library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, the
[protocol](../../external-follow-up-audit.md), the [recovery ledger](../R-recovered.md),
the [driver](../probes/R/recovered.py#L196-L228), three deposited records
and the X155 archive at plans `deb020c5374078171ab786c46465987ce01db3ba`.
This is a source and evidence review. I did not run the proposed schedules.

## What follows exactly from p10

The archived [p10](https://github.com/esbraun/cleverly-beta-plans/blob/deb020c5374078171ab786c46465987ce01db3ba/rows/X155/probes/p10_labels.py#L18-L54)
uses n = 1,200, seed 3, a point ATE, W1 and W2 continuous, Z binary,
a logistic outcome learner and fit seed 0. The readout of the declared
cosine tensor on [point line 7](../runs/R-recovered/point.jsonl#L7)
is `experimental`, `sparse_arm_plugin`, nearest RZ01 with
`dictionary='declared_sieve'`. The script prints the status and a
truncated reason, without endpoints. That is the **original** schedule.

The [probe sizes][probes] are 1,000 and 1,000,000,000. The [test][kind]
casts each result to an integer and returns `large > small`. In the full
cosine tensor with the declared indicator and matching history, that is
the only schedule test.

| Size rule | At 1,000 | At 10⁹ | At 1,080 | Kind |
| --- | ---: | ---: | ---: | --- |
| p10, `max(3, int(m**.2))` | 3 | 63 | 4 | sieve |
| p10 capped, `min(4, max(3, int(m**.2)))` | 3 | 4 | 4 | sieve |
| p10b, `1 + int(log10(log10(m)))` | 1 | 1 | 1 | fixed |

The [default ten folds][defaults] on the [ungrouped draw][split]
give 120 held out and 1,080 training rows per fold. Even without equal
folds, 4⁵ = 1,024 and 5⁵ = 3,125 show that the first two rules agree
for every positive training size through 1,200. Their values **differ**
at the artificial large probe. Only the Boolean from that comparison
survives. [Each dictionary][plan] is built at the outer training size
and the [inner search][search] takes the resulting dictionary as input.
Its inner folds do not resize the sieve. The same fold sizing is used
for the [memory calculation][mem] and [planning][preview].

One subtlety strengthens the need for a control. p10's two `Cosine`
factors start at size three. The [ordinary Sieve API][api] describes
the basis as its largest member and caps `at(m)` there. The Riesz
[sieve branch][member] instead calls [_grown][grown] with the raw
`size_at(m)`, replacing each factor's size. Both p10 schedules therefore
fit **four** cosines per continuous variable at 1,080. Including the
intercepts, the two Z columns and the [extra cell column][cols] gives
1 + 5 × 5 × 2 = 51 columns. Applying `Sieve.at` literally to the p10
basis would give 1 + 4 × 4 × 2 = 33. Do not attribute p10's result to a
three-cosine fit. The bypass is explicit in the source.

The capped rule never exceeds four. On these continuous histories the
resulting family lies in a single finite-dimensional space. In particular
a fifth cosine on W1 is orthogonal to the first four and the constant
under p10's uniform independent covariates, even with the other factors
crossed. This suffices to refute the claimed density in the full history
space. It says nothing about whether this fitted weight happens to be
accurate enough. With the other inputs held fixed the capped replacement
takes the same solver and inference branches as p10. Its status is
derived from that identity, not a second recorded observation.

## A cleaner counterexample

To remove both the initially undersized factors and any asymptotic
distinction between the two compared schedules, keep p10's frame and
learners but give both cosines size **four**. Compare the following
two declarations. This is a proposed substitution in p10, with its
imports and `row` helper, not extra runtime evidence.

```python
w = [Cosine([c], 4, domains={c: (-1., 1.)}) for c in ("W1", "W2")]
basis = Tensor(Tensor(*w), Indicators("Z", (0., 1.)))
for name, size in (("step", lambda m: 3 if m < 1024 else 4),
                   ("table", {1: 3, 1024: 4})):
    row(name, representer=DirectRiesz(dictionary=Sieve(basis, size)))
```

For **all** positive integral m the sizes agree. The mapping becomes
a tuple and fails the callable test. Its [truncated tensor][tensor]
has the same cosine factors as the callable at 3 and 4. [Indicators][ind]
stay whole. Thus both declare exactly the same bounded family, and at
the p10 training size both give the same 51 columns as p10. Yet the
callable passes as `sieve` and the mapping takes `fixed`. On the same
solved ATE path this means ordinary SE, CI and p-value access for the
callable and only diagnostic spread for the mapping. Both should take
the conservative fixed route under the documented contract. This pair
is the strongest check because no assumption about the behavior of
an opaque function beyond the last training size is needed to compare
the two declared families.

## What the other records establish

* [Keys line 12](../runs/R-recovered/keys.jsonl#L12) reports
  `slow user sieve psi=0.1849 se=nan experimental`. In
  [p10b](https://github.com/esbraun/cleverly-beta-plans/blob/deb020c5374078171ab786c46465987ce01db3ba/rows/X155/probes/p10b_key_gaps.py)
  the output lookup falls back to NaN if neither ordinary SE column exists.
  This is consistent with withholding. It does not show a nonfinite
  computed SE or print the full status. The mathematical schedule is
  unbounded for m > 1 and first rises from one to two at 10¹⁰. It is
  undefined at m = 1. A total, nondecreasing example with the same two
  readings is `lambda m: 1 + int(m).bit_length() // 32`. The p10b
  basis itself starts at one. Once classed fixed, `at` caps it there.
  Treat this as evidence about the growth test in the opposite direction,
  without claiming that a valid interval was wrongly denied. Arbitrarily
  slow growth alone does not establish the required approximation rates.
* The [regimen output](../runs/R-recovered/regime.jsonl#L3-L7) has
  a supported default, experimental modified tuning and an experimental
  sieve with `riesz_fixed_dictionary_plugin`. The [archived panel](https://github.com/esbraun/cleverly-beta-plans/blob/deb020c5374078171ab786c46465987ce01db3ba/rows/X155/probes/p11_regimen.py#L17-L22)
  adds L2 at node two. The new tensor covers only W1 and W2. The
  [regimen key][longkey] selects `declared_sieve` before `fixed` in
  [option order][options], while [stage construction][longstage]
  checks each node and the [final status][longstatus] withholds for
  any fixed stage. The partial tensor explains that result even with
  the original growing schedule. It is no independent demonstration
  of misclassified growth or an interval leak in a regimen.
* All three status files give zero and stderr is empty. The archived
  point scripts catch exceptions and control warnings. The extreme
  penalties in keys explicitly failed for zero representers. The
  default point RR and default keys ATE are experimental on this pin.
  A failure to recover the earlier supported default on point is
  consistent with the independent arm-count rule below.

## Contract, inference and severity

The [technical reference][reference] requires a schedule that “grows
without bound” and promises withholding for a fixed dictionary. The
[public DirectRiesz contract][contract] likewise says a non-dense
dictionary withholds the interval. The [rate discussion][rates] leaves
law, smoothness and nuisance accuracy conditions to the analyst.
[The user guide][guide] explicitly marks user-supplied sieves experimental.
None of these tells users that a callable asserts unbounded growth or
that a single increase between two fixed sizes constitutes that assertion.
The [internal docstring][kind] acknowledges the heuristic. A finite
number of evaluations cannot verify the limit of an arbitrary callable.
That limitation supports withholding or an explicit declaration, rather
than declaring density from two observations.

There are three direct calls to `dictionary_kind` in the implementation.
The [point key][pointkey] and [regimen key][longkey] use
[the support translation][translate] to keep a declared cosine sieve
apart from the default. The [fitted fold][member] retains the raw kind,
also used in the [diagnostic report][report]. On point fits the
[retargeting step][status] reads the [first fold's kind][first] and
applies the fixed status only for `fixed`. The otherwise qualifying
spline route takes `sieve_unbounded`, a reference to the scaled
columns, with a [separate experimental reason][spline]. No spline
exposure was measured here.

A direct arm fit supplies no treatment propensity for the arm count.
The [arm rule][arm] can assign [sparse_arm_plugin][sparse] while keeping
the variance and showing an interval. This explains p10. The
[fixed status][fixed] would [outrank][precedence] it and deny
[ordinary inferential access][access]. No claim about leverage widening
is needed. The two routes can have identical plug-in numbers. The
problem is promotion of a diagnostic to inference.

Under [§§6 and 9](../../external-follow-up-audit.md#9-severity-and-confidence)
I would retain S3 for inconsistent treatment of equivalent declarations
and the missing fixed-dictionary qualification. The choice affects the
API as well as prose. It is stronger than a cosmetic nit. The evidence
does not establish a wrong numerical answer under an experimental label
or a different estimand for S2. Section 6 expressly separates experimental
undercoverage with warning from a supported calibration failure. There
was no coverage study here. A stronger claim would need independent
evidence of a wrong result beyond the availability decision. For a
direct replay of the decision record both actual member widths, kind,
`supplies_inference`, ordinary field access, diagnostic spread and
support on the pair above.

**Dedupe.** [X155-F4](../../library-audit-2026-12-06/findings/X155-F4.md)
and its [second implementation review](https://github.com/esbraun/cleverly-beta-plans/blob/deb020c5374078171ab786c46465987ce01db3ba/rows/X155/fixes/F4/review-impl-2.md#L14-L31)
concern borrowing the default study row. That fix works.
[The unit cases][tests] exercise a growing tensor, integer sizes and
partial tensors. They do not compare equivalent bounded schedules.
[EFA-007](../../external-follow-up-audit-findings.md#efa-007-capabilities-promises-support-for-a-riesz-ate-that-reports-experimental)
addresses the default arm label. EFA-072, EFA-113 and EFA-114 concern
planning, retained arrays and solve counts. Keep one new issue for
the common two-probe decision. Require an explicitly justified growth
rule for the inferential path and preserve a conservative diagnostic
path for unverified schedules. Document how the factor maximum applies.

[probes]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L68-L69
[kind]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L201-L251
[defaults]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/methods.py#L729-L735
[split]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L1322-L1332
[plan]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L224-L250
[search]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L575-L594
[mem]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L403-L418
[preview]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L592-L602
[api]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/bases.py#L1673-L1761
[member]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L440-L464
[grown]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L263-L271
[cols]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L325-L354
[tensor]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/bases.py#L1344-L1361
[ind]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/bases.py#L1039-L1054
[longkey]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/longitudinal.py#L962-L984
[options]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L3064-L3068
[longstage]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/longitudinal.py#L257-L287
[longstatus]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/longitudinal.py#L1279-L1295
[reference]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L173-L180
[contract]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/representers.py#L79-L91
[rates]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L237-L268
[guide]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/capabilities.md#L164-L170
[pointkey]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L279-L311
[translate]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/representers.py#L214-L233
[report]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/report.py#L154-L170
[status]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L688-L719
[first]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L311-L314
[spline]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/_refusals.py#L564-L579
[arm]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_arm_leverage.py#L349-L397
[sparse]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_inference_status.py#L1635-L1674
[fixed]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_inference_status.py#L1958-L1990
[precedence]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_inference_status.py#L2310-L2343
[access]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/influence.py#L2487-L2575
[tests]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_riesz_direct.py#L1059-L1185
