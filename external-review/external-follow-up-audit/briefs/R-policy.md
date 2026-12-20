# R fixed-input checks for X158 through X162

Audit `cleverly-tmle` at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The
[ledger](../R-policy.md) lists nine short probes covering ten historical findings,
their controls and exclusions. No simulation, timing ladder, calibration run, registered
study, test suite or library change. The multiplier draws inside a dose-response fit
use the original estimator settings.

## Assignment

One clean GCP audit worker, two hours including setup, one cell at a time. The
coordinator supplies the full approved plans SHA as `REV`. Start in
`external-review/external-follow-up-audit` of that detached checkout.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh policy-all "$REV" medreview,medscope,imports,dosemsm,floor,ep,schedule,collision,withheld,frozen,derived,positivity
```

The common supervisor supplies Linux, Python 3.13, the locked editable dev
environment including NumPy, pandas, SciPy and scikit-learn, GNU time and timeout,
setsid, /proc and private uploads. Thread caps are one. No additional packages.
The worker needs authenticated read access to both origins and the private artifact
store. Keep the plans checkout available for partial fetches. Source acquisition is
in [policy.sh](../probes/R/policy.sh). It fetches three older **plans** trees by SHA,
reads retained X158 and harness blobs from the assigned plans revision, and reads two
sampler files with `git show` at the **library** pin. Only selected sampler lines run.
Do not check out an earlier library or expand the sparse checkout. The driver
[policy.py](../probes/R/policy.py) checks the full Git blob ID before using each file.
A missing or changed blob blocks that case. Never substitute a file or run a whole
directory.

```bash
# Example acquisition inside the dispatcher, with archive=$HOME/policy
sha=42bd97e279ee541610e2651f2a07c89757e949d7
timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
timeout -k 5 60 git show "$sha:rows/X159/probes/p04_ep_labels.py" > "$archive/p04_ep_labels.py"
# Each probe runs through one with this Python command
"$py" -u -B -I probes/R/policy.py "$task" "$archive" "$REV"
```

| task | seconds cap | rows | required observations |
| --- | ---: | ---: | --- |
| dosemsm | 720 | 2,000 | Eight link, strata and cross-fit combinations with support records or refusals |
| floor | 540 | 1,500 | Five floors, two kernels, interior default and two variants |
| ep | 300 | 2,000 | Six historical statuses and a fractional-outcome comparison |
| schedule | 300 | 1,500 | Five original size rules, two single-size deviations |
| collision | 180 | 1,500 | Two duplicate names refused and a seven-term control |
| withheld | 600 | 600 | Four harness fits and one prose reconstruction, with frame and summary read separately |
| frozen | 420 | 1,000 | Original fit, eight replays, one changed value and one mutation |
| derived | 420 | 2,000 | Four fits, historical labels, six matched composition comparisons and reversed ratio |
| positivity | 420 | 2,000 | Two slopes each for point, interventional and incremental fits |

Total cell ceilings are 3,900 s. Expect seconds to a few minutes per cell, with no
current pilot timing. The dispatcher checks the shell clock before retrieval and
launch, reserving at least 180 s beyond each cap before 6,750 s. Stop before lease
expiry. Do not stretch the timeout. The supervisor checks 3 GiB available memory
before and during each cell at 0.25 s intervals and kills the group below that floor.

## Checkpoints

Save the environment record and each `policy-<task>` snapshot as it completes.
`one` captures `runs/R-policy/<task>.{jsonl,status,stderr,time}`. Stdout is text
despite the suffix. Verify the trailing `finished <task>`, all expected records and
stderr even with exit 0. Historical scripts catch some exceptions. Preserve refused
and partial cases, including status 77 for memory and 124 or 137 for timeout or
kill. Dispatcher exit 75 means previous output or insufficient time. Missing cases
and failed controls stay inconclusive.

Keep the session active with foreground polling every few minutes. On restart,
check the worker and inventory verified uploads and partial files with the coordinator.
Resume only unstarted IDs on a fresh worker under a new job suffix, for example
`policy-rest1`, with the same REV and a comma list of those IDs. Never repeat a
finished or interrupted case to change a result, change settings, or make Git writes.
The coordinator verifies and pushes checkpoints, handles cleanup and interprets results.

## Independent checks added before first dispatch

The three extra tasks use the same snapshot convention and recovery rules.
Case caps now total 4,680 s.

* medreview (300 s) uses [the independent witness](../reviews/R-mediation.py)
  on synthetic binary inputs, seed 819. Compare native, result and generic
  ratio inference. Inspect effect scales, reversed ratios and refused requests.
* medscope (420 s) uses [the separate law check](../probes/R/mediation_scope.py)
  with the pinned sampler and learners only, Git blob checked in dispatch.
  One S0 draw and one S draw, seed 440062, n=2,000 each. No registered
  commands, reference outputs, calibration, bias or repeated sampling. S0
  lacks measured ratio rows. S carries them. Compare the two S0 fits including
  their intervals, reverse the effect order to challenge the comparison and
  check experimental odds ratios.
* imports (60 s) runs [the inference lookup](../probes/A/contrast_path.py).
  Verify each fully qualified name and the positive and absent controls.
  Read status text as source evidence only unless a public consumer displays it.
