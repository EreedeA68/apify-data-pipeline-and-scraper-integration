---
name: local-lead-finder
description: Find local business leads with Agensi scraper tools, flag missing websites, and write clean CSV and JSON results.
summary: Quote and run a places scraper, then normalize, deduplicate and filter business leads.
version: 0.1.0
tags: [leads, local-business, places]
use_cases:
  - Find dentists in Austin that do not have a website
  - Build a deduplicated list of nearby service businesses
---

# Local Lead Finder

Use this skill when the user wants a list of local businesses, especially when
they want to find businesses without websites or need a clean lead list.

## Tools

- TODO(verify): tool id for the Google Maps / places scraper.
- TODO(verify): optional enrichment tool id, only if the user asks for more contact signals.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

## Workflow

1. Turn the user's request into tool parameters. TODO(verify): confirm the
   parameter names for search query, location, maximum results and language.
   Default to 20 results unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results.
5. Save the raw result to `./agensi-results/local-lead-finder/<ts>/raw.json`.
6. Run the bundled script `leads_clean.py` with arguments:

   `<raw result path> <output directory> [--no-website]`

   TODO(verify): confirm how the agent invokes bundled scripts and passes data (Step 0).

   Omit `--no-website` unless the user asked to filter for businesses without a
   website.
7. Summarize the results. TODO(verify): confirm the raw result field names
   before stating that a value is missing. Use the normalized output fields in
   `results.csv` and `results.json` for the summary.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no leads were found; do not invent leads.
- Stop if a tool limit is hit and explain what remains to be done.

## Data rules

- Business data only. Do not request or expose personal emails or phone numbers.
- Use reviews for analysis only.
- Respect blocks and rate limits.
