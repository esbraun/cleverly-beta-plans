# Handoff validation (2026-10-11, independent, read-only)

I checked the facts against git, `gh` and the files on disk, not against the documents' own claims.
This file is untracked and not ignored. Do not commit it. A later `git add -A` would pick it up.

## Verified correct

| claim | evidence |
| --- | --- |
| Plans repo is private | `gh repo view` reports `PRIVATE`. `gh api` reports `private: true`, default branch `main`, and the only collaborator is `esbraun`. |
| HEAD equals origin/main | Both are `6eac4c4b`. The tree is clean. `core.autocrlf=false` is set locally. `.gitattributes` is `* text=auto eol=lf`. |
| Index line endings | 1077 files are `i/lf`, 48 are `i/-text` (docs logs with progress-bar CRs, plus real binaries), and 0 are `i/crlf`. |
| No secrets in tracked files | I found no tokens, keys, `Bearer` or `Authorization` strings. The user's email is not in any tracked file. It does appear in the commit metadata, the same as in the public repo. |
| No tracked log over 1 MB | The largest tracked file is 829 KB. |
| `agent/beta-rm40a` | On origin at `0c95386c`. The worktree is clean, with no unpushed commits. It is 4 ahead of and 5 behind origin/main. |
| Remaining worktrees | `-rm40a` (0c95386c), `-rrunner` (`agent/beta-rm39a1`, cdafe2e9, clean, equal to origin) and `-x17` (5f5e5337, equal to origin, with 9 untracked artifacts). |
| 24 worktrees removed | `git worktree list` has no other `cleverly-tmle-beta-*` entry, and no directories are left behind. All 21 remote `agent/beta-*` heads are in main except rm39a1, rm40a and x17. `d7727727` is in main. No local branch holds beta work that is missing from a remote. |
| Junk deleted | `_drdr/wp356.html`, `_drdr/wp356.pdf` and `_drdr/eq/` are gone. The empty `_drdr/` directory remains. |
| PR #277 | Open, head `cdafe2e9`, all 9 checks SUCCESS, `REVIEW_REQUIRED`. It is the only open PR. |
| No live runs | No beta file outside the plans folder has changed since 2026-10-10. No beta branch has unpushed commits. |
| `.[dev,docs]` | Both extras exist in `pyproject.toml` on main. |
| X17 red set | I re-ran `_x17_publish_check.py` in the x17 venv. Truth: 30 of 32 red. Paired: 0 of 16 red. Property: 13 red, against 11 declared. The extra two are `generated_design/{binary,three_arm}_active__oracle_design`, red by "the family's joint clause". Module, reference and artifact hashes match. All property-replicate cells are identical to the gated run. |
| MEMORY.md index | It points to `cleverly-beta-plans/HANDOFF.md` and then `TRACKER.md`. |

## Blockers

### B1. Cloud sessions cannot run `gh pr ...`, so the merge, PR and mergeable steps fail

- **Evidence.** The cloud docs (code.claude.com/docs/en/cloud-environments, "GitHub proxy") say that "`gh` subcommands that use GraphQL, such as `gh pr` and `gh issue`, get the same 403. The restriction applies ... regardless of the credentials you supply, so a `GH_TOKEN` you set gets the same 403."
- **Affected instructions.**
  - HANDOFF §2: `gh pr merge N --merge --admin`.
  - AGENT-BRIEF "Stacked-branch trap": `gh pr view <n> --json mergeable`.
  - AGENT-BRIEF "Stacked merges".
  - The assignment table's "open the PR".
  - `cloud-setup.sh`: `gh repo clone`, which also resolves the repo through GraphQL.
- **Fix.** Add a "Cloud GitHub commands (REST only)" block to HANDOFF §4 and AGENT-BRIEF:
  - Open a PR: `gh api -X POST repos/esbraun/cleverly-tmle/pulls -f title=... -f head=agent/beta-<id> -f base=main -F body=@<file>`. The claude.ai "Create PR" button also works.
  - Check mergeability: `gh api repos/esbraun/cleverly-tmle/pulls/N --jq .mergeable,.mergeable_state`.
  - Read CI: `gh api repos/esbraun/cleverly-tmle/commits/<sha>/check-runs --jq '.check_runs[]|[.name,.conclusion]'`.
  - Merge: `gh api -X PUT repos/esbraun/cleverly-tmle/pulls/N/merge -f merge_method=merge`.
- **Why the REST merge should work.** The `main` ruleset (id 20555334) lets RepositoryRole 5 (admin) bypass "always". An admin credential therefore merges without the approval.
- **Unverified.** Whether the proxy's App credential carries the admin bypass. Test it once on a trivial PR. If it fails, the local thread or the user merges.

### B2. `cloud-setup.sh` as written can stop every cloud session from starting

- **The script must exit 0.** The docs say: "if the script exits non-zero, the session fails to start."
- **The plans-repo clone fails under `set -e`.**
  - `gh repo clone` is GraphQL (B1).
  - The `git clone` fallback goes through the proxy. The proxy "serves GitHub API requests for the repositories attached to the session", and others get 403 "is not enabled for this session".
  - Nothing in P2 or P3 attaches the plans repo.
  - Either failure makes the script exit non-zero.
- **The setup script does not run each session.**
  - It runs once, the filesystem is snapshotted, and later sessions "skip the setup script step" for up to about 7 days.
  - So `git pull` never refreshes the plans clone. Sessions would read a TRACKER that can be a week old.
  - A `.venv` built inside the first clone may not exist in a later session's fresh clone.
- **The working directory is not documented.** The docs do not say which directory the setup script runs in. `uv pip install -e .` fails, and so does the script, if the clone is not the cwd.
- **Fix.**
  1. Delete step 2 from the script.
  2. Add `esbraun/cleverly-beta-plans` to the Claude Code project, under Project settings > Environment, next to `cleverly-tmle`. Install the Claude GitHub App on both repos. Every thread then clones both.
  3. Reduce step 1 to toolchain warm-up that cannot fail the session. For example: `uv python install 3.13 || true`, then, if `pyproject.toml` is in the cwd, `uv venv ... && uv pip install ... || true`.
  4. Add to HANDOFF's read order a first command: `git -C <plans clone> pull --rebase`, then `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"` in the cleverly-tmle clone. HANDOFF §4 already says to build the venv per session, so keep that.
  5. P2 must say: install the Claude GitHub App on both repos and add both to the project. "Read and write access" is not enough.
- **Note for multi-repo projects.** With two repos, no repo's `.claude/settings.json` rules or hooks load (claude-projects docs). Put standing rules in the project instructions (16,000-character limit).

## Major

### M1. HANDOFF §5 says main is at 60048e47 and that #273 should be left alone. Both are wrong.

- **Evidence.**
  - #273 merged on 2026-10-10 17:50Z as `9e8bfefa`, before this handoff was written.
  - The local `origin/main` reflog already showed `9e8bfefa` at 2026-10-10 10:50.
  - `v0.1.2` is tagged and released.
  - Main CI on `9e8bfefa` is green (ci and pages).
  - The diff from 60048e47 to 9e8bfefa touches only `docs/development/release-notes-0.1.2.md` and `releases.md`.
  - This is why RM40a, RM39a1 and X17 are each "5 behind". The RM40a row is consistent with 9e8bfefa, not with 60048e47.
- **Fix.** Write "Main is at 9e8bfefa (#273 release 0.1.2 merged 2026-10-10, docs only, CI green)." Remove "leave it alone".

### M2. TRACKER's row statuses are stale, and HANDOFF calls TRACKER canonical

| row | TRACKER says | actual state |
| --- | --- | --- |
| 0 (RM39) | "Opus impl review running" | The review died on the rate limit (HANDOFF §3). |
| 0 (RM39) branch | "agent/beta-rrunner" | `agent/beta-rm39a1`. |
| 8 (X17) | "re-run PID 11928 running ...; then red-set check" | Finished. Held at 43 vs 41. |
| 8b (X29) | "rev3 replan in progress" | Killed. `X29-plan.md` is still rev 2. |
| 0b (RM40a) | "IMPLEMENTING" | Pushed. Targeted evidence and doc tests are still owed. |

- The worktree column still names deleted worktrees for X29, X16, X30, X4, X14, X19, X22 and X21.
- Line 10 gives a `C:/Users/...` worktree path.
- X32, X31 and X33 have no owner.
- **Fix.** Update the rows. Make the worktree column read "branch: none yet" for the unstarted rows.

### M3. `.gitignore` excludes sources and probes that the plans of pending rows cite

The rule `_*/` excludes these. The user's spec said to keep the probe scripts and summary logs that the plans cite.

| path | cited by | size |
| --- | --- | --- |
| `_x16_ctmle_src/*.R` (ctmle 0.1.2 @ 18de559) | X16, X22, X30 plans and reviews | 165 KB |
| `_x19_kim_src/inc_dropout_utils.R` (Kim @ 6dc23fb4) | X19 plan and review | 29 KB |
| `_x19_review/fallback.py` (probe) | X19 plan l.554 and review | 1.3 KB |
| `_x21_src/drtmle-538a.../R/` and `_x21_src/wp302.txt`; `_x21_verify_src/bk_eq/` | X21 plan and reviews | 4.9 MB and 2.7 MB with PDFs |
| `_x14_src/` | X14 plan l.32 | 4.1 MB |
| `_x30_pages/*.png` | X30 plan and review | 3.3 MB |
| `_drdr_runs/run_all.log`, `run_round2.log`, `*.sh` | DRTMLE-dr-validity.md l.133 (RM40b input) | about 4 KB |
| `_x17_rprobe/probe.R`, `probe2.R`; `_x17_rfail/` | X17 progress (m6) | 0.5 MB and 0.2 MB |

- **Fix.** Add negations for the code, probes and summary logs (R sources, `.py`, `.sh`, small logs), for example `!_x16_ctmle_src/`, `!_x19_kim_src/`, `!_x19_review/`, `!_drdr_runs/*.log` and `!_drdr_runs/*.sh`.
- Alternatively, record in HANDOFF the pinned refetch commands. The pins are ctmle `18de559` via `gh api`, drtmle `538a3a2` and Kim `6dc23fb4`.
- Keep the papers out (M4).

### M4. Copyrighted full texts are tracked and pushed

- **Evidence.** 13 extracted papers are in the private repo:
  - `_f4_diaz2017.txt`, `_x12_diaz2012.txt`, `_x12_diaz2023_arxiv.txt` and `_x12_hoffman2024_arxiv.txt`;
  - `_x13_benkeser2018.txt` and `_x17_bcvdl.txt`;
  - `_x18_diaz.txt` and `_x18_diaz2.txt` (the JASA typeset version);
  - `_x18_wang.txt` and `_x19_kim2021_arxiv.txt`;
  - `_x4_luedtke2017.txt`, `_x4_rotnitzky2017.txt` and `_x8_kennedy.txt`.
- The PDFs were excluded, but their full text was not. `_x26_saul2020.txt` (JSS) is CC-BY and can stay.
- `_x12_diaz2012.xml` and `_x13_benkeser2018.xml` are only HTTP 500 error bodies. They are junk.
- **Fix.** Run `git rm --cached` on them and add them to `.gitignore`.
- They are already in the pushed history. Purging them needs a history rewrite and a force-push, which HANDOFF forbids, so that is the user's decision. The repo is private, so the exposure is low.

### M5. AGENT-BRIEF and TRACKER are not adapted for cloud sessions

Every subagent reads the brief first, and these lines give a cloud session wrong instructions:

| location | text | problem in the cloud |
| --- | --- | --- |
| AGENT-BRIEF l.37 | "Plan/review files live in C:/Users/erics/..." | The plans are in the cloned plans repo. |
| AGENT-BRIEF l.40 | `<worktree>/.venv/Scripts/python.exe` | The Linux path is `.venv/bin/python`. |
| AGENT-BRIEF l.43 | "never open PRs" | The cloud sessions own PRs and merges. |
| AGENT-BRIEF l.49 | `gh pr view` | GraphQL is blocked (B1). |
| AGENT-BRIEF l.51 | the Windows allow-rule permission text | Local only. |
| AGENT-BRIEF l.21-31 | the Windows traps | Not marked local-only. |
| TRACKER l.8-10 | the same plans and worktree paths | Local paths. |

- **Fix.** Add a short "Cloud sessions" section at the top of the brief that overrides these lines. Mark the Windows traps "local thread only".

### M6. X17 hold: the facts are right, two details need correcting, and the remedy is sound

- **Correct.**
  - 43 red rows against 41 declared, the extra two being the oracle-design joint-clause rows.
  - Each oracle cell passes its own rule (SE ratio 0.997 and 1.009, coverage 0.946 and 0.950). Its `property_passed` is False only because its estimated twin fails (`_generated_design_verdicts` sets `joint = all(...)` for the pair).
- **Overstated: "matches the gated run exactly, verdicts included".**
  - The script checks only the property replicates. It never compares verdicts with the gated run.
  - I compared the gated and re-run tables. `properties.csv`, `fit-diagnostics.csv` and `property-replicates.csv.gz` are byte-identical.
  - `summary.csv`, `performance-tests.csv`, `equivalence.csv`, `design-gap.csv` and `replicates.csv.gz` differ. The largest relative difference is about 1e-12 (absolute about 1e-15, on paired differences near 1e-11). Every string and boolean column, including the verdict columns, is identical.
  - Write it that way.
- **Missing from the procedure.**
  - The 9 untracked artifacts are in the x17 tree. The queue protocol (step 2) requires a clean tree, and the re-run overwrites them. Move them, cmp-verified, to `_x17_rerun_artifacts/` first, as was done for the gated run.
  - The publish-check output was not saved, and `X17-progress.md` has no 2026-10-11 entry. Save the output as `_x17_publish_check.log` and add the entry.
  - "Correct the '11' in the text" names no file. The count "30 truth + 11 property" exists only in `X17-progress.md` and in commit 2f340342. No '11' is in the branch's code or docs.
- **Soundness.** The remedy is not gaming:
  - No margin, law, seed, budget, cell or label changes.
  - The two rows stay red and publish under `reporting`.
  - `REVERT_CELLS` (canonical_ctmle_oat_per_arm.py l.151-160) was declared before the first run, and it already lists both `oracle_design` cells. This proves that `EXPECTED_RED` was a transcription error inside the same declaration.
  - It fits the brief's rule, which admits a test-design bug fixed under a fresh declaration.
- **A cheaper honest route.**
  - The declared reading itself says: "A re-run whose red set differs from EXPECTED_RED is a defect suspect, and it is diagnosed before anything is published." The diagnosis is done.
  - So the local thread can commit the 9 existing LF artifacts now (CR count is 0 in each) and push them.
  - The cloud then commits the `EXPECTED_RED` and design-test correction as a post-run edit of a Python study module. Module hashes are not gated, and nothing gates the manifest's `expected_red` field.
  - The cloud records the misprediction in the PR body and the evidence page.
  - This saves the 2.2 CPU-hours and the machine slot, and X17 goes to the cloud at once.
  - The cost: the committed manifest records `expected_red` with 41 rows against 43 published.
  - The re-run, about 11 to 15 minutes of wall time at `--jobs 12`, removes that discrepancy. Both routes are honest, so the user chooses.

## Minor

1. **HANDOFF §3 contradicts §6.** The X16 row says "The old local worktrees sit at the stale base d7727727; ignore them", but §6 says they were removed.
   - §6 also says the 24 worktrees' "local branches" were removed. `agent/beta-x12`, `agent/beta-x13`, `agent/beta-x13-rootpin` and `agent/beta-rrunner` still exist locally. All are merged, so this is harmless.
   - §6 also says "their remote branches are untouched". The nine unstarted rows never had remote branches, and `agent/beta-x13` was already deleted on merge.
2. **`.gitignore` says binaries stay local, but some are tracked.** `_x12_lmtp_src.tgz`, `_x12_lmtp_ife.tgz`, `_x13_survtmle.tgz`, `_x8_prof` (cProfile), `_x23_tmp.joblib`, `_x13_postrun_probe3.npy` and `_drdr_limits.npz` are tracked, about 2.2 MB in all. `*.gz` does not match `.tgz`.
3. **Two cited files do not exist even locally.** `LINEAR-REMAINDER-AUDIT.md` (l.120, l.144) and `RM40-plan.md` l.471 cite `_lra_runs/summary.log` and `_lra_runs/sim2.log`. The replacement is `reviews/rm40/lra_summary.log` on `agent/beta-rm40a` (commit 4da8ce36). Add that pointer.
4. **Two rules contradict.** HANDOFF §4 sets the trailer `Co-Authored-By: Claude Opus 5.5 ...` and also says "No model identifiers in commits". Write "beyond the required trailer". Cloud commits also add a `Claude-Session:` trailer automatically.
5. **HANDOFF omits the cloud resource limits.** A cloud VM has 4 vCPU, 16 GB RAM and 30 GB disk. Foreground commands are capped at 10 minutes.
   - The local fast suite took 15 minutes on 16 cores, so in the cloud run it in the background.
   - Add these numbers to fallback condition 3.
6. **The P3 network policy must keep some hosts.**
   - `release-assets.githubusercontent.com` and `objects.githubusercontent.com`: uv downloads Python 3.13 from them.
   - Docker Hub and CRAN: the fallback R image builds need them.
   - Use "Trusted" plus the paper domains, not a bare custom list.
7. **AGENT-BRIEF lacks some durable memory rules.** These are still applicable:
   - Never pipe a run into `tail` or `head`, because the exit status is lost. Redirect to a file and check `$?`.
   - Editing a hashed reference file (Dockerfile, `run_*.R`) needs LF bytes and a manifest rewrite through `regenerate`. Verify the digest against the staged blob (`git cat-file -p :<path>`). This matters for RM39a2, which edits every comparator runner.
   - When a fixture-digest test fails, check whether main fails the same way before blaming the diff.
   - One 500-seed block can read 0.92 coverage by chance, so confirm on at least 3,000 draws. A bare `HistGradientBoosting` propensity is miscalibrated below 10k rows. Both matter for the RM40b tutorial.
   - A `####` roadmap heading gets no MyST anchor, because main still sets `myst_heading_anchors = 3`. Use an explicit `(label)=`.
   - A runtime-checkable Protocol member breaks on 3.11 if reading it raises.
   - The Díaz et al. (2023) JASA worked case for preprint versus published locators, relevant to X19 and X31.
   - Keep the tag `rm18-slopes-declaration`.
8. **Memory wording.**
   - `beta-roadmap-orchestration.md` says plans "are never committed". They are now committed to the plans repo, so write "never committed to cleverly-tmle".
   - It also says HANDOFF was "written 2026-10-10". It was revised on 2026-10-11.
   - `pr211-examples-review-deferred.md` is stale: `tipping_gamma(use_ci=True)` is fixed on main.
9. **Progress files lag.**
   - `RM40a-progress.md` still says "push pending".
   - `RM39a1-progress.md` does not record that PR #277 is open at cdafe2e9.
10. **Cleanup misses some beta-era scratch outside the plans folder.** `Projects/x24_scratch_A`, `x24_scratch_B`, `x23-run`, `x23-*.log`, `cleverly-regen` and `cleverly-smoke`. Also the empty `_drdr/`.
11. **HANDOFF does not say how the local thread joins the project.** It could be a Remote Control "Work locally" thread, or a separate local session that coordinates only through the plans repo. State which one.
