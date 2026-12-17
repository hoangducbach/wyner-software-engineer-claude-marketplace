# Writing acceptance criteria

The one standard for acceptance criteria (AC) in every wyner skill: `wyner:wf-plan` writes them,
`wyner:wf-implement-feature` builds to them, `wyner:cr-*` and `wyner:qg-*` check against them.

## Contents
- The five rules
- Format
- Checking each AC against the rules
- AC or Definition of Done?
- Examples

## The five rules

| # | Rule | Why | Test it with |
|---|---|---|---|
| 1 | **State the result, not how to build it.** | The team keeps the freedom to choose the design; an AC that names a table, class or library locks the design before anyone has thought about it. | Could two different implementations both satisfy it? If only one can, it describes a solution. |
| 2 | **The result is easy to observe.** | Someone who did not write the code must be able to see it: on screen, in the API response or status code, in a file, an email, a log line or a metric an operator reads. | Name where you would look. "Internally consistent" or "handled correctly" has no place to look. |
| 3 | **Each AC can be checked even without a test.** | The AC is the contract with the person who asked; they check it by hand. Tests come later and prove it automatically. | Write the manual check in one line (click, call, look). If you can't, rewrite the AC. |
| 4 | **Only what is specific to this issue.** | Something every issue needs (tests, review, lint, docs, logs, no secrets) belongs in the Definition of Done. Repeating it hides the ACs that matter. | Would the same sentence fit another issue unchanged? Then move it to the DoD. |
| 5 | **Error cases start with "If".** | One shape for unwanted situations makes them easy to spot and easy to count, and forces a stated result for each. | Every failure, invalid input, missing permission or timeout reads `If <condition>, <observable result>.` |

## Format

List the ACs as a Markdown checklist (`- [ ]`), one result per item. Don't label them `AC1`,
`AC2`: the person checks each box by hand, and the item's own words are how tests, PRs and
reviews refer to it.

| Kind | Shape |
|---|---|
| Normal behavior | `<Who or what> <sees / gets / can> <observable result>.` or `When <trigger>, <observable result>.` |
| Error or unwanted case | `If <condition>, <observable result>.` |
| Limit or quality target | `<Result> within <number and unit>.` (only when this issue sets the number) |

Write the ACs in the language of the issue. In Vietnamese the error shape is `Nếu <điều kiện>, <kết quả>.`
and the check line is `Kiểm tra: …`.

Each AC carries a **Check** line: the manual way to observe it, without a test.

```
- [ ] A signed-in customer sees "Reorder" on each of their past orders.
  Check: sign in as a customer with 2 past orders, open Order history, see 2 buttons.
- [ ] When the customer clicks "Reorder", the cart contains the same items and quantities.
  Check: click Reorder on an order with 3 items, open the cart, compare.
- [ ] If an item is no longer sold, the cart shows the other items and the message "1 item is no longer available".
  Check: discontinue one product in admin, reorder, read the message.
```

The format follows the EARS pattern for unwanted behavior ("If <trigger>, then the system shall
<response>"), shortened, and the requirement qualities in ISO/IEC/IEEE 29148 (verifiable,
unambiguous, singular, implementation-free).

## Checking each AC against the rules

Before handing over a plan, read every AC and answer:

| Question | If no |
|---|---|
| 1. Does it name a result rather than a table, class, function, library or step? | Rewrite as the effect a person sees. |
| 2. Can I say where to look to see it? | Add the place (screen, response, email, file, metric) or rewrite. |
| 3. Is the Check line a manual step anyone could follow? | Make it concrete or rewrite the AC. |
| 4. Would this sentence be wrong for another issue? | Move it to the DoD. |
| 5. Is every failure case an `If …, …` with its own result? | Split it out and add the result. |
| One result per AC? | Split on "and" when the parts can pass or fail separately. |
| Concrete words? | Replace "fast", "user-friendly", "correctly", "properly", "etc." with the actual value or behavior. |

## AC or Definition of Done?

| Belongs in the DoD (true for every issue) | Belongs in the AC (true for this issue only) |
|---|---|
| Unit and integration tests pass | `If the coupon is expired, the total stays unchanged and "Coupon expired" is shown.` |
| Code reviewed, no Blocker | `An admin can export last month's invoices as one CSV file.` |
| Lint and type check clean | `The export finishes within 30 s for 10,000 invoices.` (this issue sets the number) |
| Errors logged, no PII in logs | `If the export fails, the admin receives an email with the reason.` |
| Docs and CHANGELOG updated | `The API returns 404 for an order that belongs to another customer.` |

The DoD lives in `checklists/definition-of-done.md` of the `wf` plugin.

## Examples

| ❌ Not an AC | Breaks rule | ✅ Rewritten |
|---|---|---|
| Add a `reorder` endpoint that copies `order_items` into `cart_items`. | 1 | When the customer clicks "Reorder", the cart contains the same items and quantities. |
| The reorder logic handles errors properly. | 2, 5 | If an item is out of stock, the cart shows the other items and "1 item is out of stock". |
| The cache is invalidated after the price changes. | 1, 2 | After an admin changes a price, the product page shows the new price within 1 minute. |
| Reorder has unit tests with 80% coverage. | 4 | (DoD) |
| No error is logged when the cart is full. | 2, 5 | If the cart already has 50 items, the customer sees "Cart is full (50 items)" and nothing is added. |
| Reorder is fast and user-friendly. | 2, 3 | The cart page opens within 2 s after clicking "Reorder" on an order of 20 items. |

## Sources

Mavin et al., "Easy Approach to Requirements Syntax (EARS)", IEEE RE 2009; ISO/IEC/IEEE
29148:2018 (requirements engineering, characteristics of individual requirements); Cohn,
*User Stories Applied* (2004); Schwaber and Sutherland, *The Scrum Guide* (2020), Definition of Done.
