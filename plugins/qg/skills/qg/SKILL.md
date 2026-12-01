---
name: qg
description: Quality Gate. One command, three modes — feature (pre-merge gate for a feature), bug (pre-merge gate for a bug fix), decide (pick one of 2–4 solution options). Fixed scales, predefined severities, every criterion mapped to ISO/IEC 25010, OWASP, CWE; returns PASS / PASS WITH NOTES / BLOCK or one decision. Advisory only.
argument-hint: "feature|bug|decide [quick|standard|strict] [+S -P \"reason\"] [--base <ref>] [--yes] [--issue <text>] [--profile <name> | --ask] [--adr]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Agent AskUserQuestion Bash(git diff *) Bash(git log *) Bash(git status *) Bash(git merge-base *) Bash(git rev-parse *)
metadata:
  author: wyner
  version: 1.0.0
---

# Quality Gate (`/qg`)

Raw arguments: `$ARGUMENTS`

QG_DIR = `${CLAUDE_SKILL_DIR}` (this skill's base directory; if the variable is not expanded,
use the base directory shown when the skill loaded). Every path below that starts with
`<QG_DIR>/` is inside it.

**Config** = `<QG_DIR>/config.yml` (plugin defaults), then `.claude/qg.yml` in the repository
if it exists: each key in the repository file replaces the default.

This session is the front: it parses, asks at most one question and gathers context. A subagent on the model for the run does the grading. The subagent cannot see this conversation or ask the user, so everything it needs goes into its prompt.

## 1. Route (strict parsing, no guessing)

1. MODE = the FIRST word of the raw arguments, lowercase. ARGS = everything after it.
2. MODE is `feature`, `bug` or `decide` → go to step 2.
3. Otherwise ask EXACTLY one AskUserQuestion, "Which Quality Gate mode?", with options `feature`, `bug`, `decide` (4–6 word description each). Most likely first, labeled "(Recommended)": `decide` if the latest messages list solution options, `bug` if the branch name or commit mentions fix or bug, else `feature`. Then treat ALL raw arguments as ARGS. Cannot ask (CI, headless) → reply "Usage: /qg feature|bug|decide [args]" and STOP.

## 2. Level (feature and bug only)

1. ARGS names `quick`, `standard` or `strict` → that level.
2. Otherwise propose one from `git diff --stat <base>...HEAD` (`<base>` = `--base`, else `base_branch` in Config; empty → `git diff --stat HEAD`). Paths only, never the full diff:
   - a path names auth, permission, session, token, key, sign, wallet, settle, refund, payment or money → **strict**
   - a migration, an API handler, a worker or config, or more than 300 changed lines → **standard**
   - otherwise → **quick** (a bug fix too, unless one of the rules above applies)
3. `--yes`, or `ask_when_no_args: false` in Config, or cannot ask → use the proposal. Otherwise ask EXACTLY one AskUserQuestion, "Quality Gate level for this change?", with a one-line reason, the proposal first labeled "(Recommended)".

## 2b. Profile (decide with `--ask` only)

ARGS has `--ask` and no `--profile` → read the profile hints in `<QG_DIR>/decide/weights.md`, pick the profile that fits the options, and ask EXACTLY one AskUserQuestion: "Feature context is <profile>?", with that profile first labeled "(Recommended)" and the 2–3 nearest profiles. Replace `--ask` in ARGS with `--profile <answer>`. Cannot ask → `--profile <your pick>`.

## 3. Context the subagent cannot see

Write ≤ 10 lines, or `none`:
- feature: the acceptance criteria or requirement stated in this conversation
- bug: the bug description and root cause stated in this conversation (`--issue` still wins)
- decide: the 2–4 options from the most recent message that lists them, verbatim, plus any option the developer leans toward

decide with fewer than 2 options → reply "Need at least 2 options to compare." and STOP.

## 4. Grade in a subagent

| Run | Model | Effort |
|---|---|---|
| quick | sonnet | low |
| standard | sonnet | medium |
| strict | opus | high |
| decide | opus | high |

Start ONE `Agent` call, `subagent_type: general-purpose`, foreground, with the model and effort from the table and this prompt (write QG_DIR as the absolute path):

```
Read <QG_DIR>/modes/<MODE>.md and follow it exactly. You run non-interactively: never ask the user.
QG_DIR=<absolute path of QG_DIR>
MODE=<MODE>
ARGS=<ARGS, with the level from step 2 for feature and bug, and --yes>
CONTEXT:
<step 3 lines>
Reply with the final output only, in the mode's exact format: start with the summary table and its header row, then the mode's sections and tables. No prose outside the format.
```

Print the subagent's reply verbatim. Add nothing. If the `Agent` call fails, say so and STOP; do not grade in this session.
