---
name: race-condition-review
description: Review code in any language or framework for race conditions and related timing bugs, including TOCTOU, check-then-act, lost updates, write skew, double submits, webhook replays, out-of-order events and stale reads. Covers backends, web frontends and mobile apps. Use when the user asks about race conditions, concurrency, TOCTOU, double booking, overselling, duplicate charges, idempotency, double taps, retries or offline sync, or asks to review code that checks or counts something before writing it (bookings, stock, vouchers, balances, quotas, approvals).
---

# Race condition review

Find places where something can change between two steps the code treats as one.
Look for the shape of the bug, not for particular syntax or function names.

## 1. Set the scope

- Review the files, diff or feature the user named. If none was named, use the
  current diff; with no diff, start from the code that writes shared state.
- Identify the language, datastore, isolation level, and how work runs in
  parallel: threads, async tasks, processes, several servers, queue workers.
- A single-threaded runtime is not safe by default. Another request can run at
  every await, and other processes share the same database.
- For a mobile app or any client that keeps state, goes offline or retries, also
  read `references/mobile.md`. Review its backend too if the code is available.
- Review only. Change code only if the user asks for fixes.

## 2. List the invariants

Write each rule that must always hold, in plain words: "one booking per slot",
"balance never below zero", "each payment event is applied once". Take them from
code, schema, tests and docs. Mark any you inferred as assumptions.

## 3. Trace every write path

For each invariant, find every path that can break it: API, admin screens, jobs,
imports, webhooks, scripts, client retries and offline sync. For each path ask:

1. **Can this run twice at the same time?**
2. **Can it run again?** Retry, double-click, redelivery.
3. **Can it run out of order?**
4. **Can the data change after it is read and before it is used?**

| Shape | Bug |
|---|---|
| Check or count, then insert | Check-then-act (TOCTOU), phantom |
| Read a value, compute, write it back | Lost update |
| Check several rows, write a different one | Write skew |
| Side effect with no unique operation key | Double submit, replay |
| Handler assumes an earlier event arrived | Out-of-order event |
| Decision made from a cache or replica | Stale read |
| Database write plus a message or API call | Dual write |
| Lock with an expiry around long work | Expired lock |
| Check a file path, then open it | File TOCTOU, symlink race |
| Shared in-memory state used across an await or thread | Atomicity violation |
| Later UI response overwritten by an earlier one | Stale response |

This table is a starting point, not a complete list.

## 4. Try to disprove each finding

Look for protection before reporting: unique or exclusion constraints, conditional
updates, row locks, serializable isolation with retries, idempotency keys, single
consumer queues. Read migrations or the schema, not only application code.

These do NOT protect on their own:
- A transaction without a suitable lock, constraint or isolation level.
- An in-process mutex when more than one process or server runs.
- Rate limiting, or a disabled button in the UI.
- Memory-safe languages. They stop data races, not database races.
- A lock that only some write paths take.

For each remaining finding, write the exact interleaving of A and B that breaks
the invariant. If you cannot write one, do not report it as confirmed.

## 5. Recommend a fix

Read `references/fixes.md` and choose the simplest fix that covers every write
path. Show it in the project's own language and conventions. Check the syntax and
locking behaviour for its actual datastore and version; say so if unsure.

## 6. Report

In a suite run, use `../review-suite/references/report-format.md`: the invariant goes in
"Rule broken" and the interleaving in "How it fails". When you use this skill alone, lead
with the most serious and give for each finding:

- **Where:** file and line, with the code as proof (see
  `../review-suite/references/report-format.md`)
- **Invariant broken**
- **Interleaving:** numbered steps for A and B
- **Impact:** what a user or the business sees
- **Status:** *Confirmed* (reproduced), *Likely* (interleaving traced, not run) or
  *Needs checking* (depends on something not visible; name it)
- **Fix**
- **Test:** how to reproduce it

Then list the write paths checked and found safe, with the reason, and anything
not reviewed. Never state that the code is free of race conditions.

## 7. Test, when asked

Read `references/testing.md`. Send simultaneous requests only to local or staging
systems the user is authorized to test, never to production.
