# X314 frozen input access

[Finding 1](independent-plan-review-2.md) allows examining existing inputs without
a launch. At `11b74042d4ff` the pilot files hold seeds and summaries. There are no
stored frames or fitted trajectories. Recreating the samples calls the simulation
generator, and the full acceptance comparison requires thousands of fits.
This row must use the shared GCP launcher for simulations and expensive work.
It refuses a held row. No local regeneration or alternative launcher.

## Request to the independent reviewer

Please supply existing per-step traces of the original S inputs 7, 35 and 44
if available, or stage clearance for a restricted diagnostic launch after review.
The [single-input observer](trace_frozen.py) and [static review](trace-review.md)
specify the required information. Each invocation uses a single original key.
No search, extra samples, solver change or development readings. Preserve the
first step where the displacement appears, the offsets, effective bounds and
returned score and the original summary checks. Report both first crossing
and cumulative movement. A returned trajectory alone cannot identify rejected
optimizer trials.

For the later frozen acceptance comparison, require a chosen fix and new
independent design and implementation reviews first. Allow only the reviewed
fixed-key comparison at that stage. Keep all development, sizing, standing
impact runs, registration and library merge blocked pending the full review.
The outside reviewer controls the hold. No dispatch without explicit clearance
on main, reviewed instructions, fresh preflight and a valid launcher preview.
