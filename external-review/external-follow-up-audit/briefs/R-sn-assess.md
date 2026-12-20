# X165 fixed assessment interface check

**Hold for the coordinator.** This is a new, deterministic public-interface
probe of the [assessment prompt](../reviews/X165-refute.md#separate-assessment-prompt).
It uses no X165 draw, seed, coverage calculation, registered fixture or
study runner. Its sole question is what a user following the support
reason can inspect. The [script](../reviews/X165-assess.py) performs three
small public fits once each. No refits, bootstrap, repeated splits or
simultaneous intervals. It accesses no historical or prospective study data.

## Frozen inputs and controls

Use the unmodified library at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Use the same fixed frame of 2,000 rows three times. Every binary history
(W,A1,L2,A2) occurs 125 times. Within each history the noise is −.25 and
+.25 in 62 pairs and zero once. Y = 1 + W + A1 + L2 + .5 A2 + noise.
This is an enumerated balanced example. The A1 effect modifier in the
second blip has true slope zero. The empirical own-treatment means are
.5, the A1 A2 mean given W is .25, and both outcome means given history
are additive. No sparse cells or nonlinear nuisance means are needed to
trigger this interface question. No inference on the coefficients.

Use five outer folds with seed 165404 and static plans a=1 and n=0,
reference n. Treatment learner is a binomial GLM. Compare three routes.

1. **SNMM with Gaussian GLM.** Read the support reason, row, label and
   issuance for `blip[A2:1:A1]`. Read default `result.assess()` before
   any direct diagnostic call. Record validation status, retained reports,
   omissions, details, alternatives and next steps. Compare both support
   and nuisance-model items with the direct diagnostic methods. Inspect
   all four fields in the redirect. For each node also compute the Brier
   loss from the stored out-of-fold class probabilities and observed
   treatment. The intercept identification ratio should equal four times
   this loss since the marginal variance is .25. The diagnostic supplies
   real treatment checks even if its learner record is empty.
2. **SNMM with the same outcome GLM inside Super Learner.** Keep the
   data, treatment learner, features and outer split fixed. Use one
   Gaussian candidate, three inner folds and seed 41. The sole candidate
   gets weight one. Require identical outer assignments and ten finite
   positive inner risks (two outcome regressions × five outer folds).
   This checks that learner records can be populated. It separates
   absence of the default assessment report from absence of learner
   metadata. Inspect whether the same redirection remains. A stored
   candidate risk measures inner prediction loss only.
3. **LTMLE on the same panel with direct GLMs.** Use Gaussian GLMs for
   outcome and pseudo-outcome, bounds [0,6] covering all possible Y.
   Require the default assessment to retain a nuisance report with finite
   positive out-of-fold log loss on both treatment nodes and MSE on the
   last outcome regression. Check the same readings via the direct
   nuisance diagnostic. This tests that the retrieval path works with
   GLMs. Allow diagnostic findings. The control concerns availability
   only. LTMLE uses different regressions and does not validate SNMM.

## Decision and scope

Stop on any exception or failed control. On successful execution inspect
all emitted warnings and each route's observations. Status zero alone
does not establish a mismatch. A candidate S3 wording issue requires the
GLM SNMM interval to be issued and supported on `G42.two_nodes`, its reason
to direct the user to `result.assess()` to check learner rates, both
assessment and direct nuisance access to redirect without a held-out
report, and the alternative to offer no outcome-fit information for
this GLM. Check `inner_count=0` and `n_constant_fits=0`. The wrapped
control should keep the redirect while providing inner risks. If the
prompt already makes the limitation clear or an applicable outcome report
is available, drop the corresponding claim. A control failure or an
unexpected difference between direct and default access requires separate
inspection before drawing conclusions. No estimate or interval comparison,
coverage test, learner ranking, new numerical alarm or automatic severity.

The relevant promise is the last sentence of `src/cleverly/_support.py:1550–1555`
and `docs/technical-reference/nuisance-learners.md:653–658`.
`docs/technical-reference/structural-dynamic-effects.md:562–570`
documents the intentional redirect and `src/cleverly/assessment.py:680–716`
declares it. `src/cleverly/longitudinal/structural.py:955–982,1855–1867`
describes and fills the fit-specific diagnostics. A clear omission is
not a false verdict. No single assessment certifies an asymptotic rate.
The possible issue is the generic direction to a check that cannot
provide the suggested outcome-model information. The limited alternative
and its useful treatment diagnostics must be reported alongside it.

## Dispatch

Freeze the script, this brief and the following arm before `long-*` in
`briefs/short.sh` at the coordinator's full plans SHA REV.

```bash
long-sn-assess)
    mkdir runs/R-sn-assess
    one long-sn-assess runs/R-sn-assess/assess 180 reviews/X165-assess.py
    test "$(cat runs/R-sn-assess/assess.status)" = 0
    test ! -s runs/R-sn-assess/assess.stderr ;;
```

On one new private GCP 8-vCPU 32-GiB VM under the coordinator ledger,
reserve one hour for setup, execution, uploads and cleanup. Use the
locked Python 3.13 dev and study environment, src only, native pools one,
one process, 180 s cap and 3 GiB free-memory stop floor. From the audit
directory in the clean detached plans checkout run only

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-sn-assess "$REV"
```

Keep the session active with foreground polling until shutdown. Verify
both checksum-backed archives, environment and `long-sn-assess`, including
`runs/wave-long-sn-assess.txt` and
`runs/R-sn-assess/assess.{jsonl,status,stderr,time}`. Require wrapper and
probe status zero, empty stderr, terminal `complete` with all controls
true, `finished long-sn-assess`, no surviving processes and verified
backups before cleanup. The coordinator preserves and pushes all records
including partial or held outputs as received. On interruption reconcile
the worker, ledger and archives first. No automatic retry, alternative
inputs, library changes or rerun to alter a result.
