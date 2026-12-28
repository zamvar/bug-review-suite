# Mobile and other client apps

Applies to any client that keeps state, goes offline or retries: native,
cross-platform, desktop or web. Look for the shape, then use the project's own
lifecycle, storage and concurrency tools.

## Split the responsibility

- **Server:** enforces shared rules (one booking per slot, balance, stock). Other
  devices, old app versions and direct API calls bypass anything the app checks.
- **Client:** avoids duplicate actions, sends stable operation keys, handles
  conflicts, and keeps its own state consistent.

If the server code is not available, mark its protection as *Needs checking* and
name the endpoint. A disabled button is never the fix for a shared rule.

## What to look for

| Shape | What goes wrong | Usual fix |
|---|---|---|
| Action can fire again before the first finishes | Double submit | Set an in-flight guard before the first async step, plus an idempotency key |
| Retry after a timeout | The first attempt had succeeded, so it applies twice | Reuse the same key for every retry |
| Offline queue replayed | Duplicate or out-of-order actions | Stable key per action, one queue runner, ordering where actions depend on each other |
| Offline edit overwrites newer data | Lost update | Send the version it was based on; the server rejects a mismatch |
| Several requests hit an expired token | Competing refreshes, unexpected logout | One shared refresh that the others wait for |
| Logout or account switch during a request | Old user's data saved or shown for the new user | Cancel requests, tie results to the session, check before saving |
| Slow earlier response arrives last | Stale response | Cancel it, or ignore all but the latest request |
| Result arrives after the screen is gone | Crash, or update to the wrong screen | Tie work to the screen's lifetime; put work that must finish in a longer-lived owner |
| Push, polling and refresh deliver one event | Handled twice, or older data wins | Deduplicate by event ID and compare versions |
| Background task and open app both write | Lost update, corrupt file | Storage transactions, or a single writer |
| App closed between a server success and the local save | App and server disagree | Save the pending action first, then reconcile on next launch |
| Purchase or payment callback delivered again | Granted twice, or never | Verify and grant on the server by transaction ID; finish it only after the grant |
| Permission or device state checked, then used later | TOCTOU | Handle failure at the moment of use |
| Two startup tasks both initialize or migrate | Double initialization | One shared initialization that callers wait for |

## Idempotency keys on the client

- Create the key once per user action, not once per request.
- Save it with the pending action before sending if the action must survive the
  app closing. Reuse it until the outcome is known.
- A new, intentional action gets a new key.
- It works only if the server stores and enforces the key. Check that it does.

## Testing

Ask for these on a test build and staging server. Check the stored server data as
well as the screen.

1. Double-tap and rapidly tap each action that writes.
2. Drop the response after the server commits, then let the app retry.
3. Go offline, queue actions, reconnect, and interrupt the sync.
4. Close the app mid-request, then reopen it.
5. Leave the screen, rotate, or background the app mid-request.
6. Expire the token, then trigger several requests together.
7. Log out or switch accounts mid-request.
8. Delay an earlier response so it arrives after a later one.
9. Use one account on two devices at once.
10. Deliver the same push or event twice, and in reverse order.

In automated tests, control the timing with a fake server that holds and releases
responses. Fixed sleeps make these tests unreliable.
