# STOP — the declared run may not start

**2 blockers · 1 major · 1 minor**

The original numerical examples pass. A further example exposes a shared error in the independent calculation and the library. The runner also permits overspending and duplicate execution after interruption.

## 1. Findings of the first reading

| Original finding | Verdict | Evidence |
|---|---|---|
| Blocker — runner limits | **Partly closed** | Correct defaults and thread settings. Enforcement and interruption problems remain. `run_shard.py:24–42,89–127` |
| Major 1 — original loading | **Partly closed** | Original counterexample passes. A different nonconstant restoration escapes verification. `msm_cumulative_bound.py:611–620` |
| Major 2 — prefix map | **Closed** | Independent range-weighted map agrees with the amended convention. `msm_cumulative_bound.py:649–656`, `plan.md:90` |
| Minor 1 — Mix | **Closed** | The .90 claim and 4.3-point loss appear beside the results. `pilot-result.md:23–26` |
| Minor 2 — predictive probability | **Closed** | The excluded conflict check and its risk are stated. `pilot-result.md:13` |

The retained judgement of control misses is explicit in `plan.md:281`. No finding.

### Original numerical examples

I executed the new `_verify` calculation with the three-row design from `pilot-reading.md:69–75`, a unit middle-row score and zero downstream omission.

```text
Original loading       7.50000024483512e-10
Calculated omission   -0.27272727290082655
Independent target    -0.27272727290082650
Absolute difference    5.55e-17
Allowed difference     2.83e-10
```

For the new prefix calculation, I rescaled a nearly centred feature, its fitted coefficient, Gram matrix and moment ranges together.

| Feature unit | Projected residual in common units | Clearing mask |
|---:|---:|---|
| 1 | .35, .15 | Identical |
| 10⁻⁶ | .35, .15 | Identical |
| 10⁶ | .35, .15 | Identical |

No finding on either original example.

## 2. The two-file diff

### Major — repair before the run

**The independent calculation can now agree with an incorrect zero omission.**

`msm_cumulative_bound.py:611–620` tests whether any *rounded change* survives before subtracting the original curve. The library uses the same shortcut at `_omission.py:369–374,412–413`.

`plan.md:109–113` requires restoration and subtraction for changing prefix mass. It expressly permits cancellation for constant mass. Clearing the change used in the error calculation does not establish that the restored score equals the stored curve.

A counterexample using the original design is

```python
import numpy as np

x = np.c_[np.ones(3), [-1., 7.5e-10, 1.]]
w = np.array([1. + 2e-9, 1., 1.])
a = x @ np.linalg.inv(x.T @ x / 3)
b = (w[:, None] * x) @ np.linalg.inv(
    x.T @ (w[:, None] * x) / 3
)
cut = 1e-9 * max(abs(a[:, 1]).max(), abs(b[:, 1]).max())
print(abs((b-a)[:, 1]).max(), cut)
print(a[1, 1], b[1, 1], b[1, 1]-a[1, 1])
```

```text
9.99999914e-10  1.50000000e-09
7.50000024e-10  1.74999994e-09  9.99999914e-10
```

Every change clears. The restored middle loading itself survives clearing.

With a unit middle-row score, I obtained the following from the actual new verification code and library omission function, isolating the downstream terms.

```text
Second calculation       0.0
Library                  (None, 0.0)
Required omission        9.99999914e-10
Allowed difference       1.00000010e-11
```

The discrepancy is approximately 100 times tolerance. The previous verification branch would have attempted restoration. The new branch suppresses it.

Keep the two decisions separate. Restore the score for nonconstant mass and subtract the unrounded curve. Apply the change-clearing convention to the error terms independently. Add this counterexample to the regression cases.

### Remaining diff checks

- **Prefix independence — no finding.** The inverse-Gram construction correctly includes both contributions of the off-diagonal moment. It reconstructs the map independently of the library's omission answer. `msm_cumulative_bound.py:641–656`, `blip.py:762–773`.
- **Numerical tolerances — no finding.** They remain `atol=1e-11`, `rtol=1e-9`. The two cutoff comparisons are additionally checked in ordinary Python. `msm_cumulative_bound.py:567–586`.
- **Law, size, seed, gate and threshold — no finding.** The specified diff contains only the verification changes and their unit cases. No production estimator or draw-generating code changed.
- **Pilot applicability — no finding on the replayed draw.** I replayed I8 5737 against both revisions. The bounded target was identical.

| Quantity | Both revisions |
|---|---:|
| Estimate | .12398647751507746 |
| Standard error | .015162923234073204 |
| R | .4409001469540601 |
| H | 14.71865997608331 |
| Status | Withheld |

The repair changes which disagreements are detected. It does not change the fitted pilot values. The replay supports continued use of the pilot but cannot establish verification success on every pilot draw.

## 3. Runner and brief

### Limits

| Requirement | Result |
|---|---|
| 20 CPU-hours per shard | Correct default |
| 160 CPU-hours overall | Eight individual allocations, no independent aggregate enforcement |
| 7 elapsed hours | Correct default |
| 12 GB across processes | Session RSS sampled in GiB |
| Failed draws | First recorded failure stops the wrapper |
| Five thread variables | All set to one |
| Tracking branch | Required by brief and declared guard |

Sources are `plan.md:288–289`, `run-brief.md:13–34,45–55`, `run_shard.py:24–42,76–99`, `rm18_shared.py:571–573,590–596`.

No finding on the numerical defaults or thread settings.

### Blocker 1 — resource enforcement and accounting

`run_shard.py:98–122` sleeps before measuring, writes the sampled totals, scans checkpoints and only then signals the process group.

Four busy workers can consume another 80 CPU-seconds in one ordinary 20-second polling interval. Checkpoint scanning and termination add further exposure. A sampled memory peak can also miss a shorter excursion.

I used a separate stand-in whose worker consumed .3 CPU-seconds, exited and was reaped by its parent.

```python
import os, time

if not os.fork():
    start = time.process_time()
    while time.process_time() - start < .3:
        pass
    os._exit(0)
os.wait()
time.sleep(3)
```

With the wrapper's smoke interval and a CPU limit of `.00001` hours:

```text
Limit              0.036 CPU-seconds
Recorded           0.290 CPU-seconds
Exit               3
```

This also demonstrates that the wrapper counts reaped worker CPU. `run_shard.py:39–41` reads process and accumulated child times correctly.

**Resume accounting is only as good as the last saved sample.** Earlier sampled CPU is added correctly at `run_shard.py:73–78,101–107`. CPU after the last sample can disappear on interruption. The ledger write is non-atomic. A restart from an hourly archive can lose substantially more accounting.

Use enforceable resource controls or conservative stopping margins, durable cumulative accounting and an explicit recovery rule for missing accounting before dispatch.

### Blocker 2 — an interrupted supervisor can leave a live shard

The child starts a new session at `run_shard.py:91–97`. There is no exclusive shard lock or supervisor-death cleanup. `run-brief.md:53` directs the operator to repeat the command after a shell interruption.

I started the stand-in, killed only its wrapper before the first reading, then repeated the identical command.

```python
p = subprocess.Popen(command)
first = runner(p)       # locate its child in process statistics
time.sleep(.5)
p.kill()
p.wait()
q = subprocess.Popen(command)
second = runner(q)
print(os.getsid(first) == first,
      os.getsid(second) == second,
      ledger.exists())
```

```text
first session still live True
second session           True
ledger                   False
```

Both sessions were subsequently terminated.

Each can fit the same missing draw and write the same checkpoint. Each accounts only for its own session. This defeats both the no-retry requirement in `plan.md:252` and the resource limits.

Require exclusive ownership lasting through the worker session, reliable cleanup on supervisor loss and reconciliation before restart.

### Mid-block stop and recovery

I used the actual shard entry point with `--smoke 1`, two workers and successively increased tiny wall-time limits. The property smoke uses phase 4, independently of declared phase 2 (`msm_cumulative_bound_properties.py:51–61`, `msm_cumulative_bound.py:50–51`).

```text
Stopped with one checkpoint
Exit 3

Identical command
stopped: a limit was reached before
Exit 3

Increased smoke allowance
reusing 1 checkpointed replicates
```

The saved checkpoint retained its inode and modification time.

- **Committed draws — no finding.** Each worker writes a temporary gzip file and atomically replaces the checkpoint. Existing checkpoints are loaded before fitting. `replication.py:452–467,645–650`.
- **Uncommitted work can repeat.** A kill between fitting and checkpoint replacement loses the result. Started but unfinished keys are counted and retried separately. `replication.py:470–483,550–558`.
- **An exhausted CPU or wall allowance cannot resume with the same command.** The wrapper returns 3 before starting. A recorded failure similarly returns 4. `run_shard.py:74–82`. This is appropriate for an exhausted budget, but the unconditional resume claim at `run_shard.py:3–8` is inaccurate.
- **Machine recovery is weaker.** Hourly archives cannot preserve draws or CPU consumption since the last archive. `run-brief.md:57`.

There is no block-level rollback of already committed declared property draws.

### First failed draw

The pinned plan resolves the apparent conflict. `plan.md:289` explicitly assigns the five-failure limit to the **pilot only**. The declared run stops at its first failure.

For a gated pair, stopping early is harmless to the eventual red verdict. A missing required key already prevents the stream passing (`msm_cumulative_bound_properties.py:191–219`).

Rare and primary draws carry no gate (`regenerate.py:26–27`). Their failure can interrupt an otherwise assessable run. The operational response must preserve the failure and distinguish an incomplete reading from a failed statistical gate. The wrapper cannot continue past that recorded failure without intervention.

No finding against the pinned failure-count rule. Detection remains periodic, so additional draws can finish before the stop.

## 4. Other repair finding

### Minor — make cutoff checks unconditional before merge

The new comparisons at `msm_cumulative_bound.py:585–586` use Python `assert`. The wrapper inherits `PYTHONOPTIMIZE` at `run_shard.py:93`.

I supplied a reconstructed reach of `.65` and a reported reach of `.65-1e-12`, with otherwise matching diagnostics.

```text
python       stopped
python -O    accepted
```

Numeric closeness still passes. The cutoff disagreement disappears under optimization. Use explicit `AssertionError` raises or reject optimized execution. The ordinary declared invocation does not itself request optimization.

## Verification limits

Both pinned revisions were verified. Both Git trees remained clean.

I did not run a suite, consume declared seeds, repeat the full pilot, independently verify the reported thousand-pair comparison, or measure a production-sized checkpoint scan. Extreme-unit checks used isolated calculations. The replay used available Python 3.12 dependencies with three additional packages installed inside the review virtual environment. Supervisor-loss testing used a stand-in.

## Commands and tools

One persistent Bash session through `exec_command` and `write_stdin`. The complete chronological shell transcript, including inline scripts, failed commands and repeated trials, is retained in `commands.txt` in the review workspace, with location and remote placeholders.

Complete command inventory, grouping repetitions:

- `bash --noprofile --norc -i`, `unset HISTFILE`, `stty -echo`, `mkdir -p`, `cd`, `export`, `echo`, `history`.
- The two supplied `git clone -q --filter=blob:none --no-checkout`, `git sparse-checkout set --no-cone` and pinned `git checkout -q` commands.
- `git diff 7d548cbff698c66a1a810fe8a63dae75b7a90093..11bdbb20e1e92084cbe8cecf28d4cbc15e6a906f`, `git rev-parse HEAD`, `git status --short`, `git ls-files`, `git show HEAD:tests/canonical/sharded_run.py`, `git show 7d548cbf:tests/studies/msm_cumulative_bound.py`, `git sparse-checkout add --no-cone`, `git sparse-checkout add`.
- `ls`, `cat`, `nl -ba`, `sed`, `sed -i`, `grep`, `find`, `head`, `tail`, `stat`, `which`, `df -h`, `wc -l`.
- `python -V`, `python -c`, `python -m venv --system-site-packages --without-pip`, `uv pip install --no-cache --python` with `--no-deps pyarrow narwhals cloudpickle`.
- `python check.py`, virtual-environment `python check.py`, `python cut.py`, `python -O cut.py`, virtual-environment `python -c` for both I8 replays.
- Virtual-environment `python run_shard.py 1/8` with `--smoke 1 --jobs 2 --limits` and elapsed-hour allowances `.001`, `.0027`, `.0046`, `.00694`, `.0094`, `.0106`; the stand-in with `--smoke 1 --limits 7 .00001 12`; virtual-environment `python orphan.py` for supervisor interruption and duplicate-session detection.

No push, suite, browser, app or connector was used.

## Note on the files

The transcript `commands.txt` that the report names was not kept. Scripts that the report does not print in full are not available.
