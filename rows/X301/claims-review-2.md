pass

0 blockers, 0 majors, 0 minors, 0 nits.

# X301 repeat statistical claims review

Plans 9c592844940f8b5e3560a004cc37f52fc8bffa79, including the remediation table in claims-review.md.
Library c57e908ab78f7ffc59cfae2cff208f45d0f1a98a..139376f2ca65de293aa025cd36bf5d6ecb3e0d17.
Static review confined to the three findings and directly changed claims. No tests or studies run.

## Findings closed

1. **Cumulative rate (blocker).** Checked riesz-tmle.md lines 279-296 and 323-346 against [Balkus et al. v2, Remark 2, page 13](https://arxiv.org/pdf/2604.21721v2#page=13). The expansion assumes an EIF solution and pairs each cumulative weight error with the conditional mean of the fitted pseudo-outcome minus the targeted regression. Telescoping retains earlier factor errors even when a later factor is exact. In the original two-stage example the later product can still be of order n^(-2/5), which the revised sufficient condition correctly excludes. Splitting at the product of projections and applying Cauchy-Schwarz to both terms bounds the full remainder for fixed stage count. Exact saturation removes only the approximation contribution. Bounded regression errors and consistent cumulative weights give a vanishing remainder. The text separately addresses the other expansion terms, boundedness and empirical process control.
2. **Penalty search (major).** The point docstring and both runtime warnings now describe the effect of the search warning alone. The changed point and regimen tests distinguish default inference from fixed withholding under the same warning. The scheduled-fit tests also check actual interval access, refusal and diagnostic access. The revised status text allows for possible projection error without asserting bias on every fit.
3. **Accepted fits (minor).** capabilities.md lines 172-174 limits the point estimate to accepted fits and explicitly identifies the CV refusal. The changed dictionary and representer claims separate schedule provenance from fitted kind. Selection through Sieve.at respects the declared limits, and the bare categorical exception does not extend to a wrapped basis that can reduce to a constant.
