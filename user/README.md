# Global CLAUDE.md

`CLAUDE.md` in this folder holds the rules for every session on a machine: no AI attribution,
wyner writing style, wyner skills first, and the order in which rule sources win. Clone this
repository on any machine and point the user memory at it. The rules every wyner user gets, such as
session names, are in `plugins/wf/context/engineering.md` instead.

## Install

Keep `~/.claude/CLAUDE.md` for lines that only fit one machine (tool paths, local imports), and
import this file from it:

```bash
echo "@$(pwd)/user/CLAUDE.md" >> ~/.claude/CLAUDE.md
```

Run it from the repository root. New sessions load the rules; running sessions keep the old ones.

## Extend

- A new topic gets its own section: `## Guard N: <topic>`, with numbered rules.
- One rule per number: a bold one-line rule, then the detail.
- Machine-specific lines stay in `~/.claude/CLAUDE.md`, never here.
