# Tutorial standard (Eric, 2026-10-15 19:59, verbatim summary of the project message)

Objective: each tutorial is a concise, evidence-based lesson in (1) defining a realistic causal question; (2) translating it into an estimand; (3) selecting an appropriate TMLE method; (4) implementing the analysis correctly; (5) assessing the result; (6) explaining what the evidence does and does not establish. Teach through the problem; never a feature demonstration or catalog of methods.

Writing: ASD-STE100 as a strong guideline (no compliance claim). Direct, precise; active voice, present tense; one idea per sentence; short sentences and paragraphs; consistent terms; no filler, repetition, transitions, generic commentary; replace unsupported praise or interpretation with evidence, a condition or a limitation; define terms the reader may not know; keep needed statistical detail. Never simplify away assumptions, identification conditions, limitations or important implementation decisions.

Structure:
1. Situation: setting, data, treatment, outcome, time ordering, objective; observed vs counterfactual. A compact DAG when appropriate: each node, each arrow's assertion, roles (confounder, mediator, competing event, censoring, modifier), causal paths to address, assumptions encoded or unresolved. No decorative DAG: every node and edge informs identification, data construction, estimator or interpretation.
2. Problem: causal question before software or estimator; target population, intervention, counterfactual outcome, estimand. Why it matters, why a simpler estimand would not answer it. Identification assumptions; which need scientific judgment rather than empirical checks.
3. Method: why the chosen TMLE method matches estimand and data; tie each method feature to a problem feature (longitudinal only when time-varying structure requires it; stochastic/MTP only when intervention and support justify; cross-fitting when learners or theory make it relevant; missing-outcome methods only when missingness is real; MSM only when a low-dimensional summary answers the question). No sophistication for its own sake.
4. Comparisons only when they teach a real distinction; design the DGP so methods differ for a known, named reason (confounding, misspecification plug-in vs DR, practical positivity hurting weighting, time-varying confounding affected by treatment, informative censoring/missingness, nonlinearity, intervention vs static contrast). For each: estimand each targets; confirm same estimand before comparing numbers; assumptions each adds; mechanism producing the difference; diagnostics/validation for that mechanism; interpret without treating one sample as proof. No estimator as a mere reference value; remove comparisons that do not clarify selection, assumptions, failure modes or interpretation.
5. Implementation separate from validation. Implementation: decisions the reader must make; explain each non-obvious argument, learner, bound, intervention, diagnostic. Validation appropriate to the claim: known truth, exact-law/identity checks, support/truncation/convergence/nuisance diagnostics, sensitivity, negative controls or perturbations, registered repeated-sampling results, independent reference implementation. Never imply a code run validates assumptions or theory; no general performance claim from one dataset.
6. Interpretation: back to the question; estimate, uncertainty, assumptions, diagnostics, limitations; what it means, population and intervention, interval reported, supporting evidence, unverified assumptions, unsupported conclusions.

Scope control: cut long API tours, repeated explanations, generic TMLE statements, exhaustive output narration, tangential details, obvious code descriptions, artificial transitions, conclusions restating numbers, unsupported claims. Keep what a reader needs to reproduce or avoid a plausible error.

Thread workflow: identify lesson; audit causal/statistical correctness; list essential material; identify unsupported claims, irrelevant sections, weak comparisons, missing assumptions; propose a concise revision plan; revise; verify code, numbers, cross-references, citations, diagrams; run required checks; report unresolved concerns rather than writing around them. No broad shared-code or doc-policy changes independently; record cross-cutting findings and assign one owner before changing shared files.

Deliverable: teaching objective; principal theoretical and narrative problems; revision summary; why the TMLE method is appropriate; purpose and validity of each retained comparison; validation evidence; unresolved assumptions/limitations; files changed; checks and results. Shorter where possible; correctness and instruction first.

## Addendum (Eric, 2026-10-15 21:47)

The "How far to trust this" section becomes "Method evidence". It links to the study pages and does
not reproduce study numbers or citations. The "Method Evidence sections" thread owns the outline rule
and the existing examples; the pricing tutorial (X42b) follows that thread's merged version.
Detail (PR #339; read docs/development/example-notebooks.md row 12 and "The method-evidence step" once merged):
cell `method-evidence` replaces `trust`. It holds a table with one row per step: the step, a link to its
registered study page under docs/technical-reference/method-evidence/, and whether that study uses this
page's law or another law. It adds one sentence per uncovered gap and one sentence saying that probes under
reviews/notebook-review/probes/ are scripts, not studies. Probe results are quoted in the step that uses
them. It links the method's "Validation issues special to this method" entry. It copies no study numbers,
cell names or citations.

Experimental standard (RM42b, #344, merged 2026-10-16 00:44Z): every estimate carries `.support`
(supported or experimental). The pricing page reads and explains the label for each fit it shows, and
prefers fits that a SupportRow in src/cleverly/_support_rows.py covers.
