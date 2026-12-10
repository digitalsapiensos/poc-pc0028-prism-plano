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

## Results

Filled in after the run, in a later commit.
