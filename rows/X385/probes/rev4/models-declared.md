# X385 prospective checks

Freeze before simulation. First rerun the table in probes/close-check/blocks.py (its cases, seeds, sample sizes, targets and counts), the two hazard cases and ten tolerance cases of evidence-review/close, and the collinearity refusal there. Compare the original block calculation and the new one. The additive case is a limit. Tiny reads the high group even for the intercept. The weighted low intercept does not.

## Fresh draws

Use numpy default_rng with 3854100 + i for costs and sites and 3855100 + i for events, i = 0 through 59 in each case. Share data within a stream. One held binary A, independent fair A and V, independent uniform W on (0,1), Z on (-1,1), G uniform on {0,1,2}. Draw in that order, n = 600. Rule r treats W above half, n as a regimen means never. One fold, fit seed 0. Use the closing fits and learners, with one-step targeting for hazard. In a cost stress draw use 1000 times Bernoulli(.01) on treated followers in the high group and independent Gamma(2,2.5) elsewhere. Generate the Bernoulli vector first, then the gamma vector, then another independent gamma for an earlier repeated outcome. The high group is G = 2. For a tilt of 2 use every treated row there. The rule mean there is 7.5, or 25/3 under the tilt, and 5 elsewhere.

| name | terms or fitted spaces | coefficient checked |
| --- | --- | --- |
| three | 1, G=1, G=2 | last minus base, 2.5 |
| units | three with indicators scaled by 1/64 and 64 | 2.5/64 |
| masses | three with group weights 1, 1e-4, 1e4 | 2.5 |
| ghosts | three with 3 added to last indicator where Z>.8, zero mass there | 2.5 |
| regimens | three at r, separate quadratic in Z at n | r difference |
| visits | three at visit two, separate quadratic at one | final difference |
| crossed | three at r, visit two, a separate line in Z in each of the other three regimen and visit cells | final r difference |
| loglines | group-specific intercepts and slopes in Z, log link | high minus base intercept, log(1.5) |
| sdr | same lines, identity and SDR | high minus base intercept, 2.5 |
| tilt | three, IPSI | 10/3 |
| small | three with 2^-42 added to last indicator on base only | intercept, (5 - 7.5 times 2^-42)/(1 - 2^-42) |
| site1, site4 | 1, indicator of first 1 or 4 people, ordinary gamma throughout | site difference, 0 |

Use disjoint columns across separate cells and treatment coding within groups. Also check the unaffected base intercept except in small. For site cases count constant levels among followers separately from no followers and estimate the price on current intervals.

Event draws use early event probability .12, then among survivors .008 for high treated followers and .24 otherwise, masked after an event. Generate uniforms for the two visits in order. For competing events add a second cause in the top .10 of each uniform, absorbing either cause. Target the first cause at two, comparing G=2 with G=0 on the logit scale. Its risks are .12 + s times .124 and .12 + s times .24, s = .88 or .78. Use a separate line in Z at visit one and three at visit two. Run survival-iterated, survival-hazard, competing-iterated and competing-hazard, plus survival-hazard-lines and competing-hazard-lines with separate lines by G at two. Check base too.

Smooth controls use the ordinary gamma vector throughout. Check the Z coefficient (truth zero) with 1 and Z, then adding Z squared, then adding V instead, then with log link on the line, SDR on the line, IPSI on the line, and a line weighted by 2+Z. No split by individual Z. These are seven separate retention checks.

## Decision

Read the shipped interval, including all existing refusals. No replacement seeds. Report failures separately and diagnose any route that cannot be exercised. Count caught and missed against nonempty flat treatment levels on scored followers by cell and declared independent group, including both levels and the base if read. Count false flags on varying groups and unrelated coefficients. Report current hits among shown, including the flagged subset. Require every such flat draw caught, zero flags on unrelated or varying controls, and every shown smooth control retained, even one that misses. Use 54/60 hits as a descriptive good-coverage check on smooth controls. These paired probes make no coverage claim. No pass from an empty positive test. If the first computation fails, try exact structural decisions on the supplied design values and the link-specific equation, then apply the stop rule. No search for additive subgroups.
