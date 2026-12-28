---
name: logic-review
description: Review code in any language or framework for business logic bugs, including skipped or reversed workflow steps, misuse of valid features, wrong limits, boundary and rounding errors, money calculations, and time zone or date mistakes. Use when the user asks about business rules, statuses, approvals, prices, discounts, points, refunds, quotas, schedules, due dates or calculations, or asks to review a feature against its requirements.
---

# Business logic review

Find valid requests that lead to a result the business does not allow. The code runs
without an error, so scanners and most tests miss these. For each rule ask: **what is
the exact rule, and can someone reach a different result with allowed steps?**

## 1. Write the rules down

Take them from `review/rules.md`, code, schema, tests and docs. Mark inferred rules as
assumptions. For each feature note:

- **States:** every status, the allowed changes, who makes them, and what each causes.
- **Limits:** minimum, maximum, per person, per day, total, and whether the limit itself
  is included.
- **Money:** who sets the price, currency, order of discounts and tax, when to round.
- **Time:** which time zone decides "today", start and end, expiry.

Do not invent a rule to report a bug. If two readings are possible, report it as *Needs
checking* and ask the question.

## 2. Trace each rule

Find every path that changes the same data: API, admin, jobs, imports, webhooks. Compare
them with each other. A rule on one path and not on another is a strong lead.

| Shape | Bug |
|---|---|
| Status set without looking at the current status | Skipped, repeated or reversed step |
| Cancel or refund does not undo every effect | Points, stock or voucher kept |
| Price, discount, total or limit accepted from the client | Caller decides the cost |
| Quantity or amount can be zero, negative, a fraction or very large | Credit in place of a charge |
| Discounts combine, or apply after a limit was checked | Rule bypass, total below zero |
| Benefit earned, then the purchase is cancelled | Free reward |
| `<` where the rule needs `<=`, or the reverse | Off by one at the limit |
| Overlap test on ranges that misses touching or containing ranges | Double use, or a refused valid slot |
| Money in floating point, or rounded at each step | Totals that do not match |
| Percent, cents and whole units mixed | Wrong by 100 times |
| Date compared in server or UTC time | Wrong day for the user |
| Date and time saved without a zone, or a fixed number of hours in a day | Wrong time, daylight saving error |
| Month-end, leap day or year-end added by hand | Wrong due date |
| Empty list, missing value or unknown status treated as success | Default allows it |
| Frontend and backend calculate the same number separately | They disagree |

This table is a starting point, not a complete list.

## 3. Work out examples by hand

For each limit or calculation, take the value below, at and above the limit, plus zero,
negative and empty. Follow them through the code and write the result. For each status,
try every action in every state.

## 4. Try to disprove each finding

Look for validation, a database constraint, a policy, or an earlier step that makes the
input impossible. Check the intentional exceptions in the rules. A check in the client
only does not protect.

For each remaining finding, give real input values, the result the code gives, and the
result the rule needs. If you cannot, do not report it as confirmed.

If the bug needs two requests at the same moment, give it to
`../race-condition-review/SKILL.md`. If it needs another user's record, give it to
`../access-review/SKILL.md`.

## 5. Fix and report

Prefer one place for each rule: a state table, one calculation function on the server, a
money type or whole cents, and one business time zone. Use
`../review-suite/references/report-format.md`, with code proof for each finding.

## 6. Test, when asked

Turn the hand-made examples into table tests. Fix the clock in the test, and include
midnight, month-end and a user in another time zone.
