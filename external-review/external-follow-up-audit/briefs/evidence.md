# F continuation and optional examples

Use the sole coordinator, GCP only via the private budget launcher. Pin the audited
source at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e and a clean pushed audit commit.
Run `bash briefs/short.sh evidence "$sha"` once in the audit directory. Preserve
all earlier results. The F checks should take under 20 minutes including setup. No new study
draws, registered study reruns, calibration judgments or estimator modifications.

1. Run [eight law and control checks](../probes/F/evidence_laws.py). Independent
   deterministic quadrature and finite sums should agree with committed truths
   up to integration error and recorded rounding. Compare the two integration
   orders. Record every discrepancy. Inspect each actual and replacement control.
2. Run [the fixed-record verdict checks](../probes/F/evidence_replay.py) on the
   held competing-risk study with its declared resampling seed, only at t = 4.
   Original, −.0028 and −.010 shifts correspond to opposite half-sized changes
   to arm incidences. Contrast identity and interval lengths stay fixed.
   Expect an unaltered pass and rejection of the large shift. Read every gate
   for the small shift. A passing perturbed sample does not imply a wrong
   population sign. Interpret relative to the documented standardized margin.
   The reported MCSE is from the original 1,600 draws. No fresh coverage test.

Keep each subprocess within its watchdog and leave 3 GiB available. Keep the
session active and poll in the foreground. Never end mid-run. Verify private
snapshots with SHA-256, file paths, pin, versions, control status and exits.
Push each checkpoint to external/follow-up-audit-2026-12-19. Preserve partials,
check live state and inspect all snapshots before any recovery. Resume unstarted
work only. Confirm clean source, worker and disk removal after backup.

## A-2 optional example checks

After the evidence probes the same worker creates separate Python 3.13 environments
using the wave's source and wheel recipes, plus the CPU torch wheels used in
the library's CI. Run [supplement.py](../probes/A/supplement.py) once in each,
allowing 900 seconds per environment. Only the three unexecuted torch fences
from page 13 are included. Page 47's display cell gets a separate diagnostic
comparing the original display with all columns visible and a deliberately
changed value. Keep the original transcripts unchanged. Require three explicit
completion records, install paths, and a detected mutation before interpreting
the supplemental result. Check for text differences in both display modes.

Reserve two hours including package setup, the F checks, [two hospital calls](B1-2.md) and snapshot transfer.
This is a set of short deterministic checks. No statistical or timing study.

On interruption reconcile both the private snapshots and every existing file.
On a fresh assignment pass only unstarted part names as the third argument
to short.sh, a single comma-separated list drawn from laws, verdicts, resolve, options, bootstrap-review,
primary-data, rpilot, rsmoke, rwrap, optional-source, optional-wheel, hospital-ate and hospital-rr. Use an otherwise
clean checkout with the same probe versions. If the environment record already
exists use the unique attempt tag as the fourth argument. Verify the new
environment against the initial record. Preserve all earlier checkpoints.

## R fixed-input checks

After F and before the new optional environments, run the [first historical
replay batch](../probes/R/primary_data.py) once with the pinned source
interpreter, no arguments and a 600 second outer timeout. Seeded examples
for X146, X147 and X149 include changed columns, training labels and cluster
assignments. These are fixed input checks. Inspect each expected and observed
line, including any exceptions caught inside a section. An exit of zero alone
does not establish a historical fix. Use the same preservation and stop rules.

## X151 pilot only

Independent review released the excluded smoke and timing pilot in
[R-primary-sampling](R-primary-sampling.md) at c2a06779055. Run it after
primary-data, before A-2, on clean output only. Seven single-threaded
processes, 54 total attempted fits across 18 cells. Save all compressed
pilot chunks and inspect every draw including ATT label counts and failed
or withheld intervals. Summarize only after zero exit and 18 files.
The pilot is ineligible for any sampling judgment. No main or confirmation
run is authorized. Use the same snapshot and recovery rules. Preserve even
failed outputs and do not restart a partially executed pilot.

After the separate pilot, run the [synthetic implementation checks](../probes/R/primary_smoke.py)
on the [revised driver](R-primary-main.md) with the assignment SHA. No draws or fits.
Require all five PASS records, including wrong-checkpoint rejection, appropriate
coverage denominators and exact confirmation triggers. No main runs in this wave.

## D support evidence reconciliation

After F use [resolve_cells.py](../probes/D/resolve_cells.py) once on the pinned
source tree and original support inventory. Read only study declarations,
manifests and tables. Check all 459 row IDs against 157 study slugs and the
individual case declarations. Keep all mismatches for investigation. A
candidate match by name does not establish calibration. Preserve both the
transcript and tables. No fitting or new sampling is permitted in this part.

Then run [the fixed option checks](D-2.md) on the same pin. For both D
commands this supervisor routes stdout to runs/evidence/{resolve,options}.jsonl
as plain text and saves stderr, status and time separately. Reserve runs/D-2
for the four generated tables. Inspect every warning and exception.

Also run [the independent review](../reviews/D-bootstrap.py) as bootstrap-review
with the pinned library root on PYTHONPATH. One sample on the study law, seeded
18633 and 18634. Compare status and printed warnings for three and 200 refits
and check the three-draw interpolation. No inference about empirical coverage.

## R supervisor check

Run [R-smoke.sh](R-smoke.sh) with the same Python as the driver. The temporary
fixture uses a dummy driver and imitation uploader with no GCP credentials or
network calls. Seven PASS lines should cover preflight, successful delivery,
timeouts, recovery, signals and retention of checksummed backups during an
outage. Preserve the output and hold main pending review even if they all pass.
