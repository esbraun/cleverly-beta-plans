# RM42 plan review, rev 2 (RM42a; code at bb7a0ce)

**Verdict: amend then implement.** Rev 2 resolves M6, M7, M11, m1, m7 (with one table conflict),
m8 and m10, and the class-decoupling of M5. The code table is a large, mostly accurate piece of
work. Five defects remain that would make the implementer invent scientific text, contradict the
roadmap contract, or trust an enforcement test that does not cover what the plan says it covers.
None needs a replan.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 5 |
| minor | 4 |
| nit | 1 |

Reviewer: adversarial code reviewer (Opus), 2026-10-14. Read: `RM42-plan.md` rev 2,
`RM42-refusal-codes.md`, `RM42-plan-review.md`, `AGENT-BRIEF.md`, the repo `CLAUDE.md`,
`docs/roadmap.md` (Comparisons, Classify, RM42, F2-F28, X9-X46, R1, P1), and every source line
below. No repository file was edited. Scratch scripts: `_rm42/review2/parse.py`, `_rm42/review2/scan.py`.

## Rev-1 findings assigned to RM42a

| finding | verdict | evidence |
| --- | --- | --- |
| M5 class moves break predicates | resolved | plan 3.1 step 4 forbids `CapabilityError` to `DataError`; every proposed move (appendix "Recommendations") goes into a `ValueError` subclass, so `_simulated_confounding_request.py:984-987`, `refute.py:1168,1209,1329`, `tmle.py:1926`, `drtmle.py:637` keep their outcome. The appendix `except` list misses `refute.py:1329`, `nuisance.py:1257`, `results.py:378`, `_parameters.py:165`, `bootstrap.py:319`; none is on a moved site's path (checked). No finding |
| M6 failure accounting | resolved | `_failures.py:31-53`: plain `ValueError`/`TypeError`/`NotImplementedError` raised in `cleverly` are fatal, and every move lands in `CapabilityError` or `MethodConfigurationError` (fatal). `targeting.py:342` stays `DataError`. No finding |
| M7 `_EValueRefusal` | resolved in design (`evalue.py:263-278`, 20 raises confirmed); see major 5 for the AST coverage claim |
| M8 wrong codes | partly resolved | repeats helper, replay codes, wrong-by-construction map and the three pages are done. New mis-codes and plan/table conflicts: major 1 |
| M10 parity wording | wording resolved; the `comparison` value is not determinable as specified: major 4 |
| M11 in-flight rows | resolved (split, merge checklist, construction rule). No finding |
| m1 pages | resolved for RM42a (`README.md:126`, `capabilities.md:24`, `api/exceptions.md`); the `supplies_inference` pages move with B1 to RM42b. No finding |
| m2 Q4 fallback | not resolved: major 3 |
| m3 Q5 scan | adopted in form; weak in substance: minor 3 |
| m7 developer invariants | resolved in the plan text; the table disagrees: major 1 (d) |
| m8 `validate.py:117` | resolved (table row and plan 3.1 step 4 agree). No finding |
| m10 citations | resolved: `base.py:484` is `def summary`; the "repeated" raise is `crossfit.py:1507`. No finding |

## Spot check of the code table (38 rows against source)

Rows read at the cited line, weighted to the three asked-for codes:

- `api_redirection` (15): `drtmle.py:603`, `:727`, `:1144`; `tmle.py:1550`, `:3476`;
  `interventions/base.py:557`; `longitudinal/estimator.py:3131`, `:4292`, `:4541`, `:512`
  (`weights`, `msm`, `delta`, `event` keys at `:308-360`); `base.py:996`, `:1085`;
  `results.py:582`; `assessment.py:3652`; `crossfit.py:1507`; `refute.py:1757`;
  `positivity.py:1427`. All sensible.
- `different_estimand` (9): `tmle.py:985`, `ctmle.py:1822`, `ctmle.py:2882`, `positivity.py:845`,
  `longitudinal/estimator.py:481`, `:512` (`intermediate`), `study.py:3249`,
  `known_mechanism.py:94`, `_simulated_confounding_incremental.py:39`. Two wrong (major 1).
- `inference_gap` (8): `policy.py:1208`, `:1280`, `regimen.py:1137`, `tmle.py:1472`, `:2106`,
  `:2204`, `_declarations.py:121` via `base.py:614`, `evalue.py:427`. All sensible.
- other (6): `study.py:2805`, `interventions/base.py:575`, `crossfit.py:1515`, `regimen.py:1067`,
  `incremental.py:116`, `targeting.py:342`.
- Roadmap ids: all 33 ids the table cites (F2, F5-F13, F15-F19, F21-F23, F25-F28, F31, X9-X11,
  X26, X28, X31, X32, X43, X46, R1, P1) have a `###` heading in `docs/roadmap.md`. `RM27`
  (`msm.py:343` note) has none, but that row is `NONE` anyway. The 71 `NONE` count is exact
  (`parse.py`).

## Findings

### Major 1. The code table has mis-codes and contradicts the plan in five places

The plan says the implementer "applies it as written" (3.1 step 3). These rows cannot be applied
as written:

a. **`known_mechanism.py:94` `KNOWN_TREATMENT_DELTA_REFUSAL` is not a different estimand.** The
   text says a missing treatment "needs P(A = a | treatment recorded, W), which equals the design
   mechanism only when recording is independent of treatment given W, and the fit cannot check
   that". The question (the ATE) is unchanged. The declared known mechanism does not identify the
   mechanism the composite needs. Code: `invalid_declaration` (or `implementation_gap`, NONE).
   Applies to its raise sites `composite.py:492`, `:573`.
b. **`study.py:2805` contradicts the appendix's own analysis and the roadmap.** The table codes it
   `invalid_declaration`. The appendix's framing section calls it "the strongest case" of treating
   a well-posed stochastic target as the wrong question, and says the reason is "an implementation
   and inference gap". The roadmap forbids a new refusal that calls a stochastic or continuous
   policy an inappropriate question. The site refuses several axes (regime, incremental, arm), so
   it needs a code per axis: a `Stochastic` regime with a known density, `implementation_gap`;
   a static dose, `inference_gap` (not pathwise differentiable, alternative a modified policy);
   an odds tilt, `invalid_declaration` (a dose has no odds, as `regimen.py:1133`).
c. **Parallel siblings take different codes.** `_simulated_confounding_incremental.py:39`
   ("supports incremental targets under exact ordinary TMLE only") is `different_estimand`, while
   the same construction at `_simulated_confounding_fixed.py:55` is `implementation_gap` F5. Its
   text names no second question, which `DIFFERENT_ESTIMAND` requires. Code it
   `implementation_gap` F5.
d. **Two codes on one raise, and plan/table conflicts.**
   - `interventions/base.py:575` lists `api_redirection` and `implementation_gap` F17 for one
     raise. One code must be chosen (`api_redirection`; the text already names F17).
   - `_ESTIMATED_DENSITY` (`base.py:585-599`, raised at `_declarations.py:121`): plan 8 says "split
     it into two refusals". `FunctionDeclaration.refuse` sees only `density_kind == "estimated"`,
     so nothing distinguishes an intended odds tilt. Appendix finding 2 says this. Adopt the
     appendix: one `inference_gap` with both alternatives.
   - Developer guards `study.py:1968`, `:2180`, `:2188`, `:2216`: plan 3.1 step 4 says
     `INVALID_DECLARATION`; the table says `implementation_gap` with roadmap `n/a`. Under Q4 the
     table's code would print "No roadmap item plans this." on a package defect.
   - Class targets: plan 3.1 step 4 moves `crossfit.py:1507`, `msm.py:292` and
     `longitudinal/estimator.py:4243`, `:4462` to `CapabilityError`. The appendix recommends
     `MethodConfigurationError` for all four and keeps `msm.py:311` a `ValueError`.

Remediation: fix rows a to c in the appendix, pick one code for each row in d, and make plan 3.1
step 4 defer to the appendix by name. Add a pre-fit test for `study.py:2805` per axis.

### Major 2. About 50 rows need an alternative that neither the source nor the table supplies

`Refusal.__post_init__` requires `alternative` for every code except `INVALID_DECLARATION`
(plan 3.1 step 1). `parse.py` finds 55 table rows with a non-default code, "alternative today" `no`
or `-`, and an empty "alternative to add". Five are structural (the four developer guards and the
generic `exceptions.py:174` row). The other 50 include: the whole refute catalog
(`refute.py:1375`, `:1471`, `:1502-1521`, `:1735`, `:1745`); the simulated-confounding boundaries
(`_simulated_confounding_request.py:121-154`, `:181`, `:247`, `:322`, `:1099-1118`,
`_fixed.py:63`, `:349`); `_derived.py:68`, `:76`, `:78`, `:92`; `evalue.py:371`, `:377`, `:388`,
`:394`, `:445`; `missingness.py:117`, `:125`, `:136`, `:208`; `omitted_variable.py:384`, `:422`;
`refute.py:1036`; `study.py:3249`; `longitudinal/data.py:2212`, `:2253`;
`longitudinal/estimator.py:1368`, `:1972`; `targeting.py:320`, `:2245`; `influence.py:1111`.
`refuse_inference` (9 call sites) also gets no `alternative` argument in plan 3.1 step 2.

Each alternative is a claim about what works. Written ad hoc during step 2, it skips review.
Remediation: fill "alternative to add" for every such row in the appendix before code starts.
Where no working call exists, decide the rule: either `alternative` may name "none in this
package" for `IMPLEMENTATION_GAP` and `DIFFERENT_ESTIMAND`, with the roadmap text amended, or the
row is re-coded. Give `refuse_inference` and `inference_refusal` an alternative per call site or
per status record.

### Major 3. Q4 departs from the roadmap contract without the owner's decision (m2 not resolved)

The roadmap's reason table (`roadmap.md:584`) says an implementation gap must "name the roadmap
item and the available alternatives". Q4 makes `roadmap` optional and prints "No roadmap item plans
this." on 71 refusals. Rev 1 m2 required "Eric's decision on each such gap before merge". The rev 2
resolution table says "goes to Eric before merge", but Q4 says the list goes to him "as
information, not as a blocker". The two statements disagree, and the second lets the implementer
amend Eric's contract alone. Also, when `roadmap` is set, plan 3.1 step 1 does not put the id in
`message()`, so a refusal whose text lacks the id also misses the contract.

Remediation:
- Post a decision card before merge with two options: (i) open about 8 grouped items (refute
  process catalog; simulated-confounding estimator and parameter boundaries; derived risk ratios
  and E-value targets; missingness-tilt targets; C-TMLE/DR-TMLE option stops not in F5;
  continuous-dose composite and known density; CV options of `tmle.py:947`, `:1454`, `:1506`;
  `LTMLE` automatic bounds), or (ii) amend the roadmap and the scope page to "name the roadmap
  item, or state that none plans it". Option (i) keeps the contract.
- Make `message()` append "docs/roadmap.md <id> tracks this." when the condition text does not
  already name the id. Test that every `IMPLEMENTATION_GAP` message contains its id or the fixed
  sentence.

### Major 4. The `comparison` value is not determinable as specified for 55 studies

Plan 3.3 step 1 takes the value "from the study page's 'What was compared' table". Twenty of the
55 comparator-backed pages have no such section (`canonical-multi-arm-tmle`, the four stratified
studies, `canonical-multi-arm-ctmle-oat`, `canonical-multi-arm-drtmle`, `mar-tmle`, both
natural-course MAR studies, `stacked-mar-arm-indexed-cvtmle`, `mar-attributable-tmle`, `cde-tmle`,
`mar-drtmle`, `multi-arm-mar-drtmle`, `composite-missing-drtmle`, `deterministic-regimes`,
`stochastic-regimes`, `shift-policies`, `incremental-interventions`). The kind also varies inside
one study, so one study-level value can mislabel a block:
- `mar-attributable-tmle`: `ey0`, `ey1` are direct R `tmle` fits, but `par` and `paf` are
  "composed by the delta method" (`canonical_mar_attributable.py:416`), which is a related target.
- `stratified-incremental-msm`: stratum rows call `ipsi` "once per stratum subset", and the
  marginal rows "compare two correct but different regressions" (page lines 29-39).
- `canonical-tmle`: PAF is compared on a transformed scale (page line 24).
- `ctmle-oat-per-arm` against `drtmle`'s TMLE stage with this package's `Qn`: whether that is a
  matching implementation or a different estimator needs a rule.
The plan has no decision rule, and the 55 values reach review only after implementation, in the
progress file.

Remediation: write the decision rule from the roadmap's Comparisons table (matching: same
algorithm and settings; different estimator: other algorithm, same target; related: composed,
reduced or per-subset target). Allow a study default plus per-estimand overrides, keyed like the
equivalence artifact rows, and print the kind per agreement row. Put the 55-study table with the
overrides in the plan appendix for review before code starts.

### Major 5. The AST enforcement does not cover what plan 3.1 step 6 says it covers

- **Subclasses at import time.** `import cleverly` does not import `cleverly.sensitivity.evalue`
  (checked: `_EValueRefusal` is absent from the `CleverlyError` subclass tree, and the module is
  not in `sys.modules`). Resolution "through the subclass tree at import time" therefore misses
  `_EValueRefusal`, which contradicts the plan's claim. Fix: build the subclass set from the AST
  (`ClassDef` bases, closed transitively), or import every module with `pkgutil.walk_packages`
  first.
- **Helper-built errors.** The constructors inside `refuse_inference`, `refuse_after_repeats`,
  `FunctionDeclaration.refuse` (`_declarations.py:119,121`), `composite.py:437` `_message`, the
  `refuse` closures (`tmle.py:2049`, `:2188`) and `_refuse_replay` pass `reason=<parameter>`, so
  they satisfy the rule whatever their callers do. Require the code parameter of each helper to
  be keyword-only with no default, and check that with the AST (a function whose body constructs
  a `CapabilityError` with `reason=<Name>` must take that name without a default).
- **Name collision.** `refuse_after_repeats` and `repeats_refusal` already take `reason: str` as
  the text (`exceptions.py:177-215`); plan 3.1 step 2 adds `reason=` for the code. Rename the text
  parameter, as for `_EValueRefusal`.
- **Module constants.** One sentence is raised at several sites (`ONE_STEP_NESTED_REFUSAL`,
  `KNOWN_CTMLE_REFUSAL`, `SDR_NO_FLUCTUATION`, `IPSI_NO_FLUCTUATION`, `LTMLE_TILT_REFUSAL`,
  `_DISCRETE_TREATMENT_REFUSAL`). The table codes them consistently today, but nothing keeps them
  so. Make each `*_REFUSAL` constant a `Refusal` record raised through `from_refusal`.
- **Roadmap ids.** The second test reads "the table's constants and capability rows" only. Most
  `IMPLEMENTATION_GAP` refusals are inline raises. Collect every `roadmap=` keyword from the AST,
  require a string literal, and check its heading.

## Minor

**m-a. One word, two meanings.** `CleverlyError.reason` becomes a `RefusalReason`, while
`StatusRecord.reason`, `MethodAvailability.reason` and `AssessmentCapability.reason` (kept as a
property) are sentences. CLAUDE.md requires one word for one meaning. Name the attribute
`error.refusal` (record) with `error.refusal.reason` (code), or keep the text properties named
`text`.

**m-b. Base-class default unspecified.** Plan 3.1 step 2 gives defaults for four subclasses and
none for `CleverlyError`, which `study.py:3504`, `:3559`, `:3594`, `:3673`, `:3679`, `:3710`,
`:3717` construct directly. State its default (`INVALID_DECLARATION`, or move those guards to
`RuntimeError` after listing the `except` clauses), and state that `str(error)` is always
`Refusal.message()`, so the fixed sentence reaches direct raises too.

**m-c. The Q5 vocabulary scan guards little.** `scan.py` applies the plan's regex to the string
literals of every built-in `raise` in `src/cleverly`: 4 hits. The appendix classifies about 30
built-in refusals, and most hold their text in a constant (`KNOWN_SCREEN_REFUSAL`,
`_SECOND_MOMENT_CLUSTER_REFUSAL`) or use other words ("are not combined", "does not support",
"not pathwise"). Add those words, and flag a built-in raise whose argument is a `Name` ending in
`REFUSAL`.

**m-d. RM42b drops parts of three deferred findings.** Section 9 carries B1-B4, M1, M2, M9, m4, m5,
m6 and m9. It omits M3's measurement path for withheld quantities and the per-study classify-only
smoke, M4's rule (retarget reclassifies and keeps the opt-in; refit inherits; a changed refit
refuses with `INFERENCE_GAP`) and its `_derived` RR witness, and m11 (the `unstudied_plugin`
anchor). Add one line each to 9.1, 9.3 and 9.4.

## Nit

The appendix rows end in `\| |  |`, so the escaped pipe merges two columns and adds an eighth cell.
`crossfit.py:1514` (wrong-by-construction table) and `:1515` (file table) name one site.

## Checks that passed

- Every raise and except site cited by plan 3.1 steps 2 and 4 exists at the cited line.
- `assessment.py:278`, `methods.py:89`, `assessment.py:660`, `:1970`, `document.py:183`,
  `test_method_evidence.py:53`, `:2259`, `:2492` are as cited. The grid has the
  "`cleverly` vs canonical" column (`validation-grid.md:24`).
- No `raise` of a bare class, no aliased import, and no `type(error)(...)` re-raise exists in
  `src/cleverly`, so name resolution needs no alias handling.
- 55 studies with a reference; none without property cells has one, so 3.3 step 4 needs the
  synthetic record, as planned.
