# Plan review 1

Reviewed plan rev 1 (plans `9b8dfa1`, cleverly-tmle `7fec4e78`), 2026-12-06, by a fresh
subagent on the review model. **Verdict: amend then implement.** No blockers; eleven majors.
The reviewer regenerated `symbol-map.md` byte-identically, found no misrouted symbol, and found
every implementation-matrix family assigned.

## Findings

| id | severity | finding |
| --- | --- | --- |
| R1 | major | The fix flow contradicted itself (no code during the audit, yet fix before further audit; "fixed in this row" against "joins the fix table"); minors had no disposition; fix work would overload each audit thread. |
| R2 | major | No dedupe or conflict control across parallel threads; fixes will collide in very large hot files (`study.py`, `assessment.py`, `_support_rows.py`, `_summary/`, `estimators/_nuisance.py`, `_inference_status.py`); several fixes may each regenerate one study. |
| R3 | major | "Cannot finish at the reference workload" (blocker) against "intrinsic cost is not a finding": greedy C-TMLE and SurvivalCTMLE hit both. Eric's ask is usability, whatever the cause. |
| R4 | major | Several checks are unsound as written: invariances that depend on fold assignment or CatBoost's column and scale sensitivity; o(n^-1/2) at one n; one-node LTMLE = point, constant basis = ATE, always-treat value = E[Y1], zero sensitivity = point, monotone curves, risks summing to one are asymptotic or conditional. |
| R5 | major | Requiring every refutation to fail on a planted violation produces false findings; tests detect only the alternatives their docs name. |
| R6 | major | `nuisance_class` (`_support.py:960-985`) classifies by type: a wrapped learner or a Donsker-declared L0 takes a different route from CatBoost; wrappers must survive clone and pickling and satisfy the library's introspection. |
| R7 | major | Measurement under-specified: subprocess and whole-process RSS incl. children and `/dev/shm`, no tracemalloc, cold vs warm, repeats, threads (CatBoost outside threadpoolctl, oversubscription), CatBoost `allow_writing_files`, redundant predict calls hidden as learner time. |
| R8 | major | Memory thresholds too lenient (3 GB = 37 copies of X; X136's 3.1 and X137's 7-8 copies would pass); R0 overhead judged against near-zero L0 learner time. |
| R9 | major | The completeness guarantee was narrower than claimed: subpackage exports, result-family methods and several modules (`_inference_status.py`, `_summary/`, `estimators/_nuisance.py`, `_planned_fits.py`, `utils/`) were unassigned. |
| R10 | major | X147, X150, X174, X177, X171 and X173 too broad; X164 small. |
| R11 | major | Section 7's feeder table disagreed with the roster; some X142 chokepoints had no feeder; tying scaling claims to late waves stalls priority rows; 100k evidence does not replace the 1M x 500 confirmation. |
| R12 | minor | The label cross-check sat in wave 4 though every row's C5 needs it. |
| R13 | major | Missing high-yield checks: a composition fuzzer; `n_jobs`, `keep_learners` and `max_memory_bytes` path agreement; polars, Arrow, nullable dtypes, dotted names, string treatment labels; stray open figures. |
| R14 | minor | The smoke had no predeclared alarm rule; false alarms certain across many rows. |
| R15 | minor | Model identifiers and effort were named in the plan; the project instructions are their one home. |
| R16 | minor | `external-review/README.md` and `guide/process.md` still said external reviews are never TRACKER rows. |
| R17 | minor | Findings routed to paused rows' threads would stall. |
| R18 | minor | Reserve IDs only after the roster's splits, so the roster stays contiguous. |
| R19 | minor | Scratch rule; the `study` extra caps NumPy and pandas, so record versions and run L0 cells in a plain `dev` venv too. |
| R20 | minor | Reading list omitted the 2026-11-14 assessment and the 2026-12-03 clean passes. |
| R21 | minor | Tutorials, the quickstart and README examples were unassigned. |
| R22 | nit | Ambiguous module paths; CatBoost is undeclared (reads adaptive), not "declared adaptive". |

## Remediation (plan rev 2)

| id | adopted | where | note |
| --- | --- | --- | --- |
| R1 | yes | README 5, 6 | no code during the audit; blockers sent to the coordinator at once; each blocker and major gets a fix-table entry `<ID>-F<n>`, owned by default by the audit thread after its audit closes; minors batched into one PR per row |
| R2 | yes | README 6, `findings/` | one file per finding, grep by root cause, "also seen" lines; hot-file owner table; coordinator sequences study regeneration |
| R3 | yes | README 1, 4 | usability class of every default (usable, slow, unusable); unusable default without an up-front cost statement is a major |
| R4 | yes | README 2, 3 | every check marked exact or asymptotic; exact invariances only with id-keyed folds and L0 or oracle learners; ladder check replaces o(n^-1/2) |
| R5 | yes | README 3 (T10) | level by smoke; power only against each test's documented alternative |
| R6 | yes | README 4 | L0 has L1's family; Donsker variant only for C5; X145 asserts identical routes wrapped and unwrapped; per-process call log; verdict cells at `n_jobs=1` |
| R7 | yes | README 4 | measurement rules adopted, plus the review procedure's in full |
| R8 | yes | README 4 | 8 copies of the largest design; 8 GB at 1M x 100; R0 overhead against the route's R1 learner time |
| R9 | yes | `symbol_map.py` | reads every public package's `__all__`, lists public methods of result, facade and study classes by `ast`, maps all 336 modules, stamps the commit; 980 symbols and 336 modules, none unassigned |
| R10 | yes | roster | X147 split (study API; results and saved artifacts), X150 split (sampling designs; estimand extensions), X174 split (diagnostics core; nuisance validation tools), X177 split (catalog cross-check; datasets), refutation generated tests split (point; longitudinal and survival), sensitivity split (bounds; positivity and balance). X164 (now X166) stays separate in the last wave: its redirection checks differ from X165's. 39 rows, X145 to X183 |
| R11 | yes | README 7 | feeder table generated from the roster; X142 fed by X166 and X179; claims per chokepoint or at once with the harness; 1M x 500 step 1 stays; second PR updates X136 to X143 next steps |
| R12 | yes | roster, README 8 | X145 automates the cross-check in wave 0; X182 interprets it in wave 1 |
| R13 | yes | README 2 (C2, C3, C4, C7), T13 | all adopted; the fuzzer is X145's |
| R14 | yes | README 2 | alarm rule fixed: coverage < 0.90 at 0.95, or |bias| > 4 MC SE and > 0.1 SD; learner cost capped |
| R15 | yes | README 5 | refers to the project instructions |
| R16 | yes | `external-review/README.md`, `guide/process.md` | exception noted in both |
| R17 | yes | README 5 | dependency on the row; after 3 days paused the fix goes to `main` |
| R18 | yes | TRACKER | IDs reserved after the splits: X145 to X183 |
| R19 | yes | README 4 | adopted |
| R20 | yes | README 5 | adopted |
| R21 | yes | roster "Tutorials" | each notebook to its topic row; README examples and getting-started to X147 |
| R22 | yes | roster, README 2 | full paths; wording fixed |
