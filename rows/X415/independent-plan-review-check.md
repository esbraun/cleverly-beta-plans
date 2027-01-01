# X415 review checks at ab7b9df6

1. Confirmed by inert.py. All 28/28 cast pairs had identical recorded learner inputs, including 462 DR-TMLE calls per side. Only 21 had the cast alone.
2. Confirmed by X421 weight_zero_edges.py. All 8 seeds moved, 0.012–0.235 SE and 2.4–14.8% in SE. Positive-only edges left at most 6.2e-6 SE.
3. Confirmed by check.py edges. Two of eight shuffles narrowed, both order 4, by up to 2.65 SE on a limit.
4. Confirmed on ordinary with 60 extra rows and fractional weights. C=1 moved ATE 6.45e-5 SE versus 4.48e-15 unpenalized. Corrected SDR gap 1.82e-15 in sdr.py.
5. Confirmed on that pair. WeightingWarning counts 1 to 0 for integer weights, 0 to 0 for fractional weights, both emitted and stored.
6. Confirmed mismatch, stopping explanation insufficient. iptw_shift.py gave +0.000501514 for Y+7. At tol 1e-12 the mapped 7+4Y gap remains 0.000313135.
7. Confirmed by subtracting covered across 28 base fits from universe. No missing method or result, eight missing collaborative engine tags.
