## Fixes

- `threads_per_fit` applies to PyTorch at the next limited block after import. Overlapping fits restore each worker's thread counts. Predictions can change when a learner previously ran at a different count.
