---
name: access-review
description: Review code in any language or framework for access control, authentication and session bugs, such as viewing or changing another user's records (IDOR/BOLA), missing role checks, cross-tenant access, mass assignment, privilege escalation and weak token handling. Use when the user asks about authorization, permissions, roles, ownership, tenancy, sessions or data exposure between users, or asks to review endpoints, admin features, file downloads, jobs or webhooks.
---

# Access review

For every action ask: **who is asking, what are they touching, and where is that
checked on the server?** Look for the missing check, not for particular syntax.

## 1. Build the access table

From the business rules, or inferred and marked as assumptions, list for each role
which records it may see and which actions it may take. Then list every way in:
endpoints, realtime channels, file links, exports, admin tools, jobs, webhooks.

## 2. Trace each way in

Follow the request from route to data. Read the middleware, policies, query scopes
and database rules that apply to it; do not assume from their names.

1. **Identity:** is the caller authenticated, or is it public on purpose?
2. **Action:** is the role or permission the one the rule requires?
3. **Record:** is this specific record theirs, or in their branch or tenant?
4. **Fields:** can they set or receive fields they should not?

| Shape | Bug |
|---|---|
| Record loaded by an ID from the request, with no ownership check | Viewing or changing others' records |
| Logged-in check only, on a privileged action | Missing role check |
| Role is right, but the branch or tenant is not checked | Cross-tenant access |
| Request body copied into a record | Mass assignment |
| User, role, price or tenant taken from the request | Trusting the caller |
| Parent is checked, but the child ID is not tied to it | Nested record access |
| List, search, export or count without the scope the detail view has | Data leak |
| Whole record returned | Excess fields exposed |
| Check exists only in the client | No enforcement |
| One path checks, another to the same data does not | Bypass |
| Webhook or internal endpoint without verified origin | Forged request |
| Reset, invite or share link that is guessable, reusable or never expires | Token misuse |
| Session still works after logout, password change or role removal | Stale access |

This table is a starting point, not a complete list.

## 3. Try to disprove each finding

Look for a check in middleware, a policy, a scoped query, the data layer or a
gateway. Check whether the rules allow the access. These do NOT protect:

- Hiding a button or screen, or a check in the app.
- IDs that are hard to guess.
- Authentication without a check on the record.
- A check that runs after the data was returned or changed.

For each remaining finding, name two users and write the request one of them sends
and what they wrongly get. If you cannot, do not report it as confirmed.

## 4. Fix and report

Prefer a fix that is hard to forget: scope the query to the caller, use one shared
policy, deny by default, and allow only named fields. Return the same "not found"
for missing and forbidden records when existence is sensitive.

Use `../review-suite/references/report-format.md`, with code proof for each finding. Under "Checked and found safe",
list each way in with the check that protects it.

## 5. Test, when asked

Local or authorized staging only, with test accounts. For each rule, send the same
request as the owner, another user, another tenant, a lower role and nobody. Check
both the response and the stored data. Add the refused cases as permanent tests.
