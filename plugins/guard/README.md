# guard — Safety hooks

Hooks that stop the costly mistakes before they happen, and keep AI attribution out of commits
and pull requests (the marks are defined once, in `scripts/ai_marks.py`). Each hook fails closed: if it crashes,
the action stops for you to decide (unless you set `allow`, below).

## Ask, block or allow

By default every hook **asks**: Claude Code stops the tool call and shows a permission prompt
with the reason ("force push rewrites shared history", "commit carries AI attribution", …). You
approve it or not. Change that with `/guard:setup`, or by hand with `WYNER_GUARD_MODE` in
the `env` block of `~/.claude/settings.json` or a project's `.claude/settings.json`:

```json
{ "env": { "WYNER_GUARD_MODE": "block" } }
```

| Mode | What happens |
|---|---|
| `ask` (default) | You get a prompt with the reason and decide |
| `block` | Refused outright |
| `allow` | Every hook below lets the action through and shows one line saying what it allowed |

`allow` turns off all the checks, including the secret scan on commits and the credential files.
Use it for a throwaway project or container, in that project's `.claude/settings.local.json`, and
remove it afterwards. It approves nothing by itself: Claude Code's own permission mode and deny
rules still apply. Any other value counts as `ask`.

One hook can differ from the rest: `WYNER_GUARD_BASH`, `WYNER_GUARD_SECRETS`, `WYNER_GUARD_COMMIT`,
`WYNER_GUARD_PR` and `WYNER_GUARD_FILES` take the same values and win over `WYNER_GUARD_MODE`.
`WYNER_FORMAT_ON_EDIT=off` turns the formatter off.

## `/guard:setup`

Shows and changes every wyner setting: the hooks above, the permission deny rules, the commit check,
the formatter, how sessions are named, a project's Quality Gate overrides and its coding rules. Only you can start it.
`/guard:setup allow all` lets every hook step aside. A
change that lowers protection is refused until you confirm it in a terminal, so Claude cannot turn
its own guard off through it.

In `ask` and `block`, a hook that crashes asks (or blocks) too, so a bug in a guard never lets an
action through unchecked. In a headless run (`claude -p`) nobody can answer the prompt, so the action does not run.

| Hook | Event | Blocks or does |
|---|---|---|
| `guard_bash.py` | Before Bash | `rm -rf`, force push, deleting remote branches, `reset --hard`, `clean -f`, `--no-verify`, overriding `core.hooksPath`, `chmod 777`, `curl … \| sh`, `cat .env` — also inside `bash -c` and pipelines |
| `secret_scan.py` | Before Bash (`git commit`) | Staged secrets (gitleaks when installed, built-in patterns otherwise) |
| `commit_msg_check.py` | Before Bash (`git commit`) | Messages that are not Conventional Commits, and every AI attribution mark: `Co-authored-by`, `Generated-by`/`Assisted-by`/`AI-*`/`Claude-Session` trailers, "Generated with …", 🤖, AI links and bot e-mails, also in `--trailer` (the ban stays on with `WORKFLOW_COMMIT_LINT=off`) |
| `pr_text_check.py` | Before Bash (`gh pr …`, `gh api …/pulls\|issues`) and GitHub MCP tools | AI attribution in PR titles, descriptions, comments, reviews and merge messages, including `--body-file` and heredoc bodies |
| `protect_files.py` | Before Read/Edit/Write/Grep/Glob | `.env*`, keys, certificates, `secrets/`, cloud credentials |
| `format_on_edit.py` | After Edit/Write | Runs the project's own formatter on the changed file |

Needs `python3`. A plugin cannot add permission rules by itself. For a second layer, `/guard:setup
permissions recommended` adds the `deny` list from `settings.recommended.json` to your settings.

## Install

```
/plugin install guard --marketplace hoangducbach/wyner-software-engineer-claude-marketplace
```

Or, after `claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace`:
`claude plugin install guard@wyner`.
