# Tutorial: your first task with the template

This tutorial walks through one complete development loop on the template's own code: the command safety hook in `.claude/hooks/guard_dangerous_command.py` and its tests in `tests/test_guard_dangerous_command.py`. It comes from the original [`diixo/sdlc`](https://github.com/diixo/sdlc) repository, and its commit links point there.

## The task

When a hook request has no `tool_input.command` field, the script denies it. Originally, the developer diagnostics (`stderr`) named the missing field, but the reason shown to the user only said that the command was missing. Commit [`008deea`](https://github.com/diixo/sdlc/commit/008deea) fixed this.

To work through the exercise yourself, all the way to a pull request (PR), clone the original repository and start a branch from the commit before the fix. A repository created from the template does not have this history.

```sh
git clone https://github.com/diixo/sdlc.git
cd sdlc
git switch -c practice/denial-reason 21d6434
```

At that commit the tests are in `scripts/`, so run them with `discover -s scripts` instead of `discover -s tests`.

## Steps in Claude Code

1. **State the task.** Send Claude Code the request below. The answer should include the acceptance criteria, where the change goes, and how to verify it.

   > Read the Python hook and its tests. Plan how to improve the denial reason. For the input `{"tool_input": {}}`, the decision must stay `deny`, and the `hookSpecificOutput.permissionDecisionReason` text must name the `tool_input.command` field. The ordinary command `git status --short` must still pass the check.

2. **Ask for the implementation.** "Extend the existing missing-command test. Run it, confirm that the new assertion catches the problem, then change the denial reason text." A suitable test already exists in the hook test suite.
3. **Run `/quality-gate`.** Ask for the test run and its output. Confirm that the test reads the denial reason from the hook's JSON response. Checking `stderr` alone would miss this bug.
4. **Ask for a review.** "Give the `reviewer` subagent the acceptance criteria and the diff of the script and the test." Go through the findings with Claude and rerun the tests if the code changed. For the PR, ask for a short description of the behavior before and after the change, plus the test results. Once the PR is open, check its CI status before merging.

In Codex, use the same task and acceptance criteria. Call `$plan` for the plan, `$quality-gate` after implementation, and `$reviewer` for the review.

## A second worked example

Commit [`283a4ba`](https://github.com/diixo/sdlc/commit/283a4ba) went through the same loop. The hook originally ran only for the Bash tool, so destructive commands sent through the PowerShell tool were never checked. The acceptance criteria were:

- The guard's matcher in `.claude/settings.json` covers both the Bash and PowerShell tools.
- A PowerShell call such as `Remove-Item C:\data -Recurse -Force` is denied.
- `git status --short` through PowerShell still passes.

A test that reads `settings.json` failed first, then the matcher changed to `Bash|PowerShell`. The reviewer found that PowerShell aliases and abbreviated flags (`ri C:\data -r -fo`) still got through, so the commit also covers those, with tests for each.

## Where to go next

The developer still moves each task from planning to implementation to review by hand. Two ways to grow the template:

1. Apply the same loop to the first real task in your project, and link the finished PR from your README so it shows the task statement, the tests, and the review outcome.
2. Based on that PR, add a pull request template (`.github/pull_request_template.md`) with acceptance criteria, verification commands, and reviewer findings, so the author of the next change can see what still needs checking before merge.
