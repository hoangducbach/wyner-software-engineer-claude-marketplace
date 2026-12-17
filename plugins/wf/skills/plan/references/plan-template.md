# Plan template

Use this shape for the plan. Keep each line short; drop sections that are empty. Acceptance
criteria follow `acceptance-criteria.md`.

## Template

```markdown
## Plan: <issue title or one-line goal>

**Goal:** <the result for the user or business, one line, no solution words>
**In scope:** <what this issue delivers>
**Out of scope:** <what it deliberately does not>

### Acceptance criteria
- [ ] <result>.
  Check: <manual step to observe it>
- [ ] If <condition>, <result>.
  Check: <manual step>

### Assumptions and questions
- Assumption: <what you assumed, so the user can correct it>
- Question: <what blocks or changes the plan> — owner: <who answers>

### Slices
| # | Slice (what ships) | Delivers | Depends on | Risk |
|---|---|---|---|---|
| 1 | <smallest piece a user or caller can observe> | <a few words from each AC it delivers> | — | <low / note> |
| 2 | <next piece> | <…> | 1 | <note> |

### Risks and checks
- <auth, personal data, migration, money, public API: the extra review it needs>
- <threat model / design doc / ADR needed: yes or no, and why>

### Ready?
<Definition of Ready "Always" items: met, or what is missing>
```

## Slice rules

- **Vertical:** each slice crosses every layer it needs (UI, API, data) and delivers at least one
  AC end to end. "Backend first, frontend later" is not a slice.
- **Small:** one reviewable PR, about 400 changed lines or less, a few days of work at most.
- **Ordered** by dependency first, then by risk: the slice that could invalidate the plan goes
  first.
- **Delivers** names each AC by a few of its own words, not by a number.
- **Every AC lands in exactly one slice.** An AC no slice delivers is a gap; a slice with no AC
  is scope creep or belongs in the DoD.

## Filled example

```markdown
## Plan: Reorder from order history

**Goal:** Customers can buy a past order again without searching for each item.
**In scope:** Reorder button on web order history; cart pre-filled from a past order.
**Out of scope:** Mobile app; scheduled or recurring orders.

### Acceptance criteria
- [ ] A signed-in customer sees "Reorder" on each of their past orders.
  Check: sign in as a customer with 2 past orders, open Order history, see 2 buttons.
- [ ] When the customer clicks "Reorder", the cart contains the same items and quantities.
  Check: reorder an order with 3 items, open the cart, compare.
- [ ] If an item is no longer sold, the cart shows the other items and "1 item is no longer available".
  Check: discontinue one product in admin, reorder, read the message.
- [ ] If the cart already holds items, the reordered items are added to them, not replacing them.
  Check: put 1 item in the cart, reorder a 2-item order, see 3 lines.

### Assumptions and questions
- Assumption: prices are today's prices, not the prices of the past order.
- Question: should quantities above current stock be capped or rejected? — owner: product

### Slices
| # | Slice (what ships) | Delivers | Depends on | Risk |
|---|---|---|---|---|
| 1 | Reorder button adds available items to the cart | "Reorder" shown; same items in cart; added to existing cart | — | Low |
| 2 | Message for items no longer sold | item no longer sold | 1 | Low |

### Risks and checks
- Order lookup must stay scoped to the signed-in customer (object-level authorization).
- No threat model or ADR needed: no new service, data or trust boundary.

### Ready?
Goal, ACs and scope written. One open question (stock cap) does not block slice 1.
```
