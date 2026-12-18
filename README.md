# Starter kit for development with AI agents

This repository sets up a repeatable Python development loop with Claude Code or Codex. You state the task and define what "done" means. The assistant makes the change, runs the tests, and prepares the result for review. You look at the code changes and the check results and decide whether the work is ready to merge.

The idea comes from the [Claude Code Pro course by FoxmindEd](https://foxminded.ua/claude-code-pro/). This adaptation uses Python instead of JavaScript. The first working example is a script that checks Bash and PowerShell commands before Claude Code runs them, together with its `unittest` tests. You can practice the development loop described below on this code.

## Choose an assistant

### Claude Code

Claude Code reads [`CLAUDE.md`](CLAUDE.md) and the project settings in `.claude/`.

- Rules: [`CLAUDE.md`](CLAUDE.md) and [`AGENT_GUIDE.md`](AGENT_GUIDE.md)
- Skills: [planning](.claude/skills/plan/SKILL.md) and [change verification](.claude/skills/quality-gate/SKILL.md)
- Reviewer: `.claude/agents/reviewer.md`
- Command safety hook (Bash and PowerShell): `.claude/settings.json` runs `.claude/hooks/guard_dangerous_command.py`

Open Claude Code from the repository root. The [hook settings](.claude/settings.json) run the script with `py -3`. If Python 3.10+ is available as `python` or `python3` in your environment, use that name instead of `py -3` in the hook command. On Linux, for example, the command is `python3 .claude/hooks/guard_dangerous_command.py`.

### Codex

Codex reads [`AGENTS.md`](AGENTS.md) and the project settings in `.codex/`.

- Rules: [`AGENTS.md`](AGENTS.md) and [`AGENT_GUIDE.md`](AGENT_GUIDE.md)
- Project settings: `.codex/config.toml` uses on-request approvals and a sandbox that can write only to the workspace
- Skills: `.agents/skills/`; invoke them with `$plan`, `$quality-gate`, or `$reviewer`
- Codex does not run the Claude Code hook. It has its own sandbox and approval prompts.

Codex loads project settings only for a trusted repository. Before trusting it, read the settings and review the trust prompt carefully.

## Getting started

1. Install Python 3.10+ and choose Claude Code or Codex.
2. Open this repository in VS Code or from your assistant's command line.
3. Read the instructions for your assistant above. This kit needs no virtual environment and no extra Python packages.
4. Run the tests from the repository root:

   **Windows**

   ```powershell
   py -3 -m unittest discover -s scripts -p "test_*.py" -v
   ```

   If `py -3` does not find your Python installation, check the version with `python --version`. With Python 3.10+, you can run the same test command as `python -m unittest ...`.

   **macOS/Linux**

   ```sh
   python3 -m unittest discover -s scripts -p "test_*.py" -v
   ```

5. To get oriented, ask the assistant: "Read the project instructions and explain how the project is organized. Don't change anything."

## First task in Claude Code

When a hook request has no `tool_input.command` field, the script denies it. Originally, the developer diagnostics (`stderr`) named the missing field, but the reason shown to the user only said that the command was missing. Commit [`76780d8`](https://github.com/diixo/sdlc/commit/76780d8) fixed this. To work through the exercise yourself, all the way to a pull request (PR), start a branch from the commit before the fix:

```sh
git switch -c practice/denial-reason 21d6434
```

1. **State the task.** Send Claude Code the request below. The answer should include the acceptance criteria, where the change goes, and how to verify it.

   > Read the Python hook and its tests. Plan how to improve the denial reason. For the input `{"tool_input": {}}`, the decision must stay `deny`, and the `hookSpecificOutput.permissionDecisionReason` text must name the `tool_input.command` field. The ordinary command `git status --short` must still pass the check.

2. **Ask for the implementation.** "Extend the existing missing-command test. Run it, confirm that the new assertion catches the problem, then change the denial reason text." A suitable test already exists in the [hook test suite](scripts/test_guard_dangerous_command.py).
3. **Run `/quality-gate`.** Ask for the tests from [Getting started](#getting-started) and their output. Confirm that the test reads the denial reason from the hook's JSON response. Checking `stderr` alone would miss this bug.
4. **Ask for a review.** "Give the `reviewer` subagent the acceptance criteria and the diff of the script and the test." Go through the findings with Claude and rerun the tests if the code changed. For the PR, ask for a short description of the behavior before and after the change, plus the test results. Once the PR is open, check its CI status before merging.

In Codex, use the same task and acceptance criteria. Call `$plan` for the plan, `$quality-gate` after implementation, and `$reviewer` for the review.

## Next steps

Right now the developer moves the task from planning to implementation to review by hand. The kit can grow in two steps.

1. Apply the same loop to the first real Python task. Add a link to the finished PR in this README, showing the task statement, the tests, and the review outcome.
2. Based on that PR, add a template with acceptance criteria, verification commands, and reviewer findings. The author of the next change can use it to see what still needs checking before merge.

## Shared checks

The Python hook is tested in `scripts/test_guard_dangerous_command.py`. GitHub Actions runs these tests on every push and pull request.

The Claude hook checks commands from the Bash and PowerShell tools and blocks a limited list of known destructive commands. It is not a sandbox, and the list does not cover every dangerous command. Codex uses its own sandbox and approval rules. Neither replaces reviewing commands and changes yourself.

## Costs and secrets

Cost depends on the assistant, the model, the context size, and the tools used. If your assistant supports a spending limit, set one there. Never commit API keys, tokens, or other secrets to the repository; use the assistant's own authentication or a secrets manager.
