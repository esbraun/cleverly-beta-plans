# X314 selection review

Reviewed [selection options](selection-options.md) at 9f80071585e1 against
[findings 2-4](independent-plan-review-2.md) and [boundary rev 1](boundary-design.md).
Analytical review only. **Amend before design sign-off.** The existing hold stays.
This review makes no finding on the targeting fix or its acceptance.

## What works

- Finding 2 has a useful proposed answer. M tests the actual automatic bounds,
  both targets, attempted yield and all/clear calibration. Counting contact as
  information and retaining any validated safety action in every mutation
  separates their effects. Freeze the same solver and safety policy for the
  historical-count comparator. Keep the stop if an all-draw endpoint is undefined.
- Finding 3 improves substantially. Neither S nor SW sets the floor. The same
  endpoint must fail on the entire low law and on newly warned B-clear, inactive
  draws for each target. This rules out an error confined to already lost fits.
  Freeze the first endpoint passing **both** tests per target and pair. Requiring
  every frozen leg on independent confirmation avoids picking a favorable
  endpoint there. The E separation argument survives the change.
- Finding 4 is answered. Keep the stated sequence, including a fresh reading of
  D EY1, and carry it into the combined plan. Old D/W results cannot qualify it.

## Amendments

1. **Major. Reconcile denominators before screening.** At 6,400 and .70 the
   proposed 4,480, binomial SE .00326 and log half-width
   2.576(.80)/sqrt(4480) = .0308 are correct as approximations. But "each
   required ... calibration reading here" leaves the inherited canonical gate
   ambiguous. At 3,200 attempts its .75 yield allows 2,400 clear, and 3,000
   would effectively require .9375. Specify the minimum by phase and group.
   If universal in development, increase canonical attempts (6,400 suffices at
   the screen) and require the compact rescue share itself to meet 3,000/6,400
   = .46875, or size separately. The .45 separation events do not guarantee
   that rescue count. In registration encode the count minimum jointly with
   the switch or rescue rate gate and charge its miss once. For example, .55
   of 4,400 is only 2,420. Inventory both historical and proposed M clear
   groups, and count identical all-draw endpoints once.

2. **Major if claiming a boundary or excluding harm. Specify what is identified.**
   The two laws can establish a deficit among switchers in one law and
   calibration of all and clear in another. They cannot locate a crossing at
   C. A deficit confined to [.5C,.7C) can drive the low switch result while
   [.7C,C) is calibrated. Changing p also changes the sampling law. Describe
   C as the smallest qualifying tested policy within a family. Report the
   adjacent candidate's discordant band with its own SD, precision and sample
   size. Require a separate frozen local contrast if claiming the additional
   warnings over that candidate are justified by a deficit in that band.
   The existing switch tests establish classification changes.

   For the negative decision B can itself remove fits that would stay clear
   under the shipped counts. Tabulate shipped-clear/B-lost separately, with
   the same safety actions. A satisfactory B-clear reading cannot exclude
   harm there. Keep any exclusion explicitly confined to the enumerated
   groups. A thin or unresolved group cannot support a wider claim. Freeze
   the group list independently of the draws used for inferential exclusion,
   or keep the searched results descriptive. Geometry selection on fitted
   scores can select on errors even before looking at coverage. For a fixed
   list, requiring every lower bound to pass is an intersection-union test
   for the joint claim. It does not give simultaneous interval coverage.

3. **Clarify the decision table.** Separate a credible safety signal on
   descriptive S (pause for diagnosis) from candidate rejection on the
   prespecified selection grid. Rev 1 includes S in leakage rejection. Retiring
   quotas also removes the argument that stress clear calibration cannot
   activate by 20,000. Explicitly retire that conditional gate on S/SW or
   budget it and specify its consequence. Retain the broad low conditional
   rule separately. Distinguish no demonstrated deficit, unresolved evidence
   and a demonstrated deficit with no eligible pair. Only the last requires
   redesign on the evidence of failure alone. None licenses an automatic
   replacement cutoff.

## Author's disposition, pending independent review

The [amended options](selection-options.md) remain provisional. The hold stays.

| Finding | Change |
| --- | --- |
| 1. Denominators | Set 6,400 development attempts for canonical foldwise 1,500, M and both table grids. Specify 3,000 eligible per required group by phase and target, including compact rescue. Combine count and rate in one registered acceptance event. Inventory both M clear groups and count identical all-draw endpoints once. |
| 2. Scope | Limit the result to the smallest qualifying tested policy per family. Report adjacent discordance with group-specific precision and historical-clear losses under B. Keep searched results descriptive, with no claim of a crossing, local incremental deficit or exclusion of harm. |
| 3. Decision | Retire S/SW count gates, including conditional calibration and leakage rejection. Safety signals pause the whole proposal separately. Keep broad low conditional calibration and distinguish no demonstrated deficit, unresolved readings and a deficit without a qualifying policy. |
