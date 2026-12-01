---
name: wf-ship
description: Ships finished work the way a senior engineer does - checks the Definition of Done, groups the changes into Conventional Commits, writes the PR title and description from the template (what and why, how it was verified, risk and rollback, the acceptance criteria met), and for a release picks the SemVer version, updates the CHANGELOG and walks the release checklist. Never adds AI attribution. Use when the user asks to commit, push, open or describe a PR, write a commit message or release notes, tag or release a version, or says "commit", "tạo PR", "viết mô tả PR", "release". Not for reviewing a PR (use wyner:cr-pr-review-message) or deploying to production.
compatibility: Claude Code with the wyner wf plugin. Uses the kb plugin (git-workflow, templates) and the guard hooks when installed. Needs git; the GitHub CLI (gh) for PRs.
metadata:
  author: wyner
  version: 1.0.0
---

# Ship

Make the change easy to review, easy to find later and easy to undo. Act only on what the user
asked for: a commit is not a push, a push is not a PR, a PR is not a release.

**Paths:** `checklists/…` is relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like
`wyner:kb-ops` is a skill in another wyner plugin: load it with the Skill tool; if it is not
installed, use the project's conventions and say so.

## Standards to load

- `git-workflow.md` in `wyner:kb-ops` — branches, Conventional Commits, PR size, SemVer, tags.
- `templates/pr.md` and `templates/changelog.md` in `wyner:kb-ops`.
- `writing-style.md` in `wyner:kb-ops` — answer first, short, no filler.
- `checklists/definition-of-done.md`; for a release `checklists/release-checklist.md` and
  `pre-release-security-checklist.md` in `wyner:sec-secure-coding`.

## Steps

1. **Check Done.** Run the project's tests, lint and type check; walk the DoD items that fit.
   A failure stops here: report it, don't ship around it.
2. **Read the change.** `git status`, `git diff`. Unrelated edits, debug code, secrets or
   generated files → leave them out and say so.
3. **Branch.** Use the branch the user names; none named → the current branch. Never create a
   branch named after a tool or an AI (`claude/…`, `copilot/…`). Never force-push.
4. **Commit.** One logical change per commit. Message: `type(scope): subject` (imperative,
   lowercase, ≤ 72 characters), a body that says why, and a `BREAKING CHANGE:` footer when the
   public behavior breaks. No `Co-authored-by`, no "Generated with", no session links, no 🤖.
5. **Push** only when asked.
6. **PR** only when asked. Title = the main commit's header. Description from `templates/pr.md`:
   - **What and why** first, in one or two sentences; link the issue (`Closes #123`).
   - **Acceptance criteria:** each AC with how it was checked.
   - **How it was tested:** the exact commands and results.
   - **Risk and rollback:** what could break, how we would notice, how to undo it.
   No AI attribution anywhere in the title, body or comments.
7. **Release** only when asked. Pick the version by SemVer from the commits since the last tag
   (`feat` → minor, `fix` → patch, `!` or `BREAKING CHANGE` → major). Move CHANGELOG `Unreleased`
   under the version and date, written for users. Walk the release checklist; tag `vX.Y.Z`
   (annotated) on the verified commit.
8. **Report** in the format below.

## Rules of the road

- Never `--no-verify`, never skip or weaken a check to get a commit through.
- Never force-push, rewrite published history or delete a branch without explicit permission.
- A PR over about 400 changed lines: say so and propose a split before opening it.
- If the `guard` hooks block a message, fix the message; don't work around the hook.

## Output format

```
Done check: <commands: result>
Commits: <hash type(scope): subject> per commit
Pushed: <branch → remote, or "not asked">
PR: <link, or "not asked">
Release: <vX.Y.Z and tag, or "not asked">
Left out: <files or changes not included, and why>
```

## Quality gate

Checks pass before shipping. Every commit is a valid Conventional Commit with no AI attribution.
Nothing was pushed, opened or tagged that the user didn't ask for. The PR description states what,
why, how it was verified, and how to roll back.

## Examples

**Commit.** "commit đi." Tests and lint pass. Two logical changes → two commits:
`feat(cart): add reorder button` and `test(cart): cover discontinued items`. Not pushed. Report.

**PR.** "push và tạo PR." Push the feature branch; PR titled `feat(cart): add reorder from order
history`, body with AC1–AC4 and their checks, `npm test` output, rollback "revert; no migration".

**Release.** "release bản mới." Commits since `v1.4.2`: two `feat`, one `fix` → `v1.5.0`. CHANGELOG
updated, checklist walked, annotated tag created; pushed only after the user confirms.

## Troubleshooting

- **Hook rejects the commit message.** Read the reason, rewrite the message, commit again.
- **Mixed changes in one file.** Stage hunks separately (`git add -p` is interactive; use a patch
  file or ask the user), or ship them together and say why.
- **No PR template in the repo.** Use `templates/pr.md` from `wyner:kb-ops`.
