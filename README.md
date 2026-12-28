# Review suite (pilot 0.4.0)

Seven language-agnostic skills that work with any capable LLM. They are
plain Markdown, plus small Python scripts that need no packages.

- `review-suite`: coordinator. Maps the flows, runs the reviewers, ranks findings,
  writes the report and the fix guide.
- `access-review`: access control, authentication and sessions.
- `logic-review`: business rules, statuses, limits, calculations, time and dates.
- `race-condition-review`: timing bugs, retries, offline sync.
- `failure-review`: error handling, half-finished work, outside services, webhooks.
- `data-review`: injection, file handling, secrets, personal data in responses and logs.
- `operations-review`: load, settings, releases, dependencies.

You can also use one reviewer alone, for example `/logic-review`.

## Outputs
1. **Report:** what is wrong, with the file, line numbers and code for each finding.
2. **Fix guide:** one repair task for each finding, with steps, code examples, a test
   and the expected result. The language follows the ASD-STE100 writing rules
   (Simplified Technical English, from aviation maintenance). It is not certified.

Both are Markdown and PDF. The PDF needs an installed Chrome, Chromium or Edge.

## Set up
First copy `skills/review-suite/references/rules-template.md` to `review/rules.md` in the
repository and write the project's rules. This matters most for useful results.

| Tool | How to use it |
|---|---|
| Claude Code | Copy the folders in `skills/` to `.claude/skills/`, then type `/review-suite` |
| Another coding agent that can read files | Copy the folders in `skills/` anywhere it can read, then ask: "Read `review-suite/SKILL.md` and follow it" |
| A chat LLM without file access | Attach `review-suite-single-file.md` and the code |

Keep the folders together, because they refer to each other. After you change a
skill, run `python3 build_single_file.py`.

Results depend on the model. It must read long code and follow many steps. A weaker model
can miss bugs or report false ones, so test it on code with known bugs first. Use only
LLMs that you are allowed to share the source code with.

It reviews the current changes by default. Ask for a full audit when you want one.
Findings support code review, QA and penetration testing; they do not replace them.
