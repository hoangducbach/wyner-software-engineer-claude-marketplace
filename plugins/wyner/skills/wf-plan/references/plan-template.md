# Plan template

One line per item. Drop empty sections. ACs follow `acceptance-criteria.md`.

## Template

```markdown
## Plan: <title>

**Goal:** <user or business result, one line>
**Scope:** <in> · **Out:** <not in>

### Acceptance criteria
- [ ] <result>.
  Check: <manual step>
- [ ] If <condition>, <result>.
  Check: <manual step>

### Questions
- <question> — rec: <your answer> — owner: <who>
- Assumed: <assumption>

### Slices
| # | Ships | ACs (few words each) | After | Risk |
|---|---|---|---|---|
| 1 | <smallest observable piece> | <…> | — | <low / note> |

### Risks
- <auth, PII, money, migration, public API → review needed>
- Threat model / design doc / ADR: <yes or no, why>

### Ready?
<DoR items met, or what is missing>
```

## Slice rules

- **Vertical:** crosses every layer it needs and delivers 1+ AC end to end.
- **Small:** one PR, ~400 changed lines, a few days at most.
- **Ordered:** dependency first, then the riskiest.
- **Complete:** each AC in exactly one slice; a slice with no AC is scope creep.
- Name ACs by their own words, not numbers.

## Example

```markdown
## Plan: Reorder from order history

**Goal:** Customers buy a past order again without searching each item.
**Scope:** Reorder on web order history · **Out:** mobile, recurring orders

### Acceptance criteria
- [ ] A signed-in customer sees "Reorder" on each past order.
  Check: customer with 2 orders → 2 buttons.
- [ ] When the customer clicks "Reorder", the cart has the same items and quantities.
  Check: reorder a 3-item order, compare the cart.
- [ ] If an item is no longer sold, the cart adds the rest and says "1 item is no longer available".
  Check: discontinue a product, reorder, read the message.
- [ ] If the cart has items, reordered items are added, not replacing them.
  Check: 1 item in cart, reorder 2 items → 3 lines.

### Questions
- Cap or reject quantities above stock? — rec: cap — owner: product
- Assumed: today's prices, not the old order's.

### Slices
| # | Ships | ACs | After | Risk |
|---|---|---|---|---|
| 1 | Reorder adds available items | "Reorder" shown; same items; added to cart | — | Low |
| 2 | No-longer-sold message | no longer sold | 1 | Low |

### Risks
- Order lookup scoped to the signed-in customer (object-level auth).
- Threat model / ADR: no — no new service, data or trust boundary.

### Ready?
Yes. Stock-cap question does not block slice 1.
```
