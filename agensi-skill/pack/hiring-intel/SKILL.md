---
name: hiring-intel
description: Search job postings with Agensi tools, normalize the listings, remove duplicates, and summarize hiring demand.
summary: Quote and run job search tools, then produce deduplicated job results with company and title counts.
version: 0.1.0
tags: [hiring, jobs, recruiting]
use_cases:
  - Compare hiring demand for a role across companies
  - Build a deduplicated list of recent job postings
---

# Hiring Intel

Use this skill when the user wants job postings, hiring trends, or a comparison
of open roles across companies or locations.

## Tools

- TODO(verify): tool id for the LinkedIn jobs search tool.
- TODO(verify): tool id for the Indeed jobs search tool, if the user wants a second source.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

## Workflow

1. Turn the user's request into tool parameters. TODO(verify): confirm the
   parameter names for job title, location, result limit and posting age.
   Default to 20 results unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results.
5. Save the raw result to `./agensi-results/hiring-intel/<ts>/raw.json`.
6. Run the bundled script `jobs_clean.py` with arguments:

   `<raw result path> <output directory>`

   TODO(verify): confirm how the agent invokes bundled scripts and passes data (Step 0).

7. Summarize the results. TODO(verify): confirm the raw result field names
   before stating that a posting is missing a field. Use the printed company and
   title counts plus `results.csv` and `results.json`.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no postings were found; do not invent jobs.
- Stop if a tool limit is hit and explain what remains to be done.

## Data rules

- Business data only. Do not request or expose personal emails or phone numbers.
- Do not infer or report protected personal traits.
- Respect blocks and rate limits.
