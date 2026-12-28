---
name: operations-review
description: Review code and configuration in any language or framework for problems that appear in production, including slow or repeated queries, missing pagination or indexes, memory growth, blocking work, queue and cache problems, missing limits, unsafe settings, debug features left on, risky deployment steps and outdated or unlicensed dependencies. Use when the user asks about performance, server load, scaling, timeouts, configuration, environments, CI/CD, deployment, dependencies, licenses or production readiness.
---

# Operations review

Ask three questions: **what happens with 100 times the data or users, is it set up safely
in production, and can it be released and undone safely?**

## 1. Set the scale and the setup

Note the expected users, rows and peak from the rules or the user. If nobody knows, say
so and describe growth in place of guessing numbers. Find the busiest paths, the largest
tables, the scheduled jobs, and the files that configure production.

Do not open files that hold credentials. Read example settings, defaults and deployment
scripts. Mark a conclusion about real production values as *Needs checking*.

## 2. Load

| Shape | Problem |
|---|---|
| Query inside a loop, or a relation loaded per row | Queries grow with the rows |
| List, search or export with no limit | Slow, then out of memory |
| Filter, join or sort on a column with no index | Full table scan |
| Everything loaded to count, sum or filter in code | Memory and time waste |
| Email, PDF, image or partner call during a user's request | Slow page, workers used up |
| Outside call while a lock or transaction is open | Others wait for it |
| One global lock, or a sleep in a request | One user at a time |
| Cache with no expiry, no invalidation, or all entries expiring together | Old data, sudden load |
| In-memory list, listener or timer that only grows | Memory leak |
| Client polls often, or repeats a request on each redraw | Load made by the app |
| Expensive or paid action with no limit per user | Cost and denial of service |
| Job that can start again before the last run ends | Overlap, growing queue |

Read migrations for indexes before you report a missing one. Do not report small tables
or rare admin pages as urgent.

## 3. Configuration and release

| Shape | Problem |
|---|---|
| Debug mode, test route, sample account or seed data that can reach production | Open door |
| Unsafe default when a setting is missing | Silent weak setup |
| Any origin allowed together with credentials, missing secure cookie flags | Weak browser protection |
| Admin tool, storage or database open to all | Exposed service |
| Secrets printed or saved by a build job | Leaked secret |
| Migration that locks a large table, or removes something the running version uses | Outage during release |
| Release that needs the app and server to change at the same moment | Old apps break |
| No health check, alert or way back | Long outage |

## 4. Dependencies

Compare the lock file with what the project uses. Look for unsupported versions, version
ranges with no lock file, packages from unknown sources, install scripts, and licenses
that do not suit how the product is distributed.

Your own knowledge of versions and vulnerabilities can be old. Use the project's audit
tool or an official source if you can, and give its date. An audit tool sends package
names to an outside service, so ask first for private work. Never invent a vulnerability
number. If you could not check, write "not checked".

## 5. Try to disprove each finding

Look for eager loading, framework paging, a database limit, a queue, a proxy setting or
an environment check. For each remaining performance finding, say how the number of
queries, rows or seconds grows. For each setting, name the condition that makes it reach
production. Reading code does not measure speed: use *Likely* unless you measured it.

## 6. Fix and report

Give the smallest change first: eager loading, a limit, an index, a timeout, then a queue
or cache. Say what each fix costs, for example slower writes for a new index. Use
`../review-suite/references/report-format.md`, with code proof for each finding.

## 7. Test, when asked

Use a local or staging copy with a realistic amount of made-up data. Count queries and
read the query plan before and after. Run a load test only on systems the user is
authorized to test, never on production or a partner's service.
