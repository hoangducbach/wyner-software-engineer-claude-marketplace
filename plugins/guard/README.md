# guard — Safety hooks

Hooks that stop the costly mistakes before they happen. Each hook fails closed: if it crashes,
the action is blocked.

| Hook | Event | Blocks or does |
|---|---|---|
| `guard_bash.py` | Before Bash | `rm -rf`, force push, deleting remote branches, `reset --hard`, `clean -f`, `--no-verify`, overriding `core.hooksPath`, `chmod 777`, `curl … \| sh`, `cat .env` — also inside `bash -c` and pipelines |
| `secret_scan.py` | Before Bash (`git commit`) | Staged secrets (gitleaks when installed, built-in patterns otherwise) |
| `commit_msg_check.py` | Before Bash (`git commit`) | Messages that are not Conventional Commits, and every AI attribution mark: `Co-authored-by`, `Generated-by`/`Assisted-by`/`AI-*`/`Claude-Session` trailers, "Generated with …", 🤖, AI links and bot e-mails, also in `--trailer` (the ban stays on with `WORKFLOW_COMMIT_LINT=off`) |
| `protect_files.py` | Before Read/Edit/Write/Grep/Glob | `.env*`, keys, certificates, `secrets/`, cloud credentials |
| `format_on_edit.py` | After Edit/Write | Runs the project's own formatter on the changed file |

Needs `python3`. A plugin cannot add permission rules, so for a second layer copy the `deny`
list from `settings.recommended.json` into your `~/.claude/settings.json` or the project's
`.claude/settings.json`.
