# X290 pilots

Exploratory only. They chose the rule in [the plan](../plan.md) and are no evidence for a label.

- `an.py` packs the X158-F6 acceptance records (branches `claude/x158-f6-acc-s1` to `-s4`, 60,000 fits) into one array.
  `read.py` (output `read.txt`) and `read2.py` (`read2.txt`) re-read their stored estimate and SE under Wald,
  Kish-t and logit intervals. The skew-t rule needs the influence curve, which those records lack.
- `sim.py` (`sim8000.txt`) runs the library's `target_pair` with the true outcome regression and density,
  8,000 draws a cell from seed 7,000,000, and compares six interval rules on the same draws. Each rule prints
  coverage / upper limit below truth / lower limit above truth. `W-` is the negative mass of the kernel weight.
- `sim_oracle.py`, run by `blocks.sh` (`blk/`, and `strataV1.txt`), is the sizing pilot of the near-floor record. `sim_oracle.py check` compares it with
  real `DoseResponseTMLE` fits. `density_check.py` compares the library's fitted density with the true one. It executes the head of a
  step-density version of the simulation that was dropped, so it needs `sim_binned.py`, kept here only for that.
- `size.py` (`size.txt`) turns the block counts into predictive pass probabilities.

Library: `ba22c730a`. The scripts hold absolute paths of the session that ran them.
