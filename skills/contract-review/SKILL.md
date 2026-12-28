---
name: contract-review
description: Check that a client and its backend agree, in any language or framework. Lists every API call that a mobile, web or other client makes, matches each one to the backend route that answers it, and compares address, method, login, fields, types, limits, dates, errors and paging. Also covers push messages, sockets, deep links and shared codes. Use when the user asks if the app matches the API, about app and backend integration, breaking API changes, old app versions, unused or test endpoints, or for a review of a folder that holds several related projects.
---

# Contract review

For every call ask: **does the client send what this route accepts, and can the client
handle everything this route may answer?**

A flow review follows the important paths. This one is an inventory: it covers every call,
so that a mismatch in a quiet screen is found too.

## 1. Find both sides

Best place to run it: the folder that holds all the related projects, for example `shop/`
with `shop/app/` and `shop/web/`. For each project note its role, its commit and where it
gets the server address. Several clients can use one backend: check each client.

If a side is missing, list the calls or routes you can see, mark every conclusion about the
other side *Needs checking*, and say so at the top of the report.

## 2. Make the two lists

**Calls.** Find the code that sends requests: the API wrapper, HTTP library, generated
client, GraphQL documents. Then find every use of it. Include raw requests that skip the
wrapper, uploads, web views, sockets, background jobs and addresses built from parts.

**Routes.** Read all route files with their groups, because the group adds a prefix, a
login check and limits. Use the framework's route list if the user allows running code. Note
routes that are commented out, limited to test servers, or replaced by a later route with the
same address.

Count both lists by a text search, and compare with the number you read. Explain any
difference. If you read files from a server, read them at the reviewed commit: a code search
there often covers only the default branch. In a large project, work in groups of 10 to 30
files and save the table after each group.

Commented-out calls are not rows. Keep a row for a call that no screen reaches, and mark it
*dead*. Keep a row for a call to another company, and mark it *third party*.

## 3. Match every call

Make one row for each call. If one line can reach several routes, make one row for each route:

| Call (file:line) | Method and address | Route and handler (file:line) | Login | Request | Reply | Errors | Result |
|---|---|---|---|---|---|---|---|

**Result** is one of: OK, mismatch (with every finding number that applies), dead, third
party, or not checked (with the reason). Write OK only for what you compared. If the backend
passes on a partner's reply without reading it, the reply is *not checked*.

Read the handler, its validation, its response code and the client's model. Do not judge
from names. Compare:

| Compare | Common mismatch |
|---|---|
| Address and method | Route missing, renamed, switched off, or hidden by an earlier pattern |
| Values in the address | Not encoded, wrong order, empty value gives another route |
| Login | Client sends no login where it is needed, or a guest screen calls a private route |
| Required fields | Server needs a field that the client leaves out in some path |
| Field names | Server ignores a name that it does not know, so the value is lost with no error |
| Fields left out | An update saves a missing field as empty, and deletes data that the screen never showed |
| Fixed values | Client sends a constant where the user has a choice, such as consent |
| Types and format | A decimal column read into a whole number field, text for number, `"0"` or `"false"` read as true, JSON for form data |
| Limits | Length, file size, file type or range differ, so a valid screen is refused |
| Fixed codes | Status, type or role numbers differ, or the server has a value that the client does not know |
| Reply shape | List or object, wrapper or none, renamed field, field present only for some records |
| Empty values | Server can send null or leave a field out, and the client requires it |
| Dates and money | Time zone, date format, cents or units, rounding |
| Errors | The client reads another error format or status, treats a refusal as success, shows nothing, or does not wait for the reply. Upload code often uses another library, with its own error type. A call placed before the error handler can leave a loading screen open |
| Success with a next step | A 200 reply asks for more, such as a bank check or a redirect, and the client ignores it |
| Paging | Server pages or limits, client shows the first page as if it were all |
| Calls that work together | The summary and the payment, or the list and the detail, filter or calculate in different ways |
| Rules | A price, limit or permission is checked only in the client, or differs on the two sides |

Check the other direction as well:

- **Push messages, sockets and deep links:** does the server send the names, types and codes
  that the client listens for? Which table does the number in the message belong to, and does
  the client use it for the same table? If a message is sent live and also stored in a list,
  do both have the same names? Can the push service carry the values, such as null?
- **Routes that no client calls:** list them. Report one only if it is open to customers and
  can do harm, such as a leftover test route. Others go under "Also noticed", because a
  partner, a job or an older client may use them.
- **Older clients:** released apps stay on phones. Does this backend still serve them, and
  can it refuse a version that is too old?

## 4. Try to disprove each finding

Look for a middleware that renames or fills fields, model casts, default values, a generic
parser that accepts both types, a catch that covers a missing field, and dead code: a call
that no screen reaches is not a live bug. To say that nothing calls it, search all the client
code. If you have only a part, say so and mark it *Needs checking*. Check which version of each side is live, because
two repositories are seldom released together.

If the cause is a known finding, widen that finding with the new place. Do not add a second one.

For each remaining finding, name a real value that a user can enter or a record that can
exist, what is sent, what the other side does with it, and what the user sees. Show proof
from **both** sides. If you cannot, do not report it as confirmed.

## 5. Fix and report

Fix the server first when it can accept both forms: old apps then work at once. Add new
fields, do not rename or remove them, until old versions are gone. Say which side to release
first.

Use `../review-suite/references/report-format.md`. Most findings are class Integration. Use
the class that names the harm if another fits better. Add the table of calls as an appendix,
with the totals: calls found, calls matched, mismatches, not checked, and routes that no
client calls. Never write "all calls checked" if a row is empty.

## 6. Test, when asked

Save one real-looking reply for each route, with made-up data, and let the client read it.
Send the client's request to the backend's validation on a local system. Include null values,
empty lists, an error reply and the oldest supported client.
