"""A switch for demoing required checks and rulesets.

On a branch, change GATE to "fail" and open a PR: the `test` check goes red and the
ruleset blocks the merge. Change it back and the check goes green. See docs/DEMO.md.
"""

GATE = "pass"
