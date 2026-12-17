# Acceptance criteria

The one AC standard for every wyner skill: `wyner:wf-plan` writes them, `wyner:wf-implement-feature` builds
to them, `wyner:cr-*` and `wyner:qg-*` check against them.

## The five rules

| # | Rule | Test |
|---|---|---|
| 1 | Result, not implementation. Naming a table or class locks the design. | Could two implementations satisfy it? |
| 2 | Observable: screen, response, file, email, log, metric. | Can you say where to look? |
| 3 | Checkable by hand, without a test. | Is there a one-line `Check:`? |
| 4 | Specific to this issue. Generic items hide the ones that matter. | Would it fit another issue unchanged? → DoD. |
| 5 | Errors start with "If". | Every failure reads `If <condition>, <result>.` |

## Format

A Markdown checklist, one result per item, one line each (about 15 words). No `AC1`, `AC2`:
the item's own words are its name.

| Kind | Shape |
|---|---|
| Normal | `<Who> <sees / gets / can> <result>.` or `When <trigger>, <result>.` |
| Error | `If <condition>, <result>.` |
| Limit | `<Result> within <number unit>.` (only if the issue sets it) |

Write in the issue's language. Vietnamese: `Nếu <điều kiện>, <kết quả>.` and `Kiểm tra: …`.

```
- [ ] A signed-in customer sees "Reorder" on each past order.
  Check: customer with 2 orders → Order history shows 2 buttons.
- [ ] When the customer clicks "Reorder", the cart has the same items and quantities.
  Check: reorder a 3-item order, compare the cart.
- [ ] If an item is no longer sold, the cart adds the rest and says "1 item is no longer available".
  Check: discontinue a product in admin, reorder, read the message.
```

Based on EARS (unwanted-behavior pattern, shortened) and ISO/IEC/IEEE 29148 (verifiable,
unambiguous, singular, implementation-free).

## Before handing over

| Check | If not |
|---|---|
| Names a result, not a table, class, library or step | Rewrite as the visible effect |
| Says where to look | Add the place or rewrite |
| Check line is a concrete manual step | Make it concrete |
| Wrong for any other issue | Else move to the DoD |
| Each failure is its own `If …` | Split it out |
| One result | Split on "and" when parts pass or fail separately |
| Concrete words | Replace "fast", "properly", "user-friendly", "etc." with values |
| One line | Cut words; move detail to the Check |

## AC or DoD?

DoD (`checklists/definition-of-done.md` in `wf`): tests pass, reviewed, lint clean, errors
logged, docs updated. Anything true for every issue.

AC: true for this issue only, e.g. `If the coupon is expired, the total is unchanged and
"Coupon expired" shows.`

## Examples

| ❌ | Rule | ✅ |
|---|---|---|
| Add a `reorder` endpoint copying `order_items` to `cart_items`. | 1 | When the customer clicks "Reorder", the cart has the same items. |
| Reorder handles errors properly. | 2, 5 | If an item is out of stock, the cart adds the rest and says so. |
| Cache is invalidated after a price change. | 1, 2 | After a price change, the product page shows it within 1 min. |
| Reorder has 80% test coverage. | 4 | (DoD) |
| Reorder is fast and user-friendly. | 2, 3 | The cart opens within 2 s after reordering 20 items. |

## Sources

Mavin et al., "Easy Approach to Requirements Syntax (EARS)", IEEE RE 2009; ISO/IEC/IEEE
29148:2018; Cohn, *User Stories Applied* (2004); *The Scrum Guide* (2020), Definition of Done.
