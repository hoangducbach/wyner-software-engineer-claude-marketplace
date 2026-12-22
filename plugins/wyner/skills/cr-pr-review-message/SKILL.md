---
name: cr-pr-review-message
description: Reviews a GitHub pull request against the ticket's acceptance criteria, then conventions and patterns, then regressions, runs the project's own checks in a throwaway worktree, and writes one GitHub review - each finding is an inline comment on its exact file and line, labelled Blocker, Should, Nit or FYI, under a short summary with counts and an Approve, Comment or Request changes verdict. Use when asked to review a PR by number or link, check a PR against a ticket, comment on a PR line by line, or write the review for a PR. Not for reviewing local uncommitted changes or a branch without a PR (use wyner:cr-peer-review) and not for security audits (use wyner:sec-appsec-review). Never edits the code, and posts only when asked.
compatibility: Claude Code with the wyner cr plugin and the GitHub CLI (gh). Uses the kb and sec plugins when installed. Needs git and python3. Never edits the code under review.
metadata:
  author: wyner
  version: 2.1.0
---

# Review a PR, line by line

The result is one GitHub review: a verdict (Approve, Comment or Request changes), a short summary,
and one inline comment per finding on the line it is about. Build it, show it, and post it only when the user asked for that ("post it",
"comment on the PR", "đăng lên PR"). Otherwise show the preview and ask once.

**Paths:** `references/…` is relative to this skill's directory (`${CLAUDE_SKILL_DIR}`). `scripts/…` and `skills/…` are relative to the plugin root, `${CLAUDE_SKILL_DIR}/../..`. A name like `wyner:kb-code` is a skill in another wyner plugin: load it with the Skill tool; if it is not installed, use the project's conventions and say so.

Labels, severities and verdict follow `skills/cr-peer-review/references/severity-levels.md`. Read it before labelling a finding; use the labels from its "Labels on a pull request" section.

## Inputs

- The PR number or link. Missing → ask for it.
- The ticket text (acceptance criteria and scope). Missing → use the PR description as the intent, and say so in **Verified**.

## 1. Gather

- `gh pr view <n> --json title,headRefName,baseRefName,author,isDraft,body,commits,reviews,comments` and `gh pr checks <n>`.
- Read the review threads already on the PR (`gh api --paginate repos/<owner>/<repo>/pulls/<n>/comments`). Do not raise a point someone has already raised.
- Note the head SHA (`gh pr view <n> --json headRefOid`). The review is tied to that commit.
- `gh pr diff <n> > <scratchpad>/pr.diff`. Read every non-test hunk, then the tests.
- Review in a throwaway worktree, not the user's checkout: `git fetch origin pull/<n>/head:pr-<n>`, `git worktree add <scratchpad>/pr<n> pr-<n>`. If the project's tools need installed dependencies, link or install them in the worktree (for example symlink `node_modules` from the main checkout) and say which you did. Remove the worktree and the local `pr-<n>` branch when done.
- Line numbers in findings are the PR head's, not the base branch's. Take them from the worktree (`grep -n`, `sed -n`).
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
- Repeated glue across call sites is a Should only when the copies can drift apart; otherwise leave it.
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

## 6. Write the findings

Save them as `<scratchpad>/findings.json`, in English:

```json
{
  "commit": "<head SHA you reviewed>",
  "summary": "<Two sentences at most: whether the PR meets the ticket, and the one thing to fix first.>",
  "verified": "<One line: what ran and the result, plus what could not be verified.>",
  "findings": [
    {"label": "Blocker", "path": "src/orders.ts", "line": 42, "code": "findById(id)",
     "body": "Any signed-in user can read any order by changing the id. Filter by `customerId` too, and add a test where user B asks for user A's order."}
  ]
}
```

**Where a comment goes**

- One finding, one comment, on the line that must change. For a block, add `start_line`; `line` is its last line.
- `code` quotes text from that line. The script refuses the finding when the line reads something else.
- For a removed line, set `"side": "LEFT"` and use the old file's line number.
- The same problem in several places: comment on the first one and name the others in the text.
- Something missing (a call site, a test): comment on the closest changed line it relates to. When there is none, leave out `line`, or `path` too; the finding then goes in the summary.
- A line the PR did not touch cannot take a comment. The script moves that finding to the summary with a link.

**What a comment says**

- What is wrong, the input or state that triggers it, then the fix. Three sentences at most. Leave out the label and the file name: the script adds the label and GitHub shows the file.
- When the fix replaces exactly the commented lines, add a GitHub `suggestion` block so the author can apply it in one click.
- One label per finding. A finding you did not verify says so.
- A **Blocker** has a concrete failing scenario. Without one it is a Should.
- Not sure something is a problem? Settle it from the code, the ticket or a test run first. Still open: make it a Should that says what breaks if the assumption is wrong and what to confirm. If nothing would break, leave it out.
- A **Nit** is rare and must pass three checks; `Nit: 0` is a normal result:
  1. The author would actually change it, and leaving it costs the next reader something real.
  2. No tool requires it (check the formatter or linter before calling a reformatted hunk "unrelated": a change the formatter needs is not noise).
  3. It is not a taste choice (two small copies of a few lines, a type duplicated with no drift risk, where a helper could live).
- An **FYI** is a real problem that this PR neither causes nor worsens. Two at most.
- No praise padding, no restating the diff, no pronouns for the author: use the handle or "you". Style: `writing-style.md` in `wyner:kb-ops`.
- No AI attribution (no "generated by", no 🤖, no tool links).

**Verdict**

The labels decide the verdict, and the verdict is the state GitHub records:

| Findings | Verdict |
|---|---|
| Any Blocker | **Request changes** |
| No Blocker, at least one Should | **Comment** |
| Only Nit or FYI, or nothing | **Approve** |

Before building, re-read every finding and delete each one that fails these rules.

## 7. Build, show, post

1. Build it. The script checks every line against the PR's diff, works out the counts and the verdict, and prints a preview. It never posts.

   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../../scripts/build_review.py" <n> <scratchpad>/findings.json
   ```

   If it refuses, fix the findings it names. If the PR moved, review the new commits first. Never work around it by posting comments one at a time.
2. Show the user the preview.
3. When the user asked to post, run the `gh api` command the script printed, once. It sends one review, so the author gets one notification. Give the user the link it returns.

- The verdict is sent as the review state. An Approve can unlock the merge: before sending one, name it to the user and get a yes, unless they already asked you to approve.
- On the user's own PR GitHub accepts only Comment. The script sends it as one; the summary still shows the verdict.
- Some environments (for example Claude Code on the web) append a "Generated by Claude Code" footer to everything they post. Say so before posting, and offer the text to paste instead.
- If posting fails, read the PR's reviews before trying again, so nothing is posted twice.
- Replies in a thread (answering the author after the review) are one or two sentences: what is still needed, or that the fix is accepted. Reply in that thread, not in a new comment.

Reply to the user in their language, short: the verdict, the counts, the one or two things that matter, then the preview or the link.
