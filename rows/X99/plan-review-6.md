# X99 plan review 6 (narrow repeat review of rev 6)

**Verdict: implement.** Plans commit `125bcaf2` (plan rev 6, `rows/X99/design_numbers.py`), code at
cleverly-tmle `0950da67`.

Counts: blocker 0, major 0, minor 2, nit 1.

Scope: the five findings of review 5 and what their fixes touched (section 5.4 steps 1-5, the
5.4 sizing bullet, the 5.3 N-sl row, the 5.6 budget text), read from
`git diff 7e78a365 125bcaf2 -- rows/X99/plan.md rows/X99/design_numbers.py`. Everything reviews 1
to 5 verified is taken as accepted.

## Commands

All are run from `/tmp/claude-0/x99review6`, which holds `design_numbers.py` at `125bcaf2`,
`chk6.py` and `chk6b.py`. The interpreter is `/home/user/cleverly-tmle/.venv/bin/python -I`.

- **Command 0**, `python -I design_numbers.py` (28 s). The relevant lines:
  - `R=4400: ... family of 49 0.985 (shipped calibration_pass spread ...: 0.997)`, and
    `R=4000: ... 0.957`, `R=3600: ... 0.885`.
  - `pilot SD of r-hat: R_p=400 0.0378 R_x=2000 0.0169`.
  - The step 4 cases, 0 stops out of 1,000 each, with the 99% upper bound 0.0046:
    - c = 0.572, rows perfectly correlated: pooled c-hat mean 0.571, SD 0.0343, largest lower
      bound 0.565, family 0.985.
    - c = 0.572, rows independent: SD 0.0053, largest lower bound 0.574.
    - c = 0.50, rows perfectly correlated: largest lower bound 0.489, family 0.997.
    - 5 rows at 0.75 and 37 at 0.572: pooled mean 0.593, largest lower bound 0.599, family 0.960.
  - The step 3 SE-ratio row at uniform r = 1.0, 0.97, 0.96 and 0.95 confirms with probability
    0.0002, 0.0256, 0.0923 and 0.2474. The joint row confirms with probability 0.138-0.315,
    0.456-0.762 and 0.812-0.973.
  - The pilot path: `P(plug-in<0.90 | pilot 400)` is 0.989, 0.999 and 0.999, and
    `P(<0.90 | extended 2000)` is 0.5630, 0.7540 and 0.8150 (5, 7 and 8 rows).
- **Command 1**, `python -I chk6.py` (29 s, part 1). This is the `stop_rule` of the plan, with rows
  perfectly correlated:
  - At the boundary c = 0.6387 it stops 3 times in 4,000 runs (0.0008, CP 99% upper bound 0.0025).
  - At c = 0.70 it stops 93 times in 1,000 runs (0.093).
  - At c = 0.75 it stops 522 times in 1,000 runs (0.522).
- **Command 2**, `chk6.py` part 2. This is the step 3 SE leg, $\hat r \pm 3.868\,\mathrm{SE}$ with
  the delta-method SE, at r = 1 and c = 0.572, over 200,000 simulated rows of 2,000 draws.
  - 21 exclusions, 16 low and 5 high: a rate of $1.05 \times 10^{-4}$ against a nominal
    $1.10 \times 10^{-4}$.
  - The standardized $\hat r$ has SD 1.003 and skew -0.03.
  - $P(|t| > 3)$ is $2.78 \times 10^{-3}$ against $2.70 \times 10^{-3}$.
- **Command 3**, `python -I chk6b.py`. These are the heterogeneous families at R = 4,400 whose
  product is exactly 0.95:
  - 1 row at c = 0.986, with a pooled c of 0.582.
  - 3 rows at c = 0.835, with a pooled c of 0.591.
  - 5 rows at c = 0.783, with a pooled c of 0.597.
  - For comparison, 3 rows at 0.90 give a family of 0.927 and a pooled c of 0.595.
- **Command 4**: a one-liner that computes the family at R = 4,400 at uniform c. It gives 0.95 at
  c = 0.6387, 0.884 at 0.70 and 0.799 at 0.75.

## Review 5 findings

| finding | rev 6 fix | verdict | evidence |
| --- | --- | --- | --- |
| 1 (major): step 4's $\hat c$ SE depended on an unstated $\rho$ | delta-method rule: $\psi_i$ of $\hat r = \overline{SE}/s$, $q_i = $ mean of $\psi_i^2$ over the 42 rows, $\hat c = \bar q$, $\mathrm{SE} = \mathrm{sd}(q)/\sqrt{R_x}$, stop when $\hat c - 2.326\,\mathrm{SE} > 0.6387$; `stop_rule` | **fixed** | See the notes below the table. |
| 2 (minor): false precision of the stop rates; the design test was underspecified | end-to-end simulation, 1,000 pilots per case, CP bound, design test requires bound at most 0.01 at c = 0.572 correlated | **fixed** | The command 0 figures match the plan: 0 stops in every case, an upper bound of 0.0046, and a largest lower bound of 0.599, which the plan rounds to 0.60. The bound 0.0046 is at most 0.01, so the design test's requirement holds. That requirement cannot fail for a correct implementation (new finding 2). |
| 3 (minor): pooled $\hat c$ hid dispersed rows from the product rule | R fixed at 4,400 for every calibration cell, raise branch removed, per-row $\hat c_i$ reported | **fixed** | See the notes below the table. One sentence overstates what 4,400 buys (new finding 1). |
| 4 (minor): percentile bootstrap at the step 3 leg level | $\hat r \pm 3.868\,\mathrm{SE}$, delta-method SE | **fixed** | 3.868 is $z_{1-0.01/182}$. Command 2 gives the leg's actual rate at r = 1 as $1.05 \times 10^{-4}$, against a nominal $1.10 \times 10^{-4}$, so the normal interval holds its level at this tail. The lower tail is somewhat heavier, 16 against 11 expected, which is within Poisson noise and offset by the upper tail. `confirmation_rates` models this interval. |
| 5 (nit): wording | "a stop is never answered by raising R"; $\lvert M^{-1}\rvert\bar\Gamma$ entrywise; $R_\infty$ weighted LS projection; `sine_miss` labelled unweighted | **fixed** | With $a = (M^{-1}\Gamma)_{j\cdot}$ and $\lvert a\rvert \le g$ entrywise, $a^\top V a \le g^\top\lvert V\rvert g$, so $\bar\sigma$ is a valid bound. |

Notes on finding 1:

- `stop_rule` matches the formula in the plan. Its $\psi$ term is correct: the influence of
  $\overline{SE}$ is $SE_i - \overline{SE}$. The influence of $s$ is
  $((\theta_i - \bar\theta)^2 - s^2)/(2s)$. Their ratio gives the plan's $\psi_i$.
- $E\psi^2 = (c - 0.5) + 0.5 = c$ under the plan's model, so $\hat c$ estimates the same $c$ that
  sizes R.
- Replicates are iid, so $\mathrm{sd}(q)/\sqrt{R_x}$ is the right SE whatever the correlation
  between rows.
- The log-normal spread $v = \sqrt{\log(1 + c - 0.5)}$ now gives $\mathrm{Var}(SE) = c - 0.5$
  exactly. Rev 5 used $\sqrt{c - 0.5}$.
- The rule involves no $\rho$, $B$ or bootstrap. The only unstated choices are the ddof
  conventions, and they are negligible at $R_x = 2,000$ (nit 3).
- Command 1 measures the level at the boundary c = 0.6387 as 0.0008. That is below the nominal
  0.01, so the rule is conservative.

Notes on finding 3:

- Command 0 gives 0.985 at R = 4,400, and 0.960 with five rows at 0.75.
- The guide's fallback asks for a family product of at least 0.95 at target, and both figures
  meet it (`guide/studies.md` "Sizing"). The fallback names no smallest R, so a fixed R = 4,400 is
  consistent with it.
- The 5.6 table prices the GLM cells at 26,400 fits, which is $6 \times 4,400$, and N-sl at
  4,400. The placement text no longer mentions R_max.
- The steps 1-2 numbers were recomputed at R = 4,400 and match command 0: 0.989 to 0.999, and
  0.56 to 0.82.
- No stale reference to 4,000 with a raise, `C_RAISE`, $B$, R_max or $\rho$ is left in 5.4 or
  5.6.

## Checks requested

- **R = 4,400 fixed, family 0.985 and 0.960; consistent with the Sizing rule and the budget.**
  No finding beyond minor 1.
- **Delta-method stop: well defined, and simulation support for the claim and the design test.**
  The rule is well defined, and the simulation supports both the plan's claim (each rate below
  0.005) and the at-most-0.01 requirement. Minor 2 concerns what the test can detect, not whether
  it holds.
- **Step 3 SE leg and the nit fixes.** No finding.

## New findings

### 1 (minor). "The extra 400 keeps the product rule when a few rows are more dispersed" holds only up to a computed limit

**Evidence.** Section 5.4, the sizing bullet, says: "the extra 400 keeps the product rule when a
few rows are more dispersed than the pooled $\hat c$ shows (five rows at $c = 0.75$ ... give 0.960)".
Command 3 shows that the product holds at 0.95 only up to these limits, with the rest at 0.572:

- 5 rows at c = 0.783;
- 3 rows at 0.835;
- 1 row at 0.986.

Three rows at 0.90 give 0.927. Their pooled $\hat c$ of 0.595 is far below what the step 4 stop
needs. The stop needs a lower bound above 0.6387, and at 0.70 uniform it fires only 9% of the time
(command 1). So such a family runs with a family pass below 0.95 and nothing reads it. The per-row
$\hat c_i$ are reported but not read.

This raises the false-fail chance of the gated run. It cannot make a gate pass wrongly, which is
why it is minor. Review 5 accepted the pooled reading, and this finding does not reopen it. It
concerns only the sentence's scope.

**Remediation.** Qualify the sentence with the computed tolerance: R = 4,400 keeps the product at
or above 0.95 for up to five rows at $c \le 0.78$, three at $c \le 0.83$, or one at
$c \le 0.98$, with the rest at 0.572. Add these to `dispersion_step`'s printout or to the design
test. Optionally, have the report flag any row whose $\hat c_i$ exceeds 0.78. That is a reading,
not a stop.

### 2 (minor). The design test's false-stop requirement cannot fail for a correct implementation, and the rule's level and power are not stated

**Evidence.** At c = 0.572 a stop needs $\hat c$ about 4.3 SD above its mean, even with rows
perfectly correlated (SD 0.034, command 0). So "upper bound at most 0.01 at c = 0.572" passes for
almost any implementation that computes something near $\hat c$. It would not catch, for example,
an SE that is too small by a factor of two.

The level that matters is at the boundary c = 0.6387. There the rule stops 0.0008 of the time
(command 1), so it is conservative and correct, but the plan does not state it. The plan also
does not state the operating characteristic:

- at c = 0.70 (family 0.884) the stop fires with probability 0.09;
- at c = 0.75 (family 0.80) it fires with probability 0.52.

**Remediation.** Add the boundary case to `dispersion_step` and to the design test. At c = 0.6387,
with rows perfectly correlated, require the stop rate to be at most 0.01, with a CP 99% upper
bound on at least 2,000 pilots. Print the stop rates at c = 0.70 and 0.75 beside the families, so
the reader sees that the stop is a conservative safety and not a guarantee of the 0.95 product.

### 3 (nit). State the pairing and the conventions of the pooled $q_i$

Step 4 averages $\psi_i^2$ over the 42 rows at replicate index $i$. Those rows come from the
calibration cells on separate seed streams. Pairing them by index is valid, because independent
cells give an iid $q_i$. State the pairing, and state $s$ with ddof 1 and $\mathrm{sd}(q)$ with
ddof 1, as `stop_rule` does, so the study's code has no choice left to make.

## Scratch

`/tmp/claude-0/x99review6`: `design_numbers.py` (plans `125bcaf2`), `chk6.py` (commands 1-2) and
`chk6b.py` (command 3).

## Remediation (plan rev 6.1)

All 3 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| 1 | adopted, with a guard added | 5.4 (sizing bullet, step 4), `design_numbers.tolerance_limits`, `stop_rule` | tolerance stated: five rows at $c \le 0.783$, three at $\le 0.835$, one at $\le 0.986$. Step 3 does not guard this case (it reads $r$ and coverage, not $c$), so a per-row stop is added: X5's per-row plug-in $\prod_j$ `se_row_pass`$(4400, \max(0.572, \hat c_j))$ with the coverage and joint halves, stop below 0.92. It catches three rows at 0.90 in 0.52 of pilots and one at 1.20 in 0.88; the combined false-stop at $c = 0.572$, rows perfectly correlated, is 0.0037 (upper bound 0.0067, 4,000 pilots) |
| 2 | adopted | 5.4 step 4, `dispersion_step` | boundary $c = 0.6387$ on 2,000 pilots: pooled stop 0 (upper bound 0.0023); at 0.70 and 0.75 the pooled stop fires 0.08 and 0.52, the combined rule 0.76 and 0.97; design-test requirements stated for both |
| 3 | adopted | 5.4 step 4, `stop_rule` docstring | rows paired by replicate index across independent cells; $s$ and $\mathrm{sd}(q)$ at ddof 1 |
