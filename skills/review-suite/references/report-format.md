# Report format

Start with one line: the number of findings by severity, and the most important
one. Then a count table by platform and bug class, then the findings.

Group the findings by platform (backend, app), then by bug class, then by severity
(High first). Put a heading before each group and number the findings in that order:

### 1. [High] Short statement of the problem
- **Where:** `path/file:line` (list both sides for a cross-app problem)
- **Class:** one of the 13 below
- **Rule broken:** quote it, or write "Assumed:" and the rule
- **How it fails:** numbered steps with specific users, requests or timing
- **Impact:** what a user or the business sees
- **Status:** Confirmed (reproduced), Likely (traced, not run) or Needs checking. If it
  depends on a live setting or a business answer, add "depends on: ..."
- **Fix:** the smallest change that covers every path, in one or two sentences. The
  steps go in the fix guide (`fix-guide-format.md`).
- **Test:** how to reproduce it

Then the proof, as a line of its own and not a list item, in the format below.

| Reviewer | Classes |
|---|---|
| access-review | Access control; Login and sessions |
| logic-review | Business logic; State and workflow; Boundaries and calculations; Time and dates |
| race-condition-review | Race conditions |
| failure-review | Error handling; Integration |
| data-review | Injection; Data exposure |
| operations-review | Resource use; Configuration and dependencies |
| contract-review | Integration, or the class that names the harm |

If two classes fit, use the one that names the harm: a response that shows hidden fields
is Data exposure, and a record that the wrong person can open is Access control.

## Proof

Every finding needs proof: file name, line numbers and the code itself. Give one block
for each step of the failure: the way in, the missing check, and the effect. When a
correct check exists elsewhere, add it as a contrast. Quote 1 to 20 lines in each block.

**Proof:** `src/orders.js:41-43` The order is loaded by number, with no owner check.

```text
  41 | app.get('/orders/:id', auth, async (req, res) => {
> 42 |   const order = await db.orders.find(req.params.id);
  43 |   res.json(order);
```

- `>` marks the lines that matter. The PDF shows them in yellow.
- Copy the lines from the file. Never write code or line numbers from memory.
- `scripts/proof.py show` makes a block. `scripts/proof.py check` compares every block
  with the source.
- Give the commit of each project at the start of the report. Write paths from the top
  folder, such as `web/routes/api.php:20`. Without Git, give the
  date and the version or a hash of the files.
- Replace a secret or real personal data with `[masked]`. Do not open credential files.
- If the proof is that something is absent, quote the place where it must be, and say
  where you searched.

## End of the report

Then, briefly:
- **Checked and found safe:** path and what protects it
- **Reviewers used:** which ran, which were skipped, and why
- **Not reviewed:** what and why
- **API calls:** when contract-review ran, its table of calls and the totals
- **Also noticed:** smaller leads, open questions, and problems outside the 13 classes

| Severity | Meaning |
|---|---|
| High | Money loss, exposure of others' data, privilege gain, or an outage from normal use |
| Medium | A business rule breaks, with limited or recoverable harm |
| Low | Minor harm |

Lower the level by one when the failure needs an unlikely condition, and say which.

Leave out style comments. With no findings, say what was checked and never claim
the code is free of bugs. Never copy secrets or real personal data into a report.
