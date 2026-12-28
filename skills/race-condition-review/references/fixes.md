# Fixes

Prefer the first that fits. The database is usually the only place all writers meet.

1. **Constraint.** Unique index, exclusion constraint or check constraint. Covers
   every write path. Handle the violation as a normal "already taken" response.
   Decide how cancelled or soft-deleted rows affect uniqueness.
2. **Atomic conditional write.** Check and change in one statement, then check the
   affected row count. Zero rows means the rule refused it.
   `UPDATE items SET stock = stock - 1 WHERE id = ? AND stock > 0`
3. **Pessimistic lock.** In one transaction: lock a row that always exists (the
   customer, the barber), then check, then write. Locking only the rows you count
   may lock nothing when there are none. Every write path must take the same lock.
4. **Optimistic lock.** Add a version column and update only where the version still
   matches. Retry or report a conflict on zero rows. Best when conflicts are rare.
5. **Serializable isolation.** Useful for write skew. The caller must retry the whole
   transaction on a serialization failure.

| Problem | Fix |
|---|---|
| Double submit, webhook replay | Idempotency key with a unique index, saved in the same transaction as the effect |
| Out-of-order events | Version or sequence check, or refetch current state |
| Database write plus message | Transactional outbox and idempotent consumers |
| Expired distributed lock | Fencing token checked by the resource being written |
| Stale cache or replica | Repeat the check on the primary, inside the write |
| File check then open | Open once and work on the handle; create exclusively |
| Shared memory across await or threads | Mutex around the whole check and write, or a single owner |
| Stale UI response | Cancel the earlier request or ignore outdated responses |

## Watch for

- **Deadlocks:** lock in a consistent order, keep transactions short, retry.
- **Slow calls under a lock:** do not call external APIs while holding one.
- **Existing bad data:** clean up duplicates before adding a unique index.
