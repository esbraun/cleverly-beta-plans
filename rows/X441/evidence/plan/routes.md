# Reachability on the pinned library

From src/cleverly. estimators/tmle.py:12488-12518 is the eligibility
boundary. :13474-13513 records per-solve substitutions, cluster IDs and
weighted curves. :13604 creates the level supplement, :13548 and :13642
create separate ratio and difference supplements. No post-hoc inference
of a level from an arbitrary contrast. _hidden.py:1164-1211 rejects absent
surfaces, incompatible pairs, natural levels, splits and tilts. Missing
contrast records retain their existing explanation.
tmle.py:12800 copies, :14135 reassembles validation folds, _hidden.py:190-230
concatenates them. influence.py:3048-3057 keeps the earlier addition and
subtracts node variance once. :3491-3541 uses arm default variance in MOVER.
:3857-3876 preserves the policy union. :6540-6589 pools per-split variance.
results.py:878 covariance, :1669 later difference, :1878 mapped gross,
:2659 later ratio, :3261 bootstrap hidden flag. Test secondary readers even
where the pair's own scan stays fixed. sensitivity/_tilt_targeting.py:969
copies zero tilt. estimators/serialize.py:118,195 saves and reads payloads.
Refitting must reconstruct the original policy record. No compatibility shim.

Branch log shows X396 b825d47a0 already ancestral. X385 3b1640ed6
matches pairs to stored risks. X413 b37aa71d1 merges that work and
8a62c1d0f refreshes caution readings on variance replacement. Their row
folders are outside the authorized sparse set. Join tests required,
especially where an arm is constant or a stored pair is rescaled.
