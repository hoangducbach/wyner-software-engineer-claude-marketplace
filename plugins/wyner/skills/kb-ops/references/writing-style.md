# Writing style

> **Precedence:** the project's own style guide and Vale configuration win over this file.

One style for everything written for people: plans, acceptance criteria, reviews, PR
descriptions, commit messages, docs, comments and chat replies. Base: the Google developer
documentation style guide, Bottom Line Up Front (BLUF), plain language (ISO 24495-1:2023) and
the sentence limits of Simplified Technical English (ASD-STE100). Applies in English and
Vietnamese alike.

## Contents
- The rules
- Cut these words
- Before and after
- Pick the document type (Diátaxis)
- Verify with Vale

## The rules

| # | Rule | Why |
|---|---|---|
| 1 | **Answer first (BLUF).** The first sentence says the result, decision or verdict. Context and detail follow. | Most readers stop after the first lines. |
| 2 | **One idea per sentence.** At most 20 words for an instruction, 25 for a description. | Long sentences hide the subject and the action. |
| 3 | **Active voice, present tense, second person.** "Run `make test`", not "The tests should be run". | Says who does what, now. |
| 4 | **Lists and tables over paragraphs** for steps, options, comparisons and anything with three or more items. | Scannable; nothing gets lost mid-paragraph. |
| 5 | **Concrete over vague.** A number, a name, a file and line, a command. Never "fast", "properly", "some", "etc.". | The reader can act on it or check it. |
| 6 | **Say it once.** No summary of what you are about to say, no recap of what you said, no restating the question. | Repetition costs the reader time and adds nothing. |
| 7 | **The reader's words.** Use the terms the reader already uses; define a new term once, at first use. | Plain language: written for the person, not the writer. |
| 8 | **No filler, no hedging, no praise padding.** If a word can go without changing the meaning, delete it. | See the list below. |

## Cut these words

| Cut | Write instead |
|---|---|
| simply, just, easily, obviously, basically, actually, really, very, quite | (nothing) |
| please, note that, it is important to note, keep in mind that | (nothing, or a **Note:** label once) |
| in order to | to |
| is able to, has the ability to | can |
| at this point in time, currently, at the moment | now (or nothing) |
| due to the fact that | because |
| make use of, utilize | use |
| a number of | some, or the number |
| in the event that | if |
| I think, it seems, might possibly, could potentially | state it, or label it a question |
| Vietnamese: thì, là (when not needed), việc, sự, được (passive), một cách, nói chung, về cơ bản | (nothing) or an active verb |

## Before and after

| ❌ | ✅ |
|---|---|
| In order to run the tests, you will first need to make sure that the dependencies have been installed. | Install the dependencies, then run `make test`. |
| It is important to note that the API might possibly return an error in some cases. | The API returns `429` after 100 requests per minute. |
| After reviewing the changes, I found that overall the code looks quite good, but there are a few issues. | **BLOCK.** `api/order.ts:42` returns other customers' orders. |
| Việc kiểm tra quyền thì được thực hiện ở phía server. | Server kiểm tra quyền. |
| Hệ thống sẽ xử lý một cách nhanh chóng. | Trang mở trong 2 giây. |

## Pick the document type (Diátaxis)

Write one type per page; mixing them is what makes docs long.

| Type | Reader wants to | Shape |
|---|---|---|
| Tutorial | Learn by doing, first time | Numbered steps to one working result |
| How-to guide | Get a known task done | Goal in the title, then numbered steps |
| Reference | Look up a fact | Tables and lists, no narrative |
| Explanation | Understand why | Short sections, diagrams, trade-offs |

READMEs, runbooks and PR descriptions are how-to guides; ADRs and design docs are explanation;
API docs are reference.

## Verify with Vale

`wyner:kb-init` installs a `.vale.ini` (if the project has none) and the `Wyner` style in
`.vale/styles/Wyner/`: filler words, wordy phrases, hedging and sentence length. To add the
Google style too, uncomment `Packages = Google` in `.vale.ini`, run `vale sync` once, and add
`Google` to `BasedOnStyles`.

```bash
vale README.md docs/
```

Run it in CI on changed Markdown files. A Vale warning is a prompt to rewrite, not a rule to
silence; disable a rule in `.vale.ini` only with a reason.

## Sources

Google developer documentation style guide (developers.google.com/style); Microsoft Writing
Style Guide; ISO 24495-1:2023 *Plain language — Governing principles and guidelines*; ASD-STE100
*Simplified Technical English*, Issue 9; Diátaxis (diataxis.fr); Vale (vale.sh); US Army,
"BLUF" in AR 25-50 *Preparing and Managing Correspondence*.
