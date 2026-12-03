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

- `apify.linkedin.search.jobs` — LinkedIn job search.
- `everyinfra:indeed.search` — Indeed job search.

Do not add any other tool. If the request needs a different tool, stop and ask
the user before spending.

### LinkedIn tool parameters

Body:

- `jobTitles` (list of strings, required): the roles to search for.
- `locations` (list of strings): cities, regions or countries.
- `maxItems` (integer): keep the request small, default 20.
- `postedLimit` (string): `1h`, `24h`, `week` or `month`.
- `workplaceType` (string): onsite, remote or hybrid, when the user asks.
- `company` (list of strings): limit the search to named employers.

Required query parameters:

- `timeout`: at most 90
- `maxTotalChargeUsd`: size this to the request, not the 1.00 maximum:
  `min(1, 0.01 + 0.0013 * results)`
- `maxItems`: match the body cap, default 20

The quote holds this amount, so a tight cap keeps quotes realistic and avoids
needless confirmation prompts.

Cost: $0.0013 per result.

### Indeed tool parameters

Body:

- `keyword` (string, required): the role or search phrase.
- `location` (string): city, region or country.
- `country` (string): default `US`.
- `limit` (integer): 1 to 50.

The result is an object with a count and a results list. The cleanup script
reads the results list automatically; use `--records-key results` only if a
result contains several lists.

No extra query parameters are required by the connector for this tool. The
`limit` body field controls spend.

Cost: $0.0181 per 10 results.

### Partial results

LinkedIn includes pagination details in `_meta`. If a run stops early or returns
fewer rows than requested, the cleanup script marks the manifest partial and
prints a warning. Report the actual count and say what was not retrieved.

## Workflow

1. Turn the user's request into tool parameters. Use `jobTitles`, `locations`,
   `maxItems`, `postedLimit`, `workplaceType` and `company` for LinkedIn. Use
   `keyword`, `location`, `country` and `limit` for Indeed. Default to 20
   results unless the user asks for another cap.
2. Plan and quote, the replacement for dry-run. Call `quote_tool` and show the
   user the calls, result caps and estimated cost.
3. Ask for confirmation whenever the estimate is over $0.25 or there is more
   than one paged call. Default cap: 20 results.
4. Call `run_tool`, then use `check_job` and `read_result` for large or slow
   results.
5. Save each raw result under `./agensi-results/hiring-intel/<ts>/`, for example
   raw-linkedin.json and raw-indeed.json.
6. Run the bundled script `jobs_clean.py` with arguments:

   `<raw result path> <output directory> [--source linkedin|indeed]`

   To combine sources, add `--merge` and pass several raw paths before the
   output directory:

   `--merge <raw result path 1> <raw result path 2> <output directory>`

   Agensi runs bundled scripts exactly as shipped, from a temporary file. The
   script detects the source from the result shape, or `--source` forces one.
   Duplicate locations are matched without trailing ZIP codes.
7. Summarize the results using the printed company and title counts plus the
   normalized fields in results.csv and results.json: job_title, company,
   location, posted_date, url, salary, workplace, record_id and source. Mention
   partial results when the manifest says partial is true.

## Error handling

- A failed use costs nothing. Retry once with smaller limits.
- Handle empty results by saying no postings were found; do not invent jobs.
- Stop if a tool limit is hit and explain what remains to be done.
- If the manifest says partial is true, report the rows that were returned and
  explain that the run stopped early.

## Data rules

- Business data only. Do not request or expose personal emails or phone numbers.
- Do not infer or report protected personal traits.
- Respect blocks and rate limits.
