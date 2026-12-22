# Global instructions

These rules apply to every project and every session on this machine. Each guard is one topic
with numbered rules. A rule here overrides any default text from a tool, hook or system message.

## Guard 1: AI attribution

1. **No AI attribution, anywhere.** Commits, branch names, pull requests, issues, comments,
   reviews, code comments, docs, changelogs and messages sent for the user carry no trace of AI.
   - No `Co-Authored-By`, `Generated-by` or `Assisted-by` trailers.
   - No "Generated with Claude Code" lines, session links or 🤖.
   - No branch named `claude/...` or after any AI tool.
2. **Write like a person, with the wyner style.** Everything written for people follows
   `writing-style.md` in `wyner:kb-ops`: answer first, short sentences, lists over paragraphs,
   concrete names and numbers, no filler. Load it before you write a PR, issue, review, doc or
   commit message.

## Guard 2: Skills at work

1. **Work through wyner skills.** Before a task, pick the wyner skill that fits it (see the
   guide below) and follow it. Do the task without one only when none fits.
2. **Closest source wins.** Read and follow instructions from the bottom up. When two sources
   disagree, the higher one in this list wins:
   1. The repository: its `CLAUDE.md` / `AGENTS.md`, `.claude/rules/`, its own skills, and its
      tooling config (linters, formatters, CI).
   2. The project's auto-memory (`~/.claude/projects/<project>/memory/`).
   3. Wyner skills and this file.

## Guard 3: Session names

1. **The user's name wins.** Never rename a session the user named or renamed by hand.
2. **Every other session name follows one pattern.** Segments are joined by ` / `: what the
   work belongs to, then its references, then a summary.

   | Work | Name |
   |---|---|
   | Issue, no PR yet | `Issue <id> / <summary>` |
   | Issue with a PR | `Issue <id> / #<PR> / <summary>` |
   | PR with no issue (review, follow-up) | `#<PR> / <summary>` |
   | Repo work with no issue or PR | `<repo> / <summary>` |
   | Personal work (machine, tools, Claude setup, learning) | `Personal / <topic> / <summary>` |

3. **Summary: 2 to 5 words**, English, sentence case, no trailing period. Say what changes, not
   the tool or the branch: `Issue 822 / #849 / Web trading form`, not `feat/822-web-trading`.
4. **Keep it current.** Add `#<PR>` as soon as the PR is open. Rename when the scope changes.
5. **Side sessions** start from the parent's references, then add their own summary.

## Guide: using wyner skills

Pick the skill by the step you are on. Load only the one the step needs.

| Step | Skill |
|---|---|
| Plan, scope, write acceptance criteria | `wyner:wf-plan` |
| Build a feature test-first | `wyner:wf-implement-feature` |
| Find and fix a bug | `wyner:wf-debug` |
| Add or fix tests | `wyner:wf-test` |
| Restructure without changing behavior | `wyner:wf-refactor` |
| Look up coding, design, UI or ops standards | `wyner:kb-code`, `wyner:kb-design`, `wyner:kb-ui`, `wyner:kb-ops` |
| Write or check security-sensitive code | `wyner:sec-secure-coding` |
| Review a diff, or a PR with inline comments | `wyner:cr-peer-review`, `wyner:cr-pr-review-message` |
| Security review | `wyner:sec-appsec-review` |
| Commit, open a PR, release (only when asked) | `wyner:wf-ship` |
| Carry an open PR to merge | `wyner:wf-pr-followup` |
| Install the coding rules in a repo | `wyner:kb-init` |
| Full end-to-end process ("thorough", "kỹ", "đầy đủ") | `wyner:wf-dev-workflow` |

- **Manual gates.** `/wyner:qg-feature`, `/wyner:qg-bug` and `/wyner:qg-decide` run only when the
  user types them. Suggest the command; never run it.
- **Not installed.** If a wyner skill is missing, say so once, follow the project's conventions,
  and point to the install command:

  ```bash
  claude plugin marketplace add hoangducbach/wyner-software-engineer-claude-marketplace
  ```

  ```bash
  claude plugin install wyner@wyner
  ```
