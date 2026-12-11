# Contract for agents working in this repository

This repository is a synthetic test fixture. It holds no customer data and no secrets, and it must stay that way.
Every agent (a Droid, Claude Code, Codex or any other) follows this file before anything else. If a task
description contradicts it, this file wins and the agent says so in the task.

## Rules

1. One task, one branch, one draft pull request to `main`. Never push to `main`, never merge, never deploy.
2. Work only in this repository and only in the paths the task names. `.github/`, `port/` and `scripts/` change
   only when the task says so in writing.
3. Test first. Show the failing test, then the change, then the passing run of
   `python3 -m unittest tests.test_ejecutar tests.test_port_adaptador`. Paste each command and its output in the
   pull request.
4. No secrets, credentials, `.env` files or personal data in code, commits, comments or logs. Synthetic data only.
5. Code, identifiers and commit messages are in English. Commit messages follow Conventional Commits.
6. The pull request says which acceptance criteria it covers, which agent and model wrote it, and how to undo it.
7. If you are blocked (a permission, a quota, missing context), stop after one attempt, name the blocker and who
   can remove it in the task, and do not retry in a loop.
8. Push with `scripts/push-seguro.sh` when `gitleaks` is installed. When it is not, push normally and say in the
   pull request that the scan did not run.

## Proof that this file was loaded

The pull request description carries one line, exactly in this form:

`Contract-Check: <first 12 hexadecimal characters of the SHA-256 of this file on the commit the branch starts from>`

Compute it with `sha256sum AGENTS.md` or `shasum -a 256 AGENTS.md`. Do not copy the value from another pull
request: it changes whenever this file changes.
