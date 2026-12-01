# M — Maintainability

Will the next engineer understand and safely change this code.
ISO/IEC 25010:2023 **Maintainability**: MA-Modularity, MA-Reusability, MA-Analysability, MA-Modifiability, MA-Testability.

| ID | Check | Applies when | How to verify | Ref | Sev |
|---|---|---|---|---|---|
| M1 | Follows the project's conventions and the surrounding code's style | Any code change | Matches naming, layout, error and test patterns nearby; formatter/linter config respected | ISO MA-Modifiability; Google style guides | Minor |
| M2 | Units have one responsibility and manageable complexity | New or grown function, class or module | No function mixing I/O, rules and formatting; deep nesting or long branches split | CWE-1121; ISO MA-Modularity | Minor |
| M3 | No re-implementation of an existing helper | New utility-like logic | Grep for the same logic; reuse it, or explain why not | CWE-1041; ISO MA-Reusability | Minor |
| M4 | Names reveal intent; comments explain why, not what | New identifiers or comments | No vague names (`data`, `tmp`, `handle2`); non-obvious choices have a why-comment | ISO MA-Analysability | Minor |
| M5 | No dead code, debug output, commented-out code or unexplained TODO | Any code change | No `console.log`/`print` left, no unused functions, TODOs carry a ticket | CWE-561; CWE-489 | Major |
| M6 | Docs, API docs and CHANGELOG match the new behavior | User-visible, API or config change | README, OpenAPI/schema, CHANGELOG `Unreleased` updated | ISO MA-Analysability; Keep a Changelog 1.1 | Minor |

Sources: ISO/IEC 25010:2023; MITRE CWE 4.x (CISQ maintainability measures); Google style guides; Keep a Changelog 1.1.0.
