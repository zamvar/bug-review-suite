---
name: failure-review
description: Review code in any language or framework for error handling, partial failure and integration bugs, such as swallowed errors, half-finished multi-step work, missing timeouts, unsafe retries, unverified webhooks and wrong assumptions about external services. Use when the user asks about error handling, resilience, reliability, payments that succeed but are not saved, third-party APIs, webhooks, queues, jobs, file uploads or recovery, or asks what happens when something fails.
---

# Failure review

For every step ask: **if this fails, is slow, or answers something unexpected, what is
already done, and what does the user see?**

## 1. List the steps and the outside systems

For each flow, write the steps in order. Mark each one that saves data, moves money,
sends a message or calls another system: payment, email, SMS, storage, queue, partner
API, device. Note what the code assumes about each system.

## 2. Break each step

For every marked step, follow the code in these cases:

1. **It fails** with an error, before and after the other side did the work.
2. **It times out,** so nobody knows if it worked.
3. **The process stops** right after it.
4. **It answers differently:** an error with status 200, an empty body, a new status, a
   missing field, a duplicate.

| Shape | Bug |
|---|---|
| Error caught and ignored, or only logged | Silent failure, success shown to the user |
| Outside call succeeds, then the local save fails | Paid but not recorded |
| Local save, then the outside call fails with no recovery | Promised but not done |
| Several writes with no transaction | Half-saved data |
| Early return or error path that leaves a transaction or lock open | Later work lost or blocked |
| Timeout treated as a failure | Wrong refund, or done twice on retry |
| No timeout on an outside call | Request hangs, workers used up |
| Retry of an action that is not safe to repeat | Duplicate charge or message |
| Retry with no limit or delay | Makes an outage worse |
| Job fails and nobody learns of it | Lost work |
| One bad item stops the whole batch, or a rerun repeats finished items | Incomplete or duplicate batch |
| Reply used without a check of status, amount, currency or owner | Trusts a wrong or false reply |
| Webhook accepted with no signature or lookup | Forged event |
| Unknown status falls into the success branch | Wrong state |
| Message sent before the data is committed | Notice about something that did not happen |
| Failure path skips cleanup | Loading screen stays, files or connections leak |
| Security check that allows access when it fails | Fails open |

This table is a starting point, not a complete list.

## 3. Try to disprove each finding

Look for a transaction, an outbox, a scheduled reconciliation, provider idempotency, a
global error handler, framework defaults, or a queue retry policy. Read the settings: a
default timeout can be endless. These do NOT protect on their own:

- A log line that nobody watches.
- A database transaction around an outside call. It cannot undo that call.
- A retry without a stable operation key.

For each remaining finding, name the step that fails, the state of each system after it,
and how anyone would find and correct it. If you cannot, do not report it as confirmed.

## 4. Fix and report

Choose the simplest fix that leaves a known state: save the intent first with a fixed
reference, call, then record the result. Settle unknown results by asking the provider,
not by guessing. Set timeouts. Limit retries. Show the user the true state.

For concurrency and duplicate delivery see `../race-condition-review/SKILL.md`. Use
`../review-suite/references/report-format.md`, with code proof for each finding.

## 5. Test, when asked

Use a fake outside service on a local or staging system. Make it refuse, wait past the
timeout, answer twice, and answer after the caller stopped waiting. Stop the process
between two steps. Then compare the data on both sides.
