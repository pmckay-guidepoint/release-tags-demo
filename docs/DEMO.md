# Demo: rulesets and required checks

Three checks run on every PR and on `main`: **lint**, **test** and **security** (`.github/workflows/ci.yml`).
Rulesets make them required, so a PR can't merge until all three pass.

| Check | What it runs |
|---|---|
| `lint` | Ruff (lint and format check) and Hadolint on the Dockerfile |
| `test` | Unit tests, including the demo gate, and a Docker build |
| `security` | Bandit (Python static analysis), Trivy on the source (vulnerabilities, secrets, misconfiguration) and Trivy on the built image |

## 1. Turn the rules on

The rules are checked in as JSON so they can be imported:
Settings, Rules, Rulesets, New ruleset, Import a ruleset.

- `.github/rulesets/main-protection.json`: changes to `main` go through a PR, history must stay linear (squash or rebase merges only, no merge commits), branches must be up to date, conversations must be resolved, and `lint`, `test` and `security` must pass. No deleting or force-pushing `main`.
- `.github/rulesets/tag-protection.json`: tags matching `v*` can't be moved or deleted.

Or from the command line:

```bash
gh api repos/<owner>/release-tags-demo/rulesets --method POST --input .github/rulesets/main-protection.json
gh api repos/<owner>/release-tags-demo/rulesets --method POST --input .github/rulesets/tag-protection.json
```

The required check names must match the job names in `ci.yml`. Renaming a job there blocks every PR until the ruleset is updated.
Rulesets on a private repository need a paid GitHub plan. On a free personal account, make the repository public to demo them.

## 2. Make a check fail

On a branch, break one thing at a time, push, and open a PR. The PR shows the failed check and the merge button is blocked.

**Test.** In `app/demo_gate.py`, change `GATE = "pass"` to `GATE = "fail"`. The `test` check fails.

**Lint.** Add an unused import to `app/server.py`, for example `import sys`. The `lint` check fails. Running `ruff check --fix` removes it.

**Security.** Add this to `app/server.py`:

```python
import subprocess


def run(cmd):
    return subprocess.run(cmd, shell=True)
```

Bandit reports shell use (`B602`/`B404`) and the `security` check fails.

Revert the change, push again, and all three go green. The merge button unlocks.

## 3. Tags only deploy checked commits

`rc.yml` re-checks that `lint`, `test` and `security` passed on the tagged commit before it builds anything. Tagging a commit whose checks failed, or never ran, stops the deploy with an error.
