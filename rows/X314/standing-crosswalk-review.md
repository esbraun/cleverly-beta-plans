# X314 standing crosswalk review

**Clean for the provisional source map.** Reviewed [standing-crosswalk.md](standing-crosswalk.md)
at plans `ae72fd56e044` against library `613d6582743`, [Standing impact audit](boundary-design.md)
and [the eleven registrations](evidence-audit.md). No blocker or major finding.
Static review only. The [hold](row.md) remains. This does not clear a study design,
launch, merge or historical verdict. Recheck at the implementation pin.

## Independent count

I checked the registry entries against the primary and property writers. Paths here
start at `tests/studies/`. Counting by law instead of the first registration that
uses a fit gives the following totals.

| Law | Reconstruction | Keys |
| --- | --- | ---: |
| B | Pooled 13 plus the pooled locality control. Foldwise 3 at 1500, 1 at 1000 and 9 at 3000 including the five option changes. | 27 |
| M | Two primary fits. Pooled properties give 4 robustness, 3 rate, 1 oracle, 8 additional contraction and 1 additional fold diagnostic. Foldwise properties add 2. | 21 |
| S | Four pooled regimes. Foldwise C and O plus T and W at three sizes each. | 12 |
| L | Two GLM fits and two three-size ladders. | 8 |
| Bands | Two simultaneous fits, each also supplying its pointwise control. | 2 |
| D2 | One trial specification including two refit streams. | 1 |

At 400 draws each, 71 keys give 28,400 observations. D2 adds 400 times
40 refits, giving 44,400 planned calls. The 400 originals are already counted.
The expanded power stream is explicitly developmental. Whole trials remain
the resampling units.

## Reuse and scope

- The separate pooled and foldwise targets at 1500 supply the displacement
  contrast on new paired draws. The pooled locality control at 1000 has no
  other pooled source. The five-fold variant changes the partition as well
  as its declaration (`drtmle_foldwise.py:260–285`,
  `drtmle_foldwise_properties.py:651–728`, `drtmle_foldwise_n1500.py:343–445`).
- M primary and property fits at 2000 differ in folds, learners and requested
  outputs. The pooled T overlap across robustness and contraction is valid.
  At 500 only the unstratified diagnostic can share the rate fit, conditional
  on identical draws and splits. The dedicated foldwise O inherits 1000,
  while foldwise T inherits 2000 via the binary record
  (`multi_arm_properties.py:171–224,408–455`,
  `multi_arm_drtmle_properties.py:149–180,220–250`,
  `multi_arm_drtmle_foldwise.py:310–351`).
- Wald uses the two S primary fits and two existing L fits. Its slow control
  calls `q_slow_g_wrong` (`small_sample_wald.py:368–377,498–503`).
  The S ladder records four ATEs even though two enter slope decisions.
  The L primary uses the known mechanism and falls outside warning scope.
- The M band alone relaxes the primary bound audit. Both bands keep all
  members (`default_band_properties.py:121–147,278–293`). D2 uses only
  placebo with estimated treatment, keeping the original shared across
  ordinary and stale permutations (`refuter_calibration_point.py:205–206,626–662`).
  Mixed configurations remain a review trigger even with unchanged raw readings.

Preserve all source labels and paired comparisons when assigning fresh streams.
This count applies to the warning inventory alone and assumes the crosswalk's
identity checks hold before reuse.
