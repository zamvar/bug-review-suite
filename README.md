# Bug Review Suite

Code review skills for AI coding assistants. They check a repository for 13 classes of
bugs, show the code that proves each finding, and write a guide on how to fix it.

They work with any programming language, and with any capable LLM. They are Markdown
instructions plus three small Python scripts that need no packages. This is not an
automatic scanner: the LLM reads your code and does the review.

> **Status: pilot (0.5.0).** Expect some missed bugs and some false alarms.

## Contents
- [What it checks](#what-it-checks)
- [Quick start](#quick-start)
- [How to ask for a review](#how-to-ask-for-a-review)
- [What you get](#what-you-get)
- [Write your business rules](#write-your-business-rules)
- [Privacy and safety](#privacy-and-safety)
- [Limits](#limits)
- [Change or extend it](#change-or-extend-it)

## What it checks

| Skill | Bug classes | Example |
|---|---|---|
| `access-review` | Access control; login and sessions | Changing the number in the address opens another customer's order |
| `logic-review` | Business logic; state and workflow; boundaries and calculations; time and dates | A cancelled order can be cancelled again, and adds stock each time |
| `race-condition-review` | Race conditions | Two people book the last slot at the same moment |
| `failure-review` | Error handling; integration | A payment times out, the order is cancelled, but the customer was charged |
| `data-review` | Injection; data exposure | A search field reaches the database as a command |
| `operations-review` | Resource use; configuration and dependencies | An admin list loads every order, with extra queries for each row |
| `contract-review` | Integration between the client and the backend | The app sends a price of 367.5, but the server accepts only whole numbers |

`review-suite` is the coordinator. It maps the important flows across the backend, web
and mobile code, runs the reviewers that apply, merges duplicates and ranks the results.

`contract-review` lists **every** API call of each client and compares it with the backend route
that answers it: address, login, fields, types, limits, errors and reply. The other reviewers
follow only the important flows.

## Quick start

### Put related projects in one folder

**Recommended:** run the review from the folder that holds all the projects of one product.
Then the reviewers can follow a problem from the app to the backend.

```text
shop/                  run it here
├── app/               for example Flutter
├── web/               backend and dashboard
├── review/rules.md    one set of business rules
└── .claude/skills/    the skills
```

The projects can be separate Git repositories. The top folder does not have to be one. Check
out the version you want to review in each project, for example the version in production.
One project or a monorepo works too: use its own folder as the top folder.

### Claude Code

Run these in the top folder:

```bash
git clone https://github.com/zamvar/bug-review-suite.git /tmp/bug-review-suite
```

```bash
mkdir -p .claude/skills && cp -r /tmp/bug-review-suite/skills/* .claude/skills/
```

```bash
mkdir -p review && [ -e review/rules.md ] || cp .claude/skills/review-suite/references/rules-template.md review/rules.md
```

Fill in `review/rules.md`, start Claude Code in the top folder, and type `/review-suite`.

### Other tools

| Tool | What to do |
|---|---|
| A coding agent that can read files | Copy the folders in `skills/` to a place it can read. Then ask: "Read `review-suite/SKILL.md` and follow it." |
| A chat LLM with no file access | Attach `review-suite-single-file.md` and the code to review. |

Keep the skill folders together, because they refer to each other.

**Needed:** Python 3 for the checks, and Chrome, Chromium or Edge for the PDFs. Without
a browser you get an HTML file that you can print to PDF. Without Python the review still
works, but its output is not checked by the scripts.

## How to ask for a review

It reviews your current changes unless you ask for more.

| You want | Ask |
|---|---|
| A check of your current changes | `/review-suite` |
| Everything in the folder | `/review-suite do a full audit of all projects` |
| Only the match between app and backend | `/contract-review compare every API call of app with web` |
| One feature | `/review-suite review the checkout flow, from the app to the database` |
| One kind of bug | `/race-condition-review review the booking code` |
| The report without the fix guide | `/review-suite report only` |

## What you get

1. **A report**, grouped by platform, then bug class, then severity.
2. **A fix guide**, with one repair task for each finding: the steps, code examples, a
   test and the expected result.

Both come as Markdown and PDF. A finding looks like this (shortened, made-up code):

> ### 1. [High] Any customer can open another customer's order
> - **Where:** `src/orders.js:42`
> - **Class:** Access control
> - **Rule broken:** Customers see their own orders only.
> - **How it fails:** 1. Ana signs in. 2. Ana changes the order number in the address.
>   3. The server returns Ben's order.
> - **Status:** Likely
> - **Fix:** Load the order by its number and the signed-in customer.
>
> **Proof:** `src/orders.js:41-43` The order is loaded by number, with no owner check.
>
> ```text
>   41 | app.get('/orders/:id', auth, async (req, res) => {
> > 42 |   const order = await db.orders.find(req.params.id);
>   43 |   res.json(order);
> ```

A script compares every quoted line with the source, so a finding with wrong line numbers
or invented code fails the check. Each finding has a status:

- **Confirmed:** the problem was reproduced.
- **Likely:** the full path was traced in the code, but not run.
- **Needs checking:** it depends on something the reviewer could not see.

The fix guide follows the writing rules of ASD-STE100 Simplified Technical English, which
comes from aviation maintenance. It is not certified against that standard.

## Write your business rules

This step improves the results the most. The reviewer cannot know that a customer may have
one active booking, or that only managers approve refunds, unless you say so. Put short
rules that can be broken in `review/rules.md`:

```markdown
## Limits
- One active booking per customer.

## Money
- Only managers approve refunds.

## Intentional exceptions
- The list of open slots is public.
```

Without this file, the reviewer works out the rules from the code and marks them
"Assumed".

## Privacy and safety

- The skills themselves send nothing online. **Your LLM provider receives the code it
  reads,** so use only a provider that you are allowed to share that code with.
- A review does not change your project. It tells the LLM not to open credential files, and
  to replace secrets and personal data with `[masked]`. These are instructions, not a
  guarantee, so limit what the tool can access and read the report before you share it.
- A report describes real weaknesses. Keep it private until they are fixed.

## Limits

- It supports code review, QA and penetration testing. It does not replace them.
- Results change between runs and between models. A weaker model finds less.
- It was tested only with Claude, on small sample projects made for the test. In the latest
  test it found 15 of 15 planted bugs with no false alarms. That is an easy test: the same
  author wrote the bugs and the skills.
- It does not check packages against a vulnerability database. Use an audit tool too.

Before you depend on it, try it on old code where you already know the bugs.

## Change or extend it

```text
skills/
├── review-suite/            coordinator
│   ├── SKILL.md
│   ├── references/          rules template, report format, fix guide format
│   └── scripts/
│       ├── proof.py         compares quoted code with the source
│       ├── ste_check.py     checks the language of the fix guide
│       └── make_pdf.py      makes the PDFs
├── access-review/
├── logic-review/
├── race-condition-review/   also has mobile, fixes and testing references
├── failure-review/
├── data-review/
├── operations-review/
└── contract-review/
```

To add a reviewer, create a folder with a `SKILL.md`, add it to the table in
`review-suite/SKILL.md`, and add its classes to `report-format.md`. After any change to a
skill, add new files to the list in `build_single_file.py` and run:

```bash
python3 build_single_file.py
```
