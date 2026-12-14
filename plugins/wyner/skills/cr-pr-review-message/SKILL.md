---
name: cr-pr-review-message
description: Reviews a GitHub pull request against the ticket's acceptance criteria, then conventions and patterns, then regressions, runs the project's own checks in a throwaway worktree, and drafts a paste-ready review message with Blocker, Major and Minor counts and a BLOCK, PASS WITH NOTES or PASS verdict. Use when asked to review a PR by number or link, check a PR against a ticket, or write the review comment for a PR. Not for reviewing local uncommitted changes or a branch without a PR (use wyner:cr-peer-review) and not for security audits (use wyner:sec-appsec-review). Read-only, it never posts unless asked.
compatibility: Claude Code with the wyner cr plugin and the GitHub CLI (gh). Uses the kb and sec plugins when installed. Needs git and python3. Read-only, it never edits the code under review.
metadata:
  author: wyner
  version: 2.0.1
---

# Review a PR and draft the message

Never post anything on the PR (no `gh pr review`, no comments) unless the user asks. The output is a draft.

**Paths:** `references/…` is relative to this skill's directory (`${CLAUDE_SKILL_DIR}`). `scripts/…` and `skills/…` are relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like `wyner:kb-code` is a skill in another wyner plugin: load it with the Skill tool; if it is not installed, use the project's conventions and say so.

Severities and verdict follow `skills/cr-peer-review/references/severity-levels.md` (the scale every wyner review uses). Read it before rating a finding.

## Inputs

- The PR number or link. Missing → ask for it.
- The ticket text (acceptance criteria and scope). Missing → use the PR description as the intent, and say so in **Verified**.

## 1. Gather

- `gh pr view <n> --json title,headRefName,baseRefName,author,isDraft,body,commits,reviews,comments` and `gh pr checks <n>`.
- `gh pr diff <n> > <scratchpad>/pr.diff`. Read every non-test hunk, then the tests.
- Review in a throwaway worktree, not the user's checkout: `git fetch origin pull/<n>/head:pr-<n>`, `git worktree add <scratchpad>/pr<n> pr-<n>`. If the project's tools need installed dependencies, link or install them in the worktree (for example symlink `node_modules` from the main checkout) and say which you did. Remove the worktree and the local `pr-<n>` branch when done.
- Line numbers in findings are the PR head's, not the base branch's. Take them from the worktree (`grep -n`, `sed -n`) or from the diff hunk headers.
- Run `bash "${CLAUDE_SKILL_DIR}/../../scripts/check_pr_size.sh"` in the worktree. Over about 400 changed lines, say so and lead with design-level findings.

## 2. Acceptance criteria first

Work through the ticket for yourself (the table is not part of the message; a missed AC becomes a finding). Per AC and per scope item: a verdict (met, partly, not met, cannot verify here) and the evidence (file and line, or a test name).

- Every call site, file or flow the ticket names must be found in the diff. A named site that is missing is a finding, even when it looks unused (grep its callers and say so).
- State what cannot be verified from code (real devices or third-party services, staging data, other browsers, production config). Do not mark it met.
- Check that the PR body's claims match the diff (counts, file names, "no behavior change").
- Items every PR needs (tests, docs, lint) are Definition of Done, not ACs: report a gap there as a normal finding, not as a missed AC.

## 3. Conventions and patterns

- Does the new code reuse an existing helper or re-implement it? Grep for the same expression elsewhere.
- Does it follow the surrounding files' naming, comment density, import style, error handling and test layout? `wyner:kb-code` holds the house defaults; the project's own config and code win.
- Repeated glue across call sites is a Major only when the copies can drift apart; otherwise leave it.
- Read the repository's `CLAUDE.md` / `AGENTS.md` files for traps in the area touched.

## 4. Regressions

Answer each from the code, not from memory:

- Paths the ticket says must not change: are they absent from the diff, and does anything they read now behave differently?
- Terminal and edge states: signed out, loading, failed, cancelled, empty, missing permissions, first run.
- Ordering: does a new async step run before or after a call, event or user action it depends on?
- Side effects: does new code run more often than intended (on every render or request, in a loop, on retry)?
- Dependents: who consumed the old values (exported functions, props, API fields, test IDs, copy)? Grep them.
- New failure paths: what does the user or the caller now see?
- Security-sensitive change (auth, input, data, dependencies, infra): do the quick pass in `security-review-checklist.md` in `wyner:sec-secure-coding`, and recommend `wyner:sec-appsec-review`.

## 5. Run the real tools in the worktree

Find the project's commands with `python3 "${CLAUDE_SKILL_DIR}/../../scripts/detect_stack.py"` or its scripts (`package.json`, `Makefile`, `pyproject.toml`, …). Run the tests for the directories touched, the type check, and the linter on the changed files only. Compare any failure against the base branch before calling it pre-existing, and say which ones are.

Read CI: say which checks failed and whether the diff caused them. Failures caused by CI permissions, preview-deploy access or scanners flagging unrelated packages are not findings; name them as unrelated.

## 6. The message

Write it in English, for the PR. Use exactly this shape, counts first:

```
### **Review: <BLOCK | PASS WITH NOTES | PASS>**
Blocker: <n>
Major: <n>
Minor: <n>

<Two sentences at most: whether the PR meets the ticket, and the one thing to fix first.>

**Verified:** <One line: what was run and the result, plus what could not be verified.>

**Findings**
- [Blocker]: <what is wrong and the input or state that triggers it>. `path/to/file.ext` L<line>. <Fix.>
- [Major]: <what to change and why>. `path/to/file.ext` L<line>. <Suggested change.>
- [Minor]: <what>. `path/to/file.ext` L<line>.
- [Question]: <what needs an answer and why it matters>. `path/to/file.ext` L<line>.
```

Rules:

- Severities are only `Blocker`, `Major`, `Minor`, plus `Question`. The counts must equal the number of findings listed (questions are listed, not counted).
- Verdict: any Blocker → BLOCK; a Major or a Question that could be a Blocker → PASS WITH NOTES; otherwise PASS.
- A Blocker has a concrete failing scenario. If it cannot be reproduced or reasoned to a failure, it is a Major or a Question.
- Every finding names the file and the line, and says what to do.
- A Minor is rare and must pass three checks, and `Minor: 0` is a normal result:
  1. The author would actually change it, and leaving it costs the next reader something real.
  2. It is not required by a tool (check the formatter or linter before calling a reformatted hunk "unrelated": a change the formatter needs is not noise).
  3. It is not out of scope per the ticket, and not a taste choice (two small copies of a few lines, a type duplicated with no drift risk, where a helper could live).
  Before sending, re-read every Minor against these checks and delete the ones that fail.
- One finding per point. No praise padding, no restating the diff. Style: `writing-style.md` in `wyner:kb-ops` (answer first, short sentences, no filler).
- If a finding was not verified, say so in the same line.
- Do not include the author's pronouns. Use the author's handle or "you".
- No AI attribution in the message (no "generated by", no 🤖, no tool links). If the user asks
  you to post it, warn first: some environments (for example Claude Code on the web) append a
  "Generated by Claude Code" footer to every comment. Offer the text to paste instead.
- Replies in a thread (answering the author after the review) are one or two sentences: what is
  still needed, or that the fix is accepted. Match the thread's tone.

Reply to the user in their language, short: the verdict, the counts, the one or two things that matter, then the message block. Do not repost anything.
