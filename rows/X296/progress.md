# X296 progress

## Current state

- **State** GCP ran 23 targeted files with 2932 passes and one metadata keyword failure on 8bdf35b65. Only the saturated test fixture changed. The failed test passed on 1bab4a79a. The all-row, digest and budget mutations caused four, two and four intended failures. Ruff, mypy, prose, nox docs and docs impact passed. Both snapshots verified. No study reruns.
- **Branches** Library `codex/x296-histories` @ 1bab4a79aef37bfc067cb51570abbf424ef1a819, pushed.
- **Open PRs** [Library #1298](https://github.com/esbraun/cleverly-tmle/pull/1298) queued. See [body](pr-body.md).
- **Running jobs** GitHub CI. All GCP machines and disks from this row are gone.
- **Open decisions** None.
- **Next step** Verify all jobs on the PR head, merge, check main and archive X296.
