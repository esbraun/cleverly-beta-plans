# X42a revision review: `docs/examples/sequential-offers.ipynb`

Branch `claude/project-thread-eimhlw`, `git diff origin/main...HEAD`, 4 commits
(`32f94762`, `68fdfb57`, `3d9c7066`, `5683702a`). Governing documents:
`_x42/TUTORIAL-STANDARD.md`, `X42a-revision-plan.md`, and `docs/development/example-notebooks.md`
at `pr329`. This was a review only. The code repo is unchanged (`git status` is clean). The
mutations ran in a scratch copy.

Line numbers in `sequential-offers.ipynb` refer to the raw JSON file.

## Verdict

The page meets the standard in structure. It has the situation, a graph with an arrow table, the
question and estimand, the assumptions marked as design or judgment, a method-to-problem table,
the implementation, one comparison with a named mechanism, the failure mode, validation under its
own heading, the trust step, and an `interpret` cell. The four specific claims you asked about hold
(section 2). One reading makes a general claim that the committed probe contradicts. That is the
only blocking finding. The others are optional.

## 1. Checks run

| check | result |
| --- | --- |
| `scripts/execute_notebook.py docs/examples/sequential-offers.ipynb --check` | exit 0, "every cell reproduced its stored non-image output", 11 s wall |
| `pytest -k "sequential-offers or sequential_offers" tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py` | 9 passed (5 runtime: artifact, context, figure, semantics, narrated decimals; 4 links) |
| `pytest tests/unit/test_datasets_offers.py` | 36 passed |
| `python -m tests.prose --path docs/examples/sequential-offers.ipynb` | no findings. `tests/unit/test_documentation_prose.py`: 18 passed |
| `ruff check .`, `ruff format --check .` | clean. `reviews/` is excluded (`pyproject.toml:125`). Probe scripts have E501 under a direct run, which is not a gate |
| line-feed check | `False` (no CRLF) |
| `nox -s docs` | not run (shared-machine rule). The orchestrator should run it for the `text` fence and math |

## 2. The four claims you asked about

| claim | verdict | evidence |
| --- | --- | --- |
| blind g-computation equals the crude contrast exactly | **holds, exactly, by construction** | `longitudinal/baselines.py` fits node $t$ on `masks.following(t)`, which is `uncensored_through(t) & followed_through(t)` (`data.py:1862-1866`). With `DummyClassifier(prior)`, node 3 returns the mean of $Y$ among those who followed all 3 weeks and still consented after week 3. That is the notebook's `kept & followed` set. The `DummyRegressor` at nodes 2 and 1 then averages a constant, and $\psi = P_n \bar Q_1$ is that constant. Each contrast is therefore the crude follower difference. The stored table agrees, the callback asserts `atol=1e-12` (`sequential_offers.py:422`), and `summary.log` prints "largest gap from the crude contrast 0.00e+00" on all 100 draws for all 4 contrasts |
| LTMLE is robust to a wrong outcome model when the offer mechanism is declared and the consent model is correct | **holds** | The consent law is `expit(2.6 + 0.8 L_t + 0.3 W)` (`offers.py:190-195`). A main-terms logistic model on the history contains those terms, so it is correctly specified. The offers are exact. Theory: `longitudinal-tmle.md:899-907` (vdL and Gruber 2012, Thm 2; with the treatment declared and the censoring estimated, "the censoring factor must be consistent", and the interval is conservative). Exact-law witness: `test_known_node_mechanisms.py:106` (E10). Registered analogue: `..._censoring_estimated` (coverage 0.948, 0.9272 to 0.9644). Probe: blind LTMLE win-back bias -0.0060 (MC SE 0.0022), coverage 93/100. The page states the condition ("LTMLE adds that the consent model is correct"). It is stated without the small truncation caveat (O7) |
| the cap and positivity reading (Step 9) | **holds on this draw** | The offer products are at least $0.25^3 = 0.015625$. I recomputed the fit's own `result.fits["shipping"].cumulative_unbounded`. Exactly one follower falls below 0.01: customer 10186, fitted cumulative 0.00934, never engaged, tenure -2.977. The true-law recomputation in `_check_cap` picks the same customer. The positivity table (offers by design, minimum 0.25; consent empirical) is correct |
| the `offers.py` comment fix (`offers.py:52-60`) | **correct** | $0.01/0.25^3 = 0.64$. $0.64^{1/3} = 0.8618$, and logit 1.830 gives $t = (1.830-2.6)/0.3 = -2.566$. $\Phi(-2.566) = 0.0051$, which is "about 0.5%". The only other path that falls below 0.01 (two unengaged weeks and one engaged week of shipping) needs $t < -5.35$, with probability 4e-8. The stated case is the material one. One wording nit (O12) |

## 3. Findings

### Blocking

**B1. The crude-bias mechanism over-generalizes, and the committed probe contradicts it.**
`association-reading`, ipynb lines 460-462: "That lifts the reference group and lowers every crude
contrast against `none`." and "A policy that also favors engaged customers escapes the bias."

- "every" is contradicted by the next paragraph (shipping is exempt). The probe also contradicts it.
  The crude shipping contrast is below the truth on 53 of 100 draws, and the crude discount
  contrast on 66 of 100 (`summary.log`, "Crude follower contrasts").
- "escapes the bias" is a general property stated from one draw. The callback pins only "within
  0.01 on this draw" (`sequential_offers.py:203-208`). The crude shipping contrast is within 0.01
  of its truth on only 25 of 100 swept draws (computed from `sweep.csv`). Its mean bias is -0.0061
  (MC SE 0.0029). That is small, but it is not zero. It is the same size as the LTMLE's own
  shipping bias on those draws (-0.0059). The `pr329` rule says that a sentence that holds on fewer
  than 90% of the draws must say "on this draw" or quote the numbers.
- Concrete fix. Replace the two sentences with: "That lifts the reference group, and it lowers the
  crude contrast of each rule. In the review probe, the crude win-back contrast fell below the truth
  on 96 of 100 draws. Free shipping also favors engaged customers, at 0.355 against 0.251 in week 1.
  Its followers are as engaged as those of `none`, so its mean crude bias over the same draws was
  -0.0061." Add `-0.0061` to `UNPRINTED_DECIMALS`. In `_check_probe_logs`, assert
  `"bias -0.0061 (MC SE 0.0029)"` on the `crude  shipping` line and `"below the truth on 96 of 100"`
  on the `win_back_ship` line. Then the reading quotes a number that the log holds.

### Optional

| # | where | finding | fix |
| --- | --- | --- | --- |
| O1 | `blind-outcome-heading`, ipynb 819 | "The main-terms regressions of Step 6 omit two terms of the law: the fatigue term and the engagement-tenure interaction." The interaction is $L_4 \times W$, and $L_4$ is not recorded. No regression on the history can include it. Each true node regression is a mixture over the later engagement, not a logistic model with two terms more. The sentence implies that two added terms would make the models correct | "The main-terms regressions of Step 6 are wrong. They omit the fatigue interaction of the offer and the engagement. The true regression also averages over the unrecorded week-4 engagement, which interacts with tenure." This also says that Step 6 is already a wrong-outcome-model fit that relies on the consent model |
| O2 | `blind-outcome-reading`, ipynb 922 | "The estimates sit nearer to the truth than the g-computation estimates for discount, win-back, and win-back then ship." For win-back this holds on 82 of 100 swept draws, which is below the `pr329` 90% line | Prefix the sentence with "On this draw," |
| O3 | `blind-outcome-heading` evidence row; `trust` table, ipynb 1338-1347 | The Step 7 evidence cites the registered SMART cell and the probe. It omits the exact-law witness E10, `tests/unit/test_known_node_mechanisms.py:106` (a wrong outcome regression with every factor known returns the truth), and the theory at `longitudinal-tmle.md:899-907`. Those are the strongest evidence for the mechanism. The trust sentence "The exact-law tests give the three-level declared composition for IPW and g-computation at two nodes" says nothing about the LTMLE | Add E10 and the `#known-node-mechanisms` paragraph to the evidence row, and add one trust sentence: "`test_known_node_mechanisms.py` (E10) shows on an exact SMART law that LTMLE with every factor known returns the truth under a wrong outcome regression." |
| O4 | `trust` table, ipynb 1338 | The control row cites `hajek_x_contrast__main_terms` (Hajek IPW). The page runs no IPW. Its comparison is g-computation. The study has the matching cell `ice_x_contrast__main_terms` (bias 0.1075 to 0.1111, coverage 0.5952 to 0.6221; `method-evidence/sequential-baselines.md:233`). The D2 row also quotes Hajek IPW numbers that the page does not use | Cite the ICE control cell, and drop the Hajek halves of the D2 and control rows. Update `UNPRINTED_DECIMALS` and `_check_registered_cells` to match |
| O5 | `trust`, ipynb 1325 | "Two sources cover the nearest constructions" lists two sources. The cell table then cites a third, the `sequential-baselines` study | Write "Three sources", and add the `sequential-baselines` study row to the source table |
| O6 | `deployment-reading`, ipynb 1231 | "The check is informative because the pilot does not use the logs. If the exchangeability or the consent assumption failed, the fit could move away from the pilot." Both draws come from one synthetic law in which every assumption holds by construction. On this page the check can test only the estimator, not an assumption. The standard says never to imply that a code run validates an assumption | "On applied data, a failed exchangeability or consent assumption could move the fit away from a pilot. Here both draws come from one law in which the assumptions hold, so the check tests the estimator only." |
| O7 | `plan` estimator table, ipynb 145-149 | "LTMLE ... consistent when every outcome regression is correct, or the consent model is correct". With fixed `g_bounds=(0.01, 1)` and about 0.5% of customers below the cap tenure (`offers.py` comment), the shipping estimate targets the truncated parameter. The bias is negligible (one capped weight), but the condition is unstated | Add "up to the truncation that Step 9 reads" to the LTMLE row |
| O8 | `plan` assumption table, ipynb 124 | Offer exchangeability is "given tenure, earlier engagement, and earlier offers". The confounder of $A_t$ is $L_t$, the engagement of the same week. "Earlier" can read as "before week $t$" | "given tenure, the engagement of that week and of earlier weeks, and the earlier offers" |
| O9 | `failure-mode-reading`, ipynb 1019 | "This draw cannot separate the three better policies." The page prints only two of the three pairs. The third pair, win-back then ship minus shipping, has estimate 0.025 and interval (-0.020, 0.071) (I computed it). It contains zero, but no output prints it | "This draw separates neither pair." Or add the third pair to `pairs` |
| O10 | `association-heading`, ipynb 346 | "This crude contrast conditions on nothing" contradicts the sentence before it, which keeps only the customers who consented through week 3 | "This crude contrast adjusts for no covariate" |
| O11 | `association-reading` 463-465, `blind-outcome-reading` 926-928 | The commit message says the repeated-draw numbers moved "into one probe table in the trust step". Step 3 and Step 7 still repeat 0.0314, 0.0019, -0.0060, and 93/100. The Step 7 evidence row says "the trust step gives its numbers" | Keep one sentence in each reading that points to the trust table ("The trust step gives the bias over 100 draws"), or keep the numbers and delete "the trust step gives its numbers". With B1, Step 3 keeps one probe number |
| O12 | `src/cleverly/datasets/offers.py:56` | "consent probabilities ... which fall with tenure" can read as "decrease as tenure increases". The coefficient is +0.3 | "which rise with tenure, so that product falls for a low tenure" |
| O13 | `tests/unit/tutorial_semantics/sequential_offers.py:574-615` | `_check_cap` recomputes the capped customer from the true law. The truncation that the reading describes uses the fitted consent model. The two agree on this draw (customer 10186), but a change to the consent learner could separate them | Also assert `np.flatnonzero(result.fits["shipping"].steps[-1].trained_on & (result.fits["shipping"].cumulative_unbounded[:, -1] < 0.01))` equals the index of the true-law customer, and that this customer was never engaged |
| O14 | callback, prose binding | See section 4. Integers in the prose, and a listed decimal moved to another sentence, do not fail any test | Add `_check_prose_phrases()`: read the `trust`, `association-reading`, `blind-outcome-reading` and `interpret` sources from the notebook JSON, and assert label-plus-value phrases built from the parsed logs, such as `"95, 95, 92, and 94 of 100 draws"`, `"below the truth on 96 of 100"`, `"covered the truth on 93 of 100"`, `"8 and 26 of 100"`, `"bias of the LTMLE win-back contrast, 100 draws \| -0.0065"`. Also assert the study sizes "n = 2,000, 1,000 draws" against `manifest.json` or `properties.csv` (`n`, `replicates`) |
| O15 | callback `:715` | `assert f"{-0.0016 - -0.0065:.4f}" == "0.0049"` is a tautology on literals. It holds only because the two literals are asserted against the logs elsewhere | Parse both biases from the two log lines, and assert that their difference rounds to 0.0049 |
| O16 | `docs/roadmap.md:598-613` (X42) | X42 still asks the tutorial to "Explain when TMLE, `SDR`, g-computation, or IPW is appropriate" and to "Keep the stagewise support and truncation diagnostics, and label a truncation curve". The page now names no SDR, runs no IPW, and has no truncation curve. Plan section 7 lists "Eric confirms the cut". The branch does not record that confirmation | Owner decision before merge. Either reword X42 (for example, "contrast LTMLE with g-computation under a wrong outcome model; state when IPW and SDR apply") or restore the material. Do not leave the roadmap and the page in conflict |

## 4. Callback coverage (`pr329` rule) and mutations

Every key in `UNPRINTED_DECIMALS` has an assertion against its committed source:

- the probe numbers (0.972, 1.049, -0.0065, 0.0019, -0.0016, 0.0010, -0.0029, -0.0009, 0.960,
  0.955, 0.945, ±0.0314, -0.0060, 0.0022, 1.059) against `summary.log` and
  `bias_check_summary.log`;
- the study numbers (0.9480, 0.9804, 0.948, 0.9272, 0.9644, 0.9974, 0.9500, 0.9590, 0.9957,
  1.0054, 0.1306, 0.1344, 0.5072, 0.5348) against `summary.csv` and `properties.csv` of the two
  canonical studies;
- 0.0049 through literals (O15), and 0.0156 recomputed from the law.

The rule is met. The printed numbers are pinned in `check()` to three or four decimals, and
`--check` reproduces every output.

Mutations ran in a scratch copy (`.../scratchpad/mut`). Each file was restored and confirmed with
`cmp`.

| mutation | result |
| --- | --- |
| `summary.log`: crude win-back bias -0.0314 to -0.0315 | **fails** (`_check_probe_logs`) |
| `summary.log`: blind LTMLE win-back coverage 93 to 94 | **fails** |
| `known_node_mechanisms/properties.csv`: `coverage_ci_lower` 0.92718 to 0.92818 | **fails** (`_check_registered_cells`) |
| prose: Step 3 "0.0314" to "0.0315" | **fails** (narration test: not printed, not listed) |
| prose: "SE ratio 0.9804" to "0.9974" | **fails** (stale `UNPRINTED_DECIMALS` key) |
| prose: trust "below the truth on 96 of 100" to "95" | passes (integer not bound) |
| prose: trust coverage "95, 95, 92, and 94" to "95, 95, 93, and 94" | passes (integer not bound) |
| prose: "covered at 0.960, 0.955, ..." swapped to "0.955, 0.960, ..." | passes (listed decimals in the wrong order) |
| prose: Step 7 "LTMLE bias was -0.0060" to "-0.0065" (another listed decimal; -0.0060 stays in the trust table) | passes |
| prose: "0.646 against 0.562" swapped | passes (both are printed) |

A wrong decimal fails when it is not printed and not listed. A wrong count, or a correct value
attached to the wrong quantity, does not fail. That is outside the letter of the `pr329` rule. O14
closes the gap for the numbers that carry the conclusions.

## 5. Cross-page wording

| page | wording | matches the notebook |
| --- | --- | --- |
| `docs/user-guide/longitudinal.md:677-678` | "fits g-computation and `LTMLE` with the same misspecified outcome model on one campaign" | yes. The preceding sentence ("With the same outcome learner, the g-computation estimate equals the untargeted first step of `LTMLE`") fits Step 7. The guide's `adaptive_baseline_plugin` paragraph (point estimate only with a non-`GLM` learner) matches the page's "G-computation reports a point estimate only with these learners" |
| `docs/technical-reference/sequential-baselines.md:19-20` | "fits g-computation and `LTMLE` with the same misspecified outcome model on a three-level offer campaign" | yes. Optional: add "and shows that the g-computation estimate is then the crude follower contrast", which is the page's lesson |
| `docs/examples/index.md:102`, `longitudinal-tmle.md:938`, `longitudinal.md:131`, `api/datasets.md:17` | question, failure mode, three-level declared offer, long panel | yes, still accurate |
| `docs/roadmap.md` X42 | SDR, IPW, truncation curve | **no** (O16) |

## 6. Standard conformance, by section

| standard item | status |
| --- | --- |
| situation, observed against counterfactual | met (`title` table) |
| non-decorative graph, arrow table, roles, encoded and open assumptions | met. Every arrow has a law source, and the callback ties each one to a nonzero `_LAW` witness. No competing event is stated |
| question, then estimand, then why simpler estimands fail, then assumptions marked by kind | met (`plan`). O8 is a wording issue |
| method features tied to problem features | met. In-sample fitting is justified |
| comparisons: same estimand confirmed, mechanism named before the output, evidence, single-draw caution | met for Step 7 and Step 8. B1 and O2 are the single-draw lapses |
| implementation separate from validation | met (`validation-heading`). O11 is a residue |
| interpretation | met (`interpret`): estimate, interval, population, intervention, supported, unresolved, unverified, unsupported |
| ASD-STE100 | prose tool clean. Three table cells exceed 25 words (`blind-outcome-heading` mechanism row; `trust` layer row). Minor |
| scope control | good. SDR, IPW fits, and the truncation curve are cut. The IPW row in the `plan` estimator table is kept as an explanation. That is defensible, but see O16 |
