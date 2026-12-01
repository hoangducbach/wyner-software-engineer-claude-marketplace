---
name: kb-code
description: Wyner coding standards to look up while writing or changing code. Design principles (KISS, YAGNI, DRY, SOLID), naming, code structure, error handling, testing (unit, integration, test doubles, coverage), and language style for Python, TypeScript/JavaScript and Rust based on the Google style guides. Use when writing, editing or refactoring code, writing tests, naming things, choosing how to handle an error, or when unsure what the house style is. Not for architecture or API design (use wyner:kb-design), CI, git or docs (use wyner:kb-ops), or security rules (use wyner:sec-secure-coding).
metadata:
  author: wyner
  version: 1.0.0
---

# Coding standards (wyner:kb-code)

A lookup, not a procedure. Read only the file the current question needs, then apply it. The
project's own linter/formatter config and the style of the surrounding code win over every file
here; say so when you deviate.

Files are in `references/` next to this file (`${CLAUDE_SKILL_DIR}/references/`).

| Question | Read |
|---|---|
| Which design is simpler, when to abstract, SOLID, coupling | `references/principles.md` |
| What to call it | `references/naming.md` |
| Function and module size, layering, where code goes | `references/code-structure.md` |
| Throw, return or log; retries; error messages | `references/error-handling.md` |
| What to test, test names, doubles, flaky tests, coverage | `references/testing.md` |
| Python | `references/languages/python.md` |
| TypeScript or JavaScript | `references/languages/typescript.md` |
| Rust | `references/languages/rust.md` |

Each language file names the formatter, linter, type checker and test command to run. The
`paths:` block at the top of some files is for `/wyner:kb-init`, which copies them into a project's
`.claude/rules/` so they load automatically for matching files.

A language with no file here (Go, Java, Kotlin, C#, …): follow the project's config and that
language's Google style guide, and say which one you used.
