# X88 sequential-offers: accuracy review 6

Reviewer: accuracy reviewer (read-only). Rewrite: branch `claude/project-thread-6y4xsw`, commit
74dbd18, reviewed against 794b905. Inputs: the source diff (compared paragraph by paragraph), the
p6 reader's view and mechanical report, and `key.md`.

Outputs: no stored output changed apart from the run timestamp, and every output stream appears
verbatim in the p6 reader's view, so the view is current. The notebook's five fast documentation
tests pass at 74dbd18. Main-path words are 2,596 of 2,600.

## Part A: the key

No change to Q1 to Q7. Q2's interval condition now sits in its own At a glance sentence next to the
0.075, so Q2 is gradable as written. Ledger: the dropped "about 9 fewer in 100" (a gloss, which the
signed interval and "lower" in interpret still carry) and the dropped "The numbers are computed as
usual" (padding) need no fate rows. Neither was a pre-rewrite claim.

## Part B: findings

### accuracy-5 open points: status

| point | status |
| --- | --- |
| A1 "only" | fixed: "The interval covers sampling variation only and assumes a correct model of who withdraws." |
| A2 win-back then ship gloss | fixed: "(free shipping for engaged customers instead of nothing)" restored |
| nit "The move ... The move" | resolved by the rewrite below |

### Changes checked and accurate

- **sensitivity-reading.** "This shows that the fixed-offer effects lean little on engagement once
  tenure is kept" is exactly what the refit measures. "It says nothing about how far a hidden cause
  would move them" keeps the base claim that the move describes the dropped covariate only. "Someone
  who knows why customers withdraw must judge whether such a cause exists" and "the rules ... this
  check gives them no number" are accurate.
- **At a glance.** The interval sentence is accurate. The hidden-cause assumption stays in the
  caveat paragraph, which covers "the answer". "The data are simulated; the true win-back effect is
  0.072" matches the printed `ate_regimen[win_back vs none] 0.0722`.
- **plan.** "The key assumption is that $U$ does not exist: nothing unrecorded drives both consent
  loss and the order." The legend and fence define $U$ as an unrecorded cause with arrows into
  $C_t$ and $Y$, and the colon clause states the precise assumption. An unrecorded variable that
  affected only the order would be harmless, and the clause correctly does not exclude one.
- **ltmle-reading.** "Mention the label when you report the numbers." This is accurate, and nothing
  of substance was lost.

### Nits (no change required)

- **At a glance: "The interval" is singular.** It sits after the win-back sentence, but the same
  condition applies to the discount interval and the 0.163 interval that follow. "Each interval"
  or "These intervals" would be exact, if the 4 words of budget allow. As written it is not false
  for the interval it names.
- **sensitivity-reading: the reason after "since" is narrower than the full one.** "one that
  matters more, or acts through other paths" leaves out the third case from accuracy-5: a cause as
  strong as engagement but not tied to tenure, which the refit cannot see. The claim the sentence
  makes ("says nothing") is already correct, so this is optional. A possible wording: "since one
  that matters more, is unrelated to tenure, or acts through other paths could move them further".

### Open findings

None that affect accuracy. The two nits above are optional.

## Part C: quiz grading (persona 6, at ad19ab3)

ad19ab3 changes only two code comments, plus output stream splits from re-execution. Both comments
are accurate: weeks 1 to 3 are the offer weeks, and the assessment cell filters `time == 3`.

| question | grade | notes |
| --- | --- | --- |
| Q1 | correct | Five policies, week-4 full-price share against sending nothing, active subscribers, "if everyone stayed tracked". Leaves out only the minor "term through week 4". |
| Q2 | correct | Every number right (signed discount interval, 0.163 as 11.0 to 21.7 points). For the first time in six personas, it also says that "the intervals cover sampling noise only and assume the model of who withdraws is right". Moving that condition into its own sentence in 74dbd18 worked. |
| Q3 | correct | Full answer, including "both engagement-based policies come out too low". |
| Q4 | correct | All five conditions, the uncheckable set, and the status of the consent model. It also says the drop-`engaged` refit gives no bound. |
| Q5 | correct | Every cell in the key, plus association, deployment, and the `truth` lines in other cells. Its B1 (hard-coded weeks in association) is the gap ad19ab3's comment now closes. |
| Q6 | correct | All supported, including that the intervals do not hold if a hidden cause or a wrong consent model is present. |
| Q7 | correct | Full answer. Also cites the true gap of 0.013 (printed) and the 100-draw Details. |

Summary: 7 of 7 correct. No open quiz signal remains.
