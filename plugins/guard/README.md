# guard — Safety hooks

Hooks that stop the costly mistakes before they happen, and keep AI attribution out of commits
and pull requests (the marks are defined once, in `scripts/ai_marks.py`). Each hook fails closed: if it crashes,
the action stops for you to decide.

## Ask or block

By default every hook **asks**: Claude Code stops the tool call and shows a permission prompt
with the reason ("force push rewrites shared history", "commit carries AI attribution", …). You
approve it or not. To refuse outright instead, set `WYNER_GUARD_MODE=block`, for example in the
`env` block of `~/.claude/settings.json` or a project's `.claude/settings.json`:

```json
{ "env": { "WYNER_GUARD_MODE": "block" } }
```

A hook that crashes asks (or blocks) too, so a bug in a guard never lets an action through
unchecked. In a headless run (`claude -p`) nobody can answer the prompt, so the action does not run.

| Hook | Event | Blocks or does |
|---|---|---|
| `guard_bash.py` | Before Bash | `rm -rf`, force push, deleting remote branches, `reset --hard`, `clean -f`, `--no-verify`, overriding `core.hooksPath`, `chmod 777`, `curl … \| sh`, `cat .env` — also inside `bash -c` and pipelines |
| `secret_scan.py` | Before Bash (`git commit`) | Staged secrets (gitleaks when installed, built-in patterns otherwise) |
| `commit_msg_check.py` | Before Bash (`git commit`) | Messages that are not Conventional Commits, and every AI attribution mark: `Co-authored-by`, `Generated-by`/`Assisted-by`/`AI-*`/`Claude-Session` trailers, "Generated with …", 🤖, AI links and bot e-mails, also in `--trailer` (the ban stays on with `WORKFLOW_COMMIT_LINT=off`) |
| `pr_text_check.py` | Before Bash (`gh pr …`, `gh api …/pulls\|issues`) and GitHub MCP tools | AI attribution in PR titles, descriptions, comments, reviews and merge messages, including `--body-file` and heredoc bodies |
| `protect_files.py` | Before Read/Edit/Write/Grep/Glob | `.env*`, keys, certificates, `secrets/`, cloud credentials |
| `format_on_edit.py` | After Edit/Write | Runs the project's own formatter on the changed file |

Needs `python3`. A plugin cannot add permission rules, so for a second layer copy the `deny`
list from `settings.recommended.json` into your `~/.claude/settings.json` or the project's
`.claude/settings.json`.

## Install

```
/plugin install guard --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install guard@wyner`.
