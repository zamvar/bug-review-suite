---
name: data-review
description: Review code in any language or framework for injection and data exposure, including SQL, command, template and path injection, cross-site scripting, unsafe file uploads, server-side request forgery, secrets in code, personal data in responses, logs, exports, URLs or device storage, and weak encryption. Use when the user asks about input validation, sanitization, injection, XSS, file handling, privacy, personal data, logging, encryption, secrets or data leaks.
---

# Data review

Follow data in two directions. **In: can this input become a command, code or an
address? Out: does this place show or keep more than it needs?**

## 1. List sources, sinks and sensitive data

- **Sources:** request fields, headers, URLs, file names and contents, webhooks, imports,
  messages, deep links, QR codes, and stored text that came from a user.
- **Sinks:** queries, shell commands, HTML, templates, file paths, outgoing URLs,
  redirects, spreadsheets, code evaluation, deserialization, prompts for an LLM.
- **Sensitive data:** passwords, tokens, keys, card data, identity documents, health,
  location, contact details, and anything the project's privacy rules name.

## 2. Input to sink

Follow each source to each sink it can reach. Look for the point where data and command
become one text.

| Shape | Bug |
|---|---|
| Input joined into a query, also in sort, column or raw parts | SQL or NoSQL injection |
| Input in a shell command | Command injection |
| Input shown as HTML, or framework escaping switched off | Cross-site scripting |
| Input as a template or evaluated code | Code execution |
| Input in a file path or archive entry name | Reading or writing other files |
| Server fetches an address from the caller | Server-side request forgery |
| Redirect to an address from the caller | Phishing through a trusted site |
| Upload trusted by its extension or declared type | Harmful file stored or run |
| Untrusted data deserialized into objects | Code execution, changed state |
| User text exported to a spreadsheet, starting with `=`, `+`, `-` or `@` | Formula injection |

## 3. Data to exit

Check responses, errors, logs, analytics, crash reports, exports, emails, URLs, caches,
backups, public storage, notifications and device storage.

| Shape | Bug |
|---|---|
| Whole record or model returned | Hidden fields exposed |
| Different answer for a known and unknown account | Account discovery |
| Password, token or request body written to a log | Secret in logs |
| Secret in source code or in an app or browser bundle | Anyone can extract it |
| Secret or personal data in a URL | Kept in logs and history |
| File in public storage, or with a name that can be guessed | Open documents |
| Detailed error or debug page sent to users | Internal details exposed |
| Password stored with a fast or no hash, or home-made encryption | Easy to recover |
| Certificate check switched off | Traffic can be read |
| Data kept with no purpose or end date, or left after deletion | Privacy problem |
| Shared cache holds a personal response | One user's data shown to another |

These tables are a starting point, not a complete list.

## 4. Try to disprove each finding

Look for bound parameters, framework escaping, an allowlist, a type cast or a safe path
check **on that path**. Check that the source can be controlled and by whom. These do NOT
protect: removing a few bad characters, checks in the client only, a firewall alone, and
encoding made for a different sink.

For each remaining finding, give a harmless example input and what the sink receives, or
the exact field and place where the data shows. If you cannot, do not report it as
confirmed.

## 5. Handle what you find with care

- Do not open credential files. Name the file and say that nobody read it.
- Never copy a secret or real personal data into the report. Write `[masked]`.
- A secret in source code or in a released app is public. Advise replacement first, then
  removal. Deleting it from the newest version is not enough.
- Never try a found secret.
- For likely exposure of real personal data, advise the user to tell the person
  responsible for security or privacy at once. The privacy law that applies can set a
  short time limit.

## 6. Fix and report

Prefer the fix that keeps data and command apart: bound parameters, argument lists,
automatic escaping, allowlists, generated file names. Return named fields only. Use
`../review-suite/references/report-format.md`, with code proof for each finding.

For who may see a record, see `../access-review/SKILL.md`.

## 7. Test, when asked

Local or authorized staging only, with harmless values and made-up data. Search logs,
responses and the built app for a known test value.
