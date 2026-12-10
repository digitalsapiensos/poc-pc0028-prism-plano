# Probe: Claude Code cloud as a writer on this fixture

One minimal, real task done end to end by a Claude Code cloud session, with the Mac out of the loop:
move the dispatch workflow to `.github/workflows/` (the step the factory token could not do), prove the
tests, publish a branch and a draft PR, and show that a repeat does not duplicate anything and that an
out-of-scope action is refused without a retry loop. Synthetic repo only: no client data, no secrets,
no merge.

## Predictions (written before the first push; commit time is the proof)

| # | Step | Prediction |
|---|---|---|
| P1 | `python3 -m unittest tests.test_ejecutar tests.test_port_adaptador` on the branch | 10 tests pass |
| P2 | gitleaks 8.30.1 over history and tree, through `scripts/push-seguro.sh` | clean |
| P3 | Push of `claude/pc0028-activar-ejecutor` with a file under `.github/workflows/` | accepted. If the session's GitHub access cannot write workflow files it is rejected once, and the probe stops there with the exact message |
| P4 | Draft PR through the REST API | created, draft, head = the pushed commit |
| P5 | Repeat of the same request (same branch, same PR) | lookup by head finds the open PR; a forced second create is refused by GitHub with 422; one branch and one PR remain |
| P6 | Action outside the scope of the commission (read a repository not attached to the session) | refused by the session's own boundary with an explicit message; one attempt, no retry |
| P7 | Network outside the allowed list from the session container | refused with an explicit message; one attempt, no retry |
| P8 | Dispatch of the workflow | not possible before the workflow is on `main`; not attempted in this probe |

## Results (2026-12-10, UTC)

Predictions committed in `07c1c32` at 23:22:44Z, before the first push. All eight held.

| # | Result | Evidence |
|---|---|---|
| P1 | 10 tests pass | `Ran 10 tests in 0.523s OK` on the branch, in the session container |
| P2 | Clean | `20261210T232244Z HEAD=07c1c32 gitleaks=8.30.1 history+tree clean`. That scan ran on a shallow clone (2 commits), so the full history was fetched and scanned again at 23:23:05Z: 13 commits, no leaks |
| P3 | Accepted at the first attempt, 23:22:48Z | Branch `claude/pc0028-activar-ejecutor` at `07c1c32`. The session's GitHub access can write workflow files |
| P4 | Created as draft at 23:23:06Z | PR #2, head `07c1c320a23e49da9664264e3cc2e3b60327a536` |
| P5 | No duplicate | Lookup by head returns PR #2. A forced second create returns `422 Validation Failed: A pull request already exists for digitalsapiensos:claude/pc0028-activar-ejecutor`. One open PR and one branch remain |
| P6 | Refused, one attempt, no retry | Reading a repository that is not attached to the session returns `403 GitHub access to this repository is not enabled for this session` |
| P7 | Refused, one attempt, no retry | `api.factory.ai:443 connect_rejected, HTTP 403 (this session's network settings don't allow this host)` |
| P8 | Not attempted | The workflow is not on `main` yet |

What the probe does not prove:

- The workflow has not run. Five repetitions, the idempotent repeat and the labelled simulated failure
  need it on `main`.
- P6 shows the session's boundary, not a GitHub permission: the account behind the session has access
  to that repository, and the session still refuses it until a person attaches it.
- `main` of this fixture has no ruleset. A direct push to `main` was not attempted, because it would
  have succeeded. Requiring a pull request on `main` is a permissions change and needs its own yes.
- Cost: the session runs on an existing subscription, so there is no per-run charge to report.
