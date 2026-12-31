# Edge results

edges.py, seed 3. Three checks to retain in 2a.

1. K=2, node 1 after load. Accessor, slice and slim all give 0.49051622,
   [0.36166864,0.61936380], p=8.56e-14, experimental. K=5 gives 0.48877248.
2. K=2, R=3, ratio 1.09347331, contrast 0.04949619, off-diagonal 0.0001303606.
   Max difference 0 after clearing projected maps and loading or frozen refitting.
   Two-bound longitudinal replay after load returns a frame.
3. Three clusters cap ten folds at three. Even R=3 refused as one partition.
   Twelve clusters at K=5 give SD 0.00311577. With 60/240 weights zero SD 0.00848989.

Constant binary Y refused. R=2 SD 0.00025468. Continuous Y and bounds scaled
by 1000 move SD 0.00090314761 to 0.90314761. Smoke 1.765625 process seconds
excluding imports. These are baseline and scalar projection checks only.
