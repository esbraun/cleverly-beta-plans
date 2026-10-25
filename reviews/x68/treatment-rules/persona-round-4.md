# Persona round 4 (fresh Opus medium reviewer, reader's view only): quiz passed, flags retained

Run on the recommended option of the decision card (fourth round, then the final accuracy review
and the PR). Quiz, as graded by the final accuracy review: Q1, Q3, Q4 and Q5 correct; Q6 correct
(it omits the in-sample score, which its Q7 covers); Q2 and Q7 partial, because Q2 does not say
the 71.7% belongs to the ten fold rules or name the no-confounding condition, and Q7 omits grading
point (c). At a glance and `rule-reading` state both points; the persona read an earlier render.
Rounds 1 to 3 graded Q1 to Q7 correct. At a glance gave the answers before any code.
Each round has raised new blocking flags while the quiz held; most of round 4's flags restate the
method's limit (no interval for the deployed rule or its gain over current practice) or ask for the
overall effect of offering to everyone, which this page does not set out to estimate.

| flag | class | remedy |
| --- | --- | --- |
| why no interval for the gain over current practice; can 71.7 and 67.0 be quoted | blocking | At a glance: you can quote both shares, but `cleverly` does not yet estimate that gap |
| which number to report for the deployed rule | blocking | retained: At a glance and `rule-reading` say the fold value is the guide and the deployed rule has no interval |
| lottery compared with no offers in At a glance | blocking | retained: the reason is in `lottery-heading`; At a glance has no room under the budget |
| the overall effect of offering to everyone | blocking | retained: not this page's question (plan 2.3); the interventions example compares plans with offering to everyone |
| TMLE named before it is defined | blocking | "TMLE, the method the next section uses" |
| `regimes.values[:, 1, 0]`; forward references | blocking | retained: the comment says what each index is; the forward reference names the section |
| the robustness value has no scale | blocking | retained: `example-notebooks.md` rule (quote the tipping strength, not a multiple of a covariate) |
| `protocol` `[1]` and `replace` | blocking | retained: the comment lists every field for building your own |
| why `CrossFitting(enabled=False)` | blocking | "which is faster" |
| `BernoulliAdjustmentOutcome` mechanics; intervals wider than the pass zone | blocking | retained: in Go deeper; the reading says 20 refits leave the interval wide |
| "covered" and the 0.95 target | blocking | "contained the true value in 0.9465 of the samples (the target is 0.95)" |
| repeated caveats; restated digits; one-idea sentences; stacked qualifier; "does not validate the method" | tell | retained: each caveat sits where its verdict is read; the digits are the ones the narration test pins; the qualifier is the key review's condition |
| "the patients who chose it" | minor | "the patients it was learned from" in the heading and readings |
| title length; "It adds"; 3.19; 0.0241 is a truth; placebo reason; ten folds | minor | "It adds" fixed; the rest retained (the reasons are in `gains-reading`, `refutation-heading` and record.md) |

Main-path words after remediation: 2,583 of 2,600.
