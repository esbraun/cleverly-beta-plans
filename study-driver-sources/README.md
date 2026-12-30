# Sources for tools/study_run.py

The Windows operator scripts that ran two studies on Google VMs in 2026-12, for whoever builds the
one reusable driver. This branch is input only: never merge it, and delete it when the tool is on
main. Nothing here ran in exactly this form: local paths and private names became the variables
below, and the two `state.example.json` files are made up.

| folder | study | ran |
| --- | --- | --- |
| `x313/` | `few_cluster_point_estimands` (`rows/X313/rerun-fcpe/brief.md`) | 15 VMs of up to 12 hours, 2 restores after the time limit |
| `x310/` | `BlipProjection` second look (`rows/X310/runner-brief-6.md`) | 15 shards of about 7.3 hours |

X313's `ops.ps1` is X310's copy, which has the same functions. The other X313 scripts were rebuilt from the session log after the originals were deleted. The rebuilt
`fdrive.ps1` matches a listing of the original's state-handling lines; the rest is not compared.
Its VM side also uses the `g_*.sh` scripts in `rows/X313/rerun-fcpe/scripts/`.

## Which script does what

| job | x313 | x310 |
| --- | --- | --- |
| queue, launch, watch, restore, push, delete | `fdrive.ps1` | `drive.ps1`, `start.ps1` |
| ssh and scp helpers | `ops.ps1` | `ops.ps1` |
| on the VM: set-up, run, snapshots | `f.sh` and the `g_*.sh` scripts | `go.sh`, `vmrun.sh`, `runloop.sh` |
| status text the driver parses | `f.sh status` | `check.sh` |
| download, verify, push results | `fpush.sh` (hourly) | `finish.sh` (at the end) |
| resume smoke test | `smoke.ps1` | none |

Variables: `PLANS_CLONE` (the lean plans clone), `OPS` (the folder of these scripts), `GIT_BASH`
(Git Bash), `PRIVATE_NAMES` (a regular expression of names that must never be pushed),
`OTHER_RUN_STATE` (state file of a run that
goes first), `TRAILER` (the commit's co-author line). Account settings stay in the private file
that `tools/study_vm.py` reads.

## What the two runs taught

- The three-machine limit covers every agent. Look for a free slot right before each launch, and
  wait when another run took it. The driver starts two VMs, and a third only when the slot stays free.
- A label that was launched once is refused for good, so a retry needs a new label (`-r1`, ...).
- A VM deletes itself at its hour limit. Take a snapshot about 20 minutes before, then restore on a
  new VM. Tell the time limit from a preemption: only a preemption counts towards "report before a
  third try".
- A VM that finished while nobody watched is gone, but its final snapshot is in the bucket. Push
  from there before you call it reclaimed.
- Delete a VM only after its results are pushed and the remote tip equals the local commit.
- Refuse to push when a file holds a home path, a bucket address or a private name. Use a neutral
  home folder on the VM (`/srv/study`), so that no login name gets into a file.
- The launcher counts reserved hours, so a study that may outrun its reservation needs some of the
  budget kept free (`fdrive.ps1` keeps 3.5 VM-hours for each running VM).
- The session's background commands stop after two hours, so both drivers exit earlier and resume
  from `state.json`. A driver that runs outside the session would need far fewer wakes.
- Push large results from a throwaway partial clone, as `finish.sh` does, not from the lean clone.
- X310 pins one worker to each CPU (`runloop.sh`). That was its own row's decision, not a default.

## What differs per study, and belongs in a run file

Branch and commit, install extras and version check, input files with checksums, the command with its
shard arguments, the output folder and what counts as finished or as an error, expected file counts,
files allowed in a snapshot, hours per VM, label, results branch and folder.
