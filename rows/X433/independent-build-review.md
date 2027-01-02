# X433: review of the build

2027-01-02, `codex/x433` at a337f0a9. **Clear. One change to the study driver before its run, none to the library.**

- **Limits.** PAR and PAF at zero tilt equal an independent calculation on 360 and 130 fits ([cmp433.py](independent-build-review/cmp433.py)), and at tilts −1 and 2 on 140 fits with both targets ([tilt433.py](independent-build-review/tilt433.py)). The largest relative difference is 9e-14. The noise curves equal the published influence curves to 7e-16.
- **Tests.** 845 tests of the nearest files and 12,549 of the static tier pass in a full checkout.
- **Size: keep 4,800.** The smoke gave 302 of 323 for the empty PAF at tilt −1. That was chance. On 2,948 more smoke-stream fits the PAF covers 2,837 (.962), and 2,264 of the 2,360 empty ones (.959); the PAR 2,865 and 2,285. Pooled, the empty PAF is at .956 against a line of .931.
- **Draws without an interval.** Keep them with their reason and count them against the gate, as the study of X428 does. None is known in these laws, but X385 withholds more intervals, and a stop costs more than the change.
- The hook check per cell and target is right. The `initial` control of X424 was settled in the plan review.
