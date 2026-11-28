# X122 (a) answer key: `exact-event-times`

New page, so the claim ledger lists the page's own claims (no prior version). Page draw: n = 1,000,
seed 2026, `random_state=0`. Probe: `reviews/notebook-review/probes/exact-event-times/` (100 draws,
seeds 100 to 199).

## Q7

With deaths counted as dropouts, the offered plan's interval (0.2358 to 0.3522) has its lower end,
0.2358, at its own true value, 0.2357. Does that show the shortcut fit is broken, and why does the page still not use the
shortcut's number for the program? (Cells: `deaths-heading`, `deaths-as-dropouts`,
`deaths-reading`.) Answer: no. Over the page's 100 simulated samples that interval covered 96 times,
so the miss is consistent with chance; the estimate stays on target because its readmission model
is right, even though its follow-up model, which now absorbs deaths, is only approximate. The page
does not use it because it estimates readmission in a world where nobody dies (not offered 0.4991
against 0.4251; estimate 0.4669 against 0.4048), which no program can bring about, and it needs the
uncheckable assumption that removing death leaves each patient's readmission rate unchanged.

Rev 2 after the accuracy review: the first Q7 (why the shortcut is larger) was also answered by
`longitudinal-survival.ipynb` and by general competing-risks knowledge.

## Q1 to Q6

1. Whether offering navigation at discharge to every patient, rather than to none, changes the
   share of patients readmitted, and the share who die before a readmission, by months 1.5 and 3,
   had every patient stayed in follow-up, and the time free of both (`title`, `plan`).
2. Readmission by month 3 changes by -0.160 (-0.225 to -0.094), about 16 fewer per 100 patients;
   the data cannot tell whether death changes (-0.070 to 0.060); 0.407 months (0.249 to 0.565),
   about 12 days, more free of both events over three months; ratio 0.606, about two fifths lower
   risk. All had every patient stayed in follow-up (`title`, `estimate-reading`,
   `restricted-reading`, `interpret`).
3. Offered patients had higher risk scores, which raise readmission and lower death, so the simple
   readmission difference (-0.0387) is far too small and the death difference (-0.1084) too large;
   the simple shares also treat the 0.241 who left follow-up as having had neither event
   (`association-reading`).
4. The risk score holds every common cause of the offer and either event; leaving follow-up depends
   only on the offer and score; overlap of the offer and a chance of staying in follow-up; one
   well-defined offer; no interference. Overlap and staying in follow-up are checkable (partly, from
   fitted models); the rest need judgment (`identify-reading`, `assessment-reading`,
   `sensitivity-reading`).
5. The `make_exact_readmission` line (load own data), the column names and `causes=` in
   `TimeToEvent`, the arms and reference, `horizons=`, `restricted_horizons=`, the protocol
   (`StudyProtocol(...)`), and delete the lines marked simulation only in `data`, `association`,
   `estimate`, `restricted` and `deaths-as-dropouts` (`data`, `protocol`, `identify` comments).
6. Not: that the offer leaves death unchanged; that the band is validated; that the E-value of the
   limit is checked; that the subset failure shows the standard error is too small; that the
   death-free risk is the program's risk; that one simulated sample shows the method works
   (`estimate-reading`, `sensitivity-reading`, `refutation-reading`, `deaths-reading`, `interpret`).

## Claim ledger (new page)

| cell | claim | evidence |
| --- | --- | --- |
| title | readmission difference -0.160 (-0.225, -0.094); death -0.070 to 0.060; RMST 0.407 (0.249, 0.565); truths -0.213, -0.059, 0.556; each interval covers | `estimate`, `restricted` outputs; `exact_readmission_truth`; callback `_check_fit` |
| plan | competing risk definition (neither prevented); graph; score raises readmission, lowers death; exact times need no check days | `src/cleverly/datasets/exact_times.py` hazards; `docs/technical-reference/continuous-time-survival.md` |
| data-reading | event codes; truths are risks had all stayed in follow-up | `data` output; `exact_readmission_truth` docstring |
| association-reading | simple -0.0387 vs -0.2125, -0.1084 vs -0.0586; 0.241 left by month 3 | `association` output; callback `_check_association` |
| identify-reading | five conditions; which are checkable; neither-prevented risk needs no dependence condition | `identify` output; technical reference conditions |
| estimate-heading | TMLE nudges hazards using offer and follow-up models; about half the events by 1.5, three quarters by 3; Cox library choices; 10-fold cross-fitting; cut-off declared in advance | `src/cleverly/survival/engine.py`; support thresholds in `src/cleverly/survival/result.py`; recorded-event shares 0.495 by month 1.5 and 0.737 by month 3, against bands 0.40-0.85 (`MEASURED_EVENT_SHARE`) and 0.67-0.85 (`RESTRICTED_EVENT_SHARE`) |
| estimate-reading | rows supported; label meaning; no curve between times; band experimental; death interval holds 0 and -0.059 | `estimate` output; `BAND_SUPPORT` in `result.py`; callback |
| restricted-reading | 0.407 months about 12 days; RMTL -0.393; ratio 0.606 about two fifths; each interval covers | `restricted` output |
| assessment-reading | score equations passed; offer chance 0.023 to 0.971; staying at least 0.573; floor share 0.000; three checks unavailable | `assessment` output; callback `_check_assessment` |
| sensitivity-reading | E-value 2.69, limit 2.01 descriptive; assumes confounder does not affect censoring; simulated-confounder check runs on this fit | `sensitivity` output; `docs/user-guide/sensitivity.md` |
| plan | horizons at months 1.5 and 3; graph describes the simulation, the method allows leaving to depend on score and offer; risks at times declared before the fit | `identify` code; technical reference "What is refused" (`curve()` at other times) |
| data-reading | offered readmission and death truths equal by the mirror-image hazards and a symmetric score | `_rates` in `exact_times.py` |
| interpret | refuses more than two arms, clusters, weights (row added to the technical "What is refused" table from the `TimeToEvent` message); time-varying treatment points to `longitudinal-survival` | `src/cleverly/study.py` `TimeToEvent.__post_init__` refusal |
| refutation-reading | placebo -0.0028 passes; noise barely moves; subset fails, ratio 0.578; spread-too-small means interval too wide if anything; calibration study fails about one in eleven; probe mean SE 0.0338 vs SD 0.0327 | `refutation` output; refuter-calibration-continuous-survival page; probe `summary.log` |
| method-evidence | studies use other data, two events, 1,000 patients; band unstudied; bootstrap experimental, studies pending (X6 hook) | method-evidence pages; callback `_check_hook` |
| deaths-reading | shortcut larger; death-free truths 0.4991, 0.2357; offered miss, 96 of 100 cover; double robustness; independence of hazards uncheckable | `deaths-as-dropouts` output; probe `summary.log`; callback `_check_deaths` |

## Ledger notes after round 1

Accuracy findings A1 to A14 all adopted (A1 adds the clusters-and-weights row to the technical
"What is refused" table). N2: the probe summary's ratio SE/SD now compares log-scale SE with the
log estimates' SD (1.04). N3: the stale "all descriptive" refute docstring in
`ContinuousSurvivalResult` fixed. N1 (the refuter verdict scope does not read restricted horizons)
is a registry question outside this page; the reading now scopes the study "without a restricted
cut-off".

## Ledger notes after rounds 2 and 3

- Implementation review (12 findings, all adopted or answered): `Runtime(run_id=)` now reaches the
  continuous-time provenance; the provenance records the caller's seed (`None` when unseeded), as
  TMLE does; a cross-fitted witness checks the fold digest; the "just misses" reading and its
  assertion now read "sits at" with a 0.01 margin; the probe's coverage line is tied to its row; the
  noise-column reading and the event shares are pinned; a quadrature witness and a finiteness guard
  were added; both notebooks were re-executed from a clean commit. Kept: the default
  `restricted_horizons=(3.0,)` (a horizons call without it refuses with a clear message), and the
  data fingerprint without cause labels (as the point-treatment fingerprint). The refutation
  checkpoint key now includes the data fingerprint for continuous fits; no study reads those
  checkpoints.
- Persona round 2 (fresh reviewer): all seven answers correct; its blocking flags were fixed
  (competing-risk definition in plain words, diagram key, the equal truths explained, intercurrent
  events and versions glossed, the event-share rule stated, figure reading, overlap verdict).
- Persona round 3 (fresh reviewer): all seven answers correct, At a glance gave the answer, seven
  blocking flags. As the guide allows no fourth round, all seven were fixed in the final build
  instead of left open: the protocol keywords mapped to the printed lines; `support` and
  `nuisance_models` glossed; the overlap reading now says where the large weights are and gives a
  verdict; "lower left panel"; how to judge the E-value; what to report after the subset failure;
  the interval's model condition named and pointed to "Go deeper".
- Final accuracy check: A15 (which patients carry the large weights), A16 (the risks of this
  restricted fit are evidenced by the functionals and variance studies), M1 (the 67% to 85% cut-off
  rule), M2 (the floor acts on the product of the two chances), M3 (the censoring condition), M4 (the
  subset reference spread), M5 (lower left panel): all adopted. Main path 1,964 words.
- Retained: the title's "continuous-time survival TMLE" (every tutorial title names its method after
  the colon); the 100-sample probe cited but not shown (the probe is the page's review record, linked
  from the callback); the "Refutation" heading (the one stage name the tutorials keep).
