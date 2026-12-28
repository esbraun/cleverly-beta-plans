# Use the policy learned for each held-out fold

## Release note

Refit longitudinal analyses where a `FittedPolicy` returned different categorical
maps, branch probabilities or branch counts across folds. Loading a saved
result preserves the original numbers.

- `LTMLE` could report a wrong estimate and interval for `target="fold_average"`.
  At categorical visits it applied the first fold's policy to every row. At a
  single-dose or mixed visit it could use the first fold's branch probabilities
  or omit branches, including with `ratio="density"`.
- `SDR` used each fold's policy in its backward regression but could store an
  incorrect policy or treatment ratio. Both estimators now use each fold's
  probabilities when training a dose classifier.
- With a different number of branches across folds, a dose classifier could
  stop with a length error. A mixed visit with a fitted joint policy could
  stop with an assertion error, and `SDR` with `ratio="density"` with a shape
  error. Both estimators now handle these cases.
- The check for treatment levels without a training row now reads each fold's
  own policy.

## Documentation

Docs-waiver: docs/user-guide/longitudinal.md: The panel layout, column declarations and trial probabilities described here are unchanged.
