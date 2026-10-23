# X88 sequential-offers: accuracy review 5

Reviewer: accuracy reviewer (read-only). Rewrite: branch `claude/project-thread-6y4xsw`, commit
b80e94e, reviewed against 49809d2. Inputs: the source diff (compared paragraph by paragraph), the
p5 reader's view and mechanical report, `key.md`, the base page's sensitivity-reading (b0a533e),
and `docs/technical-reference/validation-methods.md`, "Sensitivity to untestable assumptions".

Outputs: no stored output changed apart from the run timestamp. The notebook's five fast
documentation tests pass at b80e94e (`pytest tests/unit/test_documentation_runtime.py -k
"sequential and offers"`). Main-path words are 2,585 of 2,600.

## Process blocker: the p5 reader's view is stale again

`p5/sequential-offers.reader.md` has the current prose, but six cells (data, association, ltmle,
assessment, refute, deployment) show outputs from before re-execution. The same bug was seen in p2.
Examples: "known values of the synthetic law:", "arrow A_1 -> L_2", "history_names(1)", the
`surface / check / status` table, "VERDICT: none", "fitted win-back level". Re-render the view from
the executed notebook before persona 5 reads it, or its output-mismatch flags and any quiz answers
that lean on output labels will be noise.

## Part A: the key

No change to Q1 to Q7. Ledger updates:

- **Approved:** the recorded drop of the assessment-heading caveat (accuracy-4 finding 3). The point
  is carried by refutation-heading ("None of them can detect a hidden cause of withdrawal") and
  interpret, and the persona's count of seven repeats is a fair reason.
- **Restore:** the base claim "A move describes the dropped covariate only", which the ledger marks
  kept. Round 5 replaced it with its opposite (finding 1).

## Part B: findings

### Round-4 findings: status

| accuracy-4 finding | status |
| --- | --- |
| 1 bootstrap reading | fixed: "about four fifths of the standard error, which 20 refits cannot tell apart from it" |
| 2 sign in At a glance | fixed: "changes it by -0.088 (interval -0.147 to -0.029), about 9 fewer in 100" |
| 3 assessment caveat | recorded drop, approved (Part A) |
| 4 dropdown title | fixed: "what backs these readings, and checks that cannot run" |

### Major

**1. sensitivity-reading: the new benchmark sentence turns a description into an unsupported
extrapolation.**

Quoted: "So a hidden cause that acted like engagement would likely move these effects little."

What is wrong:

1. **It changes the statistical claim.** The base page said the opposite on purpose: "A move
   describes the dropped covariate only." The ledger records that claim as kept. A plain-language
   rewrite must not change statistical content.
2. **The move understates what a comparable hidden cause would do.** Dropping `engaged` and
   refitting measures only the part of engagement's confounding that `tenure`, which stays in the
   fit, does not already carry. Engagement is partly driven by tenure here (week-1 engagement has
   logit 0.2 + 0.5·tenure, and later weeks carry it forward), so part of its role is absorbed by
   the remaining covariate. A hidden cause as strong as engagement but unrelated to tenure would
   have none of its effect absorbed, so it could move the estimates more than this refit did. This
   is the known flaw of informal drop-a-covariate benchmarking (Cinelli and Hazlett 2020, JRSS-B,
   Section 6.1).
3. **The library's own benchmark is different.** In the library, the benchmark only calibrates the
   strength scale of a formal bound (`validation-methods.md`, "Sensitivity to untestable
   assumptions": the benchmark assumes "that dropping the covariate and refitting calibrates the
   scale"). This page has no such bound; sensitivity-heading says `cleverly` has none for
   treatments over time.
4. **"likely" has no evidence.** No study or probe on the page tests it.

The rest of the paragraph is accurate: the numbers, "not a bound", "matters more, or acts through
other paths", and the last sentence, "The rules ... need engagement, so this check gives them no
number".

Suggested fix: replace the sentence with "So engagement, a real cause of withdrawal, shifts these
effects little once tenure is kept. The move describes engagement only." Then keep "The move is not
a bound: a hidden cause that matters more, or acts through other paths, could move them further,
...". If the author wants to tell the reader what the small move means, a correct version is: "A
hidden cause would have to do more than engagement does here, beyond what tenure already carries,
to move them much; whether one exists is a judgment."

### Changes checked and accurate

- At a glance: the signed form and "about 9 fewer in 100".
- association-reading: the one-sentence arrows are right. A week-1 discount raises week-2
  engagement (0.886 against 0.551). Engaged customers more often get no offer (0.399 against
  0.308). They stay tracked more often (0.969 against 0.929).
- identify-reading: dropping "here called overlap" leaves no orphan, since "overlap" no longer
  appears in any cell.
- refutation-reading: "their `t`, the average over its own standard error, is -0.59", "spread about
  as much as predicted (`rho` 0.93)", and "barely moves" all match the output. The bootstrap
  sentence is as suggested in accuracy-4.
- interpret: "the consent checks above cannot confirm the consent model" agrees with
  assessment-reading.
- The deployment comment is shorter and still true. The data cell's "drop every line that uses
  `truth`" covers the printed true share.
- The heading "Estimate each policy's effect" matches the section; the paired comparisons follow
  under their own heading.

## Addendum: check of 794b905 (with 85616aa), against b80e94e

The p5 reader's view is now current: every stored output and every prose paragraph of 794b905
appears in it. The assessment output is split into two streams in the view, which is harmless. The
process blocker above is closed. No stored output changed. The five fast documentation tests pass
at 794b905. Main-path words are 2,594 of 2,600.

**Finding 1 (major): fixed.** sensitivity-reading now reads "So engagement shifts these effects
little once tenure is kept. The move describes engagement only." The base claim is restored, and
the tenure qualifier states what the refit measures. Leaving out "a real cause of withdrawal" here
is fine, because the paragraph's first sentence and sensitivity-heading both say it. One nit, not a
finding: "The move describes engagement only. The move is not a bound" repeats "The move"; "It is
not a bound" reads better.

**At a glance: checked.**
- The question now carries the population and the hypothetical ("Among active subscribers whose
  term runs through week 4 ... if all of them stayed tracked"). This matches plan, protocol
  (target population and eligibility), and interpret.
- The interval clause ("which covers sampling variation and assumes a correct model of who
  withdraws") is accurate. The hidden-cause assumption stays in the caveat paragraph, which
  applies it to "the answer", so dropping the old trailing clause there loses nothing.

**Refutation wording: checked.** "you judge these numbers yourself" and the retitled Details are
accurate.

### Minor (new)

**A1. At a glance: "covers sampling variation" lost "only".**

Quoted: "(95% confidence interval 0.035 to 0.115, which covers sampling variation and assumes a
correct model of who withdraws)".

What is wrong: interpret says "The intervals cover sampling variation only". Without "only", a
reader can take the interval to also cover uncertainty about the assumptions, which is the misread
the clause exists to prevent. Suggested fix: "which covers sampling variation only and assumes a
correct model of who withdraws".

**A2. At a glance: "win-back then ship" is named before it is defined.**

Quoted: "or from win-back then ship, so no best policy among these three can be named."

What is wrong: the round-4 gloss "(free shipping for engaged customers instead of nothing)" was
removed, so At a glance names a policy it never defines; plan defines it later. This is not a false
claim, but the persona-3 and persona-4 answers both rely on knowing what the policy is. Restore a
short gloss if the budget allows (6 words remain).

### Open after 794b905

Only A1 and A2, both minor. Part C waits for the persona-5 answers.

## Part C: quiz grading (persona 5, current view at 794b905)

| question | grade | notes |
| --- | --- | --- |
| Q1 | correct | Five policies, week-4 full-price share against sending nothing, "active subscribers", "if all stayed tracked". Leaves out "whose term runs through week 4" and "which beats which", both minor. The At a glance edit worked: this is the first persona to give the population. |
| Q2 | partial | Every number is right, including the discount interval in its "lower" form (3 to 15 points lower). Leaves out "sampling variation only" and the correct-consent-model condition. That makes four personas in a row, even with the condition inside the At a glance parenthesis at 794b905. Moving it into its own sentence, as 74dbd18 does, is the right next step. |
| Q3 | correct | Confounder and mediator, the selected group, 0.646 vs 0.562, 0.049 vs 0.072. |
| Q4 | correct | All five conditions, and the uncheckable set and consent-model status as interpret states them. |
| Q5 | correct | Every cell in the key plus association, `OFFER_WEEKS`, `plans`. |
| Q6 | correct | All supported by the page. |
| Q7 | correct | Full answer. |

Summary: 6 correct, 1 partial, 0 wrong. The only open quiz signal is Q2's interval condition.
