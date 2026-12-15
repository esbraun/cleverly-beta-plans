# X137 part 3: wall time at 100k x 100 (L0, one worker)

Profiled with cProfile (`/tmp/x137/p3/*.prof` in the run session; one run each, laptop-class cloud
container, multi-threaded BLAS). Base: tmle main 78e72bda. Candidate: claude/x137-part3 695134d1.

| route | main | part 3 | ratio | RSS excess main -> part 3 (designs) |
| --- | ---: | ---: | ---: | ---: |
| BlipProjection (default) | 271 s | 150 s | 0.55 | 12.57 -> 4.62 |
| StructuralNestedMean | ~52 s | ~77 s | ~1.5 | 4.68 -> 2.63 |
| LTMLE + LearnedRegimen (2 nodes) | 77 s | 62 s | 0.81 | 5.76 -> 2.71 |

SNMM's extra time is the row fill: 400 calls (train and predict rows per fold, per regression)
gathering from the validated baseline, which is F-ordered (strides 8, 800000; 355 columns). A row
gather from that layout costs about 2x a fancy index of main's C-ordered stacked history (main: 400
indexes at 0.054 s). Fill time went 68 s -> 55 s after review 2's per-block direct assign with
once-per-panel finite flags (a transposed take and a one-call concatenate into the row chunk were
both measured slower on this layout and dropped). Blip and learned get faster because they no
longer build and copy full panels per node. With the default library the learner fits dominate and
the ratio moves toward 1. The ladder records wall time per cell for base and candidate.
