from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/docs/references.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


LMTP = "https://github.com/nt-williams/lmtp/blob/f04a2b47f46debc515ce4ae778e05ebfde922c44"
DRTMLE = "https://github.com/benkeser/drtmle/blob/538a3a264c1ca984b6d88978ca7f96165f43152c"
CTMLE = "https://github.com/jucheng1992/ctmle/blob/18de559f47dc1286617350a0668391e80e1dbf7c"

sub(
    """  conditions. Cited by the [time-to-event tutorial](examples/longitudinal-survival.ipynb).

## Incremental interventions""",
    f"""  conditions. Cited by the [time-to-event tutorial](examples/longitudinal-survival.ipynb).
- The `lmtp` 1.5.4 snapshot above, [`R/contrasts.R`, lines 19-57]({LMTP}/R/contrasts.R#L19-L57),
  forms `lmtp_contrast(type = "rr")` and `type = "or"` from the influence curves of two fits
  through the operators of `ife` 0.2.3. The curves are $IC_a/\\psi_a - IC_b/\\psi_b$ and
  $IC_a/(\\psi_a(1-\\psi_a)) - IC_b/(\\psi_b(1-\\psi_b))$, with the interval on the log scale.
  `LongitudinalResult.ratio` uses the same curves. A numeric reference is not offered.
- Royston & Parmar (2013), *Restricted mean survival time: an alternative to the hazard ratio for
  the design and analysis of randomized trials with a time-to-event outcome*, *BMC Medical
  Research Methodology* 13:152. The definition of the RMST as the area under the survival curve up
  to a horizon. Pending source read for the section locator.
- Andersen, Hansen & Klein (2004), *Regression analysis of restricted mean survival time based on
  pseudo-observations*, *Lifetime Data Analysis* 10:335-350. The restricted mean time lost to one
  cause. Pending source read for the section locator.
- The full-refit bootstrap of `LTMLE` has no source for this estimator. The registered
  [full-refit bootstrap study](technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md)
  measures its percentile interval with correctly specified GLM nuisances at $n = 1000$ only.
  Cai & van der Laan (2020), in [collaborative TMLE](#collaborative-tmle), is the warning
  for a data-adaptive nuisance.

## Incremental interventions""",
)
sub(
    f"""  [`ctmleDiscrete`, lines 173-185]({CTMLE}/R/ctmle_discrete.R#L173-L185)
  forms the interval from that variance at `best_k`. Neither block differentiates the
  cross-validated stopping rule.""",
    f"""  [`ctmleDiscrete`, lines 173-185]({CTMLE}/R/ctmle_discrete.R#L173-L185)
  forms the interval from that variance at `best_k`. Neither block differentiates the
  cross-validated stopping rule.
  [`evaluate_candidates`, lines 200-201]({CTMLE}/R/functions_discrete.R#L200-L201) calls
  `calc_varIC(..., ICg = TRUE)` for every candidate, and
  [`ctmleDiscrete`, lines 181-196]({CTMLE}/R/ctmle_discrete.R#L181-L196) reports `var.psi`
  and `CI` from the second value at `best_k`. `logistic_plugin` reports that value, and
  `plugin_interval` reports the first.""",
)
sub(
    """`R/estimate.R` loops the reductions over treatment levels and constructs a compatible initial
mechanism; `R/fluctuate.R` applies independent one-vs-rest mechanism fluctuations.
""",
    f"""`R/estimate.R` loops the reductions over treatment levels and constructs a compatible initial
mechanism; `R/fluctuate.R` applies independent one-vs-rest mechanism fluctuations.

The same snapshot fixes two post-fit conveniences. [`R/confint.R`, lines
146-167]({DRTMLE}/R/confint.R#L146-L167) forms `ci(contrast = list(f, f_inv, h, fh_grad))` as
$f^{{-1}}(f(h) \\pm z\\,se)$, with $se$ from the gradient of $f \\circ h$.
[`R/test.R`, lines 85-183]({DRTMLE}/R/test.R#L85-L183) forms `wald_test(null = )` as
$(f(h) - f(\\text{{null}}))/se$. `contrast(transform=)` and `ParameterEstimate.wald_test` reproduce
both, and sort the transformed limits.
""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
