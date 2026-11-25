# X109 PR A accuracy and implementation review 1

Verdict: fix then pass (0 blockers, 3 major, 6 minor, 1 nit).

Reviewed: working tree on `claude/project-thread-0to3yf` over `49d57a71` (`git diff` of
`docs/user-guide/capabilities.md`, new `tests/unit/test_documentation_capability_map.py`), against
plan rev 1 + Rev 2, plan-review.md and `reader-review-a/key.md`.

Checks run:
- `pytest -q tests/unit/test_documentation_capability_map.py`: 3 passed.
- `pytest -q -n 4 tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py`:
  5451 passed.
- `python -m tests.prose`: exit 0, no gated finding on `capabilities.md` (advisory: two sentences
  over 30 words, longest 43 at line 134). `tests/prose-report.md` needs no new row.
- `scripts/render_for_reader_review.py docs/user-guide/capabilities.md --output
  /tmp/claude-0/x109-impl-a/render`: PASS, 1891 of 2000 main-path words; 2 one-row tables
  (reason in key.md); one "X, not Y" (old text, "not merely an API limitation", acceptable).
- `ruff check`: pass. `ruff format --check`: fails on the test (finding 3).
- Every quoted guide section exists on the page linked (script over all `[page](x.md), "Section"`
  cells). Every one of the 41 map rows contains its matrix row's first theory link verbatim
  (script). API names checked by import: all exist (`Rule`, `Static`, `Stochastic`, `Incremental`,
  `LearnedRule` in `cleverly.interventions`; `Separable` in `cleverly.longitudinal`;
  `DoseResponseTMLE` in `cleverly.estimators`; `StructuralNestedMean` in `cleverly.longitudinal`;
  the rest top-level).
- `nox -s docs` was not run (implementer's handoff check).

## Key approval

Approved with two amendments.

- Q7 is too easy as written. Its wording ("How do you estimate how the average outcome changes
  across a range of doses") repeats the map row's first cell almost verbatim, so it tests string
  matching, not whether the reader can place a question. Amend to a scenario that does not echo the
  row, for example: "A pricing team wants the purchase rate at each discount between 1% and 4%,
  with a band over all of them. What do they fit, from which module, and can they pass it to
  `study.estimate`?" Answer: `DoseResponseTMLE` from `cleverly.estimators`, called directly; the
  study interface does not offer it yet (row "How does the average outcome change across a range of
  doses?"); read estimands.md "A curve over a continuous dose". A persona who answers "a modified
  treatment policy" has misread the page and fails.
- Q5: the answer should name the cell. No row says "learners"; the reader reaches them through the
  row "How does the correction step stop, and which other fitting options exist?" (`ModelSpec`,
  link text "methods and learners"). Accept an answer that names `methods-learners.md`, and record
  a persona who cannot find it as a page finding, not a wrong answer.
- Ledger row "study covers T35 (point) and G43 (over time)": the owner named is wrong (finding 7).

Q1-Q4 and Q6 answers check out against the page (Q2: `survival.md` "One treatment at the start and
a time to an event" uses `RegimeContrast(..., horizons=)` on `TimeToEvent`, survival.md:31-52).

## Findings

### 1. major: the learned-rule row offers a two-time learned rule that this route refuses and the linked pages do not cover

Quoted (capabilities.md, "One treatment decision"): "`LearnedRuleValue`, `OptimalRuleValue`,
`LearnedRuleContrast`, `OptimalRuleContrast`; a rule learned over two treatment times", under the
section sentence "These rows take a `PointTreatment` design".

Wrong: a learned two-node rule has no study estimand. On a longitudinal design the study raises
`CapabilityError` (`implementation_gap`, roadmap X11) for every learned-rule estimand and redirects
to `LTMLE(regimens=LearnedRegimen())` from `cleverly.longitudinal` (`src/cleverly/study.py:5469-5480`).
The row places it under the `PointTreatment` section, gives no class, and does not say it is
engine-only, while the DoseResponse and SNM rows say so (plan Rev 2 F8). Neither linked section
covers it: estimands.md "Learned treatment rules" (192-479) and point-treatment-tmle.md#learned-rules
are point-treatment only. The two-node rule is at longitudinal.md "Declare a dynamic rule" (302-315)
and longitudinal-tmle.md#learned-regimens. A reader following the row gets a refusal.

Fix: replace the clause with "for two treatment times, `LTMLE(regimens=LearnedRegimen())` from
`cleverly.longitudinal`, called directly; the study interface does not offer it yet", and add
"[analyses over time](longitudinal.md), "Declare a dynamic rule"" to the last cell. Keep the
`LearnedRuleValue` family's theory link first.

### 2. major: `causes=` is not a parameter of a longitudinal design

Quoted (Time to an event): "a longitudinal design with an event outcome, `causes=` for competing
events".

Wrong: `LongitudinalTreatment` and `LongPanel` have no `causes` parameter (signature: `outcome,
treatment, baseline, ..., eliminate`). Competing causes on `LongitudinalTreatment` are a mapping of
cause labels to event columns passed as `outcome=` (docstring `study.py:1332-1334`); `causes=` is a
`TimeToEvent` argument (`study.py:1751`). survival.md:373-374 says exactly this. The row tells the
reader to pass a keyword that raises `TypeError`.

Fix: "a longitudinal design with an event outcome; for competing events, a mapping of causes to
event columns as `outcome=` (or `causes=` on `TimeToEvent`)".

### 3. major: the new test is not ruff-formatted, so the lint CI job fails

Evidence: `ruff format --check tests/unit/test_documentation_capability_map.py` → "1 file would be
reformatted" (two dict entries, lines 88-96, collapse onto one line). CI runs `ruff format --check .`
(`.github/workflows/ci.yml:23`, `noxfile.py:50`).

Fix: `ruff format tests/unit/test_documentation_capability_map.py`. While there, add `-> None` to the
two test functions and a `mutation: str` annotation (mypy does not gate `tests/`, but the other
documentation tests annotate).

### 4. minor: the hazard row names half of the option the guide section prescribes

Quoted: "Can one correction step fit the whole risk curve at once, through the event rate at each
time? | `survival_model="hazard"`".

Wrong: survival.md "Keep the risk curve from dipping" (497-500, 525-527) gives the option as
`survival_model="hazard", targeting="one_step"` and says that with the default
`targeting="iterative"` a hazard curve can dip too. "One correction step" is the one-step
algorithm (longitudinal-tmle.md:1186-1192: "Its one-step algorithm reports a curve that never
decreases"). With `survival_model="hazard"` alone the reader gets the iterative fit.

Fix: "what to ask for" → "`survival_model="hazard"` with `targeting="one_step"`".

### 5. minor: two section intros say "PointTreatment" over rows that are not

Quoted: "These rows take a `PointTreatment` design: one treatment, chosen once". The MSM row asks
"across plans over time" and links longitudinal.md "Longitudinal MSM projections"; the learned-rule
row (finding 1) names a two-time rule. Fix: "Most of these rows take a `PointTreatment` design ...;
the MSM and learned-rule rows also cover treatments over time." (Or move the two-time clause per
finding 1 and say "The MSM row also covers plans over time.")

### 6. minor: "A capability row" now reads as a row of this page

Quoted (Why a request can be refused, kept from the old page): "A capability row carries the same
record before any call."

Wrong: on the rewritten page "row" means a map row, which carries no refusal record. The sentence
meant the `available_methods()` record (`study.py:6332`, `MethodAvailability(name, available,
reason)`). Fix: "`effect.available_methods()` carries the same record for each method before any
fit."

### 7. minor: the ledger names a T35/G43 owner that does not state it

key.md row "study covers T35 (point) and G43 (over time); other such fits experimental" → "moved
to linked page: method-evidence/categorical-incremental.md (via theory link)". `grep T35\|G43` on
that page returns nothing, and the map row does not link it. The claim is stated on
point-treatment-tmle.md:3064 (T35, the row's theory link), longitudinal-tmle.md:3255 (G43), and in
plain words on estimands.md "Incremental propensity-score interventions" (643-645) and longitudinal.md
"Estimate an incremental intervention over time" (889-891). Fix the ledger's owner column. No page
change. All other dropped claims were found on the owners named (sequential-baselines.md:157,
parametric-gformula.md:310-315, structural-dynamic-effects.md:328, adaptive-iptw.md:16/196/342,
methods-learners.md:52, trial-with-external-data.md:12/157, adaptive-tmle-trial.md:31/129,
longitudinal.md:661-677).

### 8. minor: "It also sets the rule" now reads as `EPMethod` setting the rule

Quoted: "The EP learner (`EPMethod`) estimates a `ConditionalContrast` and reports no interval. It
also sets the rule of a learned treatment rule (`LearnedRule(loss="ep")`)".

Wrong: the learned-rule EP path is `LearnedRule(loss="ep")` inside an ordinary fit; `EPMethod` on
any target but a conditional contrast is refused (`available_methods()` "ep" record,
`EP_OTHER_ESTIMAND_REFUSAL`, `study.py:6497`). Naming `EPMethod` as the subject of "It also sets"
invites `method=EPMethod()` with `LearnedRuleValue`. Fix: "The same EP learning also sets the rule of
a learned treatment rule when you pass `LearnedRule(loss="ep")`; that value keeps its interval."

### 9. minor: the quickstart link text still names the old title (plan Rev 2 F15)

#758 has merged (`16a9d80e` on main). quickstart.md:382 reads "Read [capabilities and
refusals](../user-guide/capabilities.md) for what the package can estimate". Rev 2 says PR A updates
it when #758 is in. Fix: "Read [what cleverly can estimate](../user-guide/capabilities.md) ...", and
run the prose ledger on that line.

### 10. nit: the tie test could also hold each row's theory link

The test proves a row with the mapped question exists, but a row could link the wrong theory page
and pass. A script over the current page found that all 41 mapped rows contain the matrix row's
first theory link verbatim, so adding the check costs one loop: parse the matrix row's first
`](...)` target, prefix `../technical-reference/`, and assert it appears in the map row's last cell.
The mutation controls are real (both doctored strings produce findings; the injected matrix row
lands inside the matrix section, at offset 1033 after the heading at 621), the parser finds all 41
families, and a renamed matrix heading raises rather than passing. Asserting the expected message in
each control (`"no map row in MAP_ROWS"`, `"no map row opens with"`) would stop a control passing on
an unrelated problem; the main test makes that unlikely today.
