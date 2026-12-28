# Testing

A sequential test cannot show a race. Send requests together, then check the stored
data, not only the responses.

## Quick probe

Local or authorized staging only. Use test accounts and keep credentials in
environment variables. Replace the URL and body.

```bash
seq 20 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' \
  -X POST "$BASE_URL/bookings" -H "Authorization: Bearer $TEST_TOKEN" \
  -H 'Content-Type: application/json' -d '{"slot_id":1}' | sort | uniq -c
```

Then count the rows for that account or slot. More than the rule allows confirms
the race. Reset the data and repeat several times: one clean run proves little.

## Repeatable test

- Use real parallel connections to the same database engine as production. Mocks
  and a single shared test transaction hide races.
- Start workers together with a barrier.
- To make it reliable, pause between the check and the write in test code only.
- Assert the invariant on stored data, and that refused requests fail cleanly.
- Run it before the fix (it should fail) and after (it should pass).
- Also test a retry with the same idempotency key, and events in reverse order.
