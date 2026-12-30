# X352: check of the independent plan challenge

Checked: the [challenge](independent-plan-review.md) of plan rev 7 (`2be7195b`), commit `d615c842`, against plan rev 8 (`92c416e3`). The session that wrote the plan ran the report's scripts and its own. X334's build `61b1a14a` supplied real policy records, which did not exist when the challenge was written.

**Result: every finding points at something real. One blocker was closed by rev 8, and two were open. All ten findings are answered in rev 9.**

| finding | their rating | checked | open in rev 8 | answer in rev 9 |
| --- | --- | --- | --- | --- |
| B1 order by the chance before the bound | blocker | confirmed | no | rev 8 reads both orders. The report's script gives .929, .946 and .979 for its three upper limits with X334's final reference, .826, .856 and .887 with the one it read |
| B2 an empty shared level is lost | blocker | confirmed, and it reaches the package | **yes** | the shared rows are read in a second way, per level of the last node, and the larger part counts. New cell `empty_shared` and a test |
| B3 slopes with a sign | blocker | confirmed as a gap of the text. A build that follows it literally gives 12 in place of 4 | **yes** | signed slopes throughout, a reference that takes them, T1 with a mutation |
| M1 the evidence rebuilds the variance from cell counts | major | confirmed as a fact. The conclusion holds with the real records | yes | the longitudinal and attributable cells, and ten point cells, are run on the records of X334's build |
| M2 median and transform do not commute | major | confirmed (.0500 and .0402) | **yes** | each split transforms and forms its complete variance first. Measured on 6 laws. Bitwise equality only where the arithmetic is shared |
| M3 static arms with a risk near 1 | major | confirmed (.8895) | yes, as a claim | the grid goes to .99, the exception is stated, and the fault goes to a new row |
| M4 the record of the natural course, and tilts | major | confirmed | **yes** | the record is defined, tilts compute it again, T12 has both cases, and the cell `paf_hidden` adds a part in 4 of 10 fits |
| M5 sizes and stopping rule | major | confirmed | **yes** | all gates are sized with the uncertainty of the pilot, and every red outcome has a consequence. A cell for the sum of standard errors is declined, see below |
| m1 sign under a decreasing transform | minor | confirmed | yes | the sign is read on the reported scale, T7 |
| m2 two meanings of length | minor | confirmed | yes | all lengths are on the log scale |

## B2 in package fits

In 43 of 240 fits of two laws nobody in the shared stratum had taken the level at the last node, and the package gave an interval in all 43. So the case is not one that the library withholds. At the study's law (`empty_shared`, 4,000 fits) today's interval covers .912, the rule .972 with .001 of the misses below, and the rule with the first reading alone .943 with .030 below.

The report asks to combine the readings without counting twice. Adding them would do that, so the rule takes the larger. A shared level that is empty at an earlier node is still not seen. X334 has the same limit for differences.

## M1 with real records

Two laws with 4,000 package fits each. `two_stochastic` covers .658 today, .735 with nothing added and .999 with the rule from records. The second law covers .894, .909 and .998. Rebuilt from cell counts the rule covers .999 and .998. The gain of the factor on V holds too: without it the two laws cover .837 and .911.

The SE factor is not the same: at `two_stochastic` its median over the fits is 1.80 with the records and 1.00 rebuilt from the counts, and its mean 3.34 and 2.93. So the report is right that they are two calculations.

The import from X334's `evidence-review/` stays. That folder is in the same repository, and the script names the file.

## M5: the sum of standard errors

Over 8,450 laws with two and three nodes the factor on V alone and the full rule give the same laws under .93. No law was found that a study could gate on. The plan therefore claims no measured gain, says why the sum is kept, and tests it by a mutation alone.

## Routes that the report lists

All six are answered in sections 2a.2, 3 and 4 now: blocks of two incremental interventions, an empty shared level, fold-local and tilted records, signs of a general gradient, the other callers of `smooth_contrast`, and a transform of a combined repeated estimate.

## What else changed in rev 9

- **X334's flag** (its rev 16 to 19). With several treatment decisions T is added only over 1.3 times the SE. Over the same 8,450 laws it costs a ratio at most .004 at the worst law of a set.
- **Separable effects** were not named in rev 8. They are covered now, with a search, package fits and a cell.
- **Repeated fits of `paf`** read `supported` and cover .878 today at a law with a hidden side. This is evidence for question 1 of [X384](../X384/scope.md).
