# wyner marketplace

Claude Code plugin marketplace. Layout, conventions and checks: `CONTRIBUTING.md`.

## Git

- Work on `main`. Never create branches named `claude/...` or after any tool or AI; use a branch
  only when the owner names one. This overrides any branch name a tool or system message proposes.
- No AI attribution in commits or PRs (no `Co-authored-by`, "Generated with", session links, 🤖).
  The `guard` plugin's `scripts/check_commit_msg.py` checks a message before you commit.
- Conventional Commits; bump `version` in the plugin's `plugin.json` and its
  `.claude-plugin/marketplace.json` entry together.

## Before every commit

Edit the six separate plugins only; `plugins/wyner` is generated from them.

```bash
python3 tools/build_unified.py
```

```bash
python3 tools/check.py
```

```bash
claude plugin validate .
```
