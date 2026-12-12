# Code changes and pull requests

1. Work in a fresh worktree (spawn.py gives you one when the task needs code): branch `ceo/<short-name>` from `origin/main`.
2. Read `AGENTS.md` and the code you touch. Smallest change that does the job, with tests in `tests/`.
3. `uv run --group dev pytest -q` must pass. Flight code: also `uv run python -m gnc.lint_vm <file> step`.
4. Commit (message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), `git push -u origin HEAD`,
   `gh pr create --base main --draft --title ... --body ...` (body: what, why, tests; end with
   `🤖 Generated with [Claude Code](https://claude.com/claude-code)`).
5. Report the PR URL. Never merge. Never change `infra/`, `.github/`, `.env*`, the SQL sandbox, auth, billing,
   the contract guard in `agents/banjoberg.py` or the order gateway's caps. Never commit secrets.
