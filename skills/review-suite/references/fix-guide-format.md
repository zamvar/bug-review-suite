# Fix guide format

The fix guide is the second output of a review. The report says what is wrong. The
guide tells a developer how to correct it, one task for each finding.

Its language follows the writing rules of ASD-STE100 Simplified Technical English,
the aerospace standard for maintenance instructions. Say "written to the ASD-STE100
writing rules". Do not claim compliance or certification: that needs a check against
the official dictionary, which ASD supplies free on request (asd-ste100.org).

## Before you write

- Read the current code at each cited line again.
- Find every caller of the code you will change. Include released mobile apps, which
  cannot be updated at the same time as the server.
- If a fix breaks a released client, give the order of release, or a fix that keeps
  the client in operation.
- If the fix needs a business decision, say who must decide. Do not guess.

## Guide structure

1. **Purpose and limits.** Commit reviewed. State which code examples were run, or that none were run.
2. **Tasks by platform, bug class and severity.** A count table, then the task list. Use
   the groups of the report.
3. **Order of work.** Tasks in groups for release, most urgent first. Name the tasks
   that depend on each other.
4. **Standard start and standard end.** The steps that are the same for each task:
   branch, tests, review, test environment, release, monitoring. Write them once.
5. **Tasks.** If several tasks change the same function, show the finished function once,
   in the last of these tasks, and refer to it from the others. Use the numbers and the sequence of the report: platform, then bug class,
   then severity. Put a heading before each platform and each bug class.

## Task structure

### Task 1. [High] Imperative title
- **Reason:** what is wrong, in one or two sentences
- **Files:** each file and line to change
- **Before you start:** decisions, access, related tasks. Leave out if none.
- **Procedure:** numbered steps, with a short code example after the step it belongs to
- **Test:** numbered steps
- **Result:** what you must see when the task is correct
- **If the test fails / rollback:** only when data or a release order is involved

Put a safety instruction immediately before the step it applies to:

| Label | Use for |
|---|---|
| WARNING | Loss of money, exposure of personal data, or permanent loss of data |
| CAUTION | Failure of a service or of a released client |
| NOTE | Information that helps. It never contains an instruction. |

The aviation standard uses WARNING for injury and CAUTION for damage to equipment.
This table adapts the two labels to software.

## Language rules

- One instruction in each sentence. Start with the verb: "Add", "Remove", "Set".
- If a step has a condition, put the condition first: "If the user is not the owner, ..."
- Procedure sentences: 20 words maximum. Other sentences: 25 words maximum.
- Paragraphs: 6 sentences maximum, one topic.
- Use the active voice. Use the present, the simple past or the simple future.
- Use one word for one thing in the whole guide. Do not change it for variety.
- Use a simple word that has one meaning: "do" not "perform", "make sure" not
  "ensure", "before" not "prior to", "use" not "utilize".
- Write "must" for an obligation and "can" for a possibility. Do not use "should",
  "may" or "might".
- Do not use contractions, semicolons, slang or "-ing" verb forms.
- Keep "the" and "a". Do not put more than three nouns together.
- Code names, routes, commands and product names are technical names. Use them as they
  are, in code format.
- Use a list for three or more items.

Check the text with `scripts/ste_check.py`. It finds long sentences and frequent
errors. It does not contain the official dictionary, so read the text yourself too.

## Code examples

- Use the names, framework version and style of the project.
- Show only the lines that change, with enough code to find the place.
- Mark the examples as not run, unless you ran them.
- Never include a secret, real personal data or a live address.
- Keep steps that change or remove data apart from steps that change code. Start with
  a query that only reads.
